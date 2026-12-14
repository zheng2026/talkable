#!/usr/bin/env python3
"""Write LIST.md, OUTREACH.md and the census from a city's places.json.

  python3 scripts/make_reports.py valencia

Writes LIST.md, OUTREACH.md and working files/census_<city>.md (pasted into VERIFICATION.md).
Reads only cities/<city>/places.json and config.json.
"""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
city = sys.argv[1] if len(sys.argv) > 1 else "valencia"
cfg = json.loads((root / "cities" / city / "config.json").read_text(encoding="utf-8"))
places = json.loads((root / "cities" / city / "places.json").read_text(encoding="utf-8"))
CLAIMS = ["terrace", "own_cafe", "talk_space", "talk_policy"]
LABEL = {"terrace": "terrace", "own_cafe": "own café", "talk_space": "place to talk (not a booth)",
         "talk_policy": "quiet talking allowed at desks"}
GLYPH = {"yes": "✓", "no": "✗", "unknown": "?"}
Q = {
    "terrace": ("¿Tenéis terraza, patio o azotea que los coworkers puedan usar para trabajar?",
                "Do you have a terrace, patio or rooftop that coworkers can work from?"),
    "own_cafe": ("¿Hay una cafetería propia dentro del espacio (no solo una máquina de café)?",
                 "Is there a café inside the space, run by you (not only a coffee machine)?"),
    "talk_space": ("¿Hay alguna zona, aparte de las cabinas, donde se pueda hablar o hacer llamadas sin reservar ni pagar extra?",
                   "Is there an area, other than phone booths, where people can talk or take calls without booking or paying extra?"),
    "talk_policy": ("¿Se permite hablar en voz baja en los puestos de trabajo (por ejemplo, dictar a un asistente de IA), o la sala es zona de silencio?",
                    "Is quiet talking allowed at the desks (for example, dictating to an AI assistant), or is the room a silent zone?"),
}


def vals(p):
    return [p["claims"][c]["value"] for c in CLAIMS]


def cell(s):
    return str(s or "").replace("|", "/").replace("\n", " ").strip()


def short(s, n=90):
    s = cell(s)
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def why(p):
    yes = [c for c in CLAIMS if p["claims"][c]["value"] == "yes"]
    no = [c for c in CLAIMS if p["claims"][c]["value"] == "no"]
    if p["operating"]["value"] == "no":
        return "Not operating: " + short(p["operating"].get("evidence"), 100)
    parts = []
    if yes:
        lead = "talk_policy" if "talk_policy" in yes else ("talk_space" if "talk_space" in yes else yes[0])
        parts.append("Yes: " + ", ".join(LABEL[c] for c in yes) + f". {LABEL[lead].capitalize()}: {short(p['claims'][lead]['evidence'], 170)}"
                     f" ([source]({p['claims'][lead]['url']}))")
    if no:
        parts.append("No: " + ", ".join(LABEL[c] for c in no) + ".")
    if not yes and not no:
        parts.append("Nothing established yet: all four are unknown.")
    if p["operating"]["value"] == "unknown":
        parts.append("Operating status not confirmed.")
    return " ".join(parts)


op = [p for p in places if p["operating"]["value"] != "no"]
fit = [p for p in op if "yes" in vals(p)]
unk = [p for p in op if "unknown" in vals(p)]

# ---------- LIST.md
L = [f"# Talk-friendly co-working spaces: {cfg['city']}", "",
     f"Data: `cities/{city}/places.json`, read {cfg['updated']} and the evening before. Sorted best fit first. "
     "✓ yes, ✗ no, ? unknown (nobody has checked yet: see `OUTREACH.md`). Every ✓ and ✗ has a source in the JSON.", "",
     f"**{len(places)} places · {len(fit)} with at least one ✓ · {len(unk)} with at least one ? · "
     f"{len(places) - len(op)} not operating.** Line drawn: {cfg['boundary_note']}", "",
     "| # | Place | Barrio | Terrace | Own café | Talk space | Talk policy | Day pass | Why |",
     "|---|---|---|:-:|:-:|:-:|:-:|---|---|"]
for i, p in enumerate(places, 1):
    v = vals(p)
    dp = short(p["day_pass"]["text"], 40) if p.get("day_pass") else "not published"
    link = p.get("website") or p["operating"].get("url") or ""
    name = f"[{cell(p['name'])}]({link})" if link.startswith("http") else cell(p["name"])
    L.append(f"| {i} | {name} | {cell(p['barrio'])} | "
             + " | ".join(GLYPH[x] for x in v) + f" | {dp} | {why(p)} |")
L += ["", "Columns: **Terrace** = terrace, patio or rooftop people working there can use. **Own café** = a café inside or run by the space "
      "(a coffee machine does not count). **Talk space** = somewhere to talk that is not a phone booth and costs nothing extra. "
      "**Talk policy** = a stated rule that quiet talking at the desks is allowed (✗ = a stated silent rule).", ""]
(root / "LIST.md").write_text("\n".join(L), encoding="utf-8")

# ---------- OUTREACH.md
O = ["# Outreach list (for Jade, as a human)", "",
     "No agent has contacted anyone. Each place below has at least one of the four attributes unknown. "
     "Emails and phones are as printed on the space's own site or listing (source in `places.json`).", "",
     "## Opening lines you can paste", "",
     "**ES:** Hola, somos dos personas que trabajamos hablando en voz baja con asistentes de IA en lugar de teclear, "
     "y buscamos un coworking en València donde eso sea posible. ¿Podríais contestarnos a esto?", "",
     "**EN:** Hi, we are two people who work by speaking quietly to AI assistants instead of typing, "
     "and we are looking for a co-working space in Valencia where that is possible. Could you answer this for us?", "",
     f"## {len(unk)} places to ask", "",
     f"{sum(1 for p in unk if p.get('email'))} have a public email; {sum(1 for p in unk if not p.get('email'))} do not "
     "(phone or their contact form only). Order: best fit first, so the top of this list is where an answer changes the most.", ""]
for p in unk:
    u = [c for c in CLAIMS if p["claims"][c]["value"] == "unknown"]
    O.append(f"### {p['name']} ({p['barrio']})")
    O.append(f"- Email: {p['email'] or 'none found on their site'} · Phone: {p['phone'] or 'none found'} · {p.get('website') or 'no website of its own'}")
    O.append("- Unknown: " + ", ".join(LABEL[c] for c in u))
    for c in u:
        O.append(f"  - ES: {Q[c][0]}")
        O.append(f"  - EN: {Q[c][1]}")
    O.append("")
(root / "OUTREACH.md").write_text("\n".join(O), encoding="utf-8")

# ---------- census
C = [f"## Intake census ({city}, generated by scripts/make_reports.py)", "",
     f"- Places: {len(places)} (operating yes: {sum(1 for p in places if p['operating']['value']=='yes')}, "
     f"unknown: {sum(1 for p in places if p['operating']['value']=='unknown')}, closed: {len(places)-len(op)})",
     f"- With coordinates: {sum(1 for p in places if p['lat'] is not None)} "
     f"(address query hit: {sum(1 for p in places if p.get('geocode_source')=='nominatim')}, "
     f"street centre only: {sum(1 for p in places if p.get('geocode_source')=='nominatim-street')}, "
     f"manual: {sum(1 for p in places if p.get('geocode_source')=='manual')})",
     f"- With a public email: {sum(1 for p in places if p.get('email'))} · with a phone: {sum(1 for p in places if p.get('phone'))} "
     f"· with a published day-pass price: {sum(1 for p in places if p.get('day_pass'))}",
     f"- At least one yes (operating): {len(fit)} · at least one unknown (operating): {len(unk)}", "",
     "| Claim | yes | no | unknown |", "|---|--:|--:|--:|"]
for c in CLAIMS:
    vs = [p["claims"][c]["value"] for p in places]
    C.append(f"| {LABEL[c]} | {vs.count('yes')} | {vs.count('no')} | {vs.count('unknown')} |")
C += ["", "| Evidence source for yes/no claims | count |", "|---|--:|"]
src = {}
for p in places:
    for c in CLAIMS:
        if p["claims"][c]["value"] != "unknown":
            src[p["claims"][c]["source_type"]] = src.get(p["claims"][c]["source_type"], 0) + 1
for k, n in sorted(src.items(), key=lambda x: -x[1]):
    C.append(f"| {k} | {n} |")
(root / "working files" / f"census_{city}.md").write_text("\n".join(C) + "\n", encoding="utf-8")
print("\n".join(C))
