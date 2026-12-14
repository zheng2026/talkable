#!/usr/bin/env python3
"""Build the city page ("Out Loud", 2026-12-14, after Jade's chosen design pictures) for one city folder. Python 3 stdlib only.
(The morning's "Overheard" page came from src/product.tpl.html; that template is kept, unused, for the record.)

  python3 scripts/build_city_page.py valencia          (any folder name under cities/)

Reads only the city folder:
  cities/<city>/config.json    where the city is, plus an optional "look" block (title, lede, colours, words, media)
  cities/<city>/places.json    the places and their four claims (cities/SCHEMA.md)
  cities/<city>/reasons.json   optional: a check of the three reasons with a quote per yes (cities/SCHEMA.md, "reasons.json").
                               Without it the page reads the claims talk_policy, own_cafe and terrace from places.json.
  cities/<city>/media/...      optional: the files named in look.media
and the page template mocks/stet_2026-12-14/src/outloud.tpl.html (+ fonts/, vendor/leaflet.*). A new city never edits these.

Each place gets one "tone", worked out from its claims only (cities/SCHEMA.md, "Tones"):
  think        a talk rule at the desks (policy yes) whose quote sets no voice limit
  keep         a talk rule whose quote limits the voice (reasons.json: policy "voice": "low", with the words that say so)
  outside      no talk rule, but its own café or a terrace
  unconfirmed  status unverified (pages unreadable or in disagreement)
  quiet        status no (pages read, no reason): a faint dot, not in the numbered list

Writes mocks/stet_2026-12-14/<city>/
  index.html     for a real browser; the video and poster named in look.media are copied beside it
  preview.html   one self-contained file for a one-file preview pane: the poster still is inlined, no video
Never hand-edit the built files; change the city folder or the template and rebuild.
"""
import base64, datetime, html, json, pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "mocks/stet_2026-12-14/src"
E = lambda s: html.escape(str(s if s is not None else ""), quote=True)

# options (2026-12-14, for the website build in scripts/build_site.py):
#   --out DIR         write the pages to DIR instead of mocks/stet_2026-12-14/<city>/
#   --data-link REL   relative link from the page to the city's data files (default ../../../cities/<city>)
#   --no-media        leave the city's picture or film out (the page draws its banner)
#   --index-only      write only index.html (no one-file preview)
args = sys.argv[1:]
def opt(name, has_value=True):
    if name not in args:
        return None
    i = args.index(name); args.pop(i)
    return args.pop(i) if has_value else True
OPT_OUT, OPT_LINK, OPT_NOMEDIA, OPT_INDEX = opt("--out"), opt("--data-link"), opt("--no-media", False), opt("--index-only", False)
if len(args) != 1:
    sys.exit(__doc__)
slug = args[0].strip("/").split("/")[-1]
CITY = ROOT / "cities" / slug
cfg = json.loads((CITY / "config.json").read_text())
places = json.loads((CITY / "places.json").read_text())
look = cfg.get("look") or {}
words = {"policy": "Calls are fine", "cafe": "Own café", "terrace": "Terrace", **(look.get("words") or {})}
CLAIM = {"policy": "talk_policy", "cafe": "own_cafe", "terrace": "terrace"}
ORDER = ["policy", "cafe", "terrace"]
TONES = ["think", "keep", "outside", "unconfirmed"]
TONE_DEFAULT = {"think": {"word": "Think out loud", "color": "#2d5b45"}, "keep": {"word": "Keep it down", "color": "#e2b93b"},
                "outside": {"word": "Take it outside", "color": "#c4522b"}, "unconfirmed": {"word": "Unconfirmed", "color": "#6f6f6b"}}
tones = {t: {**TONE_DEFAULT[t], **((look.get("tones") or {}).get(t) or {})} for t in TONES}
MAP_TONE = {"grey": "grayscale(1) sepia(.22) contrast(.36) brightness(1.34)", "paper": "grayscale(1) sepia(.4) contrast(.5) brightness(1.2)",
            "soft": "sepia(.32) saturate(.5) contrast(.6) brightness(1.17)", "full": "none"}
def tone_of(status, reasons):
    if status == "unverified":
        return "unconfirmed"
    if status != "yes":
        return "quiet"
    pol = reasons["policy"]
    if pol["value"] == "yes":
        return "keep" if pol.get("voice") == "low" else "think"
    return "outside"

# ---- one record per place: status and the three reasons, each a claim with its page and date ----
rfile = CITY / "reasons.json"
records = []
if rfile.exists():
    rdoc = json.loads(rfile.read_text())
    rmap = {r["id"]: r for r in rdoc["places"]}
    missing = [p["id"] for p in places if p["id"] not in rmap]
    if missing:
        sys.exit(f"reasons.json has no entry for {missing}")
    source = "reasons.json"
else:
    rmap, source = None, "places.json claims"
for p in places:
    if rmap:
        r = rmap[p["id"]]
        status, read, note, reasons = r["status"], r["date_read"], r.get("note", ""), r["reasons"]
    else:  # fall back to the four claims of places.json
        reasons, dates = {}, []
        for k in ORDER:
            c = p["claims"][CLAIM[k]]
            v = {"yes": "yes", "no": "no", "unknown": "not_found"}[c["value"]]
            reasons[k] = {"value": v}
            if v == "yes":
                reasons[k].update(quote=c["evidence"], url=c["url"])
            dates.append(c.get("date_read", ""))
        vals = [reasons[k]["value"] for k in ORDER]
        status = "yes" if "yes" in vals else ("no" if all(v == "no" for v in vals) else "unverified")
        read, note = max(dates), p.get("notes", "")
    records.append({"id": p["id"], "name": p["name"], "barrio": p.get("barrio", ""), "address": p.get("address", ""),
                    "lat": p.get("lat"), "lon": p.get("lon"), "website": p.get("website") or "",
                    "status": status, "date_read": read, "note": note,
                    "tone": tone_of(status, reasons), "reasons": {k: reasons[k] for k in ORDER}})
yes = [r for r in records if r["status"] == "yes"]
for r in yes:
    for k in ORDER:
        if r["reasons"][k]["value"] == "yes" and not (r["reasons"][k].get("quote") and r["reasons"][k].get("url")):
            sys.exit(f"{r['id']}: {k} is yes without a quote and a page")

# ---- prices (optional cities/<city>/prices.json): each a claim, shown with the city's VAT added only where the page says "+ VAT" ----
pfile = CITY / "prices.json"
PR = json.loads(pfile.read_text()) if pfile.exists() else None
VAT = (PR or {}).get("vat") or {"rate": 0.21, "name": "VAT"}
def money(x):
    return f"€{x:,.0f}" if abs(x - round(x)) < 0.005 else f"€{x:,.2f}"
def with_vat(c):
    return c["eur"] if c["iva"] == "incl" else round(c["eur"] * (1 + VAT["rate"]), 2)
for r in records:
    got = (PR or {}).get("places", {}).get(r["id"]) or {}
    r["prices"] = {}
    for per in ("day", "month"):
        c = got.get(per)
        if c:
            r["prices"][per] = {**c, "per": per,
                                "eur_with_vat": with_vat(c) if c["iva"] in ("plus", "incl") else None,
                                "eur_with_vat_if_not_included": with_vat(c) if c["iva"] == "unstated" else None}
    r["price_none"] = (PR or {}).get("none", {}).get(r["id"])
    r["price_read"] = (PR or {}).get("read_on")

# ---- Spanish (2026-12-14): the page carries both languages; the visitor's browser or the ES/EN toggle picks one ----
efile = CITY / "i18n" / "es.json"
ESD = json.loads(efile.read_text()) if efile.exists() else {}
ESL = ESD.get("look") or {}
def bi(en, es):
    """Both languages, already escaped; the page shows one (CSS on html[lang])."""
    return en if es is None or es == en else f'<span class="l-en">{en}</span><span class="l-es" lang="es">{es}</span>'
MES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sept", "oct", "nov", "dic"]
def date_es(d):
    try:
        x = datetime.date.fromisoformat(d); return f"{x.day} {MES[x.month-1]} {x.year}"
    except ValueError:
        return E(d)
def money_es(x):
    whole = abs(x - round(x)) < 0.005
    t = f"{x:,.0f}" if whole else f"{x:,.2f}"
    return t.replace(",", "_").replace(".", ",").replace("_", ".") + " €"
tone_es = {t: (ESL.get("tones") or {}).get(t) for t in TONES}
words_es = {"policy": "Se puede hablar", "cafe": "Cafetería propia", "terrace": "Terraza", **(ESL.get("words") or {})}
note_es = lambda r: (ESD.get("notes") or {}).get(r["id"])
none_es = lambda r: (ESD.get("price_none") or {}).get(r["id"])

REC = {r["id"]: r for r in records}
host = lambda u: re.sub(r"^www\.", "", re.sub(r"^https?://([^/]+).*$", r"\1", u))
def date(d):
    try:
        x = datetime.date.fromisoformat(d); return f"{x.day} {x.strftime('%b')} {x.year}"
    except ValueError:
        return E(d)
VAL = {"yes": "yes", "no": "no", "not_found": "not found on its pages", "unclear": "its pages disagree"}
FIELD = {"policy": "Talk rule", "cafe": "Own café", "terrace": "Terrace"}
FIELD_ES = {"policy": "Norma sobre hablar", "cafe": "Cafetería propia", "terrace": "Terraza"}
VAL_ES = {"yes": "sí", "no": "no", "not_found": "no aparece en sus páginas", "unclear": "sus páginas no coinciden"}

# ---- the numbered list: every place with a tone (not the quiet ones), by tone, then by name ----
listed = sorted([r for r in records if r["tone"] != "quiet"], key=lambda r: (TONES.index(r["tone"]), r["name"].lower()))
NUMW = max(2, len(str(len(listed))))
for i, r in enumerate(listed, 1):
    r["n"] = str(i).zfill(NUMW)

PER = {"day": "Day pass", "month": "Month, cheapest desk"}
PER_ES = {"day": "Pase de día", "month": "Mes, puesto más barato"}
VN = lambda: E(VAT.get("name", "VAT"))
def price_short(r):
    c = r["prices"].get("day") or r["prices"].get("month")
    if not c:
        return ""
    unit, unit_es = ("a day", "al día") if c["per"] == "day" else ("a month", "al mes")
    fr, fr_es = ("from ", "desde ") if c.get("from") else ("", "")
    if c["iva"] == "unstated":
        return bi(f'{fr}{money(c["eur"])} {unit}, {VN()} not stated', f'{fr_es}{money_es(c["eur"])} {unit_es}, {VN()} sin indicar')
    return bi(f'{fr}{money(c["eur_with_vat"])} {unit} with {VN()}', f'{fr_es}{money_es(c["eur_with_vat"])} {unit_es} con {VN()}')
def price_html(r):
    pct = f'{VAT["rate"]*100:g} %'
    if not r["prices"]:
        if r.get("price_none"):
            return (f'<div class="price"><p class="plab">{bi("Prices", "Precios")}</p><p class="pnone">'
                    + bi(f'No price published on its own site (read {date(r["price_read"])}): {E(r["price_none"])}',
                         f'Su web no publica precios (leído el {date_es(r["price_read"])}): {E(none_es(r) or r["price_none"])}')
                    + '</p></div>')
        return ""
    rows = []
    for per in ("day", "month"):
        c = r["prices"].get(per)
        if not c:
            continue
        fr, fr_es = ("from ", "desde ") if c.get("from") else ("", "")
        if c["iva"] == "plus":
            amt = bi(f'<b>{fr}{money(c["eur_with_vat"])}</b> <span class="pas">({money(c["eur"])} + {VN()}, as published)</span>',
                     f'<b>{fr_es}{money_es(c["eur_with_vat"])}</b> <span class="pas">({money_es(c["eur"])} + {VN()}, como lo publican)</span>')
        elif c["iva"] == "incl":
            amt = bi(f'<b>{fr}{money(c["eur_with_vat"])}</b> <span class="pas">({VN()} included, as published)</span>',
                     f'<b>{fr_es}{money_es(c["eur_with_vat"])}</b> <span class="pas">({VN()} incluido, como lo publican)</span>')
        else:
            amt = bi(f'<b>{fr}{money(c["eur"])}</b> <span class="pas">as published; the page does not say whether {VN()} is included '
                     f'({money(c["eur_with_vat_if_not_included"])} if it is added)</span>',
                     f'<b>{fr_es}{money_es(c["eur"])}</b> <span class="pas">como lo publican; la página no dice si incluye el {VN()} '
                     f'({money_es(c["eur_with_vat_if_not_included"])} si se añade)</span>')
        q = f'“{E(c["quote"])}”' + (f' … “{E(c["iva_quote"])}”' if c.get("iva_quote") else "")
        rows.append(f'<p class="pr"><span class="pk">{bi(PER[per], PER_ES[per])}</span> {amt}</p>'
                    f'<p class="srcl"><span class="pq" lang="es">{q}</span> · <a href="{E(c["url"])}" target="_blank" rel="noopener">'
                    f'{E(host(c["url"]))} ↗</a> · {bi("read " + date(c["date_read"]), "leído el " + date_es(c["date_read"]))}</p>')
    return f'<div class="price"><p class="plab">{bi(f"Prices, with {VN()} ({pct})", f"Precios, con {VN()} ({pct})")}</p>{"".join(rows)}</div>'

def why(r):
    rs, t = r["reasons"], r["tone"]
    if t == "think":
        return bi("Its own words: you may talk at the desks.", "En sus propias palabras: se puede hablar en los puestos.")
    if t == "keep":
        vw = E(rs['policy']['voice_words'])
        return bi(f"Its own words: you may talk at the desks, quietly (“{vw}”).",
                  f"En sus propias palabras: se puede hablar en los puestos, en voz baja (“{vw}”).")
    if t == "outside":
        has = [k for k in ("cafe", "terrace") if rs[k]["value"] == "yes"]
        en_has = " and ".join({"cafe": "its own café", "terrace": "a terrace"}[k] for k in has)
        es_has = " y ".join({"cafe": "cafetería propia", "terrace": "terraza"}[k] for k in has)
        pv = rs["policy"]["value"]
        desk = {"no": "Its pages ask for quiet at the desks", "unclear": "Its pages disagree about talking at the desks"}.get(
            pv, "Its pages say nothing about talking at the desks")
        desk_es = {"no": "Sus páginas piden silencio en los puestos", "unclear": "Sus páginas no coinciden sobre hablar en los puestos"}.get(
            pv, "Sus páginas no dicen nada sobre hablar en los puestos")
        return bi(f"{desk}; it has {en_has} to talk in.", f"{desk_es}; tiene {es_has} para hablar.")
    return bi(f"Not checked yet: on {date(r['date_read'])} its pages could not be read, or they disagree.",
              f"Sin comprobar todavía: el {date_es(r['date_read'])} no se pudieron leer sus páginas, o no coinciden.")

def row_html(r):
    t = r["tone"]
    said = []
    for k in ORDER:
        c = r["reasons"][k]
        if c["value"] != "yes" or not c.get("quote"):
            continue
        lang = ' lang="es"' if c.get("quote_en") else ""
        said.append(f'<figure class="said"><figcaption>{bi(E(FIELD[k]), E(FIELD_ES[k]))}</figcaption><blockquote{lang}>“{E(c["quote"])}”</blockquote>'
                    + (f'<p class="gloss">{E(c["quote_en"])}</p>' if c.get("quote_en") else "")
                    + f'<p class="srcl"><a href="{E(c["url"])}" target="_blank" rel="noopener">{E(host(c["url"]))} ↗</a> · '
                      f'{bi("read " + date(r["date_read"]), "leído el " + date_es(r["date_read"]))}</p></figure>')
    return (f'<li class="row t-{t}" id="row-{E(r["id"])}" data-id="{E(r["id"])}" data-tone="{t}" data-n="{r["n"]}">'
            f'<button type="button" class="rowhead" aria-expanded="false" aria-controls="body-{E(r["id"])}">'
            f'<span class="num" aria-hidden="true">{r["n"]}</span><span class="nm"><span class="name">{E(r["name"])}</span>'
            f'<span class="sub">{E(r["barrio"])} · {bi(E(tones[t]["word"]), E(tone_es[t]) if tone_es[t] else None)}</span>'
            + (f'<span class="sub psub">{price_short(r)}</span>' if price_short(r) else "")
            + '</span><span class="pm" aria-hidden="true"></span></button>'
            f'<div class="body" id="body-{E(r["id"])}"><p class="why">{why(r)}</p>{"".join(said)}{price_html(r)}'
            + (f'<p class="note">{bi("Worth knowing: " + E(r["note"]), "A tener en cuenta: " + E(note_es(r) or r["note"]))}</p>' if r["note"] else "")
            + f'<p class="act"><button type="button" class="linkbtn onmap onmapbtn">{bi("On the map ↑", "En el mapa ↑")}</button>'
              f'<button type="button" class="linkbtn" data-owner="{E(r["id"])}">{bi("I run this space", "Gestiono este espacio")}</button>'
              f'<button type="button" class="linkbtn" data-fix="{E(r["id"])}">{bi("Fix a fact", "Corregir un dato")}</button>'
              f'<a class="linkbtn" href="#place-{E(r["id"])}">{bi("All three answers", "Las tres respuestas")}</a></p>'
            + f'<div class="pnotes" data-notes-for="{E(r["id"])}"></div></div></li>')

def place_html(r):
    st = (bi(E(tones[r["tone"]]["word"]), E(tone_es[r["tone"]]) if tone_es.get(r["tone"]) else None) if r["tone"] in tones
          else bi("quiet: no reason found", "tranquilo: sin motivo para hablar"))
    rows = []
    for k in ORDER:
        c = r["reasons"][k]
        q = (f' “{E(c["quote"])}” <a href="{E(c["url"])}" target="_blank" rel="noopener">{E(host(c["url"]))}</a>' if c.get("quote") else "")
        rows.append(f'<dt>{bi(E(words[k]), E(words_es[k]))}</dt><dd data-reason="{k}" data-value="{E(c["value"])}">'
                    f'{bi(E(VAL.get(c["value"], c["value"])), E(VAL_ES.get(c["value"], c["value"])))}{q}</dd>')
    if price_short(r):
        rows.append(f'<dt>{bi("Price", "Precio")}</dt><dd data-price="1">{price_short(r)}</dd>')
    return (f'<li id="place-{E(r["id"])}" data-status="{r["status"]}"><h3>{E(r["name"])}</h3>'
            f'<p class="where">{E(r["barrio"])} · {st} · {bi("read " + date(r["date_read"]), "leído el " + date_es(r["date_read"]))}</p><dl>{"".join(rows)}</dl>'
            + (f'<p class="note">{bi(E(r["note"]), E(note_es(r) or r["note"]))}</p>' if r["note"] else "") + '</li>')

order_all = sorted(records, key=lambda r: ({"yes": 0, "unverified": 1, "no": 2}[r["status"]], r["name"].lower()))
n = {s: sum(r["status"] == s for r in records) for s in ("yes", "no", "unverified")}
city = cfg["city"]
title = look.get("title") or "Talkable"
tagline = look.get("tagline") or "Some of us work by talking."
lede = look.get("lede") or f"A map of places in {city} where you can talk to your AI agents without having to hide in a phone booth."
list_label = look.get("list_label") or f"Overheard in {city}"
nt = {t: sum(r["tone"] == t for r in records) for t in TONES}
read_dates = sorted({r["date_read"] for r in records if r["date_read"]})
edge = (f"{len(records)} places were read" + (f" on {date(read_dates[-1])}" if len(read_dates) == 1 else "") + f". {n['yes']} gave a reason in their own words"
        f" ({nt['think']} think out loud, {nt['keep']} keep it down, {nt['outside']} take it outside) and {n['unverified']} could not be checked."
        f" The other {n['no']} gave no reason to talk; they are the small dots on the map."
        + (" The grey lines under the quotes are rough English translations." if any(c.get("quote_en") for r in records for c in r["reasons"].values()) else ""))
# ---- what changed (optional cities/<city>/changelog.json), newest first ----
cfile = CITY / "changelog.json"
CHANGES = sorted((json.loads(cfile.read_text()).get("entries") or []) if cfile.exists() else [], key=lambda e: e["date"], reverse=True)
def changes_html():
    if not CHANGES:
        return ""
    KIND = {"data": ("data", "datos"), "site": ("page", "página")}
    items = "".join(f'<li><time datetime="{E(e["date"])}">{bi(date(e["date"]), date_es(e["date"]))}</time> '
                    f'<span class="ck">{bi(*KIND.get(e.get("kind"), ("", "")))}</span> {bi(E(e["en"]), E(e.get("es")) if e.get("es") else None)}</li>'
                    for e in CHANGES)
    last = CHANGES[0]["date"]
    return (f'<p class="updated">{bi("Updated " + date(last), "Actualizado el " + date_es(last))} · '
            f'<a href="#changes" class="whatchanged">{bi("What changed", "Qué ha cambiado")}</a></p>'
            f'<details id="changes"><summary>{bi("What changed", "Qué ha cambiado")}</summary><ol class="changes">{items}</ol></details>')
tw_es = lambda t: (tone_es.get(t) or tones[t]["word"]).lower()
edge_es = (f"Se leyeron {len(records)} sitios" + (f" el {date_es(read_dates[-1])}" if len(read_dates) == 1 else "") + f". {n['yes']} dieron un motivo con sus propias palabras"
           f" ({nt['think']} {tw_es('think')}, {nt['keep']} {tw_es('keep')}, {nt['outside']} {tw_es('outside')}) y {n['unverified']} no se pudieron comprobar."
           f" Los otros {n['no']} no dieron ningún motivo para hablar: son los puntos pequeños del mapa.")

data = {
 "format": "talk-map-city/1",
 "for_agents": ("Every place this page knows, as data. 'tone' is how the page sorts it: think (a talk rule at the desks), keep (a talk "
                "rule whose quote limits the voice), outside (no talk rule, but its own café or a terrace), unconfirmed (status unverified), "
                "quiet (status no). 'status' is yes (at least one reason, quoted), no (pages read, no reason) "
                "or unverified (pages unreadable or in disagreement). 'reasons' holds the three reasons: policy (a stated rule that "
                "calls or talk at the desks are fine), cafe (its own café), terrace (a terrace or patio members can use). Each is a "
                "claim: value yes / no / not_found / unclear, and for yes the quote in the original language, the page (url) and the "
                "day it was read (date_read). quote_en is a rough translation. Never treat not_found as no."),
 "city": {k: cfg.get(k) for k in ("city", "country", "center", "zoom", "bbox", "boundary_note", "updated")},
 "source": {"places": f"cities/{slug}/places.json", "reasons": f"cities/{slug}/reasons.json" if rmap else None, "built_from": source},
 "counts": {"places": len(records), **n, "tones": nt},
 "prices_meaning": ("prices.day / prices.month: eur as published; iva = plus (the page says the price excludes VAT), incl (includes it) "
                    "or unstated; eur_with_vat is set for plus/incl; for unstated only eur_with_vat_if_not_included. quote, url, date_read "
                    "are the source. month = the cheapest monthly desk in the shared area for one person.") if PR else None,
 "vat": VAT if PR else None,
 "changelog": CHANGES or None,
 "places": records,
}
js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")

# colours: only plain hex values pass into the CSS
def hexok(v, d):
    return v if isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v) else d
cssvars = (f'--paper:{hexok(look.get("paper"), "#fcf8ee")};--ink:{hexok(look.get("ink"), "#1d2a24")};--accent:{hexok(look.get("accent"), "#b8432a")};'
           + "".join(f'--t-{t}:{hexok(tones[t]["color"], TONE_DEFAULT[t]["color"])};' for t in TONES)
           + f'--tiles:{MAP_TONE.get(look.get("map_tone"), MAP_TONE["soft"])};')

media = {} if OPT_NOMEDIA else (look.get("media") or {})
OUT = pathlib.Path(OPT_OUT).resolve() if OPT_OUT else ROOT / "mocks/stet_2026-12-14" / slug
OUT.mkdir(parents=True, exist_ok=True)
DRAWN = (SRC / "banner.svg.html").read_text()
def scene(preview):
    named = [media.get(k) for k in ("video", "poster", "poster_small") if media.get(k)]
    if named and not all((CITY / f).is_file() for f in named):
        print(f"  note: {', '.join(f for f in named if not (CITY / f).is_file())} not in this copy (kept out of git?): drawing the banner instead")
        return "" if look.get("banner") == "none" else DRAWN
    if not named:
        # no picture of its own: the page draws its banner in the city's colours (look.banner "none" leaves it out)
        return "" if look.get("banner") == "none" else DRAWN
    alt, credit = media.get("alt", ""), media.get("credit", "")
    cap = ""  # the credit sits in the footer (the design has no caption under the picture)
    if preview:
        f = media.get("poster_small") or media.get("poster")
        if not f:
            return ""
        b = base64.b64encode((CITY / f).read_bytes()).decode()
        return f'<figure class="scene"><img src="data:image/jpeg;base64,{b}" alt="{E(alt)}">{cap}</figure>'
    v, pst = media.get("video"), media.get("poster")
    for f in (v, pst):
        if f:
            shutil.copy2(CITY / f, OUT / pathlib.Path(f).name)
    if v:
        poster = f' poster="{E(pathlib.Path(pst).name)}"' if pst else ""
        # loops (2026-12-15: played once it looked like a still picture); a visible pause/play button, as moving content needs one
        return (f'<figure class="scene"><video muted playsinline loop preload="auto"{poster} aria-label="{E(alt)}">'
                f'<source src="{E(pathlib.Path(v).name)}" type="video/mp4"></video>'
                '<button type="button" class="filmbtn" aria-label="Pause the film" data-state="playing">'
                '<svg class="i-pause" viewBox="0 0 16 16" aria-hidden="true"><rect x="4" y="3" width="2.6" height="10" rx="1"/><rect x="9.4" y="3" width="2.6" height="10" rx="1"/></svg>'
                '<svg class="i-play" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 3.2v9.6c0 .5.5.8.9.5l7-4.8a.6.6 0 0 0 0-1L5.9 2.7c-.4-.3-.9 0-.9.5z"/></svg>'
                f'</button>{cap}</figure>')
    if pst:
        return f'<figure class="scene"><img src="{E(pathlib.Path(pst).name)}" alt="{E(alt)}">{cap}</figure>'
    return ""

t = (SRC / "outloud.tpl.html").read_text()
FONTS = SRC / "fonts"
def face(fam, f, style, wght):
    b = base64.b64encode((FONTS / f).read_bytes()).decode()
    return f'@font-face{{font-family:"{fam}";src:url(data:font/woff2;base64,{b}) format("woff2");font-style:{style};font-weight:{wght};font-display:swap}}'
fonts_css = (face("Out Serif", "source-serif-4-opsz.woff2", "normal", "200 900") + face("Out Serif", "source-serif-4-opsz-italic.woff2", "italic", "200 900")
             + face("Out Sans", "dm-sans.woff2", "normal", "100 1000"))
TW = lambda t: bi(E(tones[t]["word"]), E(tone_es[t]) if tone_es[t] else None)
chip = lambda tg, t: (f'<button type="button" class="chip t-{t}" data-t="{t}" aria-pressed="true"><i></i>{TW(t)}</button>' if tg == "chip"
                      else f'<span class="lg t-{t}"><i></i>{TW(t)}</span>')
credit = (look.get("media") or {}).get("credit")
# who reads the notes (config.json "contact"); the address is split so it is not one plain string in the page
contact = cfg.get("contact") if isinstance(cfg.get("contact"), dict) and "@" in str(cfg["contact"].get("email", "")) else None
if contact:
    cu, cd = contact["email"].split("@", 1)
    cname = contact.get("name") or "the map keeper"
    key = contact.get("web3forms_key") or ""
    contact_js = json.dumps({"name": cname, "u": cu, "d": cd, "key": key}, ensure_ascii=False).replace("</", "<\\/")
    reach = ('<p class="reach" id="reach">' + bi(
        f'Do you run one of these spaces, or see something wrong? Open the place and choose '
        f'<b>I run this space</b> or <b>Fix a fact</b>. Missing a space? <b>Add a place</b>. '
        + (f'Each one is sent to {E(cname)}, ' if key else f'Each one becomes an email to {E(cname)}, ')
        + 'who reads the page you link before anything on the map changes.',
        f'¿Gestionas uno de estos espacios o ves algo que no está bien? Abre el sitio y elige '
        f'<b>Gestiono este espacio</b> o <b>Corregir un dato</b>. ¿Falta un espacio? <b>Añadir un sitio</b>. '
        + f'Cada nota le llega a {E(cname)}, que lee la página que enlazas antes de cambiar nada en el mapa.') + '</p>')
else:
    contact_js, reach = "null", ""
rel = OPT_LINK or "../../../cities/" + slug
parts = {
 "__LANG__": "en", "__TITLE__": E(title), "__LEDE__": bi(E(lede), E(ESL["lede"]) if ESL.get("lede") else None),
 "__LEDE_META__": E(lede), "__CSSVARS__": cssvars, "__CITY__": E(city), "__SLUG__": E(slug),
 "__TAGLINE__": bi(E(tagline), E(ESL["tagline"]) if ESL.get("tagline") else None),
 "__LIST_LABEL__": bi(E(list_label), E(ESL.get("list_label") or f"Se oye en {city}")), "__NLIST__": str(len(listed)),
 "__ROWS__": "".join(row_html(r) for r in listed),
 "__CHIPS__": "".join(chip("chip", t) for t in TONES), "__LEGEND__": "".join(chip("lg", t) for t in TONES),
 "__MAPMETA__": bi(E(f"{len(records)} places read" + (f" · {date(read_dates[-1])}" if len(read_dates) == 1 else "")),
                   E(f"{len(records)} sitios leídos" + (f" · {date_es(read_dates[-1])}" if len(read_dates) == 1 else ""))),
 "__CREDIT__": (bi(E(credit), E((ESL.get("media") or {}).get("credit")) if (ESL.get("media") or {}).get("credit") else None) + ". ") if credit else "", "__FONTS__": fonts_css,
 "__CONTACT_JS__": contact_js, "__REACH__": reach,
 "__TONES_JS__": json.dumps({t: {**tones[t], "word_es": tone_es[t] or tones[t]["word"]} for t in TONES}, ensure_ascii=False).replace("</", "<\\/"),
 "__CHANGES__": changes_html(),
 "__ALLPLACES__": "".join(place_html(r) for r in order_all), "__NALL__": str(len(records)), "__EDGE__": bi(E(edge), E(edge_es)),
 "__PLACES_LINK__": f"{rel}/places.json", "__REASONS_LINK__": f"{rel}/reasons.json" if rmap else "",
 "__WORDS_JS__": json.dumps({"en": words, "es": words_es}, ensure_ascii=False).replace("</", "<\\/"),
 "__ALT_JS__": json.dumps({"en": (look.get("media") or {}).get("alt", ""), "es": (ESL.get("media") or {}).get("alt") or (look.get("media") or {}).get("alt", "")}, ensure_ascii=False).replace("</", "<\\/"),
 "__BUILT__": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
}
for ph in list(parts) + ["__SCENE__", "__LEAFLET_CSS__", "__LEAFLET_JS__", "__DATA_JSON__"]:
    if ph not in t:
        sys.exit(f"template lacks {ph}")
for k, v in parts.items():
    t = t.replace(k, v)
t = t.replace("__LEAFLET_CSS__", (SRC / "vendor/leaflet.css").read_text())
for name, preview in (("index.html", False),) + ((() if OPT_INDEX else (("preview.html", True),))):
    page = t.replace("__SCENE__", scene(preview)).replace("__DATA_JSON__", js).replace("__LEAFLET_JS__", (SRC / "vendor/leaflet.js").read_text())
    if preview:
        page = page.replace('<a href="index.html">', '<a href="index.html" data-preview="1">')
    (OUT / name).write_text(page)
    print(f"built {OUT.relative_to(ROOT) if OUT.is_relative_to(ROOT) else OUT}/{name}  ({len(page)//1024} KB; {len(records)} places, {n['yes']} pass; from {source})")
for f in sorted(OUT.iterdir()):
    if f.suffix not in (".html",):
        print(f"  beside it: {f.name} ({f.stat().st_size//1024} KB)")
