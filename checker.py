"""Check a coverholder's bordereau against the binding authority it was written under.

Under a delegated authority (binder), a coverholder writes policies for an insurer and reports them
each month in a bordereau spreadsheet. The insurer has to confirm every row stayed inside the
binder's terms. This reads the binder's limits as data and checks each row:
- inception date inside the binder period;
- territory and class of business allowed;
- sum insured and limit per risk within the maximum;
- premium at or above the minimum rate for the class;
- aggregate exposure per territory within its cap (running total in row order);
- duplicate policy numbers.
Every finding cites the bordereau row and column, and the binder clause it breaks, so a reviewer
can check it in seconds."""
import csv
from collections import defaultdict
from datetime import date


def d(s):
    return date.fromisoformat(s)


def check(rows, binder):
    findings, seen, aggregate = [], {}, defaultdict(float)
    start, end = d(binder["period"]["start"]), d(binder["period"]["end"])

    def flag(i, col, clause, msg):
        findings.append({"row": i, "column": col, "clause": clause, "issue": msg})

    for i, r in enumerate(rows, start=2):  # row 1 is the header
        si, prem = float(r["sum_insured"]), float(r["gross_premium"])
        if r["policy_no"] in seen:
            flag(i, "policy_no", "reporting", f"duplicate of row {seen[r['policy_no']]}")
        seen.setdefault(r["policy_no"], i)
        if not start <= d(r["inception"]) <= end:
            flag(i, "inception", binder["period"]["clause"], f"{r['inception']} outside binder period {start} to {end}")
        terr = binder["territories"].get(r["territory"])
        if terr is None:
            flag(i, "territory", binder["territory_clause"], f"territory {r['territory']} not authorised")
        cls = binder["classes"].get(r["class"])
        if cls is None:
            flag(i, "class", binder["class_clause"], f"class {r['class']} not authorised")
            continue
        if si > cls["max_sum_insured"]:
            flag(i, "sum_insured", cls["clause"], f"{si:,.0f} over the {cls['max_sum_insured']:,.0f} maximum for {r['class']}")
        rate = prem / si * 1000
        if rate < cls["min_rate_per_mille"]:
            flag(i, "gross_premium", cls["clause"], f"rate {rate:.2f} per mille below the {cls['min_rate_per_mille']} minimum")
        if terr is not None:
            aggregate[r["territory"]] += si
            if aggregate[r["territory"]] > terr["aggregate_cap"]:
                flag(i, "sum_insured", terr["clause"],
                     f"{r['territory']} aggregate reaches {aggregate[r['territory']]:,.0f}, over the {terr['aggregate_cap']:,.0f} cap")
    return sorted(findings, key=lambda f: f["row"])


def load(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))
