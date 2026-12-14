# References: maps and directories that tech / remote / startup people use and share

Research run 2026-11-10, 00:00-00:12, public pages only. The fetch tool returns page text, not images, so colour and typography notes come from text clues or from what is already known about these products. Each note says where it came from.

## 1. Nomads.com (formerly Nomad List)
- URL: https://nomads.com (opened)
- What it is: a city directory for remote workers. Every city is a card with scores for cost, internet, safety and "liked", plus a members' community, meetups and chat.
- Evidence: Product Hunt #1 Product of the Day four times. 1.0 (2014) got 450 upvotes, 2.0 (2015) 766, 3.0 (2017) 1.2k and 5.0 (2019) 1.1k, per https://hunted.space/dashboard/nomadlist/launches/nomad-list-5-0 (third-party tracker). The page itself claims 49,412 members and 9.0 from 9,035 reviews (read 2026-11-10).
- Style:
  - Grid of photo cards. Each card has a city photo, a flag, the name and a few score bars. You switch between Grid, Map and Chart views with one "Change view" control.
  - Filters sit in a long, collapsible side panel (What / Where / When / Cost / Climate / Health). Emoji are the labels ("Warm now", price caps). Sorting has many options, and a Compare tool and a dark-mode toggle are included.
  - The map is a secondary view. Its hint, "hold CTRL and drag to pan", shows it was built for desktop. The data and the cards carry the product, not the map. People also come for the social layer: "going" counts, avatar stacks and RSVP counts on meetups.

## 2. Hoodmaps
- URL: https://hoodmaps.com (opened; the text shows tags and vote counts, not the visuals)
- What it is: a crowdsourced map that paints city neighbourhoods by who hangs out there (tourists, rich, hipster, suits, normies, uni). People write short blunt tags and upvote them.
- Evidence: launched by Pieter Levels in 2017. It was #1 on Product Hunt, top of Show HN and on the front page of Reddit. It had 100k+ users on launch day and 300k+ within a week (Inc. via search: https://www.inc.com/robbie-abed/5-ways-to-bootstrap-attention-for-your-next-startu.html). It was also featured in the Product Hunt Daily Digest (https://www.producthunt.com/newsletter/360-explore-your-city-on-hoodmaps). Not opened, from search snippet. The New York tag list shows the top tag at 721 upvotes (fetched 2026-11-10).
- Style (colour scheme from prior knowledge, not seen in the fetch):
  - The basemap is muted and light. Neighbourhoods are filled with semi-transparent colour zones, one flat colour per category, so you read the city at a glance without clicking.
  - Labels are short, user-written text tags on the map itself, ranked by upvotes. The tone is funny and opinionated, and people share it because it is witty.
  - Interaction is almost nothing: pick a city, look, then optionally paint or tag. A fair warning: many tags are crude or insulting toward groups of people, so moderation is the lesson here.

## 3. Laptop Friendly (laptopfriendly.co), Valencia page
- URL: https://laptopfriendly.co/valencia (opened)
- What it is: a community directory of laptop-friendly cafes and work spots by city. Valencia already has 56 places, and the site runs city "ambassadors" and a Discord.
- Evidence: weak. No Product Hunt or HN numbers turned up in search. It is included because it is the direct Valencia comparison and its filter set is the most complete one found. Testimonials and a Discord link show a community base.
- Style:
  - On the city page the list comes first: a grid of photo cards. Each card shows the photo, a % score, the name, opening hours ("Open 24 hours" / "Closed") and the address. A "Suggest a place" tile closes the list. No map shows on the city page text. The homepage uses a static map image as its teaser.
  - Filters are chips grouped into Productivity (Wi-Fi, Sockets, Long stays, Tables, Quiet, Calls), Community (Work vibe, Groups), Service (Coffee, Food, Veggie, Alcohol, Cards) and Space (Light, Outdoor, A/C, Pets ...).
  - Wi-Fi, sockets and noise appear only as filters, not as data on the card. That is a gap a new product could fill: show them on the card.

## 4. Workfrom
- URL: https://workfrom.co. Not opened. Product Hunt page opened: https://www.producthunt.com/posts/workfrom
- What it is: one of the first crowdsourced maps of coffee shops for remote workers, with Wi-Fi speed, outlets, noise, seating type and member photos. It also ran meetups and "cowork in public" events.
- Evidence: the first Product Hunt launch (4 May 2014) was #1 of the day and #1 of the week (badges on the PH page, read 2026-11-10). It claimed 1,200+ cities (2016, from search snippet: https://www.geekwire.com/2014/workfrom/ and https://dailycoffeenews.com/2015/08/14/workfrom-helps-free-range-workers-find-table-space-but-is-it-good-for-business). Its current status is unclear.
- Style (from search snippets, not opened):
  - The map and the list sit side by side. Each place card leads with the work facts (Wi-Fi speed, outlets, noise) rather than food.
  - Photos are submitted by members, and any user can add a place.
  - The community layer (meetups, member discounts at cafes) sits next to the map, not inside it.

## 5. Open MapLibre stack / Awesome MapLibre (the "built in the open" reference)
- URL: https://github.com/maplibre/awesome-maplibre. Not opened, from search snippet (index: https://awesome.ecosyste.ms/projects/github.com%2Fmaplibre%2Fawesome-maplibre)
- What it is: the community list of maps and tools built on MapLibre, the open-source map renderer. Small nomad maps also live here, such as NomadPlaceMap and Nomadable ("open downloadable place data, open-source code").
- Evidence: awesome-maplibre is listed at about 1,580 GitHub stars and MapLibre Native at about 2,649 (index counts, may be stale). Small HN/PH cafe maps get little traction: awifi.place's Show HN got 2 points (https://hn.svelte.dev/item/43207586, opened), and SpotA.cafe got 5 upvotes on PH (hunted.space, from search snippet). Developers trust the open stack, while one-off cafe maps rarely spread.
- Style (general knowledge of this genre):
  - Vector tiles with a quiet grey or dark "positron / dark matter" style basemap. Small round or dot markers in one accent colour, clustered when zoomed out.
  - "Open data" sells it in this audience: a download link (GeoJSON), a GitHub repo, an edit/suggest link.
  - Mobile: a full-screen map with a bottom sheet that slides up for the list or a place card.

## What they have in common
- The data matters more than the map. The best-liked products (Nomads.com, Hoodmaps) win on opinionated, scored or tagged data. The map is one view of it.
- A quiet basemap with one strong layer on top: either flat colour zones (Hoodmaps) or a few accent markers. No busy Google-style POIs.
- Work facts as icons or chips: Wi-Fi, sockets, quiet, calls OK, long stays OK, hours. Users want these on the card, not hidden in a filter.
- Chip filters grouped by intent (Productivity / Community / Space), with emoji or simple icons as labels.
- Photo cards in a grid or list, with one score (a % or 1-5 bars), the name, "open now" and the address. A switch between list and map.
- A visible human layer: counts ("49k members", "X people going"), avatar stacks, upvotes on tags, "suggest a place". The crowd is the proof.
- A bit of personality in the copy (Hoodmaps' blunt tags, Nomads.com's emoji), but moderated.
- Openness earns trust with developers: open data download, GitHub, MapLibre / OSM tiles.

## Three prototype directions that follow from this
1. **"Nomad List grid": cards first, map second.** A photo-card grid of Valencia work spots and talk venues with score bars (Wi-Fi, quiet, sockets) and grouped chip filters, plus a Grid / Map toggle.
   It feels like a ranked directory. Best when the content is mostly comparing places.
2. **"Hoodmaps zones": opinion on the map.** A muted light basemap with Valencia barrios painted in flat category colours ("laptop cafes", "startup offices", "evening talks") and short upvotable tags on the map.
   Built to be shared as a screenshot. Needs a moderation rule from day one.
3. **"Open MapLibre map with a bottom sheet": map first and open.** A full-screen dark or grey vector map with small clustered accent dots. On mobile, a bottom sheet holds the list and the place card with Wi-Fi/socket/noise icons.
   It also offers a GeoJSON download and a GitHub "suggest a place" link, for the developer crowd.

## What was built from this (coordinator note, 2026-11-10)
The three prototypes in `mocks/` were briefed while this research was still running, so they follow the common traits rather than the three directions above one to one:

| Prototype | Follows | Borrowed traits |
|---|---|---|
| A · Nomad cards (`proto-a-nomad`) | direction 1 | score-led cards, emoji chips, list / map switch, dark |
| B · Open-data table (`proto-b-terminal`) | the "openness earns trust" trait | a ✓ ✗ ? matrix, citations for every claim, monospace, quiet grey basemap |
| C · Map-first atlas (`proto-c-atlas`) | direction 3 | full-screen map, score badges, bottom sheet. Leaflet with OSM raster tiles instead of MapLibre, because the shared screenshot tool blanks WebGL maps |

Not built: direction 2 (Hoodmaps colour zones). It needs barrio polygons and an opinion per barrio; it is a real option for a later round.
Honest limit of this file: two of the five references were not opened, and style notes for Hoodmaps and the MapLibre genre rest on prior knowledge, as marked above. Nobody looked at a rendered screenshot of any reference.
