# Hands with five fingers (draft 1, 2026-12-25)

Andy, of draft 4: "Usual issues with hands and holding and such."

The heroes' hands are sculpted with five fingers, but were rigged with two bones
for all four and one for the thumb. `scripts/vn/Fingers.gd` gives them three
joints a finger when a figure is loaded, and deals the skin out to them. The
models stay as they are.

`resources/figures/hands.json`
- `hands`: where each finger bends (knuckle, middle, end, tip), in the hand's own space at rest: x to the thumb's side, y along the fingers, z out of the palm.
- `poses`: the shapes. A finger is [knuckle, middle, end, spread] in degrees; a thumb is the way its three bones point.
  easy · flat · pat · fist · tray (a saucer from below) · palm (something small on the open hand) · phone · pen
- `holds`: where a thing lies in a hand of that shape, as tried on the skin: phone, pen, cup (on its saucer), riverboat.

In a stage file:
- a hand order takes `"pose": "pat"`; without one the old `"curl"` still closes the hand.
- a prop takes `"held": {"by": "john", "side": "r", "as": "cup"}` and goes wherever that hand goes. Use the pose of the same hold.
- `"writes": true` in a hand order: `at` is where the point of the pen goes, and the wrist follows from it.
- a shot takes `"words": "left"` or `"right"`: the side its text takes.

A new hold: try the thing on the posed skin first and look at it from four sides, then use it everywhere. Do not nudge it shot by shot.

## A coat that goes where the hand goes

`tools/figure/coat_from_arm.py WHO` writes `resources/figures/WHO.skin.json`: which spots of the skin are arm and which are the cloth behind it, and what the cloth follows instead. `Fingers.gd` puts it on at load and folds away the few triangles that tied the two together. The stranger has one (2026-12-25); his papers were in his pockets all along, behind his palms.

`tools/figure/smooth_sleeves.py` does the same kind of thing for John: the points of his rolled sleeves stood out as spikes when he bent an arm, and now lie flat.

Frasier's left hand stays as it was sculpted: a fist with all five fingers over the edge of his folder, which he never puts down.
