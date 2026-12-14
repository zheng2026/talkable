#!/usr/bin/env python3
"""Make mocks/stet_2026-12-14/outloud-compare/BANNER_OPTIONS_for-Jade.html: the two ways a city without Jade's painting can
still look finished. (1) the drawn banner the page makes itself (stills of the test city); (2) a DRAFT picture brief a city's
agent could follow with an image model. The brief is a draft for Jade: it is not in the city guide until she says so.

  python3 scripts/make_banner_options.py

One self-contained file (small inline JPEGs). Needs macOS `sips`. Its folder is kept out of git.
"""
import base64, datetime, html, pathlib, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
PROOF = ROOT / "mocks/stet_2026-12-14/proof/outloud"
OUT = ROOT / "mocks/stet_2026-12-14/outloud-compare/BANNER_OPTIONS_for-Jade.html"
E = html.escape

def jpg(path, width):
    with tempfile.TemporaryDirectory() as d:
        out = pathlib.Path(d) / "x.jpg"
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "70", "--resampleWidth", str(width), str(path), "--out", str(out)],
                       check=True, capture_output=True)
        return "data:image/jpeg;base64," + base64.b64encode(out.read_bytes()).decode()

BRIEF = [
    ("Size", "1760 × 880 pixels (2 : 1), JPEG under 300 KB. The page shows it as a wide strip, so keep the people and places in the middle band."),
    ("What it shows", "One scene, three places where someone talks to their computer, side by side: on the left a café terrace (someone on a call), in the middle a park bench under a tree (someone talking to a laptop), on the right a glass-roofed studio (someone at a desk). One landmark of your city, small, far behind."),
    ("Style", "A flat painted look on warm cream paper, with a soft brush grain. A calm palette: deep green, warm red-orange, mustard yellow, a little blue. Plenty of quiet sky. No gradients, no lens flare, no sun in a corner, no text in the picture."),
    ("People", "Calm, unhurried, not posing. No logos, no real brands, no faces of real people."),
    ("Rights", "Only a picture you made or may use. Say who made it in look.media.credit (and that an image model made it, if one did); describe it in words in look.media.alt."),
    ("Where it goes", "cities/<city>/media/, named in config.json → look.media.poster. With no picture, the page draws its own banner (option 1)."),
]

shots = [("Desktop", PROOF / "banner_1280.png", 900), ("Phone", PROOF / "banner_430.png", 380)]
figs = "".join(f'<figure><img src="{jpg(p, w)}" alt="The test city with its drawn banner, {n.lower()}"><figcaption>{n}</figcaption></figure>' for n, p, w in shots)
brief = "".join(f"<dt>{E(k)}</dt><dd>{E(v)}</dd>" for k, v in BRIEF)
page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>A city without your painting: two options</title><style>
body{{margin:0;padding:20px;background:#fcf8ee;color:#1d2a24;font:16px/1.5 -apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif;max-width:1000px}}
h1{{font:700 28px/1.15 Georgia,serif;margin:0 0 6px}} h2{{font:600 20px/1.3 Georgia,serif;margin:30px 0 8px}}
p{{max-width:46em}} .lead{{color:#555}} .shots{{display:flex;flex-wrap:wrap;gap:16px;align-items:flex-start}}
figure{{margin:0;flex:1 1 300px;max-width:100%}} figure:last-child{{max-width:380px}} img{{display:block;width:100%;border:1px solid #e6dfcf;border-radius:6px}}
figcaption{{font-size:13px;color:#555;margin-top:5px}}
dl{{display:grid;grid-template-columns:9em 1fr;gap:8px 16px;background:#fff;border:1px solid #e6dfcf;border-radius:10px;padding:16px 18px;max-width:46em}}
dt{{font-weight:600}} dd{{margin:0}} .draft{{display:inline-block;font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:#b8432a;margin-bottom:6px}}
</style></head><body>
<h1>A city without your painting: two options</h1>
<p class="lead">READY FOR JADE. Nothing committed or published. Made {datetime.datetime.now():%d %b %Y %H:%M}.</p>
<h2>1. The page draws its own banner (built)</h2>
<p>When a city has no picture, the page draws a café, a bench under a tree and a glass studio in that city's own colours. No artwork,
no rights to sort out. Shown on the test city, which has its own green-grey colours. Valencia keeps your film.</p>
<div class="shots">{figs}</div>
<h2>2. A picture brief for a city's agent (draft, not in the guide)</h2>
<p><span class="draft">Draft for you</span><br>Words only, never your reference pictures. It describes your studio's style in public,
so it goes into the city guide only if you say so. A city that follows it gets a painting of its own made by an image model.</p>
<dl>{brief}</dl>
</body></html>"""
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(page)
print(f"wrote {OUT.relative_to(ROOT)} ({len(page)//1024} KB)")
