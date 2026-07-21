---
name: paper-ingest
description: >
  Turn a research paper into a structured, machine-usable representation. Works
  MARKDOWN-FIRST: a .md paper plus its companion files — figure images (PNG/JPG/SVG/
  PDF), tables (CSV/TSV), equation blocks, and bibliography — is the primary input.
  Also accepts a raw PDF or arXiv id/URL, which it converts to that same Markdown +
  assets layout first. Use this FIRST whenever the user wants to reproduce, audit,
  extract claims from, or summarize the methods of a paper — especially when they
  point at a .md file and an images/ folder, say "here's the markdown paper", or
  "reproduce this arXiv paper". Always run before claim-extraction and
  method-reconstruction; they depend on the structure it produces.
---

# Paper Ingest

Produce a faithful structured version of the paper so later steps can cite exact
locations. Fidelity beats prettiness — a wrong table number or a mislinked figure
poisons every downstream claim.

## Input shapes you handle

**1. Markdown paper + assets (primary).** The common modern layout:

```
paper/
├── paper.md                 # the paper text: headings, prose, $..$ math, ![](figs/..)
├── figures/                 # research images the .md references
│   ├── fig3_learning_curve.png
│   └── fig5_architecture.svg
├── tables/                  # optional: table data too big/precise for inline MD
│   └── table2_results.csv
├── data/                    # optional supplementary data
└── refs.bib                 # optional bibliography
```

Treat `paper.md` as source of truth for text and structure, and the linked assets as
source of truth for figures/tables. Resolve every asset link and confirm the file
exists — a broken `![](figures/fig3.png)` is a finding, not something to skip.

**2. arXiv id/URL.** Prefer the LaTeX source; convert to the Markdown + assets layout
above (headings from `\section`, `\includegraphics` → `figures/`, tabular → inline MD
or `tables/*.csv`, equations kept as `$$..$$`). LaTeX source is gold: exact table
values and often commented-out hyperparameters.

**3. Raw PDF.** Convert to the Markdown + assets layout first (extract text to
`paper.md`, pull embedded images to `figures/`, tables to `tables/*.csv`). For a
non-trivial PDF, consult the `pdf-reading` skill to choose the extraction strategy
(text-heavy vs scanned vs data-heavy vs slide-style). Everything after conversion is
identical to the Markdown path — so the pipeline has one internal representation, not
three.

## Parsing Markdown correctly

- **Sections** come from heading levels (`#`, `##`, `###`). Assign stable ids that
  track the heading path (`S3`, `S3.2`) so downstream citations are stable even if
  the author didn't number sections.
- **Math**: capture inline `$...$` and block `$$...$$` / ```` ```math ```` verbatim as
  LaTeX. Give each block an id (`eq7`) and note the section it sits in. Do not
  "simplify" the LaTeX — method-reconstruction translates it literally.
- **Tables**: parse GitHub-flavored Markdown tables into rows/columns. If a table
  links out to a CSV (large or high-precision results), load the CSV as the
  authoritative values and treat the inline version as a possibly-rounded preview —
  record both if they differ.
- **Figures**: for every `![alt](path)` (and HTML `<img src=...>`), record the alt
  text, caption (usually the line/emphasis right after), the resolved file path, and
  classify the kind (learning_curve / bar_chart / architecture / qualitative /
  table_image). Keep the path — some claims can only be judged by *looking* at the
  image (see below).
- **Code/pseudocode fences**: capture fenced blocks flagged as algorithms; these are
  the cleanest method spec you'll get.
- **Footnotes and appendices**: hyperparameters, dataset splits, and training details
  usually live in an appendix section or footnotes — parse them, don't drop them.

## Research images are data, not decoration

A figure often *is* the claim (a learning curve showing "no plasticity collapse", a
bar chart of ablation deltas). So:

- Always record the image file path in `structure.json` so a later step can open it.
- When a claim depends on a figure, **view the image** to read off values, trends, or
  architecture details. For quantitative curves, note that the value must be
  *digitized* (estimated off the axes) and carries readout uncertainty — flag that so
  discrepancy-analysis treats it as approximate.
- If an SVG is text-based, you can parse its labels/paths directly for exact values
  rather than eyeballing a raster.
- Note the caption's claimed takeaway vs what the image actually shows; a mismatch is
  an internal-consistency signal for later.

## Extract into this structure

Write `paper/structure.json`:

```json
{
  "meta": {"title": "", "authors": [], "venue": "", "year": 0, "arxiv": "", "doi": ""},
  "source_format": "markdown",
  "sections": [{"id": "S3.2", "title": "Method", "text": "..."}],
  "equations": [{"id": "eq7", "section": "S3.2", "latex": "...", "defines": "loss"}],
  "tables": [{"id": "T2", "caption": "...", "columns": [], "rows": [],
              "source_file": "tables/table2_results.csv", "section": "S4"}],
  "figures": [{"id": "F3", "caption": "...", "file": "figures/fig3_learning_curve.png",
               "kind": "learning_curve", "section": "S4",
               "readout_required": true}],
  "algorithms": [{"id": "A1", "caption": "...", "pseudocode": "..."}],
  "artifacts": {"code_url": null, "data_url": null, "checkpoints": null},
  "missing_assets": []
}
```

Rules that keep downstream steps honest:

- **Transcribe table numbers exactly**, including the ± and units — these become the
  "reported" values you test against.
- **Keep equation and section ids** as the paper prints them (or your stable derived
  ids); downstream citations use these.
- **Resolve every asset link.** Any figure/table/data file the Markdown references but
  that isn't on disk goes into `missing_assets` — that's a reproduction blocker to
  surface, not silently ignore.
- **Flag the `artifacts` block loudly.** Released code/data/checkpoints changes the
  whole strategy; "no code" is the signal that method-reconstruction does heavy lifting.

## What to watch for

- **Numbers in prose vs numbers in a table/CSV** that disagree — record both.
- **"Best" vs "average" reporting** — determines how you compare later.
- **Undefined symbols / "standard settings" / "as in [ref]"** — the seeds of the
  assumptions ledger.
- **Figures whose caption overstates what the plot shows.**

## Output

Hand back a one-paragraph orientation ("what this paper claims and how it argues it"),
the path to `structure.json`, the list of `missing_assets`, and an explicit list of
what a reproduction will need that isn't present (code? a dataset? a checkpoint? a
hyperparameter? an unreadable figure?).
