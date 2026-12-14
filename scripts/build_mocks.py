#!/usr/bin/env python3
"""Build the map mocks: inject a city's data into each template.

  python3 scripts/build_mocks.py            # real data: cities/valencia
  python3 scripts/build_mocks.py --city X   # another city folder
  python3 scripts/build_mocks.py --sample   # mocks/src/sample_places.json (fake rows, for layout work)

Reads  mocks/src/<name>.template.html   (placeholders __PLACES_JSON__ and __CONFIG_JSON__)
Writes mocks/<name>.html                (one self-contained file each; never read back by this script)
"""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
args = sys.argv[1:]
city = args[args.index("--city") + 1] if "--city" in args else "valencia"
cfg = json.loads((root / "cities" / city / "config.json").read_text(encoding="utf-8"))
if "--sample" in args:
    places = json.loads((root / "mocks" / "src" / "sample_places.json").read_text(encoding="utf-8"))
else:
    places = json.loads((root / "cities" / city / "places.json").read_text(encoding="utf-8"))


# the order of places.json is the display order inside one fit score ("best fit first" is decided by the data)
for i, pl in enumerate(places):
    pl["_rank"] = i


def emb(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


n = 0
for tpl in sorted((root / "mocks" / "src").glob("*.template.html")):
    html = tpl.read_text(encoding="utf-8")
    if "__PLACES_JSON__" not in html or "__CONFIG_JSON__" not in html:
        sys.exit(f"{tpl.name}: missing __PLACES_JSON__ or __CONFIG_JSON__ placeholder")
    html = html.replace("__PLACES_JSON__", emb(places)).replace("__CONFIG_JSON__", emb(cfg))
    out = root / "mocks" / tpl.name.replace(".template.html", ".html")
    out.write_text(html, encoding="utf-8")
    n += 1
    print(f"built {out.relative_to(root)}  ({len(places)} places, {out.stat().st_size // 1024} KB)")
if n == 0:
    sys.exit("no templates in mocks/src/")
