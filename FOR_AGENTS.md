# For agents: how to read this map without a browser

This project maps co-working spaces where you may talk out loud while you work (to people or to an AI agent), city by city.

## Where the data is

- **The plain files** (best): `cities/<city>/places.json` (every space, four claims each), `cities/<city>/reasons.json`
  (optional: the check of the three reasons, with a quote per yes), `cities/<city>/config.json` (where the city is, its look).
  Field rules: `cities/SCHEMA.md`.
- **Inside a built page** (`mocks/stet_2026-12-14/<city>/index.html` or `preview.html`):
  - `<script type="application/json" id="city-data">`: the whole dataset of the page. The id `city-data` is unique in the page and this opening tag appears exactly once in its text, so the first text match of the tag up to the next `</script>` is the data, format `talk-map-city/1`, with a
    `for_agents` field that repeats the meaning of every field.
  - `<section id="all-places">`: every place as plain HTML, readable without running any script. Each is
    `<li id="place-<id>" data-status="yes|no|unverified">`, its name in `<h3>`, and one `<dd data-reason="policy|cafe|terrace"
    data-value="yes|no|not_found|unclear">` per reason, followed by the quote and the page link when the value is yes.
  - The footer links the plain `places.json` (and `reasons.json` when the city has one).

## What the fields mean

- `tone` (since 2026-12-14 afternoon) is how the page sorts a place: `think` (a talk rule at the desks), `keep` (a talk rule
  whose quote limits the voice: `voice_words` copies those words), `outside` (no talk rule, but its own café or a terrace),
  `unconfirmed` (status unverified), `quiet` (status no). Rules: `cities/SCHEMA.md`, last section.
- `status`: `yes` = at least one reason, shown with the space's own words; `no` = the pages were read and give no reason;
  `unverified` = the pages could not be read, or they disagree.
- The three reasons: `policy` = a stated rule that calls or talk at the desks are fine; `cafe` = its own café (a free coffee
  machine is not one); `terrace` = a terrace, patio or rooftop members can use.
- Each reason is a **claim**: `value`, and for `yes` the `quote` (verbatim, original language), the `url` of the page, and the
  `date_read`. `quote_en` is a rough translation. **`not_found` is not `no`**: it means nobody found it written down.
- Nothing here was confirmed by contacting a space. A claim is as old as its `date_read`.

## Check that a page and its files agree

```
python3 scripts/read_city_page.py mocks/stet_2026-12-14/valencia/index.html cities/valencia
```

It reads the page as text (no browser), counts places and reasons from the JSON block and from the HTML list, and compares both
with the city folder. Last line `MATCH` or `MISMATCH`. It still gave MATCH on the "Out Loud" page (14 Dec 2026, afternoon). On 2026-12-14 Valencia gave 52 places, 17 passing (policy 4, café 3,
terrace 14), MATCH.

To add a city, follow `ADD_A_CITY_for-your-agent.md`.
