# Scene data notes

## index.json is the playback registry

`SceneDataDB` resolves scene ids through `index.json`, and
`get_next_scene_id()` uses each volume's list **order** as the auto-advance
playback order for Vols 5–7 (a scene that ends without an explicit `jump`
flows to the next id in the list). Because of this, the order of ids inside a
volume is meaningful — inserting or appending an id changes the story flow.

`get_scene()` has a fallback that loads a `vol{N}_…` file directly from disk
even when it is absent from `index.json`, so a valid reference never
dead-ends. Drift is still reported by `tools/validate_scenes.py`.

Run `python3 tools/validate_scenes.py` (also enforced in CI) before
committing scene changes.

A volume's `finale` must be the LAST id in its list: its `end` runs into the
next volume. (`vol4_board_gaps` sat after `vol4_finale` until 2026-12-25, so
finishing Volume 4 went back to the desk and never reached Volume 5.)

## The interludes between Volumes 4 and 5 (2026-12-25)

Andy: "the major arcana prologue should be broken into multiple interludes
between vol 4 and 5." and "remove the doubles." `vol5_interludes.json` is the
plan: which scenes make an interlude, their order, their titles. Edit it, then

```bash
python3 godot/tools/arcana_interludes.py          # writes the scenes, index.json, the catalog
python3 godot/tools/arcana_interludes.py --check  # exit 1 when something is out of step
```

- Each interlude is its own chapter (`"chapter": "Interlude 3"`,
  `"between": [4, 5]`), so it has a title page and a row in the menu.
- Scene ids never change. `"retired": true` marks a scene taken out of play
  (`vol5_prelude_arcana_ep02_in_flux`, the same story as `vol4_story_influx_a`
  to `_c`): not in `index.json`, but a save made inside it still opens.
- A `"keep": true` interlude card plays even right after a title page.
- Volume 5's opening credits play at its first scene that is not an interlude.
- LOCKS. Andy: "only the Liar King is unlocked from the beginning. The others
  are unlocked from meeting certain conditions in reading vol 1-4." and "For the
  sake of development, all unlocked for now." Each interlude's `unlock` lists the
  ways in; a way is a list of flags Volumes 1 to 4 set. While `all_open` is true
  nothing is locked; `arcana_interludes.py --locks on` turns the locks on. A
  locked interlude is passed over in play and shows a lock in the menu. What was
  read is kept beside the unlocks (`read:<flag>`), not only in the save.

## Files intentionally absent from index.json

These are listed in `tools/scene_allowlist.txt` so the validator treats them
as known rather than as drift warnings.

### Vol 6 chapter stubs (`vol6_chN_stub`)

Intentional placeholders for not-yet-written scenes. Harmless; not reachable.

### Vol 7 ch6 / ch8 expanded draft (19 files) — DECISION NEEDED

An alternate, more detailed cut of Vol 7 chapters 6–8, e.g.
`vol7_ch6_cale_opening → vol7_ch6_tem_call → … → vol7_ch6_get_going` and
`vol7_ch8_six_oclock → vol7_ch8_kitchen → … → vol7_ch8_dark`.

The only entrance into this cluster is `vol7_ch7_bridge`, which **nothing
references**, so the whole cluster is currently unreachable. The canonical,
indexed flow uses the terser `vol7_ch6_sunday → vol7_ch6_cale`,
`vol7_ch7_six_oclock → vol7_ch7_night`, and `vol7_ch8_monday → vol7_ch8_aria`.

This was left as-is because wiring the draft in (or deleting it) is an
authoring decision, not an engineering one. To **adopt** the expanded cut,
replace the canonical ids in `index.json` `"7"` with the draft chain in
reading order (and update the draft `vol7_ch8_*` files, which currently carry
`"chapter": 7` / `"Ch 7 — …"` titles, to chapter 8 to match). To **drop** it,
delete the 19 files plus `vol7_ch7_bridge` and remove them from the allowlist.
