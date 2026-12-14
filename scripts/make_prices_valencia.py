#!/usr/bin/env python3
"""Write cities/valencia/prices.json (2026-12-14) from the price reading of that day.

  python3 scripts/make_prices_valencia.py

Source: working files/research/prices_2026-12-14/ (raw text of each space's own pages, read by scripts/site_snippets.py prices,
plus full page text where a snippet was cut) and _extracted.json (a helper's extraction; every quote checked here to be an
exact substring of the saved page text). Decisions taken by the chief on review are in DECIDE and NONE below, each with why.
Nothing is converted: eur is as published; the page adds VAT only where the page says "+ IVA".
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = ROOT / "working files/research/prices_2026-12-14"
X = json.loads((R / "_extracted.json").read_text())
READ = "2026-12-14"

def text(pid):
    t = (R / f"{pid}.txt").read_text()
    full = R / f"{pid}.full.txt"
    return t + (full.read_text() if full.exists() else "")

# review decisions (chief, 2026-12-14)
DECIDE = {
    ("aticco-colon", "month"): None,   # "DESDE 220€/PERSONA" with no period stated: not a monthly price
    ("merkato-hub", "day"): {          # full page text names the plan (the snippet had cut the name off)
        "eur": 30, "iva": "unstated", "from": False, "plan": "Day Pass",
        "quote": "Day Pass · ● Puesto flexible. · ● Uso de espacios comunes: Cafetería. · ● Fianza y preaviso cancelación no necesarios. · RESERVA AQUÍ · Precio: · 30€",
        "iva_quote": None, "page": "https://merkatohub.com/tarifas/"},
}
PLAN_NOTE = {("llum-coworking", "month"): " (marked “Completo”: full when read)"}
NONE = {
    "aticco-colon": "the centre's page gives “desde 220€/persona” with no period; the 35 € day pass is on the brand page for all centres",
    "centro-coworking-valencia": "only private offices are priced",
    "coworking-patraix": "“a partir de 150 €” with no period stated",
    "vital-coworking": "it rents consultation rooms to health professionals; no desk or day price",
    "vivarium": "only coliving rooms are priced",
    "fizz-hub": "no price on its site",
    "tallat-workspace": "its workspace page is gone (404)",
    "success-coworking": "its site gives a 404",
    "espacio-bica-ruzafa": "its domain no longer answers",
    "lesbarzer-de-la-saidia": "it has no website, only Instagram",
    "regus-plaza-del-ayuntamiento": "Regus gives prices on request",
    "regus-valencia-corts-valencianes": "Regus gives prices on request",
    "cowork-monteolivete": "no website found",
    "coworking-malvarrosa": "no website found",
    "coworking-rio-turia": "no website found",
    "coworking-valencia-nord": "no website found",
}

places, problems = {}, []
for pid, d in X["places"].items():
    out = {}
    for per in ("day", "month"):
        c = DECIDE.get((pid, per), d.get(per)) if (pid, per) in DECIDE else d.get(per)
        if not c:
            continue
        raw = text(pid)
        for k in ("quote", "iva_quote"):
            if c.get(k) and c[k] not in raw:
                problems.append(f"{pid}.{per}.{k} not found word for word in the saved page")
        out[per] = {"eur": c["eur"], "iva": c["iva"], "from": bool(c.get("from")),
                    "plan": c.get("plan", "") + PLAN_NOTE.get((pid, per), ""),
                    "quote": c["quote"], "iva_quote": c.get("iva_quote"), "url": c["page"], "date_read": READ}
    if out:
        places[pid] = out
none = {k: v for k, v in NONE.items() if k not in places}
if problems:
    sys.exit("\n".join(problems))

valencia = json.loads((ROOT / "cities/valencia/reasons.json").read_text())["places"]
listed = [r["id"] for r in valencia if r["status"] != "no"]
missing = [i for i in listed if i not in places and i not in none]
doc = {"schema": "prices/1", "read_on": READ, "vat": {"rate": 0.21, "name": "IVA"},
       "about": "Read from each space's own pages on 2026-12-14 (working files/research/prices_2026-12-14/). eur as published; "
                "iva as the page says. Only the 31 places on the numbered list were read; the 21 quiet places were not.",
       "places": places, "none": none}
(ROOT / "cities/valencia/prices.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
nd = sum("day" in p for p in places.values()); nm = sum("month" in p for p in places.values())
print(f"wrote cities/valencia/prices.json: {len(places)} places with a price ({nd} day, {nm} month), {len(none)} with none; "
      f"listed places in neither: {missing or 'none'}")
