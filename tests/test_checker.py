import json
from checker import check, load

B = json.load(open("data/binder.json"))
F = check(load("data/bordereau_2026_11.csv"), B)

def at(row):
    return [f["issue"] for f in F if f["row"] == row]

def test_clean_rows_have_no_findings():
    assert at(2) == [] and at(3) == []

def test_limits_and_rate():
    assert any("over the 5,000,000 maximum" in i for i in at(5))
    assert any("below the 3.0 minimum" in i for i in at(4))

def test_period_territory_class_duplicate():
    assert any("outside binder period" in i for i in at(6))
    assert any("Northern Ireland not authorised" in i for i in at(7))
    assert any("Restaurant not authorised" in i for i in at(10))
    assert any("duplicate of row 3" in i for i in at(9))

def test_aggregate_cap_running_total():
    assert any("Wales aggregate reaches 5,350,000" in i for i in at(8))

def test_every_finding_cites_a_clause():
    assert F and all(f["clause"] and f["column"] for f in F)
