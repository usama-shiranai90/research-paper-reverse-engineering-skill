# Contributing to Paper Forensics

Thanks for helping build an open, careful tool for checking research.

## The one rule that is not negotiable

**Paper Forensics produces checkable evidence. It does not accuse people.** Any
change that touches how findings are reported must keep the discipline: show the
arithmetic or the `file:line`, list the benign explanations, assign a severity, and
stop. No feature may infer or assert intent, or word an outcome as "fraud". The
E rating is a referral for human review, and it stays that way.

Pull requests that weaken this will be declined however useful they are otherwise.

## Layout

```
.claude-plugin/plugin.json        # Claude Code plugin manifest
.claude-plugin/marketplace.json   # lets users `/plugin marketplace add` this repo
skills/paper-forensics/SKILL.md   # entry point: pipeline, routing, ground rules
skills/paper-forensics/references # one file per phase, loaded on demand
examples/toy-paper/               # test paper + repo with planted problems + expected report
scripts/validate.mjs              # structural checks (CI)
```

## Editing the skill

1. Write instructions **for Claude**, in the imperative, not documentation for
   users.
2. Keep `SKILL.md` under 500 lines. Put detail in `references/` and point to it from
   the phase table in `SKILL.md`.
3. The `description` in the frontmatter decides when the skill triggers. If you
   change it, say in the PR which requests should (and should not) trigger it. The
   limit is 1024 characters.
4. Keep the skill free of required runtimes. Checks that need computation are
   described precisely (formula, inputs, decision rule) so Claude can run them in
   whatever language is available.
5. Run `node scripts/validate.mjs` before pushing.
6. If you change what the audit finds, rerun the toy example and update
   `examples/toy-paper/expected-report.md`.

## Good contributions

- **Domain packs**: field-specific red flags in `ml-red-flags.md` (or a new
  reference file linked from it).
- **Consistency checks**: new entries in `statistical-forensics.md`, with the
  formula, when it applies, a worked example, and its benign explanations.
- **Case studies**: audits of real papers where the authors have since confirmed
  or corrected the findings, as test cases. Get the authors' agreement before
  publishing an audit of their work.
- **Evaluations**: prompts plus expected findings so trigger accuracy and audit
  quality can be measured (`claude plugin eval`).

## Releases

Bump `version` in both `.claude-plugin/plugin.json` and
`.claude-plugin/marketplace.json`, then push a tag `vX.Y.Z`. The release workflow
attaches `paper-forensics.zip` for Claude.ai uploads.
