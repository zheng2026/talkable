#!/usr/bin/env python3
"""Rough daylight MODEL for a co-working space, from OpenStreetMap + the floor the space is on.

  python3 scripts/light_model.py <n> [<n> ...]      # row numbers (places.json order)
  writes working files/research/light_model.json    (merged: existing rows kept, given rows replaced)

This is a simulation, not a claim. For each place it:
  1. fetches OSM buildings, streets and open spaces around the stored coordinates (Overpass API);
  2. picks the space's building (matching house number, else the one containing the point, else nearest);
  3. takes the facade as facing the nearest named street, and casts a ray out from the facade;
  4. finds the first other building the ray hits (distance W, height H from height / building:levels);
  5. obstruction angle theta = atan((H - window height) / W), window height from the floor
     (street level 1.5 m, each floor above +3.2 m; unknown floor computed both ways);
  6. counts minutes of direct sun on that facade on 21 March and 21 December in Valencia
     (sun above theta and within 80 degrees of the facade's direction), plus a sky-view share.

Known limits: one facade only (the street side); inner courtyards, skylights, trees, balconies and
glass size are ignored; a missing OSM height falls back to 5 floors and is flagged.
"""
import json
import math
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

root = Path(__file__).resolve().parent.parent
OUT = root / "working files/research/light_model.json"
FLOOR_H = 3.2
LAT0 = 39.47

places = json.loads((root / "cities/valencia/places.json").read_text(encoding="utf-8"))


def floors_by_n():
    d = {}
    for fp in (root / "working files/research").glob("floors_*.json"):
        for r in json.loads(fp.read_text(encoding="utf-8")):
            d[r["n"]] = r
    return d


def xy(lat, lon):  # local metres around the point
    return ((lon - LON0) * 111320 * math.cos(math.radians(LAT0)), (lat - LAT00) * 110540)


MIRRORS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter",
           "https://overpass.private.coffee/api/interpreter"]


def overpass(lat, lon):
    q = f"""[out:json][timeout:40];
(way(around:110,{lat},{lon})[building];
 way(around:80,{lat},{lon})[highway][name];
 way(around:150,{lat},{lon})[leisure~"park|garden"];
 way(around:150,{lat},{lon})[place=square];);
out geom tags;"""
    last = None
    for attempt in range(4):
        url = MIRRORS[attempt % len(MIRRORS)]
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({"data": q}).encode(),
                                         headers={"User-Agent": "cowork-map-research/0.1"})
            with urllib.request.urlopen(req, timeout=45) as r:
                return json.load(r)["elements"]
        except Exception as e:
            last = e
            time.sleep(4 + 4 * attempt)
    raise last


def poly(el):
    return [xy(p["lat"], p["lon"]) for p in el.get("geometry", [])]


def inside(pt, pg):
    x, y = pt
    c = False
    for i in range(len(pg)):
        x1, y1 = pg[i]
        x2, y2 = pg[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / ((y2 - y1) or 1e-9) + x1:
            c = not c
    return c


def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / ((dx * dx + dy * dy) or 1e-9)))
    cx, cy = ax + t * dx, ay + t * dy
    return math.hypot(px - cx, py - cy), (cx, cy)


def ray_hits(o, d, pg):
    """distances along ray o + t*d (t>0) where it crosses polygon edges"""
    ts = []
    for i in range(len(pg)):
        (x1, y1), (x2, y2) = pg[i - 1], pg[i]
        ex, ey = x2 - x1, y2 - y1
        den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-9:
            continue
        t = ((x1 - o[0]) * ey - (y1 - o[1]) * ex) / den
        u = ((x1 - o[0]) * d[1] - (y1 - o[1]) * d[0]) / den
        if t > 0.05 and 0 <= u <= 1:
            ts.append(t)
    return ts


def height(tags):
    h = tags.get("height") or tags.get("building:height")
    if h:
        m = re.match(r"[\d.]+", h)
        if m:
            return float(m.group(0)), "height tag"
    lv = tags.get("building:levels")
    if lv and re.match(r"^\d+", lv):
        return int(re.match(r"^\d+", lv).group(0)) * FLOOR_H + 1.0, f"{lv} levels"
    return 5 * FLOOR_H + 1.0, "no OSM height: 5 floors assumed"


def sun_pos(dt_utc, lat, lon):
    """NOAA-style approximation: altitude, azimuth (deg, azimuth clockwise from north)."""
    doy = dt_utc.timetuple().tm_yday
    hr = dt_utc.hour + dt_utc.minute / 60
    g = 2 * math.pi / 365 * (doy - 1 + (hr - 12) / 24)
    eqt = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g) - 0.040849 * math.sin(2 * g))
    decl = 0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g) + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g)
    tst = hr * 60 + eqt + 4 * lon
    ha = math.radians(tst / 4 - 180)
    la = math.radians(lat)
    cz = math.sin(la) * math.sin(decl) + math.cos(la) * math.cos(decl) * math.cos(ha)
    zen = math.acos(max(-1, min(1, cz)))
    az = math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(la) - math.tan(decl) * math.cos(la))) + 180
    return 90 - math.degrees(zen), az % 360


def sun_minutes(facade_az, theta, lat, lon, month, day):
    mins = 0
    t = datetime(2026, month, day, 4, 0, tzinfo=timezone.utc)
    while t.hour < 20:
        alt, az = sun_pos(t, lat, lon)
        diff = abs((az - facade_az + 180) % 360 - 180)
        if alt > max(theta, 0) and diff < 80:
            mins += 10
        t += timedelta(minutes=10)
    return mins


def window_heights(f):
    v, txt = f.get("value"), (f.get("level_text") or "").lower()
    m = re.search(r"(planta|piso|floor)\s*(\d+)|(\d+)\s*(ª|º|st|nd|rd|th)?\s*(planta|floor)", txt)
    if v == "upper":
        if "entresuelo" in txt:
            return [1.5 + 2.6], "entresuelo"
        n = int(m.group(2) or m.group(3)) if m else 1
        return [1.5 + n * FLOOR_H], f"floor {n}"
    if v == "multi":
        nums = [int(x) for x in re.findall(r"planta\s*(\d+)", txt)]
        if nums:
            return [1.5 + max(nums) * FLOOR_H, 1.5 + min(nums) * FLOOR_H], f"floors {min(nums)}–{max(nums)}"
        return [1.5, 1.5 + FLOOR_H], "street level + one above (assumed)"
    if v == "ground_only":
        return [1.5], "street level"
    return [1.5, 1.5 + FLOOR_H], "unknown floor: street level or first floor"


def model(n):
    global LON0, LAT00
    p = places[n - 1]
    lat, lon = p["lat"], p["lon"]
    LON0, LAT00 = lon, lat
    els = overpass(lat, lon)
    bld = [e for e in els if e["type"] == "way" and "building" in e.get("tags", {}) and len(e.get("geometry", [])) > 2]
    streets = [e for e in els if e["type"] == "way" and "highway" in e.get("tags", {})]
    opens = [e for e in els if e.get("tags", {}).get("leisure") in ("park", "garden") or e.get("tags", {}).get("place") == "square"]
    num = re.search(r",\s*(\d+)", p["address"])
    num = num.group(1) if num else None
    sname = p["address"].split(",")[0].strip().lower()
    def near(b):
        g = poly(b)
        return min(seg_dist((0, 0), g[i - 1], g[i])[0] for i in range(len(g)))
    own, how = None, ""
    cands = [b for b in bld if num and b["tags"].get("addr:housenumber", "").split(";")[0].strip() == num]
    if cands:
        own, how = min(cands, key=near), "OSM house number match"
    if not own:
        for b in bld:
            if inside((0, 0), poly(b)):
                own, how = b, "building containing the stored point"
    if not own and bld:
        own, how = min(bld, key=near), "nearest building (weak match)"
    if not own or not streets:
        return {"n": n, "error": "no building or street in OSM around the point"}
    named = [s_ for s_ in streets if (s_["tags"].get("name") or "").lower() == sname] or streets
    sgeo = [[xy(q["lat"], q["lon"]) for q in s_["geometry"]] for s_ in named]
    street = named[0]["tags"].get("name")
    def dist_to_street(pt):
        return min(seg_dist(pt, g[i - 1], g[i])[0] for g in sgeo for i in range(1, len(g)))
    own_pg = poly(own)
    cx = sum(q[0] for q in own_pg) / len(own_pg); cy = sum(q[1] for q in own_pg) / len(own_pg)
    best = None
    for i in range(len(own_pg)):
        (x1, y1), (x2, y2) = own_pg[i - 1], own_pg[i]
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 3:
            continue
        mid = ((x1 + x2) / 2, (y1 + y2) / 2)
        dd = dist_to_street(mid)
        if best is None or dd < best[0]:
            best = (dd, mid, (x1, y1, x2, y2))
    _, mid, (x1, y1, x2, y2) = best
    nx, ny = (y2 - y1), -(x2 - x1)
    L = math.hypot(nx, ny); nx, ny = nx / L, ny / L
    if (mid[0] - cx) * nx + (mid[1] - cy) * ny < 0:
        nx, ny = -nx, -ny
    az = (math.degrees(math.atan2(nx, ny)) + 360) % 360
    d = (nx, ny)
    origin = (mid[0] + nx * 0.5, mid[1] + ny * 0.5)
    start = 0.0
    W, H, hsrc, hit = None, None, "", None
    for b in bld:
        if b is own:
            continue
        ts = [t for t in ray_hits(origin, d, poly(b)) if t > 1.0]
        if ts and (W is None or min(ts) - start < W):
            W, hit = min(ts) - start, b
    if hit:
        H, hsrc = height(hit["tags"])
    open_ray = []
    for o in opens:
        if o["type"] == "way" and any(t < 120 for t in ray_hits(origin, d, poly(o))):
            open_ray.append(o["tags"].get("name") or o["tags"].get("leisure") or "open space")
    f = FLOORS.get(n, {})
    whs, wlabel = window_heights(f)
    runs = []
    for wh in whs:
        if W is None or W > 100:
            theta = 5.0
        else:
            theta = max(0.0, math.degrees(math.atan2(max(H - wh, 0), W)))
        runs.append({"window_m": round(wh, 1), "theta_deg": round(theta, 1),
                     "sun_min_mar21": sun_minutes(az, theta, lat, lon, 3, 21),
                     "sun_min_dec21": sun_minutes(az, theta, lat, lon, 12, 21),
                     "sky_view": round((90 - theta) / 90, 2)})
    own_h, own_hsrc = height(own["tags"])
    return {"n": n, "id": p["id"], "name": p["name"], "building_match": how,
            "own_building_height_m": round(own_h, 1), "own_height_source": own_hsrc,
            "facade_faces_deg": round(az), "facade_faces": "N NE E SE S SW W NW".split()[round(az / 45) % 8],
            "street": street, "street_gap_m": round(W, 1) if W else None,
            "opposite_height_m": round(H, 1) if H else None, "opposite_height_source": hsrc,
            "open_space_in_front": sorted(set(open_ray)), "floor_basis": wlabel, "runs": runs,
            "geocode_source": p.get("geocode_source", ""), "date": datetime.now().strftime("%Y-%m-%d")}


FLOORS = floors_by_n()
if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]]
    if not ns:
        sys.exit(__doc__)
    data = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for n in ns:
        try:
            r = model(n)
        except Exception as e:
            r = {"n": n, "error": f"{type(e).__name__}: {str(e)[:150]}"}
        data[str(n)] = r
        OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")  # save after every place
        print(json.dumps(r, ensure_ascii=False)[:400], flush=True)
        time.sleep(2)
