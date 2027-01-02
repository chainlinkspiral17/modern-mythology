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
| `flank.py` | the coat's side under the arm, made anew (an older step left it in rags) |
| `grips.py "names"` | fits the fingers round a thing by its real surface, thumb against them, nothing inside anything; writes `grips.json` |
| `export.py` | `grips.json` and the shapes set by hand to `resources/figures/real_hands.json`, which the game reads |
| `MoveCheck.gd` | every move of the hands room at 60 pictures a second: hand off its target, fingers inside the table, the quickest turns |
| `MoveTest.gd` | pictures of a move at given moments from given sides |

In the game: `scripts/vn/Fingers.gd` (shapes), `scripts/vn/HandPlay.gd` (reach, carry, let go), `scripts/vn/HandsRoom.gd`
(the room, `play.sh hands` or THE HANDS ROOM in the menu). `where.py` says where the big files lie.
