# Phase 2: Claims ledger, method spec, assumptions, flags

## Contents

1. [Atomic claims](#atomic-claims)
2. [claims.jsonl schema](#claimsjsonl-schema)
3. [method-spec.md](#method-specmd)
4. [assumptions.md](#assumptionsmd)
5. [flags.jsonl schema](#flagsjsonl-schema)

## Atomic claims

A claim is atomic when it names **one method, one condition, one metric, and one
number or direction**. Split anything compound.

- Compound: "Our method beats baselines on CIFAR-10 and ImageNet while training
  2x faster."
- Atomic: C-01 method > best baseline, CIFAR-10 top-1; C-02 method > best
  baseline, ImageNet top-1; C-03 method reaches target accuracy in about 0.5x the
  baseline's wall-clock.

Tiers:

- **central**: why the paper exists. If these fail, the thesis is in question.
  Every claim in the abstract and the conclusion is central unless clearly
  incidental.
- **supporting**: ablations and analyses that justify the central claims.
- **ancillary**: qualitative remarks, side observations, related-work comparisons.

Fix the expected value **before** checking anything, so the goalposts cannot move:
the number, its uncertainty if given, metric, dataset and split, how it was
aggregated (best of N, mean of N seeds, single run), and the exact source.

Grain: one results-table row is usually one claim; a multi-series figure is
usually several; "state of the art" or "significantly better" is a claim about a
margin. Encode the margin, and if the paper gives no test or variance, say so.

Flag, without editorializing, any claim whose wording in the abstract is stronger
than what the tables show ("SOTA" on a margin inside the noise; "consistently" when
one dataset regresses).

## claims.jsonl schema

One JSON object per line. Fields marked * are required.

| Field | Type | Meaning |
|---|---|---|
| `id` * | string | `C-01`, `C-02`, ... stable everywhere downstream |
| `tier` * | enum | `central` \| `supporting` \| `ancillary` |
| `statement` * | string | The atomic claim |
| `type` * | enum | `quantitative` \| `comparative` \| `qualitative` \| `theoretical` |
| `metric` | string | `top1_accuracy`, `bleu`, `auroc`, `wall_clock_s`, ... |
| `dataset` | string | Dataset and split, with version if known |
| `reported` | object | `{value, unit, uncertainty, aggregation, n_runs, source}` |
| `comparison` | object | `{baseline, direction, margin, test, p}` for relative claims |
| `risk` * | enum | `low` (code+data released) \| `medium` (fully specified, no code) \| `high` (key details missing) \| `blocked` (needs private data/checkpoint) |
| `depends_on` | array | Claim ids that must hold first |
| `spec_refs` | array | `method-spec.md` item ids this claim relies on |
| `notes` | string | Seeds unstated, best-vs-mean unclear, digitized from figure, ... |

Examples:

```json
{"id":"C-01","tier":"central","statement":"ResNet-56 + label smoothing reaches 93.8% top-1 on CIFAR-10 test","type":"quantitative","metric":"top1_accuracy","dataset":"CIFAR-10 test","reported":{"value":93.8,"unit":"%","uncertainty":null,"aggregation":"mean","n_runs":3,"source":"Table 1 r2"},"risk":"medium","depends_on":[],"spec_refs":["H-1","H-2","L-1"],"notes":"per-seed values in tables/table1_results.csv"}
{"id":"C-03","tier":"central","statement":"Label smoothing improves top-1 by 0.8 pt over baseline","type":"comparative","metric":"top1_accuracy","dataset":"CIFAR-10 test","comparison":{"baseline":"ResNet-56","direction":">","margin":0.8,"test":null,"p":null},"reported":{"value":0.8,"unit":"pt","uncertainty":null,"aggregation":"mean","n_runs":3,"source":"Abstract; Table 1"},"risk":"medium","depends_on":["C-01","C-02"],"spec_refs":["L-1"],"notes":"no significance test reported"}
```

## method-spec.md

The paper reverse-engineered into a specification that code can be compared
against item by item. Give every item an id; the code audit's conformance matrix
and the reconstruction's `TRACE.md` both key on these ids.

```markdown
# Method spec: <paper-id>

## Architecture (A-*)
| id | component | spec (shapes, layers, connections) | source | status |
| A-1 | backbone | ResNet-56, 3 stages x 9 basic blocks, widths 16/32/64 | S3, Fig 2 | stated |
Shape walk: input (B,3,32,32) -> stage1 (B,16,32,32) -> ... -> logits (B,10)

## Equations / losses / operators (L-*)
| id | eq | LaTeX | symbols defined? | implements | source |
| L-1 | eq1 | \mathcal{L} = -\sum_k \tilde y_k \log p_k | yes | loss | S2 |

## Hyperparameters (H-*)
| id | name | value | source | status: stated / derived / unspecified |

## Algorithm (P-*)
| id | step | source (Alg N line k / section) |

## Data (D-*)
| id | dataset, version | split and sizes | preprocessing / augmentation | source |

## Evaluation protocol (E-*)
| id | metric definition | split | aggregation (best/mean over n) | checkpoint selection rule | source |

## Statistical analysis (S-*)
| id | test / interval | n | correction | source |

## Compute and environment (X-*)
| id | hardware, run time, framework/version claimed | source |
```

`status` is `stated` (with a source), `derived` (follows unambiguously from stated
items; show the derivation), or `unspecified` (goes to `assumptions.md`). The
checkpoint-selection rule (E-*) is the most often unspecified item that matters;
always fill it in, even if only as `unspecified`.

For finding these items in a paper, see `extraction-patterns.md`.

## assumptions.md

Every detail the paper leaves out that an implementation needs.

```markdown
| id  | spec ref | what is unspecified | value used | basis | leverage |
|-----|----------|---------------------|------------|-------|----------|
| AS-1 | H-4 | weight init | Kaiming normal | framework default | low |
| AS-2 | E-2 | checkpoint selection | final epoch | most conservative reading | high |
```

**Leverage** is how much a central result could move if the guess is wrong:
`high | medium | low`. A paper whose central result depends on several
high-leverage unspecified details is itself a `major` reproducibility flag (not an
integrity flag).

When a repo exists, the code may answer an assumption. Record the answer with its
`file:line` and close the assumption.

## flags.jsonl schema

```json
{"id":"F-07","phase":"stats","severity":"critical","type":"integrity","title":"Reported mean not achievable for n=17",
 "locations":["Table 3 r2"],"evidence":"3.24*17=55.08; achievable 55/17=3.235, 56/17=3.294",
 "claims":["C-04"],"benign_explanations":["n differs from stated (exclusions)","typo"],
 "resolution":"Ask authors for per-group n; check supplementary data","status":"open"}
```

`type`: `integrity | methodology | reproducibility | reporting`, defined in
`verdicts-and-rating.md`. `status`: `open | resolved | withdrawn`. Withdraw a flag (keep the record) when
a later check explains it. Severity definitions are in `SKILL.md`.
