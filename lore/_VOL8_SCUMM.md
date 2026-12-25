# Vol 8 · SCUMM — the visual novel

Started 2026-12-23. Andy: "go ahead and look at the latest rough drafts of
scumm and por puesto on the drive and begin building out the basic text
version of their visual novels leaving room for all the features and
improvements we currently have." Then: "scumm's visual novel look is 256 color
lucasarts/sierra graphic adventure video game from the 1990s."

Status: **VN text draft 2** — every word of the manuscript is in a scene, and
the speech is the speakers' (2,112 `say` lines, 70 nameplates). Nothing here is
done; the next drafts' targets are at the bottom.

## The source (CANON = THE TEXT)

The manuscript is Andy's four-part draft on the Drive, folder **SCUMM**
(the copies in its **Drafts** subfolder are the older Dec 19, 5:24 PM snapshot):

| Part | Drive doc | Repo copy | Words |
|---|---|---|---|
| I · Small Wood (ch 1–11) | `1Uvh6o-3-tRbgTngOFWQxLLHinurY5aUxZVGaeBv09oU` | `lore/manuscripts/vol8_scumm/part1_small_wood.md` | 52,614 |
| II · Ravensway (ch 12–20) | `1oBW8yu2LQzcY9lYzlTwXHtjUDQh9claewJlXV4liOpg` | `…/part2_ravensway.md` | 49,431 |
| III · Htown (ch 21–29) | `1aEGL8dnOdXcLKdTduzYLGT3bARmI1_gVGi4PZsgLeBY` | `…/part3_htown.md` | 41,821 |
| IV · Arcadeum (ch 30–39) | `1aP5j0ozU0lWVRLNkJUx6QWrC8mpz6qYg_eqnoxtPp8A` | `…/part4_arcadeum.md` | 50,954 |

"SCUMM: the whole story" (`1uaej2R7efoIuAJFvlvQlSgYbJ1J6Wb7rc08q726wC4g`) is a
PLAN, not the text — the timeline of worlds, the players, the per-part tone,
the 39 stories and who tells each. It is useful for direction (tone per part,
"told by") but where it and the manuscript disagree the manuscript wins (e.g.
the plan has Ines Rocha in Ravensway in 2019; the text has the stick come to
her in the winter of 2027).

The repo copies were read through the Docs **HTML** export (the plain-text
export drops the italics: the coil's whispered log, the signs, the remembered
voices) by `godot/tools/manuscript_ingest.py`, and match the Drive's words
exactly (checked word for word against the plain-text export). When Andy
revises a part on the Drive: export it again, ingest it over the repo copy,
and re-run the converter (below) — scenes nobody has touched are rebuilt;
edited ones are left alone and named.

## How the text became scenes (`godot/tools/manuscript_vn.py`)

    python3 godot/tools/manuscript_vn.py lore/manuscripts/vol8_scumm [--dry-run|--check]

- `# Part` → a part card; `## Chapter` → a chapter card; a bold section line
  ("The first winter", "THE DUMPSTER") or a `###` heading → a new scene with
  its card; the author's `* * *` → a short card, or a new scene once the
  current one has 40 lines. 39 chapters → **88 scenes**, chained by `jump`, in
  index.json `"8"` in reading order; the book flows on from vol 7 (Tem's
  submission at 0:01 → vol 8, per the master timeline) and on into vol 9.
- Prose → `narrate` pages at sentence boundaries (page_split's rule, ~230
  visible characters a page; abbreviations like "Mrs." never end a page).
  Italics are `[i]…[/i]`, bold `[b]…[/b]`, a lineated block keeps its breaks.
- Dialogue → `say` **only where the text names the speaker** ("“It’s not
  much,” Doll said." → Doll: "It’s not much."). The bare tag becomes the
  nameplate; nothing else is ever dropped. A descriptor the text uses as the
  name ("said the sculptor", "said his grandmother", Htown's "the man") is the
  nameplate as written — the voice map's `scene_aliases` can cast it later. 12
  lines carry `"speaker_guess"` (a "he said" inside a man-and-woman exchange;
  an untagged line in a two-person back-and-forth) for the next pass to check.
- Everything else with speech in it stays prose, quotes and all: **1,426
  narrate pages still hold dialogue** (434 lines are `say`). That is the
  honest draft-1 cut — a wrong nameplate is worse than a quoted line.
- **Chapter 1 is staged** as the pilot: its 20 unnamed lines ("“I don’t need
  much.”", "“How long,” he said.") have their speakers filed in vn.json
  `"speakers"`, so the Room Above the Diner reads Doll / Dickens / June
  throughout. Its 17 mixed paragraphs (speech woven with narration) stay
  prose until Andy rules on them (draft 2, target 1).
- `--check` proves coverage: 194,745 manuscript words, the only ones not in a
  node are the 891 words of bare speech tags.
- One placeholder `bg` per chapter, each naming a picture still to be made
  (`assets/backgrounds/vol8_ch<N>_<slug>.jpg` — vn_story_audit lists them as
  missing assets, not a gate). **Not the vol 2 SCUMM chapter's VGA pictures**
  (`vol2_scumm_*_vga.jpg`): draft 1 first put chapter 1 on vol 2's Missing
  Link, and Andy: "no, don't use that, I don't think I liked that, for scumm."
  Vol 8's pictures are new.
- The cast tables (display names, genders for the pronoun rule, chapter
  descriptors) and the staging calls live in
  `lore/manuscripts/vol8_scumm/vn.json`, not in the scenes, so they survive a
  re-ingest.

## Draft 2 — the speech to the speakers (2026-12-23)

Andy: "if a speaker is speaking, give it over to a character, talk out the he
saids and such." Every paragraph with speech in it (1,707 in this book) was read
in context by a staging pass (four readers, one per part, on the brief in
`lore/manuscripts/STAGING_BRIEF.md`) and filed in
`lore/manuscripts/vol8_scumm/staging/ch<N>.json`: the spoken words go to the
speaker as `say`; the tags are gone ("he said", "said the boy, delighted" — the
manner word becomes the `expr`); what a speaker does stays `narrate`, with the
smallest fix where a dropped tag leaves a fragment ("and laughed" → "He
laughed"). Each call was checked word for word against its paragraph; the few
that dropped more than a tag's worth of narration (a manner clause like "in his
dry, polite voice") were refused and stay prose. Quotes that aren't speech (signs,
song titles, habitual speech inside a sentence) stay prose: 30 pages.

Nameplates follow the chapter's own narration: Dickens is "Dickens" in Small
Wood and Htown's last chapters, "The Quiet Man" in Ravensway, "The Man" in
Htown until he is named; Aria is "The Kid" in the Gaunt Man's chapter and "Aria"
elsewhere; the Arcadeum's keepers are The Collector, The Analyst and The Dreamer.
Unnamed people keep the text's words (The Harbormaster, The Sculptor, Her
Father). For voices, each nameplate is a key (`scene_aliases` in the voice map
can fold "The Quiet Man" / "The Man" into Dickens's voice — Andy's call).

## The look (Andy, 2026-12-23)

"256 color lucasarts/sierra graphic adventure video game from the 1990s."
This is the deliberate exception to the project's no-retro-cosplay rule
(`_PSYCHEDELIC_DESIGN_BIBLE.md`, `_SLOWSTICK_AESTHETIC_BIBLE.md`): the text
itself makes Small Wood "a coastal town of 256 colors" with Miss Halvorsen's
chart of them running out over two hundred years. Draft 1 has:

- the `scumm` skin (SkinDB): the adventure game's text window — VGA navy box,
  light rule, VGA yellow plates in Space Mono, cyan cursor; Literata body (it
  is 195,000 words of reading);
- no pictures yet (see the backgrounds note above).

**The reference (found 2026-12-23).** Andy: "scumm also has a lot of concept art
on there … as well as videos." The Drive's `SCUMM` folder (2024,
`1AjwbNY8mnnD3snY1AV4l9VfdLXlpBS_E`) holds Andy's **SCUMM Game Design Document**
(`1DQkouKo7glmq2GnXbckCGi2J0PoAtOWypveG6wEUDO8`: "a circular journey to the
psychedelic spiral center … It should feel like a fever dream of old-school
VGA/SVGA and FMV graphic adventures of the 80s and 90s and just maybe early
aughts"), ~96 concept stills (`stills`, `1wIQYcX1y96v_cI4KFW2rqGNBUTLVB8co`,
prompt "scumm svga graphics lucasarts sierra graphic adventure …"; a few more in
`modern mythology build001`) and five Runway batches animating them (`video`,
`1C8vuvLcghiU9LqVfuSdEON0g738Qcbkx`). What they share: hand-pixelled SVGA
painting, a limited palette with ordered dithering in skies and shadow, crisp
dark outlines; deep indigo-and-violet nights lit by one warm yellow practical
(a CRT, a lamp); coral-and-teal dithered dusks; fir, fog and weathered wood; a
giant plaster crab on a green-board coast store; an attic of shelves round a
knotted stone idol — uncanny, warm, a little psychedelic. These, not the vol 2
VGA set, are the register; the `scumm` style in the roster says it in words.

## Music, draft 1 — the spots (2026-12-25)

Twenty-four tracks (resources/music/placeholder_tracks.json, the catalog's vol 8 entries, the score
bible's vol8.json): a bed per world (Tide's Coming In for Small Wood, Almost Dusk for Small Wood two
hundred years on, The Color of Strong Tea for Ravensway, Nobody Fixes Heat for Htown, A City
Breathing for the Arcadeum), nine places with their own sound (the Missing Link jukebox, the club
Sharp, the black cabinet, the chapel organ, the Whispering Coil, Houston's freeways, the tire shop's
radio, the Old Player's cabinet, the Singular's vigil songs), themes for Wagner, Esther, Dickens,
Rosa and Margit, A Beat Like a Heart for Aria (her vol 7 motif in FM), and Margit's four lullabies
with their words. Scored for an early-90s FM card and General MIDI, quirky and never clean, as the
pictures are. The real songs the text names ("Mustang Sally", "Crazy", a Manchester band, Selena on
the radio) get no tracks: the places play their own music.

## Draft 3 — the places (2026-12-23)

A picture per place, not per chapter. Four readers (one per part, on
`lore/manuscripts/PLACES_BRIEF.md`) read the book for where each passage
happens: 124 places, 480 arrivals, each place with the manuscript's own words
for it (checked word for word) and the hour the text names. The two readers'
names for one place were folded together (the sculptor's kitchen, the house on
Larkspur, the pier). They live in `lore/manuscripts/vol8_scumm/places.json`;
`manuscript_vn.py` puts the place's picture where the reader arrives (a `bg`
node; the scene's opening picture when nothing has been said in it yet; a
chapter's opening before its first named place shows that first place). The
engine's place-change transitions (dissolve / fade / flash, from the text around
it) play them. Every one of the 92 scenes now opens on a named place.

One picture per place, painted at the hour the text most often visits it;
another hour gets its own picture once the text goes there twice (137 pictures:
124 places + 13 other hours). Until an hour's picture is made, the place's own
picture stands in (GameEngine.hour_fallback). `manuscript_pictures.py` wrote
them into the Hero Studio roster (tag `vol8 · BG · …`, style `scumm`, subject
places, the manuscript's words as `canon`), most-visited first, for Andy to
generate. Claude generates nothing.

## Draft 4 — the personality pass (2026-12-23)

Andy, on the first pictures: "too clean, too normal. it's quirky and weird and
full of weird tics, the longer it is running" — "the prompter needs a
personality pass, the imagined small wood needs a boost, more detail and history
and life" — "ravensway not feeling as ominous enough. I like htown the most.
arcadeum feels too samey." Four readers (one per part, on
`lore/manuscripts/PERSONALITY_BRIEF.md`) wrote every one of the 124 places its own
art direction (104–140 words) from the chapters it appears in: history you can
see, life without people, and tics that grow with the book (Part I a handful,
Part IV riddled; none repeated), each part in its register — Small Wood boosted
(dense, eccentric, two hundred years deep; the real Oregon town plain on
purpose), Ravensway ominous, Htown as it was, every Arcadeum hall its own
material and light. They live in `lore/manuscripts/vol8_scumm/pictures.json`;
`manuscript_pictures.py` puts each into its pictures' prompts (all 137
refreshed). Texture may be invented, never plot. The readers' open questions:
places that run to ch 39 have one direction at their early dose (ch 39's decay
needs its own pictures if wanted); rooms that change over decades (the room above
the diner, Esther's room, the Varga landing) are painted in the state most
arrivals see, with a tic carrying the other; the real brands in some place names
(Whataburger, Fiesta) are written around.

## Draft 5 — one map per world (2026-12-23)

Andy: "topology of small wood and various locales aren't consistent so far."
Three readers (on `lore/manuscripts/TOPOLOGY_BRIEF.md`) read Small Wood (with the
real Oregon town kept apart, and Yachats), Ravensway and Htown for where things
are, and settled one map for each (`maps` in `lore/manuscripts/vol8_scumm/
pictures.json`): what the text fixes is binding; where it is silent they chose,
marked "(chosen)". Every place has a `where` and a `sees` from its map
(`topology`), and the prompt carries them after the direction, as the town's one
map that wins where anything above disagrees (110 places; the Arcadeum keeps no
map — its halls are not a town). Some of what the text fixes: the diner and the
pier's end a quarter mile apart at opposite ends of the waterfront, the coast
store at the south end, the chapel's round window facing the bay; Ravensway's
gate at the top of Tannery Street with the pattern shop on its right; the
Larkspur house room by room, the feeder road and Airline in order. The readers'
knots where the text disagrees with itself (the bronze gull's post, the bend's
compass, the casting-house doors, the gate chain's sixty years, Esther's window
seen from the front yard, the Fiesta shelter on the feeder road) are in their
notes in the roadmap entry, pass 847 — the author's call, nothing changed.

## Errata — the contradictions fixed (2026-12-23)

Andy, on the readers' list of places where the text disagrees with itself: "fix
contradictions." Three copy-editing readers (on `lore/manuscripts/ERRATA_BRIEF.md`:
the majority reading wins, the smallest edit, what reads as deliberate is left)
made 22 edits, in `lore/manuscripts/vol8_scumm/errata.json`; `manuscript_vn.py`
applies them as it reads the manuscript (so a re-ingest from the Drive keeps
them, and an edit Andy carries into his draft reports as already there). Among
them: the gull on the gatepost (ch 2, with ch 39); Per walks "down the
waterfront" to the breakwater (ch 3); from the hill, the chapel's weathervane and
the blue neon over the Missing Link (ch 2, 39); FERRY "back from the Partition",
its screen a gray river (ch 37); the Analyst's alcove off the stacks (ch 32);
"another strip" of tape (ch 38); Tibor walks north to the bend (ch 13); the
lamp at the near end of the casting house (ch 16, 18); Ines and Emil's lamp next
door, the Kos house empty until after the flood (ch 17, 38); the gate open a
hundred and thirty years, where the foreman dropped the chain (ch 38); Rosa's
mother facing the stove and the wall (ch 38); "the front window was lit" (ch
21); Ray on Airline (ch 22); "down the hall" (ch 25); the Whataburger overnight
(ch 27). Left, with reasons in the file: the two doors on Gull Lane (two doors),
FERRY in ch 34, the ore cars' grade, the hall phone (ch 26). The two RESERVED
timeline knots below stay as they are.

## Open knots (flag, don't fix — the author's call)

1. Dean's year: the text sends him "away to college in the fall of 1997"; the
   ratified spine has Dean b. 1978 (14 in Oct '92), which reads class of '96.
   A year apart.
2. Aria's birth year: the text has "her name’s Aria, she’s going to be born in
   May" (Arthur's chapter); the plan dates the birth 2013; the master timeline
   has Aria Dean b. ~2001 (12 in the 2013 tower portrait) and holds "the two
   Arias" RESERVED (Knot 7). Nothing changed on either side.

## Draft 2 targets

1. **Stage the dialogue.** The 1,426 prose pages with speech: give each line its
   speaker from the scene (an agent or a reader per chapter, the words kept,
   `--check` after), filing the calls in vn.json `"speakers"` (first 60
   characters of the paragraph → name) so a re-ingest keeps them, as chapter
   1's pilot does. Check the 12 `speaker_guess` lines.
   **RULED (Andy, 2026-12-23), then RE-RULED the same day.** First, asked
   whether "“That’s awful,” said the boy, delighted." should be the boy
   speaking or kept as narration: "Keep it as narration." Then: **"Oh, if a
   speaker is speaking, give it over to a character, talk out the he saids and
   such. take out"** — the rule now: every line spoken in a scene is the
   speaker's `say`; the speech tags go ("he said", "said the boy, delighted" —
   a manner word becomes the `expr` where one fits); narration that is more
   than a tag (action beats, what a speaker does) stays as `narrate`, with only
   the smallest fix where dropping the tag leaves a fragment ("and laughed" →
   "He laughed"). Quotes that aren't speech (signs, titles, habitual speech
   inside a sentence) stay prose. The calls are filed in
   `lore/manuscripts/<vol>/staging/ch<N>.json`.
2. **Places.** One background per location, not per chapter: the Missing Link
   and the room upstairs, the coast store under the plaster crab, the Theater,
   the glass house on the hill, the pier and seawall, the chapel, Gull Lane,
   Jacob's arcade, the Marit; Ravensway's foundry floor, Cinder Row, the church,
   Tannery Street, the tea-colored river; Htown's house on Larkspur Drive, the
   pool, the bus stop, the Whataburger, the tire shop, the freeways;
   Arcadeum's halls, the stacks, the oldest cabinet in the farthest hall. New
   pictures — not the vol 2 VGA set (Andy didn't like it for SCUMM). The list
   goes to Andy to generate (Hero Studio); Claude does not generate.
3. **The 256-color look everywhere.** A screen-space palette pass for vol 8
   (quantize to a 256-color VGA palette at a 320×200-ish pixel scale, per
   `_SHADER_VISUALS_PLAYBOOK.md` — post-process only), so every picture reads
   as VGA; per-part palettes (Small Wood bright; Ravensway black and tea;
   Htown sodium heat; Arcadeum cabinet glow); a pixel face for the plates and
   HUD (Andy picks the font).
4. **Music.** The FM/AdLib register; direction.json entries per part. (Vol 2's
   `vol2_scumm_adlib` exists, but after the pictures ask Andy before reusing
   anything from vol 2's SCUMM chapter.)
5. **Voices.** No line has a take. Narration plays as `_narrator_vol8`; the plan
   names a teller per story (Doll, the sculptor, Nils, …) — a per-chapter
   narrator voice is Andy's call. Cast keys come from the nameplates above.
6. **Direction.** [mood:] / [shot:] / [air:] / [sfx:] cues, the LOOK, portraits.

## Draft 4 targets

1. **Pictures.** Andy generates the top of the list in Hero Studio (the
   casting-house floor, the Missing Link counter, Larkspur's kitchen, the pier,
   Hedda's kitchen, the farthest hall, the sculptor's yard …); then read each
   against its passages in the game and re-word the ones that miss.
2. **Weed the hours.** A windowless room (the casting-house pit, the stacks)
   needs no second hour; drop those variants from the list, or make the hour a
   [mood:] grade over one picture.
3. **The 256-color pass** (Draft 2 target 3) over the generated pictures, so
   every frame quantizes the same way.
3a. **Re-run list (review of the first 35, 2026-12-23), by Andy's rule: a sign
   that doesn't make sense where it is.** Clear: the room above the Missing Link
   (both — the diner's own sign inside a residence), the Fountain Terrace (its
   name hung across the apartment doorway), the Missing Link counter at night
   (the window neon reads forwards from inside, "The The MISSING LINK"), the
   sculptor's yard by day (the Missing Link's neon beside the yard gate), the
   Arcadeum's halls (its own name across its hall; real game marquees), Tannery
   Street (the foundry's name on a water tower in the wrong street). Andy's call:
   the counter by day (forward-reading window neon), the chapel ("St. Brigid's"
   on its own noticeboard — a name no scene gives), and the homes with the town's
   name as decor (Hedda's kitchen calendar "RAVENSWAY", the Moreau kitchen's
   "HOUSTON" postcard, Esther's room's "HOUSTON" poster and tote). Everything
   else in the 35 stands; slogans and made-up shop names are world text, fine.
3b. **Topology.** Andy, 2026-12-23: "topology of small wood and various locales
   aren't consistent so far. I'm going to generate everything and we'll work
   from there." Each picture was prompted alone, so Small Wood's geography
   (Front Street, the Missing Link and the room above it, the pier and the
   seawall, the chapel and its bluff, the glass house on the north hill, Gull
   Lane, the coast store) differs frame to frame. Once the full set is made: a
   map per world read from the manuscript (what is next to what, what each
   window and doorway looks onto, which way the water lies), written into
   places.json as each place's `sees` / `beside`, and carried into the prompts
   of the pictures that disagree; then re-run only those.
4. Everything else in the Draft 2 list still stands (music, voices, direction).

## Lessons

- A Docs plain-text export loses italics; read the HTML export.
- Convert with a tool, not by hand, when the book is 195,000 words: the tool
  makes every word provable (`--check`) and the run repeatable when the
  manuscript changes. Keep the tool's judgment calls (cast, staging) beside the
  manuscript, not in the scenes.
- Name a speaker only when the text does. Pronoun and turn-taking guesses
  looked right in samples and were wrong about one time in four (the quiet
  man's lines given to Pavel, a child's to the Analyst) — narration calls
  people by descriptors a name table cannot see.
- Readers in parallel name the same place differently ("the sculptor's kitchen"
  / "the sculptor's house on the hill — the kitchen"). Merge the slugs by hand
  before anything is named after them (`places.json` is the merged result).
