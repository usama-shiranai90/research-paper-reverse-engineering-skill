# Toy example paper

A minimal paper in Awesome Reproducibility's Markdown-first layout:

- `paper.md` — text, a block LaTeX equation, a Markdown results table, one figure link
- `figures/fig1_curve.svg` — a text-based SVG figure (labels are parseable, no OCR)
- `tables/table1_results.csv` — authoritative per-seed values behind the inline table

Point the orchestrator at `paper.md` to exercise the full pipeline end-to-end on
something cheap. Expected: two central claims (baseline 93.0%, +label-smoothing 93.8%)
and one comparative claim (+0.8 pt), all low-risk, plus an assumptions ledger entry for
the unspecified weight init and seeds.
