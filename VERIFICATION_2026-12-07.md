# Verification of the three reasons, read 2026-12-07

Question (Jade, 2026-12-07): does each listed place allow talk because it (1) states a policy, (2) has a terrace, (3) has a café?

**52 places checked. Passed: policy 4, terrace 14, café 3. Belongs on the map: yes 17, no 21, unverified 14.**

How: every own site read as raw text (`scripts/site_snippets.py talk`, new mode), thin pages read in headless Chrome (`cdp_shot.mjs eval`), two research agents proposed yes/no with exact quotes, then every quote was searched for again on its page by `working files/research/verify_2026-12-07/confirm.py` (all found except one quote that carried a page separator; that one was re-read by hand and holds; see `confirm_agent_*.tsv`) and the disagreements with the old data were re-read by this window with `scripts/spotcheck.py`. A Google review is not enough: Google Maps showed a consent wall, so review-only claims are marked unverified. 'not found' = the own pages were read and say nothing. A site that refused three times is unverified.

Rules used: *policy* = a stated rule that quiet calls or talk at the desks are allowed (call booths alone are not); *terrace* = a terrace, patio, rooftop or garden members can use (a park nearby is not); *café* = a café inside or run by the space (a free coffee machine or kitchen is 'no').

| # | Place | Policy | Terrace | Café | Evidence for each yes (quote · page) | Read | Belongs on the map | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | Vortex Centro | yes | yes | not found | **policy**: "En zonas de trabajo compartidas pueden atenderse llamadas puntuales y cortas en tono de voz de biblioteca" · https://vortexcoworking.es/preguntas-frecuentes/<br>**terrace**: "la terracita al sol con efecto hipnotizante" · https://vortexcoworking.es/coworking-valencia-centro/ | 2026-12-07 | **yes** | talk rule on the shared FAQ of both Vortex sites; long calls go to booths |
| 2 | Vortex Ciencias | yes | yes | not found | **policy**: "En zonas de trabajo compartidas pueden atenderse llamadas puntuales y cortas en tono de voz de biblioteca" · https://vortexcoworking.es/preguntas-frecuentes/<br>**terrace**: "el fabuloso patio donde hacer la fotosíntesis del día" · https://vortexcoworking.es/vortex-ciencias/ | 2026-12-07 | **yes** | talk rule on the shared FAQ of both Vortex sites; the nearby Jardín de Ayora park is not counted |
| 3 | Wayco Cabanyal | not found | yes | yes | **terrace**: "Cafetería propia con terraza en ático, Café de CO" · https://wayco.es/coworking-en-valencia/cabanyal/<br>**cafe**: "Cafetería propia con terraza en ático, Café de CO" · https://wayco.es/coworking-en-valencia/cabanyal/ | 2026-12-07 | **yes** | No talk rule found; only video-call booths. Terrace pass 10,50 EUR. |
| 4 | Wayco Ruzafa | not found | yes | yes | **terrace**: "Soleado patio interior" · https://wayco.es/coworking-en-valencia/ruzafa/<br>**cafe**: "Cafetería propia, Café de CO" · https://wayco.es/coworking-en-valencia/ruzafa/ | 2026-12-07 | **yes** | 'espacios tranquilos' mentioned, no rule on talking. |
| 5 | Coworking Patraix | not found | not found | yes | **cafe**: "Cafetería del coworking anexa" · https://coworkingpatraix.com/servicios/ | 2026-12-07 | **yes** | terrace only in a Google review; not re-opened (Google consent wall) |
| 6 | Garage Coworking (Club House) | no | yes | no | **terrace**: "En la azotea de Offices hay una terraza de más de 120 m² con vistas al Barrio del Carmen" · https://coworking-valencia.com/ | 2026-12-07 | **yes** | talk rule is 'no': calls go to booths or the chill-out zone |
| 7 | Aticco Colón | not found | yes | no | **terrace**: "Nuestro coworking en Valencia Centro cuenta con una espectacular terraza con vistas a la ciudad" · https://aticco.com/aticco-colon/ | 2026-12-07 | **yes** | Call booths only. |
| 8 | FIZZ HUB | not found | yes | no | **terrace**: "Patio o terraza exterior" · https://fizzhub.es/ | 2026-12-07 | **yes** | Terrace has tables 'para reuniones o cafés'. Kitchen with cafetera only. |
| 9 | 1Punto6 Coworking | not found | yes | no | **terrace**: "coffee corner, patio privado y recepción" · https://1punto6.com/ | 2026-12-07 | **yes** | Private offices business centre; 'patio privado' listed as included service. |
| 10 | Coworking Valencia en Primado Reig / Mundo Sostenible | not found | yes | no | **terrace**: "Terraza 35m2 con mesa y sofás" · http://www.mundosostenible.es/espacio.php?s=coworking | 2026-12-07 | **yes** | page gives the address Avinguda del Primat Reig, 118 (checked) |
| 11 | Vital Coworking | not found | yes | no | **terrace**: "Zona de descanso, con terraza" · https://vitalcoworking.com/ | 2026-12-07 | **yes** | a space for health professionals |
| 12 | Vivarium Coliving & Coworking | not found | yes | not found | **terrace**: "while taking a little sun on one of the terraces" · https://www.vivariumcoliving.com/ | 2026-12-07 | **yes** | a coliving; whether outsiders can work there was not checked |
| 13 | Coworking Valencia (Maestro Gozalbo) | not found | yes | not found | **terrace**: "Dos patios interiores le confieren amplitud y calidez." · https://coworkingvalencia.com/coworkingespacios-y-servicios/ | 2026-12-07 | **yes** | operating unknown (newest Google review 2025-07); the patios may be light wells |
| 14 | Centro Coworking Valencia (Gran Vía) | not found | yes | not found | **terrace**: "Patio Un rincón al aire libre para una pausa o un café." · https://centrocoworking.com/centros/cirilo-amoros | 2026-12-07 | **yes** | patio at the Cirilo Amorós centre; offices and meeting rooms, no open desks |
| 15 | Edom Coworking | not found | yes | not found | **terrace**: "Bar & outdoor terrace" · https://www.edomcoworking.es/ | 2026-12-07 | **yes** | also lists a 'Bar'; not called a café, so café left not found |
| 16 | Llum Coworking | yes | not found | not found | **policy**: "Lo único que pedimos es mantener un tono de voz normal, no muy alto y no hablar caminando por los pasillos." · https://llumcoworking.com/puestos-fijos-coworking-valencia/ | 2026-12-07 | **yes** | FAQ explicitly allows phone talk in open space at normal voice; booth also exists; free coffee only. |
| 17 | Mosaico Coworking | yes | not found | not found | **policy**: "Sí, las llamadas de teléfono forman parte del día a día de los coworkers" · https://www.mosaicovalencia.com/ | 2026-12-07 | **yes** | FAQ: calls normal, two meeting rooms if planned; no terrace/cafe. |
| 18 | Wayco Abastos | not found | not found | unclear | **cafe**: "Abastos page: "autoservicio de café ilimitado en su singular zona de relax"; Wayco café page: "PASE CAFETERÍA 10,50 € … café ilimitado en Wayco Abastos"" · https://wayco.es/coworking-en-valencia/abastos/ + https://wayco.es/cafeterias-coworking-valencia/ | 2026-12-07 | **unverified** | own pages disagree on the café (self-service coffee vs a café pass); also a 'rincón para la conversación' |
| 19 | Cowork Monteolivete | not found | not found | not found |  | 2026-12-07 | **unverified** | no website |
| 20 | TALLAT Workspace | not found | not found | not found |  | 2026-12-07 | **unverified** | own page /workspace is 404 three times; café only in a Google review |
| 21 | Nomadom Cospaces - Paseo de Ruzafa | not found | not found | no |  | 2026-12-07 | **unverified** | terrace only in a Google review (2025); Google Maps refused (consent wall), own site says nothing |
| 22 | L'Esbarzer de la Saïdia | not found | not found | not found |  | 2026-12-07 | **unverified** | Instagram only, not readable without login |
| 23 | MERKATO Hub | not found | not found | not found |  | 2026-12-07 | **unverified** | a 70 m² room called 'Cafetería' with specialty coffee; a sale is not stated |
| 24 | Regus Plaza del Ayuntamiento | not found | not found | not found |  | 2026-12-07 | **unverified** | page empty even in Chrome (three tries) |
| 25 | Success Coworking | not found | not found | not found |  | 2026-12-07 | **unverified** | domain is an unconnected Wix site (three tries) |
| 26 | COWORKING MALVARROSA | not found | not found | not found |  | 2026-12-07 | **unverified** | no website |
| 27 | Coworking Río Turia | not found | not found | not found |  | 2026-12-07 | **unverified** | no website |
| 28 | Coworking Valencia Nord | not found | not found | not found |  | 2026-12-07 | **unverified** | no website |
| 29 | Espacio Bica Ruzafa Coworking | not found | not found | not found |  | 2026-12-07 | **unverified** | domain does not resolve (three tries) |
| 30 | Regus Valencia (Corts Valencianes) | not found | not found | not found |  | 2026-12-07 | **unverified** | blocked by a bot wall (three tries) |
| 31 | Cowork Inside | not found | not found | not found |  | 2026-12-07 | **unverified** | a stated conversation corner, not a rule for the desks: does a talk corner count? |
| 32 | Be Jumping Coworking | not found | not found | no |  | 2026-12-07 | **no** | 'Zona Chill Cafe' is a gallery label (chill area); park is a view, not a terrace. |
| 33 | Cowork Up! Benicalap | not found | not found | not found |  | 2026-12-07 | **no** | own site lists only Ruzafa and Puerta del Mar |
| 34 | Coworking Baleares | not found | not found | not found |  | 2026-12-07 | **no** | Single-page site read by Chrome: desks, prices only. |
| 35 | Inizia Centro de Negocios y Coworking | not found | not found | no |  | 2026-12-07 | **no** | 'área de cafetería y descanso' for informal meetings is an area, no sale stated. |
| 36 | Simple Work Coworking | not found | not found | no |  | 2026-12-07 | **no** | 'espacio compartido tranquilo, pensado para concentrarse' is vibe, not a rule. |
| 37 | La Red | not found | not found | not found |  | 2026-12-07 | **no** | Invitation-only artist studio (Torrefiel); no talk/terrace/cafe wording; 'Quiet desks' is not a policy. |
| 38 | Time Flies - Coworking | not found | not found | not found |  | 2026-12-07 | **no** | an English academy for children, not a co-working |
| 39 | Cowork Ruzafa | not found | not found | not found |  | 2026-12-07 | **no** | Only 'Cocina & Café' kitchen amenity; meeting rooms for calls; no terrace/policy. |
| 40 | Cowork Up Ruzafa | not found | not found | not found |  | 2026-12-07 | **no** | Phone booths, specialty coffee machine and kitchen only; no terrace; no talk policy. |
| 41 | Cowork Up! Puerta del Mar | not found | not found | not found |  | 2026-12-07 | **no** | Phone booths, coffee and kitchen only; no terrace/cafe/policy. |
| 42 | Coworking Tamborí | not found | not found | not found |  | 2026-12-07 | **no** | Fetch reset, read via Chrome; nothing on terrace/cafe/talk. |
| 43 | Espai Groc Coworking | not found | not found | not found |  | 2026-12-07 | **no** | Free specialty coffee machine only. |
| 44 | ExpresHub Coworking | not found | not found | not found |  | 2026-12-07 | **no** | Soundproof call booths, free tea/coffee, kitchen; no policy/terrace/cafe. |
| 45 | INNgenio Coworking | not found | not found | not found |  | 2026-12-07 | **no** | Free coffee/kitchen; private offices for silence; no policy/terrace/cafe. |
| 46 | Multiprecio Coworking | not found | not found | not found |  | 2026-12-07 | **no** | Free specialty coffee included, not a café; no terrace/policy. |
| 47 | NIU's Office Maritim Coworking | not found | not found | not found |  | 2026-12-07 | **no** | Quiet desks, one phone booth; no policy/terrace/cafe. |
| 48 | Red Coworking Valencia | not found | not found | not found |  | 2026-12-07 | **no** | Quiet study zones and kitchen with coffee maker; no terrace/cafe/talk policy. |
| 49 | UIWORK Coworking (UI Formación) | not found | not found | not found |  | 2026-12-07 | **no** | Coworking inside an English language school; page has no relevant spec. |
| 50 | Young Workspaces Cabanyal | not found | not found | not found |  | 2026-12-07 | **no** | Quiet environment, phone booth, coffee station, kitchen; Italo Disco cafe and patio snippets are The Hague/Amsterdam, not Cabanyal. |
| 51 | The Workshop. Coworking Campanar | not found | not found | not found |  | 2026-12-07 | **no** | Coffee machine/microwave rest area only. |
| 52 | Memento Coworking & Studios | not found | not found | not found |  | 2026-12-07 | **no** | not operating (earlier check) |

Raw page text: `working files/research/verify_2026-12-07/raw/`. Agent rows with every quote (also for 'no'): `agent_A.json`, `agent_B.json`. Map data built from this: `VERIFIED.json`.
