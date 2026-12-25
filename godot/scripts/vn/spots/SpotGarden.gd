extends "res://scripts/vn/spots/SpotKit.gd"
## XIX, the Sun: Solenade Memorial Garden (draft 1, 2026-12-25). Andy's locale
## map: "Walled garden with a single oak in the center, brick paths, simple
## bronze sundial, low limestone bench wall"; the gauntlet: "the longest
## afternoon in June". In here it is always that afternoon. Chapter 19: "A
## shaft of late-morning sunlight … the dust motes performed their intricate
## silent ballet … the dust motes have a pattern … The dust motes clustered."
## What it hides: the pattern.

const LIME := Color(0.80, 0.73, 0.58)
const PATH := Color(0.50, 0.24, 0.16)


func _paint() -> void:
	board(-17, -17, 17, 17, Color(0.080, 0.100, 0.045))
	for x in range(-16, 17):                   # grass, brick paths that cross, a ring round the oak
		for z in range(-16, 17):
			var r := Vector2(x + 3, z + 3).length()
			var on := absi(x + 3) < 2 or absi(z + 3) < 2 or absf(r - 8.0) < 1.2
			var n := h(floorf(x / 2.0) * 3.0 + floorf(z / 2.0) * 7.0)
			var c := Color(0.20, 0.30, 0.085).lerp(Color(0.32, 0.40, 0.12), n)
			if on and r > 3.0:
				c = PATH * (0.85 + 0.35 * h(floorf((x + z % 2) / 2.0) * 5.0 + z * 3.0))
			put(x, 0, z, c)
	for i in range(-16, 17):                   # the wall, a coping on it, a gate in front
		for q: Array in [[i, -16], [i, 16], [-16, i], [16, i]]:
			if int(q[1]) == 16 and i > -7 and i < 1:
				continue
			for y in range(1, 6):
				put(q[0], y, q[1], LIME * (0.80 + 0.10 * h(floorf(i / 3.0) + y * 7.0)))
			put(q[0], 6, q[1], LIME * 1.12)
			if h(i * 3.0 + int(q[0])) > 0.72:
				moss(q[0], 5, int(q[1]) + (1 if int(q[1]) == 16 else 0), 1 + int(h(i) * 3))
	for x: int in [-7, 1]:
		for y in range(1, 10):
			put(x, y, 16, LIME)
		put(x, 10, 16, LIME * 1.2)
		put(x, 11, 16, LIME * 1.1)
	for x in range(-6, 1):                     # the gate stands open
		pass
	for y in range(1, 9):
		for k in 3:
			if y in [1, 8] or k == 2 or k == 0:
				put(-6, y, 17 - k - 1, IRON * 1.3)
				put(0, y, 17 - k - 1, IRON * 1.3)
	# the oak, and a bench round nothing in particular
	for y in range(1, 11):
		var r := 2 if y < 3 else 1
		for x in range(-r, r + 1):
			for z in range(-r, r + 1):
				if absi(x) + absi(z) <= r + 1:
					put(-3 + x, y, -3 + z, Color(0.24, 0.165, 0.115) * (1.0 if (x + y) % 2 == 0 else 0.85))
	for k in 6:
		for s in [-1, 1]:
			put(-3 + s * (1 + k), 8 + k / 2, -3 + (k % 2), Color(0.22, 0.15, 0.105))
	for m: Array in [[-3, 16, -4, 6.6], [-8, 14, -1, 4.6], [2, 14, -6, 4.8], [-5, 14, -8, 4.6]]:
		crown(m[0], m[1], m[2], m[3], Color(0.060, 0.105, 0.040), Color(0.40, 0.46, 0.13), 1.4, 0.35)
	for i in 5:
		moss(-9 + i * 3, 11, -1 + (i % 3) - 1, 2 + i % 3)
	for x in range(-14, -6):
		put(x, 1, 9, LIME * 0.8 if x in [-14, -13, -8, -7] else LIME * 0.0)
		put(x, 2, 9, LIME * 1.05)
		put(x, 2, 10, LIME * 1.05)
	for i in 60:                               # beds along the walls
		var a := h(i)
		var x := int(-15 + a * 30)
		var z := -14 if i % 3 == 0 else (14 if i % 3 == 1 else int(-14 + a * 28))
		if i % 3 == 2:
			x = 14 if i % 2 == 0 else -14
		if absi(x + 3) < 4 and z > 10 or _cells[0].has(Vector3i(x, 1, z)):
			continue
		put(x, 1, z, Color(0.18, 0.30, 0.09), LEAF, 0.15)
		put(x, 2, z, [Color(1.0, 0.72, 0.18), Color(0.95, 0.42, 0.24), Color(1.0, 0.92, 0.66), Color(0.80, 0.40, 0.62)][i % 4], LEAF, 0.3)
	# the sundial
	disc(8, 1, 6, 2.2, LIME * 0.85)
	for y in range(2, 5):
		put(8, y, 6, LIME)
	disc(8, 5, 6, 1.5, Color(0.62, 0.44, 0.17))
	put(8, 6, 6, Color(0.80, 0.60, 0.24))
	put(8, 7, 5, Color(0.80, 0.60, 0.24))
	# the light, slantwise, and what is in it
	part(1)
	glow(Vector3(0, 0, 0), 84.0, Color(0.46, 0.34, 0.14), 8, 0.0, 0.26)
	glow(Vector3(0, 0, 0), 78.0, Color(0.30, 0.22, 0.09), 8, 0.0, 0.14)
	part(0)
	glow(Vector3(8, 0.7, 6), 14.0, Color(0.42, 0.29, 0.09), 4)
	part(2)                                    # a sun: a ring, a heart, eight rays that lean
	for i in 26:
		var a := i * TAU / 26.0
		loose(Vector3(cos(a) * 3.0, sin(a) * 3.0, 0), Color(1.0, 0.80, 0.34), MOTE, 6.0, h(i))
	for i in 8:
		var a := i * TAU / 8.0
		for k in 5:
			var b := a + k * 0.075
			loose(Vector3(cos(b), sin(b), 0) * (4.3 + k * 0.62), Color(1.0, 0.86, 0.46), MOTE, 6.0, h(i * 5.0 + k + 60.0))
	for i in 9:
		var a := i * TAU / 8.0
		var r := 0.0 if i == 8 else 1.1
		loose(Vector3(cos(a) * r, sin(a) * r, 0), Color(1.0, 0.93, 0.70), MOTE, 6.0, h(i + 120.0))
	part(3)                                    # one white butterfly
	loose(Vector3(0, 0, 0), Color(0.16, 0.12, 0.10), TINY, 0.0, 0.5)
	for s in 2:
		part(4 + s)
		for q: Vector2 in [Vector2(0, 0.5), Vector2(0, 1.0), Vector2(0.5, 0.75)]:
			loose(Vector3(q.x, 0, q.y * (1 if s == 0 else -1)), Color(1.0, 0.98, 0.90), TINY, 0.0, 0.5)
	part(0)


func _alive(_delta: float) -> void:
	var t := burst
	lamps[7] = between(t, 0.4, 8.2, 2.2)
	rigs[1] = Transform3D(Basis(Vector3.UP, 0.35) * Basis(Vector3.BACK, -PI * 0.32), Vector3(-12, 42, 12) * V)
	rigs[2] = Transform3D(Basis(Vector3.UP, 0.25 + 0.10 * sin(clock * 0.3)) * Basis(Vector3.BACK, 0.16 * t if t < 9.0 else 0.0), Vector3(7, 14.5, 7) * V)
	wash = Color(1.15, 0.86, 0.42) * (1.35 + 0.12 * sin(clock * 0.4) + 0.4 * lamps[7])
	wash_at = Vector3(5, 13, 7)
	wash_far = 24.0
	var a := clock * 0.37
	var at := Vector3(6 + 7.0 * sin(a), 8 + 3.0 * sin(a * 2.3) + 0.7 * sin(clock * 5.0), 6 + 6.0 * cos(a * 1.4))
	var fly := stand(at, atan2(sin(a * 1.4) * 8.4, cos(a) * 7.0))
	rigs[3] = fly
	for s in 2:
		rigs[4 + s] = fly * Transform3D(Basis(Vector3.RIGHT, (-1.0 if s == 0 else 1.0) * (0.5 + 0.8 * sin(clock * 13.0))), Vector3.ZERO)
