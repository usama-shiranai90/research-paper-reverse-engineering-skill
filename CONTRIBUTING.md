# Contributing to Awesome Reproducibility

Thanks for helping build an open, honest reproduction toolkit. Contributions of
skills, ingest backends, domain packs, and eval sets are all welcome.

## The one non-negotiable principle

**Awesome Reproducibility produces careful, checkable evidence and helps reproduce honest work. It
does not accuse people.** Any contribution to `discrepancy-analysis` (or anything that
touches how we report mismatches) must keep the discipline: state the arithmetic, list
the benign explanations, classify the outcome, and stop. No feature should infer or
assert intent, and none should tally anomalies into a verdict of misconduct. Serious
concerns get routed to a venue's or journal's proper channels by a human.

PRs that weaken this will be declined regardless of how useful they otherwise are.

## Repository layout

```
.claude-plugin/plugin.json     # manifest
agents/                        # orchestrator agent(s)
skills/<name>/SKILL.md         # one skill per directory
skills/<name>/references/      # progressive-disclosure detail loaded on demand
.github/workflows/validate.yml # CI: structure + frontmatter checks
```

## Adding or editing a skill

1. One skill per directory under `skills/`, each with a `SKILL.md`.
2. Frontmatter needs `name` and `description`. The description is the trigger — write
   it third-person and specific, naming the phrases a user would actually say. It's
   fine to be a little "pushy" so the skill isn't under-triggered.
3. Keep `SKILL.md` bodies lean (aim under ~500 lines); push detailed schemas, format
   specs, and long examples into `references/` and point to them from the body.
4. Write skill bodies as imperative instructions **for Claude**, not documentation for
   the end user.
5. Run the validator locally before pushing:
   ```bash
   python3 scripts/validate_plugin.py
   ```

## Good first contributions

- **Ingest backends** — better Markdown table/figure resolution, LaTeX-source
  parsing, PDF→MD conversion quality, SVG label extraction.
- **Domain packs** — within CS/ML/math, claim patterns and reconstruction detail
  differ by subfield (vision, NLP/LLMs, reinforcement learning, generative models,
  theory/optimization, systems). Add `references/<subfield>.md` rather than branching
  the core.
- **More consistency checks** in `discrepancy-analysis/references/integrity-checks.md`
  — same reporting discipline as above.
- **Eval sets** — realistic prompts + known outcomes so skill triggering and quality
  can be measured (see the skill-creator eval harness).

## Pull requests

- One focused change per PR; explain what and why.
- If you touch a skill's `description`, note how it affects triggering.
- CI must pass (plugin structure + frontmatter validation).
