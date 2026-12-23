# Topology brief: one map per world (Modern Mythology vol 8, SCUMM)

Andy: "topology of small wood and various locales aren't consistent so far."
Each background was prompted alone, so the town's geography changes from
picture to picture: the diner's neon turns up beside the sculptor's gate, the
pier sits on a different side of the harbour each time, a window shows the wrong
thing. Your job: read the book for WHERE things are, settle one map for your
world, and give every place in your list a short, consistent statement of where
it sits and what can be seen from it.

## Rules

- CANON = THE TEXT. Every spatial fact the manuscript gives is binding: what is
  next to what, uphill/downhill, which way the water is, what a window looks
  onto, how long a walk takes, what you pass on the way. Read every passage where
  your places appear and where characters move between them.
- Where the text is silent, CHOOSE one arrangement that fits everything it does
  say, and keep it everywhere (consistency is the point). Mark each chosen fact
  in the map with "(chosen)". Never contradict the text; never add plot, people,
  businesses or names.
- Use simple, paintable directions: the water side / the hill side, left / right
  as seen from a named spot, near / far, above / below. Compass points only if
  the text uses them.
- Interiors: say what the windows and doors look onto (or that there are none).

## Output

One JSON object, written with a short Python script (`json.dump(...,
ensure_ascii=False, indent=1)`) to the output path you are given:

```json
{
 "map": "One paragraph (150-300 words): the world's layout — the water, the hill, the main street and what lines it in order, where each major place is relative to the others; chosen facts marked (chosen).",
 "places": {
  "<place_slug>": {
   "where": "One or two sentences: where this place sits in the map.",
   "sees": "One or two sentences: what is visible from it — through its windows or doors, or from where the viewer stands outdoors — in which direction, near and far."
  }
 }
}
```

Every slug in your list gets an entry; each `where` + `sees` together is 25-70
words. Save as you go. At the end check every slug is present and that no two
entries contradict each other or the map; report in a few lines what you chose
where the text was silent and any place where the text contradicts itself.
