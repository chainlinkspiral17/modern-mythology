# Vol 9 · Por Puesto — the visual novel

Started 2026-12-23. Andy: "go ahead and look at the latest rough drafts of
scumm and por puesto on the drive and begin building out the basic text
version of their visual novels leaving room for all the features and
improvements we currently have." Then: "por puesto is modern south american
magickal realism."

Status: **VN text draft 2** — every word in a scene, the speech the speakers'
(1,282 `say` lines, 93 nameplates; staging as SCUMM's, see `lore/_VOL8_SCUMM.md`
§ Draft 2, calls in `lore/manuscripts/vol9_por_puesto/staging/`). Named
first-person narrators speak as themselves (Chupa, Mark, Stuttgart where the
text names them); Maribel's father is "The Professor" throughout; 74 pages with
quotes stay prose. Nothing here is done; the next targets are at the bottom.

## The source (CANON = THE TEXT)

Drive folder **Por Puesto (Modern Mythology Vol. IX)**. The latest draft is the
two-part **expanded draft** (Dec 19); the folder's "clean copy (76k words)",
"working draft with notes" and "outline options" are the earlier version and
its planning.

| Part | Drive doc | Repo copy | Words |
|---|---|---|---|
| Prologue to Stopover 3 (ch 1–32) | `1XF22y0ucZ8ciAzeKluNi0Tl-hZZHUFZKmn4MlEzvZbc` | `lore/manuscripts/vol9_por_puesto/part1_prologue_to_stopover3.md` | 80,396 |
| Stopover 4 to the Terminus (ch 33–70) | `1MCrskLZ29dTDe-bOrUsuavXbgtzsrXHguKac6jugPss` | `…/part2_stopover4_to_terminus.md` | 113,206 |

Read through the Docs HTML export by `godot/tools/manuscript_ingest.py`
(italics and numbered lists kept — the set lists, HOW TO BE IN RUTA 99), and
matched word for word against the plain-text export.

The book's eight stretches: **Prologue: Seat Paid** (ch 1–2) · **Stopover 1:
Payday** (3–12) · **Stopover 2: Overpass** (13–22) · **Stopover 3: Market**
(23–32) · **Stopover 4: Fever** (33–42) · **Stopover 5: Nesting Dolls**
(43–52) · **Stopover 6: Carne Calle Valle** (53–62) · **Terminus: Next Payday**
(63–70). Each is a part card in the game.

## How the text became scenes (`godot/tools/manuscript_vn.py`)

    python3 godot/tools/manuscript_vn.py lore/manuscripts/vol9_por_puesto [--dry-run|--check]

Same rules as SCUMM (`lore/_VOL8_SCUMM.md`): 70 chapters → **228 scenes** (the
numbered movements "1." "2." … are scenes with their numeral on the card; the
`* * *` breaks are short cards, or a new scene after 40 lines), in index.json
`"9"`, flowing on from vol 8. Prose → `narrate` pages; the lyrics, letters,
set lists, ledgers and the comic's PAGE ONE … BACK COVER keep their own line
breaks and bold headers. 153 lines are `say` where the text names the
speaker (Miriam, Torso, Timtam, Stuttgart, Yaya, "her father", the nurse …);
**992 narrate pages still hold dialogue**. `--check`: 193,475 words, the only
ones not in a node are 339 words of bare speech tags. One placeholder `bg` per
chapter (`assets/backgrounds/vol9_ch<N>_<slug>.jpg`, to be made).

## The look (Andy, 2026-12-23)

"Modern south american magickal realism." Modern — the no-retro rule holds
for this volume. Draft 1 has the `caliente` skin (SkinDB): a coffee-dark box,
a marigold rule running into bougainvillea pink, cream Literata type, marigold
Cinzel plates.

**Then (2026-12-23):** "there is south american dreamlink magical realism art
inspired by venezuela on the drive, which should be looked at for inspiration.
weird, magickal, 1960s inspired visuals." On the Drive, the `por puesto` folder
(2024, `1LcWAcOb7IDUjNmhgp4V90QhWbrbjpXFj`) holds ~45 Runway Gen-2 clips
("chainlinkspiral_por_…", "…_an_a…"); no stills were found beside them (ask Andy
if there is a folder of them). What they share: the colour of 1960s film —
Kodachrome warmth, ochre-and-saffron skies, teal-green shadow, soft grain, a
little fade; hillside barrios of painted houses stacked up a green mountain, a
bell tower in the haze; a young woman with a 1960s bouffant reading among
stacked books and comics against a peeling teal wall; a crowd in yellow and
green with bird-beaked carnival masks. Weird and magickal, played straight. The
`porpuesto` style in the roster says it in words: 1960s-inspired colour and
light at full modern resolution, never a damaged-film filter (the story itself
stays modern).

**Then, the first pictures (2026-12-23):** "por puesto doesn't look modern
enough, nor dreamlike, magickal enough. it looks like a hazy pleasant 1950s
dream of south america, this is more a half-awake fever dream nightmare, with
some pretty in it." The `porpuesto` style's first wording (Kodachrome warmth,
soft grain, hazy mountain air, sun-faded pastel) painted exactly that pleasant
haze. Draft 2 of the style: today's city (overpasses, LED and neon, sodium and
fluorescent light, cables, phones) as a half-awake fever dream leaning to
nightmare — wrong, over-rich light (sick green, arterial red, bruise violet, one
tender patch of gold), shadows that lean wrong, slipping scale, humid glistening
air — with something lovely caught in it; the 1960s only in the strength of the
colour, never as haze, grain or nostalgia.

**And the palette and the motifs (same evening):** "it's grungy and colorful and
not as overwhelmingly yellow, it's greens and oranges and pinks and purples" —
"tropical birds and frogs for color reference" — "creepy jungle masks and
statues mixed with religious iconography." Draft 3 of the style: stained,
peeling, rained-on surfaces in jungle greens, oranges, hot pinks and purples (a
poison-dart frog's, a macaw's, a toucan's, a tanager's colours — as colour only,
no birds or frogs unless the text names them), wet black shadow, never a yellow
or amber cast; creepy jungle masks and carved statues among saints, virgins,
sacred hearts, ex-votos, candles and shrines, wherever a place would hold them.
And "the streets are mazelike, unreal, las ramblas on drugs": a street, market
or stair is a maze — a promenade bending back on itself, stalls and awnings
crowding in, alleys and steps that should not connect. And "hazy and smoky and
full of life in motion and interrupted": the haze is smoke in the air (grills,
exhaust, incense, candle soot), not a soft filter on the picture; the pictures
take subject `crowd` (vn.json `picture_subject`): anonymous passers-by blurred by
their own motion, faceless, never in focus or looking out, caught mid-act and cut
off — none of them one of the story's people, who are drawn as portraits.

**The vehicles (same evening):** "the van keeps being rendered with the front driver
dashboard out the left. weird." `lore/manuscripts/vol9_por_puesto/pictures.json` now
gives every vehicle interior (Don Ezequiel's van, the van, the footballer van, La
Tia, the city bus, the black car) its camera and layout: from the back looking
forward, left-hand drive, the dashboard across the front under the windshield, never
on a side wall — and the text's own furnishings (the three saints, the taped red
vinyl, the bottle-cap rosary, EL QUE PAGA MANDA, the drum kit where the seventh row
was).

**The first full batch (read 2026-12-23):** the vans came out right (dashboard across
the front, wheel on the left, the saints, EL QUE PAGA MANDA); the look landed (wet,
colourful, saints and candles, smoky streets with blurred passers-by). Two faults,
fixed in the prompts: the posters were in English (the city writes in Spanish now:
vn.json `picture_language`, the entries' `words_language`), and nearly every picture
carried the model's stock "A BRIGHTER TOMORROW" poster (named and refused, the one
phrase). The van's route board carries La Colectora's stops.

**The Virgins (same night):** "there's probably about 50 percent too many virgens in
the Por Puesto shots, one is basically every scene. Perhaps if more of the Virgens
looked like Aria, or did so as the narrative progressed, that'd be more
interesting." The style asks for a Virgin only now and then (most pictures none,
never more than one); vn.json `picture_progression` turns the Virgins toward Aria
as the book goes on, by the chapter where a picture is first seen: from ch 21 a
curl of blue at the temple and a yellow thread at the hem; from ch 41 blue curls,
round purple-rimmed glasses, a cloak gone slicker-yellow; from ch 56 she IS that
young woman (the open yellow rain slicker for a cloak, face a little turned away)
— the girl in the yellow coat with blue hair who stands in SCUMM's chapel window.
Pictures by step: 57 / 41 / 33 / 30.

**Errata (2026-12-23, "fix contradictions"):** `lore/manuscripts/vol9_por_puesto/errata.json`
— her mother's darkroom has one calendar, the bakery's waterfall, above the enlarger (ch 11,
19). Round 2 (2026-12-24), 15 more: Miriam's mirrors as ch 66 names them (ch 31), her
kitchen window on the yard (ch 66) and the professor's on the courtyard (ch 28), the kettle
brick-red (ch 17), TropiArepa one flat roof with the pineapple on its water tank and the
shutter's pineapple new (ch 6, 29, 46, 50), the long climb up to Poblano (ch 66), the trunk
rising from the low stump to the deck (ch 14, 40), the new road rising toward the mountain
(ch 55), the Ojo hotel's sea through its far windows (ch 60). Left: the avenue's two
names, Ofelia's stall and cart (one business), the ch 69 ride (seen from the high road);
flagged for Andy: in ch 66 Miriam walks forty-one steps to the corner before the
laundromat "two doors down".

## Music, draft 1 — the spots (2026-12-25)

Thirty tracks for the book (resources/music/placeholder_tracks.json, the catalog's vol 9 entries,
the score bible's vol9.json): eight beds that follow the city (the stand and the vans, the market,
the grove and the Mother's Tree, the road and the tunnel, carnival, Poblano and the professor's
house, La Costilla, Miriam's house), five places, three themes (Torso, the Seventh Fare, the Cantora),
La Colectora's route, the East Wind, the Bird Seller's whistle, and RUTA 99's eleven songs from the
five set lists (ch 7, 15, 24, 50, 65), with their words where the text gives them. No audio yet: the
AUDIO DIRECTOR makes the temp takes from the briefs and the score. Knot for Andy: in ch 65 Timtam
says "I only ever had five songs"; the set lists name eleven.

## Draft 4 — the personality pass and the map (2026-12-24)

As SCUMM's (`lore/_VOL8_SCUMM.md`, drafts 4–5), in Andy's register for this book.
Four readers (on `lore/manuscripts/PERSONALITY_BRIEF_PP.md`) wrote each of the 132
non-vehicle places its own direction from the chapters it appears in: the
history you can see (colonial stone, 1960s concrete, the broken highway, the new
road cutting through), life in motion and interrupted, the text's own magic
painted plainly plus one wrongness of their own each, never repeated, the fever
deepening in four bands (ch 1–20 teeming and strange at the edges; 21–39 the
road works and the beauty curdling; 40–55 the road eating the city; 56–70 the
carnival, the stump, the mountain and the sea). They add no Virgins (the
progression handles those). A fifth reader fixed the city's landmarks in one
map: the jungle mountain east with the sea beyond it, Poblano on the western
slope looking east, the cathedral at the head of Avenida Sin Nombre, the market
on the valley floor with La Hondonada sunk below it, La Costilla's broken end
over the avenue beside the grove's hill; the streets stay a maze. All in
`lore/manuscripts/vol9_por_puesto/pictures.json`; all 161 prompts refreshed.
The readers' open questions: a place that changes later (La Costilla swept and
fenced in ch 39, the pineapple mural painted out, Miriam's mirrors uncovered in
ch 66) is painted as first met; flashback places (the old parade's hat-shop
corner, Playa de las Reinas) fight the style's "today's city" line; story people
named in a place's quotes (the Ice Boy, the twins) still lead its prompt.

## Draft 3 — the places (2026-12-23)

As SCUMM's draft 3 (`lore/_VOL8_SCUMM.md`): four readers on
`lore/manuscripts/PLACES_BRIEF.md` found 138 places and 451 arrivals (after
folding the readers' names for one place together: Don Ezequiel's van, the
house of books and its hall and kitchen, the darkroom, the laundromat on Calle
Vidrio, the Mother's Tree and its stump, the stand on Avenida Sin Nombre …), in
`lore/manuscripts/vol9_por_puesto/places.json`. Every one of the 233 scenes opens
on a named place. 161 pictures (138 places + 23 other hours) are in the Hero
Studio roster (tag `vol9 · BG · …`, style `porpuesto`), most-visited first, for
Andy to generate.

## Draft 4 targets

1. **Pictures.** Andy generates the top of the list (Don Ezequiel's van, the
   Mother's Tree grove and nest, the van, Miriam's house, the darkroom, La
   Costilla's deck, the house of books, Poblano's street …); then read each in
   the game against its passages.
2. **Weed the hours** (the darkroom has no daylight); the warm post-process
   register (Draft 2 target 6) over the pictures.
3. The rest of the Draft 2 list stands.

## Draft 2 targets

1. **Stage the dialogue** (as SCUMM's target 1): the 992 prose pages with
   speech, calls filed in `staging/ch<N>.json`. Andy's ruling (2026-12-23):
   "if a speaker is speaking, give it over to a character, take out the he
   saids and such" — see `lore/_VOL8_SCUMM.md` § Draft 2, target 1.
2. **Who narrates.** The book speaks in a choral "we" (the tellers at the
   stand on Avenida Sin Nombre), in first-person "I" sections, and through Gris
   in the grove. Draft 1 reads all of it as `_narrator_vol9`; a narrator voice
   per teller is Andy's call (vn.json `"narrators"` takes a chapter's "I").
3. **Documents as pages.** HOW TO BE IN RUTA 99, the set lists, the letters on
   the hall table, the delivery logs, the routing on the back of a ministry
   flyer, the comic RUTA 99 #1 (ten pages and a back cover): inserts or CGs,
   not narration boxes.
4. **Songs.** RUTA 99's songs are in the text (Fourteen Days, Arepa Moon, Six
   Seats, The Kid on the Bumper, Who Paid for the Road …): music direction and
   cue sheets; any temp track is Andy's to make.
5. **Places.** One background per location: the van stand under the almond
   trees, Don Ezequiel's van and the other vans, Poblano, La Costilla, La
   Hondonada, Barrio Espejo, the Mother's Tree grove, the cemetery of
   elevators, the market behind the tomato women, San Ramón's church hall, the
   bar with no name at Los Caños, the hotel on the mountain, Terminal Cielo.
   The list goes to Andy to generate.
6. **The look in the frame.** A warm, modern post-process register for vol 9
   (TripSync has none yet); [mood:] / [shot:] / [air:] / [sfx:] cues; the LOOK;
   portraits.

## Lessons

See `lore/_VOL8_SCUMM.md` § Lessons — the same converter, the same rules.
