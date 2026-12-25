extends "res://scripts/vn/spots/SpotKit.gd"
## II, the High Priestess: Elicia's Curio & Archive (draft 1, 2026-12-25).
## Andy's locale map: "Narrow shotgun storefront with deep dark interior, tall
## French Quarter pilasters, 'ARCHIVE' sign in faded gilt". Chapter 2 has the
## half packed boxes "like hungry mouths", the basil "dying with dignity" on
## the sill, and the mirror shard from the sinkhole's edge that throws the
## light back in twelve directions; the notes say it "returned twice".
## What it hides: Elicia puts the shard in the bin; and it is in the window.

const WALL := Color(0.52, 0.40, 0.36)
const GREEN := Color(0.10, 0.20, 0.17)
const GILT := Color(0.86, 0.62, 0.24)
const GLASSY := Color(0.80, 0.93, 1.0)
const CARD := Color(0.50, 0.33, 0.18)


func _paint() -> void:
	board(-17, -17, 17, 17)
	street(12)
	ground(-17, 7, 17, 11, Color(0.30, 0.26, 0.23), 0.25, 1)
	brick(-8, 1, -16, 8, 25, 6, WALL, 0.14)
	# the shopfront: dark green wood, two windows, a door set back
	box(-8, 1, 7, 8, 13, 7, GREEN)
	for x in [-8, -7, -3, 3, 7, 8]:
		for y in range(1, 14):
			put(x, y, 8, GREEN * (1.5 if y % 13 > 1 else 2.1))
	cut(-6, 4, 7, -4, 10, 7)
	cut(4, 4, 7, 6, 10, 7)
	cut(-6, 4, 6, -4, 10, 6)
	cut(4, 4, 6, 6, 10, 6)
	cut(-2, 2, 6, 2, 10, 7)
	for x in range(-7, 8):                     # what is behind: not much light, and a great many small things
		for y in range(2, 12):
			var n := h(x * 3.7 + y * 9.1)
			put(x, y, 2, Color(0.12, 0.075, 0.055) * (0.7 + n))
			if y % 3 != 0 and n > 0.45:
				put(x, y, 3, [Color(0.55, 0.30, 0.14), Color(0.20, 0.36, 0.34), Color(0.62, 0.50, 0.32), Color(0.46, 0.13, 0.12), Color(0.24, 0.20, 0.34)][int(h(x * 1.3 + y * 2.9) * 4.99)] * 0.9)
	for s in [-1, 1]:
		for x in range(-6, -3):
			put(s * x, 4, 6, Color(0.36, 0.22, 0.13))
			put(s * x, 4, 5, Color(0.36, 0.22, 0.13))
	for m: Array in [[-6, 5, Color(0.80, 0.62, 0.30)], [-5, 5, Color(0.36, 0.16, 0.12)], [-5, 6, Color(0.70, 0.62, 0.50)], [4, 5, Color(0.22, 0.42, 0.40)], [4, 6, Color(0.22, 0.42, 0.40)], [4, 7, Color(0.80, 0.60, 0.28)]]:
		put(m[0], m[1], 5, m[2])
	put(0, 11, 4, AMBER, LAMP, 1)
	glow(Vector3(0, 9, 7), 9.0, Color(0.24, 0.12, 0.04), 2, 1)
	for x in range(-8, 9):                     # the fascia, and the name in gilt that has mostly gone
		for y in range(11, 15):
			put(x, y, 8, GREEN * 0.75)
		put(x, 15, 8, GREEN * 2.0)
		put(x, 15, 9, GREEN * 2.3)
	letters("ARCHIVE", Vector3(0, 12.6, 8.7), GILT * 1.25, 0.0, Vector3(1, 0, 0), 0.60)
	# upstairs: long windows, a gallery with iron lace, the basil
	for x: int in [-6, -1, 4]:
		pane(x, 17, 6, 3, 7, Color(1.0, 0.70, 0.36), 0.75 if x < 4 else 0.35, 0, Color(0.68, 0.56, 0.48))
		for y in range(17, 24):
			put(x - 1, y, 7, GREEN * 1.7)
			put(x + 3, y, 7, GREEN * 1.7)
	for x in range(-9, 10):
		for z in range(7, 11):
			put(x, 16, z, Color(0.24, 0.17, 0.13))
		put(x, 19, 10, IRON)
		if x % 2 == 0 or h(x * 3.0) > 0.6:
			put(x, 17, 10, IRON)
		if x % 2 != 0:
			put(x, 18, 10, IRON)
		put(x, 25, 7, Color(0.62, 0.50, 0.44))
		put(x, 26, 7, Color(0.70, 0.57, 0.49))
	for s in [-9, 9]:
		for y in range(1, 26):
			put(s, y, 10, IRON * (1.0 if y != 16 else 1.6))
		put(s, 17, 10, IRON)
	for x in range(-9, 10):
		for z in range(7, 11):
			put(x, 26, z, Color(0.27, 0.25, 0.25) * (1.0 if x % 2 == 0 else 0.8))
	put(3, 20, 10, Color(0.58, 0.26, 0.15))    # basil
	for q: Array in [[3, 21, 10], [2, 22, 10], [4, 22, 10], [3, 22, 11]]:
		put(q[0], q[1], q[2], Color(0.30, 0.36, 0.13), LEAF, 0.4)
	gable(-8, -16, 8, 5, 26, Color(0.25, 0.23, 0.24), 0, 2, WALL * 0.9)
	# boxes with their mouths open
	for m: Array in [[-13, 9, 4, 3], [-12, 5, 3, 4], [-15, 6, 3, 2]]:
		box(m[0], 2, m[1], int(m[0]) + int(m[2]), 1 + int(m[3]), int(m[1]) + 2, CARD)
		cut(int(m[0]) + 1, 1 + int(m[3]), int(m[1]) + 1, int(m[0]) + int(m[2]) - 1, 1 + int(m[3]), int(m[1]) + 1)
		for i in int(m[2]) + 1:
			put(int(m[0]) + i, 2 + int(m[3]), int(m[1]) - 1, CARD * 1.25)
			put(int(m[0]) + i, 2 + int(m[3]), int(m[1]) + 3, CARD * 0.8)
		put(int(m[0]) + 1, 1 + int(m[3]), int(m[1]) + 1, Color(0.62, 0.52, 0.42))
	for x in range(11, 14):                    # the bin
		for z in range(8, 11):
			for y in range(2, 6):
				if x != 12 or z != 9:
					put(x, y, z, Color(0.34, 0.36, 0.38) * (1.0 if y % 2 == 0 else 0.85))
	lamp_post(15, 11, 12, 5)
	part(1)
	for x in range(-1, 2):
		for z in range(-1, 2):
			put(x, 0, z, Color(0.42, 0.44, 0.46))
	put(0, 1, 0, Color(0.30, 0.31, 0.33))
	part(2)                                    # Elicia
	person(Color(0.40, 0.10, 0.17), Color(0.13, 0.11, 0.14), Color(0.62, 0.42, 0.31), Color(0.11, 0.065, 0.055), true)
	part(3)                                    # the shard, wherever it is
	for q: Array in [[0, 0], [0, 1], [1, 1], [-1, 2], [0, 2], [1, 2], [-1, 3], [0, 3], [0, 4], [-1, 5]]:
		loose(Vector3(q[0] * 0.5, q[1] * 0.5, 0), GLASSY, TINY, 5.0, 0.5)
	glow(Vector3(0, 1, 0.4), 6.0, Color(0.42, 0.52, 0.62), 2, 4)
	part(4)                                    # and the twelve ways it throws the light
	for i in 12:
		var a := i * TAU / 12.0
		for k in range(3, 8):
			loose(Vector3(cos(a), sin(a), 0.0) * k * 0.8, GLASSY * (1.2 - k * 0.11), TINY, 6.0, h(i))
	part(0)


func _alive(delta: float) -> void:
	lamps[1] = 0.85 + 0.10 * sin(clock * 0.9) + 0.05 * sin(clock * 7.0)
	lamps[5] = 0.95
	wash = Color(0.80, 0.42, 0.15) * lamps[1]
	wash_at = Vector3(0, 9, 6)
	wash_far = 12.0
	var home_ := Vector3(5, 6, 6)
	var t := burst
	var out := ease_(t, 0.3, 3.0) - ease_(t, 5.6, 8.0)      # to the bin and back
	if t < 8.2 and t > 0.1:
		var p := Vector3(0, 2, 4).lerp(Vector3(9.6, 2, 9), out)
		if out < 0.35:
			p = Vector3(0, 2, 4).lerp(Vector3(1.6, 2, 9), out / 0.35)
		else:
			p = Vector3(1.6, 2, 9).lerp(Vector3(9.4, 2, 9), (out - 0.35) / 0.65)
		var going_ := t < 3.0
		var face := 0.0 if out < 0.3 else PI / 2
		if t > 5.4:
			face = -PI / 2 if out > 0.35 else PI
		var step_ := sin(t * 9.0) * 0.07 if (going_ or t > 5.6) else 0.0      # she sways as she walks; her feet stay on the ground
		rigs[2] = stand(p, face, Vector3(0, 0, step_))
		if t < 4.0:
			rigs[3] = stand(p + Vector3(1.6 if out > 0.3 else 1.2, 3.4, 0.9), 0.0, Vector3(0, 0, 0.4))
	else:
		rigs[2] = GONE
	if t >= 4.0 and t < 4.6:
		rigs[3] = stand(Vector3(11.4 + (t - 4.0) * 1.0, 7.0 - (t - 4.0) * 7.0, 9.4), 0.0, Vector3(0, 0, 0.4 + 6.0 * (t - 4.0)))
	elif t >= 4.6 and t < 8.7:
		rigs[3] = GONE
	elif t >= 8.7 or t < 0.0:
		rigs[3] = stand(home_, 0.3 * sin(clock * 0.4), Vector3(0, 0, 0.2))
	var lid := between(t, 3.1, 5.2, 0.4)
	rigs[1] = stand(Vector3(12 + 1.6 * lid, 6 + 1.2 * lid, 9), 0.0, Vector3(0, 0, -1.1 * lid))
	var back := between(t, 8.7, 13.5, 0.35)
	var flash := back * (0.75 + 0.25 * sin(clock * 4.0))
	lamps[3] = 0.55 + 0.45 * absf(sin(clock * 0.8)) + 0.5 * back
	lamps[2] = 0.0
	lamps[4] = (0.16 + 0.22 * pow(maxf(sin(clock * 0.8), 0.0), 8.0)) * (0.0 if t >= 4.6 and t < 8.7 else 1.0) + 0.9 * flash
	rigs[4] = stand(home_ + Vector3(0, 0.9, 2.6), 0.0, Vector3(0, 0, clock * 0.12)) if back > 0.01 else GONE
