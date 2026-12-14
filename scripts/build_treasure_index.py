#!/usr/bin/env python3
"""Comparison page for the 2026-12-07 treasure maps: one self-contained file, stills embedded (JPEG, kept under 1 MB).

  python3 scripts/build_treasure_index.py   ->  mocks/treasure_2026-12-07/index.html
Needs the stills in mocks/treasure_2026-12-07/proof/small/ (made from proof/<v>_1280.png and <v>_390.png with sips).
"""
import base64, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
T = ROOT / "mocks/treasure_2026-12-07"
V = json.loads((ROOT / "working files/research/verify_2026-12-07/VERIFIED.json").read_text())
VARIANTS = [
    ("opus", "Claude Opus 5.5", "The Talker's Chart", "Parchment chart, red X for each find, wax seal when stamped. Clue line per place. Route on request. Each reason links to its source page. Owners can leave a note, visitors can fix a fact or add a place (kept in the browser, exported as a file for the map keeper)."),
    ("astra", "Codex gpt-6-astra", "The Talking Trail", "Numbered pins on a pale chart, a find card for the chosen place, a round stamp in the header. Filters show counts. A fit-all button."),
    ("gemini", "Gemini 4 Neon (high)", "The Valencia Voice-Work Chart", "Ringed X markers with coloured reason dots, a wax-seal button on each card, a dashed trail. On a phone the list slides up as a field log."),
]
def img(name):
    return "data:image/jpeg;base64," + base64.b64encode((T / "proof/small" / name).read_bytes()).decode()
def extra(key):
    if not (T / "proof/small" / f"{key}_notes_1280.jpg").exists():
        return ""
    return f"""<p style="margin:14px 0 8px">Notes from owners and visitors: an owner note and a fix on a place (left), a suggested new place on a phone (right).</p>
  <div class="shots"><figure><img src="{img(key + '_notes_1280.jpg')}" alt="owner note in a popup"><figcaption>1280 × 900</figcaption></figure>
  <figure class="ph"><img src="{img(key + '_notes_390.jpg')}" alt="suggested place on a phone"><figcaption>390 × 844</figcaption></figure></div>"""
cards = []
for key, model, title, idea in VARIANTS:
    cards.append(f"""<section class="v">
  <div class="hd"><h2>{title}</h2><span class="m">{model}</span></div>
  <p>{idea}</p>
  <div class="shots"><figure><img src="{img(key + '_1280.jpg')}" alt="{title} on a laptop"><figcaption>1280 × 900</figcaption></figure>
  <figure class="ph"><img src="{img(key + '_390.jpg')}" alt="{title} on a phone"><figcaption>390 × 844</figcaption></figure></div>
  {extra(key)}
  <a class="open" href="{key}.html">Open the live map</a>
</section>""")
n = {r: sum(r in p["reasons"] for p in V) for r in ("policy", "terrace", "cafe")}
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Treasure maps, three models</title>
<style>
:root{{--bg:#fff;--soft:#f5f5f7;--ink:#1d1d1f;--mut:#86868b;--line:#e8e8ed}}
@media (prefers-color-scheme:dark){{:root{{--bg:#000;--soft:#1c1c1e;--ink:#f5f5f7;--mut:#8e8e93;--line:#2c2c2e}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 -apple-system,"SF Pro Text",system-ui,sans-serif}}
main{{max-width:1180px;margin:0 auto;padding:28px 20px 60px}}
h1{{font-size:34px;font-weight:700;letter-spacing:-.022em;margin:0 0 6px}}
.sub{{color:var(--mut);margin:0 0 22px}}
.v{{background:var(--soft);border-radius:16px;padding:18px 18px 16px;margin:0 0 18px}}
.v .hd{{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap}}
.v h2{{font-size:21px;font-weight:600;margin:0}}
.m{{font-size:12.5px;background:var(--ink);color:var(--bg);border-radius:999px;padding:2px 10px}}
.v p{{margin:6px 0 12px;color:var(--mut)}}
.shots{{display:flex;gap:14px;align-items:flex-start;flex-wrap:wrap}}
figure{{margin:0}} figure img{{display:block;width:760px;max-width:100%;border-radius:10px;border:1px solid var(--line)}}
.ph img{{width:240px}}
figcaption{{font-size:12.5px;color:var(--mut);margin-top:4px}}
.open{{display:inline-block;margin-top:12px;background:var(--ink);color:var(--bg);text-decoration:none;border-radius:999px;padding:7px 16px;font-weight:600}}
.note{{color:var(--mut);font-size:13px}}
</style></head><body><main>
<h1>Treasure maps, three models</h1>
<p class="sub">{len(V)} verified places. Talk rule {n['policy']} · Terrace {n['terrace']} · Café {n['cafe']}. Same brief and same data for all three.</p>
{''.join(cards)}
<p class="note">Live maps open from this folder in a browser: <code>python3 -m http.server 8741 --bind 127.0.0.1 --directory mocks</code>, then <code>http://127.0.0.1:8741/treasure_2026-12-07/</code>. Full-size stills and click logs: <code>proof/</code>.</p>
</main></body></html>"""
(T / "index.html").write_text(page)
print(f"index.html {len(page)//1024} KB")
