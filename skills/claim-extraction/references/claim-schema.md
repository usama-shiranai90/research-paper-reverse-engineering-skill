# Claim ledger schema (`claims.jsonl`)

One JSON object per line. Fields marked * are required.

| Field | Type | Meaning |
|---|---|---|
| `id` * | string | Stable id, `C-01`, `C-02`, … Used everywhere downstream. |
| `tier` * | enum | `central` \| `supporting` \| `ancillary`. |
| `statement` * | string | The atomic claim, one metric / one condition. |
| `metric` | string | Machine name of the metric, e.g. `top1_accuracy`, `bleu`, `wall_clock_s`. |
| `dataset` | string | Dataset + split, e.g. `CIFAR-10 test`. |
| `reported` | object | `{value, unit, uncertainty, source}`. `uncertainty` is null if the paper gives none. `source` cites `structure.json` (`Table 2 r3`, `eq7`, `S4.1`). |
| `comparison` | object | For relative claims: `{baseline, direction, margin}`, e.g. `{"baseline":"B","direction":">","margin":3.1}`. |
| `repro_risk` * | enum | `low` \| `medium` \| `high` \| `blocked`. |
| `depends_on` | array | Claim ids that must be reproduced first (e.g. an ablation depends on the base result). |
| `artifacts_needed` | array | e.g. `["ImageNet-1k","pretrained-ViT-B"]`. |
| `notes` | string | Anything unstated: seeds, augmentation, "best vs mean". |

## Worked examples

Quantitative, code released:
```json
{"id":"C-01","tier":"central","statement":"Method reaches 76.1% top-1 on ImageNet with ResNet-50","metric":"top1_accuracy","dataset":"ImageNet-1k val","reported":{"value":76.1,"unit":"%","uncertainty":null,"source":"Table 1 r2"},"repro_risk":"blocked","depends_on":[],"artifacts_needed":["ImageNet-1k"],"notes":"single run; dataset large — check budget"}
```

Comparative ablation:
```json
{"id":"C-05","tier":"supporting","statement":"Removing the gating module drops accuracy by 3.0 pt","metric":"top1_accuracy","dataset":"CIFAR-100 test","comparison":{"baseline":"full model","direction":"<","margin":3.0},"reported":{"value":3.0,"unit":"pt","uncertainty":null,"source":"Table 4"},"repro_risk":"medium","depends_on":["C-02"],"notes":"ablation; needs same training recipe as C-02"}
```

Qualitative:
```json
{"id":"C-08","tier":"supporting","statement":"Feature-rank stays constant across tasks (no plasticity collapse)","metric":"effective_rank","dataset":"continual-CIFAR","reported":{"value":null,"unit":null,"uncertainty":null,"source":"Figure 3"},"repro_risk":"high","depends_on":["C-06"],"notes":"read off a figure; digitize the curve to compare"}
```

## Grain guidance

- One row of a results table is usually one claim.
- A multi-series figure is usually several claims (one per series/condition).
- "SOTA" or "significantly better" in prose is a claim about a **margin** — encode
  the margin, and if the paper gives none, mark `repro_risk` up and note it.
