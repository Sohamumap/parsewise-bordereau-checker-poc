import json
from checker import check, load
binder = json.load(open("data/binder.json"))
rows = load("data/bordereau_2026_11.csv")
found = check(rows, binder)
clean = len(rows) - len({f["row"] for f in found})
print(f"Bordereau Nov 2026 vs binder {binder['id']}: {len(rows)} rows, {clean} clean, {len(found)} findings\n")
for f in found:
    print(f"  row {f['row']:>2} [{f['column']}] {f['issue']}  <- {f['clause']}")
