extends "res://scripts/vn/spots/SpotKit.gd"
## I, the Magician: the Cathedral of Rust and Code (draft 1, 2026-12-25).
## Andy's locale map: "Converted 1920s warehouse, brick + corrugated tin roof,
## cathedral windows blocked with sheet metal, satellite dish + antenna farm on
## roof". Somebody is soldering in there: blue light jumps behind the sheets.
## What it hides: the doors run back, and there is a tiny Frasier at a tiny
## table with a tiny city on it, noise round their head like a halo and the
## infinity sign over it. They have wheeled it out to look at it in the air. The model Frasier would not nest: here it is anyway.

const WALL := Color(0.36, 0.195, 0.145)
const TIN := Color(0.44, 0.42, 0.40)
const SHEET := Color(0.30, 0.31, 0.33)
const BLUE := Color(0.42, 0.72, 1.0)

var _arc := 0.0
var _arc_for := 0.0
var _dish := 0.3
var _dish_to := 0.3


func _paint() -> void:
	_tone = Color(1.0, 0.72, 0.2)
	board(-17, -17, 17, 17)
	ground(-15, 8, 15, 17, Color(0.16, 0.13, 0.115), 0.4)
	brick(-13, 1, -14, 13, 15, 7, WALL)
	for x in [-13, -5, 5, 13]:                 # piers up the front
		for y in range(1, 16):
			put(x, y, 8, WALL * (0.92 if y % 2 == 0 else 0.80))
	gable(-14, -15, 14, 8, 15, TIN, 0, 2, WALL * 0.95, 0.34)
	for x in range(-14, 15):                   # the coping of the gable
		put(x, 15 + mini(x + 14, 14 - x) / 2, 8, Color(0.52, 0.46, 0.40))
	# the windows, tall and pointed, sheeted over; the light finds the gaps
	for m: Array in [[-9, 0, 7], [9, 0, 7], [-13, 1, -10], [-13, 1, -4], [-13, 1, 2], [13, 1, -10], [13, 1, -4], [13, 1, 2]]:
		for i in range(-2, 3):
			for y in range(4, 14 - absi(i)):
				var gap := h(i * 5.0 + floorf(y / 2.0) * 3.0 + float(m[0]) + float(m[2])) > 0.70 or (i == 0 and y > 9)
				var edge := absi(i) == 2 or y == 4 or y == 13 - absi(i)
				var at := Vector3i(int(m[0]) + i, y, 7) if int(m[1]) == 0 else Vector3i(int(m[0]), y, int(m[2]) + i)
				if edge:
					put(at.x, at.y, at.z, Color(0.50, 0.44, 0.38))
				elif gap:
					put(at.x, at.y, at.z, BLUE, LAMP, 1)
				else:
					put(at.x, at.y, at.z, SHEET * (0.8 + 0.4 * h(floorf(y / 3.0) + i * 0.4)))
	glow(Vector3(-9, 9, 9), 8.0, Color(0.05, 0.10, 0.17), 2, 1)
	glow(Vector3(9, 9, 9), 8.0, Color(0.05, 0.10, 0.17), 2, 1)
	for x in range(-2, 3):                     # a round one over the doors
		for y in range(-2, 3):
			var r := Vector2(x, y).length()
			if r < 2.5:
				put(x, 18 + y, 8, Color(0.50, 0.44, 0.38) if r > 1.6 else BLUE, STONE if r > 1.6 else LAMP, 1)
	# inside
	cut(-4, 1, 6, 4, 12, 8)
	cut(-12, 1, -13, 12, 1, 6)
	for x in range(-7, 8):
		for z in range(-6, 8):
			put(x, 0, z, Color(0.15, 0.10, 0.08))
		for y in range(1, 13):
			put(x, y, -6, Color(0.10, 0.085, 0.10) * (1.0 + 0.6 * h(floorf(x / 2.0) * 3.0 + floorf(y / 3.0) * 7.0)))
	for y in [4, 8]:                           # shelves of old sets at the back
		for x in range(-7, 8):
			put(x, y, -5, Color(0.23, 0.15, 0.10))
			if h(x * 3.0 + y) > 0.45:
				put(x, y + 1, -5, [Color(0.30, 0.95, 0.60), Color(0.36, 0.26, 0.17), Color(1.0, 0.45, 0.2)][int(h(x * 7.0 + y) * 2.99)], WINDOW, 0.6)
	part(5)                                    # the table, on castors
	box(-4, 3, 1, 4, 3, 4, Color(0.34, 0.21, 0.12))
	for q: Vector2i in [Vector2i(-4, 1), Vector2i(4, 1), Vector2i(-4, 4), Vector2i(4, 4)]:
		put(q.x, 1, q.y, Color(0.20, 0.12, 0.08))
		put(q.x, 2, q.y, Color(0.20, 0.12, 0.08))
	for x in range(-7, 8):                     # and the city on it, at half a block
		for z in range(0, 6):
			var tall_ := 1 + int(h(x * 3.0 + z * 11.0) * 2.6)
			for y in (tall_ if absi(x - 1) > 0 else 0):
				loose(Vector3(x * 0.55, 3.75 + y * 0.5, 1.2 + z * 0.55), Color(1.0, 0.66, 0.22) * (0.6 + 0.7 * h(x + y * 5.0 + z * 3.0)), TINY, 4.0, h(x * 1.7 + y + z * 0.9))
	glow(Vector3(0, 5, 3), 9.0, Color(0.42, 0.23, 0.07), 2, 2)
	glow(Vector3(0, 0.4, 6), 9.0, Color(0.30, 0.17, 0.05), 6, 2)
	part(3)                                    # Frasier: locs, glasses, a dark work shirt
	person(Color(0.17, 0.20, 0.27), Color(0.13, 0.11, 0.11), Color(0.36, 0.215, 0.14), Color(0.075, 0.050, 0.045), true)
	for x in [-1, 2]:
		for y in [4, 5]:
			put(x, y, -1, Color(0.075, 0.050, 0.045))
	for x in [0.0, 1.0]:
		loose(Vector3(x, 5.2, 0.42), Color(0.75, 0.92, 1.0), TINY, 5.0, 0.5)
	for i in 44:
		var a := h(i) * TAU
		loose(Vector3(0.5 + cos(a) * 2.7, 5.8 + sin(a) * 2.7, -0.6), Color(0.70, 0.86, 1.0) if i % 3 != 0 else Color(0.95, 0.95, 0.90), MOTE, 0.8, h(i + 50.0))
	for r in 3:
		var row: String = [".##.##.", "#..#..#", ".##.##."][r]
		for i in 7:
			if row[i] == "#":
				loose(Vector3(0.5 + (i - 3) * 0.6, 9.7 - r * 0.6, -0.4), Color(1.0, 0.78, 0.26), TINY, 5.0, h(i * 0.31))
	glow(Vector3(0.5, 9, -0.4), 5.0, Color(0.36, 0.24, 0.06), 2, 3)
	part(1)                                    # its two doors, on a rail
	for x in range(-4, 1):
		for y in range(1, 13):
			put(x, y, 0, Color(0.42, 0.20, 0.11) * (1.0 if x % 2 == 0 else 0.82) if y % 6 != 1 else Color(0.25, 0.14, 0.10))
	part(2)
	for x in range(1, 5):
		for y in range(1, 13):
			put(x, y, 0, Color(0.42, 0.20, 0.11) * (1.0 if x % 2 == 0 else 0.82) if y % 6 != 1 else Color(0.25, 0.14, 0.10))
	part(0)
	for x in range(-10, 11):
		put(x, 13, 8, IRON * 1.6)
	# the roof: aerials, and a dish that listens
	for m: Array in [[-9, -9, 15], [-4, -12, 19], [7, -12, 13]]:
		var y0 := 16 + mini(int(m[0]) + 14, 14 - int(m[0])) / 2
		for y in range(y0, y0 + int(m[2])):
			put(m[0], y, m[1], Color(0.36, 0.34, 0.33))
		for k in 3:
			var y: int = y0 + int(m[2]) - 3 - k * 3
			for i in range(-3 + k, 4 - k):
				put(int(m[0]) + i, y, m[1], Color(0.50, 0.47, 0.44))
		put(m[0], y0 + int(m[2]), m[1], Color(1.0, 0.16, 0.10), LAMP, 4)
		glow(Vector3(m[0], y0 + int(m[2]), m[1]), 4.0, Color(0.42, 0.035, 0.02), 2, 4)
	for y in range(17, 23):
		put(9, y, -2, Color(0.40, 0.38, 0.36))
	part(4)
	for x in range(-5, 6):
		for y in range(-5, 6):
			var r := Vector2(x, y).length()
			if r < 5.3:
				put(x, y, int(r * r / 11.0), Color(0.70, 0.67, 0.62) * (1.0 - 0.05 * r) if r < 4.4 else Color(0.56, 0.36, 0.24))
	for z in range(1, 5):
		put(0, 0, z, IRON * 1.5)
	put(0, 0, 5, Color(0.42, 0.95, 0.70), LAMP, 5)
	part(0)
	for i in 3:                                # what did not fit inside
		var x := -12 + i * 3
		box(x, 1, 11 + i % 2, x + 1, 2 + i % 2, 12 + i % 2, [Color(0.36, 0.30, 0.24), Color(0.22, 0.24, 0.26), Color(0.44, 0.38, 0.28)][i])
		put(x, 2, 12 + i % 2, Color(0.30, 0.90, 0.55), SCREEN)
	lamp_post(13, 12, 10, 6)


func _alive(delta: float) -> void:
	_arc_for -= delta
	if _arc_for < 0.0:
		_arc_for = rng.randf_range(0.25, 1.3) if _arc < 0.5 else rng.randf_range(0.5, 2.6)
		_arc = 0.0 if _arc > 0.5 else 1.0
	var hiss := _arc * (0.65 + 0.35 * sin(clock * 53.0) * sin(clock * 37.0))
	lamps[1] = 0.30 + 0.95 * hiss
	var open_ := between(burst, 0.2, 8.6, 1.5)
	wash = Color(0.55, 0.75, 1.1) * (0.35 + 1.5 * hiss) * open_ + Color(0.75, 0.45, 0.16) * open_
	wash_at = Vector3(0, 8, 9)
	wash_far = 13.0
	rigs[1] = at_(-4.4 * open_, 0, 8)
	rigs[2] = at_(4.4 * open_, 0, 8)
	lamps[2] = 0.9 + 0.1 * sin(clock * 1.3)
	var up := between(burst, 2.6, 8.2, 0.7)
	lamps[3] = up * (0.92 + 0.08 * sin(clock * 5.0))
	var out := 9.0 * between(burst, 0.9, 8.2, 1.7)
	rigs[5] = at_(0, 0, out)
	rigs[3] = stand(Vector3(-0.5 + 0.4 * sin(clock * 0.5), 1, -1.6 + out), 0.18 * sin(clock * 0.7), Vector3(0.16 * (1.0 - up), 0, 0))
	lamps[4] = 1.0 if fposmod(clock, 2.6) < 0.35 else 0.10
	lamps[5] = 0.6 + 0.4 * sin(clock * 3.0)
	lamps[6] = 0.95
	if fposmod(clock, 9.0) < delta:
		_dish_to = rng.randf_range(-0.9, 1.1)
	_dish = move_toward(_dish, _dish_to, delta * 0.35)
	rigs[4] = stand(Vector3(9, 25, -2), _dish, Vector3(-0.55, 0, 0))
