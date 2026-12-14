# Add your city

A city is two data files. You write no code. A coding agent can follow this page top to bottom.

```
cities/<your-city>/
  config.json     where the city is and where you drew the line
  places.json     one record per co-working space, each attribute a claim with a source
```

The record is defined in [`cities/SCHEMA.md`](cities/SCHEMA.md). A complete example: [`cities/valencia/`](cities/valencia/).

## The one rule

**Every attribute is a claim: `yes`, `no` or `unknown`, and `yes` / `no` carry the URL and a short quote (or a description of the photo) from the page that shows it.** Evidence is the space's own site, its house rules, its FAQ, its Google Maps listing photos or a review. An aggregator blurb, a stock photo or a "friendly vibe" is not evidence. If you cannot find a page that shows it, write `unknown`. A map full of honest `unknown` is useful; one wrong `yes` is not.

## Steps

1. **Name the folder.** Lowercase ASCII with hyphens: `cities/lisbon`, `cities/new-york`.

2. **Write `config.json`.** Copy `cities/valencia/config.json` and change every value.
   - `center` is `[lat, lon]`; `bbox` is `[south, west, north, east]` and must contain every place.
   - `boundary_note`: one sentence on where you drew the line (municipality only? which suburbs are out?).

3. **List the spaces.** Search the city district by district. Include a space only if it sells co-working (desks, day passes or memberships). Leave out cafés that merely tolerate laptops. Check each one is operating: a review or post from the last six months. A closed space stays in the file with `operating.value: "no"` so nobody adds it again.

4. **Fill the four claims for each space**, from its own pages first:
   - `terrace`: a terrace, patio or rooftop people working there can use.
   - `own_cafe`: a café inside or run by the space. A kitchen with a coffee machine is `no`.
   - `talk_space`: somewhere to talk or take calls that is not a phone booth and costs nothing extra (lounge, patio, café area). Paid meeting rooms do not count.
   - `talk_policy`: a stated rule that quiet talking at the desks is allowed (`yes`) or that the room is silent (`no`). Nothing stated is `unknown`.

5. **Add the contact details** as printed on the space's own site (`email`, `phone`, `contact_source_url`) and the day-pass price if it is published (`day_pass.text`, `day_pass.url`). Do not guess an email address.

6. **Geocode.** Use OpenStreetMap Nominatim, at most one request per second, with a descriptive `User-Agent` and no personal email:
   ```
   https://nominatim.openstreetmap.org/search?format=jsonv2&limit=1&q=<address>
   ```
   Set `geocode_source` to `nominatim`, to `nominatim-street` if only the street was found, or to `manual` if you placed it by hand. If nothing works, leave `lat` and `lon` as `null` and set `geocode_source` to `none`: the place still shows in the list.

7. **Validate.** This is the one command; it must end with `PASS`:
   ```bash
   python3 scripts/validate_city.py cities/<your-city>
   ```
   Python 3, no packages. It prints one line per problem. Warnings (unknown claims, missing coordinates) do not fail it.

8. **Look at it.** Build the map pages with your city's data and open one:
   ```bash
   python3 scripts/build_mocks.py --city <your-city>
   ```
   The files land in `mocks/` under the same names as always (`proto-a-nomad.html` …), so this **overwrites the Valencia build**. Each is a single self-contained HTML file. Look, then restore with `python3 scripts/build_mocks.py`, and leave `mocks/` out of your pull request.

9. **Send it.** One pull request with only your `cities/<your-city>/` folder. In the description: how many places, how many claims are `yes` / `no` / `unknown`, the date you read the pages, and any space you could not confirm is open.

## For a coding agent

- Read `cities/SCHEMA.md` (the "Edge cases, decided" list answers most doubts) and one Valencia record before writing anything.
- `country` is the ISO 3166-1 alpha-2 code (`ES`, `PT`, `US`).
- Do not contact the spaces. No emails, no forms. Questions for a human go in the pull-request description.
- Quote in the original language, under 25 words per quote. Record `date_read` as the day you opened the page.
- Do not edit `scripts/`, `mocks/src/` or another city's folder in a city pull request.
- Run step 7 and paste its last two lines into the pull-request description.

## Not decided yet

The licence for the data and the code, and the public home of this project, are the maintainer's open decisions. Until they are settled there is no public repository to send a pull request to.

## Notes from owners and visitors (added 2026-12-07)

The treasure map (`mocks/treasure_2026-12-07/opus.html`) lets anyone leave a note without an account:

- **"I run this space"** (in a place's popup): an owner or manager says what they offer now (talk rule at the desks, a place to talk that is not a booth, terrace, café), in their own words, with a link to their house rules.
- **"Fix a fact"** (in a place's popup): a visitor says a fact changed, with the page and the words on it. A link is required.
- **"+ Add a place"** (top bar): tap the map where it is, give the name, the reasons, the page and its words. It shows as a dashed "?".

Notes show on the map at once, always marked "not checked yet", and are kept in that browser only. Nothing is sent anywhere: "Your notes" gives a file to download or copy, which the person sends to the map keeper. The keeper runs

```bash
python3 scripts/check_notes.py talkers-chart-notes-YYYY-MM-DD.json cities/<city>
```

which prints what each note proposes and never writes. A note is a lead, not evidence: the keeper opens the link, and only if the page shows it edits `places.json` with a normal claim (`own_site`, `house_rules`…) and runs `validate_city.py`. An owner's word without a page stays `unknown`.

## The city page (added 2026-12-14)

(2026-12-14 afternoon: the page is now "Out Loud", after Jade's chosen design; same build command, same city folder.
Its four types and the new optional `look` keys are in `cities/SCHEMA.md`, last section.) A newer page, "Overheard", is built from the city folder alone, including its look (title, colours, words, optional film or
still) and an optional stricter check of the three reasons (`reasons.json`). Both are described in `cities/SCHEMA.md` (last
section). A coding agent should follow `ADD_A_CITY_for-your-agent.md`, the one-page version of this guide with the build and
proof commands:

```bash
python3 scripts/validate_city.py cities/<your-city>
python3 scripts/build_city_page.py <your-city>
python3 scripts/read_city_page.py mocks/stet_2026-12-14/<your-city>/index.html cities/<your-city>
```

How agents read the map: `FOR_AGENTS.md`. A test city with invented places and no media: `cities/_fixture-no-media/`.
