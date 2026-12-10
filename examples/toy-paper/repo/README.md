# toy-label-smoothing

Code for "A Tiny Reproducible Result on CIFAR-10".

```bash
pip install -r requirements.txt
python train.py --config configs/baseline.yaml --seed 0
python train.py --config configs/ls.yaml --seed 0
python eval.py runs/
```
