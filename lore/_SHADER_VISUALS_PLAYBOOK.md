# Shaders, Particles, and Screen Visuals Playbook

Hard-won rules for the Modern Mythology visual stack — screen-space
shaders, mood system, post-process ordering, particles (when we get
to them), and the "what tool fits which problem" decisions.

Companion to `_3D_MODELING_PLAYBOOK.md` (which covers Blender →
glTF → Godot geometry pipelines). When a fix involves a shader,
material, particle system, color grading, or post-process, read
this file first.

## How to use it

Refresh this file after every significant session that touches
visuals. Append a dated entry under "Recent lessons" using the
template at the bottom. Stable lessons graduate up to "Core rules"
when they've held across multiple sessions.

## Core rules

### Screen-space shaders only (per user directive)

Locale geometry renders via `StandardMaterial3D` with
`vertex_color_use_as_albedo = true`. All stylization comes from
the screen post-process stack — CanvasLayer + ColorRect + Shader.
**Do not** write per-mesh shaders for locales. (The Cathedral
scene's `gouraud_lambert.gdshader` is a legacy exception for the
baked-light cathedral interior and should NOT be a template for
locale work.)

### Post-process stack order (matters a lot)

The riverfront scene's `PostProcess` CanvasLayer has these
ColorRects, IN THIS ORDER (each shader's `hint_screen_texture`
sees the previous layer's output):

1. **NeonQuad** · `neon_edge.gdshader` — luma-Sobel silhouette
   outliner. Sees clean 3D scene. Used by chillwave, sunset,
   lithograph, blueprint_red, noir, ice.
2. **DirAsciiQuad** · `ascii_directional.gdshader` — per-cell
   directional ASCII. Sees the neon output. Used by blueprint
   mood (cyan, blueprint-paper background).
3. **AsciiQuad** · `ascii_render.gdshader` — full ASCII renderer
   (every cell is a glyph chosen by luminance). Used by 3:47 am
   / precipice / substrate.
4. **Quad** · `demoscene_post.gdshader` — palette quantize +
   Bayer dither + scanlines + chromatic aberration. Always last;
   stylizes everything above.

If you reorder these, the moods break. The Sobel needs the clean
scene; the ASCII needs to see the colored output before quantize;
the dither belongs at the end.

### Use the right tool for the problem

| Problem                              | Right tool                          | Wrong tool                          |
|--------------------------------------|--------------------------------------|--------------------------------------|
| Readable text in 3D (signage)        | `Label3D` (Godot's font renderer)    | Procedural tube/box letter geometry |
| Stylized text (logo mark, swoosh)    | `cursive_type.py` Bezier sampling    | Label3D (looks too "clean")         |
| Continuous edge outline              | Sobel in fragment shader (`neon_edge`) | Per-cell drawing in `ascii_directional` |
| Cell-by-cell ASCII glyph             | `ascii_render` / `ascii_directional` | None — needs per-cell logic         |
| Bloom on bright pixels               | Wider Sobel sample, multiply by edge_glow | Adding a separate "bloom pass"      |
| Warm scene tint through dark fill    | `scene_blend` uniform with smoothstep threshold | Lower fill colour values            |
| Tracking geometry edges through canvas_item | Luma Sobel on SCREEN_TEXTURE   | `hint_depth_texture` in canvas_item (flaky in Godot 4) |
| Mood-specific shader parameters      | `MoodCycler.gd` preset dict          | Per-scene hardcoded uniforms        |

### Mood preset structure

`MoodCycler.gd` holds an array of presets. Each preset is a dict
with keys for every shader uniform across all post-process layers:

```
{
    "name": "lithograph",
    "palette": 3.0, "dither": 0.18, "scanline": 0.60, "aberration": 0.0010,
    "ascii": 0.0, "ascii_cell": 10.0, "ascii_gamma": 0.85, ...
    "neon": 1.0, "neon_thresh": 0.03, "neon_edge": Color(0.95, 0.16, 0.14, 1),
    "neon_low": Color.BLACK, "neon_high": Color.BLACK, "neon_grad": 0.0,
    "neon_blend": 0.25, "neon_glow": 0.55,
    "dir_ascii": 0.0, "dir_cell": 12.0, ...
}
```

When adding a new mood:
1. Decide its INTENDED EFFECT first (one sentence).
2. Pick the PRIMARY shader layer that drives the effect (neon /
   ascii / directional / demoscene).
3. Set its strength to 1.0 and ALL OTHER shader strengths to 0.0.
4. Tune the primary shader's parameters.
5. Optionally enable secondary layers at low strength for
   crossfade / texture.

Don't make new moods that are just "preset N with dial-tweaks of
preset M" — that path has produced 12 moods that all look the same
and forced rework. Each mood needs a clear identity.

### scene_blend warmth threshold (the lithograph fix)

For "pure dark background with only the brightest pixels showing
warm color" looks (lithograph, blueprint_red, noir), the
`scene_blend` uniform on neon_edge MUST use a `smoothstep` threshold
on scene brightness, not a linear bleed:

```glsl
float scene_warmth = max(scene_now.r, max(scene_now.g, scene_now.b));
float warmth_mask = smoothstep(0.78, 0.96, scene_warmth);
fill = mix(fill, scene_now * 1.8, scene_blend * warmth_mask);
```

Without the threshold, every sun-lit pixel tints the fill warm and
the picture loses its high-contrast feel. With the threshold, only
truly bright pixels (lit windows, lamp glow, neon itself) bleed
through, and the rest of the screen stays in the dark fill.

### Procedural ASCII glyph caveats

ascii_directional draws per-cell strokes from a quantized edge
angle. The visible result is constrained by:

- **Strokes don't connect across cell boundaries automatically.**
  Each cell paints only within itself. If two adjacent cells both
  detect a horizontal edge, their stripes line up at the cell
  boundary — but if one cell's detection drops below threshold,
  the line breaks. Use a low edge threshold to keep continuity.
- **Cell size trades resolution for legibility.** Smaller cells
  (6-8 px) follow curves better but look noisy; larger cells
  (12-16 px) look architectural but lose detail on curves.
- **The shader can't draw a line that runs OUTSIDE its cell.** If
  you need a continuous architectural line, use `neon_edge`
  instead (the Sobel produces a continuous outline mask).

### Label3D for legible signage

Procedural geometry letters (cursive Bezier, block strokes) smear
through the screen post-process at typical viewing distance. Use
`Label3D` for any sign where the text actually needs to be read.

Pattern (see LocaleSetup.gd):
1. In the GLB, build sign panels as dark backing boxes with
   recognizable names (`Sign_Panel_N`, `BoatSign_Panel`, etc.).
2. In a scene-load script, walk MeshInstance3Ds, find panel
   meshes by name.
3. Find the panel's WORLD centre via `panel.get_aabb().get_center()`
   (NOT a local offset — GLB-baked vertices are in world coords).
4. Add a Label3D child with text + font size + pixel_size +
   modulate + outline_modulate + `shaded = false` + `double_sided
   = true` + `alpha_cut = Label3D.ALPHA_CUT_OPAQUE_PREPASS`.
5. Position via `label.global_position = panel_world_centre +
   face_normal_offset`.

Reserve `cursive_type.py` for STYLIZED text where exact legibility
isn't the goal (a fragmented mark, a glow pattern, decorative
swoosh underline).

**Writing ON a surface (chalk, charcoal, graffiti) is the other case
(2026-10-19, Joanna's wall):** `shaded = true`, single-sided,
`alpha_cut = 1` (discard), no outline — so the writing takes the
set's light and goes dark with the wall, instead of glowing like a
sign. Use the prose's own words, in a hand font (Caveat for chalk,
Reenie Beanie for charcoal, both OFL in `resources/fonts/`). Place it
in the .tscn: `rotation` turns its +Z to the wall's outward normal;
`horizontal_alignment = 0`, `vertical_alignment = 0` anchor the
block's top-left at `position`. Writing that appears later in the
story is suffixed to the presets it belongs to (`Name__preset…`);
Background3D strips Label3Ds like lights and meshes. At an
establishing distance it reads as handwriting, and an insert can read it.

### Edge-detection thresholds for matching a reference

When tuning a mood toward a concept-art reference:

- **Start with `edge_threshold` low (0.04-0.06)** so the Sobel
  catches all visible silhouettes.
- **Raise it ONLY if the reference has cleaner / simpler lines**
  than what you're producing.
- **For "noise" complaints (too many lines)**, raise threshold.
  For "missing edges" complaints, lower threshold.
- **`edge_thickness`** = Sobel sample distance in pixels. Larger
  = thicker outlines, less detail. Smaller = finer lines.
- **`edge_glow`** = how far the bloom halo extends past the line
  itself. Low (0.2-0.4) = crisp lines, no atmosphere. High
  (0.6-0.9) = soft glow around every edge, more "neon" feel.

### Particles (not yet implemented — checklist)

When we eventually add particles to the riverfront / other locales,
likely use cases:

- **Smoke** rising from refinery stacks (currently fake sphere
  clusters). Migrate to GPUParticles3D when ready, with
  emission_box covering the stack top and a slight wind drift.
- **River mist** drifting over the water surface at dawn / dusk
  moods. Low GPUParticles3D layer over the water plane.
- **Bayou fireflies** at night / 3:47 am moods. Point-light
  particles with random walk in the bayou volume.
- **Dust kicked up by cars** entering the parking lot. Short-lived
  small particle bursts.
- **Heat shimmer** over the asphalt at lunch mood. Subtle screen
  distortion as a post-process, NOT a per-mesh particle.

Defer particles until each locale's static geometry is shipped.
They're polish; static reads first.

## Active shader inventory

| Shader file                              | Purpose                              | Used by               |
|------------------------------------------|--------------------------------------|------------------------|
| `ascii_render.gdshader`                  | Per-cell luma-mapped ASCII glyph     | 3:47 am / precipice / substrate |
| `ascii_directional.gdshader`             | Per-cell directional ASCII           | blueprint              |
| `neon_edge.gdshader`                     | Sobel silhouette outline + gradient fill | chillwave / sunset / lithograph / blueprint_red / noir / ice |
| `demoscene_post.gdshader`                | Palette quantize / dither / scanlines / chromatic aberration | every mood             |
| `trip_sync.gdshader`                     | THE TRIP · music-synced rainbow edge aura + flat-region flow warp + capped hue drift + beat ripple; screen mode (global layer 60) or texture mode (VN backgrounds) | TripSync autoload, always on (Settings.trip_amount) |
| `trip_feedback.gdshader`                 | THE TRIP · the feedback ACCUMULATE pass — re-projects the previous buffer (slow zoom/spin/drift), decays it, screens in the picture's highlights + the register's aura; runs inside two half-res ping-pong SubViewports | TripSync autoload (Settings.trip_trails) |
| `trip_feedback_show.gdshader`            | THE TRIP · the feedback DISPLAY pass — soft-rolls the buffer (1 − e^−x) and adds it back over the surface, stepping back where the picture is already bright | TripSync, mounted by GameEngine above the VN background |
| `vn_transition.gdshader`                 | THE REGISTER'S DISSOLVE · the last frame drains off along a slow noise field (or a riso dot screen) with its breaking edge in the register's ink — a canvas_item shader on GameEngine's still, not a post-process | GameEngine._transition_play (dissolves in registered volumes) |
| `ascii_edges.gdshader` (legacy)          | Edge detection + ASCII overlay       | not wired (kept for ref) |
| `glyph_field.gdshader` (legacy)          | Drifting ASCII glyph field           | not wired (kept for ref) |
| `gouraud_lambert.gdshader`               | Cathedral baked vertex-color shader  | warehouse scene only   |
| `ps2_lit.gdshader` (legacy)              | PS2 vertex jitter + Gouraud          | not wired (kept for ref) |

## Active mood inventory

Each mood drives the shader stack via `MoodCycler.gd`. F3 cycles
through them in order.

| Mood          | Intended effect                              | Primary lever |
|---------------|-----------------------------------------------|---------------|
| lunch         | Bright noon, slight grain                     | demoscene mild |
| dusk          | Golden hour warmth                            | demoscene warm |
| chillwave     | Outrun synthwave — hot pink / magenta / purple | neon_edge full |
| sunset        | Western fire-sky — gold edges / orange-purple | neon_edge warm |
| lithograph    | Concept-art match — black + booth red + warm spots | neon_edge tight |
| blueprint     | Architectural drafting cyan-on-blueprint-blue | ascii_directional |
| blueprint_red | Architectural red lines on pure black         | neon_edge crisp |
| noir          | 1940s detective B&W                           | neon_edge white |
| ice           | Cold winter night — cyan / navy               | neon_edge cool |
| night         | Moonlit naturalistic                          | demoscene deep |
| 3_47_am       | Sleep-deprived jitter, ASCII bleeding in      | ascii_render mid |
| precipice     | About to break — red shift, glitch            | ascii_render heavy |
| substrate     | Full code rendering — phosphor green-on-black | ascii_render max |
| raw           | Unfiltered debug                              | none          |

## Recent lessons

### 2026-12-21 · a window reads finished by its stool and casing, not its frame (pass 816)

- A frame ring alone (four 6 cm bars) reads as a hole with a border. What
  makes a window read built is the trim round it: a stool proud of the wall
  with horns, casing legs that stand on it, an apron under. make_frame_ring
  trim= does all three.
- When a gate reports NOTHING for a builder you just edited, run
  blender_dryrun_audit before believing it: an import pasted inside a
  multi-line `from … import (` made carrie_city a syntax error, and the
  support and overlap gates printed no findings for it, not a failure.
- A kit helper that takes an ABSOLUTE coordinate breaks inside a builder's
  coordinate shift (the cabin's _shift wraps the builder's make_* names, not
  numbers in a dict): take offsets from a shifted argument instead.

### 2026-12-20 · screen-space AO: jitter it, and a flat dark slab reads as a window (pass 815)

- A depth-only AO with a FIXED sample pattern bands: on the Machine it drew a
  line across the screen and blocked whole panels dark. Jitter spin AND reach
  per pixel (interleaved gradient noise), fall the occlusion off with range
  squared, and keep the reach under ~0.6 m in a room. Check with
  MM_CONTACT_AO_DEBUG=1: only creases and contacts may go dark.
- A dark, flat, upright rectangle on a wall reads as a WINDOW, whatever its
  name. Coats, towels, robes built as slabs did that; a hung thing needs an
  outline that is not square (make_hanging_coat). When the user reports
  "rectangles", look for slabs before blaming a shader.
- A window built `see_through` before LocaleGlass has no glass part, and an
  alpha-1.0 "glass" is opaque: LocaleRain can rain on neither. List each room's
  glass parts against the panes MM_RAIN_DEBUG=1 logs.
- A frame built from boxes must OVERLAP at its corners: rails run to the
  stiles' OUTER edge, legs stand on the sill. A 4 cm shortfall in the shared
  make_window read on the Machine as "gaps at corner connections" everywhere.
- A kit function that builds a mesh by hand must go through make_mesh, not
  _finalize_mesh, or the geometry gates cannot see it.
- One photo per class per room makes every cloth in a room the same cloth.
  Pick the variant per THING and scale each variant differently.

### 2026-12-19 · classify by name: diff EVERY node, and drop the variant tag (pass 778)

- A part's name after `__` is the scene it belongs to (`__cab_tpc`,
  `__philip_beach`, `__school_field_evening`), not what it is made of. Any
  name-word classifier (SurfaceKit, LocaleWater, LocaleRain) reads only the
  part before `__`. Ignoring that put wood on a Buick and sand on a campfire.
- Some words are false friends: "field" (poster face, door panel, rug
  field), "bar" (push bar, light bar, bar counter), "back", "gallery",
  "tower" (water tower, beer tap, comics display), "base". Before adding a
  word, list every node in every GLB that carries it.
- Judge a vocabulary change by classifying every node of every built GLB
  before and after and reading the whole diff (normalise digits so a row
  is a part kind). Sampling a room or two missed thirty grass posters for
  months; the diff showed them in one read.
- Each veto added to fix one room can break another: `floor` vetoed in
  concrete took every `Floor_Slab` to wood, and `drive` took
  `Drive_Gas_apron`. Re-run the diff after each veto.
- (pass 780) Find false friends with a CO-OCCURRENCE table: for each class,
  the other words in the names it caught, most common first. "bottle"
  beside gravel, "crow" beside roof, "pool" beside siding jump out in one
  read. Then pin the findings in `surface_kit_names_audit.py`.
- A group prefix (`House_*`, `Yard_*`, `Lot_*`, `Patio_*`) names WHERE a
  thing is, like the scene tag: every object in the yard takes the yard's
  class unless its own word vetoes it. Expect it whenever a builder
  prefixes parts by place.
- When one word means two things, pair it: `bar+top` (a counter) vs a
  push bar; a veto `hemlock+house` vs a hemlock's canopy.
- (pass 789) When an A/B of a subtle layer comes back flat, stop comparing
  pictures and RENDER THE DECISION: a debug view that paints what each part
  was classified as (`MM_SURFACE_DEBUG=1`). Every car interior being wood
  was invisible in the finished frame and obvious in the coverage view.
  Have the view also print the biggest misses by area, so a gap is a name,
  not a guess.
- (pass 794) Run a debug view over EVERY set, not the ones you're working
  on. The two frames that ignored it (the diner, the riverfront) were the
  bug: an old scene script put a `material_override` on every mesh in
  `_ready`, which beats every surface material Background3D had laid on.
  Any pass that dresses parts by `set_surface_override_material` is
  silently void wherever a `material_override` lands later. Grep for
  `material_override =` when a layer "doesn't show" in one room.
- (pass 796) A gap is often a VETO, not a missing word: the cabin road's
  forest stands were bare because foliage vetoed "stand", the lake trees
  because it vetoed "lot". When a part carries an obvious class word and is
  still bare, read the class's `not` list first, then narrow the veto to a
  pair (`house+facade`) rather than deleting it. Check a lift against the
  builders' name strings too: most sets aren't built in the container.
- (pass 799) When a veto has to protect most uses of a word but not one
  family, give the veto a NEGATIVE term rather than adding exceptions
  elsewhere: `band+!out` (painted bands stay bare, the Out_ buildings'
  bands don't). Rank gaps by AREA across all sets before choosing work:
  the biggest one (6,600 m2) was a single veto.
- (pass 807) NEVER key a material cache on `Color.to_html()`: it clamps to
  8 bits, so a preset's recolour past 1.0 keys like plain white and the part
  draws in white's cached material. StaticMerge learned it 2026-12-18;
  SurfaceKit and LocaleWater copied the old pattern and turned Grunion's day
  sand grey (the kit's measured "gain" for sand was BELOW 1 — the clue).
  Key colours by value (`"%.4f" % c.r`, ...).
- Measure what the PLAYER sees, per class: ON vs OFF fine-detail energy over
  each class's pixels (`surface_visibility.py`), with the class mask from
  black/white BIT PLANES (`MM_SURFACE_DEBUG=bit:K`), never from colour-
  matching a debug render — the painter and the grade move colours enough
  to put a rug in "roof". `contrast` in the kit is not what survives: wood
  at 0.18 and siding at 0.20 measured gain ~1.0 (invisible) while brick at
  0.26 measured 2.3.
- (pass 813) A screen-space pass that READS hint_screen_texture and writes the
  colour back erases every transparent object: the copy is the opaque pass.
  For a darkening effect (AO, vignette, grime) draw black/colour at an ALPHA
  with blend_mix instead — no copy, transparents survive, cheaper. Depth in
  the Compatibility renderer: `ndc = vec3(SCREEN_UV, depth) * 2.0 - 1.0`.
- Never chain a render that swaps tracked files behind an `&&` that can
  fail: a failing gate skipped the variable that held the scratch path and
  the rest of the line ran with it empty. Use `set -e` and test the path.

### 2026-12-18 · a set's effect runs when the TEXT says so: `[fx:]` (pass 767)

- An effect that starts at load (sprinklers, a fan, a flicker) runs in every
  scene that uses the set, at every hour, and before the line that tells
  it. Give it a cue: `[fx:name on|off]` first in the line's text; the effect
  node joins group "vn_fx" and takes `on_fx_cue(name, state)`.
- The cue's state belongs to the SCENE (Engine meta "vn_fx_state"): an
  effect that loads after the cue (a cut back to the set) reads it and comes
  up already running; a resume replays it; the next scene clears it.
- Off the VN there is no meta: keep the old behaviour there (the walkable
  locale still has its sprinklers).
- A preset that should never show the effect still strips the node
  (`strip: ["SprinklerFX"]` on the night / storm / day presets).

### 2026-12-18 · particles under the painter: keep the scale, lose the rim (pass 763)

- A `BILLBOARD_PARTICLES` material DROPS each particle's scale unless
  `billboard_keep_scale = true`. SprinklerFX set `scale_amount` 0.018-0.034
  for months and every drop drew as the full 5 cm quad: squares. Set
  `billboard_keep_scale` and size the QUAD in metres; let `scale_amount`
  vary it around 1.
- An untextured quad is a square. Give every particle a round texture (a
  radial `GradientTexture2D` is enough: no asset, no import).
- The VN painter inks every high-contrast rim (`edge_dark`, pencil): small
  bright drops become dark-ringed bubbles. Water reads under it when the
  drops are LARGER, SOFTER (alpha falling off over the whole radius) and
  dense enough to overlap into one plume: the plume's gradient stays under
  the rim threshold.
- Lifetime = time to the ground plus a little. Particles that fly on under
  the floor cost CPU and are never seen.
- When the user says an effect "isn't working", probe it headless before
  changing it (SprinklerFX: every head was turning; the frame showed the
  one head the text jams).
### 2026-12-19 · an enabled DETAIL layer replaces the normal map (pass 776)

- In StandardMaterial3D, an enabled detail layer mixes the surface's normal
  map toward the DETAIL NORMAL by the detail picture's alpha. An opaque detail
  albedo and an empty detail-normal slot (which reads FLAT) mean the main
  normal map is never drawn. Every surface-kit material has drawn flat since
  the wear layer (draft 3), and the water's wave normals did too; only its
  roughness map showed. Any material with a detail layer and a normal map
  needs a real `detail_normal`. The kit now puts the class's own normal map
  there (at the wear's scale), the water its waves.
- Finding it: the water debug renders, where forced normals changed
  nothing. "It doesn't show" needs a check of what the shader actually
  mixes, not only a stronger value.
- With real normals, the water needed far less (0.25, down from 1.1): at
  1.1 the sunrise lake was an ocean swell, at 0.6 a windy chop.
- An animated normal (rain rings) is a flipbook in the same slot: eight
  baked frames cycled by a helper. No shader needed, nothing per pixel at load.

### 2026-12-19 · water reads through its reflection, not its colour (pass 773)

- On water the sky's reflection outshines the albedo, so a light-and-dark
  swell in the albedo and gentle normal slopes barely show: the lake
  changed tone and stayed smooth. Vary the ROUGHNESS with the waves
  (glossy crests, matte troughs) and the reflection breaks into bands
  that move. That is what reads as water.
- Size a pattern to its surface: one 4 m ripple tile vanished on a 480 m
  sea seen from a jetty. A tenth of the body's long side (2-32 m) keeps
  the waves a few pixels tall at the range each is seen from.
- Before tuning an effect that "doesn't show", check whether the pixels
  can change at all: force a material to an extreme and measure the
  region. The jetty's sea measured the fog colour whatever the material
  was, so tuning the water there would have been wasted.

### 2026-12-18 · check new words against every builder, not the rooms you built (pass 771)

- A class chosen by part-name words dresses all 160-odd sets, and this
  session can build only a dozen. Scan every `make_*("Name"…)` literal
  in every builder (22,307 calls) through the same classifier and read
  what each new class catches. "leaf" caught door leaves, "booth" ticket
  booths and a food booth's grill, "trunk" car trunks, "tin" tobacco tins,
  "canopy" a ceiling fan's. None of these could be seen in the rooms
  that were built.
- Weigh bare surface by AREA from the GLB (node scale × accessor extents),
  skipping the far backdrop. Counting builder calls ranks lamps and
  handles first; counting area ranks building fronts, terrain and water.

### 2026-12-18 · size for the brush: anything under ~3 px is erased (pass 766)

- The window rain's first tile put a 0.5 × 1 m of glass on 256 × 512 px:
  drops of 4-12 mm, 1-2 screen pixels across the room. The painter erased
  them completely, the same fate as the texture grain. At 1.5 × 3 m they read.
  Size any added detail in SCREEN pixels at the usual camera distance, and
  aim for 4 px or more.
- Wet glass from across a room is a faint sheen streaked vertically, more
  than it is drops. The film under the runners is what makes it read as rain.
- Effects that should follow the story read the scene's cue, not the
  playback state. AudioMgr's weather() is "" wherever the rain bed isn't
  rendered on that machine, so the windows use weather_asked().

### 2026-12-18 · put the detail on top of the paint, and measure it right (pass 762)

- A detail that has to survive a painterly post goes in LAST, additively:
  `col += clamp(luma(src) - luma(kuwahara), ±0.12) * keep * (1 - border)`
  after every pigment / paper / value step. Multiplied back inside the wash,
  the later steps flattened it again. Zero at borders keeps the brush look.
  (The user's call, from the Deck: "bring out the detail on top as an
  additive.")
- Mean pixel difference between two renders is NOT a texture metric. An
  idle animation and timing make runs differ by 1-4 levels, and a stronger
  setting "changed" less than a weaker one. Measure high-pass energy
  (frame minus its 3 px blur, crop away the dialogue box) on every set. It
  showed passes 757 and 761 reached the screen at ±0.2, i.e. not at all,
  and the additive top layer +3 to +11 %, rising with keep in every frame.

### 2026-12-18 · feed the painter what it keeps: a wear layer (pass 761)

- The painter's brush keeps 0.3-1 m variation. A second sample of the same
  photograph, low-passed and laid 5x larger through StandardMaterial3D's
  detail slot (MUL, UV2 world-triplanar), roughly doubled what reached the
  screen, at no draw-call cost.
- Low-pass a tiling source WITH WRAP (roll-based separable blur, numpy), or
  the mottle gets a seam at every tile. Pillow's GaussianBlur refuses
  float images, and quantising to 8-bit first throws a quiet picture away.
- Make the blur wider than the source's period. At σ = size/24 the tile's
  grout came through as a grid; at size/16 it doesn't.
- A multiply layer stored at half (to reach 2.0) needs its x2 on the albedo
  as well: x4 in all with the detail. Check the frame's mean brightness
  against the layer-off render. Here it moved under 2 levels.

### 2026-12-18 · a texture under the painter: contrast, not strength (pass 757)

- A photograph laid as a luminance detail must be NORMALISED before it is
  scaled: raw CC0 sets differ tenfold in spread (Plaster001 ±5 %,
  Gravel022 ±52 %), so one `strength` made the plaster invisible and the
  gravel loud. The surface kit's prep scales each picture to a target
  standard deviation (`contrast`); 0.07 is the floor for anything to show
  through the VN painter at 1280x720.
- The painter keeps mid-frequency variation (0.3-1 m: plaster mottle, the
  tone from board to board) and eats 1-2 px grain. Pick pictures for their
  large-scale variation, and size `scale_m` so it lands at that scale.
- Measure it: an A/B through VnLineShot with MM_SURFACE_KIT=0, then the mean
  pixel difference per frame. Under 1.0 means the layer is doing nothing.
- Anything that gives parts new materials has to keep StaticMerge working:
  key the new materials on the source's LOOK (the glTF importer gives each
  part its own copy), and a triplanar normal map needs no mesh tangents.
  Check the room in perf_gate with the layer on and with it off.
- The locale GLBs are not in the repo. A session builds them with pip `bpy`
  4.2 in a Python 3.11 venv (`runpy.run_path(build_x.py)`; it segfaults at
  exit after writing the file). Then `godot --headless --import`, then render.

### 2026-12-18 · no quantizer under the paint (pass 748)

- Under the VN's painter, MoodCycler raised a mood's palette to 24 and
  turned its dither off. 24 levels per channel step a lamp's falloff
  across a plain wall into rings 4 % apart, and per-channel rounding of a
  warm-dark gradient throws green and magenta blotches (Tem's candlelit
  table in vol 7 ch4 had a green band across it). demoscene_post's dither
  adds `bayer * dither_strength * 0.06`: at the mood values (0.02-0.3) it
  is far under one step and never hid a band anyway.
- Under the paint the palette is 256 now: no quantizing; the painter's
  brush is the texture. Mean brightness moves 0-3 levels (the floor
  bias); the dark rooms gain a few (ch4's table 41 → 52 mean).
- Outside the paint (3D exploration, slowsticks, CP, the gauntlet) the
  quantizer is unchanged. If it ever needs to lose its rings there, the
  dither must be about one palette step: `floor(col * P + bayer)`, which
  also keeps the floor's mean.

### 2026-12-18 · the trail does not land on a picture, or leave one

- The Deck's screenshots of the Missing Link's menu board: SANDERLING EGGS
  drawn twice, the second faint and lower; THE MISSING LINK twice on the
  enamel sign. The feedback trail (trip_feedback / trip_feedback_show)
  catches light from anything over its luma threshold, re-projects it a
  hair larger every frame and adds it back, leaning on the dark. Cream
  letters on a black board are exactly that: bright marks on dark.
- ART CLARITY (2026-11-09) already kept the painter and the trip's aura
  off the pictures through ArtMask's `art_mask`; the two feedback shaders
  had never been given it. Both read it now: no light is caught FROM a
  picture and none is drawn ON one.
- Not reproduced here as a displaced double (the software renderer's
  static test shows the halo only; the halo is gone after). The Deck is
  the check.

### 2026-11-14 · a canvas shader that writes COLOR drops the node's modulate (pass 380)
- In a `canvas_item` fragment, assigning `COLOR = …` discards the vertex
  colour — which is where a node's `modulate`, `self_modulate` and every
  ancestor's arrive. Every tween on `modulate:a` above such a node does
  nothing you can see. The 3D portrait shader did this on all three
  paths: the cast never faded, never dimmed, never stepped back.
- Carry it: `varying vec4 v_mod; void vertex() { v_mod = COLOR; }` and
  multiply each output by `v_mod`. Do not multiply by the fragment's
  incoming COLOR — it already has TEXTURE folded in.
- When a shader starts honouring modulate, read what ELSE was being set
  on that subtree and never showing (here: an expression colour wash and
  a 55 % listener alpha). Decide each one; do not let them switch on by
  accident.
- A fix made by changing tween numbers must be SEEN to change the frame.
  Two earlier passes tuned a dim that could not render.

### 2026-11-08 · every screen shape: px_scale, the wide VN, the painting's halo

- **Pixel lengths are DESIGN pixels.** The painted / ASCII / dither shaders
  were tuned at one screen pixel per canvas unit (the Deck). At 1440p a
  "4 px" brush or a 10 px ASCII cell is half the size. `px_scale` (global
  shader uniform, project.godot [shader_globals], set by ScreenMgr) is the
  window's pixels per canvas unit: a shader that measures in pixels
  divides FRAGCOORD by it and multiplies SCREEN_PIXEL_SIZE by it — pixel
  to UV conversions still cancel exactly. A NEW pixel-based shader must do
  the same (`global uniform float px_scale;`).
- **The 3D set renders at the screen's own resolution.** Background3D sizes
  its SubViewport in real pixels and scales the container down
  (_fit_native); 3D DETAIL lowers Viewport.scaling_3d_scale for speed, so
  the post-process still runs at full size and px_scale stays one value.
- **Wide screens are opt-in per surface.** ScreenMgr.request_wide(self):
  while such a surface is up the canvas EXPANDS to the screen's shape;
  everything else keeps the 16:9 frame, pillarboxed. The VN spends the
  width on the background (3D sets keep their vertical field and see more
  of the room; paintings show whole at full height with
  painting_halo.gdshader carrying them on past their edges — mirrored,
  blurred, feathered, drifting in the trip's hue). Text and portraits stay
  in ScreenMgr.center_band().


### 2026-10-23 · the sky is painted in the fog colour unless fog_sky_affect says otherwise (pass 158)

- **What happened:** every exterior's sky had read as a grey-blue wall since the 3D backgrounds
  began. Authored `sky_top` / `sky_horizon` keys changed nothing. A red test sky lit the ground
  red and still drew grey-blue, post stack on or off.
- **Why:** Godot's `Environment.fog_sky_affect` defaults to 1.0, and every locale env has fog on:
  the sky is replaced by the fog colour at infinite depth. Separately, `_apply_preset_env` only
  applied sky keys where the scene already had a ProceduralSkyMaterial — 64 scenes use a flat
  `background_mode = 1` colour and got nothing.
- **Rules:** (1) fog and sky are two different colours: set `fog_sky_affect` well under 1 (the
  loader's default is 0.35; `"fog_sky"` in a preset's env overrides). (2) When a sky key does
  nothing, test with an absurd colour before touching geometry — the ground's reflected tint tells
  you whether the env took. (3) `MM_NO_POST=1` renders a preset without its PostProcess stack.


### 2026-10-17 · a volume's look is a list of tables, and vols 1–4 were missing from all of them

The user: "vol 1-4 visual novel UIs need to be brought up to 5-7 standard."
Vols 5–7 get their identity from eight places, each keyed by volume or
speaker:
- `SceneDataDB.get_next_scene_id`'s `flow_vols`;
- the chapter plates (`tools/sprites/gen_chapter_plates.py` `VOLUMES`);
- `TripSync.register_for_volume` and `REGISTERS`;
- `Background3D.VOLUME_PAPER`;
- `CharLayer.CHAR_ACCENTS` and `VnBustPortrait._OVERRIDES`;
- the dialogue box variant;
- the chapter card.

A new volume that is added only to `SkinDB.VOL_TO_SKIN` silently falls
back to the defaults in every other table. Grep for `5:` / `"5"` beside
`6` and `7` before calling a volume integrated.
- **A `jump` to another scene is a scene change.** It used to call
  `_load_scene` straight, with no fade and no chapter card, so a volume that
  changes chapter by jump (vols 1–4, 59 times) never showed a card. Both
  `end` and `jump` now go through `GameEngine._change_scene`.
- **The terminal and paper boxes are skins, not exemptions.** They were 13 px
  and 15 px type in a scrolling 220 px strip. They now take the standard
  box's height, reading size, column and auto-fit; colours, faces, border
  and tape stay theirs. Check with `tools/VNTypeSpecimen.tscn --skin
  signal|zine` at one short and one long passage.
- **A chapter's plate is keyed by the chapter, not by a variant number** (the user: "each
  chapter gets a plate"). `ChapterCard.chapter_key()` and `scene2d_draft.chapter_key()` must
  agree. When either changes, rerun the comparison over every chapter value in the scenes.
- `.import` files are gitignored by pattern (`godot/**/*.import`); the
  chapter plates' are force-added so a run without the editor still finds
  them (`git add -f`).

### 2026-10-13 · a test rig must route the trip as the game does

- **A halo that is not in the game.** Every portrait sheet since the
  look pass showed a yellow-green glow round each figure and on every
  eyebrow — the trip's global screen layer, which the VN keeps off the
  portraits (the scene joins `"trip_local"` and `TripSync.attach(bg)`).
  The rig that judges a look must do the same (VNTypeSpecimen,
  PortraitCastSheet), or a pass tunes the wrong shader. Check by flipping
  the suspect off (`--clean`): if the artifact survives, it is upstream.
- **A painted pass on faces needs its own strengths.** The hero look's
  dark-crush (everything under 35 % luminance pushed to the room's
  shadow) and its pigment darkening at wash rims both land hardest on the
  eyes and the lip line — the densest detail and the darkest paint on a
  face — and made the "raccoon eyes / misshapen lips" the Deck reported.
  `look_crush`, `look_pigment` and the master `look_amount` (0.6) are
  set for faces in Portrait3D.SHADING_DEFAULT; the scene-wide defaults
  stay 1.0. Measure a strength change numerically (mean abs diff of a
  face crop vs `--clean`) before trusting the eye on it.


### 2026-10-13 · Meshy faces: lift the painted shadows, tame the ink

- **The user: "the models look splotchy and have weird ugly visual
  artifacts that look like misshapen lips or facial features."** Three
  causes, each visible in a close-up over the diner: Meshy PAINTS shading
  into the albedo (near-black eye sockets, a dark lip crease) and the rig
  shades it again; Meshy's normal maps at full strength and its emission
  map put noise and random lit patches on skin; and the portrait look's
  ink pass (threshold 0.22) traced every texture edge while its 4-band
  cel step and hatching cut the skin into patches.
- **Portraits get their own skin shader** (`portrait_skin.gdshader`,
  built by Portrait3D from the GLB's textures): a gamma LIFT that opens
  the darkest albedo and fades out above a luminance knee, the normal map
  at 0.35 depth, no emission, wrap diffuse, matte. A plain contrast cut
  could not open John's sockets without washing his skin — the curve can.
  The lift also lightens dark hair a little; tune it per character.
- **The look's face defaults:** ink 0.20 at threshold 0.34, hatch 0.06,
  cel 0.10 over 6 bands, wobble 0.6, bleed 0.6.
- **Per character:** `SHADING_DEFAULT` + `CHARACTER_SHADING[<glb base>]`
  (lift, lift_knee, normal_scale, sat, tint, specular, look overrides),
  beside `CHARACTER_LIGHTING`. Judge on the whole cast:
  `bash godot/tools/portrait_review.sh [--lift 0.6 ...]`.

### 2026-10-11 · the VN reads like an ereader, not a poster

- **Outlined type is the "ugly".** The 2026-07 standard dialogue skin
  put 34 px type with an outline a third of its size straight on the
  art, and the user's verdict was "courier like … still a bit ugly." An
  outline that thick turns every face into a sticker; a reading surface
  wants NO outline and a ground instead — a gradient band fading up from
  the skin's dlg_bg under the text, a 1 px shadow at most. Legibility is
  the band's job, never the glyph's.
- **One reading face, chosen for long text.** Literata (opsz-variable,
  OFL) at 28 px, ~1.6 effective line pitch (its own 1.44 em plus 0.18),
  a measure capped near 75 characters. Display faces (Cinzel, IM Fell)
  stay chrome — plates, kickers, nameplates — and the monos stay where a
  screen is diegetic (`signal`). Fonts in Godot are font-size overrides
  per Label; the skin holds the PATH and the box applies it, so a swap
  is one constant in SkinDB.
- **Measure before the label has a layout and you get a guess.** The
  auto-fit (`get_content_height`) returns ~0 on the frame a box is
  built, falls back to a character-count estimate, and the first
  five-line passage clipped. Re-measure once, deferred, when the layout
  is real.
- **A variable font's bold is an axis, not a file.** Godot's
  RichTextLabel draws `[b]` with `bold_font`; handed the regular file it
  fakes nothing and shows regular. Literata and Inter carry a `wght`
  axis, so `SkinDB.weighted(path, 600)` returns a cached FontVariation
  (`variation_opentype = {name_to_tag("wght"): 600}`) and that is the
  bold. `TS` is not a GDScript global — use
  `TextServerManager.get_primary_interface()`.
- **Screenshot the real components.** `tools/VNTypeSpecimen.tscn` boots
  DialogueBox + ChoiceMenu over any render with the trip attached in
  texture mode (join `"trip_local"`, `TripSync.attach(bg)`) exactly as
  GameEngine does — without that the global trip layer halos the
  letters and the sheet lies about the game. Hide the dialogue when the
  choice menu is up, as the engine does.

### 2026-10-08 · the paint pass blotches a FLAT field into a disc

- Under the new porch sun, the cabin's front door, one flat dark slab
  0.95 x 2.1 m, showed a huge dark half-disc and octagons down its edge.
  Moving trees and disabling shadows changed nothing. It was the painted
  pass's screen-space blotches, legible only on a large untextured field.
  The fix was geometry, not the shader: the door became board-and-batten
  (seams, battens, a Z-brace, strap hinges). Before blaming a shadow or a
  light, toggle shadows off. If the shape stays, it is the paper.


### 2026-10-07 · scene_default must not carry a sky: a missing key means "keep the scene's"

- MoodCycler's LIGHTING_PRESETS[0] "scene_default" carried a hard-coded
  NIGHT sky_top / sky_horizon / fog_color. F11 back to it, or stepping
  out of lightshow_extreme, wrote those onto the scene's own
  ProceduralSkyMaterial: every authored day sky went night. The fix is
  the ambient pattern already there (energy -1 = keep base): the sky
  and fog base are captured in _collect_lights, and a preset without
  sky_* / fog_color keys resolves to them. A "default" preset holds
  NO values — only sentinels.

### 2026-10-06 · skies through windows: geometry out past the fog reads black; the fog tints the sky

- The dock's dawn was band geometry 520 m out — lit only by ambient
  and 88 % fogged at density 0.004: one black frame. A sky is the
  ENVIRONMENT's job (ProceduralSkyMaterial: top / horizon / curve);
  geometry is for a card in the near distance (the thermal smear,
  55 m). `sky_curve` 0.10 hugs the warmth to the ground line where the
  terrain hides it; 0.25-0.35 lets it climb.
- `fog_sky_affect` defaults to 1.0: a warm interior fog (0.62, 0.46,
  0.32 at 0.4 energy) turned the morning sky through the kitchen window
  BROWN. Interiors that look out: `fog_sky_affect = 0`.
- A DirectionalLight draws a sun disc in a procedural sky where it
  points from — a fluorescent "key" faked as a directional must be
  `sky_mode = 1` (light only).

### 2026-10-02 (v) · the watercolour in play: five Deck notes, five causes

- "Too bright and contrasty in the diner": ch 0 runs under `[mood:night]`
  — palette 9, dither, scanline 0.5, shadow_lift 0.6 — and my tests had
  used the locale's default pack. ALWAYS render a scene under its own
  [mood:] (TripPaintTest `--mood`). Under paint, a mood's SIGNAL
  artifacts (quantization, dither, scanlines, fringe, shadow lift) now
  go quiet (MoodCycler.set_painted); its neon / ASCII / film — the tenor
  — stay. Scanlines are retro cosplay the design bible bars anyway.
- "Muddy, details lost" (exterior) / "blobby" (warehouse) / "underwater"
  (the Empress): wash LAYERING stepped the value even on flat dark
  walls, so a flat region became a map of random blobs, and a lamp's
  gradient on a ceiling became bright patches. Layering is now gated to
  where a gradient actually exists (|local − ring mean|), its
  perturbation halved, blotch 0.45 → 0.25, wash radius 6 → 4.
- "Neon line border coming on a bit strong": under paint the trip's
  inked line is a tint (line factor 1.35 → 0.5 at paint_under 1).
- "The same wash texture stays static in background": screen-space noise
  sits still under a camera track. Background3D now pushes the view's
  yaw/pitch as a UV shift (`noise_shift`, yaw/fov_h, pitch/fov_v) every
  frame; the blotches, tooth and wobble travel with the picture. Verified
  by cross-correlation: a 3° pan moved the room 36 px and the texture
  28-41 px the same way.
- A one-pan check beats a montage: `TripPaintTest --yaw_deg 3` and
  compare two frames.

### 2026-10-02 (iv) · a real watercolour: the model, shared by room and hero

- The Deck on draft 3: "better, but it doesn't look like watercolor at
  all." A softened render with outlines is not a painting. What reads
  as watercolour, now in `watercolor.gdshaderinc` (both the room pass
  and the hero look `#include` it): WASH regions (Kuwahara, 4×4 taps a
  quadrant, radius 5-6 px — big enough to make regions); BLEEDING (at a
  colour border the lookup is displaced by low-frequency noise, so two
  washes feather); LAYERS (a gradient becomes 2-3 stepped washes whose
  thresholds wander with the brush load — the cue the lit diner ceiling
  was missing); PIGMENT density (Bousseau: c·(1−(1−c)(d−1)), blotches at
  brush-load scale, granulation at the tooth); EDGE DARKENING at colour
  borders AND layer borders (pigment pools as a wash dries — the
  strongest cue); DRY PAPER in the lights, broken by the tooth; the
  sheet's tooth and mottle over all; a PENCIL under the paint (thin,
  broken, graphite in the local colour) instead of ink.
- `fwidth()` on the stepped value gives the layer borders for free.
- Values still re-key to the source (mean exposure downward only, a
  knee, a mild lift toward the paper's luma): a night watercolour is
  deep blue with paper showing, not cream mud.
- The hero's ink dropped to a pencil (look_ink 0.45, thr 0.22, hatch
  0.25); its wash, bleed and paper carry the look now.
- Judge at 1:1 crops, not the montage: the tooth and the pooled rims
  vanish at half size.

### 2026-10-02 (vii) · the stills lied: the TRAIL rig over the paint (ch 0 "still too muddy … neon lines overwhelming")

- The Deck, with a ch 0 screenshot: "I saw stills that looked to fix
  this, in action, still looks terrible. first five chapters I flipped
  through looked unchanged." Every still came from TripPaintTest, which
  attached the trip's AURA to the painted bg exactly as GameEngine does
  — and never mounted the trip's FEEDBACK rig, which GameEngine does on
  every background: a buffer that catches the picture's lights above
  luma 0.6 and the aura's edges, re-projects them a hair larger every
  frame (fb_zoom 0.10/s, decay 6.5) and screens the sum back over the
  picture. On a photo that is a slow bloom. On a watercolour it is a
  halo round every lit wall, bright neon on every edge (the edge feed
  is fed back as LIGHT, whatever `paint_under` made of the aura's own
  lines), and a smear of every detail in motion. A/B on the riverfront:
  A (the rig as shipped) is the Deck's screenshot; B is the painting.
- Fix: `TripSync.paint_under_3d` (GameEngine sets it to the bg's
  TRIP_PAINT_UNDER when it attaches); when the trail's live source is
  a SubViewportContainer, the gain and the edge feed scale by (1 −
  that) — 15 % of a trail over a painting. And in the aura itself the
  inked cross-fade now reaches 1 under paint (`paint_under * 1.25`:
  the 15 % of screen glow that was left read as neon once the trail
  fed it), the inked line 0.5 → 0.32.
- RULE: the test tool mounts EVERY layer the game mounts. TripPaintTest
  now attaches the feedback rig too (`--trails 0` leaves it off,
  `--trails_paint 0` runs it as the Deck saw it). A still that skips a
  layer is a still of a different game.
- The Deck's build is `gl_compatibility`, the same renderer these
  renders use — the painter itself is identical there; the gap was the
  rig, not the driver.

### 2026-10-02 (vi) · glass is glass — vertex alpha becomes transparency at load (LocaleGlass)

- Every builder writes glass with an alpha below 1 (Houston's glass
  wall 0.30, its partitions 0.50, the helm's cabinet glass, a cooler
  jug 0.55) and the GLB's COLOR_0 carries it (VEC4) — but the glTF
  importer's material for a material-less primitive is opaque, so
  every pane rendered as a painted slab. Erica's "glass-walled office"
  was a box; the riverboat's leaded window over the dining room was a
  wall; the lead cames sat INSIDE the pane, invisible.
- `scripts/LocaleGlass.gd` — `apply(root)` walks the instanced locale,
  reads each surface's ARRAY_COLOR, and where alpha < 0.98 sets a
  duplicate StandardMaterial3D with TRANSPARENCY_ALPHA + vertex colour
  as albedo + no culling. Background3D calls it right after
  `instantiate()`. No GLB rebuild — the Deck needs no Blender for it.
- PRELOAD it, do not rely on `class_name`: the global class cache only
  learns a new class on an editor scan or `--import`; before that
  Background3D failed to parse and every test tool hung for its full
  timeout ("Nonexistent function set_paper_for_volume in base
  SubViewportContainer" is what a script that failed to load looks like
  from the outside).
- Transparent surfaces do not write depth; the painter reads colour,
  not depth, so the washes and the pencil see through glass as the eye
  does. Anything a builder gave an alpha for a reason OTHER than
  see-through (none found in vol 5's builders; survey before vol 6/7)
  will now show through — a lampshade at 0.7 is a lit shade, fine.
- GLASS NEEDS A HOLE (2026-10-03). `make_window` builds a frame and a
  pane ON a wall; `make_wall` never cuts one. Every apartment window
  was a pane in front of a solid wall — Montreal's north "frame" was
  even a solid steel plate behind its glass — so the alley, the yard,
  the street and the dusk towers the builders made were never
  visible. `make_wall_with_openings(…, openings=[(centre_along, z,
  w, h)])` builds piers, a spandrel and a lintel round each opening;
  Montreal, Elicia's and the Roberts house are cut now. Audit the
  pane too: the obstruction audit treats `glass`/`pane` names as
  passable again, so a window shot that still hits a wall says
  `Wall_N stands between the lens and …` and names the wall to cut.
- The default `P.GLASS` alpha went 0.45 → 0.25: at 0.45 every view out
  of a window was a pale wash over what lay beyond. `P.GLASS_WARM`
  (make_window's "afternoon sun" pane) went 0.70 → 0.22: at 0.70 every
  west window was a beige slab — Elicia's skyline sat behind one.
- A bed's head against a window's SPANDREL is a bed against a wall:
  furniture_grammar's BED rule reads spandrel pieces of any size now
  (the cut walls are piers + spandrel + lintel, and a 1.2 m spandrel
  under a 1.5 m wall-size floor failed the old filter).
- A leaded window reads by its LATTICE: 2 cm cames at 50 cm vanished
  under the Kuwahara; 3.5 cm at 25 cm, standing 1.5 cm proud of the
  pane each side, in lead grey, hold.

### 2026-10-02 (iii) · vol 5's tenor is the TRIP, and it rides OVER the paint as ink

- The Deck, with a screenshot: "I want the look vol 6 has, but with
  vol 5's tenor. I didn't want it to go away. It was just poorly lit."
  The green edges and the glare were TripSync's arcana aura on the
  Background3D CONTAINER — above the painted pass, so the "painter's
  bed" (which only quieted the locale's own stack) never touched it.
  The bed and the vol-5 "firmer hand" were the wrong diagnosis and are
  gone; one hand paints every volume, only the paper changes.
- UNDER the painter the aura vanishes: Kuwahara flattens its lines, the
  colour-edge ink eats its hue. OVER the painter, screen-blended light
  on medium-bright paper is glare. The answer is the trip's own INKED
  branch (`paint_under` uniform, GameEngine sets 0.85 on attach): the
  lines darken toward the register's hue, the flats take its tint — a
  colour print carrying neon. Tested with a held loud beat (energy 0.7,
  pulse 0.6) on the real diner: no glare, the tenor reads.
- "Poorly lit" was real too: the diner's two counter fluorescents at
  energy 8.0 (+ ambient 1.0, glow 0.85) rendered the room near-white
  before any pass. 4.5 / 0.75 / 0.55. The painter's downward exposure
  holds the MEAN; local clipping is the lights' to fix.
- bpy (Blender as a pip module) runs here: build_diner.py in 20 s, then
  the contact sheet and tools/TripPaintTest.tscn render the REAL locale
  through the real stack. Judge locales that way, not from sheet JPEGs.

### 2026-10-02 (ii) · the painted room, balanced (vol 5's Deck notes)

- The Deck: ch 0 "muddy establishing shot, no real details make it
  through. diner is an eyesore, washed out and too bright, far too
  bright"; "vol 5 is real rough with this look, needs a strong
  direction balance pass"; vol 6 "looks good". Draft 1 LIFTED every
  value toward cream paper and faded the margins to bright paper —
  night went to grey mud, a bright room to glare.
- A painted pass must keep the scene's VALUES: re-key to the source's
  brightness at the end (value_keep), compress highlights over a knee,
  fade margins to paper darkened to the local value, read ink edges
  RELATIVE to local light (night edges are small in absolute terms).
- Downward-only auto-exposure: the diner rendered near-white before
  any painting. A 6×5 tap grid gives the frame's mean; a room brighter
  than target_key is brought down, a dark one never brightened.
  Full-res taps: the Compatibility back buffer has no mip chain — a
  `textureLod(…, 4.0)` read returned nothing and the exposure did zero.
- THE PAINTER'S BED: paint over a CLEAN render. The locale's own stack
  (MoodCycler) keeps lighting + trip response but drops quantization,
  dither, scanlines, fringe, ASCII, neon, motion, old film, blur while
  the VN paints (`set_painted_bed`). Even the "raw" mood quantized at
  palette 32 — the diner's ceiling rings. Vol 6's moods were mostly
  clean already; that is why it read well and vol 5 did not.
- Each register gets its own hand (Background3D.VOLUME_PAINT): vol 5
  lower key, more contrast, stronger ink, cooler; vol 6 the defaults.

### 2026-10-02 · the painted room (the backgrounds join the heroes' watercolour)

- The Deck: "background clashing with the new art style and models.
  let's bridge the gap." `painted_scene.gdshader` is the room's half of
  the language: Kuwahara washes, a lift toward the volume's PAPER (not
  white), pigment pooling at real colour borders, ink along COLOUR
  edges, one hatch direction in the shadows, granulation + tooth, and
  the painting thinning to bare paper at the frame margins.
- Where it lives: a CanvasLayer (layer 90, "PaintedPass", group
  `world_render`) INSIDE Background3D's SubViewport, above the locale's
  own PostProcess (layer 50) — it paints whatever the style pack left.
  Not the container's material: that slot is TripSync's.
- Godot will not route a built-in TEXTURE and a uniform sampler through
  the same function, nor two samplers with different hints/filters —
  "called more than once using both built-ins and uniform textures".
  A failed canvas shader draws SOLID WHITE, silently. The pass reads
  only `hint_screen_texture`; the test tool stacks it the same way.
- Edges in COLOUR, not brightness (red on grey is one brightness), over
  a 2.5 px reach and a high threshold: the locales' post bands light
  into rings, and a fine brightness test inked every ring. The brush
  warp must stay a whisper (0.25) on rooms — more bends banded light
  into marble (the diner's ceiling).
- Paper per volume register (Background3D.VOLUME_PAPER): vol 5 cool rag,
  vol 6 warm cream, vol 7 green-grey. The sheet now shows rooms painted;
  `contact_sheet.sh --raw` for geometry judging.


### 2026-10-02 · the painted hero (watercolour + ink over the 3D portraits)

- The Deck: "less plastic, more cartoon sketch, with watercolor vibe."
  Two halves, both needed: the Meshy materials go MATTE on load
  (roughness 1, no metal, specular 0.12 — the sheen lives in the
  material before any shader), and the container's `look` pass paints:
  Kuwahara washes (4 quadrants × 9 alpha-weighted taps — the flattest
  wins, so CG gradients become pigment areas with crisp borders), soft
  cel bands, a value lift toward the paper, pigment pooling where
  washes meet, fbm granulation + paper tooth, Sobel ink lines plus the
  silhouette, gapped by noise ("the pen lifts"), two-direction hatching
  in the shadows, a ragged bleed past the silhouette.
- Watercolour has no true black: lift the deepest values and let the
  paper show through them, or hair renders as a flat hole.
- Everything static — no boil, no per-frame noise (the same Deck asked
  for less motion). Grain is per pixel, not per frame.
- Mood moves the MEDIUM, not just the grade: sorrow runs wetter and
  paler (bleed up, ink down), anger inks harder and hatches deeper
  (fewer bands), joy is a bright clean wash. The mood's own red key
  already warms anger — its grade runs slightly cool or it floods orange.
- Judge it on the CONTACT SHEET's `__look_*` frames: the portrait
  container sits in its own SubViewport there, so the capture includes
  its material. The repo holds only seven old July hero GLBs (the real
  51 are on the Deck + Drive) — a local render is never the verdict.


### 2026-10-01 · the 3D heroes get a look (they were clean CG over a processed room)

- Each locale renders through its OWN post stack inside its viewport;
  anything composited over it in 2D (the CharLayer heroes) never sees
  that stack. A layer drawn over a processed image needs its own
  matched pass, or it reads as pasted on.
- The hero pass lives on the portrait's SubViewportContainer material
  (`portrait_demon_static.gdshader`, `look` uniform), beside the demon
  recipe (`strength`): fringe toward the frame edge, grade, bloom,
  grain, an inner + OUTER rim glow (alpha ring sampling — the halo is
  drawn outside the silhouette), vignette, a fade at the base. Driven
  per frame from Portrait3D (mood + the room's key/ambient), eased.
- A contact sheet that saves `get_viewport_texture()` captures the RAW
  render, never the container's shader. Judge the look from a window
  capture (`tools/PortraitLookTest.tscn` under xvfb-run).
- Mood grades stack with the mood's own 3D light: angry's key is
  already red, so the grade adds little warmth; clamp the summed
  temperature.


### 2026-09-11 · THE FEEDBACK · Minter trails without moving the picture

User direction: "the psychedelic visual layer to the visual novel
should include a feedback element ... ala Jeff Minter visualizers and
games." The bible had listed it as the missing half of the Minter
register since draft 1.

- **Feed back the LAYER'S LIGHT, not the picture.** Minter's feedback
  trails everything because in his work everything is emissive; here
  the picture is a photograph that rule 1 says must stay a photograph.
  So the buffer catches exactly two things — the bright part of the
  source, and the aura recomputed from its silhouettes in the
  register's hue — and the scene composites over it, sharp. A face
  never smears because a face was never in the buffer.
- **The source must be a TEXTURE, not the screen, or type smears.**
  A screen-space feedback layer in the VN would trail the dialogue
  box. Reading the background texture makes that impossible by
  construction, and it is the same reasoning that put the trip shader
  in texture mode there. The catch: the VN's `3d:` path sets
  `_bg.texture = null` and renders through a SubViewportContainer, so
  a rig bound to the TextureRect alone goes dark on most of the game.
  Register BOTH surfaces and take whichever is live.
- **Every feedback rate must be per-second × delta.** `decay` is
  `exp(-dt · rate)`, `zoom` and `spin` are rates × dt. A per-frame
  constant makes the wake four times longer on a 30 fps Deck than in
  a 120 fps editor, and you tune the wrong number for weeks.
- **Screen to accumulate, soft-roll to display.** Screen blend
  (`1 − (1−a)(1−b)`) inside the buffer is bounded, so a static
  highlight settles instead of running away to white. The display
  pass is `blend_add` — a trail is light — but tone-maps with
  `1 − e^(−b·soft)` FIRST, so the add can never contribute more than
  1 and there is no clipped edge (the draft-2 "add clips; screen
  rolls off" lesson, applied to a buffer).
- **Clamp the re-projection, do not wrap it.** A wrapped sample draws
  the top of the frame back in at the bottom, which reads as a glitch
  rather than as light.
- **An idle rig must cost nothing.** Both SubViewports sit at
  `UPDATE_DISABLED` until a surface is registered AND the dials are
  above zero; the write buffer takes `UPDATE_ONCE` per frame. Half
  resolution throughout — a wake wants to be soft anyway.


### 2026-07-20 · VN direction audit + the mood-shift-at-interludes pass

- **Audit direction density, not just correctness.** New tool
  `godot/tools/audit_vn_direction.py` validates every scene's
  `{"t":"bg","src":"3d:<preset>"}` against Background3D.CAMERA_PRESETS
  (0 broken across 145 scenes — the bg wiring is clean) AND flags
  FLAT scenes: >=40 nodes on <=1 backdrop with <=1 `[mood:]` cue.
  Eight surfaced; that list IS the direction-pass worklist.
- **Place mood shifts on the interlude beats.** A scene's own
  `{"t":"interlude"}` cards mark its structural turns. The empress
  scene (113 nodes, one `smoky_bar` mood) had interludes at "A
  flicker behind her eyes", "A kick", "Table 14" — three ready-made
  shift points. Prepend `[mood:X]` to the first `narrate` after each:
  dream_blur for the interior flicker, candlelight_low for the
  grounded beat, arcana_cool for Dean's entrance (the arcana-thread
  antagonist). Direction from the text's own scaffolding.
- **Only use moods already in the corpus.** `grep -ohE "\[mood:[a-z_]+\]"`
  over the scenes gives the 28 de-facto-valid moods — reuse those so
  a cue can't reference a mood the engine can't build. Same discipline
  as the gauntlet visitor look-derivation: author from the known set.


### 2026-07-13 · "wireframe nightmare" — neon-1.0 moods are NOT direction-safe

User verdict on ch1 + the tarot chapters: scenes "read as a wireframe
nightmare, not a real place." Root cause: a `[mood:]` whose `neon`
is 1.0 runs the neon-edge shader, which OUTLINES EVERY EDGE — the
literal wireframe look. When authoring VN scene direction that must
"read as a real place," use ONLY color-grade moods (neon 0, ascii 0).

- **BANNED as scene direction (neon 1.0 = wireframe):** `noir`,
  `bar_pendant_amber`, `chillwave`, `lithograph`, `ink_green`,
  `ink_blue`, `sunset`, `blueprint_red`, `high_contrast_bw`,
  `cel_shaded`, `linework`/`linework_overlay`/`linework_multiply`,
  `substrate_press`, `ice`, `debug_purple`, `texas_bleach_day`,
  `anime_motion`. Also ascii moods (`demoscene_ascii`,
  `psychedelic_substrate`, `precipice`, `substrate`, `3_47_am`).
  And any STYLE_PACK that RESOLVES to one (e.g. `bungalow_late`
  pointed its `mood` at `noir` — fixed to `night`). ALWAYS resolve a
  pack to its mood and check neon before using it as direction.
- **SAFE color-grade moods (neon 0, ascii 0) — the direction palette:**
  `raw`, `day_bright`, `morning_bright`, `dawn_warm`, `dusk`, `night`,
  `lunch`, `studio`, `macro_haze`, `dream_blur`, `motion_blur`,
  `silent_film_12/18/24`, `kitchen_practical`, `fluorescent_corridor`,
  `candlelight_low`, `tv_glow_blue`, `rain_interior`, `liminal_interior`,
  and the rebuilt subtle `arcana` / `arcana_cool` / `arcana_warm`.
- **`candlelight_low` NOT `memory_warm` / `bar_pendant_amber` for warm
  dim beats.** `memory_warm` and `bar_pendant_amber` are STYLE_PACKs
  whose lighting preset (`candlelight`, dir_mult 0.15) crushes dim
  sets to black (see the 2026-07-12 entry). `candlelight_low` is a
  MOOD (neon 0) that only grades colour — no Light3D change, no black.
- **Verify before authoring:** grep the mood in `MoodCycler.gd`, check
  `"neon"` and `"ascii"` are 0. A batch mechanical check:
  `[mood:X]` is safe iff MOODS[X] (or the mood its STYLE_PACK resolves
  to) has neon<1.0 AND ascii<0.5.

### 2026-09-24 · the keys did nothing: the quantiser floors the dark end

- **Raising a key does not rescue a black palette-mood frame.** The
  night mood changes no Light3D; demoscene_post quantises with
  `floor(col * palette_size) / palette_size` on the sRGB screen, so at
  palette 9 everything under 28/255 is 0. A dark-albedo set lit to a
  believable night sits there. The 2026-07-12 rule is the lever:
  scene ambient 1.0–1.8 (eight scenes lifted from 0.5–0.65).
- **The user's answer (same day): lift only the dark moods.**
  demoscene_post has `shadow_lift` (a gamma lift, col^(1/(1+lift)),
  applied BEFORE dither + quantise; 0 = off, byte-identical output).
  Set per mood in MOODS: night 0.6, 3_47_am 0.6, dusk 0.3 — tuned so a
  moonlit ~0.03 clears the first step of that mood's palette. Every
  other mood is untouched. A new dark mood gets its own shadow_lift;
  don't reach for scene ambient first.

### 2026-07-12 · the recurring "scene is black" antipattern

- **Never pair an establishing/clean pack with the `midnight`
  (dir_mult 0.6) or `candlelight` (0.15) lighting preset on a
  dark-albedo set.** Repeatedly shipped near-black chapters this way:
  cathedral (warehouse_nave/cathedral_workbench were candlelight/
  midnight), riverboat helm (riverboat_clean was midnight + ambient
  0.25). Fix = raw mood + `scene_default` lighting + ambient >= ~1.0.
  The diner survives dambrosios_3am (raw+midnight) ONLY because its
  ambient is 1.0 and it has many bright practicals — midnight is a
  beat lighting, not a baseline. Rule: clean packs use scene_default;
  bump the tscn ambient into the 1.0-1.8 range for sets whose vertex
  colours sit at 0.1-0.3 albedo (warehouses, night interiors).


### 2026-07-12 · establishing shots open CLEAN

- **A locale's default_style_pack IS the establishing look — never
  point it at an edge/ascii/press mood.** The bungalow opened on
  `linework` (Sobel edge-detect, neon=1.0) and the riverboat on
  `lithograph` (3-color + scanline 0.6); the user read both as "a
  weird effect, always." The diner's `raw` (palette-quantize only,
  every distortion 0) is the one that read as normal. Fix: clean
  packs (cathedral_clean / bungalow_clean / riverboat_clean /
  kitchen_clean), all `raw` mood + a warm lighting preset, set as
  each locale's default. Stylized moods stay reachable via [mood:]
  mid-scene and the F-key strata — they're beats, not the baseline.


### 2026-06-14 · spinning up this playbook

Split off from `_3D_MODELING_PLAYBOOK.md` once the shader/visual
lessons exceeded 8 distinct rules. Per the CLAUDE.md cadence:
"When a new domain accumulates ≥ 5 distinct lessons, spin up a
playbook for it." Captured here:

- screen-space shaders only (user directive)
- post-process stack ordering matters
- Label3D for legible text, procedural geometry for stylized text
- scene_blend warmth threshold for lithograph-style backgrounds
- ascii_directional per-cell strokes don't connect — use neon_edge
  for continuous outlines
- each mood needs an intended effect, not dial-tweaks of another
- the active shader + mood inventories live IN THIS DOC, not in
  scattered code comments
- particles deferred until static geometry is shipped

### 2026-06-14 · mono-with-red lithograph ASCII mode

The "look" the user has been driving toward all session is now
clearly defined: **solid black background · visible edges drawn as
near-approximate ASCII characters in white · density characters in
the brightness ramp creating a halftone-gray look for shadows · red
glyphs ONLY for specifically tagged items (sign text, booth red,
neon hotspots)**. Implemented as a new mode in `ascii_directional`:

```glsl
uniform bool mono_with_red = false;
uniform vec4 mono_white, mono_red;
uniform float red_threshold;

if (mono_with_red) {
    float red_dom = scene.r - max(scene.g, scene.b);
    line = (red_dom > red_threshold) ? mono_red : mono_white;
}
```

Driven by the `blueprint_red` mood preset (`dir_mono_red: true`,
`dir_fill: Color(0,0,0,1)`). Density ramp characters (`· ░ ▒ ▓`)
provide the halftone-gray gradient on non-edge cells, all in
mono_white. Tagged items naturally render red because their scene
color is red-dominant (sign Label3D modulate red, booth materials
COL_RED).

Lessons learned:

- **For two-colour stylization, snap the color choice per cell**
  rather than `tint_from_scene` (which produces a noisy multi-hue
  result). `r - max(g,b) > threshold` is a robust "is this red?"
  test that ignores warm-yellow lights.
- **Set the starting mood to the one you're tuning** while iterating.
  `current_index = 7` in MoodCycler so the user sees blueprint_red
  on scene-load instead of cycling through 7 moods first.
- **Dim the scene's directional and ambient light** before judging
  any ASCII mood. A sunlit Standard material reads as 100% white
  everywhere, killing the edge-detection contrast that drives the
  ASCII glyph choices. Reduced Sun energy 1.6 → 0.45, ambient 1.1
  → 0.35, background near-black for the lithograph look.

### 2026-06-14 · Label3D rotation via explicit basis, not Euler

Three iterations of Euler `Vector3` rotations for `Label3D` placement
on sign panels all produced wrong orientations:

- Pole sign N face (face +Y): `Vector3(-PI/2, 0, 0)` made the label
  face +Y but with up = world -Z (upside down).
- Pole sign S face (face -Y): worked accidentally.
- Boat sign (face -X): `Vector3(0, -PI/2, 0)` made the label face
  -X but with text running VERTICALLY along Z (90° rotated).

Root cause: Euler-angle rotations don't preserve "up" — applying a
single-axis rotation around X or Y rotates the up vector too, and
since Godot's `Node3D.rotation` is YXZ order, multi-axis combinations
introduce hard-to-predict twist.

Rule: **for a panel-mounted label, build the basis explicitly from a
forward direction + world-up**:

```gdscript
var fwd: Vector3 = face_normal.normalized()
var world_up := Vector3(0, 0, 1)
if abs(fwd.dot(world_up)) > 0.95:
    world_up = Vector3(0, 1, 0)
var right: Vector3 = world_up.cross(fwd).normalized()
var up: Vector3 = fwd.cross(right).normalized()
label.global_transform = Transform3D(Basis(right, up, fwd), pos)
```

This guarantees `+Z` faces the camera-facing normal, `+Y` is upright,
and `+X` is horizontal text-reading direction — for any panel
orientation. No Euler-order surprises.

### 2026-06-14 · multi-scale ASCII + linework mood + Y-up bug

Three rolled-up lessons from late-evening iteration on the look:

- **The "multi-pass" effect inside one shader.** User asked for
  "multiple rendering passes with different shaders, capturing
  geometry and edges lit by the camera as visible, and also the
  deep black and far off details." Instead of stacking more
  ColorRect layers (which double the bandwidth and complicate the
  stack ordering), the existing `ascii_directional` now does the
  multi-pass effect via three concentric sample rings INSIDE one
  fragment shader:
    Ring 1 (immediate N/S/E/W neighbors) → fine edges (`│ ─ ┌ ┐ └ ┘`)
    Ring 1 diagonals (NE/NW/SE/SW)        → `╱` or `╲`
    Ring 2 (2-cell distant)                → faint dot for distant silhouettes
    Plus the cell's own brightness via a logarithmic density ramp
    (`· ░ ▒ ▓`) starting at 0.02 so even deep shadows register.
  13 texture taps per cell; still cheap.

- **"Edges only" already had a tool — neon_edge.** User asked
  "is there a way to render the scene so only visible edges of
  geometry are pronounced and visible?" The answer was a new
  MOOD using the existing `neon_edge.gdshader`:
  `neon: 1.0, neon_thresh: 0.025, neon_low/high: pure black,
  neon_edge: near-white, neon_grad: 0` → pure ink linework, no
  fill, no halftone. Added as `linework` mood and set as the
  default boot mood so the user sees it on scene load.

- **Y-up vs Z-up bit us THREE times in one session.** The Blender
  build script writes Z-up; Godot runtime is Y-up. Any face-normal
  vector passed from Blender-frame code into Godot runtime code
  (e.g. `_attach_sign_label(panel, face_normal=...)`) MUST be
  remapped: `(x_b, y_b, z_b) → (x_b, z_b, -y_b)`. The Label3D
  basis-from-forward-and-up helper also needs `world_up = (0,1,0)`
  not `(0,0,1)`. Symptom of the bug: text rotated 90° around the
  panel's face axis, reading vertically instead of horizontally.
  Locked down in `_3D_MODELING_PLAYBOOK.md` "Coordinate frame"
  section as a top-of-playbook MUST-READ.

### 2026-06-14 · the lithograph recipe (saturation-gated bleed)

After ~10 iterations tuning the riverfront vs the vol5 Dante
D'Ambrosio's concept-art reference, the working recipe for a
"lithograph illustration on screen" look is locked:

```
neon_edge as the visible foundation:
  strength = 1.0
  edge_threshold ≈ 0.010   (low — catches every plank/spindle/seam)
  edge_glow ≈ 0.10         (tight bloom, crisp lines)
  fill_low = fill_high = pure black
  fill_gradient = 0

scene_blend > 0 ENABLED but THREE GATES filter what bleeds:
  bleed_lo / bleed_hi    ≈ (0.82, 0.96)   brightness gate
  sat_bleed = true
  sat_lo / sat_hi        ≈ (0.50, 0.68)   saturation gate
  scene_blend            ≈ 0.55           overall bleed strength
```

Why saturation matters: brightness alone can't tell
"lit cream wall at 0.95 max channel" from "saturated sign red at
0.98." Both clear the brightness gate; only the second has the
high-saturation that the sat gate enforces. Saturation
= (max - min) / max. Cream walls sit around 0.20 because their R,G,B
stay roughly equal even when lit; sign red is 0.82; lit windows
0.59; warm bulbs 0.64.

For "lithograph + ASCII halftone" (blueprint_red), add the ASCII
layer LIGHTLY on top:
  dir_ascii ≈ 0.40   (subtle halftone where surfaces are bright)
  dir_mono_red = true (white glyphs everywhere except saturated red)
  dir_red_thresh ≈ 0.32 (warm bulbs render WHITE; only sign reaches red)

Kill CRT artifacts in lithograph moods:
  aberration = 0.0         (no R/B fringing — clean print look)
  dither ≈ 0.01            (minimal — ink doesn't dither)
  palette ≈ 16             (wide enough to avoid colour banding on
                            bleed-through reds — the reference is
                            a CLEAN print, not a tight palette)

### 2026-06-14 · Lobster for D'Ambrosio's signage

The default Godot sans-serif was the wrong material for the
boat-life signage all along. Lobster (Pablo Impallari, OFL-licensed,
Italian-designed thick brush script) is the canonical cursive for
the D'Ambrosio's sign — both the parking-lot pole and the boat-top
marquee.

Lives at `godot/resources/fonts/Lobster-Regular.ttf`. Loaded by
LocaleSetup as `const CURSIVE_FONT = preload(...)` and assigned to
every D'Ambrosio's panel Label3D.

When sourcing a font from Google Fonts for a similar use:

- The OFL fonts mirror at `github.com/google/fonts/raw/main/ofl/<name>/<name>-Regular.ttf`
  is fetchable directly via curl.
- Pull the `OFL.txt` next to it so attribution stays clean.
- Lobster's strokes run ~25% wider per char than Godot's default
  sans — drop `pixel_size` (and bump `font_size`/`outline_size`) so
  the cursive still fits the panel boundaries. For a panel ≈ 6.4m
  wide × 2m tall, `font_size = 128`, `pixel_size = 0.008`,
  `outline_size = 10` puts "D'Ambrosio's" tight inside the panel.

Other appropriate alternatives if Lobster doesn't fit a future
sign: Pinyon Script (1880s copperplate elegant — fits steamboat
era), Parisienne (French brush, lighter), Allura (elegant
copperplate), Sacramento (modern handwritten).

### 2026-06-14 · cell shaders MUST be a true identity at strength = 0

- **The big invisible bug.** Every mood except a handful (substrate,
  psychedelic_substrate, lightshow_extreme) looked uniformly chunky —
  ~10 px cells stamped over the whole frame, including pure sky and
  even the `raw` mood. Spent a long detour chasing window stretch and
  filter_nearest before realising the cells were perfectly uniform
  and not following geometry → it had to be a cell-based shader,
  not edge detection.
- **The culprit.** `ascii_render.gdshader` was sampling SCREEN_TEXTURE
  at the *cell centre* and binding that single sample to both the
  glyph-density input AND the scene that `mix(scene, ascii, strength)`
  blends against. At `strength = 0` the shader is supposed to be a
  no-op, but it was instead emitting the cell-centre colour for every
  fragment inside the cell — a uniform 10 px quantization grid baked
  into the entire chain.
- **The fix.** Split the two samples cleanly. Per-fragment `SCREEN_UV`
  sample for the passthrough scene (true identity at strength 0).
  Cell-centre sample stays for glyph density and tint-from-scene
  foreground only. Every cell-based shader in the chain now has to
  be audited the same way: `motion_ascii`, `starscape`, and
  `ascii_directional` were already per-fragment for passthrough;
  `ascii_render` was the lone offender.
- **Rule.** When a post-process shader sits permanently in the chain
  and is gated by a `strength` uniform, the `strength = 0` path MUST
  read SCREEN_TEXTURE at SCREEN_UV per fragment — never at a
  quantized cell centre. Cell-aligned samples are fine for the
  STYLIZED branch (`ascii`, `line`, etc.) but the passthrough has to
  pass through pixel-perfect or it pollutes every mood that "isn't
  using" the shader.

### 2026-06-14 · neon_edge blend modes for "see the world underneath"

- **Why.** The lithograph family (`linework`, `blueprint_red`,
  `noir`, etc.) replaces the scene entirely with bleach-white edges
  on pure black — beautiful for the press-art look but it crushes
  the world detail the user wants to read.
- **What we added.** `blend_mode` uniform on `neon_edge.gdshader`:
  `0 = REPLACE` (classic, current behaviour), `1 = MULTIPLY`
  (stylization darkens scene, world detail visible through tint),
  `2 = OVERLAY` (Photoshop overlay; high contrast + tint),
  `3 = SCREEN` (additive-light blend), `4 = ADD` (preserves scene,
  adds stylization brightness on top).
- **Sibling mood pattern.** Rather than parameterise every mood
  with a blend-mode key, ship `linework_overlay` and
  `linework_multiply` as their own presets at the front of the
  strata. F3 / RMB-look cycles surface them naturally. Future
  passes (red/blue/green) can spawn the same `_overlay`/`_multiply`
  siblings cheaply by copying the base preset and changing
  `neon_blend_mode`.
- **Rule.** Adding a new blend mode is preset-cheap, not shader-
  cheap. Bake new modes into `neon_edge.gdshader`, expose via a
  single `blend_mode` int uniform, then spawn variant moods. Don't
  rebuild the chain.

### 2026-06-14 · F9/F10/F11/F12 sub-toggles · style packs · sky lerp

- **The "make it more subtle" debate.** User wanted overlay/multiply
  blend modes to let the raw scene show through. Their first
  instinct was a "swap source/target" toggle. Math: multiply,
  screen, and add are commutative — swap doesn't change the
  picture. Only overlay is asymmetric (becomes hard light). The
  user's actual want was "raw dominates, effect subtle on top." The
  right lever is a strength dial, not a math flip. Shipped F10 as a
  `BLEND_AMOUNTS = [1.0, 0.6, 0.3, 0.15]` cycle multiplier on the
  neon_edge layer's `strength` uniform. The picture now reads as
  raw scene plus a hint of ink.
- **Rule.** Before adding a blend-math toggle, identify whether the
  user wants asymmetric behaviour or whether they want LESS of an
  effect. Commutative blends never benefit from source/target swap.
- **Sub-toggles compose.** F9 (blend mode), F10 (blend amount), F11
  (lighting), F12 (style pack) all persist across F3 / RMB strata
  cycling. The HUD label appends each active override
  (`MOOD · linework (F3)  · blend=overlay (F9)  · amt=30% (F10)
  · light=blue_hour (F11)`) so the user can read the full visual
  state at a glance. Style packs (F12) are a curated bundle of
  mood + lighting + blend overrides for snapping to a per-location
  identity in one tap; manual sub-toggles still work on top.
- **Smooth time-of-day transitions.** Snapping between lighting
  presets feels broken; lerping over ~1.2 s with `smoothstep` ease
  reads as natural cross-fade. Pattern:
  1. Store `_light_lerp_source` (snapshot of current preset) and
     `_light_lerp_target` (new preset). On chained cycles,
     `source = previous target` so continuity holds.
  2. Each frame advance `_light_lerp_t = min(1.0, t + dt / DUR)`.
  3. `_apply_lighting_blended(src, dst, smoothstep(t))` lerps
     every animatable field (dir_mult, practical_mult, tint colour,
     tint_mix, sun pitch/yaw, ambient colour/energy, fog colour,
     sky_top, sky_horizon, sky_energy).
  Rule: any "transition between two named visual states" wants this
  same shape — NEVER snap on a frame, ALWAYS interpolate over time.

### 2026-06-14 · ProceduralSkyMaterial works in gl_compatibility

- **What we did.** Replaced the WorldEnvironment's flat
  `background_color` with `background_mode = 2` (Sky) and a
  `ProceduralSkyMaterial` sub-resource carrying `sky_top_color`,
  `sky_horizon_color`, `sky_energy_multiplier`, `ground_*`. Per
  lighting preset we lerp those colours/energies live, so day
  cycles from indigo-top + faint-horizon midnight → cyan-top +
  white-horizon midday with the sun directional pitching from -28°
  (under horizon) up to -82° (overhead).
- **Renderer constraint.** `ProceduralSkyMaterial` works under
  `renderer/rendering_method="gl_compatibility"`. `PhysicalSkyMaterial`
  does NOT. Stick with procedural unless we flip to Forward+.
- **glow_enabled is a no-op in gl_compatibility.** The Environment
  exposes the property but the Compatibility renderer ignores it.
  Setting it costs nothing — it'll just kick in if we ever switch.
  Don't promise bloom-driven visible-lamp glow without the
  renderer swap (Forward+ on Steam Deck handles this fine).
- **Rule.** Whenever adding sky / glow / SSAO / SSR, FIRST check
  whether the project's renderer supports the feature. List of
  Compatibility-mode unsupported features: SSAO, SSR, SDFGI,
  PhysicalSky, glow/bloom, screen-space refraction. Volumetric
  fog is restricted too. Procedural sky, basic fog, omni/spot
  lights, directional with shadow, MSAA — all fine.

### 2026-06-14 · time-of-day requires light category split

- **What broke.** First-pass time-of-day toggle just multiplied
  every cached `Light3D.light_energy` by an `energy_mult`. On the
  riverfront night scene that gave "less dark midday" instead of
  daylight — directional keys at 0.32 × 1.8 = 0.58 is still night.
  Worse, the sodium street lamps at 1.6 × 1.8 = 2.88 stayed
  blazing-on at midday.
- **The fix.** At light-collect time, sort nodes into TWO arrays:
  `_directional_lights` (sun/moon/key/fill/back) and
  `_practical_lights` (omni/spot — fixtures, lamps, bulbs). Each
  lighting preset then carries TWO scalars: `dir_mult` (8-18 for
  daytime, 0.3-0.6 for night) and `practical_mult` (0 for midday,
  1.4 for night when lamps are pumped up). Picture instantly
  flipped from "barely-less-dark" to "actually daylight" /
  "actually night."
- **Sun rotation.** Per preset, `sun_pitch_deg` and `sun_yaw_deg`
  override the KEY directional's rotation. Match the key by
  `_Key`-suffix naming (`Moon_Key` in vol5); fall back to the
  first DirectionalLight3D. Fill/back keep their cached rotations
  so the three-light cinematography geometry isn't disturbed.
  Pitch ranges: -82° (high noon), -55° (storm overhead), -12°
  (golden hour low west), -3° (blue hour just below horizon),
  -28° (deep night). Shadows actually arc with the sun.
- **Ambient becomes absolute, not multiplied.** A night-scaled
  base ambient of 0.50 capped daytime even with an `ambient_mult`
  of 1.6. New preset structure: `ambient_color` (Color) and
  `ambient_energy` (float, absolute; -1.0 = "keep cached base").
  Daytime ambient hits 2.4 sky-blue without fighting the night
  baseline.
- **Lights-owned-by-other-system rule.** `lightshow_extreme` mood
  already drives every Light3D from audio. The time-of-day apply
  function early-returns when the active mood is
  `lightshow_extreme`. When the user cycles OUT of that mood, the
  `_last_lightshow_active` latch fires `_apply_lighting()` again
  with the current F11 selection so the visualizer doesn't strand
  the lights.

### 2026-06-17 · Riverfront shader stack as the canonical baseline

- **Every new locale gets the full 8-shader riverfront stack as
  starting baseline, not a subset.** The diner and cathedral
  initially shipped with only `Mat_Ascii` + `Mat_Post` (2 quads).
  When the user ran them, the mood cycler had only 2 shaders to
  modulate so most moods were no-ops — the cathedral looked dead,
  diner looked flat. Porting the full riverfront set (Neon /
  DirAscii / Ascii / Starscape / Motion / Blur / Post / OldFilm +
  BackBufferCopies between each + 21-entry `mood_strata` array)
  restored every mood's visual range. **Rule:** when a new
  `*.tscn` adds a PostProcess CanvasLayer, copy the riverfront
  stack verbatim. Per-scene customisation lives in the DebugMenu,
  not in different stacks per scene.

- **Advanced mood/shader/lighting controls go in the DebugMenu
  going forward.** Per user direction: "the advanced mood/shaders/
  lighting need to be in the debug menu going forward. I'll relay
  instructions for scenes when we are putting those together in
  the future." So the per-scene PostProcess tree is always the
  same full stack; the scene-specific dialed-in defaults are set
  via DebugMenu state at runtime, not hard-coded in `*.tscn`.

- **Picture windows + shader linework looks great together but
  needs the opening to be EMPTY.** Linework / motion-ascii moods
  only ascii-ify the visible scene; if a blue glass slab covers
  the window opening, the linework just outlines the slab, not
  the bayou beyond. Removing the glass slab and leaving only the
  brass mullions = linework + ASCII traces the cypress trees and
  far refinery silhouette through the window. Big visual win.

- **HUD CanvasLayers must be in the `'ui'` group for F4 hiding.**
  The diner and cathedral HUD layers were missing the
  `groups=["ui"]` annotation; F4 still walked the tree and hit
  them, but adding the group makes the intent explicit and
  matches the riverfront pattern. **Rule:** every HUD CanvasLayer
  in a `*.tscn` carries `groups=["ui"]`.

### 2026-07-09 · slowstick look pass · demoscene_post as house language

- **Slowsticks render modern; retro cosplay is banned.** User
  directive: slowsticks are tech from an alternate universe —
  they never had our timeline's hardware limits and must not
  fake them. All hand-drawn CRT-scanline ColorRect loops were
  stripped from Earthman Chronicles (7 files). **Rule:** period
  flavor comes from palette/composition/type (each studio's
  design culture), never from simulated hardware failure. Full
  doctrine: `lore/_SLOWSTICK_AESTHETIC_BIBLE.md`.
- **One shader, per-studio presets — never per-host uniforms.**
  `SlowstickLook.apply(host, preset)` (estuary_3/SlowstickLook.gd)
  adds a layer-80 `"world_render"` CanvasLayer running
  demoscene_post with a named preset (oneironautics ·
  rocha_faire · astro_cortex · ranch · shelf). This keeps every
  stick in the same post-process language as TAROT GAUNTLET /
  COMMUNITY PLANNED while giving each studio a distinct material
  feel. New studios extend PRESETS; nobody sets uniforms inline.
- **The look layer must not eat input.** The full-rect ColorRect
  carries `MOUSE_FILTER_IGNORE`; without it every slowstick
  button dies silently under the overlay.
- **Deck type floor.** 309 `add_theme_font_size_override` calls
  across fey_faire / earthman_chronicles / sams_summer_shifts
  raised via BUMP map {8→12 … 16→20}. **Rule:** no slowstick font
  below 12; body text 14–16.
- **Regex-anchored patch scripts: assert per-file, expect drift.**
  The wiring script's `add_to_group("ui")\n` anchor missed
  SlowstockShelf because that line carries a trailing comment
  (`# F4 compliance`). A mid-script assert aborted the LATER
  steps too. **Rule:** when batch-patching, run each step
  independent of the others' asserts, and anchor on the loosest
  unique substring, not on exact line shape.

### 2026-09-07 · THE TRIP · a global music-synced layer (draft 1)

- **A project-wide layer lives in an autoload, not in 124 tscns.**
  "Running through the game at all times" means every locale walk,
  every slowstick, the menu, and the VN. The scene PostProcess
  stacks are per-tscn; the one place that spans them all is an
  autoload CanvasLayer. TripSync owns a layer-60 CanvasLayer (above
  PostProcess at 50 — so it sees the quantized/dithered picture and
  its rainbow lines stay smooth on top — below the slowstick look
  at 80 and HUD at 100). CanvasLayer boundaries give the screen
  copy for free (SlowstickLook proved it; no BackBufferCopy needed).
- **One shader, two mounts.** A screen-reading ColorRect cannot
  tell dialogue text from geometry. For the VN the same shader runs
  in texture mode (`use_screen = false`, reads TEXTURE) as the
  material on the background TextureRect and the 3D
  SubViewportContainer, and GameEngine joins `"trip_local"` so the
  global layer hides. Rule: any surface that must keep text clean
  joins `trip_local` and calls `TripSync.attach(item)` on its
  backgrounds. In texture mode carry the vertex colour through a
  varying — fragment `COLOR` already has TEXTURE folded in, so
  `result * COLOR` applies the texture twice.
- **"Realism but trippy" = mask by edge density.** The warp and the
  hue drift are multiplied by `1 − density` (a wide Sobel); the
  aura by the thin Sobel. Flat stretches breathe and drift, edges
  (and any text under the global layer) stay pin-sharp. The hue
  rotation is a YIQ rotation clamped to ±0.62 rad — colours breathe,
  a wall never turns green.
- **Analyze the BGM bus, auto-gain it, detect beats on the lows.**
  AudioMgr already keeps a spectrum analyzer on BGM; TripSync reuses
  it (attaches one if missing). Eight log bands 40 Hz–9 kHz with a
  +55%/band tilt (the highs carry a fraction of the amplitude), a
  slow-sinking loudness ceiling for the gain, asymmetric smoothing
  (rise 0.55, fall 0.14). Beats: low band over 1.32× its ~1 s
  running average, 220 ms refractory; median of the last eight
  inter-beat intervals is the tempo that locks `beat_phase` /
  `bar_phase`. Silence for 1.5 s → an idle breath (energy ~0.2 LFO)
  so the layer never reads dead. InGameMusicPlayer moved from Master
  to the BGM bus so user-dropped tracks feed the same analyzer.
- **Draft-1 caveat.** Not one frame has been seen on the Deck; every
  threshold above was set blind. Draft 2 is a taste pass with the
  PSYCHEDELIA slider, then per-mood and per-surface scaling.
- **Registers, same day.** The user gave each pillar a SOUND
  (arcade / sludge / wall of sound / Minter) and the look followed:
  `TripSync.REGISTERS` holds five dial sets with a per-register
  palette function in the shader (`aura_color`), sparks, photocopy
  grain, a cabinet power dip, the Minter thump, and a per-register
  `pulse_decay` — the single number that most changes how a pillar
  feels on the beat. Hosts push a register with themselves as owner
  and it pops when they leave the tree. Doctrine + game-grammar
  queue: `lore/_PSYCHEDELIC_DESIGN_BIBLE.md`.

### 2026-09-07 · THE TRIP draft 2 · the motion rule

- **Never displace the picture to a continuous audio signal.** The
  Deck verdict on draft 1's few-pixel flat warp + beat ripple +
  zoom thump was "mostly nausea inducing." Post-process effects
  that MOVE pixels (warp, ripple, zoom, chroma split, screen shake)
  are motion-sickness triggers when they are involuntary and
  continuous; brightness flicker is a photosensitivity trigger.
  THE TRIP is now colour + light on a still image — see
  `_PSYCHEDELIC_DESIGN_BIBLE.md` rule 0. Apply the same test to any
  future screen-space effect: if it moves the frame, it is a
  gated beat of seconds, not a running layer.
- **Edge detection above demoscene_post reads the dither.** Any
  Sobel that runs AFTER the quantize/dither pass sees the Bayer
  matrix as edges. Average three sample scales and raise the floor
  (or run the Sobel below the dither, as neon_edge does).
- **Screen-blend additive light.** `col += glow` clips; `1 − (1−col)
  (1−glow)` rolls off. Use screen for any aura/bloom laid over a
  lit scene.

### 2027-01-01 · A shader one script patches and everybody edits

- **Patch at a named line, never at "the first brace after".** CityLights.gd puts a few lines into a copy of
  `painted_set.gdshader` (the painted blocks sink where a landmark stands). It looked for the first `}` after
  `void vertex()`. On Dec 31 that function got an `if` inside an `if`, the lines landed in the inner one, and the whole
  clearing stopped: no error, no warning, every test that only asked "does it compile" green. Andy found it: a painted
  building over half of Frog Knows Best. Now the shader has `//@city head / vertex / fragment / energy / paint` lines, and a
  missing one is a `push_error`. Do the same for any shader that is patched from code.
- **"Can it be seen" is a number, so measure it.** `tools/CityCheck.tscn` draws each LOOK stop twice, once with the place in
  one flat colour, once with the same colour through everything, and compares the counts: 25 stops in under a minute.
  Before the fix 5 stops were under 40 in 100, one of them 0. Run it after any change to the city, its shader or its set.
- **After a camera rule changes, go to every stop again.** On Dec 25 the distance of all stops was changed and only some were
  looked at. The one nobody looked at is the one he opened.
- **Clear the line from the camera that looks, not from a camera you imagine.** The blocks were lowered for somebody at the
  front of the table; the stops look from the side. Each look now lowers what stands in its own line, and whatever is so near
  to the lens that it would only be a wall.

### TEMPLATE for next session

```markdown
### YYYY-MM-DD · <session focus>

- **<headline lesson>.** <one-sentence summary of what went wrong /
  what we learned, plus the rule that came out of it>.
- ...
```
