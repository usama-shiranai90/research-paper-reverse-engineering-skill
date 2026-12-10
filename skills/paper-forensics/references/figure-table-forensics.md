# Phase 5a: Figure and table forensics

Figures and tables are data. Many central claims rest on a plot, and many
inconsistencies show up only when a figure is read against a table.

## Contents

1. [Read every figure a claim depends on](#read-every-figure-a-claim-depends-on)
2. [Figure vs table vs text](#figure-vs-table-vs-text)
3. [Plot construction](#plot-construction)
4. [Image duplication and manipulation](#image-duplication-and-manipulation)
5. [Qualitative examples](#qualitative-examples)
6. [Tables](#tables)
7. [Reporting](#reporting)

## Read every figure a claim depends on

- Open the image. Do not infer its content from the caption.
- For quantitative plots, digitize the values you need: map axis ticks to pixel
  coordinates and read the points. State the readout uncertainty (about half a
  minor tick, or the line width if larger).
- For vector figures (SVG, or vector PDF pages), read the coordinates and labels
  from the file itself. This is exact; prefer it to reading pixels.
- Record what the caption claims vs what the image shows. A caption that claims
  more than the plot shows is a `minor` flag (`major` if it is the evidence for a
  central claim).

## Figure vs table vs text

- Final values on a learning curve match the table's reported values (within the
  readout uncertainty), at the epoch or step the table says it reports.
- A curve that is still rising at the end of training while the text says
  "converged" is a `note`.
- If the table reports the best epoch and the curve shows the final epoch, check
  which the paper says it reports (this ties into checkpoint selection, E-* in the
  spec).
- Ablation bar charts match the ablation table.

## Plot construction

- Truncated or non-zero-based y-axes that magnify a small difference, or
  log scales without labels: `minor`, worth noting next to the claim.
- Different smoothing applied to method vs baseline curves.
- Error bands present for the method but not the baselines, or vice versa.
- Unlabeled axes or units on a figure supporting a central claim.
- Inconsistent axis ranges between panels meant to be compared side by side.

## Image duplication and manipulation

Applies most to papers with microscopy, gels, blots, photos, or qualitative
sample grids, but also to plots reused across figures.

- **Within-paper duplication**: the same image, or a region of it, appearing as
  two different conditions, possibly rotated, flipped, rescaled, cropped, or with
  contrast changed. Compare panels side by side. If you can run code, compute
  perceptual hashes or feature matches (ORB/SIFT) between panels and crops,
  including flipped and rotated versions. Then confirm every machine match by
  looking at it.
- **Identical curves**: two "different" runs whose curves are pixel-identical, or
  whose noise patterns match exactly.
- **Local edits**: sharp rectangular boundaries, cloned texture, background
  discontinuities, or a splice line within a lane. Report what you see and where;
  error-level analysis and similar heuristics are weak on re-encoded figures. Treat
  their output as a `note` unless the visual evidence is clear.
- **Reuse from prior work**: an image identical to one in the authors' earlier
  papers presented as new. Only check this if the user asks or the paper cites
  closely related prior work by the same group.

Severity: a clear duplication presented as two different conditions supporting a
central claim is `critical` unless it is explained (the same control reused and
labeled as such is normal practice). Report the panel ids and the transformation
(e.g. "Fig 3c lower-left quadrant = Fig 5a upper-right, rotated 180°").

## Qualitative examples

- Sample grids ("generated images", "example outputs") are usually selected.
  Check whether the paper says how (random vs curated). An unstated selection
  method supporting a central claim is `minor`.
- Check that qualitative examples come from the test split the paper says, not
  from training data.

## Tables

- Numbers transcribed exactly in phase 1. Now check that captions, column headers,
  and footnotes match the evaluation protocol in the spec (same split, same
  metric variant, same aggregation).
- Baseline rows: note for each whether it was rerun by the authors or copied from
  another paper. Copied rows must come from a comparable setup (same split,
  preprocessing, model size, and data budget). Check the source paper when
  accessible.
- Missing cells ("–") on exactly the baselines that would be strongest is a `note`.
- Rows or columns identical across conditions: see the duplicated-numbers section
  in `statistical-forensics.md`.

## Reporting

`audit/figures-tables.md`: one entry per checked figure or table: what was read,
how (vector, digitized, visual), the comparison made, and the result, with flags
(phase `figures`) in `flags.jsonl`.
