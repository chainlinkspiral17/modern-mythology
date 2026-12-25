# Hero Studio (was: Hero GLB Uploader)

One page that walks a roster entry through the whole 3D pipeline:

```
roster prompt ──► concept image (Google Gemini/Imagen, Runway, or OpenAI GPT Image) ──► Meshy image-to-3D ──► GLB at the canonical path
                  + optional side/back views (multi-image-to-3d)              heroes/ · demons/ · props/
```

The page is a front-end for `godot/tools/meshy_pipeline.py`. The roster
of **every VN character, demon slot and hero prop** lives in
`godot/tools/meshy_roster.json` — that file is the single source of
truth for names, canonical filenames, speaker keys and prompts.

## Run it (Steam Deck)

Keys go in gitignored files next to the script (or env vars). Only the
providers you use need a key. Paste them interactively — this prompts
for each one with hidden input, saves it, and tests it:

```bash
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/meshy_pipeline.py keys
```

(Do not `echo 'msy_...'` a placeholder into the file — `doctor` will
call that out as "not a key".)

Or paste them in the page: **KEYS** (top right) saves each key to those
files and tests it with one cheap authenticated call. To check from the
terminal (where each key was found, masked, and whether the provider
accepts it):

```bash
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/meshy_pipeline.py doctor
```

Common reasons a key "doesn't work":

- **Wrong kind of key.** Google needs a *Gemini API* key from
  <https://aistudio.google.com/apikey> (starts with `AIza`), not a
  Google Cloud service-account JSON or an OAuth client. Runway needs a
  *dev API* key from <https://dev.runwayml.com> (`key_…`), not the
  web-app login. OpenAI needs an *API* key from
  <https://platform.openai.com/api-keys> (`sk-…`), not a ChatGPT
  subscription; GPT Image models may also require the organization to
  be verified (platform.openai.com/settings/organization/general) —
  the key test says so. It is the same `godot/tools/.openai_key` the
  comic tool reads. Meshy keys come from <https://www.meshy.ai/api>
  (`msy_…`).
- **Pasted with decoration.** Quotes, `export NAME=…`, a `Bearer `
  prefix, CRLF or a BOM are all stripped automatically now.
- **Env var shadows the file.** If `MESHY_API_KEY` (etc.) is exported in
  the shell that runs the server, it wins over the file; `doctor` shows
  which one is being used.
- **File in the wrong place.** The files live next to the script:
  `godot/tools/.google_key`, `.runway_key`, `.meshy_key` — relative to
  the repo root, not your home directory.
- **No credits / not enabled.** `doctor` reports the credit balance
  (Meshy, Runway) or a 4xx from the provider with the reason.

Start the runner and open the page:

```bash
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/meshy_pipeline.py serve
```

→ <http://127.0.0.1:8765/hero_uploader/>. Header dots show which keys
were found. Stdlib only, no pip installs.

## Where the prompts come from

Image generation is grounded in the story text. Each roster entry
carries `canon`: verbatim sentences from the scene scripts
(`godot/resources/scenes/vol*/*.json`), the gauntlet data and the lore
that describe how the character or object looks. When quotes exist
they ARE the description sent to the image model ("The story describes
Sam Miller like this: …"); the hand-written `prompt` is only a fallback
for entries the text never describes (the page marks those *no canon*),
or extra direction if you tick *append*. Runway's 1000-character
prompt cap is respected automatically (short preamble, quotes trimmed
at a sentence boundary).

To find candidate quotes for an entry from the text:

```bash
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/meshy_canon.py sam_miller
```

`meshy_canon.py --write` stores candidates for entries that have none;
it is a keyword heuristic and over-collects, so read what it found
before spending credits. `--report` lists who still has nothing.

## Looks — one person, more than one model (2026-09-26)

The narratives run long: vol5 to vol6 is nine years (Maya is 7, then
16), vol6 is a summer with pads, jerseys, scrubs and Sunday shirts,
vol7 is the 2050s. One GLB per person is not enough, so a roster entry
can be a **look** of another: it carries `base` (the hero it is a look
of) and `look` `{label, vols, when}`, and has its own slug, concept
image and GLB like any entry. The base lists its looks under `looks`,
and the page files them under it with a `↳ label` chip. The first set,
the ones the scenes actually stage: Maya at 7, Miriam nine years on,
Ben in practice pads and in the TE-1 jersey, Anita in scrubs, Coach K
at home. Entries marked *sparse* have a look proposed where canon
says little — read `notes` and edit before spending credits.

Routing (CharLayer reads the roster at start): a look's own `keys`
route the scenes that name it (`maya_kid`, `maya_age_7` → the age-7
model), and a BARE key routes to a look when the current scene falls
inside the look's `vols` — narrowed to its `scenes` (scene ids) when
given, because a costume is a scene, not a volume: `miriam` in vol6
is `miriam_2025.glb`; `ben` in `vol6_ch13_two_a_days` is the pads, in
`vol6_ch22_vinton` the TE-1 jersey. A look whose GLB is not built yet
falls through to the base model.

## Workflow in the page

1. **Pick** a character / prop on the left (filter by kind, volume,
   state; search by name, slug, key or tag).
2. **Description from the text** — the canon quotes are shown (with
   their sources) and editable per run; the style preamble for the kind
   (A-pose, flat grey background, etc.) is added automatically. Expand
   *full prompt as sent* to see exactly what the runner will send,
   including the Runway character count.
3. **Generate image** — choose provider (Google, Runway, OpenAI) + model + aspect
   (+ quality for OpenAI: low / medium / high) + how many
   candidates. Tick *side + back views* to also render a profile and a
   back view from the chosen front (Gemini image models, OpenAI GPT
   Image through its edits endpoint, or Runway with a
   reference; Imagen can't take references). Candidates appear as
   thumbnails; click one to make it the chosen `front.png` / `side.png`
   / `back.png`. *Upload my own image* uses a hand-picked reference
   instead.
4. **Make 3D** — Meshy settings (standard vs smart-topology, textured
   PBR vs draft, texture resolution, pose). *Use side + back* sends all
   chosen views to `multi-image-to-3d`. The GLB is downloaded straight to
   `godot/assets/3d/characters/heroes/<file>` (or `demons/`, `props/`)
   and shows up in the viewer.

   **Budgets (2026-10-27).** Every model has a budget class, in
   `meshy_roster.json` → `budgets`: `hero` and `demon` by kind, and a prop by its
   `tier` (`small`, `medium` or `large`). The Meshy settings start from the
   class, and the page remembers your changes per class. The line under them
   shows what is asked, what slim installs, and an estimate of disk and video
   memory, or the measured file once it is installed.

   | class | asked of Meshy | installed (slim) | per model, disk / video memory |
   |---|---|---|---|
   | character | standard, 4k, PBR | 120k triangles, 2048 px, 3 maps | ~24 / ~13 MB |
   | prop · small (hand-held) | smart-topology 4k triangles, 2k, base colour | 4k triangles, 1024 px, 1 map | ~1.3 / ~0.8 MB |
   | prop · medium (furniture, animals in close shots) | smart-topology 10k, 2k, base colour | 10k triangles, 1024 px, 1 map | ~1.8 / ~1.0 MB |
   | prop · large (vehicles) | smart-topology 15k, 2k, PBR | 15k triangles, 1024 px, 3 maps | ~4.8 / ~2.7 MB |

   Props below large carry no PBR: HeroProp mattes them (metal 0), so their
   metallic and roughness maps would be paid for and thrown away. With *use
   side + back*, a low-poly class asks Meshy to remesh to the same polycount,
   because multi-image has no smart-topology. `meshy_pipeline.py budget` prints
   the totals and the sets that load the most at once. A prop's tier is a selector on the
   budget line; it writes the roster (SAVE commits it). `audit/prop_budget_audit.py`
   holds every set to it: each placed prop has an entry, a tier big enough for its
   placed size, and the set's props stay under two characters' video memory.
5. **Install / commit** — you can still drag any `.glb` onto the drop
   zone to install it under the canonical name (from Mixamo, RPM, the
   Meshy web app…). The page prints the git command to paste.
6. **Batch** — *batch command for this filter* prints a one-line
   `meshy_pipeline.py run …` for every visible entry, for overnight runs.

Jobs run one at a time in the runner; the Jobs panel tails their logs.

## CLI equivalents

```bash
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/meshy_pipeline.py list
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/meshy_pipeline.py run frasier_temple --provider google --multiview --texture
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/meshy_pipeline.py run demon --provider runway --model gen4_image --no-texture
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/meshy_pipeline.py run frasier_temple --provider openai --model gpt-image-2 --quality high --multiview --texture
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/meshy_pipeline.py run all --dry-run
```

Selectors: slugs, globs (`vol6_*`, `the_*`), `vol5`/`vol6`/`vol7`,
`hero`/`demon`/`prop`, `all`. `--dry-run` prints prompts and costs
without spending anything. Outputs that already exist are skipped
unless `--overwrite`.

Concept candidates land in `godot/assets/concept/meshy/<slug>/`
(gitignored, like the Runway videos — curate what you keep). The GLBs
are committed as before.

## If the models vanish (recovery, 2026-09-26)

A run's names live in `concept/meshy/manifest.json` and its stills in
`concept/meshy/<slug>/` — both gitignored. Lose the clone (a
`reset --hard`, a fresh checkout, a stash that never came back) and
the GLBs the runner had not yet installed are gone from disk, but
every Meshy task is still on the account. Pull them back with:

```bash
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/meshy_recover.py fetch-all --days 7
```

They land in `concept/meshy/recovered/<task_id>.glb` + `.png` and
are NOT in the game until named: the **recovered · n** button in the
page's header opens them with a character picker, or write a
`<task_id> <slug>` file and run
`meshy_recover.py assign <file>` (the 2026-09-25 batch's is
`godot/tools/recovered_mapping_2026-09-26.txt`). Meshy runs the
batch in roster order, so a contact sheet of the thumbnails against
the roster names them without guessing. Redos come out as pairs of
adjacent tasks; the later one is the redo. Whatever is left in
`recovered/` is deliberate — the user keeps first versions there.

Lesson: **back the models up as they install** — to Google Drive since
2026-09-30 (below) — and never hand the user a `reset --hard` while the
runner's outputs exist only on disk.

## Which branch (2026-09-30)

Run Hero Studio from the GAME branch, `claude/3d-locales-clean`. The
game reads `godot/assets/3d/characters/heroes/<slug>.glb` and routes
every roster key through CharLayer on that branch; SAVE pushes to the
branch the checkout is on, so from here a finished model is in the
game the moment it is saved. (Until 2026-09-30 Hero Studio lived only
on `claude/meshy-image-generation-w92vr6`, and its models never
reached the game.)

## PAINT OR PASS — painted generations of a scene's raw render (2026-10-01)

The user: "can you compare generations built up from raw static scene
data and paint or pass on select parts?" The header's **PAINT OR PASS**
link opens `scenes.html`:

1. **Raw frames** — every locale frame of this machine's contact sheet
   (`godot/qa/contact/<preset>/<mood>__<shot>.jpg`, run
   `contact_sheet.sh` first). Pick one.
2. **Generate** — Google (gemini-2.5-flash-image), Runway (gen4_image) or OpenAI (gpt-image-2)
   repaints it with the raw frame as the REFERENCE. The prompt (shown,
   editable) asks to keep the camera, layout and every object, give the
   surfaces real material and light, no retro, no people or text, and
   adds the locale's own description from its builder's docstring plus
   your note. 1-4 images a call; each call costs provider credits.
3. **Compare** — raw and generations side by side; hold the button (or
   `A`) to flip back to the raw render.
4. **Paint or pass** — click a picture to make it the paint source and
   drag a box on the frame: that part comes from it. Pick the raw render
   as the source to PASS a part (keep the render there). Any picture can
   be the BASE the boxes sit on.
5. **Save composite** — `godot/assets/concept/scenes/<preset>/<frame>__final.png`
   plus `__final.json` (the recipe: base, regions, sources). Generations
   and composites go to Google Drive on the next SAVE, never to git.

Draft 2 targets: feathered / brushed masks instead of hard boxes; an
"align" step when a generation drifts from the render's geometry;
batch-generate a whole locale's frames; using a composite in the game
(a painted plate in place of the live render for that shot — a
decision for the user, since it trades the live lighting and moods).

## After a model changes on disk: reimport (2026-10-01)

Godot plays a model from its import cache (godot/.godot/imported), not
the .glb. A model replaced on disk — a SAVE, a drive-pull, a recovered
model given its name — plays the OLD look until the project is
rescanned. Open the editor once, or:

```bash
cd /home/deck/Downloads/modern-mythology && bash godot/tools/reimport_models.sh
```

## SAVE — models to Google Drive, the rest to git (2026-09-30)

The user: "I don't want to crowd up git with large models and files."
So the big files — every GLB under characters/heroes, characters/demons
and props, and everything under concept/meshy (candidates, fronts,
recovered) — go to the Google Drive folder `ModernMythology`, and git
keeps only small text: the roster, the run manifest, and
`godot/tools/drive_manifest.json` (every big file's size and md5).

One-time setup on the Deck (installs rclone into ~/.local/bin and signs
in to Google in the browser; the `drive.file` scope means rclone sees
ONLY the files it creates, not the rest of the Drive):

```bash
cd /home/deck/Downloads/modern-mythology && bash godot/tools/drive_setup.sh
```

Then the header's **SAVE** button: uploads what the Drive lacks (rclone
`copy` — nothing on the Drive is ever deleted), writes the manifest,
commits the small files and pushes. The badge: red `SET UP DRIVE · n
not backed up` before setup, red `SAVE · n unsaved` when files exist
only on this machine, green `SAVED ✓` when the Drive and the server
have everything. A model git already tracked stays tracked; a changed
one is not re-committed (SAVE excludes *.glb/*.png/*.jpg from git).

Another machine, or a fresh clone, gets the models with:

```bash
python3 godot/tools/meshy_pipeline.py drive-pull
```

CLI: `save`, `drive-status`, `drive-push`, `drive-pull` (the page uses
/api/git and /api/git/push). `MM_DRIVE_REMOTE` overrides the target
(`gdrive:ModernMythology`); a plain folder path works too, which is how
the flow was tested.

## FREE SPACE: clear finished pieces from this machine (2026-12-25)

`space.html`, code in `godot/tools/space.py` (its top says every rule), test in
`godot/tools/audit/space_test.py`. The page lists what can go with its size,
asks once more, and clears it. Anything that lives on the Drive is compared
with the Drive at that moment, by size and md5; what is missing there or
differs stays. Nothing is ever written to the Drive.

What was cleared is written down in `godot/tools/.cleared.json` (this machine
only). `drive-pull` leaves those files on the Drive, ANGLES still counts them,
and BRING BACK on the page fetches them. From a terminal:

    python3 godot/tools/meshy_pipeline.py space              # what could go; changes nothing
    python3 godot/tools/meshy_pipeline.py space --back all   # or a group, or part of a name

Anything that makes a new file under `assets/concept` or a `_full/` folder has
to ask `space.taken(path)` for a free name, never only whether the file is here:
SAVE would put it over the cleared one on the Drive.

`assets/concept` is closed to Godot (`.gdignore`) after the first clearing, but
for the pictures the game's own files name. A script that shows one of the
others has to open the file itself (`Image.load_from_file`).

## Offline mode

Opened straight from `file://` (no runner) the page falls back to the
old behaviour: install a dropped GLB via the File System Access API
(Chromium) or download-with-canonical-name (Firefox). Load the roster
with the *load meshy_roster.json…* button since browsers block
`file://` fetches across folders.

## Adding a character or prop

Add an entry to `godot/tools/meshy_roster.json` (schema is in the
file's `_schema` block). If the VN should route a speaker to the new
model, add its `keys` to `PORTRAIT_3D_KEY_TO_GLB` in
`godot/scenes/game/CharLayer.gd`; a missing GLB falls through to the 2D
portrait ladder so listing early is safe. World spawns in
`build_graustark.py` (`HERO_GLB_PATHS`) remain a separate concern.

Known key collisions (`carl`, `wren`, `nate`, `ben`, `margaret` mean
different people in different volumes) are called out in the roster
`notes`; use the long slug (`carl_drummer`, `wren_vol6`) in scene JSON
when the 3D portrait is wanted.

## ANGLES: a place painted from many angles, built into one splat

**ANGLES** (top right) takes a place's plan (`godot/tools/splat/plans/`), shows
every camera angle as a pale blocking, paints the ticked ones in the look of the
place's concept art, and builds one 3D splat of them for the game.

1. **SET UP** (one time) puts numpy, OpenCV and SciPy in `~/.cache/hero_studio_py`.
2. **Show the angles** opens Godot for a moment and photographs the stage.
3. **Paint the ticked angles** buys pictures on your OpenAI key, after asking. Paint
   angle 1 alone first: it sets the look for the rest. A picture that strays from
   the set, or that holds a second one of something that exists once (`once` in the
   plan), stops the run and is marked in red. **Tick the N that stray** ticks those.
   **Redo the finish (free)** makes paintings from before 24 December sharp again,
   from the pictures the painter sent (`ask/v###.back.png`). It buys nothing.
4. **Build the splat**, then drag sideways on the picture to move through it.

The pictures live in `godot/assets/concept/scenes/angles/` (Google Drive, not git),
the splat in `godot/assets/3d/splats/<place>.walk.bin`.
