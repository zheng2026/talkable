#!/usr/bin/env python3
"""Merge research batches into a city's places.json and geocode with OpenStreetMap Nominatim.

  python3 scripts/merge_research.py valencia

Reads  working files/research/batch_*.json   (arrays of records, schema v1, lat/lon null)
       working files/research/geocode_cache.json  (kept between runs; delete an entry to redo it)
       working files/research/overrides.json      (optional: {"<id>": {field: value}} applied last)
Writes cities/<city>/places.json
Nominatim: one request per second, descriptive User-Agent, no personal email.
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent.parent
city = sys.argv[1] if len(sys.argv) > 1 else "valencia"
rdir = root / "working files" / "research"
cfg = json.loads((root / "cities" / city / "config.json").read_text(encoding="utf-8"))
S, W, N, E = cfg["bbox"]
UA = "valencia-cowork-talk-map/0.1 (local research script; one-off geocoding)"
CLAIMS = ["terrace", "own_cafe", "talk_space", "talk_policy"]
cache_path = rdir / "geocode_cache.json"
cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}


def _get(path, params):
    url = f"https://nominatim.openstreetmap.org/{path}?" + urllib.parse.urlencode(params)
    time.sleep(1.1)  # Nominatim usage policy: at most one request per second
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=15) as r:
            return json.loads(r.read().decode("utf-8"))
    except Exception as e:  # network trouble: leave the place without coordinates
        print(f"  nominatim error ({path} {params.get('street') or params.get('q') or ''}): {e}")
        return None


def _hit(hits, pc):
    """First hit inside the bbox whose postcode matches (when both are known)."""
    for h in hits or []:
        lat, lon = float(h["lat"]), float(h["lon"])
        hpc = (h.get("address") or {}).get("postcode")
        if S <= lat <= N and W <= lon <= E and (not pc or not hpc or hpc == pc):
            return h
    return None


def geocode(addr):
    """Structured search: number + street + postcode first (exact), then street + postcode (street centre).
    A hit only counts as 'nominatim' when OSM returns a house number; the postcode must match."""
    key = "v2:" + addr
    if key in cache:
        return cache[key]
    clean = re.sub(r"\s+", " ", addr).strip()
    clean = re.sub(r"^(C/|C\.)\s*", "Carrer ", clean)
    clean = re.sub(r"^Av\.\s*", "Avinguda ", clean)
    pcm = re.search(r"\b(\d{5})\b", clean)
    pc = pcm.group(1) if pcm else None
    m = re.match(r"^(.*?),?\s+(\d+)[A-Za-z]?\b", clean)
    street, num = (m.group(1).strip(" ,"), m.group(2)) if m else (re.sub(r",.*$", "", clean), None)
    base = {"format": "jsonv2", "limit": 5, "addressdetails": 1, "city": cfg["city"], "countrycodes": cfg["country"].lower()}
    out = None
    tries = []
    if num:
        tries.append(("nominatim", dict(base, street=f"{num} {street}", **({"postalcode": pc} if pc else {}))))
    tries.append(("nominatim-street", dict(base, street=street, **({"postalcode": pc} if pc else {}))))
    tries.append(("nominatim-street", dict(base, street=street)))
    for src, params in tries:
        h = _hit(_get("search", params), pc)
        if not h:
            continue
        a = h.get("address") or {}
        exact = src == "nominatim" and bool(a.get("house_number"))
        out = {"lat": round(float(h["lat"]), 6), "lon": round(float(h["lon"]), 6),
               "source": "nominatim" if exact else "nominatim-street",
               "postcode": a.get("postcode"), "neighbourhood": a.get("neighbourhood") or a.get("quarter"),
               "district": a.get("suburb") or a.get("city_district"), "query": params["street"]}
        break
    if out is None:
        # last resort: free-text search inside the bbox; never called exact, postcode mismatch is reported
        for q in ([f"{street} {num}, {cfg['city']}"] if num else []) + [f"{street}, {cfg['city']}"]:
            hits = _get("search", {"q": q, "format": "jsonv2", "limit": 5, "addressdetails": 1,
                                   "countrycodes": cfg["country"].lower(), "viewbox": f"{W},{N},{E},{S}", "bounded": 1})
            h = _hit(hits, pc) or _hit(hits, None)
            if h:
                a = h.get("address") or {}
                out = {"lat": round(float(h["lat"]), 6), "lon": round(float(h["lon"]), 6),
                       "source": "nominatim" if (a.get("house_number") and a.get("postcode") == pc) else "nominatim-street",
                       "postcode": a.get("postcode"), "neighbourhood": a.get("neighbourhood") or a.get("quarter"),
                       "district": a.get("suburb") or a.get("city_district"), "query": q}
                break
    cache[key] = out
    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def slug(s):
    s = s.lower()
    for a, b in zip("áàäéèëíìïóòöúùüñç", "aaaeeeiiiooouuunc"):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


places, seen = [], {}
for f in sorted(rdir.glob("batch_*.json")):
    rows = json.loads(f.read_text(encoding="utf-8"))
    print(f"{f.name}: {len(rows)} records")
    for p in rows:
        p["id"] = slug(p.get("id") or p["name"])
        key = slug(p["name"])
        if p["id"] in seen or key in seen.values():
            print(f"  duplicate skipped: {p['name']} ({f.name})")
            continue
        seen[p["id"]] = key
        p["_batch"] = f.name
        places.append(p)

ov_path = rdir / "overrides.json"
overrides = json.loads(ov_path.read_text(encoding="utf-8")) if ov_path.exists() else {}

for p in places:
    for k in ("district", "notes"):
        p.setdefault(k, "")
    for k in ("email", "phone", "day_pass"):
        if p.get(k) in ("", "null", "unknown"):
            p[k] = None
    for c in CLAIMS:
        cl = p["claims"][c]
        if cl.get("value") == "unknown":
            cl["source_type"], cl["url"] = "none", cl.get("url") or ""
        cl.setdefault("date_read", "2026-11-09")
    g = geocode(p["address"]) if p.get("address") else None
    if g:
        p["lat"], p["lon"], p["geocode_source"] = g["lat"], g["lon"], g["source"]
        if g.get("postcode") and g["postcode"] not in p["address"]:
            print(f"  postcode differs: {p['name']} | {p['address']} -> OSM {g['postcode']}")
    else:
        p["lat"], p["lon"], p["geocode_source"] = None, None, "none"
        print(f"  NO COORDINATES: {p['name']} | {p.get('address')}")
    if not (p.get("website") or "").startswith("http"):
        p["website"] = None  # no site of its own
    if isinstance(p["operating"].get("url"), str):
        p["operating"]["url"] = p["operating"]["url"].split(" ")[0]
    if g and g.get("neighbourhood"):
        p["osm_neighbourhood"] = g["neighbourhood"]
        b0 = (p.get("barrio") or "").strip()
        if not b0 or "(" in b0 or "/" in b0:
            p["barrio"] = g["neighbourhood"][:1].upper() + g["neighbourhood"][1:]
            p["notes"] = (p.get("notes", "") + f" Barrio from OpenStreetMap (researcher wrote: {b0 or 'nothing'}).").strip()
        if g.get("district") and (not (p.get("district") or "").strip() or "(" in p["district"]):
            p["district"] = g["district"]
    if not (p.get("barrio") or "").strip():
        p["barrio"] = p.get("district") or "unknown"
    for k, v in overrides.get(p["id"], {}).items():
        if k == "claims":
            for cn, cv in v.items():
                p["claims"][cn].update(cv)
        else:
            p[k] = v
    p.pop("_batch", None)


def score(p):
    vals = [p["claims"][c]["value"] for c in CLAIMS]
    closed = p["operating"]["value"] == "no"
    first_party = sum(1 for c in CLAIMS if p["claims"][c]["value"] == "yes"
                      and p["claims"][c]["source_type"] in ("own_site", "house_rules", "faq"))
    # best fit first: most yes; then a stated talk policy / talk space; then first-party evidence; then fewer "no"
    return (closed, -vals.count("yes"), -(p["claims"]["talk_policy"]["value"] == "yes")
            - (p["claims"]["talk_space"]["value"] == "yes"), -first_party, vals.count("no"),
            p["operating"]["value"] != "yes", p["name"])


places.sort(key=score)
out = root / "cities" / city / "places.json"
out.write_text(json.dumps(places, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"wrote {out.relative_to(root)}: {len(places)} places, "
      f"{sum(1 for p in places if p['lat'] is not None)} with coordinates")
