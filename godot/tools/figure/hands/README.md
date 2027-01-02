# One good pair of hands for everyone

Andy, 2027-01-01: "starting nailing basic hand and arm movement. get this right. it's never been fixed and never looked right."

A sculpted figure's own hands can't be moved: their fingers are grown together, and what ties them to the bones was guessed
from points as far off as the thigh. So there is one real hand, modeled for moving, and every figure gets it in their own
size, build and skin.

| file | what it does |
| --- | --- |
| `hb.py`, `hm.py` | the hand's shape, from MakeHuman's base body (CC0), made finer; `person(sex, age, muscle, weight, thick, long)` and `hand(mix, length)` |
| `rig.py` | its bones: every joint has a second bone that turns half as far, the palm has two, the wrist one |
| `paint.py` | its skin in even brightness, multiplied by each person's own skin tone |
| `put_on.py NAME` | takes the sculpted hands off at the cuff, closes the sleeve, adds cuff and watch, puts the pair on |
| `tidy.py` | paints over what the old hands left on the clothes |
| `sleeve.py` | one sound jacket sleeve: even rings from the armhole to the hem, shaped after the old sleeve, sewn in with a seam, in the coat's own two colours. Used where `WHO` in `put_on.py` gives a figure's armpit (`sleeve=dict(pit=(x, y))`) |
| `flank.py` | the coat's side under the arm, cut clean and made anew (an older step left it in rags) |
| `knit.py` | the torn rim of the old cloth laid down on that new side, so it does not stand off in teeth (`knit=(lo,hi)` in `put_on.py`: the box it works in) |
| `trial.py` | one shot of a staged scene with its cues changed by a little script, seen from any camera at any moment; `--write` puts the change into the stage file |
| `grips.py "names"` | fits the fingers round a thing by its real surface, thumb against them, nothing inside anything; writes `grips.json` |
| `one.py NAME`, `keep.py NAMES` | one grip solved alone; and, once it looks right, put into `grips.json` |
| `export.py` | `grips.json` and the shapes set by hand to `resources/figures/real_hands.json`, which the game reads |
| `Dump.gd` + `feel.py FILE` | the check that counts: his real skin, moment by moment, against what he holds, the table, his own body and his sleeves, and whether a thing held is touched at every moment |
| `Dump.gd` + `jolt.py FILES` | every sudden change of pace of a hand, an elbow, a finger or the head. A person stays under about 15 m/s2 and 1.4 m/s; what is over that looks like a machine |
| `Film.gd` | a whole move, picture by picture, as the room shows it. Nothing is ready before this was looked at |
| `MoveCheck.gd` | every move of the hands room at 60 pictures a second: hand off its target, fingers inside the table, the quickest turns |
| `MoveTest.gd` | pictures of a move at given moments from given sides |
| `collar.py` | a polo's collar and the neck in it, made new |
| `parts.py FILE OUT y0 y1 AZ…` | a body's pieces each in its own colour, its insides in magenta: where magenta shows it is open |
| `PropDump.gd` | writes down the shape of everything anyone holds in the staged scenes (WORK/things/NAME.json) |
| `holds.py NAMES`, `putholds.py`, `hsee.py NAMES OUT` | the hand closed round each of them, in the way the wrist finds easiest in the lines it is used in; into `real_hands.json` as `NAME_held`; pictures of it |
| `st.py SCENE OUT LINES\|all [--holes] [--hands] [--dry]` | a staged scene with its people and things and no room: stills, or everybody in flat colours with magenta insides, or every holding hand from three sides. With GRIPLOG=1 it writes where things are held, for `holds.py` |
| `turnhands.py STAGE [--write]` | hands whose directions were written the room's way, turned into their owner's |
| `st.py SCENE OUT all --moves` | no pictures: every joint of everybody, 30 times a second, a chapter a minute (`StageMoves.tscn`) |
| `stagejolt.py OUT` | what jerks in those tracks, the worst first |
| `through.py OUT` | who stands in, or walks through, whom, and whose arm goes into whose trunk |
| `hits.py OUT` | whose free hand lies in, or goes through, a thing on the table (needs `StageMoves.gd`, which also writes down where the things are) |
| `pink.py DIR OUT` | the places where most of an inside shows, out of a `st.py … --holes` run |
| `ab.py DIR1 DIR2 OUT` | the same shots from before and after a change; where they differ most, side by side |
| `recolor.py NAME` | another person out of one we have: other clothes, other hair (`recolor.json`); the folds stay, hands and eyes are left alone |
| `guests.py --write` | seats more guests in D'Ambrosio's in every shot where the room is full, out of the camera's way |
| `cues.py`, `arms.py`, `trk.py` | what somebody is told in a shot; what each hand is at, frame by frame; one joint's place and pace |
| `sheet.py OUT FILES` | the close pictures of `--hands` on one sheet |
| `CloseFilm.tscn` | every holding hand of a shot at full size in its own room, from two sides; prints how far each thing is tipped (`UP … tilt`): a cup over 25 degrees spills |
| `inward.gd` | props built inside out. One looks through their near wall at the far one, which reads as a jagged patch or a broken handle. Linings (teacup part 4, watering can part 2) are meant to |
| `edge.py NAME [INSET]`, `lay.py`, `nudge.py NAME` | a hand at a flat thing's edge; flat on a thing; an old grip moved over to a thing of another size |
| `edges.py NAMES` | a card or an envelope between the thumb in front and all four fingers behind, by the edge, the near side or the back; several starts are tried and the best is kept; into `real_hands.json` as `NAME_held` |
| `trial_st.py SCENE NODE EDIT.py OUT` | the hands of one line, no room, with its cues changed by a little script |
| `SocketCheck.gd`, `sockv.py` | every face before magenta from nine sides, and how much of it shows beside the eyes |

**Somebody new:** a line in `WHO` (`put_on.py`), `put_on.py NAME`, then `parts.py` and the scenes they are in with `--holes` and `--hands`.

In the game: `scripts/vn/Fingers.gd` (shapes), `scripts/vn/HandPlay.gd` (reach, carry, let go), `scripts/vn/HandsRoom.gd`
(the room, `play.sh hands` or THE HANDS ROOM in the menu). `where.py` says where the big files lie.

The movement itself is recorded (`../moves.py`, CMU's free recordings, in `assets/3d/motion/moves.bin`): `HandPlay.gd` takes the
pace, the swing, the elbow and the back from a stretch of a recording and only the ends of the way are this scene's own.
A body built anew goes up as a new version beside the old one, never over it.

**Words for a hand in a stage file** (`SplatStage.gd`, `_hands`): `"keeps": [thing, grip]` a hand on a thing that lies there, and it stays where it took it;
`"lift": m` takes it up so far; `"own": true` the hand goes exactly where it is told and the thing goes with it.
`"holds": [thing, grip]` the fitted grip on a thing wherever it is right now, in the other hand or on a table, with a small correction once the hand is within 2 cm (chapter 6's photograph, envelope and wrench); `"with": 0` for a hand that reaches round somebody, so it doesn't ride on a chest that leans after it.
While something is held, every cue of that person has to say what the holding hand does: a cue that leaves it out lets the arm hang, and the cup hangs upside down with it.

**What went wrong up close, and why**
- A grip can look right in the hand and be one no wrist can reach in the scene: look at where the hand really ends up, not at what it was told.
- An open book is two pages wide. A hand set to the middle of "the page" goes through the fold: the edge is half a book further out.
- Plain boxes need densely cut faces before `holds.py` can feel them; with twelve triangles the fingers go straight through.
- White cloth needs its folds shaded in (`creases`), not made deeper in the picture (`deepen`), which leaves dirt marks.
- A shirt under no jacket has a cuff of its own (`shirt='own'`), with a dark inside; without the inside the wrist ends in a stump.
- A resting hand goes ON the bar: give it the bar's height, or it sinks in and its fingers turn to lumps.
- A strap's two edges follow its middle line, or a bend pulls it wide into a flap. A ragged seam between two cloths in the sculpt is covered with the binding a tailor would put there (`strap=` on Gloria), not painted over.
- A cup's handle starts and ends inside the cup's wall, and is big enough to show on both sides of the finger that holds it.
- What a sleeve hides of the wrist is drawn in from its wall, or a turned wrist pokes through the cuff.
- Film the lines between two shots too: a folder put away in line 106 is still in the hand when only 105 and 107 are filmed.
- `EVERY=1 stc.py … --hands` (`CloseFilm --every 1`) also shows the empty hands.
