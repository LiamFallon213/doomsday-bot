"""Join simulation runs into one data file: rows for the same case are averaged by how many games each has.

    python research/merge.py out.csv games.csv boards1.csv boards2.csv ...
"""
import csv
import sys

rows, head = {}, None
for path in sys.argv[2:]:
    for r in csv.reader(open(path)):
        if r[0] == "family":
            head = r
            continue
        key, n, vals = (r[0], r[1], r[3]), int(r[2]), [float(x) for x in r[4:]]
        if key in rows:
            m, old = rows[key]
            rows[key] = (m + n, [(a * m + b * n) / (m + n) for a, b in zip(old, vals)])
        else:
            rows[key] = (n, vals)
with open(sys.argv[1], "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(head)
    for (family, scenario, turns), (n, vals) in rows.items():
        out.writerow([family, scenario, n, turns, *(f"{v:.2f}" for v in vals[:3]), *(f"{v:.4f}".rstrip("0").rstrip(".") or "0" for v in vals[3:])])
print(len(rows), "rows")
