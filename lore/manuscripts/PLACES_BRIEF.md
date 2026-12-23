# Places brief: where each passage happens (Modern Mythology vols 8–9)

You are reading Andy Link's novel manuscript (a worksheet, chapter by chapter)
to set the visual novel's BACKGROUNDS. Today each chapter has one placeholder
picture. Your job is to say where the reader is, passage by passage, so each
place gets its own picture.

CANON = THE TEXT. Every place and every detail you give must come from the
words on the page. Never invent a place, a feature, a colour or a time of day.

## What to output

One JSON object, written with a short Python script (`json.dump(...,
ensure_ascii=False, indent=1)`) to the output path you are given:

```json
{
 "places": {
  "missing_link_counter": {
   "name": "The Missing Link — the counter",
   "world": "Small Wood",
   "text": ["the third stool from the door", "the neon in the window buzzing OPEN to nobody", "chairs up on the tables and the rain on the windows"],
   "times": ["day", "night"]
  }
 },
 "chapters": {
  "1": [
   {"at": "Doll Pruitt had kept the room above", "place": "missing_link_counter", "time": "night"},
   {"at": "In the spring he went up the hill", "place": "sculptors_yard", "time": "day"}
  ]
 }
}
```

- **places**: one entry per distinct location, with a short slug (lowercase,
  underscores, at most 4 words) and a `name` as the text calls it. `world` is the
  part or world it belongs to. `text` holds 2 to 6 SHORT phrases copied
  word-for-word from the manuscript that describe what it looks like. An artist
  paints from these, so pick the visual ones. `times` lists the times of day the
  book shows it at.
- **chapters**: for every chapter in your worksheet, the reader's place in
  reading order. Make an entry each time the passage moves to a new place,
  including the first place of the chapter and the first place after each
  section heading. Leave out moves that last a sentence or two.
  - `at`: the first 6–10 words of the paragraph where the reader arrives,
    copied exactly, *italics* stars included. It must match a paragraph's
    start in the worksheet.
  - `time`: day / dusk / night / dawn, if the text makes it clear. Otherwise
    leave it out.
- One slug per place across your whole worksheet. If a chapter returns to a
  place, reuse its slug. If the same room is seen in two eras, it is one place:
  the `text` phrases can cover both.
- When the text gives no place (pure reflection, a list, a letter), keep the
  current place. Don't make an entry.
- A document shown as a page (a letter, a set list, a comic page) is not a
  place. Keep the current place.

Work chapter by chapter, and save the file after each chapter, merging as you
go.

Check before you finish:
1. Every `at` is the exact start of a paragraph in the worksheet.
2. Every `place` slug used in chapters exists in `places`.
3. Every `text` phrase is copied word for word.

Don't edit any repo file, don't run git and don't ask questions. Reply in
under 100 words: the number of places, the number of entries, and anything
you were unsure of.
