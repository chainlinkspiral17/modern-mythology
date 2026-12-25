extends "res://scripts/vn/spots/SpotKit.gd"
## XIII, Death: Graustark Parish Hospital, and Ward C (draft 1, 2026-12-25).
## Andy's locale map: "Two-wing institutional building: brick hospital block +
## the older 'Ward C' wing in faded green tile, broken-paned cupola". Chapter
## 13: "On the windowsill, in a small clear glass … a single white rose. The
## rose had not been there at midnight", in the under-cabinet light, "white
## against the sage of the wall behind it". What it hides: that window, and it
## is empty; and then it is not.

const BRICK := Color(0.42, 0.235, 0.17)
const TILE := Color(0.36, 0.50, 0.41)
const PALE := Color(0.72, 0.68, 0.58)
const COLD := Color(0.82, 0.95, 0.92)


func _paint() -> void:
	board(-17, -17, 17, 17)
	ground(-17, 4, 17, 17, Color(0.105, 0.150, 0.070), 0.35)
	ground(-17, 11, 17, 17, Color(0.140, 0.130, 0.130), 0.3)
	for x in range(-17, 18):
		put(x, 0, 10, PALE * 0.55)
	brick(-16, 1, -14, 1, 23, 0, BRICK)
	for y: int in [3, 8, 13, 18]:
		for x: int in [-15, -11, -5, -1]:
			pane(x, y, 0, 2, 3, COLD if h(x + y * 3.0) > 0.3 else AMBER, 0.45, 0, PALE * 0.8)
		for z: int in [-12, -8, -4]:
			pane(-16, y, z, 2, 3, COLD, 0.4, 1, PALE * 0.8, -1)
			pane(1, y, z, 2, 3, COLD, 0.4, 1, PALE * 0.8)
	for y in range(1, 24):                     # the stair, glazed all the way up; somebody is always on it
		for x in range(-8, -5):
			put(x, y, 1, COLD * (0.85 if y % 4 != 0 else 0.5), LAMP, 1)
	for x in range(-17, 3):
		put(x, 24, 1, PALE)
		put(x, 24, -15, PALE)
	for z in range(-15, 2):
		put(-17, 24, z, PALE)
		put(2, 24, z, PALE)
	for x in range(-16, 2):
		for z in range(-14, 1):
			put(x, 23, z, Color(0.19, 0.18, 0.19))
	letters("HOSPITAL", Vector3(-7, 26.2, 1.0), Color(0.90, 1.0, 0.98), 5.0, Vector3(1, 0, 0), 0.57)
	for x in range(-16, 3):
		if posmod(x, 5) == 0:
			put(x, 25, 1, IRON * 1.5)
	glow(Vector3(-7, 26, 2), 9.0, Color(0.10, 0.17, 0.16), 2, 3, 2.0)
	for x in range(-10, -3):                   # the entrance and its canopy
		for z in range(1, 6):
			put(x, 6, z, PALE * 1.05)
		for y in range(1, 6):
			put(x, y, 1, COLD if absi(x + 7) < 3 else PALE * 0.7, LAMP if absi(x + 7) < 3 else STONE, 3)
	for x in [-10, -4]:
		for y in range(1, 6):
			put(x, y, 5, PALE * 0.8)
	glow(Vector3(-7, 3, 3), 8.0, Color(0.11, 0.16, 0.15), 2, 3)
	# Ward C: older, lower, green tile
	for x in range(3, 17):
		for y in range(1, 15):
			for z in range(-12, 4):
				if x in [3, 16] or z in [-12, 3] or y == 14:
					var n := h(x * 3.0 + y * 7.0 + z * 5.0)
					put(x, y, z, TILE * (0.84 + 0.30 * n) if n > 0.07 else Color(0.40, 0.33, 0.26))
	for x in range(2, 18):
		put(x, 15, 4, PALE * 0.85)
		put(x, 2, 4, PALE * 0.6)
	for z in range(-12, 4):
		put(17, 15, z, PALE * 0.85)
	# the cupola, half its panes gone
	for y in range(15, 22):
		for x in range(7, 13):
			for z in range(-7, -1):
				if not (x in [7, 12] or z in [-7, -2]):
					continue
				var post := (x in [7, 12] and z in [-7, -2]) or y in [15, 21]
				if post:
					put(x, y, z, PALE * 0.85)
				elif h(x * 5.0 + y * 3.0 + z * 11.0) > 0.45:
					put(x, y, z, Color(0.30, 0.52, 0.50), GLASS, 5.0)
	for k in 3:
		box(6 + k, 22 + k, -8 + k, 13 - k, 22 + k, -1 - k, Color(0.26, 0.38, 0.33) * (1.0 + 0.1 * k))
	for y in range(25, 29):
		put(9, y, -4, IRON * 1.4)
	for i in 26:                               # ivy up one corner
		var y := 1 + int(h(i) * 12)
		put(17, y, 3 - int(h(i + 40.0) * (13 - y) * 0.7), Color(0.12, 0.20, 0.08), LEAF, 0.15)
		put(16 - int(h(i + 70.0) * (13 - y) * 0.35), y, 4, Color(0.12, 0.20, 0.08), LEAF, 0.15)
	for x: int in [4, 14]:
		pane(x, 6, 3, 2, 5, Color(0.60, 0.80, 0.70), 0.12, 0, PALE)
	# the window. Sage wall behind, the light from under a cabinet
	cut(7, 5, 3, 12, 12, 3)
	for x in range(7, 13):
		for y in range(5, 13):
			put(x, y, 1, Color(0.50, 0.62, 0.47) * (1.12 - 0.05 * absf(y - 9.0)), LAMP, 4)
	for x in range(6, 14):
		put(x, 4, 4, PALE * 1.15)
		put(x, 4, 5, PALE * 1.05)
		put(x, 13, 4, PALE)
	for y in range(5, 13):
		put(6, y, 4, PALE * 0.95)
		put(13, y, 4, PALE * 0.95)
	glow(Vector3(9.5, 9, 5), 10.0, Color(0.17, 0.21, 0.13), 2, 4)
	part(1)                                    # the rose, in its glass
	for y in 3:
		for x in [-0.5, 0.5]:
			loose(Vector3(x, y * 0.5, 0.0), Color(0.62, 0.86, 0.88), TINY, 7.0, 0.5)
	for y in range(1, 9):
		loose(Vector3(0.10 * sin(y * 0.9), y * 0.5, 0.05), Color(0.20, 0.42, 0.16), TINY, 7.0, 0.5)
	for q: Array in [[0.6, 2.6], [-0.6, 3.2], [0.9, 2.9]]:
		loose(Vector3(q[0], q[1], 0.1), Color(0.24, 0.48, 0.18), TINY, 7.0, 0.5)
	for q: Array in [[0, 0, 0.5, 1.0], [-0.5, 0.1, 0.3, 0.86], [0.5, 0.1, 0.3, 0.90], [0, 0.5, 0.3, 1.0], [-0.5, 0.6, 0.1, 0.80], [0.5, 0.6, 0.1, 0.84], [0, -0.5, 0.3, 0.76], [-0.95, 0.35, 0, 0.72], [0.95, 0.35, 0, 0.76], [0, 1.0, 0, 0.86], [-0.5, 1.05, -0.1, 0.70], [0.5, 1.05, -0.1, 0.74], [0.25, 0.3, 0.75, 1.06]]:
		loose(Vector3(q[0], 5.0 + q[1], q[2]), Color(0.80, 0.78, 0.70) * float(q[3]) * float(q[3]), TINY, 7.0, 0.5)
	glow(Vector3(0, 5.3, -0.6), 5.0, Color(0.13, 0.13, 0.11), 2, 5)
	part(2)                                    # an ambulance that is in no hurry
	box(-6, 1, -2, 3, 5, 2, Color(0.80, 0.78, 0.72))
	box(4, 1, -2, 6, 3, 2, Color(0.80, 0.78, 0.72))
	for x in range(-6, 7):
		for z in [-2, 2]:
			put(x, 2, z, Color(0.70, 0.12, 0.10))
			if x in [-4, 4]:
				put(x, 0, z, INK * 1.5)
				put(x, 1, z, INK * 1.9)
				hub(x, 0.62, z)
	for z in range(-1, 2):
		put(4, 4, z, Color(0.28, 0.35, 0.42))
	for q: Array in [[-2, 4], [-3, 4], [-1, 4], [-2, 5], [-2, 3]]:
		put(q[0], q[1], 2, Color(0.70, 0.12, 0.10))
	put(2, 6, 0, Color(1.0, 0.13, 0.08), LAMP, 6)
	glow(Vector3(2, 6.4, 0), 7.0, Color(0.42, 0.035, 0.02), 2, 6)
	part(0)
	lamp_post(3, 9, 9, 2, Color(0.90, 0.95, 0.86))


func _alive(_delta: float) -> void:
	lamps[1] = 0.62 + 0.10 * sin(clock * 0.7)
	lamps[2] = 0.92
	lamps[3] = 0.95 if fposmod(clock, 13.0) > 0.7 or sin(clock * 61.0) > 0.0 else 0.4
	var t := burst
	var lit := between(t, 0.2, 14.0, 0.9)
	var rose := smoothstep(2.6, 2.75, t) * (1.0 - smoothstep(12.8, 13.6, t))
	lamps[4] = 0.10 + 1.02 * lit
	lamps[5] = rose
	rigs[1] = stand(Vector3(9.6, 5.0, 4.6), 0.0, Vector3(0, 0, 0.02 * sin(clock * 0.9))) * Transform3D(Basis.from_scale(Vector3.ONE * 1.25), Vector3.ZERO) if rose > 0.01 else GONE
	var red := pow(0.5 + 0.5 * sin(clock * 2.6), 4.0)
	lamps[6] = 0.10 + red
	rigs[2] = stand(Vector3(-7, ROAD, 13.5), 0.0, Vector3.ZERO)
	wash = Color(1.0, 0.12, 0.07) * red * 0.8 * (1.0 - 0.7 * lit)
	wash_at = Vector3(-5, 8, 13)
	wash_far = 15.0
