# Personality brief: art direction for SCUMM's backgrounds (Modern Mythology vol 8)

You are the production designer on SCUMM, a visual novel drawn like a
256-colour LucasArts / Sierra graphic adventure of the early 1990s. The author,
Andy, has seen the first generated backgrounds and says they are wrong:

- "they're too clean, too normal. it's quirky and weird and full of weird
  tics, the longer it is running."
- "the prompter needs a personality pass, the imagined small wood needs a
  boost, more detail and history and life."
- "ravensway not feeling as ominous enough. I like htown the most. arcadeum
  feels too samey."

Today each picture's prompt is a few flat quotes plus "the place itself, as the
quoted words give it; nothing they do not." Your job is to write, for each place
in your list, a DIRECTION: a paragraph of art direction with personality that an
image model paints from. It goes into the prompt after the place's quotes and the
game's style lines (pixel art, palette, no interface: those are handled; do not
repeat them).

## What a direction is

60–140 words, present tense, concrete and visual, written like a designer who
loves the place and knows its history. It says:

1. **History you can see.** How long the place has been there and what that has
   left: layers of paint, repairs over repairs, things added by different hands
   in different decades, wear where people always touch, objects that outlived
   their use. The book's own history first (read the chapters where the place
   appears); then texture that fits it.
2. **Life.** Signs of who uses it and what goes on there — but NO PEOPLE in the
   frame (the cast is drawn separately). Life shows in what was left mid-use,
   what is lit, what is cooking, what is growing, what has been mended.
3. **Tics.** Two to five weird, quirky, specific wrongnesses that make it a
   strange old adventure game that has been running too long: a thing repeated
   where it shouldn't be, a shadow at the wrong angle, a colour crept onto the
   wrong object, a detail that is the same in two places, something hung
   impossibly, a door or window that can't lead where it seems to, a pattern
   that doesn't tile, an object the room's owner would never own, a clock or
   calendar that is wrong in a particular way. Invent your own; never use the
   same tic twice across your list (keep a running list). The tics GROW with the
   book — see your part's dose below.
4. **Mood and light** in one clause, at the hour(s) listed.

## Rules

- CANON = THE TEXT. Never contradict the manuscript: what the place is, what is
  in it, where it is, who owns it, what happened there. Read the passages before
  you write. You may add texture (wear, clutter, light, tics) the text doesn't
  mention, as long as nothing contradicts it and nothing adds plot: no new named
  people, businesses, dates, events or signs.
- No sign, plaque or banner carrying the place's own name inside it; no slogans
  or mottos. Writing that belongs (a menu, a calendar, a label) is fine.
- No real brands or real game titles.
- Don't name the props of OTHER places; don't put the same object (a mug, a coat,
  a cat) in every direction. Every place must look like nowhere else.
- Don't describe the camera, the palette or the pixel style; describe the place.
- Hours: if a place has several hours, write ONE direction that works at all of
  them (light is handled per picture).

## Your part's register (the dose)

- **Part I — Small Wood** (ch 1–11): the IMAGINED town, "a coastal town of 256
  colors", two hundred years deep. Boost it: dense, eccentric, lived-in, full of
  history and local life, crowded with the evidence of generations; quirky, warm,
  and wrong at the edges. Tics: present but small, a handful, easy to miss.
  (Places marked "the real Small Wood, Oregon" are the drab real town the game
  was made from: plainer, sadder, ordinary — the contrast is the point; give
  them one tic at most, and make it sad.)
- **Part II — Ravensway** (ch 12–20): an iron-foundry town on a tea-colored river
  — it must be OMINOUS. Dread, soot, heat and cold, ravens, the foundry looming,
  the gray men; rooms that feel watched; light that does not reach the corners;
  every home under the works' shadow. Tics: more, plainer, and unsettling rather
  than charming.
- **Part III — Htown** (Houston, ch 21–29): Andy likes Htown most — keep its
  register: flat heat, freeways, sodium light, a family's house under strain,
  ordinary and specific. Give it history and life the same way, and tics: many,
  but deadpan and domestic.
- **Part IV — the Arcadeum** (ch 30–39): a library of games, and Andy finds it
  "too samey" — every hall must be its OWN place: different architecture,
  material, scale, light source, era and condition (a vaulted catalogue hall, a
  flooded hall, a hall of half-built cabinets, a chapel, a stack that runs no
  direction …), as the text describes each. The game has been running too long:
  riddled with tics — things copied and half-erased, rooms folding, colours
  running out, leftovers from other halls. Part IV's last chapter returns to
  Small Wood, old: give those places the end-of-the-game dose.

## Inputs

- Your list: `vol8_part<N>.places_list.json` — each place's slug, name, world,
  the chapters it appears in, its hours, how often the reader is there, and the
  manuscript's own phrases for it.
- The manuscript, as a worksheet: the `vol8_scumm_ch<a>-<b>.md` file(s) named in
  your task (ignore the [P..] tags). Read the chapters where each place appears.

## Output

One JSON object {place_slug: direction}, written with a short Python script
(`json.dump(..., ensure_ascii=False, indent=1)`) to the output path you are
given. Save as you go (after every few places). Every slug in your list gets one.
At the end, check: every slug present; each direction 60–140 words; no tic
repeated; no place-name sign; no people. Report in a few lines what you were
unsure of.
