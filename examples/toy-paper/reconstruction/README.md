# Toy-paper reconstruction (example output)

This is an illustrative example of what `method-reconstruction` produces: a small,
runnable, **traceable** Python reconstruction of `../paper.md`.

- `config.yaml` — every hyperparameter tagged `stated` (with source) or `assumed`
- `model.py` — ResNet-56 for CIFAR (architecture from the Method section)
- `losses.py` — label-smoothing cross-entropy (the paper's displayed equation);
  `python losses.py` runs a unit check that it reduces to plain CE at ε=0
- `data.py`, `train.py`, `eval.py` — data, the training loop, and the top-1 metric
- `TRACE.md` — the paper ↔ code map

Run the near-free smoke test (downloads CIFAR-10, 1 epoch, ~20 batches):

```bash
pip install -r requirements.txt
python losses.py            # verify the loss translation
python train.py --smoke     # exercise the whole pipeline
```

Full reproduction (all seeds, 200 epochs) is what the planning + run phases schedule
against a compute budget; the expected outcome is baseline ≈ 93.0% and
+label-smoothing ≈ 93.8% (mean over seeds).
