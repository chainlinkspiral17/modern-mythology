extends "res://scripts/vn/spots/SpotKit.gd"
## XVII, the Star: Christian Ice Co. (draft 1, 2026-12-25). Andy's locale map:
## "A 1950s ice plant: concrete brick facade, ICE in tall painted letters on
## the parapet, glass-fronted retail door, refrigerated truck dock"; and in the
## gauntlet the fifty-pound blocks its regulars come for. What it hides (mine):
## a block slides out by itself, and there is "the eight-pointed star" of the
## card frozen in it.

const WALL := Color(0.62, 0.68, 0.70)
const FROST := Color(0.74, 0.92, 1.0)
const BLUE := Color(0.36, 0.66, 0.95)
const BIG := {"I": ["####", ".##.", ".##.", ".##.", ".##.", ".##.", ".##.", "####"], "C": [".####", "##..#", "##...", "##...", "##...", "##...", "##..#", ".####"], "E": ["#####", "##...", "##...", "####.", "##...", "##...", "##...", "#####"]}


func _paint() -> void:
	_tone = Color(0.35, 0.75, 1.0)
	board(-17, -17, 17, 17)
	ground(-17, 2, 17, 17, Color(0.185, 0.185, 0.195), 0.4)
	brick(-16, 1, -14, 8, 13, 1, WALL, 0.10)
	for x in range(-16, 9):
		for y in range(1, 3):
			put(x, y, 1, Color(0.20, 0.32, 0.44))
		put(x, 14, 1, WALL * 1.15)
		if x > -12 and x < 5:
			put(x, 15, 1, WALL * 1.05)
			put(x, 16, 1, WALL * 1.2)
	for z in range(-14, 1):
		put(-16, 14, z, WALL)
		put(8, 14, z, WALL)
	for x in range(-15, 8):
		for z in range(-13, 1):
			put(x, 13, z, Color(0.50, 0.55, 0.58) * (0.8 + 0.4 * h(floorf(x / 3.0) * 3.0 + floorf(z / 3.0) * 7.0)))
	var at := -11                              # ICE, in letters taller than a man, with snow painted on them
	for ch in "ICE":
		var rows: Array = BIG[ch]
		for r in 8:
			for i in String(rows[r]).length():
				if rows[r][i] == "#":
					var cap: bool = r == 0 or rows[r - 1][i] != "#"
					put(at + i, 24 - r, 1, Color(0.95, 1.0, 1.0) if cap else BLUE, NEON)
		at += String(rows[0]).length() + 1
	for x: int in [-10, -4, 2]:
		put(x, 16, 0, IRON * 1.4)
	glow(Vector3(-4, 20, 3), 11.0, Color(0.10, 0.22, 0.34), 1, 0.0, 1.7)
	letters("CHRISTIAN", Vector3(-4, 12.0, 1.7), Color(0.12, 0.26, 0.42), 0.0, Vector3(1, 0, 0), 0.52)
	# the shop: a glass door and a glass front, cold light
	for x in range(-1, 7):
		for y in range(1, 9):
			var bar := x in [-1, 2, 6] or y == 8
			put(x, y, 1, Color(0.52, 0.58, 0.62) if bar else Color(0.80, 0.97, 1.0), STONE if bar else LAMP, 1)
	for q: Array in [[4, 2], [4, 3], [5, 2]]:
		put(q[0], q[1], 1, Color(0.34, 0.52, 0.66))
	glow(Vector3(2.5, 4, 3), 9.0, Color(0.11, 0.19, 0.24), 2, 1)
	glow(Vector3(2.5, 0.4, 6), 11.0, Color(0.09, 0.16, 0.21), 6, 1)
	for x in range(-2, 8):                     # an awning with icicles
		for z in range(2, 5):
			put(x, 9, z, Color(0.24, 0.42, 0.58) if posmod(x, 2) == 0 else Color(0.80, 0.84, 0.84))
		for k in int(h(x * 3.0) * 4.0):
			loose(Vector3(x, 8.2 - k * 0.5, 4.2), FROST, TINY, 0.0, 0.5)
	# the hatch the ice comes out of, and the rollers it runs on
	cut(-13, 3, 1, -5, 9, 1)
	for x in range(-13, -4):
		for y in range(3, 10):
			put(x, y, -1, Color(0.055, 0.085, 0.12))
			if y > 5 and posmod(x, 2) == 0:
				loose(Vector3(x, y, 0.4), Color(0.46, 0.60, 0.66), TINY, 0.0, 0.5)
				loose(Vector3(x, y + 0.5, 0.4), Color(0.46, 0.60, 0.66), TINY, 0.0, 0.5)
	for x in range(-14, -3):
		put(x, 10, 2, Color(0.42, 0.50, 0.56))
	for z in range(0, 13):
		for x in range(-12, -5):
			put(x, 2, z, Color(0.52, 0.56, 0.60) if posmod(z, 2) == 0 else Color(0.20, 0.22, 0.25))
		for x in [-13, -5]:
			put(x, 3, z, Color(0.24, 0.42, 0.58))
			if z % 6 == 0:
				put(x, 1, z, IRON)
				put(x, 2, z, IRON)
	for n in 6:                                # the cold comes out with it, and lies
		for k in 4:
			loose(Vector3(-13 + n * 1.7, 1.5, 2 + k), Color(0.74, 0.86, 0.94), SMOKE, 3.0, n / 6.0 + 0.02 * k)
	part(1)                                    # a block of ice
	for x in range(-3, 4):
		for y in range(0, 7):
			for z in range(-2, 3):
				var edges := int(absi(x) == 3) + int(y == 0 or y == 6) + int(absi(z) == 2)
				if edges == 0:
					continue
				if edges >= 2:
					put(x, y, z, Color(0.80, 0.97, 1.0), LAMP, 2)
				elif z == 2:
					var star := (x == 0 or y == 3 or absi(x) == absi(y - 3)) and absi(x) < 3 and y > 0 and y < 6
					put(x, y, z, Color(1.0, 0.97, 0.80) if star else Color(0.20, 0.42, 0.60), LAMP, 3 if star else 4)
				else:
					put(x, y, z, Color(0.24, 0.48, 0.66), LAMP, 4)
	glow(Vector3(0, 3, 3), 8.0, Color(0.52, 0.56, 0.42), 2, 5)
	glow(Vector3(0, -2.4, 5), 13.0, Color(0.24, 0.30, 0.26), 6, 5)
	part(2)
	for i in 8:                                # its light goes further than it should
		var a := i * TAU / 8.0
		for k in range(4, 11 if i % 2 == 0 else 8):
			loose(Vector3(cos(a) * k * 0.62, sin(a) * k * 0.62, 0), Color(1.0, 0.96, 0.76) * (1.25 - k * 0.09), TINY, 7.0, h(i + k))
	part(0)
	# the dock, with the truck backed up to it
	for x in range(9, 18):
		for z in range(-12, -2):
			if absi(x) == 17 and absi(z) == 17:
				continue
			for y in ([3] if x != 9 and x != 17 and z != -3 else [1, 2, 3]):
				put(x, y, z, Color(0.46, 0.46, 0.45))
	part(3)
	box(-7, 1, -3, 2, 9, 3, Color(0.78, 0.82, 0.82))
	for x in range(-7, 3):
		for z in [-3, 3]:
			put(x, 5, z, Color(0.22, 0.42, 0.62))
	box(3, 1, -3, 6, 6, 3, Color(0.22, 0.42, 0.62))
	for z in range(-2, 3):
		for y in [5, 6]:
			put(6, y, z, Color(0.28, 0.35, 0.42))
	for x in [-5, 4]:
		for z in [-3, 3]:
			for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
				put(x + q.x, q.y, z, INK * 1.8)
			hub(x + 0.5, 0.75, z)
	for z in [-3, 3]:
		put(7, 3, z, Color(1.0, 0.92, 0.74))
	box(-1, 10, -1, 1, 10, 1, Color(0.60, 0.64, 0.64))
	part(0)
	lamp_post(15, 14, 11, 6, Color(0.86, 0.96, 1.0))


func _alive(_delta: float) -> void:
	neon = 0.93 + 0.07 * sin(clock * 1.7)
	if fposmod(clock, 17.0) < 0.5:
		neon = 0.45 + 0.5 * h(floorf(clock * 20.0))
	lamps[1] = 0.86 + 0.05 * sin(clock * 0.8)
	lamps[6] = 0.92
	var t := burst
	var out := ease_(t, 0.5, 3.0) - ease_(t, 9.6, 11.6)
	var star := between(t, 2.8, 9.8, 1.1)
	var beat := 0.88 + 0.12 * sin(clock * 2.2)
	lamps[2] = 0.60 + 0.25 * star
	lamps[4] = 0.50 + 0.30 * star
	lamps[3] = 0.30 + 1.0 * star * beat
	lamps[5] = star * beat
	rigs[1] = at_(-9, 3, -4.0 + 13.0 * out)
	rigs[2] = stand(Vector3(-9, 6, -4.0 + 13.0 * out + 3.2), 0.0, Vector3(0, 0, 0.10 * sin(clock * 0.5))) if star > 0.01 else GONE
	wash = Color(0.85, 0.95, 0.85) * star * beat * 1.1 + Color(0.20, 0.42, 0.55) * 0.5
	wash_at = Vector3(-9, 7, 13)
	wash_far = 17.0
	rigs[3] = stand(Vector3(13, ROAD, 5), -PI / 2)
