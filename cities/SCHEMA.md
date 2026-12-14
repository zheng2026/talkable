# The standard record (schema v1)

A city is a data-only folder: `cities/<city>/places.json` + `cities/<city>/config.json`.
`<city>` is lowercase ASCII with hyphens (`valencia`, `new-york`). No code changes are needed to add a city.
Check a folder with: `python3 scripts/validate_city.py cities/<city>`

## config.json

```json
{
  "schema_version": 1,
  "city": "Valencia",
  "country": "ES",
  "center": [39.4699, -0.3763],
  "zoom": 13,
  "bbox": [39.40, -0.44, 39.52, -0.30],
  "languages": ["es", "en"],
  "boundary_note": "Where the line was drawn, in one sentence.",
  "updated": "2026-11-10",
  "maintainers": ["a name or handle, no email required"]
}
```

`center` is `[lat, lon]`. `bbox` is `[south, west, north, east]`; every place with coordinates must fall inside it.

## places.json

A JSON array, best fit first: the order of the array is the display order among places with the same number of `yes`. One object per place:

| Field | Type | Rule |
|---|---|---|
| `id` | string | unique in the file, lowercase `a-z 0-9 -` |
| `name` | string | as the space writes it |
| `address` | string | street, number, postcode, city |
| `barrio` | string | neighbourhood |
| `district` | string | optional |
| `lat`, `lon` | number or null | WGS84. null only if geocoding failed (say why in `notes`) |
| `geocode_source` | string | `nominatim` (house number and postcode matched), `nominatim-street` (street centre, number not found), `manual` (placed by hand), `none` (exactly when `lat` and `lon` are null) |
| `website` | string or null | the space's own site, `https://…`; null when it has none (say so in `notes`) |
| `day_pass` | object or null | `{"text": "Day pass 20 € + IVA", "url": "…"}`: the price as published, with the page |
| `email`, `phone` | string or null | only as printed on the space's own site or listing |
| `contact_source_url` | string | where the email/phone was read; `""` when there is no contact at all |
| `operating` | claim-like object | `{"value": "yes/unknown/no", "evidence": "…", "url": "…", "date_read": "YYYY-MM-DD"}`. No `source_type`. With `unknown`, `url` may be `""` and `evidence` says what was looked at. `no` covers closed and not open yet |
| `claims` | object | exactly four keys, below |
| `notes` | string | free text |

### The four claims

`claims.terrace`, `claims.own_cafe`, `claims.talk_space`, `claims.talk_policy`. Each is:

```json
{
  "value": "yes",
  "source_type": "own_site",
  "url": "https://example.com/house-rules",
  "evidence": "a short quote in the original language, or a description of the photo",
  "date_read": "2026-11-09"
}
```

- `value`: `yes`, `no` or `unknown`. Nothing else.
- `source_type`: `own_site`, `house_rules`, `faq`, `google_maps`, `review`, `third_party`, or `none` (only with `unknown`).
- **`yes` and `no` need a `url` and an `evidence` string.** `unknown` needs neither, but `evidence` should say what was checked.
- `date_read` is the day a person or agent read the page.

What each claim means:

| Claim | yes means | not enough |
|---|---|---|
| `terrace` | a terrace, patio or rooftop that people working there can use | a balcony in a stock photo |
| `own_cafe` | a café inside or run by the space | a kitchen with a free coffee machine (that is `no`) |
| `talk_space` | a place to talk or take calls that is not a phone booth and costs nothing extra: lounge, patio, café area | bookable meeting rooms that cost extra |
| `talk_policy` | a stated rule that low-volume talking or calls at the desks is allowed | "friendly community" wording, an aggregator blurb. A stated silent rule is `no` |

Edge cases, decided:

- **"Calls only in booths" / "silent room"** is `talk_policy: no`. It says nothing about `talk_space`, which stays `unknown` unless a non-booth area is named.
- **A terrace or patio alone** makes `terrace: yes`. It makes `talk_space: yes` only when the source presents it as a place to sit, meet or work ("patio con mesas para reuniones", a terrace pass). Otherwise `talk_space` stays `unknown`.
- **`third_party`** (a directory or listing that is not the space's own) is the weakest source. Use it only for a plain fact quoted word for word ("kitchen", "complimentary coffee"), never for a `yes` on `talk_policy`. An aggregator's marketing blurb ("great community vibe") supports nothing.
- **Absence of a mention is `unknown`, not `no`.** "The site does not mention a terrace" is `unknown`.

**Never infer.** A claim without a page that shows it is `unknown`. Unknown is a good value: it becomes a question for outreach.

## Added 2026-12-14: the look of a city, and the check of the three reasons (both optional)

The city page (`python3 scripts/build_city_page.py <city>`) reads only the city folder. Two optional parts let a city set its own
look and its own checked reasons without touching any code. A city with neither still builds and looks right.

### `config.json` → `"look"` (optional)

```json
"look": {
  "title": "Overheard in Valencia",
  "lede": "One or two plain sentences under the title.",
  "paper": "#f7f0e2", "ink": "#1f2430", "accent": "#3a62ab",
  "words": {"policy": "Calls are fine", "cafe": "Own café", "terrace": "Terrace"},
  "media": {
    "video": "media/scene.mp4", "poster": "media/scene-end.jpg", "poster_small": "media/scene-end-small.jpg",
    "alt": "What the picture shows, in words.", "credit": "Who made it"
  }
}
```

- Every key is optional. Missing `title` → "Overheard in <city>"; missing colours → the default cream, ink and blue.
- Colours are `#rrggbb` only. Keep `ink` dark on a light `paper`, and one `accent`.
- `media` files live in `cities/<city>/media/`. `video` is a short muted `.mp4` (under 1 MB is best; it plays once and holds its
  last frame). A `video` needs a `poster` (`.jpg`, best the last frame): it is shown before playing, to people who ask for reduced
  motion, and in the one-file preview (`poster_small`, about 60 KB, is used there if given). `alt` is required with any media.
- Only use media you have the right to use. Valencia's film is Jade's artwork and its folder is kept out of git.

### `reasons.json` (optional)

The page shows a place when it has at least one of three reasons to talk there: `policy` (a stated rule that calls or talk at
the desks are fine), `cafe` (its own café), `terrace` (a terrace or patio members can use). Without `reasons.json` the page takes
them from the claims `talk_policy`, `own_cafe` and `terrace` of `places.json` (a `yes` there needs its quote and page anyway).
With it, the page uses this later, stricter check instead:

```json
{
  "schema": "reasons/1",
  "checked": "2026-12-07",
  "places": [
    {"id": "vortex-centro", "status": "yes", "date_read": "2026-12-07", "note": "free text",
     "reasons": {
       "policy":  {"value": "yes", "quote": "words copied from the page", "url": "https://…", "quote_en": "optional rough translation"},
       "cafe":    {"value": "not_found"},
       "terrace": {"value": "no"}}}
  ]
}
```

- One entry for every place of `places.json`, same `id`.
- `value`: `yes` (the page says so: `quote` and `url` required), `no` (the page says the opposite), `not_found` (the pages were
  read and say nothing), `unclear` (the pages disagree).
- `status`: `yes` exactly when one reason is `yes`; `no` when the pages were read and give no reason; `unverified` when they could
  not be read or disagree.
- `quote_en` is shown under the quote and labelled a rough translation. The `quote` itself stays verbatim.
- `validate_city.py` checks both parts when they are there.

## Added 2026-12-14 (afternoon): the "Out Loud" page, its four types, and the voice of a talk rule

The city page now follows Jade's chosen design ("Out Loud", pictures in `inbox/1214-designs-from Astra/`). Each place gets one
**type** ("tone"), worked out by `scripts/build_city_page.py` from its claims only. Nothing new is judged:

| tone | word on the page (default) | rule |
|---|---|---|
| `think` | Think out loud | `policy` is yes, and its quote sets no voice limit |
| `keep` | Keep it down | `policy` is yes, and its quote limits the voice (`"voice": "low"`, below) |
| `outside` | Take it outside | no talk rule, but its own café or a terrace (`cafe` or `terrace` is yes) |
| `unconfirmed` | Unconfirmed | `status` is `unverified` |
| `quiet` | (not in the list; a faint dot) | `status` is `no` |

The numbered list and the numbered markers hold every place with a tone other than `quiet`, sorted by tone, then by name.

### `reasons.json`: the voice of a talk rule (optional)

On a `policy` reason that is yes, `"voice": "low"` says the rule's own quote limits the voice, and `"voice_words"` copies the
words of the quote that say so (the validator checks they are inside `quote`). No field means the quote sets no limit.

```json
"policy": {"value": "yes", "quote": "… llamadas puntuales y cortas en tono de voz de biblioteca", "url": "https://…",
           "voice": "low", "voice_words": "en tono de voz de biblioteca"}
```

A city built from the claims of `places.json` (no `reasons.json`) has no voice field, so every talk rule there is `think`.

### `config.json` → `"look"`: new optional keys

```json
"look": {
  "title": "Talkable", "tagline": "Some of us work by talking.",
  "lede": "A map of places in Valencia where you can talk to your AI agents without having to hide in a phone booth.",
  "list_label": "Overheard in Valencia",
  "paper": "#fcf8ee", "ink": "#1d2a24", "accent": "#b8432a",
  "map_tone": "soft",
  "tones": {"think": {"word": "Think out loud", "color": "#2d5b45"}, "keep": {"word": "Keep it down", "color": "#e2b93b"},
            "outside": {"word": "Take it outside", "color": "#c4522b"}, "unconfirmed": {"word": "Unconfirmed", "color": "#6f6f6b"}}
}
```

- `map_tone` washes the OpenStreetMap tiles: `grey`, `paper`, `soft` (cream with a little green; the default) or `full`
  (the tiles as they come). The places draw the same with any tone, and without tiles.
- `tones` may set any of the four types' word and colour; missing ones keep the defaults above. Markers on `keep` use dark
  text (the default yellow is light); the others white.
- Missing `title` → "Talkable" (the project's name, chosen by Jade on 2026-12-14); missing `tagline` and `lede` → the defaults above with the city's name; `list_label` → "Overheard in <city>".
- The film's `credit` now sits in the footer.

### `config.json` → `"contact"`: how owners and visitors reach the keeper (optional; added 2026-12-14, 20:12)

```json
"contact": {"name": "Jade", "email": "you@example.org", "web3forms_key": "36-character Web3Forms access key"}
```

- With `web3forms_key`, every "I run this space", "Fix a fact" and "Add a place" form ends in **Send to <name>**: one press sends
  the note through Web3Forms to the inbox that key belongs to, in plain words plus a block the keeper's checker reads
  (`python3 scripts/check_notes.py`, format `talkers-chart-notes`). A sender's email, if given, becomes the reply-to.
- If sending fails, the note stays in "Your notes" (marked "not sent", with a Send button) and the page shows `email` to write to.
- The key is public by design (it only lets a page send to that one inbox). **Use your own key for your city**: create one at
  web3forms.com with your own address. Never copy another city's key.
- Without `contact` the forms keep notes in the browser and export them as a file, as before.
- A note is a lead, never evidence: nothing on the map changes until the keeper has read the page the note links.
- Tests: add `?dry-run` to the page address to build the message and send nothing (`?dry-run=fail` shows the "Not sent" path).

### `look.banner` and the drawn banner (added 2026-12-14 21:24)

A city with no picture or film (`look.media` missing) gets a banner the page draws itself: a café, a bench under a tree and a
glass studio, coloured only by the city's own `paper`, `ink`, `accent` and four type colours (`mocks/stet_2026-12-14/src/banner.svg.html`).
`"banner": "none"` leaves it out. A city with its own picture shows its picture instead.

## `prices.json` (optional; added 2026-12-14 21:46)

The prices a visitor pays, each a claim read from the space's own site, shown on the page **with the country's VAT** added only
where the page itself says the price excludes it.

```json
{
  "schema": "prices/1", "read_on": "2026-12-14", "vat": {"rate": 0.21, "name": "IVA"},
  "places": {
    "vortex-centro": {
      "day":   {"eur": 25, "iva": "plus", "from": false, "plan": "Pase diario", "quote": "Pase diario 25 € + IVA",
                "iva_quote": null, "url": "https://…/tarifas-vortex-centro/", "date_read": "2026-12-14"},
      "month": {"eur": 215, "iva": "plus", "from": false, "plan": "Flex Full", "quote": "…", "iva_quote": "precios + IVA",
                "url": "https://…", "date_read": "2026-12-14"}}
  },
  "none": {"regus-plaza-del-ayuntamiento": "prices only on request"}
}
```

- `day` = a day pass for one person; `month` = the cheapest monthly desk in the shared area (hot desk, flex or fixed) for one
  person. Not offices, virtual offices, meeting rooms or packs of days.
- `eur` is the amount **as published**. `iva`: `plus` (the page says it excludes VAT: "+ IVA", "IVA no incluido", "sin IVA"),
  `incl` (the page says it includes VAT), `unstated` (the page does not say). `plus` and `incl` need the page's VAT words in
  `quote` or `iva_quote` (the validator checks). `from` is true for "desde" / "a partir de".
- The page shows: `plus` → amount × (1 + rate), with the published amount beside it; `incl` → the amount; `unstated` → the
  amount as published and, in words, what it would be with VAT added. Nothing is guessed.
- `none` lists places whose own site publishes no price, with the reason. A place in neither list shows no price.

## `i18n/es.json` (optional; added 2026-12-14 23:55): the page in Spanish

The page carries English and Spanish. It opens in Spanish when the visitor's browser prefers Spanish or Valencian/Catalan
(`es`, `ca`), otherwise in English; the **EN / ES** toggle switches and remembers the choice; `?lang=es` or `?lang=en` in the
address forces one (good for sharing). All the page's own words come in both languages. A city adds its Spanish wording here:

```json
{"lang": "es",
 "look": {"tagline": "…", "lede": "…", "list_label": "Se oye en <city>",
          "tones": {"think": "Piensa en voz alta", "keep": "En voz baja", "outside": "Sal a hablar", "unconfirmed": "Sin confirmar"},
          "words": {"policy": "Se puede hablar", "cafe": "Cafetería propia", "terrace": "Terraza"},
          "media": {"alt": "…", "credit": "…"}},
 "notes": {"<place id>": "the note in Spanish"},
 "price_none": {"<place id>": "why there is no price, in Spanish"}}
```

Anything missing falls back to English. The quotes are never translated: they stay as the space wrote them, and in Spanish
the rough English line under each quote is hidden. Valencia's file was translated by the builder and has not yet been checked
by a native speaker.

## `changelog.json` (optional; added 2026-12-15): what changed

```json
{"schema": "changelog/1", "entries": [{"date": "YYYY-MM-DD", "kind": "data", "en": "One line: what changed.", "es": "La misma línea en español."}]}
```

`kind`: `data` (the places, their claims or prices) or `site` (how the page works). The page shows "Updated <newest date> ·
What changed" and the list, newest first. `python3 scripts/build_changelog.py` writes the repository's `CHANGELOG.md` from
every city's file. Add an entry whenever a claim, a price or a place changes, so a visitor can see how old a fact is.
