#!/usr/bin/env python3
"""Read a built city page the way an agent without a browser would, and compare it with the city folder. Python 3 stdlib only.

  python3 scripts/read_city_page.py mocks/stet_2026-12-14/valencia/index.html cities/valencia

It reads the page three ways, without running any script: (0) plain text: the first match of the literal opening tag up to
</script> must parse as JSON, (1) the JSON block <script type="application/json" id="city-data">,
(2) the plain HTML list <li id="place-<id>" data-status="..."> with one <dd data-reason=... data-value=...> per reason.
Then it checks both against cities/<city>/places.json (every place, by id) and the passing set (reasons.json if the city has one,
otherwise the claims talk_policy / own_cafe / terrace of places.json). Last line: MATCH or MISMATCH.
"""
import json, pathlib, sys
from html.parser import HTMLParser

if len(sys.argv) != 3:
    sys.exit(__doc__)
page, city = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.json_text, self.in_json = [], False
        self.places, self.cur = {}, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and a.get("type") == "application/json" and a.get("id") == "city-data":
            self.in_json = True
        elif tag == "li" and (a.get("id") or "").startswith("place-"):
            self.cur = a["id"][6:]
            self.places[self.cur] = {"status": a.get("data-status"), "reasons": {}, "name": ""}
            self.want_name = False
        elif tag == "h3" and self.cur:
            self.want_name = True
        elif tag == "dd" and self.cur and a.get("data-reason"):
            self.places[self.cur]["reasons"][a["data-reason"]] = a.get("data-value")

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_json = False
        elif tag == "h3":
            self.want_name = False
        elif tag == "li":
            self.cur = None

    def handle_data(self, data):
        if self.in_json:
            self.json_text.append(data)
        elif self.cur and getattr(self, "want_name", False):
            self.places[self.cur]["name"] += data


r = Reader()
r.feed(page.read_text(encoding="utf-8"))
data = json.loads("".join(r.json_text).replace("<\\/", "</"))
j_places = {p["id"]: p for p in data["places"]}
h_places = r.places

src = json.loads((city / "places.json").read_text(encoding="utf-8"))
ids = {p["id"] for p in src}
rfile = city / "reasons.json"
if rfile.exists():
    truth_pass = {x["id"] for x in json.loads(rfile.read_text(encoding="utf-8"))["places"] if x["status"] == "yes"}
    basis = "reasons.json"
else:
    truth_pass = {p["id"] for p in src if any(p["claims"][c]["value"] == "yes" for c in ("talk_policy", "own_cafe", "terrace"))}
    basis = "places.json claims"
j_pass = {i for i, p in j_places.items() if p["status"] == "yes"}
h_pass = {i for i, p in h_places.items() if p["status"] == "yes"}
count = lambda d, k: sum(1 for p in d.values() if p["reasons"].get(k) == "yes" or (isinstance(p["reasons"].get(k), dict) and p["reasons"][k].get("value") == "yes"))

print(f"page: {page} ({page.stat().st_size // 1024} KB)")
print(f"city folder: {city}  ({len(ids)} places in places.json; passing set from {basis}: {len(truth_pass)})")
print(f"JSON block #city-data : {len(j_places)} places, {len(j_pass)} passing; policy {count(j_places, 'policy')}, cafe {count(j_places, 'cafe')}, terrace {count(j_places, 'terrace')}")
print(f"plain HTML #place-*   : {len(h_places)} places, {len(h_pass)} passing; policy {count(h_places, 'policy')}, cafe {count(h_places, 'cafe')}, terrace {count(h_places, 'terrace')}")
yes_with_quote = sum(1 for i in j_pass for k in ("policy", "cafe", "terrace")
                     if j_places[i]["reasons"][k]["value"] == "yes" and j_places[i]["reasons"][k].get("quote") and j_places[i]["reasons"][k].get("url"))
print(f"every yes carries a quote and a page: {yes_with_quote} of {sum(count({i: j_places[i]}, k) for i in j_pass for k in ('policy','cafe','terrace'))}")
example = sorted(h_pass)[0] if h_pass else None
if example:
    print(f"example, read from the HTML: {h_places[example]['name'].strip()} -> {h_places[example]['reasons']}")
# the simplest possible reader: the FIRST text match of the opening tag, up to the next </script>, must be the data
raw = page.read_text(encoding="utf-8")
TAG = '<script type="application/json" id="city-data">'
k = raw.find(TAG)
try:
    plain = json.loads(raw[k + len(TAG): raw.index("</script>", k)]) if k >= 0 else None
    plain_n = len(plain["places"]); plain_pass = sum(1 for p in plain["places"] if p["status"] == "yes")
except (ValueError, KeyError, TypeError) as e:
    plain, plain_n, plain_pass = None, f"FAILED ({type(e).__name__})", "-"
print(f"plain text reader     : tag found {raw.count(TAG)} time(s); first match parses as JSON: {plain is not None}; {plain_n} places, {plain_pass} passing")
problems = []
if raw.count(TAG) != 1: problems.append(f"the opening tag appears {raw.count(TAG)} times in the page text, expected 1")
if plain is None or plain_n != len(ids) or plain_pass != len(truth_pass): problems.append("plain text reader does not get the data")
if set(j_places) != ids: problems.append(f"JSON ids differ from places.json: {sorted(set(j_places) ^ ids)[:5]}")
if set(h_places) != ids: problems.append(f"HTML ids differ from places.json: {sorted(set(h_places) ^ ids)[:5]}")
if j_pass != truth_pass: problems.append(f"JSON passing set differs: {sorted(j_pass ^ truth_pass)}")
if h_pass != truth_pass: problems.append(f"HTML passing set differs: {sorted(h_pass ^ truth_pass)}")
for i in ids & set(h_places) & set(j_places):
    if {k: j_places[i]["reasons"][k]["value"] for k in ("policy", "cafe", "terrace")} != h_places[i]["reasons"]:
        problems.append(f"{i}: HTML and JSON reasons differ")
for p in problems:
    print("PROBLEM", p)
print("MATCH" if not problems else "MISMATCH")
sys.exit(1 if problems else 0)
