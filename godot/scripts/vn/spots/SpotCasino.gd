extends "res://scripts/vn/MapSpot.gd"
## X, the Wheel: Le Roulant (draft 1, 2026-12-24). Chapter 1: "a tiny
## holographic projection emanated from a gutted CRT monitor. A miniature
## casino, spitting digital confetti and pixelated jazz notes into the gloom."
## An old bank with four columns and a neon wheel over them, thrown up by the
## glass of the monitor it stands on. The wheel is given a push, runs down, is
## given another. What it hides: now and then it stops on the gold.

const CREAM := Color(0.74, 0.62, 0.50)
const PALE := Color(0.86, 0.75, 0.60)
const WINE := Color(0.36, 0.10, 0.14)
const PINK := Color(1.0, 0.16, 0.42)
const GOLD := Color(1.0, 0.70, 0.22)
const TEAL := Color(0.16, 0.90, 0.82)
const CASE := Color(0.60, 0.55, 0.43)

var _speed := 0.32
var _push_in := 4.0
var _land := -1.0                          # seconds left until it rests on the gold
var _from := 0.0
var _to := 0.0


func _paint() -> void:
	_tone = PINK
	_glass = Color(0.06, 0.62, 0.52)
	_glass_at = 5.0
	glow(Vector3(0, 0.6, 26), 34.0, Color(0.20, 0.02, 0.07), 5, 0.0, 1.3)
	glow(Vector3(0, 0.6, 2), 48.0, Color(0.01, 0.075, 0.065), 4)
	board(-26, -26, 26, 26)
	# the monitor, on its back, its case half gone
	for x in range(-23, 24):
		for z in range(-19, 21):
			var r := maxf(absf(x) / 23.5, absf(z - 0.5) / 20.0)
			var corner := Vector2(maxf(0.0, absf(x) - 19.0), maxf(0.0, absf(z - 0.5) - 15.5)).length()
			if corner > 4.6:
				continue
			for y in range(1, 6):
				if x > 14 and z > 6 and y > 1 and x + z > 24:      # a corner broken away
					continue
				var edge := r > 0.90 or corner > 3.4
				if y < 5 and not edge:
					continue
				if y == 5 and not edge:
					var glass := Vector2(maxf(0.0, absf(x) - 16.0), maxf(0.0, absf(z - 0.5) - 13.0)).length() < 3.6
					if glass:
						put(x, 5, z, Color(0.10, 0.62, 0.60).lerp(Color(0.30, 0.95, 0.80), 0.4 * maxf(0.0, 1.0 - Vector2(x, z).length() / 18.0)), SCREEN)
						continue
				var c := CASE * (1.0 if y == 5 else 0.78)
				if y > 1 and y < 5 and z == 20 and x < 6 and posmod(x, 2) == 0:      # its slots
					c = Color(0.06, 0.05, 0.05)
				if y == 3 and z == 20 and x > 7 and x < 14:
					c = [Color(0.10, 0.09, 0.08), Color(0.10, 0.09, 0.08), CASE, Color(0.72, 0.12, 0.10), CASE, Color(0.10, 0.09, 0.08)][x - 8]
				put(x, y, z, c)
	cut(-21, 0, -16, 13, 0, 17)
	for i in 7:                                # what hangs out of it
		var c: Color = [Color(0.80, 0.16, 0.10), Color(0.85, 0.62, 0.12), Color(0.12, 0.35, 0.72), Color(0.14, 0.55, 0.25)][i % 4]
		for k in 6:
			put(17 + int(h(i) * 5) + k / 2, maxi(1, 4 - k + int(h(i + 9.0) * 2)), 12 + i + (k % 2 if i % 2 == 0 else 0), c)
	for i in 3:
		put(-20 + i * 2, 4, 21, [Color(0.3, 1, 0.5), Color(1, 0.6, 0.2), Color(0.25, 0.22, 0.17)][i], CHASE if i < 2 else STONE, i * 0.4)
	# three steps
	for s in 3:
		box(-16 + s, 6 + s, 6, 16 - s, 6 + s, 14 - s, PALE.lerp(CREAM, 0.4))
	# the bank
	box(-16, 6, -13, 16, 20, 7, CREAM)
	for y in [9, 12, 15]:                      # its big stones
		for x in range(-16, 17):
			for z in [-13, 7]:
				put(x, y, z, CREAM * 0.84)
		for z in range(-13, 8):
			for x in [-16, 16]:
				put(x, y, z, CREAM * 0.84)
	for side in [-1, 1]:                       # tall windows, front and sides, a round head on each
		for k in 2:
			var x0: int = side * 10 - 1
			for x in range(x0, x0 + 3):
				for y in range(10, 18):
					if y == 17 and x != x0 + 1:
						continue
					put(x, y, 7, Color(0.20, 0.10, 0.09) if y == 14 else (Color(1.0, 0.40, 0.26) if y < 14 else Color(1.0, 0.66, 0.36)), STONE if y == 14 else WINDOW, 0.94, h(side * 3.0 + 1.0))
		for k in 4:
			for z in range(-11 + k * 5, -8 + k * 5):
				for y in range(10, 18):
					if y == 17 and z != -10 + k * 5:
						continue
					put(side * 16, y, z, Color(1.0, 0.54, 0.34), WINDOW, 0.75, h(k * 7.0 + side))
	for x in range(-3, 4):                     # the doors: gold light, somebody always coming or going
		for y in range(9, 17):
			if absi(x) == 3 and y == 16:
				continue
			var bar := absi(x) == 3 or y == 16 or x == 0
			put(x, y, 7, Color(0.62, 0.40, 0.14) if bar else Color(1.0, 0.76, 0.36), STONE if bar else WINDOW, 1.0, 0.31)
	for x in range(-2, 3):                     # and a wine red carpet down the steps
		put(x, 8, 12, WINE * 1.3)
		put(x, 7, 13, WINE * 1.3)
		put(x, 6, 14, WINE * 1.3)
		for z in range(8, 12):
			put(x, 8, z, WINE * 1.4)
	for x0 in [-15, -7, 5, 13]:                # the columns
		box(x0, 9, 9, x0 + 2, 9, 11, PALE)
		for y in range(10, 19):
			for x in range(x0, x0 + 3):
				for z in range(9, 12):
					if (x == x0 or x == x0 + 2) and (z == 9 or z == 11) and y > 10 and y < 18:
						continue
					put(x, y, z, PALE * (1.0 if x == x0 + 1 else 0.86))
	box(-17, 19, -14, 17, 20, 12, PALE)
	box(-18, 21, -15, 18, 21, 13, PALE * 1.06)
	for i in 34:                               # bulbs under the ledge
		put(-17 + i, 20, 13, GOLD, CHASE, i / 6.0)
	box(-16, 22, -13, 16, 22, 10, Color(0.26, 0.21, 0.19))
	# the sign
	box(-20, 22, 9, 20, 30, 10, Color(0.085, 0.050, 0.070))
	for x in range(-20, 21):
		for y in [22, 30]:
			put(x, y, 11, GOLD, CHASE, (x + 20 + (0 if y == 30 else 9)) / 8.0 * (1.0 if y == 30 else -1.0))
	for y in range(23, 30):
		for x in [-20, 20]:
			put(x, y, 11, GOLD, CHASE, (y + (3 if x > 0 else 0)) / 8.0 * signf(-x))
	glyphs([
		"#...###...##..###.#.#.#....#..#..#.###",
		"#...#.....#.#.#.#.#.#.#...#.#.##.#..#.",
		"#...##....##..#.#.#.#.#...###.#.##..#.",
		"#...#.....#.#.#.#.#.#.#...#.#.#..#..#.",
		"###.###...#.#.###.###.###.#.#.#..#..#."], -18, 28, 11, PINK)
	glow(Vector3(0, 26, 12), 15.0, Color(0.42, 0.04, 0.13), 1, 0.0, 2.1)
	# the wheel on top of it
	var cy := 38
	for x in range(-10, 11):
		for y in range(-10, 11):
			var r := Vector2(x, y).length()
			if r > 9.6 or y < -7:
				continue
			var a := fposmod(atan2(x, y) / TAU, 1.0)
			if r > 8.4:
				put(x, cy + y, 9, Color(0.56, 0.36, 0.12))
				put(x, cy + y, 10, GOLD, CHASE, a * 9.0)
			elif r > 3.2:
				put(x, cy + y, 9, Color(1, 1, 1, r / 9.0), WHEEL, a)
			elif r > 1.6:
				put(x, cy + y, 10, Color(0.78, 0.52, 0.18))
			else:
				put(x, cy + y, 11, Color(1.0, 0.84, 0.46), NEON)
			if r <= 9.0:
				put(x, cy + y, 8, Color(0.10, 0.06, 0.07))
	for i in 3:                                # the pointer
		for x in range(-i, i + 1):
			put(x, cy + 9 + i, 11, Color(1.0, 0.92, 0.62), NEON)
	for s in [-1, 1]:                          # what holds it up
		for k in 6:
			put(s * (9 - k / 2), 31 + k / 2, 8, Color(0.30, 0.20, 0.12))
	glow(Vector3(0, cy, 11), 15.0, Color(0.24, 0.10, 0.045))
	# the doorman, and two who can't decide
	_person(6, 9, 13, Color(0.55, 0.06, 0.10), Color(0.30, 0.17, 0.11), Color(0.75, 0.55, 0.18))
	part(1)
	_person(0, 0, 0, Color(0.20, 0.24, 0.42), Color(0.72, 0.50, 0.36), Color(0.10, 0.08, 0.07))
	_person(2, 0, 0, Color(0.72, 0.62, 0.40), Color(0.42, 0.26, 0.18), Color(0.16, 0.09, 0.07))
	part(0)
	for s in [-1, 1]:                          # brass posts and a rope
		for z in [9, 13]:
			for y in 3:
				put(s * 4, 9 - (0 if z == 9 else 2) + y, z, GOLD * 0.8)
	# jazz out of the door, and what comes out of the wheel
	for n in 4:
		var c: Color = [TEAL, PINK, GOLD, Color(0.55, 0.45, 1.0), TEAL][n]
		var s := h(n * 3.0 + 2.0)
		for p: Vector2 in ([Vector2(0, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, 2), Vector2(0, 3), Vector2(1, 3)] if n % 2 == 0 else [Vector2(0, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, 2), Vector2(0, 3), Vector2(1, 3), Vector2(2, 3), Vector2(3, 3), Vector2(3, 2), Vector2(3, 1), Vector2(3, 0), Vector2(2, 0)]):
			loose(Vector3(p.x, 13 + p.y, 12), c, NOTE, n % 2, s)
	for i in 170:
		loose(Vector3((h(i) - 0.5) * 9.0, cy + (h(i + 300.0) - 0.4) * 8.0, 12), [PINK, GOLD, TEAL, Color(0.95, 0.92, 0.85), Color(0.50, 0.42, 1.0)][i % 5], BURST, 0, h(i * 1.9))


func _person(x: int, y: int, z: int, coat: Color, skin: Color, hat: Color) -> void:
	put(x, y, z, coat * 0.55)
	put(x, y + 1, z, coat)
	put(x, y + 2, z, coat * 1.15)
	put(x, y + 3, z, skin)
	put(x, y + 4, z, hat)


func _found() -> void:                         # it runs down on the gold: 3.4 s, and then
	burst = -3.4
	_land = 3.4
	_from = turn
	var home := ceilf(turn) + 1.0              # the gold is the first of the twenty, and the pointer is over its middle
	_to = home - 0.025


func _alive(delta: float) -> void:
	neon = sputter(clock * 0.8, 3.0)
	if _land > 0.0:
		_land -= delta
		var k := 1.0 - maxf(_land, 0.0) / 3.4
		turn = lerpf(_from, _to, 1.0 - pow(1.0 - k, 2.6))
		_speed = 0.0
		_push_in = 5.5
	else:
		_push_in -= delta
		if _push_in < 0.0:                     # a hand gives it a push, and it runs down
			_push_in = rng.randf_range(9.0, 14.0)
			_speed += rng.randf_range(0.30, 0.42)
		_speed *= exp(-0.34 * delta)
		if burst > 5.0 or burst < 0.0:
			turn += _speed * delta
	quick = move_toward(quick, 1.0 if burst >= 0.0 and burst < 2.6 else 0.0, delta * (6.0 if burst < 1.0 else 0.8))
	torn = 0.9 if burst > 3.6 and burst < 3.85 else 0.0      # and the old monitor loses its hold for a moment
	# the two of them: up to the carpet, a word, and away again
	var t := fposmod(clock * 0.045, 1.0)
	var x := -19.0
	var y := 6.0
	if t < 0.35:
		x = lerpf(-19.0, -7.0, smoothstep(0.0, 0.35, t))
	elif t < 0.62:
		x = -7.0
	else:
		x = lerpf(-7.0, -19.0, smoothstep(0.62, 1.0, t))
	var going_ := t < 0.35 or t > 0.62
	y += absf(sin(clock * 5.0)) * 0.35 if going_ else 0.0
	rigs[1] = at_(x, y, 16.0)
