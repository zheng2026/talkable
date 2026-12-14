#!/usr/bin/env python3
"""Build the website into site/ (kept out of git), ready for a static host such as Vercel. Python 3 stdlib only.

  python3 scripts/build_site.py [--no-media]

For every city folder in cities/ (folders starting with "_" are test data and are skipped):
  site/<city>/index.html             the city page (scripts/build_city_page.py --out … --data-link ../cities/<city> --index-only)
  site/<city>/<film and poster>      only when the city has media and --no-media is not given
  site/cities/<city>/*.json          the city's data files, linked from the page for agents and builders
site/index.html lists the cities; with one city, site/vercel.json also sends "/" to it.
--no-media leaves every city's picture or film out (the pages draw their banner): publishing a film is its owner's call.
Never hand-edit site/; rebuild it.
"""
import json, pathlib, shutil, subprocess, sys, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
NOMEDIA = "--no-media" in sys.argv[1:]

if SITE.exists():
    keep = SITE / ".vercel"            # the host's link to its project, if any, survives a rebuild
    saved = None
    if keep.exists():
        saved = ROOT / ".vercel_keep_tmp"; shutil.rmtree(saved, ignore_errors=True); shutil.move(str(keep), saved)
    shutil.rmtree(SITE)
    SITE.mkdir()
    if saved:
        shutil.move(str(saved), keep)
else:
    SITE.mkdir()

cities = sorted(p.name for p in (ROOT / "cities").iterdir() if p.is_dir() and not p.name.startswith("_") and (p / "config.json").exists())
rows = []
for c in cities:
    cmd = [sys.executable, str(ROOT / "scripts/build_city_page.py"), c, "--out", str(SITE / c), "--data-link", f"../cities/{c}", "--index-only"]
    if NOMEDIA:
        cmd.append("--no-media")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"{c}: build failed\n{r.stdout}{r.stderr}")
    print(r.stdout.strip())
    (SITE / "cities" / c).mkdir(parents=True)
    for f in ("config.json", "places.json", "reasons.json", "prices.json"):
        if (ROOT / "cities" / c / f).exists():
            shutil.copy2(ROOT / "cities" / c / f, SITE / "cities" / c / f)
    if (ROOT / "cities" / c / "i18n").is_dir():
        shutil.copytree(ROOT / "cities" / c / "i18n", SITE / "cities" / c / "i18n")
    cfg = json.loads((ROOT / "cities" / c / "config.json").read_text())
    rows.append(f'<li><a href="/{html.escape(c)}/">{html.escape(cfg.get("city", c))}</a></li>')

(SITE / "index.html").write_text(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Talkable</title>
<style>body{{margin:0;padding:40px 24px;background:#fcf8ee;color:#1d2a24;font:17px/1.5 Georgia,serif}}h1{{font-size:40px;margin:0 0 8px}}
a{{color:#1d2a24}}</style></head><body><h1>Talkable</h1><p>Some of us work by talking. Pick a city:</p><ul>{''.join(rows)}</ul>
<p><a href="https://github.com/zheng2026/talkable">Add your city</a></p></body></html>
""")
if len(cities) == 1:
    (SITE / "vercel.json").write_text(json.dumps({"redirects": [{"source": "/", "destination": f"/{cities[0]}/", "permanent": False}],
                                                  "trailingSlash": True}, indent=1) + "\n")
# `vercel link` writes .env.local (a private token) and .gitignore into the folder it links: never upload them
(SITE / ".vercelignore").write_text(".env*\n.gitignore\n.vercel\n")
total = sum(f.stat().st_size for f in SITE.rglob("*") if f.is_file() and ".vercel" not in f.parts)
print(f"site/: {len(cities)} city page(s), {'no media' if NOMEDIA else 'with media where a city has it'}, {total/1e6:.1f} MB")
