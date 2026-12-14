#!/usr/bin/env python3
"""Build the filterable, sortable table page (one self-contained file).

  python3 scripts/build_table.py

Reads   cities/valencia/places.json                     (talk claims, day pass, operating)
        ACCESS_24-7.md                                  (24/7 access table; rows by # = places.json order)
        working files/research/price247_month.json      (hand-checked cheapest monthly 24/7 price; optional)
        working files/research/bike_from_arago1.json    (bike minutes from Jade's origin; optional)
        working files/research/floors_*.json            (floor claims; optional, missing = unknown)
        mocks/src/table.tpl.html                        (placeholders __ROWS_JSON__ and __META_JSON__)
Writes  mocks/table.html                                (never read back by this script)

The template is named .tpl.html on purpose: build_mocks.py globs *.template.html and needs map placeholders.
"""
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
places = json.loads((root / "cities/valencia/places.json").read_text(encoding="utf-8"))

# --- 24/7 access table -------------------------------------------------------
access = {}
for line in (root / "ACCESS_24-7.md").read_text(encoding="utf-8").splitlines():
    if not re.match(r"\| \d+ \|", line):
        continue
    f = [x.strip() for x in line.strip().strip("|").split("|")]
    if len(f) < 9:
        sys.exit(f"ACCESS_24-7.md row has {len(f)} cells: {line[:80]}")
    status = {"✓": "yes", "✓ partly": "partly", "✗": "no", "?": "unknown"}.get(f[2])
    if status is None:
        sys.exit(f"ACCESS_24-7.md row {f[0]}: unknown status {f[2]!r}")
    url = re.search(r"https?://\S+", f[6])
    access[int(f[0])] = {"status": status, "plan": f[3], "price": f[4], "hours": f[5],
                         "url": url.group(0) if url else "", "source": f[6], "quote": f[7], "date": f[8]}


# hand-checked monthly 24/7 prices (a regex over the free-text price column mixed up day passes and non-24/7 plans)
price_path = root / "working files/research/price247_month.json"
prices = json.loads(price_path.read_text(encoding="utf-8")) if price_path.exists() else {}


IVA = 0.21  # Spain's standard rate; office/coworking rental is not a reduced-rate service


def with_iva(pr):
    """Monthly price as paid: +21 % unless the source says IVA is included ('unstated' is assumed +21 %, flagged in the page)."""
    if not pr or pr.get("eur") is None:
        return None
    if pr.get("iva") not in ("plus", "incl", "unstated"):
        sys.exit(f"price247_month.json: bad or missing iva basis in {pr}")
    return pr["eur"] if pr["iva"] == "incl" else round(pr["eur"] * (1 + IVA), 2)


# --- bike times --------------------------------------------------------------
bike_path = root / "working files/research/bike_from_arago1.json"
bike = json.loads(bike_path.read_text(encoding="utf-8")) if bike_path.exists() else {"times": {}}

# --- floors -------------------------------------------------------------------
floors = {}
for fp in sorted((root / "working files/research").glob("floors_*.json")):
    for r in json.loads(fp.read_text(encoding="utf-8")):
        if r.get("value") not in ("multi", "ground_only", "upper", "unknown"):
            sys.exit(f"{fp.name}: row {r.get('n')} bad floor value {r.get('value')!r}")
        floors[r["id"]] = r

rows = []
for i, p in enumerate(places, 1):
    a = access.get(i)
    if a is None:
        sys.exit(f"ACCESS_24-7.md has no row {i} ({p['name']})")
    c = p["claims"]
    rows.append({
        "n": i, "id": p["id"], "name": p["name"], "site": p.get("website") or "", "barrio": p["barrio"],
        "address": p["address"], "operating": p["operating"]["value"],
        "operating_note": p["operating"].get("evidence", ""),
        "claims": {k: {"v": c[k]["value"], "q": c[k].get("evidence", ""), "u": c[k].get("url", ""),
                       "d": c[k].get("date_read", "")} for k in ("terrace", "own_cafe", "talk_space", "talk_policy")},
        "day_pass": (p.get("day_pass") or {}).get("text") or "not published",
        "access": a,
        "month": prices.get(str(i), {}).get("eur") if a["status"] in ("yes", "partly") else None,
        "month_note": prices.get(str(i), {}).get("note", ""),
        "iva_basis": prices.get(str(i), {}).get("iva", ""),
        "month_iva": with_iva(prices.get(str(i))) if a["status"] in ("yes", "partly") else None,
        "bike": bike["times"].get(p["id"]),
        "floors": floors.get(p["id"], {"value": "unknown", "level_text": "", "light_note": "", "url": "",
                                       "quote": "not researched yet", "source_type": "", "date_read": ""}),
    })

meta = {"origin": bike.get("origin", {}).get("label", ""), "router": bike.get("router", ""),
        "bike_caveat": bike.get("caveat", ""), "floors_researched": len(floors), "total": len(rows)}


def emb(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


tpl = (root / "mocks/src/table.tpl.html").read_text(encoding="utf-8")
for ph in ("__ROWS_JSON__", "__META_JSON__"):
    if ph not in tpl:
        sys.exit(f"table.tpl.html: missing {ph}")
tpl = re.sub(r"<!--TPL-->.*?<!--/TPL-->\n?", "", tpl, flags=re.S)  # banner shown only when someone opens the raw template
out = root / "mocks/table.html"
out.write_text(tpl.replace("__ROWS_JSON__", emb(rows)).replace("__META_JSON__", emb(meta)), encoding="utf-8")
print(f"wrote {out.relative_to(root)}: {len(rows)} rows, floors for {len(floors)}, "
      f"bike for {sum(1 for r in rows if r['bike'])}, monthly 24/7 price for {sum(1 for r in rows if r['month'])}, "
      f"{out.stat().st_size // 1024} KB")
