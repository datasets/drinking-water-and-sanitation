"""Build data/ from archive/: drinking water and sanitation by country, region and year.
    python3 scripts/build.py        (standard library only)
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST = 2000
AREAS = {"total": ("", "SP.POP.TOTL"), "urban": (".UR", "SP.URB.TOTL"), "rural": (".RU", "SP.RUR.TOTL")}
SHARES = {"safely_managed_water_pct": "SH.H2O.SMDW", "at_least_basic_water_pct": "SH.H2O.BASW", "safely_managed_sanitation_pct": "SH.STA.SMSS",
          "at_least_basic_sanitation_pct": "SH.STA.BASS", "open_defecation_pct": "SH.STA.ODFC"}
SW, BW, SS, BS, OD = SHARES
GROUPS = {"WLD": "World", "SSF": "Sub-Saharan Africa", "SAS": "South Asia", "MEA": "Middle East, North Africa, Afghanistan and Pakistan",
          "ECS": "Europe and Central Asia", "EAS": "East Asia and Pacific", "LCN": "Latin America and the Caribbean", "NAC": "North America"}


def stop(msg):
    raise SystemExit("build: " + msg)


def show(x):
    return "" if x is None else f"{x:.2f}"


def write(file, head, rows):
    with open(ROOT / "data" / file, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)
    print(file, len(rows))


info = {c["code"]: c for c in json.load(open(ROOT / "archive" / "countries.json"))}
D = {}
for r in csv.DictReader(open(ROOT / "archive" / "values.csv")):
    for area, (suffix, pop) in AREAS.items():
        v = {k: float(r[f"{i}{suffix}.ZS"]) if r[f"{i}{suffix}.ZS"] else None for k, i in SHARES.items()}
        if all(x is None for x in v.values()):
            continue
        where = r["code"], int(r["year"]), area
        if where in D:
            stop(f"{where}: twice")
        if any(x is not None and not -1e-6 <= x <= 100 + 1e-6 for x in v.values()):
            stop(f"{where}: a share is outside 0 to 100: {v}")
        for low, high in ((SW, BW), (SS, BS)):
            if v[low] is not None and v[high] is not None and v[low] > v[high] + 0.05:
                stop(f"{where}: {low} is more than {high}")
        if (v[BS] or 0) + (v[OD] or 0) > 100.05:
            stop(f"{where}: basic sanitation and open defecation add up to more than 100")
        v["population"] = float(r[pop]) if r[pop] else None
        if v["population"] is None:
            stop(f"{where}: no population")
        D[where] = v
years = sorted({y for _, y, _ in D})
LAST = years[-1]
if years != list(range(FIRST, LAST + 1)) or LAST < 2024:
    stop(f"unexpected years {years}")
places = {c for c, _, _ in D} - set(GROUPS)
if len(places) < 210:
    stop(f"only {len(places)} countries and territories")
for c in GROUPS:
    if any((c, y, "total") not in D or D[c, y, "total"][k] is None for y in (FIRST, LAST) for k in (BW, BS, OD) if (c, y, k) != ("NAC", FIRST, BW)):  # the World Bank has none for North America before 2005
        stop(f"{GROUPS[c]}: a figure is missing in {FIRST} or {LAST}")
people = lambda c, y: D[c, y, "total"]["population"] * D[c, y, "total"][OD] / 100
for y in (FIRST, LAST):  # the seven regions must roughly add up to the world
    if abs(sum(people(c, y) for c in GROUPS if c != "WLD") / people("WLD", y) - 1) > 0.05:
        stop(f"{y}: the regions don't add up to the world")

row = lambda y, a: lambda v: [y, a, f"{v['population']:.0f}"] + [show(v[k]) for k in SHARES]
head = ["year", "area", "population"] + list(SHARES)
order = {a: i for i, a in enumerate(AREAS)}
plain = lambda c: info[c]["region"].replace(" & ", " and ").replace("America and Caribbean", "America and the Caribbean")
if bad := {plain(c) for c in places} - set(GROUPS.values()):
    stop(f"unknown regions {bad}")
write("drinking-water-and-sanitation.csv", ["country", "country_code", "region"] + head,
      [[info[c]["name"], c, plain(c)] + row(y, a)(v) for (c, y, a), v in sorted(D.items(), key=lambda i: (info[i[0][0]]["name"].lower(), order[i[0][2]], i[0][1])) if c in places])
groups = list(GROUPS)
write("regions.csv", ["region", "region_code"] + head,
      [[GROUPS[c], c] + row(y, a)(v) for (c, y, a), v in sorted(((k, v) for k, v in D.items() if k[0] in GROUPS), key=lambda i: (groups.index(i[0][0]), order[i[0][2]], i[0][1]))])

# Small tables for the charts. The number of people in the world is the sum of the seven regions, not the World Bank's world share
# times population: that share is an average of the countries with a figure, so in 2000 and 2001 it counts Russia, which has none, at the average.
REGIONS = [c for c in GROUPS if c != "WLD"]
if any((c, y, "total") not in D or D[c, y, "total"][OD] is None for c in REGIONS for y in years):
    stop("a region has a year without an open defecation figure")
rows = []
for y in years:
    n = {"World": sum(people(c, y) for c in REGIONS), "India": people("IND", y), "Sub-Saharan Africa": people("SSF", y)}
    p = {k: D[c, y, "total"]["population"] for k, c in (("World", "WLD"), ("India", "IND"), ("Sub-Saharan Africa", "SSF"))}
    for t in (n, p):
        t["Rest of the world"] = t["World"] - t["India"] - t["Sub-Saharan Africa"]
    rows += [[y, k, f"{n[k] / 1e6:.1f}", f"{100 * n[k] / p[k]:.2f}"] for k in ("World", "India", "Sub-Saharan Africa", "Rest of the world")]
write("no-toilet-people.csv", ["year", "place", "people_millions", "share_pct"], rows)
latest = sorted((D[c, LAST, "total"][BW], info[c]["name"], c) for c in places if (c, LAST, "total") in D and D[c, LAST, "total"][BW] is not None)
if len(latest) < 190:
    stop(f"only {len(latest)} countries have a drinking water figure for {LAST}")
write("basic-drinking-water-latest.csv", ["rank_from_lowest", "country", "country_code", "year", "at_least_basic_water_pct", "safely_managed_water_pct"],
      [[i, n, c, LAST, show(b), show(D[c, LAST, "total"][SW])] for i, (b, n, c) in enumerate(latest, 1)])
