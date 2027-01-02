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
| `close.py STAGE OUT LINES\|all`, `pick.py DIR OUT COLS [MAX]` | every holding hand of a scene close up, no room, and some of each thing each person holds on one sheet; this is how a whole chapter is looked through |
| `allround.py STAGE SHOT WHO OUT` | somebody in the pose of a shot from six sides. A shirt that is whole on a standing figure can come apart when they sit and lean |
| `inroom.py STAGE OUT [i/n]` | two stills of every shot in its own room |
| `leftover.py [STAGE..]` | things that stay in a hand after they were given away or pocketed (`TWO IN ONE HAND` first) |
| `reach.py [STAGE..]` | hands sent farther than an arm is long: the whole person leans after them |
| `drink.py`, `spat.py`, `table.py`, `holdfix.py` | a bottle's mouth at the lips; a spatula's blade on the grill; forks, a cooking spoon and a full plate; a cue that forgot the cup |
| `prof.py NAME y0 y1` | how far out the trunk goes on either side: a lump of an old elbow shows as a jump |
| `scrap.py NAME ..` | points on the trunk that follow other bones than the cloth round them: they spring out as a scrap when somebody sits (`odd=True` leads them back) |
| `lump.py NAME ..` | what stands out from the trunk at the waist, and the loose rings there: the stump of an old rolled sleeve. `odd=True` takes loose rings off, `stump=(y0, y1, x)` a lump that is sewn on |
| `crumbs.py NAME ..` | coins of cloth that hang loose in the air at the sides (`crumbs=True` takes them off beside the legs; `press=(side, y0, y1, x, z)` lays what is still attached flat on the leg) |
| `rags.py NAME ..` | cloth below the armpit that still follows an arm |
| `nape=y` in `put_on.py` | skin that glints through the hair above y at the back of the head takes the hair's colour, slivers of the old nape go |
| `SKIP=wing inroom.py ..` | films a scene without a wing that is not on this machine (otherwise every picture is the same empty one) |
| `send_body.py NAME ..` | sends a body up: takes the next version name that was never used on the Drive (`on_the_drive.txt`), cuts the pieces; `--sent` lists it. It refuses a name that is there: with two of one name play.sh can get the old one |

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
- **A cue's fingers and palm are in the person's own directions, even with `"world": true`.** Only `at` is in the room's. Planned Community had been written the other way: cups upside down, plates on edge. `turnhands.py` turns them.
- A cup's up is the thumb's side. A right hand's palm looks to the person's left, a left hand's to their right, or the cup hangs upside down.
- A fork and a cooking spoon are held like a pen, and `"puts": [thing, its tip]` sends the tip to the food. Held level in the hand they bend the wrist by 80 degrees.
- A book is carried with the hand under it, not pinched at a corner. The hold of another thing (a comic held like a loose page) leaves it floating.
- The stage never clears a hand by itself. The same thing in another state (emptier, lit) takes the older one's place now (`SplatStage.gd`, `_prop`); anything else has to be `gone`.
- `half=` in `put_on.py` mirrors the good half of a shirt. The halves of a sculpted back differ by up to 6 cm, so the new one is led to the other, goes under it, and both share the same bones where they meet.
- A trouser leg that keeps some of the hips' weight leaves a strand hanging when it bends (`legs=`). A lump of the old elbow on the side is cut away (`trim=`).
- Trousers of somebody who stands with one foot before the other do not part in the middle of the body. `legs=(.., .., so far out at the floor, so much less a metre up)` gives each leg its own cloth back.
- A telephone's receiver goes with `_at_ear` like a phone, lies slantwise in the fist, and its ear piece is led to the ear. Look at it from the front and from both sides; from one side it can pass for right while it hangs before the eye.
- Whoever is in a set's `cast` stands there from the first shot. Somebody who comes later needs `"here": false` in the set, or stands in everybody's way (Claire stood inside Maya for a whole scene).
