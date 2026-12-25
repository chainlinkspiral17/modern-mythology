extends "res://scripts/vn/spots/SpotKit.gd"
## XX, Judgement: Graustark Parish Cemetery (draft 1, 2026-12-25). Andy's
## locale map: "Above-ground tomb city: 40-60 raised cement vaults, narrow
## walkways, single large mausoleum at the center, all WHITE-bleached"; the
## gauntlet's All Souls' Eve: "LIGHT CANDLE", and "one of the wrought-iron
## lamps has a brass bell-pull … signal between the rows". What it hides:
## somebody pulls it, and along one row the candles come on, one after another.

const BONE := Color(0.86, 0.82, 0.73)
const ROWS := [-14, -9, -4, 1, 6, 11]


func _tomb(x: int, z: int, wide_: int, tall_: int, kind: int) -> void:
	var c := BONE * (0.82 + 0.20 * h(x * 3.0 + z * 7.0))
	box(x, 1, z - 4, x + wide_ - 1, tall_, z, c)
	for i in range(-1, wide_ + 1):             # a slab, and what each family thought right on top of it
		for k in range(-5, 2):
			put(x + i, 1, z + k, c * 0.78) if i in [-1, wide_] or k in [-5, 1] else null
			put(x + i, tall_ + 1, z + k, c * 1.08) if k < 1 and i >= 0 and i < wide_ else null
	var mid := x + (wide_ - 1) / 2
	if kind == 0:
		for k in range(-4, 1):
			for i in range(0, wide_):
				var up := mini(i, wide_ - 1 - i)
				for j in up + 1:
					put(x + i, tall_ + 2 + j, z + k, c) if k in [-4, 0] or j == up else null
	elif kind == 1:
		for j in 4:
			put(mid, tall_ + 2 + j, z - 1, c * 1.1)
		put(mid - 1, tall_ + 4, z - 1, c * 1.1)
		put(mid + 1, tall_ + 4, z - 1, c * 1.1)
	else:
		put(mid, tall_ + 2, z - 1, c)
		put(mid, tall_ + 3, z - 1, c * 1.1)
		put(mid, tall_ + 4, z - 1, Color(0.24, 0.32, 0.16), LEAF, 0.2)
	for i in range(1, wide_ - 1):              # the tablet
		for y in range(2, tall_):
			put(x + i, y, z, c * 0.66 if (y + i) % 2 == 0 else c * 0.74)


func _paint() -> void:
	board(-17, -17, 17, 17, Color(0.070, 0.085, 0.050))
	ground(-17, -17, 17, 17, Color(0.40, 0.355, 0.285), 0.22)
	for i in 6:                                # three rows of six
		_tomb(ROWS[i], 12, 4, 5 + (i * 7) % 3, (i * 2 + 1) % 3)
		_tomb(ROWS[i], -11, 4, 6 + (i * 5) % 3, i % 3)
		if i != 2 and i != 3:
			_tomb(ROWS[i], 1, 4, 5 + (i * 3) % 3, (i + 1) % 3)
	# the mausoleum
	box(-4, 1, -7, 5, 2, 2, BONE * 0.86)
	brick(-3, 3, -6, 4, 13, 0, BONE * 0.95, 0.06)
	for x in range(-4, 6):
		for z in range(-7, 3):
			put(x, 14, z, BONE * 1.05)
	for k in 5:
		for x in range(-4 + k, 6 - k):
			for z in range(-7, 3):
				if z in [-7, 2] or x in [-4 + k, 5 - k]:
					put(x, 15 + k, z, BONE * (1.0 + 0.03 * k))
	for x: int in [-3, 4]:
		for y in range(3, 14):
			put(x, y, 1, BONE * 1.12)
			put(x, y, 2, BONE * (1.12 if y % 11 != 3 else 0.9))
	for x in range(-1, 3):
		for y in range(3, 11):
			put(x, y, 0, Color(0.17, 0.22, 0.19) if (x + y) % 3 != 0 else Color(0.24, 0.31, 0.27))
	for y in range(20, 26):
		put(0, y, 1, BONE * 1.1)
		put(1, y, 1, BONE * 1.1) if y < 20 else null
	put(-1, 23, 1, BONE * 1.1)
	put(1, 23, 1, BONE * 1.1)
	for s in 2:
		for x in range(-1, 3):
			put(x, 2 - s, 3 + s, BONE * 0.8)
	# candles: one before each tomb of the front row
	for i in 6:
		var x: float = ROWS[i] + 1.5
		var w := i / 5.0
		for y in 2:
			loose(Vector3(x, 0.8 + y * 0.5, 14.4), Color(0.92, 0.86, 0.70), TINY, 0.0, 0.5)
		loose(Vector3(x, 1.95, 14.4), Color(1.0, 0.76, 0.32) * 1.1, ROW, w, 0.5)
		glow(Vector3(x, 2.2, 14.8), 8.0, Color(0.62, 0.34, 0.10), 3, w)
		glow(Vector3(x, 0.7, 14.4), 9.0, Color(0.52, 0.28, 0.08), 7, w)
		glow(Vector3(x, 5, 13.4), 7.0, Color(0.26, 0.15, 0.05), 3, w)
	# iron: a fence, lamps at the crossings, one with a bell-pull
	for i in range(-17, 18):
		for q: Array in [[i, -17], [-17, i], [17, i]]:
			if absi(int(q[0])) == 17 and absi(int(q[1])) == 17:
				continue
			if posmod(i, 2) == 0:
				for y in range(1, 5):
					loose(Vector3(q[0], y, q[1]), IRON * 1.2, TINY, 0.0, 0.5)
					loose(Vector3(q[0], y + 0.5, q[1]), IRON * 1.2, TINY, 0.0, 0.5)
			loose(Vector3(q[0], 4, q[1]), IRON * 1.3, TINY, 0.0, 0.5)
	lamp_post(-6, 5, 10, 1, Color(1.0, 0.76, 0.44), 1, 0.8)
	lamp_post(8, 5, 10, 1, Color(1.0, 0.76, 0.44), 1, 0.8)
	lamp_post(-6, -9, 10, 1, Color(1.0, 0.76, 0.44), 1, 0.8)
	lamp_post(16, 15, 10, 2, Color(1.0, 0.76, 0.44))
	part(1)                                    # the pull
	for k in 6:
		loose(Vector3(0, -k * 0.5, 0), Color(0.80, 0.58, 0.20), TINY, 0.0, 0.5)
	put(0, 0, 0, Color(0.86, 0.62, 0.22))
	part(0)
	cypress(14, -15, 17, 1)
	for n in 7:                                # a little mist, low
		for k in 5:
			loose(Vector3(-15 + n * 4.6, 1.2, -4 + (n % 3) * 6 + k * 0.7), Color(0.62, 0.62, 0.60), SMOKE, 2.0, h(n * 3.0) + 0.02 * k)
	for i in 5:                                # and what lives in the grass between
		loose(Vector3(-12 + i * 6, 4 + 2 * h(i), 6), Color(0.86, 1.0, 0.46), MOTE, 4.0, h(i + 9.0))


func _alive(_delta: float) -> void:
	var t := burst
	var pull := between(t, 0.15, 1.1, 0.2)
	lamps[1] = 0.80 + 0.05 * sin(clock * 1.3)
	lamps[2] = 0.85 + 0.5 * pull * absf(sin(t * 16.0)) + 0.05 * sin(clock * 1.9)
	rigs[1] = stand(Vector3(15, 9.6 - 0.9 * pull, 15), 0.0, Vector3(0, 0, 0.10 * sin(clock * 1.2) + 0.5 * between(t, 0.3, 3.4, 0.4) * sin(t * 9.0) * exp(-t)))
