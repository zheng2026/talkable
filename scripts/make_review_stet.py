#!/usr/bin/env python3
"""Make for-human/REVIEW_FOR_JADE.html from for-human/REDESIGN_2026-12-14.md (the source) plus small stills of the studies.

  python3 scripts/make_review_stet.py

One self-contained file for a phone: inline CSS, stills as small inline JPEGs, no outside requests. The markdown stays the source;
every section of it is carried over (sections under "###" are folded into <details>). Needs macOS `sips` for the stills.
"""
import base64, datetime, html, pathlib, re, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
MD = ROOT / "for-human/REDESIGN_2026-12-14.md"
OUT = ROOT / "for-human/REVIEW_FOR_JADE.html"
PROOF = ROOT / "mocks/stet_2026-12-14/proof"
STILLS = [
    ("Study A, Signs (map first)", PROOF / "signs_390.png"),
    ("Study B, Overheard (words first)", PROOF / "overheard_390.png"),
    ("The product, Valencia, with your film", PROOF / "product/valencia_index_390.png"),
    ("The product, a sentence opened, an owner note added", PROOF / "clicks/390/product_owner_saved.png"),
    ("The other 35 places: faint, a short note on tap", PROOF / "clicks/390/product_quiet_popup.png"),
    ("Reduced motion: the still, and the map jumps", PROOF / "clicks/390/product_reduced_line.png"),
    ("The test city: own colours, no film", PROOF / "product/fixture_index_390.png"),
    ("The product at 1280 wide", PROOF / "product/valencia_index_1280.png"),
]


def jpg(path, width):
    with tempfile.TemporaryDirectory() as d:
        out = pathlib.Path(d) / "x.jpg"
        subprocess.run(["sips", "-s", "format", "jpeg", "-s", "formatOptions", "62", "-Z", str(width), str(path), "--out", str(out)],
                       check=True, capture_output=True)
        return base64.b64encode(out.read_bytes()).decode()


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(https?://[^\s<]+)", r'<a href="\1" target="_blank" rel="noopener">\1</a>', t)
    return t


def convert(md):
    out, lines, i = [], md.splitlines(), 0
    open_details = False
    while i < len(lines):
        l = lines[i]
        if l.startswith("# "):
            out.append(f"<h1>{inline(l[2:])}</h1>")
        elif l.startswith("## "):
            if open_details:
                out.append("</details>"); open_details = False
            out.append(f"<h2>{inline(l[3:])}</h2>")
            if l[3:].startswith("Decisions for Jade"):
                out.append("__DECISIONS_MARK__")
        elif l.startswith("### "):
            if open_details:
                out.append("</details>")
            out.append(f"<details><summary>{inline(l[4:])}</summary>"); open_details = True
        elif l.startswith("```"):
            j = i + 1
            while not lines[j].startswith("```"):
                j += 1
            out.append("<pre>" + html.escape("\n".join(lines[i + 1:j])) + "</pre>"); i = j
        elif l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")]); i += 1
            i -= 1
            head, body = rows[0], [r for r in rows[1:] if not set("".join(r)) <= set("-: ")]
            out.append('<div class="tw"><table><thead><tr>' + "".join(f"<th>{inline(c)}</th>" for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table></div>")
        elif re.match(r"^(\d+\.|-) ", l):
            tag = "ol" if l[0].isdigit() else "ul"
            items = []
            while i < len(lines) and re.match(r"^(\d+\.|-) ", lines[i]):
                items.append(re.sub(r"^(\d+\.|-) ", "", lines[i])); i += 1
            i -= 1
            out.append(f"<{tag}>" + "".join(f"<li>{inline(x)}</li>" for x in items) + f"</{tag}>")
        elif l.strip():
            out.append(f"<p>{inline(l)}</p>")
        i += 1
    if open_details:
        out.append("</details>")
    return "\n".join(out)


body = convert(MD.read_text())
gallery = ('<h2>The studies, side by side</h2><div class="grid">' + "".join(
    f'<figure><img alt="{html.escape(c)}" src="data:image/jpeg;base64,{jpg(p, 640)}"><figcaption>{html.escape(c)}</figcaption></figure>'
    for c, p in STILLS) + "</div>")
body = body.replace("<h2>How to open</h2>", gallery + "\n<h2>How to open</h2>", 1)
body = body.replace("__DECISIONS_MARK__", "").replace("<h2>Decisions for Jade</h2>", "<h2>Decisions for you</h2>")
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Redesign of the talk map: for Jade</title>
<style>
:root{{--bg:#fff;--fg:#151515;--soft:#5d5d5d;--line:#e2e2e2;--accent:#2f5fb0;--code:#f3f3f3}}
@media (prefers-color-scheme:dark){{:root{{--bg:#121212;--fg:#ececec;--soft:#a8a8a8;--line:#2e2e2e;--accent:#8fb0ea;--code:#1f1f1f}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--fg);font:17px/1.55 -apple-system,BlinkMacSystemFont,"Helvetica Neue",Arial,sans-serif}}
main{{max-width:720px;margin:0 auto;padding:22px 18px 60px}}
h1{{font-size:26px;line-height:1.2;margin:0 0 8px}} h2{{font-size:21px;margin:34px 0 8px;padding-top:14px;border-top:1px solid var(--line)}}
a{{color:var(--accent)}} code{{background:var(--code);padding:1px 4px;border-radius:3px;font-size:14px;word-break:break-all}}
pre{{background:var(--code);padding:10px;overflow-x:auto;font-size:13px;border-radius:4px}}
details{{border:1px solid var(--line);border-radius:6px;padding:6px 12px;margin:10px 0}} summary{{cursor:pointer;font-weight:600}}
.tw{{overflow-x:auto}} table{{border-collapse:collapse;font-size:14px;min-width:560px}} th,td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}}
.grid{{display:grid;grid-template-columns:1fr 1fr;gap:12px}} figure{{margin:0}} figure img{{width:100%;display:block;border:1px solid var(--line);border-radius:4px}}
figcaption{{font-size:13px;color:var(--soft);margin-top:4px}}
ol li,ul li{{margin-bottom:6px}} .foot{{color:var(--soft);font-size:13px;margin-top:40px}}
</style></head><body><main>
{body}
<p class="foot">Made from for-human/REDESIGN_2026-12-14.md and the proof stills in mocks/stet_2026-12-14/proof/, at {now}. Corrected while converting: nothing.</p>
</main></body></html>
"""
OUT.write_text(page)
print(f"wrote {OUT.relative_to(ROOT)} ({len(page)//1024} KB)")
