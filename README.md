# Talkable: places where you can talk while you work

*Some of us work by talking.* A map of co-working spaces where you can talk out loud, for example to your AI agents,
without hiding in a phone booth. It starts with Valencia; a city is a folder of data, so anyone can add theirs.

In English and Spanish (it follows your browser; the EN / ES toggle switches). Every place is sorted by what its own pages say:

| Type | Means |
|---|---|
| Think out loud | a stated rule that talking at the desks is fine |
| Keep it down | a talk rule that asks for a low voice (the quote says so) |
| Take it outside | no talk rule, but its own café or a terrace |
| Unconfirmed | its pages could not be read, or they disagree |

## The one rule: every attribute is a claim

Each answer is `yes`, `no` or `unknown`, with the page it came from, the words on that page and the date it was read.
Nothing is inferred from a photo, a vibe or a review. Unknown is an honest value. Prices are shown as published and, where the
page says "+ IVA", with the VAT added; where the page does not say, the page says so.

## Build the page

Python 3 (standard library only):

```
python3 scripts/validate_city.py cities/valencia        # last line: PASS
python3 scripts/build_city_page.py valencia             # writes mocks/stet_2026-12-14/valencia/index.html and preview.html
python3 scripts/read_city_page.py mocks/stet_2026-12-14/valencia/index.html cities/valencia   # last line: MATCH
```

Open `index.html` in a browser. The map uses Leaflet and OpenStreetMap tiles (no key); the places draw even without tiles.
Valencia's painted film is the maintainer's artwork and is not in this repository, so a copy builds with the drawn banner instead.

## Add your city

Follow [ADD_A_CITY_for-your-agent.md](ADD_A_CITY_for-your-agent.md): one page a person or a coding agent can follow. The data
format is in [cities/SCHEMA.md](cities/SCHEMA.md); `cities/_fixture-no-media/` is a small invented test city.

- `places.json` (required): the spaces and their claims. `config.json` (required): where the city is, and optionally its look.
- `reasons.json`, `prices.json` (optional): checked reasons and prices, each with its quote and page.
- `config.json` → `contact` (optional): lets owners and visitors send fixes from the page through Web3Forms. Use **your own**
  Web3Forms key and address, never another city's.

## What changed

See [CHANGELOG.md](CHANGELOG.md) (built from each city's `changelog.json`; the page shows it too).

## For agents

The built page carries all its data as JSON (`<script type="application/json" id="city-data">`) and every place as plain HTML.
See [FOR_AGENTS.md](FOR_AGENTS.md).

## Corrections

Run a space on the map, or see something wrong? Use **I run this space** or **Fix a fact** on the page, with a link to the page
that shows it. Nothing changes on the map until that page has been read.

## Credits and licences

- **Code** (scripts, page templates): MIT, see [LICENSE](LICENSE).
- **Data** (`cities/`, the verification records and their evidence): CC BY 4.0, see [LICENSE-DATA.md](LICENSE-DATA.md).
  Credit: "Talkable, by Jade Zheng and contributors".
- Not ours: the spaces' quoted words (theirs, quoted as evidence), map data © OpenStreetMap contributors (ODbL), Leaflet
  (BSD-2-Clause), fonts Source Serif 4 and DM Sans (SIL Open Font License, in `mocks/stet_2026-12-14/src/fonts/`).
- Valencia's painted film is the maintainer's artwork; it is not in this repository and not covered by these licences.
