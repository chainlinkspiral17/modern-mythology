extends "res://scripts/vn/MapSpot.gd"
## 0, the Fool: D'Ambrosio's (draft 1, 2026-12-24). Chapter 1 has the boat on
## the bench: "He had not yet placed it on the city floor … every time he set
## the riverboat down on the river, something in the room hummed wrong." So
## the city draws it itself, in light, a hand above the water. Now and then it
## comes down to its berth, and for a moment it is right; then it loses hold.
## Nothing hangs in the air (Andy, 2026-12-24 and 2027-01-01): she rides on a
## brass stand, as a ship's model does, that goes down into the river bed.
## What it hides: one light stays exactly where it is through all of that:
## "the bright steady point of John Frank's notebook over at D'Ambrosio's — a
## small persistent signal trying very hard to be a witness."
## Two more live on her. III, the Empress: the dining deck, burgundy; and for a
## second one window "runs with emerald code" (Nicola's evening and what Aria
## sees of it). IV, the Emperor: "Dante stood at the leaded window, bourbon in
## hand, and watched the man cross the gangway toward the parking lot."

const CLAP := Color(0.78, 0.68, 0.53)
const TRIM := Color(0.60, 0.48, 0.34)
const DECK := Color(0.33, 0.20, 0.13)
const HULL := Color(0.24, 0.055, 0.045)
const RED := Color(0.72, 0.075, 0.060)
const NEON_ := Color(1.0, 0.13, 0.12)
const AMBER := Color(1.0, 0.62, 0.24)
const SOOT := Color(0.075, 0.065, 0.070)
const BRASS := Color(0.62, 0.42, 0.155)

var berth := 0.24                          # the way the river runs here, in radians from this place's own +z
var _yaw := 0.1
var _spin := 0.0
var _high := 18.0
var _wheel := 0.0
var _pace := 0.5
var _try := -1.0                           # seconds since it began to come down
var _turn_of := 0                          # which of the three it shows next: the landing, the window, the man
var _code := 99.0
var _man := 99.0


func _init() -> void:
	super()
	every = 46.0


func _paint() -> void:
	_tone = NEON_
	_weak = Vector2(1, 2)
	# the river under it: crushed blue glass, a light below
	for i in 620:
		var a := h(i) * TAU
		var r := sqrt(h(i + 500.0))
		var p := Vector2(cos(a) * r * 22.0, sin(a) * r * 38.0).rotated(-berth)
		put(int(p.x), 0, int(p.y), Color(0.10, 0.34, 0.80).lerp(Color(0.30, 0.90, 1.0), h(i + 900.0)), GLINT, 0.0)
	glow(Vector3(3, 0.5, 8), 34.0, Color(0.16, 0.010, 0.008), 5, 0.0, 0.7)      # and the sign's red on it
	for x in range(-5, 6):                     # where the stand goes down into the river bed
		for z in range(-5, 6):
			var far := Vector2(x, z).length()
			if far < 5.4:
				put(x, 1, z, BRASS * (0.55 if far > 4.3 else 0.72))
			if far < 3.2 and far > 1.6:
				put(x, 2, z, BRASS * 1.05)
	part(11)                                   # and the stand: a tube that slides, and a cradle the hull lies in
	for y in range(-19, -1):
		for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			put(q.x, y, q.y, BRASS * (0.95 if y % 6 != 0 else 0.62))
	for x in range(-11, 12):
		for z in range(-1, 2):
			put(x, -1, z, BRASS * (0.9 if absi(x) % 4 != 0 else 1.15))
	for x in [-10, 10]:
		for z in range(-7, 8):
			put(x, -1, z, BRASS)
		for s in [-1, 1]:
			for y in range(0, 2):
				put(x, y, s * 7, BRASS * (1.0 if y < 1 else 1.4))
	# the landing it never reaches, and the lot behind it
	part(3)
	for x in range(-20, 0):
		for z in range(-31, 36):
			var near := clampf(1.0 - minf(minf(x + 20, maxi(0, 31 - absi(z))), 9.0) / 9.0, 0.0, 1.0)
			var wet := h(floorf(x / 2.0) * 3.3 + floorf(z / 3.0) * 5.9)
			var c := Color(0.070, 0.062, 0.066) * (0.8 + 0.7 * wet)
			if x > -3:
				c = DECK * (1.25 if posmod(z, 3) != 0 else 0.8)
			elif x < -8 and posmod(z + 31, 8) == 0:
				c = Color(0.50, 0.42, 0.28)
			put(x, 0, z, c.lerp(Color(0.62, 0.32, 0.07), near * near * (0.25 + 0.55 * wet)))
	for z in range(-31, 32):
		for y in [-1, -2]:
			put(-1, y, z, DECK * (0.8 if posmod(z, 6) != 0 else 0.5))
	for z in [-21, -7, 7, 21]:
		for y in 3:
			put(-1, 1 + y, z, DECK * (1.0 if y < 2 else 1.6))
	for z in [-26, 0, 26]:
		for y in range(1, 13):
			put(-4, y, z, SOOT * 1.4)
		put(-3, 13, z, AMBER, LAMP, 2)
		put(-4, 13, z, SOOT * 1.4)
		glow(Vector3(-3, 12, z), 8.0, Color(0.34, 0.17, 0.055), 2, 2)
		glow(Vector3(-5, 1.0, z), 13.0, Color(0.34, 0.17, 0.05), 6, 2)
	_parked(-19, Color(0.42, 0.24, 0.10))      # the brown sedan, a pickup, somebody's pale green Plymouth
	_parked(5, Color(0.12, 0.13, 0.19), true)
	_parked(13, Color(0.26, 0.42, 0.36))
	part(1)
	# hull
	for x in range(-24, 30):
		var half := 6.0 if x < 18 else 6.0 - pow((x - 18) / 11.0, 1.6) * 5.6
		for z in range(-6, 7):
			if absf(z) > half + 0.3:
				continue
			for y in range(0, 4):
				if y == 0 and (absf(z) > half - 1.0 or x > 26):
					continue
				put(x, y, z, HULL * (1.0 if y < 3 else 0.6) if y < 3 else TRIM)
			put(x, 4, z, DECK)
	# two decks of cabins behind their galleries
	for d in 2:
		var y0 := 5 + d * 7
		var a := -22 + d
		var b := 17 - d * 2
		box(a, y0, -4, b, y0 + 5, 4, CLAP * 0.72)
		for x in range(a, b + 1):
			for z in [-4, 4]:
				if posmod(x, 2) == 0:
					put(x, y0 + 5, z, CLAP * 0.55)
			var k := posmod(x - a, 5)
			var n := int((x - a) / 5.0)
			if (k == 2 or k == 3 or (d == 1 and n == 4 and k in [1, 4])) and x < b - 1:
				for side in [-1, 1]:
					var door := n == 3 and d == 0
					for y in range(y0 + (0 if door else 1), y0 + 4):
						if d == 1:                 # the dining deck; one of its windows is not only a window
							put(x, y, side * 4, Color(0.95, 0.20, 0.27), CODE if n == 4 else WINDOW, 0.94, h(n * 3.0 + d * 17.0 + side))
						else:
							put(x, y, side * 4, AMBER if not door else Color(1.0, 0.50, 0.18), WINDOW, 0.86, h(n * 3.0 + d * 17.0 + side))
		for x in range(a - 1, b + 5 - d * 3):      # the gallery: posts, a rail, the deck over it
			for side in [-1, 1]:
				var z: int = side * 6
				if posmod(x, 5) == 0:
					for y in range(y0, y0 + 6):
						put(x, y, z, TRIM * 1.2)
				elif x < b + 4 - d * 3 and posmod(x, 2) == 0:
					put(x, y0, z, TRIM * 0.7)
				put(x, y0 + 1, z, TRIM * 1.05)
			for z in range(-6, 7):
				put(x, y0 + 6, z, DECK * 1.3 if absi(z) < 6 else TRIM)
			if posmod(x, 10) == 5:
				for side in [-1, 1]:
					put(x, y0 + 4, side * 6, Color(1.0, 0.74, 0.36), LAMP, 2)
	# the pilothouse, up over her name: glass all round, leaded
	box(10, 19, -2, 13, 29, 2, CLAP * 0.62)
	box(8, 30, -3, 15, 36, 3, CLAP * 1.05)
	for y in range(31, 36):
		for x in range(9, 15):
			for side in [-1, 1]:
				put(x, y, side * 3, Color(1.0, 0.66, 0.30) * (1.0 if (x + y) % 2 == 0 else 0.86), LAMP, 5)
		for z in range(-2, 3):
			for x in [8, 15]:
				put(x, y, z, Color(1.0, 0.66, 0.30) * (1.0 if (z + y) % 2 == 0 else 0.86), LAMP, 5)
	box(7, 37, -4, 16, 37, 4, RED * 0.8)
	box(9, 38, -2, 14, 38, 2, RED * 0.95)
	put(11, 39, 0, Color(0.85, 0.66, 0.30))
	put(11, 40, 0, Color(0.85, 0.66, 0.30))
	for side in [-1, 1]:                       # what Aria sees throws its own light
		glow(Vector3(1.5, 14.5, side * 6), 7.0, Color(0.05, 0.40, 0.18), 2, 6)
	part(10)                                   # Dante, seen from outside: a dark suit, grey at the temples, a glass
	for side in [-1, 1]:
		var z: float = side * 3.62
		for q: Array in [[-0.25, 0], [0.25, 0], [-0.25, 0.5], [0.25, 0.5], [-0.75, 1.0], [-0.25, 1.0], [0.25, 1.0], [0.75, 1.0], [-0.75, 1.5], [-0.25, 1.5], [0.25, 1.5], [0.75, 1.5], [-0.75, 2.0], [-0.25, 2.0], [0.25, 2.0], [0.75, 2.0]]:
			loose(Vector3(q[0], q[1], z), Color(0.055, 0.045, 0.060), TINY, 0.0, 0.5)
		for x in [-0.25, 0.25]:
			loose(Vector3(x, 2.5, z), Color(0.52, 0.34, 0.24), TINY, 0.0, 0.5)
			loose(Vector3(x, 3.0, z), Color(0.52, 0.34, 0.24), TINY, 0.0, 0.5)
			loose(Vector3(x, 3.5, z), Color(0.42, 0.40, 0.39), TINY, 0.0, 0.5)
		loose(Vector3(0, 1.9, z + side * 0.2), Color(0.80, 0.76, 0.70), TYPE, 0.0, 0.32)
		loose(Vector3(1.1, 1.75, z + side * 0.15), Color(1.0, 0.50, 0.08), TINY, 5.0, 0.5)
		loose(Vector3(1.1, 2.15, z + side * 0.15), Color(0.95, 0.92, 0.86), TYPE, 0.0, 0.36)
	part(1)
	for side in [-1, 1]:
		glow(Vector3(11.5, 33, side * 5), 8.0, Color(0.30, 0.17, 0.055), 2, 5)
	# her stacks
	for s: Array in [[-20, 18], [19, 12]]:
		for y in range(int(s[1]), 33):
			for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
				put(int(s[0]) + q.x, y, -q.y, SOOT * (1.0 if y % 6 != 0 else 1.8))
		for x in range(-1, 3):
			for z in range(-1, 3):
				put(int(s[0]) + x, 33, -z, SOOT * 1.3)
				if x == -1 or x == 2 or z == -1 or z == 2:
					put(int(s[0]) + x, 34, -z, RED * 0.6)
		for n in 4:
			for k in 4:
				loose(Vector3(int(s[0]) + 0.5, 35, -0.5), Color(0.34, 0.29, 0.28), SMOKE, 19.0, n / 4.0 + 0.015 * k + (0.11 if int(s[0]) > 0 else 0.0))
	# the sign, hung between them, the same from both sides
	for s: int in [1, -1]:                     # a frame each side of the stacks, and the name on it
		var z := 3 if s > 0 else -4
		var x0 := -27 if s > 0 else 24
		for x in range(-28, 26):
			if posmod(x, 9) == 4:
				for y in range(18, 30):
					put(x, y, z, SOOT)
		glyphs(SIGN, x0, 29, z + s, NEON_, NEON, s, s)
		for i in range(3, 50):              # a line drawn under it by the same hand
			put(x0 + s * i, 20 + (1 if i < 7 or i > 43 else 0), z + s, NEON_, NEON, s)
		glow(Vector3(0, 25, z + s * 2), 13.0, Color(0.34, 0.026, 0.018), 1, 0.0, 2.3)
	# the wheel's own frame
	for s in [-5, 5]:
		for x in range(-34, -23):
			put(x, 6, s, TRIM * 0.8)
	# John's light, at booth six: it shows at two windows, and it is one
	for side in [-1, 1]:
		for q: Vector2i in [Vector2i(-15, 7), Vector2i(-15, 8), Vector2i(-14, 7), Vector2i(-14, 8)]:
			put(q.x, q.y, side * 4, Color(1.0, 0.97, 0.88) * 1.25, LAMP, 1)
		glow(Vector3(-14.5, 7.5, side * 6), 5.0, Color(0.50, 0.46, 0.36), 2, 1)
	put(-15, 7, 0, Color(1.0, 0.97, 0.88) * 1.3, LAMP, 0)
	glow(Vector3(-15, 7, 0), 9.0, Color(0.85, 0.78, 0.62), 2, 0)
	part(2)                                    # the wheel: two thin rims, eight boards between them
	for z in [-4, 4]:
		for i in 64:
			var a := i * TAU / 64.0
			put(int(roundf(cos(a) * 8.0)), int(roundf(sin(a) * 8.0)), z, RED * 1.10)
		for k in 8:
			var a := k * TAU / 8.0 + 0.0001
			for r in range(1, 8):
				put(int(roundf(cos(a) * r)), int(roundf(sin(a) * r)), z, RED * 0.72)
	for k in 8:
		var a := k * TAU / 8.0
		for z in range(-3, 4):
			for r in [8, 9]:
				put(int(roundf(cos(a) * r)), int(roundf(sin(a) * r)), z, RED * (1.45 if r == 9 else 1.1))
	for z in range(-5, 6):
		put(0, 0, z, Color(0.70, 0.46, 0.16))
	part(1)
	for i in 26:
		loose(Vector3(-29.0 - 4.0 * h(i), 1.0, (h(i + 60.0) - 0.5) * 9.0), Color(0.42, 0.70, 0.86), FOAM, h(i + 90.0), h(i + 20.0))
	# two gulls
	for g in 2:
		part(4 + g * 3)
		for x in range(-1, 2):
			put(x, 0, 0, Color(0.86, 0.84, 0.80))
		put(2, 0, 0, Color(0.95, 0.66, 0.22))
		for s in 2:
			part(5 + g * 3 + s)
			var d := 1 if s == 0 else -1
			for k in 3:
				put(0, 0, d * (1 + k), Color(0.80, 0.80, 0.80) if k < 2 else Color(0.30, 0.30, 0.33))
	part(0)


func _parked(z: int, c: Color, pickup := false) -> void:
	for x in range(-16, -8):
		for k in 3:
			put(x, 1, z + k, c * 0.8 if x != -15 and x != -10 else SOOT)
			put(x, 2, z + k, c * (1.15 if k == 1 else 1.0) if not pickup or x > -13 else (c * 0.35 if k == 1 else c))
			if x > -14 and x < -10 and (not pickup or x > -13):
				put(x, 3, z + k, Color(0.30, 0.36, 0.42) if k != 1 else c * 1.3)
	for k in [0, 2]:
		put(-16, 2, z + k, Color(0.75, 0.10, 0.06))


## his hand, not a typeface
const SIGN := [
	"#####...##.....##.......#.......................#.....",
	".#...#...#....#.#.......#.................#.....#.....",
	".#....#.#....#..#.......#.............................",
	".#....#......#..#.####..###..#.#..#...###.#..#.....###",
	".#....#.....#####.#.#.#.#..#.##..#.#.#....#.#.#...#...",
	"#.....#.....#...#.#.#.#.#..#.#...#.#..##..#.#.#....##.",
	"#....#.....#....#.#.#.#.#..#.#...#.#....#.#.#.#......#",
	"#####......#....#.#.#.#.###..#....#..###..#..#....###."]


## three things to see on her, by turns; or ask for one: 0 the landing, 1 the window, 2 the man at the helm
var gone := false                          # the landing, the lot and the river, and no boat

func _found() -> void:
	match _turn_of:
		0: _try = 0.0
		1: _code = 0.0
		2: _man = 0.0
	_turn_of = (_turn_of + 1) % 3


func _alive(delta: float) -> void:
	lamps[0] = 1.0 + 0.6 * apart               # John's: it doesn't flicker, and what is dark round it shows it the more
	lamps[1] = 1.0
	lamps[2] = 0.93 + 0.07 * sin(clock * 1.9)
	_code += delta
	_man += delta
	var code := between_(_code, 0.4, 4.6, 0.18)
	if _code < 4.6 and h(floorf(clock * 14.0)) < 0.12:
		code *= 0.4
	lamps[6] = code
	lamps[3] = 1.0
	lamps[5] = 0.55 + 0.45 * between_(_man, 0.2, 8.0, 0.8)
	var level := sputter(clock, 0.0)
	var want_yaw := 0.08 + 0.42 * sin(clock * 0.16)
	var want_high := 18.0 + 0.7 * sin(clock * 0.55)
	var want_pace := 0.45
	var want_apart := 0.0
	var wild := 0.0
	if _try >= 0.0:
		_try += delta
		if _try < 16.2:                        # it turns to lie along the river, and comes down to the water
			want_yaw = PI / 2 + berth
			want_high = lerpf(18.0, 1.0, smoothstep(3.0, 8.4, _try))
			want_pace = 1.5 if _try > 7.8 else 0.8
		if _try > 10.8 and _try < 12.4:        # the hum is wrong
			wild = smoothstep(10.8, 12.2, _try)
			level = 0.15 if sin(_try * 41.0) + sin(_try * 27.0) > 0.2 - wild else 1.0
		if _try > 12.4 and _try < 16.8:
			want_apart = 1.0
			level = 0.10
			want_pace = 0.0
		if _try > 16.8:
			level = smoothstep(18.8, 19.5, _try) * level
		if _try > 22.0:
			_try = -1.0
	neon = level
	torn = wild * 0.8
	_spin = move_toward(_spin, clampf((want_yaw - _yaw) * 0.8, -0.42, 0.42), delta * 0.22)      # she is a big boat, however small
	_yaw += _spin * delta
	_high = lerpf(_high, want_high, 1.0 - exp(-1.3 * delta))
	apart = move_toward(apart, want_apart, delta * (1.1 if want_apart > apart else 0.42))
	_pace = lerpf(_pace, want_pace, 1.0 - exp(-1.2 * delta))
	_wheel += _pace * delta
	lamps[7] = clampf((_pace - 0.5) * 1.3, 0.0, 1.0) * (1.0 - smoothstep(2.0, 7.0, _high))      # it throws water only when it is in it
	var body := Transform3D(Basis.from_euler(Vector3(0.018 * sin(clock * 0.8), _yaw, 0.022 * sin(clock * 0.63 + 1.0))), Vector3(0, _high, 0) * V)
	rigs[11] = Transform3D(Basis(Vector3.UP, _yaw), Vector3(0, _high, 0) * V)
	if gone:                                   # Frasier has her: the stand waits, down in its socket
		body.origin.y = -60.0
		rigs[11].origin.y = -1.0 * V
		neon = 0.0
	rigs[1] = body
	var walk := smoothstep(0.6, 2.4, _man) - smoothstep(6.4, 8.0, _man)
	rigs[10] = body * at_(lerpf(8.6, 11.6, walk), 30.9 + 0.05 * sin(clock * 1.2), 0) if walk > 0.12 else Transform3D(Basis.from_scale(Vector3.ONE * 0.0005), Vector3(0, 0.02, 0))
	rigs[2] = body * Transform3D(Basis(Vector3.BACK, _wheel), Vector3(-33, 6, 0) * V)
	rigs[3] = Transform3D(Basis(Vector3.UP, berth), Vector3(-17.5 * cos(berth), 0, 17.5 * sin(berth)) * V)
	for g in 2:                                # gulls: round and round, and a glide between the strokes
		var a := clock * (0.42 if g == 0 else -0.33) + g * 2.4
		var r := 27.0 + 5.0 * sin(clock * 0.23 + g)
		var at := Vector3(cos(a) * r, 47.0 + g * 6.0 + 3.0 * sin(clock * 0.41 + g * 2.0), sin(a) * r * 0.8)
		var face := -a - PI / 2 if g == 0 else -a + PI / 2
		var fly := Transform3D(Basis.from_euler(Vector3(0.25 if g == 0 else -0.25, face, 0)), at * V)
		var beat := sin(clock * 9.0 + g * 2.0) * clampf(sin(clock * 0.7 + g * 1.3) * 2.0 + 0.4, 0.12, 1.0)
		if air < 0.5:
			fly.origin.y = -60.0
		rigs[4 + g * 3] = fly
		rigs[5 + g * 3] = fly * Transform3D(Basis(Vector3.RIGHT, -0.75 * beat), Vector3.ZERO)
		rigs[6 + g * 3] = fly * Transform3D(Basis(Vector3.RIGHT, 0.75 * beat), Vector3.ZERO)


static func between_(t: float, a: float, b: float, soft: float) -> float:
	return smoothstep(a, a + soft, t) * (1.0 - smoothstep(b - soft, b, t))
