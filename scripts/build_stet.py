#!/usr/bin/env python3
"""Build the two visual studies of 2026-12-14 (redesign in the direction of Jade x Stet Studio).

  python3 scripts/build_stet.py

Reads  cities/valencia/places.json                              (52 places: name, barrio, lat, lon)
       working files/research/verify_2026-12-07/VERIFIED.json    (the 17 that pass, their reasons and evidence pages)
       VERIFICATION_2026-12-07.md                                (the record: every place's yes/no/unverified, the quote for each yes,
                                                                  the date read and a note)
Writes mocks/stet_2026-12-14/<study>.html for every mocks/stet_2026-12-14/src/<study>.tpl.html.
Placeholders in a template: __DATA__ (JSON), __GLYPHS__ (shared SVG symbols), __LEAFLET_CSS__, __LEAFLET_JS__ (inlined, local copy).
Never hand-edit the built files; edit the template and rebuild.
The English lines under each quote are a rough translation by the builder, marked as such on the page; the quote itself is verbatim.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "mocks/stet_2026-12-14"
SRC = OUT / "src"

places = {p["id"]: p for p in json.loads((ROOT / "cities/valencia/places.json").read_text())}
by_name = {p["name"].replace(" | ", " / "): p for p in places.values()}
verified = {v["id"]: v for v in json.loads((ROOT / "working files/research/verify_2026-12-07/VERIFIED.json").read_text())}
md = (ROOT / "VERIFICATION_2026-12-07.md").read_text()

# rough English for each quote (builder's translation, shown as such)
GLOSS = {
 "En zonas de trabajo compartidas pueden atenderse llamadas puntuales y cortas en tono de voz de biblioteca":
   "In the shared work areas you may take short, occasional calls in a library voice.",
 "la terracita al sol con efecto hipnotizante": "the little terrace in the sun, with a hypnotic effect",
 "el fabuloso patio donde hacer la fotosíntesis del día": "the fabulous patio where you do your daily photosynthesis",
 "Cafetería propia con terraza en ático, Café de CO": "Its own café with a rooftop terrace, Café de CO",
 "Soleado patio interior": "A sunny inner patio",
 "Cafetería propia, Café de CO": "Its own café, Café de CO",
 "Cafetería del coworking anexa": "The co-working's own café, attached to it",
 "En la azotea de Offices hay una terraza de más de 120 m² con vistas al Barrio del Carmen":
   "On the roof of Offices there is a terrace of more than 120 m² looking over the Carmen quarter.",
 "Nuestro coworking en Valencia Centro cuenta con una espectacular terraza con vistas a la ciudad":
   "Our co-working in central Valencia has a spectacular terrace with views over the city.",
 "Patio o terraza exterior": "Patio or outdoor terrace",
 "coffee corner, patio privado y recepción": "coffee corner, private patio and reception",
 "Terraza 35m2 con mesa y sofás": "A 35 m² terrace with a table and sofas",
 "Zona de descanso, con terraza": "A rest area, with a terrace",
 "while taking a little sun on one of the terraces": None,
 "Dos patios interiores le confieren amplitud y calidez.": "Two inner patios give it space and warmth.",
 "Patio Un rincón al aire libre para una pausa o un café.": "Patio. An open-air corner for a break or a coffee.",
 "Bar & outdoor terrace": None,
 "Lo único que pedimos es mantener un tono de voz normal, no muy alto y no hablar caminando por los pasillos.":
   "All we ask is a normal tone of voice, not too loud, and no talking while walking in the corridors.",
 "Sí, las llamadas de teléfono forman parte del día a día de los coworkers": "Yes, phone calls are part of every coworker's day.",
}

rows = [l for l in md.splitlines() if re.match(r"\| \d+ \|", l)]
if len(rows) != 52:
    sys.exit(f"expected 52 rows in VERIFICATION_2026-12-07.md, found {len(rows)}")
out = []
for l in rows:
    c = [x.strip() for x in l.strip().strip("|").split(" | ")]
    num, name, pol, ter, caf, ev, read, belongs, note = c
    p = by_name.get(name)
    if not p:
        sys.exit(f"no place in places.json named {name!r}")
    status = re.sub(r"\*", "", belongs)
    assert status in ("yes", "no", "unverified"), (name, status)
    rec = {"id": p["id"], "name": p["name"].replace(" | ", " / "), "barrio": p.get("barrio") or p.get("district") or "",
           "lat": p["lat"], "lon": p["lon"], "status": status, "read": read, "note": note,
           "website": p.get("website") or "", "values": {"policy": pol, "terrace": ter, "cafe": caf}, "says": []}
    if status == "yes":
        v = verified.get(p["id"])
        if not v:
            sys.exit(f"{name}: yes in the record but not in VERIFIED.json")
        for k, q, u in re.findall(r"\*\*(policy|terrace|cafe)\*\*: \"(.*?)\" · (\S+?)(?:<br>|$| \|)", ev):
            assert k in v["reasons"], (name, k)
            assert v["urls"][k] == u, (name, k, u, v["urls"][k])
            if q not in GLOSS:
                sys.exit(f"{name}: no gloss entry for quote {q!r}")
            same = next((s for s in rec["says"] if s["quote"] == q), None)
            if same:
                same["reasons"].append(k)
            else:
                rec["says"].append({"reasons": [k], "quote": q, "gloss": GLOSS[q], "url": u})
        got = sorted(k for s in rec["says"] for k in s["reasons"])
        if got != sorted(v["reasons"]):
            sys.exit(f"{name}: quotes found for {got}, VERIFIED.json says {sorted(v['reasons'])}")
        rec["reasons"] = sorted(v["reasons"], key=["policy", "cafe", "terrace"].index)
    else:
        rec["reasons"] = []
    out.append(rec)

n = {s: sum(r["status"] == s for r in out) for s in ("yes", "no", "unverified")}
if n != {"yes": 17, "no": 21, "unverified": 14}:
    sys.exit(f"counts differ from the record: {n}")
js = json.dumps(out, ensure_ascii=False).replace("</", "<\\/")

glyphs = (SRC / "glyphs.svg").read_text()
lcss = (SRC / "vendor/leaflet.css").read_text()
ljs = (SRC / "vendor/leaflet.js").read_text()
for src in sorted(SRC.glob("*.tpl.html")):
    name = src.name.split(".")[0]
    t = src.read_text()
    for ph in ("__DATA__", "__GLYPHS__", "__LEAFLET_CSS__", "__LEAFLET_JS__"):
        if t.count(ph) != 1:
            sys.exit(f"{src.name}: placeholder {ph} found {t.count(ph)} times, expected 1")
    built = (t.replace("__LEAFLET_CSS__", lcss).replace("__GLYPHS__", glyphs)
              .replace("__DATA__", js).replace("__LEAFLET_JS__", ljs))
    (OUT / f"{name}.html").write_text(built)
    print(f"built {name}.html  ({n['yes']} pass, {n['no']} no, {n['unverified']} unverified; {len(built)//1024} KB)")
