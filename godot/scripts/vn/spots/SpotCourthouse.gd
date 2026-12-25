extends "res://scripts/vn/spots/SpotKit.gd"
## XI, Justice: Graustark Parish Courthouse (draft 1, 2026-12-25). Andy's
## locale map: "Italianate town courthouse: square brick block + clock tower at
## one corner + four-column portico facing the town square". Chapter 11: "He
## had called at three-eleven AM", and the phone that rang where nobody took
## it. What it hides: the clock runs on to eleven past three, one office is
## lit, and a phone buzzes in it.

const BRICK := Color(0.44, 0.215, 0.145)
const PALE := Color(0.76, 0.69, 0.57)

var _hands := 0.6                          # hours


func _paint() -> void:
	board(-17, -17, 17, 17)
	ground(-17, 6, 17, 17, Color(0.115, 0.175, 0.070), 0.35)
	for z in range(6, 18):                     # the square: paths to the steps
		for x in range(-7, 2):
			if absi(x + 3) < 2 or z in [12, 13]:
				put(x, 0, z, PALE * (0.55 + 0.2 * h(x * 3.0 + z)))
	for x in range(-17, 18):
		put(x, 0, 12, PALE * 0.55)
		put(x, 0, 13, PALE * 0.60)
	brick(-15, 1, -14, 9, 15, 3, BRICK)
	for x in range(-16, 11):                   # a cornice on brackets
		for z in [4, -15]:
			put(x, 16, z, PALE)
			if posmod(x, 3) == 0:
				put(x, 15, z, PALE * 0.8)
			put(x, 17, z, PALE * 1.12)
	for z in range(-15, 5):
		for x in [-16, 10]:
			put(x, 16, z, PALE)
			put(x, 17, z, PALE * 1.12)
	for x in range(-15, 10):
		for z in range(-14, 4):
			put(x, 16, z, Color(0.20, 0.19, 0.20))
	for x in range(-15, 10):
		put(x, 8, 3, PALE * 0.9)
		put(x, 1, 4, PALE * 0.7)
	for x: int in [-14, -10, 3, 7]:            # round-headed windows, most of them dark
		for y: int in [3, 10]:
			if x == 7 and y == 10:
				continue
			pane(x, y, 3, 2, 3, AMBER, 0.12, 0, PALE)
	for z: int in [-12, -8, -4, 0]:
		for y: int in [3, 10]:
			pane(9, y, z, 2, 3, AMBER, 0.15, 1, PALE)
			pane(-15, y, z, 2, 3, AMBER, 0.15, 1, PALE, -1)
	# the one that is not dark
	for x in range(-7, 1):
		for y in range(10, 14):
			if x in [-5, -2]:
				put(x, y, 3, PALE * 0.9)
			elif x in [-7, -6, -1, 0] or true:
				put(x, y, 3, Color(1.0, 0.74, 0.42), LAMP, 1)
	for x in range(-8, 2):
		put(x, 14, 4, PALE * 1.1)
		put(x, 9, 4, PALE)
	for q: Array in [[-4, 10], [-3, 10], [-4, 11]]:      # a desk, and on it the phone
		put(q[0], q[1], 3, Color(0.16, 0.09, 0.06))
	put(-3, 11, 3, Color(0.35, 1.0, 0.60), LAMP, 2)
	glow(Vector3(-3, 11.5, 5), 8.0, Color(0.36, 0.21, 0.08), 2, 1)
	glow(Vector3(-3, 11, 5), 5.0, Color(0.05, 0.34, 0.15), 2, 2)
	for s in [-1, 1]:                          # it buzzes
		for k in 3:
			for i in range(-2 - k, 3 + k):
				var a := i * 0.24 / (1.0 + k * 0.18)
				loose(Vector3(-3.0 + s * (5.0 + k * 1.5) * cos(a), 11.6 + (5.0 + k * 1.5) * sin(a) * 0.62, 5.0), Color(0.42, 1.0, 0.62), TINY, [5.0, 6.0, 9.0][k], 0.5)
	# the portico: under the lit office, four columns and a low gable
	for x in range(-10, 5):
		for z in range(4, 9):
			for k in 1:
				put(x, 1, z, PALE * 0.8)
			put(x, 8, z, PALE * (1.0 if z != 8 else 1.1))
	for s in 3:
		for x in range(-9 - s, 4 + s):
			put(x, 1 if s < 1 else 0, 9 + s, PALE * (0.85 - 0.12 * s))
	for x: int in [-9, -5, -1, 3]:
		for q: Vector2i in [Vector2i(0, 0), Vector2i(0, 1)]:
			for y in range(2, 8):
				put(x + q.x, y, 7 + q.y, PALE * (1.15 if y in [2, 7] else 1.0))
	for k in 1:
		for x in range(-10, 5):
			put(x, 9, 8, PALE * 1.2)
	letters("COURT", Vector3(-3, 8.0, 8.7), Color(0.22, 0.15, 0.11), 0.0, Vector3(1, 0, 0), 0.34)
	for x in range(-5, 0):
		for y in range(2, 7):
			put(x, y, 3, Color(0.26, 0.15, 0.10) if x != -3 else Color(1.0, 0.64, 0.30), STONE if x != -3 else WINDOW, 1.0, 0.2)
	# the clock tower
	brick(6, 1, 0, 14, 27, 8, BRICK * 1.04)
	for y: int in [16, 27]:
		box(5, y, -1, 15, y, 9, PALE * 1.05)
	for y in range(1, 27):
		for q: Vector2i in [Vector2i(6, 8), Vector2i(14, 8), Vector2i(14, 0), Vector2i(6, 0)]:
			put(q.x, y, q.y, PALE * (0.95 if y % 2 == 0 else 0.8))
	pane(9, 3, 8, 3, 6, Color(0.34, 0.20, 0.12), 0.0, 0, PALE, 1, STONE)
	for m: Array in [[10, 22, 9, 0], [15, 22, 4, 1]]:
		for i in range(-4, 5):
			for j in range(-4, 5):
				var r := Vector2(i, j).length()
				if r > 4.4:
					continue
				var edge := r > 3.5
				var c := Color(0.30, 0.22, 0.16) if edge else Color(1.0, 0.90, 0.68)
				var at := Vector3i(m[0] + i, m[1] + j, m[2]) if int(m[3]) == 0 else Vector3i(m[0], m[1] + j, m[2] + i)
				put(at.x, at.y, at.z, c, STONE if edge else LAMP, 5)
		for i in 12:
			var a := i * TAU / 12.0
			var p := Vector2(sin(a), cos(a)) * 3.0
			loose(Vector3(m[0] + p.x, m[1] + p.y, m[2] + 0.45) if int(m[3]) == 0 else Vector3(m[0] + 0.45, m[1] + p.y, m[2] - p.x), Color(0.22, 0.14, 0.10), TINY, 0.0, 0.5)
	glow(Vector3(10, 22, 10), 9.0, Color(0.30, 0.24, 0.14), 2, 5)
	for k in 5:                                # its roof, and a vane
		box(6 + k, 28 + k * 2, k, 14 - k, 29 + k * 2, 8 - k, Color(0.24, 0.33, 0.31) * (1.0 + 0.09 * k))
	for y in range(38, 42):
		put(10, y, 4, IRON * 1.5)
	part(6)
	for x in range(-2, 3):
		put(x, 0, 0, Color(0.76, 0.55, 0.22))
	put(2, 1, 0, Color(0.76, 0.55, 0.22))
	for n in 2:                                # the hands, on both faces
		for face in 2:
			part(1 + n + face * 2)
			for k in (7 if n == 0 else 4):
				loose(Vector3(0, k * 0.5, 0), Color(0.10, 0.055, 0.05), TINY, 0.0, 0.5)
				if n == 1:
					loose(Vector3(0.3, k * 0.5, 0), Color(0.10, 0.055, 0.05), TINY, 0.0, 0.5)
	part(0)
	# a statue in the square, two lamps, a flag, a live oak
	box(11, 1, 13, 13, 3, 15, PALE * 0.8)
	for q: Array in [[12, 4, 14], [12, 5, 14], [12, 6, 14], [12, 7, 14], [11, 6, 14], [13, 6, 14], [14, 6, 14], [10, 7, 14]]:
		put(q[0], q[1], q[2], Color(0.26, 0.42, 0.36))
	for x in [9, 11]:                          # she holds scales
		pass
	loose(Vector3(9.4, 6.2, 14), Color(0.62, 0.52, 0.22), TINY, 0.0, 0.5)
	loose(Vector3(10.6, 5.8, 14), Color(0.62, 0.52, 0.22), TINY, 0.0, 0.5)
	lamp_post(-8, 11, 8, 6)
	lamp_post(3, 11, 8, 6)
	for y in range(1, 9):
		put(-13, y, 9, Color(0.21, 0.15, 0.11))
	crown(-13, 11, 9, 4.4, Color(0.030, 0.070, 0.040), Color(0.19, 0.30, 0.12))
	moss(-15, 8, 11, 3)
	moss(-11, 8, 12, 4)


func _alive(delta: float) -> void:
	lamps[6] = 0.94 + 0.06 * sin(clock * 1.2)
	lamps[5] = 0.95
	var t := burst
	var want := 0.6 + clock / 240.0            # its own time, not ours
	if t < 13.0:
		_hands += (3.0 + 11.0 / 60.0 - _hands) * (1.0 - exp(-2.6 * delta)) if t < 11.0 else 0.0
	else:
		_hands += clampf(want - _hands, -0.5 * delta, 0.5 * delta)
	for face in 2:
		var mid := Vector3(10, 22, 10.0) if face == 0 else Vector3(16.0, 22, 4)
		for n in 2:
			var a := -TAU * (_hands if n == 0 else _hands / 12.0)
			rigs[1 + n + face * 2] = Transform3D(Basis(Vector3.UP, PI / 2 * face) * Basis(Vector3.BACK, a), mid * V)
	var lit := between(t, 1.2, 12.4, 0.12)
	if t > 1.2 and t < 1.7:
		lit *= 0.4 + 0.6 * float(sin(t * 60.0) > 0.0)
	lamps[1] = 0.035 + 0.98 * lit
	var ring := 0.0
	if t > 2.6 and t < 10.4:
		var u := fposmod(t - 2.6, 2.6)
		ring = 1.0 if (u < 0.55 or (u > 0.8 and u < 1.35)) else 0.0
	var buzz := ring * (0.7 + 0.3 * sin(clock * 70.0))
	lamps[2] = 0.04 + 1.1 * buzz
	for k in 3:
		lamps[[3, 4, 7][k]] = buzz * float(fposmod(t * 6.0, 4.0) > k)
	wash = Color(0.4, 1.0, 0.55) * buzz * 0.5
	wash_at = Vector3(-3, 11, 6)
	wash_far = 10.0
	rigs[6] = stand(Vector3(10, 42, 4), 0.6 * sin(clock * 0.33) + 0.25 * sin(clock * 1.1))
