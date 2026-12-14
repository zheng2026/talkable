#!/usr/bin/env python3
"""Build the comparison pages, each ONE self-contained file.

  python3 scripts/build_index.py

Writes two pages:
  mocks/index.html       LIGHT (well under 1 MB): screenshots only. This is the one for the Claude side panel
                         and Browser pane, which refuse a single file of about 4 MB and do not load a map
                         while the pane is hidden.
  mocks/index-live.html  HEAVY (about 4.5 MB): the three prototypes running inside the page + full-size
                         screenshots. Open it in a real browser (Safari, Chrome).

Reads  mocks/proto-*.html (built by build_mocks.py), mocks/proof/web/*.jpg (full size) and
       mocks/proof/web-small/*.jpg (small). Make the JPEGs from mocks/proof/*_real_*.png with sips:
         sips -s format jpeg -s formatOptions 70 -Z 1400 in.png --out mocks/proof/web/in.jpg
         sips -s format jpeg -s formatOptions 45 -Z 760  in.png --out mocks/proof/web-small/in.jpg
Images are inlined by the shared tool _playbooks/tools/inline_page.py (via *.pre.html files).
Never reads its own outputs.
"""
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
mocks = root / "mocks"
INLINE = root.parent / "_playbooks" / "tools" / "inline_page.py"
places = json.loads((root / "cities" / "valencia" / "places.json").read_text(encoding="utf-8"))
CLAIMS = ["terrace", "own_cafe", "talk_space", "talk_policy"]
n = len(places)
fit = sum(1 for p in places if p["operating"]["value"] != "no" and any(p["claims"][c]["value"] == "yes" for c in CLAIMS))
unk = sum(1 for p in places if p["operating"]["value"] != "no" and any(p["claims"][c]["value"] == "unknown" for c in CLAIMS))

PROTOS = [
    ("a", "proto-a-nomad", "A · Nomad cards",
     "List first, map second. Dark, dense, score-led cards with emoji chips, like Nomads.com. Best for comparing places quickly and for sharing a screenshot of the ranking.",
     "Weak spot: the map is a second tab on a phone."),
    ("b", "proto-b-terminal", "B · Open-data table",
     "A map strip over a ✓ ✗ ? matrix, monospace, no decoration. Reads like a spreadsheet a developer trusts; the evidence panel reads like citations. Best for the contributor crowd.",
     "Weak spot: the least friendly for a non-developer."),
    ("c", "proto-c-atlas", "C · Map-first atlas",
     "The map fills the screen; score badges as markers; a bottom sheet with swipeable cards that opens into the evidence card. Calm and light. Best when the question is 'what is near me'.",
     "Weak spot: you compare one place at a time."),
]

CSS = """
:root{--bg:#f6f5f1;--fg:#1c1c1a;--mut:#6b6a64;--line:#dddbd2;--acc:#1f5eff;--card:#fff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1180px;margin:0 auto;padding:20px 16px 60px}h1{font-size:24px;line-height:1.2;margin:0 0 6px}h2{font-size:19px;margin:18px 0 4px}
p{margin:6px 0;max-width:70ch}.mut,.hint,.weak{color:var(--mut);font-size:14px}code{font:13px ui-monospace,Menlo,monospace;background:#eceae3;padding:1px 4px;border-radius:4px;word-break:break-all}
.facts{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}.facts span{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:6px 10px;font-size:14px}
.tabs{display:flex;gap:6px;flex-wrap:wrap;position:sticky;top:0;background:var(--bg);padding:10px 0;z-index:5;border-bottom:1px solid var(--line)}
.tab,.reload,.wide{font:inherit;border:1px solid var(--line);background:var(--card);border-radius:8px;padding:8px 12px;cursor:pointer}
.tab.on{background:var(--fg);color:#fff;border-color:var(--fg)}.reload,.wide{font-size:12px;padding:3px 8px;margin-left:6px}
.panel{display:none}.panel.on{display:block}.cols{display:grid;gap:22px;margin-top:12px}
@media(min-width:900px){.cols.live{grid-template-columns:410px 1fr}.cols.widemode{grid-template-columns:1fr}}
.lab{font-size:13px;color:var(--mut);margin-bottom:6px;text-transform:uppercase;letter-spacing:.04em}
.frame{width:100%;max-width:392px;height:760px;border:1px solid #bbb;border-radius:18px;overflow:hidden;background:#fff}
.widemode .frame{max-width:100%;height:720px;border-radius:10px}
iframe{width:100%;height:100%;border:0;display:block}
.strip{display:flex;gap:12px;overflow-x:auto;padding-bottom:10px;align-items:flex-start}
figure{margin:0;flex:0 0 auto}figure img{height:560px;width:auto;max-width:none;display:block;border:1px solid var(--line);border-radius:10px;background:#fff}
figure.desk img{height:auto;width:min(860px,88vw)}
figcaption{font-size:12px;color:var(--mut);margin-top:4px}
.pick,.note{margin-top:22px;padding:14px;border:1px solid var(--line);border-radius:10px;background:var(--card)}
"""

JS_TABS = """
function show(k){document.querySelectorAll('.tab').forEach(function(t){t.classList.toggle('on',t.dataset.k===k)});
 document.querySelectorAll('.panel').forEach(function(p){p.classList.toggle('on',p.dataset.k===k)});
 if(window.loadProto){var f=document.querySelector('iframe[data-k="'+k+'"]');if(f&&!f.srcdoc)loadProto(k);}}
document.querySelectorAll('.tab').forEach(function(t){t.onclick=function(){show(t.dataset.k)}});
show((location.hash||'#a').slice(1).charAt(0)||'a');
"""


def build(live):
    shot_dir = "web" if live else "web-small"
    shots = {k: sorted(p.name for p in (mocks / "proof" / shot_dir).glob(f"{k}_real_*.jpg")) for k, *_ in PROTOS}
    tabs = "".join(f'<button class="tab" data-k="{k}">{title}</button>' for k, _, title, *_ in PROTOS)
    panels = ""
    for k, name, title, what, weak in PROTOS:
        imgs = "".join(
            f'<figure class="{"desk" if "desktop" in s else "phone"}"><img loading="lazy" src="proof/{shot_dir}/{s}" alt="{title}: {s}">'
            f'<figcaption>{s.replace(k + "_real_", "").replace(".jpg", "").replace("_", " ")}</figcaption></figure>' for s in shots[k])
        strip = f'<div class="shots"><div class="lab">Screenshots (real data, phone 390 px and desktop 1200 px)</div><div class="strip">{imgs or "<p>no screenshots yet</p>"}</div></div>'
        if live:
            body = (f'<div class="cols live"><div class="live"><div class="lab">Live (tap it) <button class="reload" data-k="{k}">reload</button> '
                    f'<button class="wide" data-k="{k}">phone / desktop width</button></div>'
                    f'<div class="frame"><iframe title="{title}" data-k="{k}"></iframe></div>'
                    f'<p class="hint">If the map tiles stay grey, the markers still draw.</p></div>{strip}</div>')
        else:
            body = (f'<div class="cols">{strip}</div>'
                    f'<p class="hint">Try it live: open <code>mocks/{name}.html</code> in a browser (one self-contained file), '
                    f'or <code>mocks/index-live.html</code> for all three side by side.</p>')
        panels += f'<section class="panel" data-k="{k}"><h2>{title}</h2><p>{what}</p><p class="weak">{weak}</p>{body}</section>'

    extra = ""
    if live:
        embedded = {}
        for k, name, *_ in PROTOS:
            f = mocks / f"{name}.html"
            if not f.exists():
                sys.exit(f"missing {f}: run scripts/build_mocks.py first")
            embedded[k] = f.read_text(encoding="utf-8")
        extra = ('<script type="application/json" id="protos">' + json.dumps(embedded, ensure_ascii=False).replace("</", "<\\/") + "</script>"
                 "<script>var P=JSON.parse(document.getElementById('protos').textContent);"
                 "function loadProto(k){var f=document.querySelector('iframe[data-k=\"'+k+'\"]');if(f)f.srcdoc=P[k];}"
                 "document.querySelectorAll('.reload').forEach(function(b){b.onclick=function(){loadProto(b.dataset.k)}});"
                 "document.querySelectorAll('.wide').forEach(function(b){b.onclick=function(){b.closest('.cols').classList.toggle('widemode');loadProto(b.dataset.k)}});</script>")
    kind = "live prototypes + screenshots" if live else "screenshots"
    html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Talk-friendly coworks: three map prototypes</title><style>{CSS}</style></head><body><main>
<h1>Talk-friendly coworks · Valencia: three map prototypes</h1>
<p>Same data, same four filters (terrace, own café, place to talk that is not a booth, quiet talking allowed at desks), three looks. Pick a direction; mixing is fine ("C with A's cards"). This page: {kind}.</p>
<div class="facts"><span><b>{n}</b> places</span><span><b>{fit}</b> with at least one yes</span><span><b>{unk}</b> with something unknown</span><span>data: cities/valencia/places.json</span><span>style notes: mocks/REFERENCES.md</span></div>
<div class="tabs">{tabs}</div>
{panels}
<div class="pick"><b>What to tell the next window:</b> one letter (A, B or C), plus anything to borrow from the others. Pass 1 is mechanics only: do the filters and the evidence card work for you on your phone? Colours and wording come later, in one batch.</div>
</main>{extra}<script>{JS_TABS}</script></body></html>'''
    stem = "index-live" if live else "index"
    pre = mocks / f"{stem}.pre.html"
    pre.write_text(html, encoding="utf-8")
    out = mocks / f"{stem}.html"
    subprocess.run([sys.executable, "-I", str(INLINE), str(pre), str(out)], check=True, stdout=subprocess.DEVNULL)
    print(f"built {out.relative_to(root)}: {out.stat().st_size // 1024} KB, {sum(len(v) for v in shots.values())} screenshots"
          + (", 3 prototypes embedded" if live else ""))
    return out.stat().st_size


build(live=True)
size = build(live=False)
if size > 1_000_000:
    sys.exit(f"mocks/index.html is {size // 1024} KB: over the 1 MB budget for the app's panes; make mocks/proof/web-small/ smaller")
