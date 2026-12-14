#!/usr/bin/env python3
"""Make mocks/stet_2026-12-14/outloud-compare/OUT_LOUD_for-Jade.html: Jade's two chosen design pictures beside stills of the
built "Out Loud" page, plus three stills of it in use. One self-contained file (small inline JPEGs). Needs macOS `sips`.

  python3 scripts/make_outloud_compare.py

Its folder is kept out of git (it holds her pictures and stills of her film). Re-run after new stills.
"""
import base64, datetime, html, pathlib, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
DESIGN = ROOT / "inbox/1214-designs-from Astra"
PROOF = ROOT / "mocks/stet_2026-12-14/proof"
OUT = ROOT / "mocks/stet_2026-12-14/outloud-compare/OUT_LOUD_for-Jade.html"
E = html.escape

def jpg(path, width):
    with tempfile.TemporaryDirectory() as d:
        out = pathlib.Path(d) / "x.jpg"
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "62", "--resampleWidth", str(width), str(path), "--out", str(out)],
                       check=True, capture_output=True)
        return "data:image/jpeg;base64," + base64.b64encode(out.read_bytes()).decode()

PAIRS = [
    ("Desktop", DESIGN / "Out-Loud-Agents.png", PROOF / "outloud/final_1350.png", 900),
    ("Phone", DESIGN / "Out-Loud-Phone.png", PROOF / "outloud/final_430.png", 380),
]
USE = [
    ("A row opened: the reason in bold, the space's own words, a rough English line, the page and the day read",
     PROOF / "clicks/outloud_390/ol_card_03.png"),
    ("A marker tapped: its name and type above it, as in your picture", PROOF / "clicks/outloud_390/ol_marker_sel.png"),
    ("Desktop, a row opened: the map flies to it", PROOF / "clicks/outloud_1280/ol_row03_open.png"),
]
DIFF = [
    "The map is the real OpenStreetMap, washed to cream (the “soft” tone), not a drawn sketch: the 52 real places need their real streets. Street names show through. A drawn map is still possible later (your open map-tone pick).",
    "The places are the real ones: 31 numbered (1 think out loud, 3 keep it down, 13 take it outside, 14 unconfirmed) and 21 small faint dots (read, no reason to talk).",
    "Nothing is open at first (your picture shows 01 open): the page starts with the whole city. In the centre (l’Eixample, Russafa) the markers crowd; zoom in or tap a row.",
    "On the phone, tapping a marker opens its row below the map; “On the map ↑” inside a row brings the map back.",
    "Fonts: Source Serif 4 and DM Sans, both open-licence and inside the page (no outside request).",
    "The film plays once at the top and holds its last frame, as before. Its credit moved to the footer, because your picture has none under it.",
]

def fig(cap, src, w):
    return f'<figure><img src="{jpg(src, w)}" alt="{E(cap)}"><figcaption>{E(cap)}</figcaption></figure>'

body = []
for name, d, b, w in PAIRS:
    body.append(f'<h2>{name}</h2><div class="pair{" phone" if w < 500 else ""}">{fig("Your picture", d, w)}{fig("Built, with the real data", b, w)}</div>')
body.append('<h2>In use (every control was pressed by real input)</h2><div class="use">' + "".join(fig(c, p, 380) for c, p in USE) + "</div>")
body.append("<h2>Where it differs from your pictures</h2><ul>" + "".join(f"<li>{E(x)}</li>" for x in DIFF) + "</ul>")

page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Out Loud: your design, built</title><style>
body{{margin:0;padding:20px;background:#fcf8ee;color:#1d2a24;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif}}
h1{{font:700 30px/1.15 Georgia,serif;margin:0 0 6px}} h2{{font:600 19px/1.3 Georgia,serif;margin:28px 0 10px}}
.lead{{color:#555;max-width:44em;margin:0}} .pair,.use{{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start}}
figure{{margin:0;flex:1 1 300px;max-width:100%}} img{{display:block;width:100%;height:auto;border:1px solid #e6dfcf;border-radius:6px}}
figcaption{{font-size:13px;color:#555;margin-top:5px}} .use figure,.phone figure{{flex:1 1 240px;max-width:380px}} li{{margin:0 0 8px;max-width:46em}}
</style></head><body><h1>Out Loud: your design, built with the real data</h1>
<p class="lead">READY FOR JADE. Nothing committed, pushed or published. Made {datetime.datetime.now():%d %b %Y %H:%M}.</p>
{''.join(body)}</body></html>"""
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(page)
print(f"wrote {OUT.relative_to(ROOT)} ({len(page)//1024} KB)")
