"""Print the figures quoted in README.md, datapackage.json, the chart titles and the promotion pack, from data/.
    python3 scripts/facts.py
"""
import csv, pathlib

DATA = pathlib.Path(__file__).resolve().parent.parent / "data"


def load(name, key):
    return {(r[key], int(r["year"]), r["area"]): {k: float(v) if v else None for k, v in r.items() if k.endswith("_pct") or k == "population"} for r in csv.DictReader(open(DATA / name))}


C, R = load("drinking-water-and-sanitation.csv", "country"), load("regions.csv", "region")
LAST = max(y for _, y, _ in R)
SW, BW, SS, BS, OD = "safely_managed_water_pct", "at_least_basic_water_pct", "safely_managed_sanitation_pct", "at_least_basic_sanitation_pct", "open_defecation_pct"
m = lambda v, pct: round(v["population"] * pct / 1e8, 1)  # millions of people
print("WORLD")
for y in (2000, 2015, LAST):
    v = R["World", y, "total"]
    print(y, {k: v[k] for k in (SW, BW, SS, BS, OD)}, "| millions: no toilet", m(v, v[OD]), "| no safely managed water", m(v, 100 - v[SW]), "| below basic water", m(v, 100 - v[BW]), "| no safely managed sanitation", m(v, 100 - v[SS]))
for a in ("urban", "rural"):
    v = R["World", LAST, a]
    print(LAST, a, {k: v[k] for k in (SW, BW, SS, OD)}, "millions with no toilet", m(v, v[OD]))
print("\nNO TOILET: year, %, millions, population in millions")
for n, D in (("India", C), ("Nigeria", C), ("Niger", C), ("Chad", C)) + tuple((r, R) for r in dict.fromkeys(k[0] for k in R)):
    print(n, [(y, D[n, y, "total"][OD], m(D[n, y, "total"], D[n, y, "total"][OD]), round(D[n, y, "total"]["population"] / 1e6)) for y in (2000, 2010, 2020, LAST)])
P = {(r["place"], int(r["year"])): float(r["people_millions"]) for r in csv.DictReader(open(DATA / "no-toilet-people.csv"))}
print("world, sum of the regions", {y: P["World", y] for y in (2000, 2001, 2002, 2010, 2020, LAST)})
fall = {p: round(P[p, 2000] - P[p, LAST], 1) for p in ("World", "India", "Sub-Saharan Africa", "Rest of the world")}
print("fall since 2000", fall, "India's part %.0f%%" % (100 * fall["India"] / fall["World"]))
s = [(v, y) for (p, y), v in P.items() if p == "Sub-Saharan Africa"]
print("Sub-Saharan Africa, lowest and highest", min(s), max(s), "| rest of the world 2000 and", LAST, P["Rest of the world", 2000], P["Rest of the world", LAST])
now = [(p, v) for (p, y, a), v in C.items() if y == LAST and a == "total" and v[OD] is not None]
print("highest shares", sorted(((v[OD], p) for p, v in now), reverse=True)[:6])
print("most people", sorted(((m(v, v[OD]), p) for p, v in now), reverse=True)[:6])
b = sorted((v[BW], p) for (p, y, a), v in C.items() if y == LAST and a == "total" and v[BW] is not None)
print("\nAT LEAST BASIC WATER", LAST, len(b), "places; lowest", b[:16])
print("\nCOVERAGE", len({p for p, _, _ in C}), "places")
for k in (SW, SS):
    v = [v["population"] for (p, y, a), v in C.items() if y == LAST and a == "total" and v[k] is not None]
    print(k, LAST, len(v), "places, %.0f%% of the world's people" % (100 * sum(v) / R["World", LAST, "total"]["population"]))
print("China", LAST, C["China", LAST, "total"][SW])
print("no at-least-basic water figure in", LAST, [(p, max([y for (q, y, a), v in C.items() if q == p and a == "total" and v[BW] is not None], default=None)) for p in sorted({p for p, _, _ in C}) if (p, LAST, "total") not in C or C[p, LAST, "total"][BW] is None])
