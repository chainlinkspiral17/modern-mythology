extends "res://scripts/vn/spots/SpotKit.gd"
## XVIII, the Moon: the Static Drive-In (draft 1, 2026-12-25). Andy's locale
## map: "Single-screen drive-in cinema with massive blank white screen facing
## the parking lot, snack bar, neon-red marquee at the entrance". What it
## hides is Natalie's: "the three sigils Natalie left unfinished in her
## notebook are now visible, complete, in the static field" — the candle
## (single wick, flame as open hand), the phone (receiver off the hook, three
## rings), the narwhal (on a keyring, and the see-through one behind it). One
## at a time, for a moment; then it is noise again.

const SIGNS := [[
	"............................",
	".............#..............",
	"..........#..#..#...........",
	"..........#.##..#..#........",
	"...........###.##..#........",
	"........#..########.........",
	".........##########.........",
	"..........########..........",
	"...........######...........",
	"............####............",
	".............#..............",
	".............#..............",
	"...........#####............",
	"...........#...#............",
	"...........#...#............",
	"...........#.#.#............",
	"...........#...#............",
	"...........#...#............",
	"...........#...#............",
	".........#########..........",
	"............................"], [
	"............................",
	"....#####..........#........",
	"...#######......#...#.......",
	"...##...##.......#...#......",
	"...##........#....#..#......",
	"....##........#...#..#......",
	".....##.......#...#..#......",
	"......##......#...#..#......",
	".......##.....#..#...#......",
	"........##...#...#..#.......",
	".........##.....#...#.......",
	"..........##.......#........",
	"...........##...............",
	"............##...##.........",
	".............######.........",
	"..............####..........",
	"................#...........",
	".................##.........",
	"................#...........",
	".................##.........",
	"................#..........."], [
	"............................",
	"......................#.....",
	"....................##......",
	"...................#........",
	"..........#####..##.........",
	".#.....############.........",
	".##..################.......",
	"..###############.####......",
	".##..#################......",
	".#.....#############........",
	"..........##...##...........",
	"............................",
	"..................#.#.......",
	"..#.....#.#.#.#..#..........",
	"...#..#............#.#......",
	"..#..#..............#.#.....",
	".......#.#.#.#.#.#.#........",
	"............................",
	"...........###..............",
	"..........#...#.............",
	"...........###.............."]]

var _which := 2


func _paint() -> void:
	_tone = Color(1.0, 0.16, 0.14)
	board(-17, -17, 17, 17)
	ground(-17, -17, 17, 17, Color(0.205, 0.180, 0.150), 0.45)
	for z in [-3, 3, 9]:                       # the low mounds the cars nose up on
		for x in range(-15, 16):
			put(x, 0, z, Color(0.21, 0.18, 0.13))
	# the screen: a white wall on legs, four by three
	for x in range(-15, 16):
		for y in range(6, 30):
			var edge := x in [-15, 15] or y in [6, 29] or x == 14 or y == 28
			if edge:
				put(x, y, -14, Color(0.68, 0.64, 0.57))
			put(x, y, -15, Color(0.40, 0.37, 0.34) * (1.0 if posmod(y, 4) != 0 else 0.7))
	for x in 28:
		for y in 21:
			var w := 0.0
			for k in 3:
				if SIGNS[k][20 - y][x] == "#":
					w += [1.0, 2.0, 4.0][k]
			put(x - 14, 7 + y, -14, Color(0.7, 0.7, 0.65), STATIC, w, h(x * 3.7 + y * 11.3))
	for x: int in [-13, -6, 0, 6, 13]:
		for y in range(1, 6):
			put(x, y, -14, Color(0.33, 0.29, 0.25))
			put(x, y, -16 + (5 - y) / 3, Color(0.27, 0.24, 0.21))
	glow(Vector3(0, 17, -11), 30.0, Color(0.075, 0.082, 0.072), 2, 1)
	glow(Vector3(0, 0.5, -6), 26.0, Color(0.10, 0.11, 0.095), 6, 1, 1.2)
	# cars, nose to the screen; a speaker on a post for each
	var tones := [Color(0.42, 0.13, 0.11), Color(0.15, 0.26, 0.21), Color(0.24, 0.32, 0.42), Color(0.55, 0.47, 0.33), Color(0.20, 0.18, 0.24)]
	for i in 5:
		part(1 + i)
		car(tones[i], i == 4, -1.0, 3.0)
		glow(Vector3(-6, 2, 0), 5.0, Color(0.34, 0.03, 0.02), 2, 3)
	part(0)
	for m: Array in [[-13, -3], [-4, -3], [6, -3], [-9, 5], [15, 5]]:
		for y in range(1, 4):
			put(m[0], y, m[1], Color(0.45, 0.42, 0.38))
		put(m[0], 4, m[1], Color(0.56, 0.60, 0.56))
	# the snack bar, the booth on its roof, and the light that leaves it
	brick(1, 1, 9, 10, 6, 14, Color(0.70, 0.62, 0.48), 0.08)
	for x in range(0, 12):
		for z in range(8, 16):
			put(x, 7, z, Color(0.52, 0.13, 0.10) if x in [0, 11] or z in [8, 15] else Color(0.30, 0.25, 0.23))
	for x in range(2, 10):
		for y in range(3, 6):
			if x != 6:
				put(x, y, 14, AMBER, LAMP, 2)
	for x in range(2, 10):
		put(x, 2, 15, Color(0.78, 0.72, 0.60))
	glow(Vector3(5.5, 4, 16), 8.0, Color(0.26, 0.14, 0.05), 2, 2)
	box(3, 8, 10, 7, 11, 13, Color(0.62, 0.55, 0.43))
	put(5, 10, 10, Color(0.95, 1.0, 0.92), LAMP, 4)
	part(6)
	glow(Vector3(0, 0, 0), 25.0, Color(0.13, 0.14, 0.12), 10, 4, 0.42)
	glow(Vector3(0, 0, 0), 4.0, Color(0.30, 0.32, 0.28), 2, 4)
	part(0)
	# the marquee by the gate
	for y in range(1, 7):
		put(-13, y, 13, IRON * 1.5)
		put(-6, y, 13, IRON * 1.5)
	box(-15, 7, 13, -4, 12, 13, Color(0.86, 0.80, 0.66))
	for x in range(-16, -3):
		for y in [6, 13]:
			put(x, y, 14, Color(1.0, 0.25, 0.16), CHASE, fposmod(x * 0.125, 1.0))
	for y in range(7, 13):
		for x in [-16, -4]:
			put(x, y, 14, Color(1.0, 0.25, 0.16), CHASE, fposmod(y * 0.125, 1.0))
	letters("STATIC", Vector3(-9.8, 10.4, 13.8), Color(1.0, 0.16, 0.12), 1.0, Vector3(1, 0, 0), 0.47)
	letters("TONIGHT", Vector3(-9.8, 7.9, 13.8), Color(0.12, 0.10, 0.10), 0.0, Vector3(1, 0, 0), 0.30)
	glow(Vector3(-10, 10, 15), 9.0, Color(0.34, 0.045, 0.03), 1, 0.0, 1.4)


func _found() -> void:
	_which = (_which + 1) % 3


func _alive(_delta: float) -> void:
	var t := burst
	neon = sputter(clock, 1.0)
	var plain := between(t, 0.7, 5.2, 0.55)
	if t > 0.7 and t < 5.2:
		plain *= 1.0 if h(floorf(clock * 12.0)) > 0.10 else 0.55
	lamps[6] = plain
	lamps[7] = _which
	var flick := 0.80 + 0.35 * h(floorf(clock * 13.0)) - 0.15 * plain
	lamps[1] = flick
	lamps[2] = 0.92
	lamps[4] = 0.75 + 0.4 * h(floorf(clock * 13.0) + 5.0)
	lamps[3] = 0.10 + 1.0 * plain              # and everybody's foot is on the brake
	wash = Color(0.62, 0.68, 0.60) * flick
	wash_at = Vector3(0, 15, -10)
	wash_far = 24.0
	for i in 5:
		var m: Array = [[-10, -3], [-1, -3], [9, -3], [-6, 5], [12, 5]][i]
		rigs[1 + i] = stand(Vector3(m[0], ROAD, m[1]), PI / 2 + 0.04 * (i - 2))
	rigs[6] = Transform3D(Basis(Vector3.UP, PI / 2 + 0.2) * Basis(Vector3.BACK, 0.26), Vector3(5, 10, 9.4) * V)
