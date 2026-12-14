# Add a city: a page for your coding agent

Point your coding agent at this file (or paste it). It needs a shell, Python 3 (no packages) and, for the pictures, Node 22 and
Google Chrome. It needs no account and no key. Everything it writes goes in ONE new folder: `cities/<your-city>/`.

The map answers one question for people who talk to their computer while they work: **in this city, which co-working spaces let
you talk out loud, and why?** There are three reasons: the space states a rule that calls or talk at the desks are fine (`policy`),
it has its own café (`cafe`), or it has a terrace or patio members can use (`terrace`).

## Never

1. **Never contact a space.** No email, no form, no message, no call. Reading its public pages is fine.
2. **Never invent an attribute.** Every `yes` or `no` carries the page it came from (`url`) and words copied from that page
   (`evidence` or `quote`), plus the day it was read. If no page shows it, the value is `unknown` (or `not_found` in reasons.json).
   A vibe, a stock photo or a directory's marketing line is not evidence. One wrong `yes` costs more than ten honest `unknown`.
3. **Never edit anything outside `cities/<your-city>/`**: not `scripts/`, not `mocks/`, not another city.
4. **Never use a picture or film you have no right to use.** No media is fine; the page looks right without it.

## Steps

1. **Make the folder**, lowercase ASCII with hyphens: `cities/madrid`, `cities/new-york`. Test data with invented places goes
   in a folder that starts with `_` and says so (`cities/_fixture-no-media` is one: open sea at 0,0, five invented desks), and
   every invented name says "(test)". Real places never go in a test folder, and invented ones never go in a real city.

2. **Write `cities/<city>/config.json`.** Start from this and change every value:
   ```json
   {
     "schema_version": 1, "city": "Madrid", "country": "ES",
     "center": [40.4168, -3.7038], "zoom": 13, "bbox": [40.31, -3.83, 40.56, -3.52],
     "languages": ["es", "en"],
     "boundary_note": "One sentence: where you drew the line.",
     "updated": "YYYY-MM-DD", "maintainers": ["your name or handle"],
     "look": { "list_label": "Overheard in Madrid", "map_tone": "soft" }
   }
   ```
   Optional: `"contact": {"name": "…", "email": "…", "web3forms_key": "…"}` so owners can send fixes straight to the city's
   keeper (your own Web3Forms key, never another city's; see `cities/SCHEMA.md`, "contact").
   `center` is `[lat, lon]`; `bbox` is `[south, west, north, east]` and must hold every place. `look` is optional; all its keys
   are listed in `cities/SCHEMA.md` (title, lede, three colours, the three button words, optional media).

3. **Write `cities/<city>/places.json`**: a JSON array, one object per space that sells co-working (desks, day passes or
   memberships). The full record is in `cities/SCHEMA.md`; one real example is the first object of `cities/valencia/places.json`.
   The part that matters most is `claims`, four of them, each like this:
   ```json
   "terrace": {"value": "yes", "source_type": "own_site", "url": "https://the-space.example/rooftop",
               "evidence": "words copied from that page, original language, under 25 words", "date_read": "YYYY-MM-DD"}
   ```
   - `value`: `yes`, `no` or `unknown`. `source_type`: `own_site`, `house_rules`, `faq`, `google_maps`, `review`, `third_party`,
     or `none` (only with `unknown`).
   - `talk_policy` yes = a stated rule that quiet talk or calls at the desks are allowed. "Calls only in booths" is `no`.
   - `own_cafe` yes = a café inside or run by the space. A kitchen with a free coffee machine is `no`.
   - `terrace` yes = a terrace, patio or rooftop people working there can use. A park nearby is not.
   - `talk_space` yes = somewhere to talk that is not a phone booth and costs nothing extra.
   - Evidence order: the space's own words > its own photos > listings and reviews > the address. Sources disagree → `unknown`.
   - Coordinates: OpenStreetMap Nominatim, at most one request a second, a plain `User-Agent`, no personal email in it.

4. **Optional: `cities/<city>/reasons.json`**, a stricter second check of the three reasons with a quote per `yes`
   (format in `cities/SCHEMA.md`, example `cities/valencia/reasons.json`). Without it the page uses the claims of step 3.

5. **Optional: media** in `cities/<city>/media/` (a short muted `.mp4` plus a `.jpg` still of its last frame, or only a still),
   named in `look.media` with an `alt` text. Skip this step if you have nothing you may use.

6. **Validate.** From the project folder; the last line must be `PASS`:
   ```
   python3 scripts/validate_city.py cities/<city>
   ```

7. **Build the page.** It never touches another city:
   ```
   python3 scripts/build_city_page.py <city>
   ```
   It writes `mocks/stet_2026-12-14/<city>/index.html` (for a browser; media copied beside it) and `preview.html` (one file).

8. **Prove it without a browser.** This reads the built page the way an agent would and compares it with your files:
   ```
   python3 scripts/read_city_page.py mocks/stet_2026-12-14/<city>/index.html cities/<city>
   ```
   It must end with `MATCH`.

9. **Prove it with pictures.** Two stills, then open them and look (empty map, missing places or broken text mean a fix):
   ```
   node "<path to>/cdp_shot.mjs" view "file://$PWD/mocks/stet_2026-12-14/<city>/index.html" /tmp/<city>_390.png 390 844
   node "<path to>/cdp_shot.mjs" view "file://$PWD/mocks/stet_2026-12-14/<city>/index.html" /tmp/<city>_1280.png 1280 900
   ```
   `cdp_shot.mjs` is a small screenshot tool the maintainer keeps outside this project. If you do not have it, any headless browser screenshot at those two
   sizes will do, for example `chrome --headless --screenshot=/tmp/x.png --window-size=1280,900 file://…`. The map tiles come
   from OpenStreetMap; without a network the dots still draw on a blank background.

10. **Hand back** to the person who asked: the folder, the last lines of steps 6 and 8, the two stills, how many places and how
    many `yes` / `no` / `unknown`, and any space you could not confirm is open. Do not commit or publish unless they say so.

## What the page does with your data

It lists, for every place with a reason, the sentence from its own page (with a rough translation if you gave `quote_en`), the
map dot, the page link and the day read. Every place, including those with no reason, is also listed as plain text at the bottom
and as JSON in the page (`<script type="application/json" id="city-data">`), so other agents can read it. See `FOR_AGENTS.md`.
