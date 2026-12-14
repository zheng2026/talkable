#!/usr/bin/env python3
"""One-time conversion (2026-12-14): the 2026-12-07 check of the three reasons, from VERIFICATION_2026-12-07.md (the record)
into cities/valencia/reasons.json, so that the city page reads everything city-specific from the city folder.

  python3 scripts/make_reasons_valencia.py

Nothing is re-judged: every value, quote, page and note is copied from the record. The English line under each quote ("quote_en")
is a rough translation by the builder of 2026-12-14, marked as such wherever it is shown.
Added 2026-12-14 (afternoon, "Out Loud" page): "voice" on a talk rule. When the rule's own quote limits the voice, the policy
reason gets "voice": "low" and "voice_words": the exact words of the quote that say so (the validator checks they are in the quote).
A rule whose quote sets no limit gets no voice field. This is a reading of the quote already copied, not a new source.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CITY = ROOT / "cities/valencia"
places = json.loads((CITY / "places.json").read_text())
by_name = {p["name"].replace(" | ", " / "): p for p in places}
verified = {v["id"]: v for v in json.loads((ROOT / "working files/research/verify_2026-12-07/VERIFIED.json").read_text())}
md = (ROOT / "VERIFICATION_2026-12-07.md").read_text()

EN = {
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
# talk-rule quotes that limit the voice, with the words of the quote that say so
VOICE = {
 "En zonas de trabajo compartidas pueden atenderse llamadas puntuales y cortas en tono de voz de biblioteca": "en tono de voz de biblioteca",
 "Lo único que pedimos es mantener un tono de voz normal, no muy alto y no hablar caminando por los pasillos.": "mantener un tono de voz normal, no muy alto",
}
VAL = {"yes": "yes", "no": "no", "not found": "not_found", "unclear": "unclear"}

rows = [l for l in md.splitlines() if re.match(r"\| \d+ \|", l)]
out = []
for l in rows:
    num, name, pol, ter, caf, ev, read, belongs, note = [x.strip() for x in l.strip().strip("|").split(" | ")]
    p = by_name[name]
    status = belongs.replace("*", "")
    quotes = {k: (q, u) for k, q, u in re.findall(r"\*\*(policy|terrace|cafe)\*\*: \"(.*?)\" · (\S+?)(?:<br>|$| \|)", ev)} if status == "yes" else {}
    reasons = {}
    for k, v in (("policy", pol), ("cafe", caf), ("terrace", ter)):
        r = {"value": VAL[v]}
        if r["value"] == "yes":
            if k not in quotes:
                sys.exit(f"{name}: {k} is yes without a quote in the record")
            q, u = quotes[k]
            if u != verified[p["id"]]["urls"][k]:
                sys.exit(f"{name}: {k} page differs from VERIFIED.json")
            r.update(quote=q, url=u)
            if EN[q]:
                r["quote_en"] = EN[q]
            if k == "policy" and q in VOICE:
                assert VOICE[q] in q
                r.update(voice="low", voice_words=VOICE[q])
        reasons[k] = r
    if status == "yes" and sorted(k for k, r in reasons.items() if r["value"] == "yes") != sorted(verified[p["id"]]["reasons"]):
        sys.exit(f"{name}: reasons differ from VERIFIED.json")
    out.append({"id": p["id"], "status": status, "date_read": read, "reasons": reasons, "note": note})

doc = {
 "schema": "reasons/1",
 "question": "Can you talk out loud while you work there, because the space (1) states a rule that calls or talk at the desks are fine, (2) has a terrace, or (3) has its own café?",
 "rules": {
  "policy": "a stated rule that quiet calls or talk at the desks are allowed (call booths alone are not)",
  "terrace": "a terrace, patio, rooftop or garden members can use (a park nearby is not)",
  "cafe": "a café inside or run by the space (a free coffee machine or kitchen is not)"},
 "status_meaning": {"yes": "at least one reason is yes, with a quote and its page", "no": "the pages were read and give no reason",
                    "unverified": "the pages could not be read, or they disagree"},
 "value_meaning": {"yes": "the page says so (quote and url given)", "no": "the page says the opposite",
                   "not_found": "the pages were read and say nothing", "unclear": "the pages disagree"},
 "voice_meaning": "on a policy reason only: 'low' when the rule's own quote limits the voice; voice_words are those words of the quote. No field = the quote sets no limit.",
 "checked": "2026-12-07",
 "record": "VERIFICATION_2026-12-07.md (project root)",
 "places": out,
}
(CITY / "reasons.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n")
n = {s: sum(r["status"] == s for r in out) for s in ("yes", "no", "unverified")}
print(f"wrote cities/valencia/reasons.json: {len(out)} places, {n}")
