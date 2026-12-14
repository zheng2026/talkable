#!/usr/bin/env python3
"""Spot-check: open a page again and look for phrases. Usage: spotcheck.py <url> <phrase> [<phrase> ...]
Prints FOUND/MISSING per phrase with 60 characters of context. Stdlib only."""
import html, re, sys, urllib.request
url, phrases = sys.argv[1], sys.argv[2:]
req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Macintosh) valencia-cowork-talk-map spot-check"})
try:
    raw = urllib.request.urlopen(req, timeout=25).read().decode("utf-8", "replace")
except Exception as e:
    print(f"FETCH FAILED {url}: {e}"); sys.exit(0)
text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<(script|style)[\s\S]*?</\1>|<[^>]+>", " ", raw)))
print(f"{url}  ({len(text)} chars of text)")
low = text.lower()
for ph in phrases:
    i = low.find(ph.lower())
    print(("  FOUND   " if i >= 0 else "  MISSING ") + repr(ph) + (f"  …{text[max(0,i-60):i+len(ph)+60]}…" if i >= 0 else ""))
