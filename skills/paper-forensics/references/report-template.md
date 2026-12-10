# Phase 10: REPORT.md template

The report is for a researcher, reviewer, or editor who has not seen the
workspace. Lead with what they need to decide; link everything else. Use neutral,
quantitative language throughout. Keep it to about 2–5 pages; detail lives in
`audit/` and is linked.

```markdown
# Paper Forensics report: <short title>

**Paper:** <full title>, <authors>, <venue year>. <arXiv/DOI link>, version audited: <v>
**Code:** <repo URL> @ `<sha>` (<date cloned>) | none released | promised but not found
**Depth:** quick | standard | deep. <one line on what was and was not done>
**Date:** <YYYY-MM-DD>. Produced with the paper-forensics skill; all findings are
evidence for human review.

## Summary

**Rating: <A–E> — <label>**

<2–4 sentences: what the paper claims, what held up, what did not, and the single
most important caveat.>

**Most consequential findings**
1. <F-id, severity: one-sentence statement with location>
2. ...
3. ...

**What would change this rating:** <specific files, clarifications, or runs>

## Claims

| Claim | Tier | Reported | Verdict | Confidence | Key evidence |
|---|---|---|---|---|---|
| C-01 | central | 93.8% (T1) | SUPPORTED | medium | conformance L-1, stats T1 |

## The method, reverse-engineered

<A short narrative of the method as specified: architecture, objective,
algorithm, data, evaluation. Link `method-spec.md`. Count of spec items:
stated / derived / unspecified, and the high-leverage unspecified ones.>

## Findings by area

### Mathematics
<status per central equation, derivation, theorem; flags>

### Statistics and reported numbers
<checks run, results, flags with arithmetic>

### Figures and tables
<what was read and compared; flags>

### Experimental design
<red-flag checklist summary; flags>

### Code vs paper
<repo summary; conformance counts: matches / differs / missing / extra;
regenerability of each central table; flags with path:line@sha>

### Reproduction runs
<only if run: plan, costs, results vs reported, attribution of gaps>

## All flags

| ID | Severity | Type | Area | Title | Location | Claims | Benign explanations | Resolution |
|---|---|---|---|---|---|---|---|---|

## Questions for the authors

<Numbered, specific, answerable questions that would resolve open flags. Phrase
them as questions ("Which split was used to select the checkpoint reported in
Table 2?"), not as accusations.>

## Limitations of this audit

<What was not checked and why; assumptions made; tools unavailable; anything that
lowers confidence.>

## Appendix: artifacts

Links to `claims.jsonl`, `method-spec.md`, `assumptions.md`, `flags.jsonl`,
`audit/*`, `reconstruction/`, `runs/`.
```

## Chat summary

After writing the report, give the user, in chat:

- the rating and depth;
- the three most consequential findings, one line each;
- the path to `REPORT.md`;
- the suggested next step (usually: send the questions to the corresponding
  author; for an E rating, also the venue's or journal's research-integrity
  contact, through their official process).

## Language rules

- Describe artifacts, not people: "Table 3 reports a mean that is not achievable
  for n=17", not "the authors misreported".
- Put the arithmetic or the `path:line` next to every claim of inconsistency.
- State benign explanations next to the flag, not in a footnote.
- No adjectives that imply intent (sloppy, suspicious, deceptive, fake).
