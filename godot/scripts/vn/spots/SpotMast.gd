extends "res://scripts/vn/spots/SpotKit.gd"
## XVI, the Tower: WGUR (draft 1, 2026-12-25). Andy's locale map: "90m
## red-and-white guyed radio tower on a small concrete pad, attached
## single-storey transmitter shack". Evangeline is on the air: "The little red
## light a baleful eye in the dimming room." What it hides (mine): for a few
## seconds the lamps on the mast stop blinking for aircraft and spell the
## station's own name in Morse.

const RED := Color(0.70, 0.095, 0.065)
const WHITE := Color(0.84, 0.80, 0.73)
const SAYS := [".--", "--.", "..-", ".-."]                 # W G U R
const UNIT := 0.17


func _paint() -> void:
	_tone = Color(1.0, 0.18, 0.12)
	board(-17, -17, 17, 17, Color(0.060, 0.080, 0.040))
	ground(-17, -17, 17, 17, Color(0.150, 0.150, 0.075), 0.5)
	for i in 70:
		var x := int((h(i) - 0.5) * 34)
		var z := int((h(i + 100.0) - 0.5) * 34)
		put(x, 1, z, Color(0.30, 0.31, 0.13), LEAF, 0.35)
		if i % 2 == 0:
			put(x, 2, z, Color(0.46, 0.43, 0.20), LEAF, 0.8)
	var mx := -5
	var mz := -4
	box(mx - 4, 0, mz - 4, mx + 4, 1, mz + 4, Color(0.50, 0.47, 0.43))
	for y in range(2, 68):                     # three legs' worth of lattice, red and white by turns
		var c := RED if (y / 8) % 2 == 0 else WHITE
		var r := 2 if y < 34 else 1
		for q: Vector2i in [Vector2i(-r, -r), Vector2i(r, -r), Vector2i(-r, r), Vector2i(r, r)]:
			put(mx + q.x, y, mz + q.y, c)
		var k := posmod(y, r * 2 + 1)
		if k > 0:
			for s in [-r, r]:
				put(mx - r + k, y, mz + s, c * 0.82)
				put(mx + s, y, mz + r - k, c * 0.82)
	for y in range(68, 73):
		put(mx, y, mz, WHITE)
	for m: Array in [[73, 0], [47, 2], [22, 2]]:
		if int(m[1]) == 0:
			put(mx, m[0], mz, Color(1.0, 0.16, 0.09), LAMP, 1)
			put(mx, int(m[0]) + 1, mz, Color(1.0, 0.16, 0.09), LAMP, 1)
		else:
			for q: Vector2i in [Vector2i(-3, 0), Vector2i(3, 0), Vector2i(0, 3), Vector2i(0, -3)]:
				put(mx + q.x, m[0], mz + q.y, Color(1.0, 0.16, 0.09), LAMP, 2)
		glow(Vector3(mx, m[0], mz + 1), 13.0 if int(m[1]) == 0 else 9.0, Color(0.60, 0.055, 0.03), 2, 1 if int(m[1]) == 0 else 2)
	for a: Array in [[-16, -15], [13, -13], [-4, 15]]:      # its stays
		put(a[0], 1, a[1], Color(0.50, 0.47, 0.43))
		for y0: int in [64, 44, 24]:
			var from := Vector3(mx, y0, mz)
			var to := Vector3(a[0], 1.5, a[1])
			var n := int(from.distance_to(to) / 1.5)
			for i in n:
				loose(from.lerp(to, (i + 0.5) / n), Color(0.42, 0.40, 0.38), TINY, 0.0, h(i))
	for s in [-1, 1]:                          # what it sends, going out from the top
		for k in 3:
			for i in range(-3 - k, 4 + k):
				var a := i * 0.20 / (1.0 + k * 0.18)
				var r := 5.0 + k * 3.0
				loose(Vector3(mx + s * r * cos(a), 70.0 + r * sin(a), mz), Color(1.0, 0.50, 0.30), TINY, [5.0, 6.0, 7.0][k], 0.5)
	# the shack
	brick(4, 1, 1, 15, 8, 10, Color(0.58, 0.55, 0.48), 0.10)
	for x in range(3, 17):
		for z in range(0, 12):
			put(x, 9, z, Color(0.30, 0.27, 0.25) * (1.0 if x % 2 == 0 else 0.84))
	pane(6, 4, 10, 4, 3, AMBER, 1.0, 0, WHITE * 0.7)
	for y in range(1, 7):
		for x in range(12, 14):
			put(x, y, 10, Color(0.22, 0.28, 0.32))
	put(13, 3, 11, Color(0.70, 0.60, 0.40))
	letters("WGUR", Vector3(9.5, 11.6, 10.8), Color(1.0, 0.24, 0.15), 1.0, Vector3(1, 0, 0), 0.62)
	for x in range(4, 16):
		put(x, 10, 10, IRON * 1.4) if x in [5, 9, 14] else null
	glow(Vector3(9.5, 11.6, 12), 8.0, Color(0.32, 0.05, 0.03), 1, 0.0, 1.5)
	put(12, 7, 11, Color(1.0, 0.10, 0.07), LAMP, 6)      # on the air
	put(13, 7, 11, Color(1.0, 0.10, 0.07), LAMP, 6)
	glow(Vector3(12.5, 7, 12), 5.0, Color(0.42, 0.03, 0.02), 2, 6)
	glow(Vector3(8, 5, 12), 7.0, Color(0.22, 0.12, 0.045))
	part(1)                                    # Evangeline, at the window
	put(0, 0, 0, Color(0.14, 0.085, 0.06))
	put(1, 0, 0, Color(0.14, 0.085, 0.06))
	put(0, 1, 0, Color(0.09, 0.05, 0.045))
	part(0)
	for x in range(3, 5):                      # a box that hums, a fence with a gap in it
		for y in range(1, 5):
			for z in range(-4, -1):
				put(x, y, z, Color(0.30, 0.36, 0.32))
	for i in range(-17, 17, 2):
		for q: Array in [[i, 15], [16, i]]:
			if (int(q[1]) == 15 and i > 3 and i < 11) or absi(int(q[0])) == 17 and absi(int(q[1])) == 17:
				continue
			for y in range(1, 5):
				loose(Vector3(q[0], y, q[1]), Color(0.36, 0.34, 0.32), TINY, 0.0, h(i))
			for k in 4:
				loose(Vector3(float(q[0]) + (k * 0.5 if int(q[1]) == 15 else 0.0), 4.3, float(q[1]) + (0.0 if int(q[1]) == 15 else k * 0.5)), Color(0.36, 0.34, 0.32), TINY, 0.0, h(i + k))
	part(2)
	car(Color(0.20, 0.24, 0.40))
	part(0)


static func morse(t: float) -> float:
	var at := 0.0
	for letter: String in SAYS:
		for ch in letter:
			var long_ := UNIT * (3.0 if ch == "-" else 1.0)
			if t >= at and t < at + long_:
				return 1.0
			at += long_ + UNIT
		at += UNIT * 2.0
	return 0.0


func _alive(delta: float) -> void:
	neon = sputter(clock, 1.0)
	var t := burst
	var slow := pow(0.5 + 0.5 * sin(clock * 1.55), 3.0)
	var low := pow(0.5 + 0.5 * sin(clock * 1.55 + PI), 3.0)
	var top := 0.08 + slow
	var mid := 0.08 + low
	if t < 9.6:
		var on := morse(t - 1.0) if t > 1.0 else 0.0
		top = 0.04 + 1.25 * on
		mid = top
	lamps[1] = lerpf(lamps[1], top, 1.0 - exp(-34.0 * delta))
	lamps[2] = lerpf(lamps[2], mid, 1.0 - exp(-34.0 * delta))
	var send := 0.30 if t > 9.6 else 0.9 * lamps[1]
	for k in 3:
		lamps[3 + k] = send * pow(maxf(0.0, sin(clock * 2.6 - k * 0.9)), 2.0) if t > 9.6 else send * (1.0 - 0.22 * k)
	lamps[6] = 0.9 + 0.1 * sin(clock * 2.0)
	rigs[1] = at_(7.2 + 0.5 * sin(clock * 0.37), 4, 10.55)
	rigs[2] = stand(Vector3(-9, ROAD, 12), 0.10)
	wash = Color(1.0, 0.14, 0.08) * lamps[2] * 0.35
	wash_at = Vector3(-5, 20, -2)
	wash_far = 18.0
