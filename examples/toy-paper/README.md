# Toy example: paper + repo with planted problems

A tiny, fictional paper with its "released code", for trying the skill and for
checking that a change to the skill still finds what it should.

- `paper.md`: text, one equation, a results table, a figure link, a code link
- `figures/fig1_curve.svg`: a vector figure (values readable from coordinates)
- `tables/table1_results.csv`: per-seed values behind Table 1
- `repo/`: the authors' code, with planted paper/code mismatches
- `expected-report.md`: what a standard-depth audit should find

Try it in Claude Code from the repository root:

```text
Audit examples/toy-paper/paper.md and its code in examples/toy-paper/repo/.
Standard depth, do not run anything.
```

A correct run finds, at minimum: checkpoint selection on the test set, an extra
augmentation applied only to the method arm, ε = 0.2 in code vs 0.1 in the paper,
100 vs 200 epochs, and the missing `models` module. The paper's own numbers
should come out internally consistent. Expected rating: D (C is acceptable if the
run treats C-03 as partially supported and explains why).

The Python in `repo/` is the audited material, not part of the skill.
