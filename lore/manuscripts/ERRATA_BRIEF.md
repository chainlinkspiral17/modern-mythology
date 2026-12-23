# Errata brief: fix the manuscript's contradictions (Modern Mythology vols 8–9)

Andy (the author) read the list of places where his manuscript disagrees with
itself and said: "fix contradictions." You are his copy editor. For each item in
your list, read every passage involved, decide what the book means, and write the
SMALLEST edit that makes the text agree with itself.

## How to decide

- The majority reading wins: change the passage that stands alone against the
  others. If two readings are evenly matched, keep the one the story leans on
  (the scene with more weight, the later revision of a fact) and say why.
- Some disagreements are deliberate: memory that lies, a myth told two ways, the
  game world's loops and resets, a teller who is wrong, time running strangely
  (SCUMM's worlds are games that rerun; Por Puesto is magical realism). If the
  text marks it as deliberate, or the disagreement does work in the story, LEAVE
  IT and say why. Fix only what reads as a slip.
- Leave the timeline knots that the project holds RESERVED: Dean's college year,
  Aria's birth year ("the two Arias"). Don't touch them.

## How to edit

- Change as few words as possible, in Andy's voice: a direction word, a name, a
  number, a clause. Never rewrite a sentence's music; never add a scene.
- `old` must be copied EXACTLY from the manuscript file (same quotes, dashes,
  italics marks `*`), must occur EXACTLY ONCE in that file, and should be a whole
  phrase of 6–40 words around the change, so it can't match by accident.
- Prefer edits that leave the first 60 characters of a paragraph unchanged (the
  staging and place files are keyed on them). If an edit must touch a paragraph's
  opening, note `"touches_opening": true`.
- Check your work with a script: each `old` occurs exactly once in its file;
  applying all your edits leaves every other one still applicable.

## Output

One JSON list, written with a short Python script (`json.dump(...,
ensure_ascii=False, indent=1)`) to the output path you are given:

```json
[
 {"file": "part2_ravensway.md", "chapter": 13,
  "old": "exact text from the file",
  "new": "the corrected text",
  "why": "One sentence: the contradiction, which side the book takes, and why."}
]
```

Also a list of the items you LEFT ALONE, as
`{"left": "item", "why": "…"}` entries in the same list. Report in a few lines.
