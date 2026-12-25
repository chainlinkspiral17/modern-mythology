extends "res://scripts/vn/spots/SpotKit.gd"
## XII, the Hanged Man: Simon's apartment (draft 1, 2026-12-25). Andy's locale
## map: "3-storey brick walk-up, narrow shotgun proportions stacked vertically,
## fire escape on the front facade". Chapter 12: "For a vertiginous second, the
## room tilted — the floor becoming the ceiling, the sparse furniture hanging
## precariously above her … Nina Simone's voice still coming from the record
## player but the record player now somewhere up there". And the card, face up
## on the sill. What it hides: that second.

const BRICK := Color(0.43, 0.20, 0.145)
const SILL := Color(0.66, 0.58, 0.47)

var _over := 0.0


func _paint() -> void:
	board(-17, -17, 17, 17)
	street(12)
	ground(-17, 7, 17, 11, Color(0.30, 0.26, 0.23), 0.25, 1)
	brick(-8, 1, -15, 8, 35, 6, BRICK)
	for y in [12, 22]:
		for x in range(-8, 9):
			put(x, y, 7, SILL * 0.8)
	for x in range(-9, 10):                    # its cornice
		put(x, 36, 7, SILL)
		put(x, 37, 8, SILL * 1.1)
		put(x, 37, 7, SILL * 1.1)
		if posmod(x, 2) == 0:
			put(x, 35, 7, SILL * 0.8)
	for x in range(-8, 9):
		for z in range(-15, 7):
			if x in [-8, 8] or z == -15:
				put(x, 36, z, BRICK * 0.8)
	# two floors of other people
	for f in 2:
		var y := 4 + f * 10
		pane(-6, y, 6, 3, 6, AMBER if f == 0 else Color(0.70, 0.80, 1.0), 0.55, 0, SILL)
		pane(4, y, 6, 3, 6, AMBER, 0.65, 0, SILL)
		for z: int in [-12, -7, -2]:
			pane(8, y, z, 2, 5, AMBER, 0.35, 1, SILL)
			pane(-8, y, z, 2, 5, AMBER, 0.35, 1, SILL, -1)
	for y in range(1, 10):                     # the street door, a lamp over it, three steps
		for x in range(-1, 2):
			put(x, y, 6, Color(0.16, 0.24, 0.20) if y < 9 else AMBER, STONE if y < 9 else LAMP, 1)
	for s in 3:
		for x in range(-2 - s / 2, 3 + s / 2):
			put(x, 3 - s, 7 + s, SILL * (0.9 - 0.1 * s))
	glow(Vector3(0, 9, 8), 6.0, Color(0.24, 0.13, 0.05), 2, 1)
	# the top floor is one room, and you can see right into it
	cut(-6, 24, 6, 6, 33, 6)
	for x in range(-7, 8):
		for y in range(23, 35):
			put(x, y, -5, Color(0.50, 0.36, 0.30) * (1.0 if x % 3 != 0 else 0.90))
	for z in range(-5, 7):
		for x in range(-7, 8):
			put(x, 23, z, Color(0.36, 0.22, 0.13) * (1.0 if posmod(x, 2) == 0 else 0.84))
			put(x, 34, z, Color(0.56, 0.48, 0.41))
		for y in range(23, 35):
			put(-7, y, z, Color(0.46, 0.33, 0.28))
			put(7, y, z, Color(0.46, 0.33, 0.28))
	for x in range(-7, 8):
		put(x, 23, 7, SILL * 1.1)
		put(x, 34, 7, SILL)
	for y in range(23, 35):
		for x in [-7, 7]:
			put(x, y, 7, SILL * 0.95)
	put(5, 24, 7, Color(1.0, 0.80, 0.30), LAMP, 2)      # the card on the sill
	put(5, 25, 7, Color(1.0, 0.80, 0.30), LAMP, 2)
	glow(Vector3(5, 24.5, 8), 3.0, Color(0.34, 0.24, 0.07), 2, 2)
	for q: Array in [[-3, 30, 0.3], [-2, 30, 0.6], [-3, 29, 0.2]]:
		put(q[0], q[1], -4, [Color(0.18, 0.30, 0.44), Color(0.62, 0.52, 0.34), Color(0.44, 0.16, 0.20)][int(float(q[2]) * 4.0) % 3])
	# the fire escape
	for f in 2:
		var y := 12 + f * 10
		for x in range(-8, -1):
			for z in range(8, 11):
				if posmod(x + z, 2) == 0 or z == 10:
					put(x, y, z, IRON * 1.3)
			put(x, y + 3, 10, IRON * 1.3)
			if posmod(x, 2) == 0:
				put(x, y + 1, 10, IRON * 1.1)
				put(x, y + 2, 10, IRON * 1.1)
		for k in 9:
			put(-8 + k * 6 / 8, y - 1 - k, 10, IRON * 1.5)
			put(-8 + k * 6 / 8, y - 1 - k, 9, IRON * 1.1)
	for i in 9:                                # washing across the alley
		put(9 + i, 21 - (1 if i > 1 and i < 7 else 0), 0, Color(0.42, 0.38, 0.34))
		if i in [1, 2, 5, 6]:
			for k in 3:
				put(9 + i, 20 - k, 0, Color(0.72, 0.66, 0.56) if i < 4 else Color(0.40, 0.18, 0.22), LEAF, 0.25 * (k + 1))
	for y in range(1, 22):
		put(17 if y < 22 else 17, y, 0, Color(0.30, 0.22, 0.16))
	lamp_post(13, 11, 11, 4)
	for y in range(37, 43):                    # a water tank on the roof
		disc(-3, y + 1, -8, 3.0, Color(0.36, 0.24, 0.16) * (1.0 if y % 3 != 0 else 0.7), 1.6 if y < 42 else -1.0)
	part(1)                                    # what stands on the floor, until it doesn't. The middle of the room is 0
	box(-5, -4, -3, -1, -3, 0, Color(0.30, 0.20, 0.32))      # the futon
	for x in range(-5, 0):
		put(x, -2, -3, Color(0.34, 0.23, 0.36))
	put(-5, -2, -1, Color(0.72, 0.62, 0.48))
	box(1, -4, -3, 4, -3, 0, Color(0.42, 0.26, 0.14))        # a crate of records; on it the player
	for x in range(1, 5):
		put(x, -2, -3 + (x % 2), Color(0.20, 0.14, 0.10))
		put(x, -2, -1, Color(0.20, 0.14, 0.10))
	for y in range(-4, 1):                     # a standing lamp
		put(-5, y, -4, IRON * 1.6)
	for q: Array in [[-5, 1, -4], [-4, 1, -4], [-5, 1, -3], [-4, 1, -3]]:
		put(q[0], q[1], q[2], Color(1.0, 0.72, 0.38), LAMP, 3)
	glow(Vector3(-4.5, 1, -2.5), 9.0, Color(0.34, 0.19, 0.08), 2, 3)
	for k in 9:                                # its cord trails towards a wall
		loose(Vector3(4.5 + 0.4 * sin(k * 0.8), -2.0 - k * 0.25, -2.0 - k * 0.2), INK, TINY, 0.0, 0.5)
	part(2)                                    # the record
	for x in range(-3, 4):
		for z in range(-3, 4):
			var r := Vector2(x, z).length()
			if r < 3.4:
				loose(Vector3(x * 0.5, 0, z * 0.5), Color(0.055, 0.050, 0.060) if r > 1.2 else Color(0.90, 0.22, 0.16), TINY, 0.0, 0.5)
	loose(Vector3(1.4, 0.08, 0.2), Color(0.55, 0.55, 0.60), TINY, 0.0, 0.5)
	part(3)                                    # Natalie, who stays where she is
	person(Color(0.16, 0.34, 0.36), Color(0.15, 0.12, 0.14), Color(0.66, 0.45, 0.33), Color(0.16, 0.085, 0.055), true)
	part(4)                                    # the music, on its way out of the window
	for i in 2:
		pass
	part(0)
	for n in 5:
		var s := n / 5.0
		for q: Array in [[0, 0], [1, 0], [1, 1], [1, 2], [1, 3], [2, 3], [2, 2]]:
			loose(Vector3(1 + float(q[0]) * 0.55, 23 + float(q[1]) * 0.55, 7), [Color(1.0, 0.72, 0.30), Color(0.95, 0.40, 0.45), Color(0.45, 0.80, 0.85)][n % 3], NOTE, 0.2 + 0.15 * n, s)


func _alive(delta: float) -> void:
	lamps[1] = 0.9
	lamps[4] = 0.95
	var t := burst
	_over = PI * (ease_(t, 0.8, 2.6) - ease_(t, 7.4, 9.0))
	var amiss := clampf(sin(_over), 0.0, 1.0)
	lamps[2] = 0.55 + 0.25 * sin(clock * 0.9) + 0.4 * between(t, 0.5, 9.2, 0.4)
	lamps[3] = 0.94 - 0.45 * amiss * (0.5 + 0.5 * sin(clock * 40.0))
	var room := Transform3D(Basis(Vector3.BACK, _over), Vector3(0, 28.5, 0) * V)
	rigs[1] = room
	rigs[2] = room * stand(Vector3(2.5, -1.4, -1.8), -clock * 3.4)
	wash = Color(1.0, 0.62, 0.30) * lamps[3] * 0.9
	wash_at = Vector3(-3.5 * cos(_over), 28.5 + 1.5 * cos(_over), 1.0)
	wash_far = 12.0
	# she dances a little; and then she looks up
	var up := between(t, 1.4, 8.4, 0.6)
	var sway := sin(clock * 1.6)
	rigs[3] = stand(Vector3(0.4 + 1.3 * sin(clock * 0.8) * (1.0 - up), 24, 3.0), 0.7 * sin(clock * 0.8 + 0.6) * (1.0 - up), Vector3(-0.22 * up, 0, 0.09 * sway * (1.0 - up)))
