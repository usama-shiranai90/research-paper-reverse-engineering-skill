import glob
import json
import sys
from collections import defaultdict

runs = defaultdict(list)
for path in glob.glob(f"{sys.argv[1]}/*.json"):
    r = json.load(open(path))
    runs[r["config"]].append(r["top1"])

for name, accs in sorted(runs.items()):
    print(f"{name}: mean top-1 {sum(accs) / len(accs):.1f} over {len(accs)} seeds")
