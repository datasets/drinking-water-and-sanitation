"""Download the World Bank's drinking water and sanitation indicators (from the WHO/UNICEF JMP) and its population figures.
    python3 scripts/fetch.py        (standard library only)

Writes archive/values.csv (one row per place and year, values as served), archive/countries.json (names and regions)
and archive/sources.json (address, size, hash and licence of each indicator). Stops if an indicator is no longer CC BY 4.0.
"""
import csv, datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
API = "https://api.worldbank.org/v2/"
SHARES = ["SH.H2O.SMDW", "SH.H2O.BASW", "SH.STA.SMSS", "SH.STA.BASS", "SH.STA.ODFC"]
INDICATORS = [f"{s}{a}.ZS" for s in SHARES for a in ("", ".UR", ".RU")] + ["SP.POP.TOTL", "SP.URB.TOTL", "SP.RUR.TOTL"]
GROUPS = {"WLD", "SSF", "SAS", "MEA", "ECS", "EAS", "LCN", "NAC"}  # the world and the World Bank's seven regions
FIRST = 2000


def get(url):
    """Return the body and its JSON; retry network errors and half-served answers, then fail loudly."""
    for attempt in range(1, 9):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=45) as r:
                body = r.read()
            return body, json.loads(body)
        except Exception as e:  # noqa: BLE001
            if attempt == 8:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(3 * attempt)


ARCHIVE.mkdir(exist_ok=True)
_, d = get(API + "country?format=json&per_page=500")
if len(d) != 2 or d[0]["pages"] != 1:
    raise SystemExit("fetch: the country list isn't the single page expected")
countries = [{"code": c["id"], "name": c["name"].strip(), "region": c["region"]["value"].strip()} for c in d[1]]
keep = {c["code"] for c in countries if c["region"] != "Aggregates"} | GROUPS
(ARCHIVE / "countries.json").write_text("[\n" + ",\n".join(json.dumps(c, ensure_ascii=False) for c in countries if c["code"] in keep) + "\n]\n")

values, files = {}, []
for i in INDICATORS:
    _, m = get(f"{API}sources/2/series/{i}/metadata?format=json")
    meta = {x["id"]: x["value"] for x in m["source"][0]["concept"][0]["variable"][0]["metatype"]}
    if meta.get("License_Type") != "CC BY-4.0":
        raise SystemExit(f"fetch: {i}: the licence is now {meta.get('License_Type')!r}, not CC BY-4.0")
    url = f"{API}country/all/indicator/{i}?format=json&per_page=30000&date={FIRST}:{datetime.date.today().year}"
    body, d = get(url)
    if len(d) != 2 or d[0]["pages"] != 1:
        raise SystemExit(f"fetch: {i} isn't the single page expected: {str(d)[:200]}")
    n = 0
    for r in d[1]:
        if r["value"] is not None and r["countryiso3code"] in keep:
            key = r["countryiso3code"], int(r["date"])
            if i in values.setdefault(key, {}):
                raise SystemExit(f"fetch: {i}: {key} appears twice")
            values[key][i] = r["value"]
            n += 1
    files.append({"indicator": i, "name": meta["IndicatorName"], "licence": meta["License_Type"], "licenceUrl": meta["License_URL"],
                  "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "updatedByWorldBank": d[0]["lastupdated"], "valuesKept": n})
    print(i, n, flush=True)
with open(ARCHIVE / "values.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["code", "year"] + INDICATORS)
    w.writerows([c, y] + [v.get(i, "") for i in INDICATORS] for (c, y), v in sorted(values.items()))
(ARCHIVE / "sources.json").write_text(json.dumps({"retrieved": datetime.date.today().isoformat(), "userAgent": UA,
    "note": "values.csv keeps countries, the world and the seven World Bank regions", "files": files}, indent=2) + "\n")
