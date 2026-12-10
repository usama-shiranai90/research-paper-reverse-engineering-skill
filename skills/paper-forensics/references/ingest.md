# Phase 1: Ingest the paper

Produce a faithful structured version of the paper so later phases can cite exact
locations. Fidelity matters more than looks: a wrong table number or a mislinked
figure corrupts every later phase.

## Input shapes

**Markdown + assets (preferred internal form).**

```
paper/
├── paper.md          # headings, prose, $..$ math, ![](figures/..)
├── figures/          # images the .md references
├── tables/           # CSV/TSV behind tables, when precision matters
└── refs.bib          # optional
```

**arXiv id or URL.** Prefer the LaTeX source (`https://arxiv.org/e-print/<id>`)
over the PDF. LaTeX gives exact table values, equation labels, and often
commented-out hyperparameters, old numbers, or removed experiments. Commented-out
content is evidence. Record anything relevant as a `note`, quoting it. Convert to
the Markdown + assets layout: `\section` → headings, `\includegraphics` →
`figures/`, `tabular` → Markdown or `tables/*.csv`, equations kept verbatim as
`$$..$$` with their `\label`.

**PDF.** Extract text to `paper.md`, images to `figures/`, tables to
`tables/*.csv`. Use whatever PDF tooling the environment has (a PDF skill if one
is installed, `pdftotext`/`pdfimages`, or a PDF library). If a PDF has a text
layer that differs from what renders (white or tiny text, text under images),
extract both and flag hidden text. Scanned PDFs need OCR; mark every number read
by OCR as lower confidence.

**DOI.** Resolve to the publisher page or an open-access copy; ask the user for
the PDF if it is paywalled. Do not use unofficial mirrors.

Also look for, and ingest when present: supplementary material, appendix,
reproducibility checklist, OpenReview reviews and author responses, and errata.
Note version differences (arXiv v1 vs v3 vs camera-ready) when numbers change
between them; a changed central number is a `note`, or `major` if unexplained.

## Parsing rules

- **Sections**: stable ids from the heading path (`S3`, `S3.2`, `A.1`), even if
  the paper does not number them.
- **Equations**: capture verbatim LaTeX, give each an id (`eq7`, matching the
  paper's number when it has one), and record the section it sits in and what it
  defines (loss, update rule, metric, bound...).
- **Tables**: parse every cell. If a table has a CSV source, the CSV is
  authoritative and the inline table is a possibly-rounded preview; record both if
  they differ. Keep `±`, units, bold/underline markers (they encode "best" claims),
  and footnote markers.
- **Figures**: record alt text, caption, file path, kind (`learning_curve`,
  `bar_chart`, `architecture`, `qualitative`, `table_image`, `diagram`), and
  whether a claim depends on reading values off it. Look at every figure that a
  claim depends on.
- **Algorithms / pseudocode**: capture verbatim with line numbers.
- **Footnotes and appendices**: hyperparameters, splits, and training details
  usually live here. Parse them; do not drop them.
- **Artifacts**: every code, data, model, or project URL, and any statement like
  "code will be released". Check whether each link resolves.

## structure.json

```json
{
  "meta": {"title": "", "authors": [], "venue": "", "year": 0, "arxiv": "", "doi": "", "version": ""},
  "source_format": "latex | pdf | markdown",
  "sections": [{"id": "S3.2", "title": "Method", "text": "..."}],
  "equations": [{"id": "eq7", "section": "S3.2", "latex": "...", "defines": "loss"}],
  "tables": [{"id": "T2", "caption": "...", "columns": [], "rows": [],
              "source_file": "tables/t2.csv", "section": "S4", "bolded": ["r3c2"]}],
  "figures": [{"id": "F3", "caption": "...", "file": "figures/f3.png",
               "kind": "learning_curve", "section": "S4", "readout_required": true}],
  "algorithms": [{"id": "Alg1", "caption": "...", "lines": ["..."]}],
  "artifacts": {"code_urls": [], "data_urls": [], "checkpoints": [], "promised_not_found": []},
  "supplementary": [],
  "missing_assets": [],
  "hidden_text": []
}
```

## Output of the phase

A one-paragraph orientation (what the paper claims and how it argues for it), the
path to `structure.json`, `missing_assets`, the artifact list with link status, and
what an audit will need that is not present.
