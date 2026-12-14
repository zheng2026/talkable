#!/usr/bin/env python3
"""Build the 'top 5 for talking + light' page (one self-contained file).

  python3 scripts/build_top5.py

Reads   working files/research/top5.json         (the picks: why, talk evidence, prices, photo notes; chief's judgment)
        working files/research/light_model.json  (daylight MODEL from scripts/light_model.py)
        working files/research/bike_from_arago1.json
        working files/research/photos/<id>_<k>.jpg (own-site photos, shrunk; embedded as base64)
        mocks/src/top5.tpl.html                  (placeholder __DATA_JSON__)
Writes  mocks/top5.html
"""
import base64
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
R = root / "working files/research"
picks = json.loads((R / "top5.json").read_text(encoding="utf-8"))
light = json.loads((R / "light_model.json").read_text(encoding="utf-8"))
bike = json.loads((R / "bike_from_arago1.json").read_text(encoding="utf-8"))
places = {p["id"]: (i, p) for i, p in enumerate(json.loads((root / "cities/valencia/places.json").read_text(encoding="utf-8")), 1)}

IVA = 0.21
out = []
for pk in picks["picks"]:
    n, p = places[pk["id"]]
    lm = light.get(str(n), {})
    photos = []
    for ph in pk["photos"]:
        f = R / "photos" / ph["file"]
        if not f.exists():
            sys.exit(f"missing photo {f}")
        photos.append({"src": "data:image/jpeg;base64," + base64.b64encode(f.read_bytes()).decode(),
                       "caption": ph["caption"], "url": ph["url"]})
    prices = []
    for pr in pk["prices"]:
        basis = pr.get("iva", "plus")
        paid = pr["eur"] if basis == "incl" else round(pr["eur"] * (1 + IVA), 2)
        prices.append({**pr, "paid": paid})
    out.append({**pk, "n": n, "name": p["name"], "barrio": p["barrio"], "address": p["address"], "site": p.get("website") or "",
                "lat": p["lat"], "lon": p["lon"], "bike": bike["times"].get(pk["id"]), "light_model": lm,
                "photos": photos, "prices": prices})

data = {"intro": picks["intro"], "method": picks["method"], "also": picks.get("also", []), "picks": out,
        "origin": bike["origin"]["label"], "date": picks["date"]}
tpl = (root / "mocks/src/top5.tpl.html").read_text(encoding="utf-8")
tpl = re.sub(r"<!--TPL-->.*?<!--/TPL-->\n?", "", tpl, flags=re.S)
if "__DATA_JSON__" not in tpl:
    sys.exit("top5.tpl.html: missing __DATA_JSON__")
html = tpl.replace("__DATA_JSON__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
(root / "mocks/top5.html").write_text(html, encoding="utf-8")
print(f"wrote mocks/top5.html: {len(out)} picks, {len(html) // 1024} KB")
