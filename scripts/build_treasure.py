#!/usr/bin/env python3
"""Build the treasure-hunt map variants of 2026-12-07 from the verified list.

  python3 scripts/build_treasure.py

Reads  working files/research/verify_2026-12-07/VERIFIED.json  (list of places that passed: id, name, barrio, lat, lon,
       reasons ⊂ {policy, terrace, cafe}, urls {reason: evidence page})
Writes mocks/treasure_2026-12-07/<variant>.html for every mocks/treasure_2026-12-07/src/<variant>.tpl.html (placeholder
       __PLACES__) and every src/<variant>.raw.html (an outside model's file: the block between /*DATA-START*/ and
       /*DATA-END*/ is replaced, nothing else is touched).
Never hand-edit the built files; edit the source and rebuild.
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = ROOT / "working files/research/verify_2026-12-07/VERIFIED.json"
OUT = ROOT / "mocks/treasure_2026-12-07"

places = json.loads(DATA.read_text())
for p in places:
    assert p["reasons"] and set(p["reasons"]) <= {"policy", "terrace", "cafe"}, p["id"]
    assert all(p["urls"].get(r) for r in p["reasons"]), f"{p['id']}: a reason without its evidence page"
js = json.dumps(places, ensure_ascii=False)

for src in sorted((OUT / "src").glob("*.html")):
    name = src.name.split(".")[0]
    text = src.read_text()
    if src.name.endswith(".tpl.html"):
        built = text.replace("__PLACES__", js)
    elif src.name.endswith(".raw.html"):
        block = "/*DATA-START*/\nconst PLACES = " + js + ";\n/*DATA-END*/"
        built, n = re.subn(r"/\*DATA-START\*/.*?/\*DATA-END\*/", lambda m: block, text, flags=re.S)
        if n != 1:
            sys.exit(f"{src.name}: expected one DATA block, found {n}")
    else:
        continue
    (OUT / f"{name}.html").write_text(built)
    print(f"built {name}.html  ({len(places)} places, {len(built)//1024} KB)")
