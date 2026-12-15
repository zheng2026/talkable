<!-- <CENTERED SECTION FOR GITHUB DISPLAY> -->

<div align="center">

[![Talkable: co-working spaces where you can talk out loud](./.github/assets/hero.png)](https://talkable-map.vercel.app)

</div>

> A map of co-working spaces where you can talk out loud, to people or to your AI agents, without hiding in a phone booth. Every place is sorted by what its own pages say.

<div align="center">

[![Open the map](https://img.shields.io/badge/open%20the%20map-talkable--map.vercel.app-1d2a24?style=flat-square&labelColor=black)](https://talkable-map.vercel.app)
[![Languages](https://img.shields.io/badge/languages-EN%20%C2%B7%20ES-c4472a?style=flat-square&labelColor=black)](https://talkable-map.vercel.app)
[![Cities](https://img.shields.io/badge/cities-Valencia%20%C2%B7%20add%20yours-e0b43a?style=flat-square&labelColor=black)](ADD_A_CITY_for-your-agent.md)
[![Code licence](https://img.shields.io/badge/code-MIT-white?style=flat-square&labelColor=black)](LICENSE)
[![Data licence](https://img.shields.io/badge/data-CC%20BY%204.0-white?style=flat-square&labelColor=black)](LICENSE-DATA.md)

**[Open the map](https://talkable-map.vercel.app)** · [Add your city](#add-your-city) · [For agents](#for-agents) · [Fix a fact](#corrections)

</div>

<!-- </CENTERED SECTION FOR GITHUB DISPLAY> -->

<div align="center">

<a href="https://talkable-map.vercel.app"><img alt="Filtering the Valencia map, opening a place to read its own words, switching to Spanish" src="./.github/assets/demo.gif" width="860px" /></a>

</div>

| The map | The evidence |
|:---:|:---:|
| <a href="https://talkable-map.vercel.app"><img alt="Valencia: 31 places on the map, coloured by how much talking they allow" src=".github/assets/shot-map.jpg" width="420px" /></a> | <img alt="An open place: the space's own words, the rule they come from, and the date they were read" src=".github/assets/shot-evidence.jpg" width="420px" /> |
| **En español** | **On a phone** |
| <img alt="The same map in Spanish" src=".github/assets/shot-spanish.jpg" width="420px" /> | <img alt="The map on a phone" src=".github/assets/shot-phone.jpg" width="170px" /> |

## Why

*Some of us work by talking:* thinking out loud, calls, dictating to an AI agent. Most co-working spaces never say whether
that is fine at the desks, so you find out by getting a look. Talkable reads each space's own pages and puts what they say on a map.

## How places are sorted

| | Type | Means |
|---|---|---|
| 🟢 | **Think out loud** | a stated rule that talking at the desks is fine |
| 🟡 | **Keep it down** | a talk rule that asks for a low voice (the quote says so) |
| 🟠 | **Take it outside** | no talk rule, but its own café or a terrace |
| ⚫ | **Unconfirmed** | its pages could not be read, or they disagree |

### The one rule: every attribute is a claim

Each answer is `yes`, `no` or `unknown`, with the page it came from, the words on that page and the date it was read.
Nothing is inferred from a photo, a vibe or a review. Unknown is an honest value. Prices are shown as published and, where the
page says "+ IVA", with the VAT added; where the page does not say, the page says so.

## Add your city

A city is a folder of data, so you (or your coding agent) can add yours without touching the code.
Follow **[ADD_A_CITY_for-your-agent.md](ADD_A_CITY_for-your-agent.md)**: one page a person or an agent can follow.

- `places.json` (required): the spaces and their claims. `config.json` (required): where the city is, and optionally its look.
- `reasons.json`, `prices.json` (optional): checked reasons and prices, each with its quote and page.
- `config.json` → `contact` (optional): lets owners and visitors send fixes from the page through Web3Forms. Use **your own**
  Web3Forms key and address, never another city's.

The data format is in [cities/SCHEMA.md](cities/SCHEMA.md); `cities/_fixture-no-media/` is a small invented test city.

## Build the page

Python 3, standard library only:

```bash
python3 scripts/validate_city.py cities/valencia        # last line: PASS
python3 scripts/build_city_page.py valencia             # writes build/valencia/index.html and preview.html
python3 scripts/read_city_page.py build/valencia/index.html cities/valencia   # last line: MATCH
```

Open `build/valencia/index.html` in a browser. The page itself is made from `site-src/` (one template, the drawn banner, fonts and Leaflet); `python3 scripts/build_site.py` builds the whole website into `site/`. The map uses Leaflet and OpenStreetMap tiles (no key); the places draw even without tiles.
Valencia's painted film is the maintainer's artwork and is not in this repository, so a copy builds with the drawn banner instead.

## For agents

The built page carries all its data as JSON (`<script type="application/json" id="city-data">`) and every place as plain HTML.
See [FOR_AGENTS.md](FOR_AGENTS.md).

## Corrections

Run a space on the map, or see something wrong? Use **I run this space** or **Fix a fact** on the page, with a link to the page
that shows it. Nothing changes on the map until that page has been read. What changed and when: [CHANGELOG.md](CHANGELOG.md).

## Credits and licences

- **Code** (scripts, page templates): MIT, see [LICENSE](LICENSE).
- **Data** (`cities/`, the verification records and their evidence): CC BY 4.0, see [LICENSE-DATA.md](LICENSE-DATA.md).
  Credit: "Talkable, by Jade Zheng and contributors".
- Not ours: the spaces' quoted words (theirs, quoted as evidence), map data © OpenStreetMap contributors (ODbL), Leaflet
  (BSD-2-Clause), fonts Source Serif 4 and DM Sans (SIL Open Font License, in `site-src/fonts/`).
- Valencia's painted film is the maintainer's artwork. It is not in this repository's code or data and not covered by these
  licences; the pictures in `.github/assets/` show it as part of the live page.
