extends "res://scripts/vn/spots/SpotKit.gd"
## XV, the Devil: Daigle's (draft 1, 2026-12-25). Andy's locale map:
## "One-storey cinderblock bar … two ratty pickup trucks always out front,
## peeling 'DAIGLE'S' sign"; Frasier's notes on the model: "daigle's — pier and
## dim bulb … Frasier wired the amber bulb at the wrong wattage on purpose, to
## test the heat profile." What it hides: the bulb takes more than it should,
## until there is nothing else to see by; and settles, and hums.

const BLOCK := Color(0.47, 0.43, 0.38)
const PLANK := Color(0.36, 0.26, 0.18)

var _heat := 0.0


func _paint() -> void:
	_tone = Color(1.0, 0.25, 0.12)
	board(-17, -17, 17, 17)
	ground(-17, -17, 8, 17, Color(0.20, 0.17, 0.135), 0.45)      # crushed shell and oil
	for x in range(8, 18):                     # the water comes in on the right
		for z in range(-17, 18):
			if x + int(2.0 * sin(z * 0.5)) < 9 or (x == 17 and absi(z) == 17):
				continue
			var n := h(floorf(x / 3.0) * 3.0 + z * 7.0)
			put(x, 0, z, Color(0.020, 0.046, 0.055) * (0.8 + 0.6 * n))
			if n > 0.80:
				loose(Vector3(x, 0.55, z), Color(0.95, 0.60, 0.20), GLINT, 0.0, h(x * 3.0 + z * 5.0))
	# the bar
	brick(-15, 1, -13, 5, 9, 0, BLOCK, 0.16)
	for x in range(-15, 6):
		for y in range(1, 4):
			put(x, y, 0, Color(0.27, 0.105, 0.085) * (0.85 + 0.3 * h(floorf(x / 2.0) + y * 5.0)))
	for x in range(-16, 7):                    # its roof, flat and patched
		for z in range(-14, 2):
			put(x, 10, z, Color(0.20, 0.18, 0.175) * (0.8 + 0.5 * h(floorf(x / 4.0) * 3.0 + floorf(z / 3.0) * 5.0)))
	for x in range(-13, 4):                    # a tin awning over the front
		for z in range(1, 6):
			put(x, 9 - z / 2, z, Color(0.42, 0.36, 0.31) * (1.0 if x % 2 == 0 else 0.78))
	for x: int in [-13, -5, 3]:
		for y in range(1, 7):
			put(x, y, 5, PLANK)
	for y in range(1, 8):                      # the door, and it is open a hand
		for x in range(-6, -3):
			put(x, y, 1, Color(0.17, 0.10, 0.08) if x < -4 else Color(1.0, 0.54, 0.22), STONE if x < -4 else LAMP, 2)
	for x in range(-12, -7):                   # one window, one word of neon in it
		for y in range(3, 7):
			put(x, y, 0, Color(0.10, 0.07, 0.07))
	letters("BEER", Vector3(-10, 4.7, 0.8), Color(1.0, 0.22, 0.14), 1.0, Vector3(1, 0, 0), 0.33)
	glow(Vector3(-10, 5, 3), 7.0, Color(0.30, 0.05, 0.03), 1)
	for x in range(0, 4):
		for y in range(3, 7):
			put(x, y, 0, Color(1.0, 0.54, 0.22), LAMP, 2)
	glow(Vector3(1.5, 5, 3), 7.0, Color(0.20, 0.09, 0.03), 2, 2)
	for x in range(-13, 4):                    # the sign on the roof, peeling
		for y in range(12, 17):
			put(x, y, 0, Color(0.60, 0.52, 0.40) * (1.0 if h(floorf(x / 2.0) * 3.0 + y) > 0.25 else 0.62))
	for x: int in [-12, -5, 2]:
		put(x, 11, 0, PLANK)
		put(x, 11, -1, PLANK)
	letters("DAIGLE'S", Vector3(-4.7, 14, 0.8), Color(0.55, 0.09, 0.06), 0.0, Vector3(1, 0, 0), 0.54)
	for i in 3:                                # and barrels
		disc(6, 1 + i, -3, 1.3, Color(0.30, 0.20, 0.14) * (1.0 if i != 1 else 0.7))
	# the pier, and at the end of it the bulb
	for z in range(3, 17):
		for x in range(10, 15):
			put(x, 3, z, PLANK * (1.1 if posmod(z, 2) == 0 else 0.86))
	for x in range(5, 11):
		for z in range(3, 7):
			put(x, 3 if x > 6 else 2, z, PLANK * (1.0 if posmod(x, 2) == 0 else 0.82))
	for z in [4, 10, 16]:
		for x in [10, 14]:
			for y in range(0, 5 if z != 16 else 6):
				put(x, y, z, PLANK * 0.7)
	for y in range(4, 19):
		put(12, y, 7, PLANK * 0.9)
	for z in range(8, 13):
		put(12, 18, z, PLANK * 0.9)
	for y in [16, 17]:
		loose(Vector3(12, y, 12), INK, TINY, 0.0, 0.5)
	put(12, 15, 12, Color(0.20, 0.17, 0.15))
	for q: Array in [[0, 14, 0], [0, 13, 0], [1, 13, 0], [-1, 13, 0], [0, 13, 1], [0, 13, -1], [0, 12, 0]]:
		put(12 + int(q[0]), q[1], 12 + int(q[2]), Color(1.0, 0.60, 0.17), LAMP, 1)
	glow(Vector3(12, 13, 12), 9.0, Color(0.36, 0.17, 0.035), 2, 1)
	glow(Vector3(12, 13, 12), 26.0, Color(0.30, 0.13, 0.025), 2, 3)      # when it takes too much
	glow(Vector3(12, 13, 12), 60.0, Color(0.16, 0.065, 0.012), 2, 3)
	glow(Vector3(12, 3.7, 12), 11.0, Color(0.32, 0.15, 0.035), 6, 1)
	for i in 16:                               # what a lamp by the water has round it
		loose(Vector3(12, 13, 12), Color(1.0, 0.84, 0.56) if i % 4 != 0 else Color(0.80, 0.66, 0.50), MOTE, 3.0 + 3.0 * h(i), h(i + 11.0))
	for x in range(10, 12):                    # a chair nobody has moved in years
		put(x, 4, 13, Color(0.46, 0.16, 0.12))
	put(10, 5, 13, Color(0.46, 0.16, 0.12))
	part(1)
	car(Color(0.47, 0.24, 0.14), true)
	for q: Array in [[4, 2, 1], [2, 2, 2], [-4, 1, 2]]:
		put(q[0], q[1], q[2], Color(0.62, 0.55, 0.45))
	part(2)
	car(Color(0.30, 0.38, 0.36), true)
	part(3)                                    # a skiff on the water
	for x in range(-3, 4):
		for z in range(-1, 2):
			put(x, 0, z, Color(0.28, 0.34, 0.24))
			if absi(z) == 1 or absi(x) == 3:
				put(x, 1, z, Color(0.38, 0.45, 0.32))
	part(0)


func _alive(delta: float) -> void:
	var t := burst
	var want := between(t, 0.6, 7.6, 1.6)
	_heat = lerpf(_heat, want, 1.0 - exp(-5.0 * delta))
	var trouble := between(t, 5.2, 8.4, 0.4)
	var hum := 1.0 - 0.25 * trouble * absf(sin(clock * 38.0))
	var dim := 0.86 + 0.05 * sin(clock * 0.8) + 0.03 * sin(clock * 11.0)
	if t > 7.6 and t < 8.8:                    # and it nearly goes
		dim *= 0.25 + 0.75 * h(floorf(clock * 16.0))
	lamps[1] = (dim + 1.5 * _heat) * hum
	lamps[3] = _heat * hum
	lamps[2] = 0.75 * (1.0 - 0.75 * _heat)     # it takes it from everybody else
	neon = sputter(clock, 3.0) * (1.0 - 0.9 * _heat)
	lamps[7] = 0.10 + 0.05 * sin(clock) - 0.9 * _heat + 0.95 * between(t, 7.8, 11.0, 0.9)
	wash = Color(1.0, 0.52, 0.12) * (0.55 + 2.6 * _heat) * hum
	wash_at = Vector3(12, 13, 12)
	wash_far = 15.0 + 26.0 * _heat
	rigs[1] = stand(Vector3(-11, ROAD, 11), PI / 2 - 0.12)
	rigs[2] = stand(Vector3(-3, ROAD, 11.5), PI / 2 + 0.10)
	rigs[3] = stand(Vector3(12.5, 0.7 + 0.2 * sin(clock * 1.1), -6), 1.2 + 0.08 * sin(clock * 0.4), Vector3(0.05 * sin(clock * 0.9), 0, 0.04 * sin(clock * 1.3)))
