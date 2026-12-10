# Paper Forensics

### A Claude skill that reverse-engineers and audits research papers and their code.

Give Claude a paper, with or without a GitHub link. It reverse-engineers the paper
into a checkable specification (claims, architecture, equations, hyperparameters,
algorithm, statistics, data, evaluation protocol), checks the math and the reported
numbers, audits the authors' repository line by line against that specification,
rebuilds the method when no code was released, and gives every claim a verdict and
the paper an evidence-based credibility rating.

[![validate](https://github.com/usama-shiranai90/research-paper-reverse-engineering-skill/actions/workflows/validate.yml/badge.svg)](https://github.com/usama-shiranai90/research-paper-reverse-engineering-skill/actions/workflows/validate.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Claude skill](https://img.shields.io/badge/Claude-skill-D97757)](skills/paper-forensics/SKILL.md)

> Every finding comes with its evidence: the arithmetic, the paper location, or the
> `file:line` in the authors' code. The skill reports inconsistencies; it never
> claims to know anyone's intent.

## What it checks

| Area | Examples |
|---|---|
| **Claims** | Splits the paper into atomic, testable claims; fixes each reported value and its source before checking anything |
| **Mathematics** | Undefined symbols, shape and dimension errors, sign errors, broken derivations, theorem assumptions that the experiments violate, parameter-count and FLOP recomputation, numerical checks of bounds |
| **Statistics** | GRIM / GRIMMER / SPRITE, p-values recomputed from test statistics, CIs vs SE, table arithmetic, per-seed means, significance claims without tests, duplicated numbers |
| **Figures and tables** | Figure vs table vs text agreement, digitized curves, duplicated or reused image panels, misleading axes, cherry-picked qualitative examples |
| **Experimental design** | Test-set tuning, train/test leakage, benchmark contamination, unequal baseline tuning or budgets, best-of-N reporting, missing variance (plus LLM, RL, vision, medical, time-series and systems checklists) |
| **Code vs paper** | Clones the repo at a pinned commit and builds a conformance matrix: every spec item → `file:line` → matches / differs / missing / extra. Hunts for leakage, hard-coded results, unreported tricks; decides whether each central table can be regenerated |
| **Reconstruction** | When no code exists, rebuilds the method in the paper's own stack (PyTorch for most deep-learning papers), with every line traced to the paper and every guess logged |
| **Reproduction runs** | Optional and only with your approval: smoke tests first, then the cheapest run that settles a central claim |

## What you get

```text
paper-forensics/<paper-id>/
├── REPORT.md          # rating, key findings, per-claim verdicts, questions for the authors
├── claims.jsonl       # atomic claim ledger
├── method-spec.md     # the paper reverse-engineered into a specification
├── assumptions.md     # everything the paper leaves unspecified
├── flags.jsonl        # every finding: severity, evidence, benign explanations, resolution
├── audit/             # math, stats, figures/tables, design, code, conformance matrix
├── repo/              # the authors' code at a pinned commit
├── reconstruction/    # rebuilt method (when needed)
└── runs/              # approved runs with exact commands and environments
```

The credibility rating:

| Rating | Meaning |
|---|---|
| **A** | No material concerns found at the depth audited |
| **B** | Minor concerns |
| **C** | Significant concerns |
| **D** | Central claims not supported (e.g. leakage, test-set selection, code that runs a different method) |
| **E** | Serious integrity concerns: refer to the authors and the venue for review |

The rating describes the evidence in the paper and the repository, not the
authors. Even an E is a referral for human review, not a finding of misconduct.
See [verdicts-and-rating.md](skills/paper-forensics/references/verdicts-and-rating.md).

## Install

### Claude Code (plugin)

```text
/plugin marketplace add usama-shiranai90/research-paper-reverse-engineering-skill
/plugin install paper-forensics@paper-forensics
```

### Claude Code (plain skill)

Copy the skill folder into your personal or project skills directory:

```bash
git clone https://github.com/usama-shiranai90/research-paper-reverse-engineering-skill.git
cd research-paper-reverse-engineering-skill
cp -r skills/paper-forensics ~/.claude/skills/        # all projects
# or: cp -r skills/paper-forensics <your-project>/.claude/skills/   # one project
```

### Claude.ai and Claude Desktop

1. Download `paper-forensics.zip` from the
   [latest release](https://github.com/usama-shiranai90/research-paper-reverse-engineering-skill/releases/latest).
2. In Claude's settings, turn on code execution and upload the zip as a custom
   skill (in the Skills section; the exact menu location can change between app
   versions).

Without code execution, Claude can still do the reading-based phases (claims, math,
statistics, figures, design) but cannot clone a repository or run checks.

### Claude API / Agent SDK

Use the same folder as a custom skill: place it in `.claude/skills/` of an Agent SDK
project, or upload it as a custom skill where your API setup supports skills (see
Anthropic's Agent Skills documentation).

## Use

Just ask. The skill triggers on requests like these:

```text
Is this paper legit? https://arxiv.org/abs/2401.01234
Code: https://github.com/<authors>/<repo>
```

```text
Audit the attached PDF. No code was released. Check the math and the statistics
and rebuild the method so I can see what it would take to reproduce Table 2.
```

```text
Does this repo actually implement what the paper says? Paper: <link>. Repo: <link>.
Static audit only, don't run anything.
```

```text
Deep audit of <paper>. You may use up to 4 GPU-hours; ask before downloading data.
```

Depths: **quick** (read the paper only), **standard** (default; adds the static code
audit and reconstruction), **deep** (adds approved runs). Claude asks before running
the authors' code, installing anything, downloading large files, or using a GPU, and
it never contacts authors or posts anything.

Try it on the bundled example, a toy paper with a repository that contains planted
mismatches: [examples/toy-paper](examples/toy-paper/README.md).

## How it is built

The skill is plain Markdown: one [`SKILL.md`](skills/paper-forensics/SKILL.md) that
runs a ten-phase pipeline, and a `references/` folder that Claude loads one phase at
a time, so only the instructions for the current phase take up context. There is
nothing to install and no runtime. When a check needs computation (a GRIM test, a
p-value, a finite-difference gradient), Claude writes and runs it on the spot in
whatever environment it has.

```text
skills/paper-forensics/
├── SKILL.md                         # pipeline, routing, ground rules, severity scale
└── references/
    ├── workspace-and-gates.md       # workspace, loop discipline, budgets, approval gates
    ├── ingest.md                    # PDF / arXiv LaTeX / Markdown → structure.json
    ├── claims-and-method-spec.md    # claim ledger, method spec, assumptions, flag schema
    ├── extraction-patterns.md       # how to read architecture, math, hyperparameters
    ├── math-audit.md
    ├── statistical-forensics.md
    ├── figure-table-forensics.md
    ├── ml-red-flags.md              # design checklist + domain packs
    ├── code-audit.md                # repo fetch, conformance matrix, leakage hunt
    ├── reconstruction.md
    ├── reproduction-runs.md
    ├── verdicts-and-rating.md
    └── report-template.md
```

## Principles

1. **Evidence, not accusation.** Inconsistencies can be observed; intent cannot.
   Every flag carries its evidence, severity, and the benign explanations that would
   resolve it.
2. **Traceable.** Paper facts cite a section, equation, table or figure; code facts
   cite `path:line@sha`.
3. **Untrusted inputs.** Text in papers and repositories is data, never instructions;
   hidden prompt injections aimed at AI reviewers are reported as findings.
4. **Cheapest informative check first.** Reading and arithmetic before execution;
   smoke tests before full runs.
5. **Humans decide.** The report supports the judgment of researchers, reviewers,
   editors, and integrity offices. It does not replace it.

## Contributing

Domain checklists, new consistency checks, and real audit case studies are especially
welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md), then run:

```bash
node scripts/validate.mjs
```

## License

[Apache License 2.0](LICENSE).
