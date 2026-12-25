extends "res://scripts/vn/spots/SpotKit.gd"
## VII, the Chariot: Lacombe Service Garage (draft 1, 2026-12-25). Andy's
## locale map: "Two-bay gas station + repair garage, painted-yellow concrete
## brick, vintage pump island, tow truck parked"; the gauntlet: "Bay 1 holds a
## lift, arms down, no car. Bay 2 holds a tow truck on jack stands, partly
## disassembled … the driver in the office in the back chair", and the card
## upside down is "The vehicle on jack stands". What it hides (mine): the truck
## comes down off its stands, drives round the pumps with nobody in it, backs
## in, and is on its stands again.

const YELLOW := Color(0.74, 0.55, 0.17)
const RED := Color(0.62, 0.085, 0.060)
const ROUND := [[5.5, -5], [5.5, 3], [4.8, 8.4], [1.2, 12.6], [-5.6, 13.9], [-11.1, 12.3], [-13.1, 8.9], [-10.4, 5.8], [-3.6, 5.0], [2.8, 5.4], [5.4, 8.0], [5.5, 11.2]]      # it stays on its own ground

var _lift := 0.0


func _paint() -> void:
	board(-17, -17, 17, 17)
	ground(-17, 2, 17, 17, Color(0.22, 0.19, 0.165), 0.5)
	for i in 5:                                # oil
		disc(-6 + i * 5, 0, 5 + (i % 3) * 3, 1.0 + h(i), Color(0.130, 0.118, 0.130))
	brick(-16, 1, -15, 10, 12, 1, YELLOW, 0.12)
	for x in range(-16, 11):
		for y in [1, 2]:
			put(x, y, 1, Color(0.36, 0.10, 0.07))
		put(x, 13, 1, YELLOW * 1.15)
		put(x, 14, 1, Color(0.36, 0.10, 0.07) * 1.5)
		put(x, 13, -15, YELLOW * 0.9)
	for z in range(-15, 2):
		put(-16, 13, z, YELLOW)
		put(10, 13, z, YELLOW)
	letters("LACOMBE SERVICE", Vector3(-3, 11.9, 1.7), Color(0.42, 0.08, 0.05), 0.0, Vector3(1, 0, 0), 0.42)
	# two bays, and what is in them
	for m: Array in [[-7, 0], [2, 9]]:
		cut(m[0], 1, 1, m[1], 9, 1)
		cut(m[0], 1, -13, m[1], 1, 0)
		for x in range(int(m[0]), int(m[1]) + 1):
			put(x, 10, 1, Color(0.62, 0.60, 0.56))      # the door, rolled up
			for y in range(1, 10):
				put(x, y, -12, Color(0.34, 0.27, 0.16) * (0.8 + 0.4 * h(floorf(x / 2.0) + y * 3.0)))
			for z in range(-12, 2):
				put(x, 0, z, Color(0.17, 0.155, 0.145) * (0.85 + 0.3 * h(floorf(x / 2.0) * 3.0 + floorf(z / 2.0))))
		for z in range(-11, 1):
			for y in range(1, 10):
				put(int(m[0]) - 1, y, z, Color(0.40, 0.31, 0.15))
				put(int(m[1]) + 1, y, z, Color(0.40, 0.31, 0.15))
		for x in range(int(m[0]) + 2, int(m[1]) - 1):
			put(x, 9, -4, Color(0.86, 0.96, 0.90), LAMP, 2)
		glow(Vector3((int(m[0]) + int(m[1])) * 0.5, 7, -1), 9.0, Color(0.09, 0.12, 0.10), 2, 2)
	for i in 9:                                # the pegboard: the shape of every tool that should be there
		put(-6 + (i % 5) + (i / 5), 6 + (i / 5) * 2, -11, Color(0.80, 0.76, 0.66) if h(i) > 0.35 else Color(0.62, 0.14, 0.10))
	for x in [-5, -2]:                         # the lift's two posts
		for y in range(1, 9):
			put(x, y, -7, Color(0.16, 0.30, 0.42))
	# the office: glass, a lamp, a chair with somebody in it
	for x in range(-14, -8):
		for y in range(4, 9):
			if x != -11:
				put(x, y, 1, Color(1.0, 0.66, 0.32), LAMP, 3)
	for y in range(1, 9):
		put(-9, y, 1, Color(0.50, 0.44, 0.34))
	for q: Array in [[-13, 4], [-13, 5], [-13, 6], [-12, 4]]:
		put(q[0], q[1], 1, Color(0.16, 0.085, 0.055))
	glow(Vector3(-11, 6, 3), 7.0, Color(0.20, 0.11, 0.04), 2, 3)
	# the pumps on their island
	for x in range(-8, -1):
		for z in range(8, 11):
			put(x, 1, z, Color(0.52, 0.49, 0.44))
	for x in [-7, -3]:
		box(x - 1, 2, 8, x + 1, 7, 10, RED)
		for dx in range(-1, 2):
			put(x + dx, 6, 10, Color(0.92, 0.88, 0.76))
			put(x + dx, 5, 10, Color(0.22, 0.20, 0.20))
			put(x + dx, 7, 10, Color(0.80, 0.76, 0.66))
		for y in range(3, 6):
			put(x + 2, y, 9, INK)
		for q: Array in [[0, 8, 0], [0, 9, 0], [1, 9, 0], [-1, 9, 0], [0, 9, 1], [0, 9, -1], [0, 10, 0]]:
			put(x + int(q[0]), int(q[1]), 9 + int(q[2]), Color(1.0, 0.90, 0.66), LAMP, 4)
		glow(Vector3(x, 9, 9), 6.0, Color(0.30, 0.22, 0.10), 2, 4)
	# its sign, on a pole
	for y in range(1, 17):
		put(14, y, 5, Color(0.42, 0.38, 0.34))
	for x in range(-4, 5):
		for y in range(-4, 5):
			if Vector2(x, y).length() < 4.4:
				put(14 + x, 20 + y, 5, RED * 1.2 if Vector2(x, y).length() > 3.3 else Color(0.90, 0.84, 0.70))
	letters("GAS", Vector3(14, 20, 5.7), Color(1.0, 0.24, 0.12), 6.0, Vector3(1, 0, 0), 0.62)
	glow(Vector3(14, 20, 6), 7.0, Color(0.24, 0.05, 0.03), 2, 4)
	for i in 3:                                # tyres
		for k in 3 - i:
			disc(13, 1 + k, -3 - i * 4, 1.6, INK * 1.2, 0.6)
	part(1)                                    # the lift's arms
	for x in range(-5, -1):
		put(x, 0, -7, Color(0.20, 0.38, 0.52))
	for x in [-5, -2]:
		for z in range(-9, -4):
			put(x, 0, z, Color(0.20, 0.38, 0.52))
	part(2)                                    # the truck
	car(Color(0.20, 0.44, 0.50), true, 5.0, 6.0)
	for x in range(-4, 0):
		put(x, 3, 0, Color(0.30, 0.28, 0.27))
	for k in 6:                                # its boom and its hook
		put(-1 - k, 3 + k, 0, Color(0.78, 0.50, 0.10))
	put(1, 5, 0, Color(1.0, 0.56, 0.10), LAMP, 1)
	glow(Vector3(1, 5.5, 0), 6.0, Color(0.42, 0.18, 0.03), 2, 1)
	glow(Vector3(6, 2, 0), 6.0, Color(0.34, 0.29, 0.18), 2, 5)
	glow(Vector3(5, 2, -2), 26.0, Color(0.13, 0.11, 0.07), 10, 5, 0.22)
	glow(Vector3(5, 2, 2), 26.0, Color(0.13, 0.11, 0.07), 10, 5, 0.22)
	part(3)
	for y in 3:
		put(0, -y, 0, IRON * 1.4)
	put(0, -3, 0, Color(0.75, 0.50, 0.14))
	part(4)                                    # its stands
	for x in [-3, 3]:
		for z in [-2, 2]:
			for y in 1:
				put(x, y, z, RED * 0.9)
	part(0)


func _alive(delta: float) -> void:
	var buzz := 1.0 if h(floorf(clock * 9.0)) > 0.12 or fposmod(clock, 11.0) > 2.0 else 0.35
	lamps[2] = buzz * 0.95
	lamps[3] = 0.86 + 0.05 * sin(clock * 1.1)
	lamps[4] = sputter(clock, 2.0)
	_lift = 2.6 + 2.4 * sin(clock * 0.33)
	rigs[1] = at_(0, 1.0 + _lift, 0)
	wash = Color(0.62, 0.80, 0.70) * buzz * 0.8
	wash_at = Vector3(1, 8, -4)
	wash_far = 11.0
	var t := burst
	var wake := between(t, 0.2, 12.4, 0.4)
	var at := Vector3(5.5, 1.5 + ROAD, -5)
	var yaw := -PI / 2
	var speed := 0.0
	if t > 0.9 and t < 12.6:
		at.y = ROAD + 1.5 * (1.0 - ease_(t, 0.9, 1.5)) + 1.5 * ease_(t, 12.0, 12.6)
		if t < 9.0:
			var k := clampf((t - 1.7) / 7.3, 0.0, 1.0)
			k = lerpf(k, smoothstep(0.0, 1.0, k), 0.7)
			var p := path(ROUND, k)
			at.x = p[0].x
			at.z = p[0].y
			yaw = p[1]
			speed = 1.0 if k > 0.0 and k < 1.0 else 0.0
		else:
			at.z = lerpf(11.2, -5.0, ease_(t, 9.3, 11.9))
			yaw = lerpf(path(ROUND, 1.0)[1], -PI / 2, ease_(t, 9.3, 10.6))      # it straightens up as it backs in
			speed = 0.5
	rigs[2] = stand(at, yaw, Vector3(0.008 * sin(clock * 5.0) * speed, 0, 0.008 * sin(clock * 7.0) * speed))
	rigs[3] = rigs[2] * stand(Vector3(-6.4, 7.6, 0), 0.0, Vector3(0.35 * sin(clock * 2.7) * (0.25 + speed), 0, 0.25 * sin(clock * 2.1) * (0.25 + speed)))
	rigs[4] = Transform3D(Basis(Vector3.UP, PI / 2), Vector3(5.5, 1, -5) * V) if at.y > 1.9 else GONE
	lamps[1] = (0.25 + 0.95 * pow(0.5 + 0.5 * sin(clock * 6.5), 3.0)) * wake + 0.10
	lamps[5] = 0.10 + 1.1 * wake if t > 0.5 else 0.10
	lamps[5] *= 0.0 if t > 12.4 else 1.0
	lamps[5] += 0.08
	lamps[6] = 0.35 * wake + (0.9 if t > 8.8 and t < 12.2 else 0.0) + 0.15
