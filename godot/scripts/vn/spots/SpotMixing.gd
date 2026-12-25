extends "res://scripts/vn/spots/SpotKit.gd"
## XIV, Temperance: the Mixing Glass (draft 1, 2026-12-25). Andy's locale map:
## "Narrow 2-storey building, no windows on the street face, single neon 'THE
## MIXING GLASS' sign, hidden entrance down a side alley". The chapter's card:
## "pouring liquid between two cups in an endless patient exchange". What it
## hides (mine): on a Tuesday the neon does just that. On any other day the
## slot in the alley door opens, and somebody has a look at you.

const PLASTER := Color(0.21, 0.17, 0.23)
const TEAL := Color(0.18, 0.92, 0.86)
const ROSE := Color(1.0, 0.34, 0.42)
const HONEY := Color(1.0, 0.66, 0.22)

var tuesday := false                       # set by the calendar when it is asked


func _init() -> void:
	super()
	tuesday = Time.get_date_dict_from_system()["weekday"] == Time.WEEKDAY_TUESDAY


func _paint() -> void:
	_tone = Color(0.35, 0.75, 0.72)
	board(-17, -17, 17, 17)
	street(12)
	ground(-17, 7, 17, 11, Color(0.22, 0.19, 0.19), 0.25, 1)
	for z in range(-15, 13):                   # the alley: wet stones
		for x in range(8, 13):
			put(x, 1 if z < 12 else 0, z, Color(0.105, 0.095, 0.10) * (0.7 + 0.7 * h(floorf(x / 2.0) * 3.0 + floorf(z / 2.0) * 7.0)))
	brick(-9, 1, -15, 7, 27, 6, PLASTER, 0.10)
	for x in range(-10, 9):
		put(x, 28, 7, PLASTER * 1.9)
		put(x, 14, 7, PLASTER * 1.5)
		put(x, 27, 7, PLASTER * 1.4)
		put(x, 2, 7, PLASTER * 0.7)
	for x in [-9, 7]:
		for y in range(1, 28):
			put(x, y, 7, PLASTER * 1.35)
	for x: int in [-6, 2]:                     # where windows were
		for y in range(4, 11):
			for i in 4:
				put(x + i, y, 6, PLASTER * 0.62)
	brick(13, 1, -15, 17, 16, 6, Color(0.33, 0.20, 0.15), 0.2)      # the neighbour
	for x in range(13, 18):
		put(x, 17, 7, Color(0.50, 0.42, 0.34))
	# the name
	letters("THE", Vector3(-1, 25.0, 7.6), ROSE, 1.0, Vector3(1, 0, 0), 0.5)
	letters("MIXING", Vector3(-1, 11.6, 7.6), ROSE, 1.0, Vector3(1, 0, 0), 0.52)
	letters("GLASS", Vector3(-1, 8.0, 7.6), ROSE, 1.0, Vector3(1, 0, 0), 0.52)
	glow(Vector3(-1, 10, 9), 8.0, Color(0.28, 0.07, 0.09), 1, 0.0, 1.7)
	# two glasses in one line of neon each; the left one is higher
	for m: Array in [[-6, 18, 0.0], [2, 15, 1.0]]:
		var x0: int = m[0]
		var y0: int = m[1]
		for y in range(0, 7):
			var w := 2 + (y + 1) / 3
			for s in [-1, 1]:
				put(x0 + s * w, y0 + y, 7, TEAL, NEON)
			for i in range(-w + 1, w):
				if y > 0:
					put(x0 + i, y0 + y, 7, HONEY if m[2] == 0.0 else ROSE.lerp(HONEY, 0.5), FILL, float(m[2]) + (y - 0.5) / 6.5)
		for i in range(-1, 2):
			put(x0 + i, y0, 7, TEAL, NEON)
	glow(Vector3(-6, 21, 9), 8.0, Color(0.05, 0.22, 0.21), 1)
	glow(Vector3(2, 18, 9), 8.0, Color(0.05, 0.22, 0.21), 1)
	part(4)                                    # from the high one to the low
	for m: Array in [[-3, 24, 2], [-2, 24, 2], [-1, 24, 3], [0, 23, 3], [1, 23, 4], [1, 22, 4], [2, 21, 5], [2, 20, 5], [2, 19, 5]]:
		put(m[0], m[1], 8, HONEY, LAMP, m[2])
	part(5)                                    # and back, which no liquid does
	for m: Array in [[4, 22, 2], [4, 23, 2], [3, 24, 2], [2, 25, 3], [1, 26, 3], [0, 26, 3], [-1, 26, 4], [-2, 26, 4], [-3, 26, 4], [-4, 25, 5], [-5, 24, 5], [-6, 23, 5]]:
		put(m[0], m[1], 8, HONEY, LAMP, m[2])
	part(0)
	# the alley door: a red lamp, a slot
	for z in range(-3, 2):
		for y in range(2, 10):
			put(7, y, z, Color(0.24, 0.085, 0.075) * (1.0 if z % 2 == 0 else 0.85))
			if z in [-3, 1] or y == 9:
				put(8, y, z, PLASTER * 1.6)
	put(8, 11, -1, Color(1.0, 0.16, 0.10), LAMP, 1)
	put(8, 12, -1, IRON)
	glow(Vector3(9, 11, -1), 8.0, Color(0.36, 0.04, 0.025), 2, 1)
	glow(Vector3(10, 1.4, 0), 10.0, Color(0.24, 0.03, 0.02), 6, 1)
	part(1)                                    # the slot, and who is behind it
	for z in range(-1, 2):
		loose(Vector3(0, 0, z * 0.75), Color(1.0, 0.74, 0.40), LAMP, 0.0, 0.5)
	part(2)
	for z in [-0.42, 0.42]:
		loose(Vector3(0.36, 0.05, z), Color(0.05, 0.04, 0.04), TINY, 0.0, 0.5)
	part(0)
	for m: Array in [[9, 4, 3], [11, 6, 2], [9, 5, 0]]:      # crates in the alley
		box(m[0], 2, m[1], int(m[0]) + 1, 3 + int(m[2]) / 2, int(m[1]) + 1, Color(0.36, 0.24, 0.14))
	for y in range(6, 12):                     # a pipe; it steams
		put(13, y, 7, IRON * 1.5)
	for n in 4:
		for k in 3:
			loose(Vector3(12, 3, 1), Color(0.34, 0.30, 0.34), SMOKE, 16.0, n / 4.0 + 0.02 * k)
	# at the kerb, somebody's car; they are inside
	for x in range(-13, -2):
		pass
	part(3)
	car(Color(0.30, 0.09, 0.11))
	part(0)
	lamp_post(-14, 11, 11, 6, Color(1.0, 0.80, 0.52))
	glow(Vector3(-2, 0.7, 14), 16.0, Color(0.05, 0.12, 0.12), 5, 0.0, 1.2)
	lamps[6] = 0.8
	lamps[7] = 0.25


func _alive(delta: float) -> void:
	neon = sputter(clock, 5.0)
	lamps[1] = 0.85 + 0.15 * sin(clock * 0.9)
	rigs[3] = at_(-6, ROAD, 14)
	var t := burst
	var a := 0.78
	var b := 0.16
	for i in range(2, 6):
		lamps[i] = 0.0
	lamps[6] = a
	lamps[7] = b
	var there := 0.0
	var home_ := 0.0
	if tuesday and t < 14.0:
		var go := ease_(t, 0.9, 5.4)
		var back := ease_(t, 7.6, 12.0)
		lamps[6] = a - 0.66 * go + 0.66 * back
		lamps[7] = b + 0.66 * go - 0.66 * back
		there = between(t, 0.7, 5.5, 0.25)
		home_ = between(t, 7.4, 12.1, 0.25)
		var since := t - (0.7 if t < 6.0 else 7.4)
		for i in range(2, 6):
			lamps[i] = maxf(there, home_) * smoothstep(0.15 * (i - 2), 0.15 * (i - 2) + 0.2, since) * (0.85 + 0.35 * sin(clock * 17.0 - i * 1.7))
	rigs[4] = Transform3D.IDENTITY if there > 0.02 else GONE
	rigs[5] = Transform3D.IDENTITY if home_ > 0.02 else GONE
	var peek := 0.0 if tuesday else between(t, 0.6, 5.2, 0.12)
	lamps[0] = peek
	rigs[1] = at_(7.62, 6.6, -1) if peek > 0.01 else GONE
	var to := eye() - Vector3(8, 6.6, -1)
	var side := clampf(to.z / maxf(absf(to.x), 1.0), -0.35, 0.35) * smoothstep(1.4, 1.9, t)
	rigs[2] = at_(7.9, 6.6, -1 + side) if peek > 0.5 and fposmod(t, 2.3) > 0.12 else GONE

