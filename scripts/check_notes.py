#!/usr/bin/env python3
"""Read a notes file exported from the treasure map ("Your notes" → Download file) and show what it proposes.

  python3 scripts/check_notes.py <talkers-chart-notes-YYYY-MM-DD.json> [cities/<city>]

Never writes anything. For each note it prints:
  - whether the note is complete (link, words, a known place or a new one inside the city's bbox)
  - the claim object it would become in places.json (cities/SCHEMA.md), with value "unknown" until a person opens
    the link and finds the words there: a note is a lead, not evidence. Owner notes keep source_type "owner_note".
  - for a new place, the record skeleton to geocode and fill.
The keeper then opens each link, and only if the page shows it edits places.json and runs validate_city.py.
"""
import json, pathlib, sys
from urllib.parse import urlparse

if len(sys.argv) < 2:
    sys.exit(__doc__)
notes_file = pathlib.Path(sys.argv[1])
city_dir = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else "cities/valencia")
data = json.loads(notes_file.read_text())
if data.get("format") != "talkers-chart-notes":
    sys.exit("not a talkers-chart notes file (format field missing)")
places = {p["id"]: p for p in json.loads((city_dir / "places.json").read_text())}
s, w, n, e = json.loads((city_dir / "config.json").read_text())["bbox"]
MAP = {"policy": "talk_policy", "terrace": "terrace", "cafe": "own_cafe"}
CLAIMS = {"talk_policy", "talk_space", "terrace", "own_cafe"}

def url_ok(u):
    p = urlparse(u or "")
    return p.scheme in ("http", "https") and bool(p.netloc)

problems = 0
for i, note in enumerate(data["notes"], 1):
    kind, pid = note.get("kind"), note.get("place_id", "")
    head = f"[{i}] {kind} · {note.get('place_name') or note.get('name', '')} · {note.get('date', '?')}"
    issues = []
    if not (note.get("evidence") or "").strip():
        issues.append("no words from the page")
    if kind in ("fix", "add") and not url_ok(note.get("url")):
        issues.append("no valid link")
    if kind == "owner" and not url_ok(note.get("url")):
        issues.append("owner gave no link: ask for a page (house rules) before any yes")
    if kind in ("owner", "fix") and pid not in places:
        issues.append(f"unknown place id {pid!r}")
    if kind == "add":
        if note.get("lat") is None or note.get("lon") is None:
            if not (note.get("address") or "").strip():
                issues.append("no pin and no address: ask where it is")
            # no pin is fine (the "Out Loud" page sends the address only): the keeper geocodes it
        elif not (s <= note["lat"] <= n and w <= note["lon"] <= e):
            issues.append("pin outside the city bbox")
        dup = [p["name"] for p in places.values() if p["name"].lower() == note.get("name", "").lower()]
        if dup:
            issues.append(f"already listed as {dup[0]!r}")
    print(head)
    print("    " + ("OK" if not issues else "CHECK: " + "; ".join(issues)))
    problems += bool(issues)
    lead = {"value": "unknown", "source_type": "owner_note" if kind == "owner" else "none", "url": note.get("url", ""),
            "evidence": f"LEAD, not yet read by the keeper: \"{note.get('evidence', '')[:160]}\"", "date_read": ""}
    if kind == "owner":
        for c in note["claims"]:
            old = places.get(pid, {}).get("claims", {}).get(c["claim"], {}).get("value", "-")
            print(f"    {c['claim']}: now {old} → owner says {c['value']}  (open {note.get('url') or 'NO LINK'})")
        print(f"    by {note['by'].get('name')} ({note['by'].get('role')}); contact kept private: {'yes' if note['by'].get('contact') else 'none given'}")
    elif kind == "fix":
        if note.get("by", {}).get("contact"):
            print("    the visitor left an email to reply to (kept private)")
        c = note.get("claim")
        old = places.get(pid, {}).get("claims", {}).get(c, {}).get("value") if c in CLAIMS else places.get(pid, {}).get(c, "-")
        print(f"    {c}: now {old if not isinstance(old, dict) else old.get('value')} → visitor says {note.get('value')}  (open {note.get('url')})")
    elif kind == "add":
        rec = {"id": pid.removeprefix("new-"), "name": note["name"], "address": note.get("address", ""), "barrio": "", "lat": note.get("lat"), "lon": note.get("lon"),
               "geocode_source": "manual" if note.get("lat") is not None else "TODO: geocode the address", "website": None, "claims": {k: dict(lead, value="unknown") for k in sorted(CLAIMS)},
               "notes": f"Suggested on the map {note.get('date')}; reasons given: {', '.join(note['reasons'])}"}
        print("    skeleton for places.json (claims stay unknown until the link is read):")
        print("    " + json.dumps(rec, ensure_ascii=False)[:400] + " …")
print(f"\n{len(data['notes'])} notes, {problems} need a closer look. Nothing was written.")
