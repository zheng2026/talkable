#!/usr/bin/env python3
"""Read a space's OWN site as raw text (menus included) and print the sentences that matter.

  python3 scripts/site_snippets.py floors <url> [<url> ...]   # floor / level / light wording
  python3 scripts/site_snippets.py prices <url> [<url> ...]   # € amounts with their period, IVA, 24 h wording
  python3 scripts/site_snippets.py talk <url> [<url> ...]     # terrace / cafe / talk-or-call policy wording (2026-12-07)

Fetches each given URL plus up to MAX_SUB same-domain subpages whose link text or path looks relevant
(espacios, instalaciones, precios, tarifas, planes, plantas …). Prints, per page: URL, bytes, and each
matching snippet (deduplicated). Read-only; never posts anything.

Why it exists (2026-11-17): a summarising fetch tool dropped the menu "Planta 2 / Planta 3 / Ático" on
Garage Coworking, and a helper fell back to the "bajo" in the address. Raw text keeps the menu.
Pages built only by JavaScript come back near-empty: the tool says so ("thin page") instead of guessing.
"""
import html
import re
import sys
import urllib.parse
import urllib.request

MAX_SUB = 6
UA = "Mozilla/5.0 (Macintosh) cowork-map-research/0.1"

SUB_HINTS = {
    "floors": r"espacio|instalacion|space|planta|floor|nosotros|about|conoce|tour|galer|fotos|coworking",
    "prices": r"precio|tarifa|plan|price|pricing|rate|cuota|membres|espacio|coworking|oficina|mesa|desk",
    "talk": r"espacio|instalacion|servicio|space|faq|preguntas|normas|rules|terraza|cafe|cafeter|nosotros|about|coworking",
}
PATTERNS = {
    "floors": r"(?i)\b(plantas?|pisos?|floors?|storeys?|niveles?|levels?|altillo|entreplanta|mezzanine|ático|atico|attic|"
              r"rooftop|azotea|sótano|basement|planta baja|bajo\b|ground floor|primera planta|first floor|"
              r"luz natural|natural light|luminos|ventanal|window|patio|terraza)",
    "prices": r"(?i)(\d[\d.,]*\s*(€|euros?)|€\s*\d[\d.,]*|\bIVA\b|\bVAT\b|24\s*/\s*7|24\s*h|24 horas|365 días)",
    # 2026-12-07: Jade's three reasons (talk policy, terrace, cafe)
    "talk": r"(?i)\b(terraza|terrace|rooftop|azotea|ático|atico|patio|jard[ií]n|garden|"
            r"cafeter[ií]a|caf[eé] bar|\bbar\b|restaurante|brunch|barista|specialty coffee|café de especialidad|"
            r"llamadas?|calls?|hablar|talking|conversaci|silencio|silence|silent|quiet|ruido|noise|voz|voice|biblioteca|library|phone ?booths?|cabinas?)",
}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "es,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.geturl(), r.read(3_000_000).decode("utf-8", "ignore")


def text_of(raw):
    raw = re.sub(r"(?is)<(script|style|noscript|svg)\b.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</(p|li|h\d|div|section|a|span|td|tr)>", " · ", raw)
    t = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    t = re.sub(r"\s+", " ", t)
    return re.sub(r"(\s*·\s*)+", " · ", t).strip()


def sublinks(base, raw, mode):
    host = urllib.parse.urlparse(base).netloc.replace("www.", "")
    out = []
    for href, label in re.findall(r'(?is)<a\b[^>]*href=["\']([^"\'#]+)["\'][^>]*>(.*?)</a>', raw):
        u = urllib.parse.urljoin(base, href.strip())
        p = urllib.parse.urlparse(u)
        if p.scheme not in ("http", "https") or p.netloc.replace("www.", "") != host:
            continue
        if re.search(r"(?i)\.(jpg|png|webp|pdf|zip|svg)$|wp-json|/feed|/tag/|/author/|/blog/|/noticias/|/news/|lang=", u):
            continue
        hay = (urllib.parse.unquote(p.path) + " " + re.sub(r"<[^>]+>", " ", label)).lower()
        if re.search(SUB_HINTS[mode], hay) and u.rstrip("/") != base.rstrip("/") and u not in out:
            out.append(u)
    return out[:MAX_SUB]


def snippets(t, mode, width=110):
    seen, res = set(), []
    for m in re.finditer(PATTERNS[mode], t):
        s = t[max(0, m.start() - width): m.end() + width]
        key = re.sub(r"\W+", "", s[width - 30: width + 40].lower())
        if key in seen:
            continue
        seen.add(key)
        res.append(s)
    return res


def main():
    if len(sys.argv) < 3 or sys.argv[1] not in PATTERNS:
        sys.exit(__doc__)
    mode = sys.argv[1]
    for start in sys.argv[2:]:
        try:
            final, raw = fetch(start)
        except Exception as e:  # report and move on: one dead site must not stop the sweep
            print(f"== {start}\n   FETCH FAILED: {type(e).__name__}: {str(e)[:120]}")
            continue
        pages = [(final, raw)]
        for u in sublinks(final, raw, mode):
            try:
                pages.append(fetch(u))
            except Exception as e:
                print(f"   (subpage failed {u}: {type(e).__name__})")
        for url, r in pages:
            t = text_of(r)
            sn = snippets(t, mode)
            thin = "  [thin page: likely built by JavaScript]" if len(t) < 600 else ""
            print(f"== {url}  ({len(t)} chars text){thin}")
            for s in sn[:25]:
                print("   -", s)
            if len(sn) > 25:
                print(f"   … {len(sn) - 25} more")


if __name__ == "__main__":
    main()
