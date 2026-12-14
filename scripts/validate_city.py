#!/usr/bin/env python3
"""Check a city folder against cities/SCHEMA.md (schema v1, with the optional "look" block and reasons.json of 2026-12-14).
Python 3 stdlib only.

  python3 scripts/validate_city.py cities/valencia        (add -q to hide warnings)

Exit 0 and "PASS" when the folder is valid; exit 1 and one line per problem otherwise.
Warnings (missing coordinates, claims still unknown) never fail the check.
"""
import json
import re
import sys
from pathlib import Path

CLAIMS = ["terrace", "own_cafe", "talk_space", "talk_policy"]
VALUES = {"yes", "no", "unknown"}
SOURCES = {"own_site", "house_rules", "faq", "google_maps", "review", "third_party", "none"}
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ID = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")

errors, warnings = [], []


def err(where, msg):
    errors.append(f"ERROR  {where}: {msg}")


def warn(where, msg):
    warnings.append(f"warn   {where}: {msg}")


def is_url(s):
    return isinstance(s, str) and re.match(r"^https?://\S+$", s) is not None


def check_config(cfg):
    w = "config.json"
    if cfg.get("schema_version") != 1:
        err(w, "schema_version must be 1")
    for k in ("city", "country", "boundary_note", "updated"):
        if not isinstance(cfg.get(k), str) or not cfg[k].strip():
            err(w, f"'{k}' must be a non-empty string")
    if isinstance(cfg.get("updated"), str) and not DATE.match(cfg["updated"]):
        err(w, "'updated' must be YYYY-MM-DD")
    c = cfg.get("center")
    if not (isinstance(c, list) and len(c) == 2 and all(isinstance(x, (int, float)) for x in c)):
        err(w, "'center' must be [lat, lon]")
    b = cfg.get("bbox")
    if not (isinstance(b, list) and len(b) == 4 and all(isinstance(x, (int, float)) for x in b)
            and b[0] < b[2] and b[1] < b[3]):
        err(w, "'bbox' must be [south, west, north, east] with south < north and west < east")
        return None
    if not isinstance(cfg.get("zoom"), (int, float)):
        err(w, "'zoom' must be a number")
    return b


def check_claim(where, name, c, operating=False):
    w = f"{where}.{name}"
    if not isinstance(c, dict):
        err(w, "must be an object")
        return
    v = c.get("value")
    if v not in VALUES:
        err(w, f"value must be yes / no / unknown, got {v!r}")
        return
    if not isinstance(c.get("date_read"), str) or not DATE.match(c["date_read"]):
        err(w, "date_read must be YYYY-MM-DD")
    if operating:
        if v in ("yes", "no") and not str(c.get("evidence", "")).strip():
            err(w, f"value '{v}' needs evidence")
        return
    st = c.get("source_type")
    if st not in SOURCES:
        err(w, f"source_type must be one of {sorted(SOURCES)}, got {st!r}")
    if v in ("yes", "no"):
        if not is_url(c.get("url")):
            err(w, f"value '{v}' needs a url (http/https)")
        if not str(c.get("evidence", "")).strip():
            err(w, f"value '{v}' needs an evidence quote or photo description")
        if st == "none":
            err(w, f"value '{v}' cannot have source_type 'none'")
    else:
        warn(w, "unknown (a question for outreach)")


def check_place(p, i, bbox, seen):
    pid = p.get("id") if isinstance(p, dict) else None
    w = f"places[{i}]" + (f" {pid}" if pid else "")
    if not isinstance(p, dict):
        err(w, "must be an object")
        return
    if not isinstance(pid, str) or not ID.match(pid):
        err(w, "id must be lowercase a-z 0-9 and hyphens")
    elif pid in seen:
        err(w, "duplicate id")
    seen.add(pid)
    for k in ("name", "address", "barrio"):
        if not isinstance(p.get(k), str) or not p[k].strip():
            err(w, f"'{k}' must be a non-empty string")
    if p.get("website") is not None and not is_url(p.get("website")):
        err(w, "'website' must be an http/https URL, or null when the space has no site of its own")
    lat, lon = p.get("lat"), p.get("lon")
    gs = p.get("geocode_source")
    if gs not in ("nominatim", "nominatim-street", "manual", "none"):
        err(w, f"geocode_source must be nominatim / nominatim-street / manual / none, got {gs!r}")
    elif (gs == "none") != (lat is None and lon is None):
        err(w, "geocode_source 'none' goes with null lat/lon, and only with them")
    if lat is None and lon is None:
        warn(w, "no coordinates (shown in the list, not on the map)")
    elif not (isinstance(lat, (int, float)) and isinstance(lon, (int, float))):
        err(w, "lat and lon must both be numbers or both null")
    elif bbox and not (bbox[0] <= lat <= bbox[2] and bbox[1] <= lon <= bbox[3]):
        err(w, f"coordinates {lat},{lon} fall outside config.bbox")
    dp = p.get("day_pass")
    if dp is not None and not (isinstance(dp, dict) and str(dp.get("text", "")).strip()):
        err(w, "'day_pass' must be null or {text, url}")
    for k in ("email", "phone"):
        if p.get(k) is not None and not isinstance(p[k], str):
            err(w, f"'{k}' must be a string or null")
    if isinstance(p.get("email"), str) and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", p["email"]):
        err(w, f"'email' does not look like an address: {p['email']!r}")
    check_claim(w, "operating", p.get("operating"), operating=True)
    claims = p.get("claims")
    if not isinstance(claims, dict) or sorted(claims) != sorted(CLAIMS):
        err(w, f"'claims' must have exactly these keys: {CLAIMS}")
        return
    for name in CLAIMS:
        check_claim(w + ".claims", name, claims[name])


HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
REASONS = ["policy", "cafe", "terrace"]
RVALUES = {"yes", "no", "not_found", "unclear"}
TONES = ["think", "keep", "outside", "unconfirmed"]
MAP_TONES = ["grey", "paper", "soft", "full"]


def check_contact(cfg):
    c = cfg.get("contact")
    if c is None:
        return
    if "web3forms_key" in c and not (isinstance(c["web3forms_key"], str) and re.fullmatch(r"[0-9a-fA-F-]{36}", c["web3forms_key"])):
        err("config.json.contact", "'web3forms_key' must be a Web3Forms access key (36 characters)")
    if not (isinstance(c, dict) and set(c) <= {"name", "email", "web3forms_key", "web3forms_note"} and isinstance(c.get("email"), str)
            and re.fullmatch(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", c["email"]) and isinstance(c.get("name", ""), str)):
        err("config.json.contact", "must be {\"name\": \"who reads the notes\", \"email\": \"an address\"}")


def check_look(cfg, folder):
    look = cfg.get("look")
    if look is None:
        return
    w = "config.json.look"
    if not isinstance(look, dict):
        err(w, "must be an object")
        return
    for k in ("title", "lede", "tagline", "list_label"):
        if k in look and (not isinstance(look[k], str) or not look[k].strip()):
            err(w, f"'{k}' must be a non-empty string when present")
    for k in ("paper", "ink", "accent"):
        if k in look and not (isinstance(look[k], str) and HEX.match(look[k])):
            err(w, f"'{k}' must be a colour like #1f2430")
    if "banner" in look and look["banner"] != "none":
        err(w, "'banner' may only be \"none\" (no drawn banner when the city has no picture)")
    if "map_tone" in look and look["map_tone"] not in MAP_TONES:
        err(w, f"'map_tone' must be one of {MAP_TONES}")
    tones = look.get("tones")
    if tones is not None:
        if not (isinstance(tones, dict) and set(tones) <= set(TONES)):
            err(w, f"'tones' may only hold {TONES}")
        else:
            for t, d in tones.items():
                if not isinstance(d, dict) or set(d) - {"word", "color"}:
                    err(f"{w}.tones.{t}", "must be an object with 'word' and/or 'color'")
                    continue
                if "word" in d and not (isinstance(d["word"], str) and d["word"].strip()):
                    err(f"{w}.tones.{t}", "'word' must be a non-empty string")
                if "color" in d and not (isinstance(d["color"], str) and HEX.match(d["color"])):
                    err(f"{w}.tones.{t}", "'color' must be a colour like #2d5b45")
    words = look.get("words")
    if words is not None and not (isinstance(words, dict) and set(words) <= set(REASONS) and all(isinstance(v, str) and v.strip() for v in words.values())):
        err(w, "'words' may only hold policy / cafe / terrace, each a non-empty string")
    media = look.get("media")
    if media is None:
        return
    if not isinstance(media, dict):
        err(w + ".media", "must be an object")
        return
    for k in ("video", "poster", "poster_small"):
        f = media.get(k)
        if f is None:
            continue
        if not (isinstance(f, str) and f.startswith("media/") and ".." not in f):
            err(w + ".media", f"'{k}' must be a path inside the city folder's media/ folder")
        elif not (folder / f).is_file():
            # media may be kept out of git (Valencia's film is): a copy without it builds with the drawn banner
            warn(w + ".media", f"'{k}' names {f}, which is not in this copy; the page will draw its banner instead")
        elif k == "video" and not f.lower().endswith(".mp4"):
            err(w + ".media", "'video' must be an .mp4 file")
        elif k != "video" and not f.lower().endswith((".jpg", ".jpeg")):
            err(w + ".media", f"'{k}' must be a .jpg file")
    if media.get("video") and not media.get("poster"):
        err(w + ".media", "a video needs a 'poster' still (shown for reduced motion and before it plays)")
    if (media.get("video") or media.get("poster")) and not str(media.get("alt", "")).strip():
        err(w + ".media", "'alt' must describe the picture in words")
    if media.get("video") and (folder / media["video"]).is_file() and (folder / media["video"]).stat().st_size > 2_000_000:
        warn(w + ".media", "video is over 2 MB; a short muted loop under 1 MB keeps the page light")


def check_prices(folder, place_ids):
    f = folder / "prices.json"
    if not f.exists():
        return None
    w = "prices.json"
    try:
        doc = json.loads(f.read_text(encoding="utf-8"))
    except ValueError as e:
        err(w, f"not valid JSON: {e}")
        return None
    if not isinstance(doc, dict) or doc.get("schema") != "prices/1" or not isinstance(doc.get("places"), dict):
        err(w, "must be an object with schema 'prices/1' and a 'places' object")
        return None
    vat = doc.get("vat")
    if not (isinstance(vat, dict) and isinstance(vat.get("rate"), (int, float)) and 0 <= vat["rate"] < 1 and str(vat.get("name", "")).strip()):
        err(w, "'vat' must be {\"rate\": 0.21, \"name\": \"IVA\"}")
    if not (isinstance(doc.get("read_on"), str) and DATE.match(doc["read_on"])):
        err(w, "'read_on' must be YYYY-MM-DD")
    n = 0
    for pid, d in doc["places"].items():
        pw = f"{w} {pid}"
        if pid not in place_ids:
            err(pw, "id is not in places.json")
        if not isinstance(d, dict) or set(d) - {"day", "month"}:
            err(pw, "may only hold 'day' and 'month'")
            continue
        for per, c in d.items():
            cw = f"{pw}.{per}"
            if not isinstance(c, dict):
                err(cw, "must be an object")
                continue
            if not (isinstance(c.get("eur"), (int, float)) and c["eur"] > 0):
                err(cw, "'eur' must be the published amount, a positive number")
            if c.get("iva") not in ("plus", "incl", "unstated"):
                err(cw, "'iva' must be plus / incl / unstated, as the page says")
            if not str(c.get("quote", "")).strip():
                err(cw, "'quote' must copy the page's words")
            if c.get("iva") in ("plus", "incl") and not re.search(r"(?i)iva|vat|impuesto|tax", str(c.get("quote", "")) + " " + str(c.get("iva_quote") or "")):
                err(cw, "an 'iva' of plus or incl needs the page's VAT words in 'quote' or 'iva_quote'")
            if not is_url(c.get("url")):
                err(cw, "'url' must be the page the price is on")
            if not (isinstance(c.get("date_read"), str) and DATE.match(c["date_read"])):
                err(cw, "'date_read' must be YYYY-MM-DD")
            n += 1
    for pid, why in (doc.get("none") or {}).items():
        if pid not in place_ids:
            err(f"{w} none.{pid}", "id is not in places.json")
        if not str(why).strip():
            err(f"{w} none.{pid}", "say why there is no price")
    return n


def check_changelog(folder):
    f = folder / "changelog.json"
    if not f.exists():
        return None
    w = "changelog.json"
    try:
        doc = json.loads(f.read_text(encoding="utf-8"))
    except ValueError as e:
        err(w, f"not valid JSON: {e}")
        return None
    if not isinstance(doc, dict) or doc.get("schema") != "changelog/1" or not isinstance(doc.get("entries"), list):
        err(w, "must be an object with schema 'changelog/1' and an 'entries' list")
        return None
    for i, e in enumerate(doc["entries"]):
        ew = f"{w} entries[{i}]"
        if not isinstance(e, dict):
            err(ew, "must be an object"); continue
        if not (isinstance(e.get("date"), str) and DATE.match(e["date"])):
            err(ew, "'date' must be YYYY-MM-DD")
        if e.get("kind") not in ("data", "site"):
            err(ew, "'kind' must be data or site")
        if not str(e.get("en", "")).strip():
            err(ew, "'en' must say what changed")
    return len(doc["entries"])


def check_i18n(folder, place_ids):
    f = folder / "i18n" / "es.json"
    if not f.exists():
        return None
    w = "i18n/es.json"
    try:
        doc = json.loads(f.read_text(encoding="utf-8"))
    except ValueError as e:
        err(w, f"not valid JSON: {e}")
        return None
    look = doc.get("look") or {}
    if set(look.get("tones") or {}) - set(TONES):
        err(w, f"look.tones may only hold {TONES}")
    if set(look.get("words") or {}) - set(REASONS):
        err(w, f"look.words may only hold {REASONS}")
    for part in ("notes", "price_none"):
        for pid, text in (doc.get(part) or {}).items():
            if pid not in place_ids:
                err(f"{w} {part}.{pid}", "id is not in places.json")
            if not str(text).strip():
                err(f"{w} {part}.{pid}", "empty text")
    return len(doc.get("notes") or {})


def check_reasons(folder, place_ids):
    f = folder / "reasons.json"
    if not f.exists():
        return None
    w = "reasons.json"
    try:
        doc = json.loads(f.read_text(encoding="utf-8"))
    except ValueError as e:
        err(w, f"not valid JSON: {e}")
        return None
    if not isinstance(doc, dict) or doc.get("schema") != "reasons/1" or not isinstance(doc.get("places"), list):
        err(w, "must be an object with schema 'reasons/1' and a 'places' array")
        return None
    seen = set()
    for i, r in enumerate(doc["places"]):
        rw = f"{w} places[{i}]" + (f" {r.get('id')}" if isinstance(r, dict) else "")
        if not isinstance(r, dict):
            err(rw, "must be an object")
            continue
        if r.get("id") not in place_ids:
            err(rw, "id is not in places.json")
        if r.get("id") in seen:
            err(rw, "duplicate id")
        seen.add(r.get("id"))
        if r.get("status") not in ("yes", "no", "unverified"):
            err(rw, "status must be yes / no / unverified")
        if not isinstance(r.get("date_read"), str) or not DATE.match(r["date_read"]):
            err(rw, "date_read must be YYYY-MM-DD")
        rs = r.get("reasons")
        if not isinstance(rs, dict) or sorted(rs) != sorted(REASONS):
            err(rw, f"'reasons' must have exactly these keys: {REASONS}")
            continue
        for k in REASONS:
            c = rs[k]
            if not isinstance(c, dict) or c.get("value") not in RVALUES:
                err(f"{rw}.{k}", f"value must be one of {sorted(RVALUES)}")
                continue
            if c["value"] == "yes" and not (str(c.get("quote", "")).strip() and is_url(c.get("url"))):
                err(f"{rw}.{k}", "a yes needs the quote and the page (url) that show it")
            if "voice" in c or "voice_words" in c:
                if k != "policy" or c["value"] != "yes" or c.get("voice") != "low":
                    err(f"{rw}.{k}", "'voice' may only be 'low', on a policy reason that is yes")
                elif not (isinstance(c.get("voice_words"), str) and c["voice_words"].strip() and c["voice_words"] in str(c.get("quote", ""))):
                    err(f"{rw}.{k}", "'voice_words' must be the words of the quote that limit the voice, copied exactly")
        has_yes = any(isinstance(rs[k], dict) and rs[k].get("value") == "yes" for k in REASONS)
        if (r.get("status") == "yes") != has_yes:
            err(rw, "status is yes exactly when at least one reason is yes")
    missing = place_ids - seen
    if missing:
        err(w, f"no entry for {len(missing)} place(s) of places.json, e.g. {sorted(missing)[:3]}")
    return sum(1 for r in doc["places"] if isinstance(r, dict) and r.get("status") == "yes")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if len(args) != 1:
        sys.exit(__doc__)
    folder = Path(args[0])
    try:
        cfg = json.loads((folder / "config.json").read_text(encoding="utf-8"))
        places = json.loads((folder / "places.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        sys.exit(f"ERROR  cannot read {folder}: {e}")
    bbox = check_config(cfg) if isinstance(cfg, dict) else err("config.json", "must be an object")
    if not isinstance(places, list) or not places:
        err("places.json", "must be a non-empty JSON array")
        places = []
    seen = set()
    for i, p in enumerate(places):
        check_place(p, i, bbox, seen)
    if isinstance(cfg, dict):
        check_look(cfg, folder)
        check_contact(cfg)
    passing = check_reasons(folder, {p.get("id") for p in places if isinstance(p, dict)})
    nprices = check_prices(folder, {p.get("id") for p in places if isinstance(p, dict)})
    nes = check_i18n(folder, {p.get("id") for p in places if isinstance(p, dict)})
    nch = check_changelog(folder)
    if "-q" not in sys.argv:
        for line in warnings:
            print(line)
    for line in errors:
        print(line)
    extra = f", reasons.json: {passing} passing" if passing is not None else ", no reasons.json (the page reads the claims)"
    if nprices is not None:
        extra += f", prices.json: {nprices} prices"
    if nes is not None:
        extra += f", i18n/es.json: {nes} notes"
    if nch is not None:
        extra += f", changelog.json: {nch} entries"
    print(f"{folder}: {len(places)} places, {len(errors)} errors, {len(warnings)} warnings{extra}")
    if errors:
        print("FAIL")
        sys.exit(1)
    print("PASS")


main()
