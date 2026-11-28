# What Capital Leaves

Marx's *Capital*, all three volumes, with every word taken out. What is left is the punctuation: 162,890 marks, laid down in reading order and painted as a sea after Turner's *Slave Ship* (1840).

**See it:** [hamedyaghoobian.com/readings-otherwise/what-capital-leaves](https://hamedyaghoobian.com/readings-otherwise/what-capital-leaves/)

No. 1 in *Readings, Otherwise*, a series of pieces that take a book apart and keep what usually gets thrown away.

## What it does

- **The sea.** Every mark is a point drawn in WebGL. From a distance each is a brushstroke drifting on a current: Volume I (production) is the sky, Volume II (circulation) is where the water starts, Volume III (the process as a whole) is the deep. Zoom in and the currents settle into the marks, in the order Marx wrote them.
- **The ghosts.** Stay still and the words that were taken out rise through the water, drawn from the chapter underneath.
- **The voices.** Quotation marks glow. In *Capital* they are where other people speak: factory inspectors, physicians, child workers. Click one to read the quoted passage; click any other mark for its sentence.
- **The machine reads.** A pale light moves through the marks in order, from the first sentence of Volume I to the last of Volume III, at about the pace a language model reads (1,200 tokens a second). The words it passes over run along the top of the frame. It does not need you for this. **Stop the machine** pauses it; it starts again.
- **You write.** Below the painting is a field where each word disappears as soon as you finish it, so only your punctuation stays. Press Enter and your marks drop into the sea in red, the only red in the picture, just ahead of the light, and the machine reads them next. They last until you leave the page.
- **Layers.** ≋ takes the painting apart into ground, marks, voices and ghosts.
- **Reading page.** `read/` is the same text as a scrolling page of punctuation, with a chapter rail you can drag to race through the book.
- Light and dark modes, shared between the two pages; dark by default.

## Layout

```
build.py      cleans the OCR, splits it into chapters, extracts the punctuation,
              picks each chapter's "ghost" words, counts tokens
fetch.sh      downloads the source texts into raw/
site/         the published pages, static: copy the folder anywhere
  index.html, painting.js, painting.css    the painting (WebGL 2)
  read/                                    the reading page
  data/marks.json                          every chapter's marks, one character each
  data/ch/<volume>-<chapter>.json          cleaned chapter text and each mark's offset,
                                           loaded only when a mark is clicked
```

## Building

```bash
./fetch.sh
```

```bash
uv run --isolated --no-project --with 'tiktoken>=0.7' python build.py
```

`build.py` needs Python 3.10+ and `tiktoken` (for the token count, o200k tokenizer). It writes `site/data/`.

To look at it locally, serve `site/` over HTTP (the pages fetch their data, so `file://` won't work):

```bash
python3 -m http.server 8765 --directory site
```

## Source and limits

The text is the Internet Archive's OCR of the [marxists.org](https://www.marxists.org/archive/marx/works/1867-c1/index.htm) edition of *Capital* (Moore & Aveling's translation of Volume I; Progress Publishers for II and III). The OCR made its own reading: some full stops are misread, some footnote brackets survive the cleaning, quotation marks are sometimes mis-paired, and numbers lose their separators on purpose. marxists.org publishes its archive under a [Creative Commons Attribution-ShareAlike 2.0](https://www.marxists.org/admin/legal/cc/by-sa.htm) licence; the derived chapter texts in `site/data/` come from those transcriptions and keep that attribution.

Made in 2026 by [Hamed Yaghoobian](https://hamedyaghoobian.com/) with Claude.

## Notes on method

`notes/figures.py` computes every number and figure on the piece's [notes on method](https://hamedyaghoobian.com/readings-otherwise/what-capital-leaves/notes/) page from the data in this repository, and writes `notes/stats.json` and `notes/figs.json` (`python3 -I notes/figures.py`; standard library only). The coverage check reads `raw/`, which is not committed; without it, that check is skipped.

## Licence and how to cite

- **Code**: MIT (`LICENSE`).
- **The piece** (its words, drawings, data and design, as published at https://hamedyaghoobian.com/readings-otherwise/what-capital-leaves/): [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use it, change it, teach with it; say where it came from.
- **What comes from elsewhere keeps its own terms:**
  - The text of *Capital* is the Internet Archive's OCR of the marxists.org transcriptions, which marxists.org publishes under [CC BY-SA 2.0](https://www.marxists.org/admin/legal/cc/by-sa.htm); the chapter texts derived from them in `site/data/` keep that licence and attribution.

To cite it:

> Yaghoobian, Hamed. 2026. "What Capital Leaves." *Readings, Otherwise*, no. 1. Interactive work, 28 October 2026. https://hamedyaghoobian.com/readings-otherwise/what-capital-leaves/

`CITATION.cff` has the same, and GitHub's "Cite this repository" reads it. It was made with Claude, a language model, as its colophon says.
