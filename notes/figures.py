"""Numbers and figures for the notes page of What Capital Leaves (No. 1), stdlib only.

Reads the data the piece ships (site/data/marks.json and site/data/ch/*.json) and, if present, the gitignored raw
indexes in raw/ for a coverage check. Writes stats.json (flat keys) and figs.json
({name: svg}) next to this script. Prints no passages of the text: counts only.

The token count (1,161,237, o200k_base) is carried from marks.json, not recomputed: tiktoken's
BPE file is not downloaded here.
"""
import collections
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parent
SITE = REPO / "site"
RAW = REPO / "raw"
D = json.load(open(SITE / "data/marks.json"))

# constants of the live painting (painting.js)
ASPECT, CELL_W, PARA_GAP, TOKENS_PER_S = 1.35, 0.6, 3, 1200   # painting.js:29-31, :872

CH = []
for v in D["volumes"]:
    for i, c in enumerate(v["chapters"]):
        CH.append(dict(c, vol=v["id"]))

NAMES = {",": "comma", ".": "period", "-": "hyphen", '"': "dquote", ")": "rparen", "(": "lparen",
         ";": "semicolon", "—": "dash", "'": "apos", ":": "colon", "…": "ellipsis", "?": "question",
         "[": "lbracket", "]": "rbracket", "!": "bang"}
T = D["totals"]
marks = sum(n for k, n in T.items() if k != "\n")
words = sum(c["words"] for c in CH)
s = {}
s["marks"] = marks
s["paragraphs"] = T["\n"]
s["tokens"] = D["tokens"]
s["tokens_source"] = "carried from marks.json (o200k_base), not recomputed"
s["tokenizer"] = D["tokenizer"]
s["words"] = words
s["tokens_per_word"] = round(D["tokens"] / words, 3)
s["marks_per_1000_words"] = round(marks / words * 1000, 1)
s["mark_types"] = len(NAMES)
s["chapters_listed"] = len(CH)
s["chapters_empty"] = sum(1 for c in CH if not c["marks"].replace("\n", ""))
s["chapters_empty_keys"] = ",".join(c["key"] for c in CH if not c["marks"].replace("\n", ""))
s["chapters_with_text"] = s["chapters_listed"] - s["chapters_empty"]
for k, n in sorted(T.items(), key=lambda kv: -kv[1]):
    if k == "\n":
        continue
    s[f"n_{NAMES[k]}"] = n
    s[f"share_{NAMES[k]}_pct"] = round(n / marks * 100, 2)
s["paren_surplus_close"] = T[")"] - T["("]
s["bracket_surplus_open"] = T["["] - T["]"]
s["dquote_total_odd"] = T['"'] % 2 == 1

# per volume
for v in D["volumes"]:
    vid = v["id"]
    cs = v["chapters"]
    cnt = collections.Counter(m for c in cs for m in c["marks"])
    vw = sum(c["words"] for c in cs)
    vm = sum(n for k, n in cnt.items() if k != "\n")
    s[f"vol{vid}_chapters"] = len(cs)
    s[f"vol{vid}_marks"] = vm
    s[f"vol{vid}_words"] = vw
    s[f"vol{vid}_paragraphs"] = cnt["\n"]
    s[f"vol{vid}_marks_per_1000_words"] = round(vm / vw * 1000, 1)
    s[f"vol{vid}_words_per_paragraph"] = round(vw / max(1, cnt["\n"]), 1)
    for k, nm in NAMES.items():
        s[f"vol{vid}_{nm}_per_1000w"] = round(cnt[k] / vw * 1000, 2)
s["comma_per_period_I"] = round(s["volI_comma_per_1000w"] / s["volI_period_per_1000w"], 2)
s["comma_per_period_II"] = round(s["volII_comma_per_1000w"] / s["volII_period_per_1000w"], 2)
s["comma_per_period_III"] = round(s["volIII_comma_per_1000w"] / s["volIII_period_per_1000w"], 2)

# ---- reconciliation against the shipped chapter texts ----
bad_len = bad_char = recount_diff = 0
odd_paras = paras_with_q = 0
apos_inword = apos_other = 0
rp_prev = collections.Counter()      # what stands before a ")" that has no "(" open in its paragraph
for c in CH:
    j = json.load(open(SITE / f"data/ch/{c['key']}.json"))
    text, pos, mk = j["text"], j["pos"], c["marks"]
    if len(pos) != len(mk):
        bad_len += 1
    for m, p in zip(mk, pos):
        got = "…" if text.startswith("...", p) and m == "…" else text[p]
        if got != m:
            bad_char += 1
    # independent recount: scan the text for the same mark set
    n = len(re.findall(r"\.\.\.|[.,;:?!()\[\]\"'\-—\n]", text))
    if n != len(mk):
        recount_diff += abs(n - len(mk))
    for para in text.split("\n"):
        q = para.count('"')
        if q:
            paras_with_q += 1
            odd_paras += q % 2
        depth = 0
        for i, ch in enumerate(para):
            if ch == "(":
                depth += 1
            elif ch == ")":
                if depth:
                    depth -= 1
                else:
                    prev = para[i - 2: i]
                    if re.fullmatch(r"\s?\d", prev) or re.fullmatch(r"\d\d", prev):
                        rp_prev["digit"] += 1
                    elif re.fullmatch(r"\s[a-zA-Z]", prev) or (i == 1 and para[0].isalpha()):
                        rp_prev["single_letter"] += 1
                    else:
                        rp_prev["other"] += 1
    for m in re.finditer("'", text):
        a, b = text[m.start() - 1: m.start()], text[m.end(): m.end() + 1]
        if a.isalpha() and b.isalpha():
            apos_inword += 1
        else:
            apos_other += 1
s["check_chapters_pos_len_mismatch"] = bad_len
s["check_offsets_not_on_mark"] = bad_char
s["check_recount_abs_diff"] = recount_diff
s["paragraphs_with_dquote"] = paras_with_q
s["paragraphs_with_odd_dquote"] = odd_paras
s["paragraphs_with_odd_dquote_pct"] = round(odd_paras / paras_with_q * 100, 1)
s["unmatched_rparen"] = sum(rp_prev.values())
s["unmatched_rparen_after_digit"] = rp_prev["digit"]
s["unmatched_rparen_after_single_letter"] = rp_prev["single_letter"]
s["unmatched_rparen_other"] = rp_prev["other"]
s["apos_between_letters"] = apos_inword
s["apos_other_position"] = apos_other

# ---- quotation marks by chapter ----
qrate = [(c["marks"].count('"') / c["words"] * 1000 if c["words"] else 0.0, c) for c in CH]
ranked = sorted([q for q in qrate if q[1]["words"] >= 1000], key=lambda q: -q[0])
med = sorted(q for q, c in qrate if c["words"])[len([1 for q, c in qrate if c["words"]]) // 2]
s["dquote_per_1000w_all"] = round(T['"'] / words * 1000, 2)
s["dquote_per_1000w_chapter_median"] = round(med, 2)
for i, (q, c) in enumerate(ranked[:6], 1):
    s[f"dquote_top{i}"] = f"{c['key']} {c['title']} ({q:.1f}/1000w, {c['marks'].count(chr(34))} marks)"
for key in ("I-ch10", "I-ch15", "I-ch25"):
    c = next(c for c in CH if c["key"] == key)
    s[f"dquote_{key}_per_1000w"] = round(c["marks"].count('"') / c["words"] * 1000, 2)
    s[f"dquote_{key}_rank"] = 1 + [r[1]["key"] for r in ranked].index(key)
s["dquote_rank_pool"] = len(ranked)

# ---- the machine: a cursor over the layout's cells at a fixed token rate ----
cells = 0
cell_of = {}
for c in CH:
    n_marks = sum(1 for m in c["marks"] if m != "\n")
    n_par = c["marks"].count("\n")
    this = n_marks + PARA_GAP * n_par + PARA_GAP           # painting.js layout(): marks, paragraph gaps, one gap per chapter
    cell_of[c["key"]] = this
    cells += this
COLS = round((cells * ASPECT / CELL_W) ** 0.5)
ROWS = -(-cells // COLS)
s["layout_cells_used"] = cells
s["layout_cols"] = COLS
s["layout_rows"] = ROWS
s["layout_grid_cells"] = COLS * ROWS
s["machine_tokens_per_s"] = TOKENS_PER_S
s["machine_pass_seconds"] = round(D["tokens"] / TOKENS_PER_S, 1)
s["machine_pass_minutes"] = round(D["tokens"] / TOKENS_PER_S / 60, 2)
ratios = []
for c in CH:
    if not c["words"]:
        continue
    dwell = cell_of[c["key"]] / (COLS * ROWS)
    wshare = c["words"] / words
    ratios.append((dwell / wshare, c))
for v in ("I", "II", "III"):
    dv = sum(cell_of[c["key"]] for c in CH if c["vol"] == v) / (COLS * ROWS)
    wv = sum(c["words"] for c in CH if c["vol"] == v) / words
    s[f"machine_vol{v}_dwell_pct"] = round(dv * 100, 1)
    s[f"machine_vol{v}_word_pct"] = round(wv * 100, 1)
rs = sorted(ratios, key=lambda r: r[0])
s["machine_dwell_over_wordshare_min"] = f"{rs[0][1]['key']} {rs[0][0]:.2f}"
s["machine_dwell_over_wordshare_max"] = f"{rs[-1][1]['key']} {rs[-1][0]:.2f}"
s["machine_dwell_over_wordshare_median"] = round(rs[len(rs) // 2][0], 2)
s["machine_chapters_off_by_25pct"] = sum(1 for r, _ in ratios if r < 0.75 or r > 1.25)
s["ghost_words_per_chapter"] = max(len(c.get("ghosts", [])) for c in CH)

# ---- coverage against the marxists.org indexes (raw/, gitignored; local only) ----
if RAW.exists():
    have = {c["key"] for c in CH}
    missing = []
    for vol, slug in (("I", "1867-c1"), ("II", "1885-c2"), ("III", "1894-c3")):
        h = (RAW / f"idx-{slug}.htm").read_text(encoding="latin-1")
        ids = {href.split("_")[0] for href, _ in re.findall(r'<a[^>]+href="([^"#/]+)\.htm"[^>]*>(.*?)</a>', h, re.S)}
        missing += [f"{vol}-{i}" for i in sorted(ids) if f"{vol}-{i}" not in have and not i.startswith("index")]
    s["index_entries_without_chapter"] = ",".join(missing) or "none"
    for v in ("I", "II", "III"):
        s[f"raw_vol{v}_bytes"] = (RAW / f"vol{v}.txt").stat().st_size

# ---- figures ----
def svg(w, h, body, label):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{label}" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="JetBrains Mono, monospace" font-size="11" fill="currentColor">{body}</svg>')


def vol_rates():
    """Dot plot: each mark type per 1,000 words, one row per type, the volumes as I / II / III."""
    rows = [",", ".", "-", '"', ";", "—", "(", "'", ":", "…", "?"]
    w, rh, l, r = 640, 22, 120, 14
    h = 30 + rh * len(rows) + 22
    mx = 70
    x = lambda v: l + (w - l - r) * min(v, mx) / mx
    out = []
    for k in range(0, mx + 1, 10):
        out.append(f'<line x1="{x(k):.1f}" x2="{x(k):.1f}" y1="22" y2="{h - 26}" class="f-soft" stroke="currentColor" stroke-width=".5"/>'
                   f'<text x="{x(k):.1f}" y="{h - 10}" text-anchor="middle" class="f-soft">{k}</text>')
    out.append(f'<text x="{l}" y="12" class="f-soft">per 1,000 words · I production · II circulation · III the whole</text>')
    for i, m in enumerate(rows):
        y0 = 30 + i * rh
        vals = [s[f"vol{v}_{NAMES[m]}_per_1000w"] for v in ("I", "II", "III")]
        g = {"'": "’", '"': "“ ”", "(": "( )"}.get(m, m)
        out.append(f'<text x="{l - 10}" y="{y0 + 4}" text-anchor="end">{g}  {NAMES[m]}</text>'
                   f'<line x1="{x(min(vals)):.1f}" x2="{x(max(vals)):.1f}" y1="{y0}" y2="{y0}" stroke="currentColor" stroke-width="5" class="f-mark"/>')
        for v, val in zip(("I", "II", "III"), vals):
            out.append(f'<text x="{x(val):.1f}" y="{y0 + 4}" text-anchor="middle" font-size="10" font-weight="600">{v}</text>')
    return svg(w, h, "".join(out), "Each punctuation mark per 1,000 words, Volume I against Volumes II and III")


def quote_chapters():
    """Quotation marks per 1,000 words, every chapter in reading order."""
    cs = [(q, c) for q, c in qrate if c["words"]]
    w, h, l, b, t = 640, 210, 34, 34, 14
    bw = (w - l - 6) / len(cs)
    mx = 40
    y = lambda v: h - b - (h - b - t) * min(v, mx) / mx
    out = []
    for k in range(0, mx + 1, 10):
        out.append(f'<line x1="{l}" x2="{w - 4}" y1="{y(k):.1f}" y2="{y(k):.1f}" class="f-soft" stroke="currentColor" stroke-width=".5"/>'
                   f'<text x="{l - 6}" y="{y(k) + 4:.1f}" text-anchor="end" class="f-soft">{k}</text>')
    top = {c["key"] for _, c in ranked[:3]}
    prev = None
    for i, (q, c) in enumerate(cs):
        x0 = l + i * bw
        if c["vol"] != prev:
            out.append(f'<line x1="{x0:.1f}" x2="{x0:.1f}" y1="{t}" y2="{h - b + 4}" stroke="currentColor" stroke-width="1"/>'
                       f'<text x="{x0 + 3:.1f}" y="{h - b + 16}">Vol. {c["vol"]}</text>')
            prev = c["vol"]
        out.append(f'<rect x="{x0 + .6:.1f}" y="{y(q):.1f}" width="{max(bw - 1.2, .8):.2f}" height="{h - b - y(q):.1f}" class="f-mark"/>')
        if c["key"] in top:
            lab = c["key"].replace("-ch", " ch. ").replace("ch. 0", "ch. ")
            out.append(f'<text x="{x0 + bw / 2:.1f}" y="{y(q) - 5:.1f}" text-anchor="middle" font-size="10">{lab}</text>')
    my = y(s["dquote_per_1000w_chapter_median"])
    out.append(f'<line x1="{l}" x2="{w - 4}" y1="{my:.1f}" y2="{my:.1f}" stroke="currentColor" stroke-width="1.2" stroke-dasharray="3 3"/>'
               f'<text x="{w - 6}" y="{my - 4:.1f}" text-anchor="end" class="f-soft">chapter median {s["dquote_per_1000w_chapter_median"]:.1f}</text>'
               f'<text x="{l}" y="{h - 4}" class="f-soft">quotation marks per 1,000 words, chapters in reading order ({len(cs)})</text>')
    return svg(w, h, "".join(out), "Quotation marks per 1,000 words in each chapter of Capital, in reading order")


def machine_dwell():
    """The machine's time in each chapter against that chapter's share of the words."""
    cs = [(r, c) for r, c in ratios]
    w, h, l, b, t = 640, 200, 40, 34, 12
    bw = (w - l - 6) / len(cs)
    lo, hi = 0.0, 2.0
    y = lambda v: h - b - (h - b - t) * (min(max(v, lo), hi) - lo) / (hi - lo)
    out = []
    for k in (0.5, 1.0, 1.5, 2.0):
        out.append(f'<line x1="{l}" x2="{w - 4}" y1="{y(k):.1f}" y2="{y(k):.1f}" class="f-soft" stroke="currentColor" stroke-width="{1.2 if k == 1 else .5}"/>'
                   f'<text x="{l - 6}" y="{y(k) + 4:.1f}" text-anchor="end" class="f-soft">{k:g}×</text>')
    prev = None
    for i, (r, c) in enumerate(cs):
        x0 = l + i * bw
        if c["vol"] != prev:
            out.append(f'<line x1="{x0:.1f}" x2="{x0:.1f}" y1="{t}" y2="{h - b + 4}" stroke="currentColor" stroke-width="1"/>'
                       f'<text x="{x0 + 3:.1f}" y="{h - b + 16}">Vol. {c["vol"]}</text>')
            prev = c["vol"]
        y1, y0 = sorted((y(r), y(1.0)))
        out.append(f'<rect x="{x0 + .6:.1f}" y="{y1:.1f}" width="{max(bw - 1.2, .8):.2f}" height="{max(y0 - y1, .8):.1f}" class="f-mark"/>')
    out.append(f'<text x="{l}" y="{h - 4}" class="f-soft">time the red light spends in a chapter ÷ the chapter’s share of the words</text>')
    return svg(w, h, "".join(out), "How long the machine dwells in each chapter relative to the chapter's length in words")


figs = dict(vol_rates=vol_rates(), quote_chapters=quote_chapters(), machine_dwell=machine_dwell())

# derived keys used by the notes prose
def _derive(S):
    # derived keys for the notes prose (run by notes_render.py on S, the loaded stats.json)
    import re
    S['dwell_min'] = float(S['machine_dwell_over_wordshare_min'].split()[1])
    S['dwell_max'] = float(S['machine_dwell_over_wordshare_max'].split()[1])
    S['dq_I_ch21'] = float(re.search(r'\(([\d.]+)/', S['dquote_top1'])[1])
    S['dq_I_ch27'] = float(re.search(r'\(([\d.]+)/', S['dquote_top2'])[1])
    S['dq_ratio_lo'] = round(S['volI_dquote_per_1000w'] / S['volIII_dquote_per_1000w'], 1)
    S['dq_ratio_hi'] = round(S['volI_dquote_per_1000w'] / S['volII_dquote_per_1000w'], 1)
    S['comma_period_pct'] = round(S['share_comma_pct'] + S['share_period_pct'], 1)
    for k in ('share_comma_pct', 'share_period_pct', 'share_hyphen_pct', 'dquote_per_1000w_chapter_median'):
        S[k] = round(S[k], 1)
    S['dq_I_ch10'] = round(S['dquote_I-ch10_per_1000w'], 1)
    S['pass_min'] = round(S['machine_pass_minutes'])

_derive(s)
(HERE / "stats.json").write_text(json.dumps(s, ensure_ascii=False, indent=1))
(HERE / "figs.json").write_text(json.dumps(figs, ensure_ascii=False, indent=1))
print(json.dumps(s, ensure_ascii=False, indent=1))
