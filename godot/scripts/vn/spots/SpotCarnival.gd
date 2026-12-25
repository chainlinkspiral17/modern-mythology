extends "res://scripts/vn/spots/SpotKit.gd"
## VIII, Strength: the carnival lot (draft 1, 2026-12-25). Andy's locale map:
## "Sun-bleached merry-go-round + faded big-top tent + striped ticket booth + a
## long wagon for the lion cage (empty)"; the gauntlet: the merry-go-round "has
## been sun-bleached to the colour of old teeth. The big-top is half-down,
## dropped on one of its anchor stakes". What it hides (mine): the
## merry-go-round lights up and goes round once, by itself.

const TOOTH := Color(0.74, 0.66, 0.50)
const FADED := Color(0.52, 0.17, 0.12)
const HORSES := 6

var _turned := 0.0


func _paint() -> void:
	_tone = Color(1.0, 0.7, 0.3)
	board(-17, -17, 17, 17, Color(0.070, 0.085, 0.040))
	ground(-17, -17, 17, 17, Color(0.20, 0.155, 0.095), 0.5)
	for i in 90:                               # weeds have the rest
		var x := int((h(i) - 0.5) * 34)
		var z := int((h(i + 100.0) - 0.5) * 34)
		put(x, 1, z, Color(0.26, 0.29, 0.11), LEAF, 0.2)
		if i % 3 == 0:
			put(x, 2, z, Color(0.42, 0.40, 0.18), LEAF, 0.5)
	# the big top, down on one knee
	var cx := -5
	var cz := -6
	for x in range(-12, 13):
		for z in range(-11, 12):
			var r := Vector2(x, z).length()
			if r > 11.2:
				continue
			var a := atan2(z, x)
			var sag := 1.0 - 0.68 * smoothstep(0.25, 1.0, cos(a - 2.35)) * smoothstep(1.0, 9.0, r)
			var tone := (TOOTH if int(floorf((a / TAU + 0.5) * 16.0)) % 2 == 0 else FADED) * (0.86 + 0.25 * h(floorf(a * 5.0) + floorf(r / 2.0) * 3.0))
			var y := int((6.0 + 11.0 * pow(1.0 - r / 11.2, 1.25)) * sag)
			var y1 := int((6.0 + 11.0 * pow(maxf(0.0, 1.0 - (r + 1.0) / 11.2), 1.25)) * sag)
			for j in range(mini(y, y1), y + 1):
				put(cx + x, maxi(j, 1), cz + z, tone, LEAF, 0.10)
			if r > 10.1:
				for j in range(1, y):
					put(cx + x, j, cz + z, tone * (0.72 if j < y - 1 else 1.15), LEAF, 0.12)
	for z in [4, 5]:                           # its mouth, tied open
		for x in range(-1, 2):
			for y in range(1, 6 - absi(x)):
				put(cx + x, y, cz + 6 + z, Color(0.035, 0.025, 0.030))
	for y in range(16, 24):
		put(cx, y, cz, Color(0.42, 0.34, 0.24))
	for m: Array in [[11, 5, 7], [-11, 3, 6], [5, 11, 6]]:
		for k in 7:
			loose(Vector3(cx + m[0] + (1.0 if m[0] > 0 else -1.0) * k * 0.55, maxf(0.5, 4.5 - k * 0.65), cz + m[1] + k * 0.25), TOOTH * 0.7, TINY, 0.0, 0.5)
	part(3)                                    # its flag
	for x in 5:
		for y in 3:
			if y <= 2 - x / 2:
				put(x + 1, -y, 0, FADED * 1.5, LEAF, 0.35 * x)
	# the merry-go-round
	part(0)
	var mx := 8
	var mz := 6
	disc(mx, 1, mz, 7.0, TOOTH * 0.62)
	disc(mx, 2, mz, 6.4, TOOTH * 0.85)
	for i in 40:
		var a := i * TAU / 40.0
		put(mx + int(roundf(cos(a) * 7.0)), 1, mz + int(roundf(sin(a) * 7.0)), FADED * (1.2 if i % 4 < 2 else 0.8))
	part(4)                                    # its top turns with it: ribs, a skirt of points, bulbs
	for x in range(-8, 9):
		for z in range(-8, 9):
			var r := Vector2(x, z).length()
			if r > 6.4:
				continue
			var a := atan2(z, x)
			var y := int(5.0 * pow(1.0 - r / 6.4, 0.8))
			var y1 := int(5.0 * pow(maxf(0.0, 1.0 - (r + 1.0) / 6.4), 0.8))
			var tone := TOOTH if int(floorf((a / TAU + 0.5) * 12.0)) % 2 == 0 else Color(0.36, 0.50, 0.48)
			for j in range(mini(y, y1), y + 1):
				put(x, j, z, tone * (0.85 + 0.3 * h(x * 3.0 + z)))
	for i in 24:
		var a := (i + 0.5) * TAU / 24.0
		put(int(roundf(cos(a) * 6.3)), -1, int(roundf(sin(a) * 6.3)), Color(1.0, 0.74, 0.32), LAMP, 2 if i % 2 == 0 else 3)
	for y in range(-12, 0):
		for q: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
			put(q.x, y, q.y, Color(1.0, 0.72, 0.34) if posmod(y, 3) == 0 else TOOTH * 0.8, LAMP if posmod(y, 3) == 0 else STONE, 1)
	put(0, 6, 0, Color(0.86, 0.62, 0.24))
	put(0, 7, 0, Color(0.86, 0.62, 0.24))
	glow(Vector3(0, -6, 0), 15.0, Color(0.42, 0.22, 0.07), 2, 1)
	glow(Vector3(0, -12.4, 0), 17.0, Color(0.34, 0.19, 0.06), 6, 1)
	for i in HORSES:
		part(5 + i)
		var c: Color = [Color(0.84, 0.78, 0.64), Color(0.46, 0.30, 0.20), Color(0.62, 0.62, 0.60)][i % 3]
		for x in range(-2, 2):
			put(x, 0, 0, c)
			put(x, 1, 0, c * 1.05)
		put(2, 1, 0, c)
		put(2, 2, 0, c * 1.1)
		put(3, 2, 0, c * 1.1)
		put(-3, 1, 0, c * 0.6)
		put(1, 2, 0, c * 0.55)
		put(-2, -1, 0, c * 0.8)
		put(2, -1, 0, c * 0.8)
		put(-1, 2, 0, FADED * 1.5)
		for y in range(3, 9):
			put(0, y, 0, Color(0.72, 0.52, 0.22))
		put(0, -2, 0, Color(0.72, 0.52, 0.22))
	part(0)
	# the ticket booth
	for x in range(-16, -11):
		for z in range(9, 14):
			for y in range(1, 9):
				if x in [-16, -12] or z in [9, 13]:
					put(x, y, z, TOOTH if posmod(x + z, 2) == 0 else FADED)
	for x in range(-15, -12):
		for y in range(4, 7):
			put(x, y, 13, Color(0.05, 0.04, 0.045))
	put(-14, 5, 12, Color(1.0, 0.62, 0.30), LAMP, 4)
	for x in range(-17, -10):
		put(x, 3 if x > -17 and x < -11 else 9, 14, TOOTH * 0.8)
	for k in 3:
		box(-17 + k, 9 + k, 8 + k, -11 - k, 9 + k, 14 - k, FADED * (1.2 - 0.1 * k) if k % 2 == 0 else TOOTH)
	letters("TICKETS", Vector3(-14, 8.2, 14.5), Color(0.95, 0.80, 0.52), 0.0, Vector3(1, 0, 0), 0.27)
	# the lion's wagon, its door open
	for x in range(-8, 1):
		for z in range(11, 16):
			put(x, 2, z, FADED * 1.2)
			put(x, 8, z, FADED * 1.35)
			if (z == 11 or z == 15) and posmod(x, 2) == 0 or ((x == -8 or x == 0) and (z == 11 or z == 15)):
				if not (z == 15 and x > -5 and x < -1):
					for y in range(3, 8):
						put(x, y, z, Color(0.62, 0.46, 0.20))
	for y in range(3, 8):                      # the door
		for k in [0, 2]:
			put(-1, y, 16 + k, Color(0.62, 0.46, 0.20))
	for x in [-7, -1]:
		for y in range(0, 4):
			for w in range(-1, 2):
				if Vector2(w, y - 1.5).length() < 2.0:
					put(x + w, y, 16, Color(0.80, 0.56, 0.18) if y == 1 or y == 2 else FADED * 0.8)
	for x in range(-7, 0):
		if h(x) > 0.4:
			put(x, 3, 13, Color(0.66, 0.54, 0.24))      # straw
	# a string of bulbs, most of them dead
	for y in range(1, 13):
		put(-10, y, 5, IRON * 1.7)
		put(16, y, -4, IRON * 1.7)
	for i in 16:
		var k := i / 15.0
		var at := Vector3(lerpf(-10, 16, k), 12.5 - 4.0 * sin(k * PI) * 0.8, lerpf(5, -4, k))
		loose(at, Color(1.0, 0.70, 0.32) if i % 5 == 2 else Color(0.20, 0.17, 0.13), TINY, 5.0 if i % 5 == 2 else 0.0, h(i))
		if i % 5 == 2:
			glow(at, 3.0, Color(0.28, 0.16, 0.05), 2, 3)


func _alive(delta: float) -> void:
	rigs[3] = Transform3D(Basis(Vector3.UP, 0.3 + 0.25 * sin(clock * 0.8)), Vector3(-5, 23, -6) * V)
	lamps[4] = 0.55 + 0.45 * h(floorf(clock * 0.7))
	lamps[3] = (0.9 if h(floorf(clock * 7.0)) > 0.10 else 0.3)
	var t := burst
	var on := between(t, 0.2, 10.4, 0.8)
	if t < 0.9:                                # it has to think about it
		on *= 0.35 + 0.65 * step_(sin(t * 47.0))
	var k := clampf((t - 1.2) / 8.4, 0.0, 1.0)
	var went := TAU * (k - sin(TAU * k) / TAU)
	_turned = went if t < 9.7 else 0.0
	lamps[1] = 0.06 + on * 0.95
	lamps[2] = 0.05 + on * (1.0 if fposmod(clock * 2.0, 1.0) < 0.5 else 0.45)
	if on > 0.05:
		lamps[3] = maxf(lamps[3], 0.05 + on * (0.45 if fposmod(clock * 2.0, 1.0) < 0.5 else 1.0))
	wash = Color(1.2, 0.68, 0.26) * on
	wash_at = Vector3(8, 7, 6)
	wash_far = 17.0
	var sway := 0.012 * sin(clock * 0.7)
	rigs[4] = stand(Vector3(8, 15, 6), -_turned + sway, Vector3(0.02, 0, 0.015))
	for i in HORSES:
		var a := i * TAU / HORSES + 0.4
		var up := 1.1 * sin(_turned * 5.0 + i * PI * (2.0 / 3.0)) * smoothstep(0.0, 0.4, _turned) if _turned > 0.0 else 0.0
		rigs[5 + i] = stand(Vector3(8, 0, 6), -_turned + sway) * stand(Vector3(cos(a) * 5.7, 5.4 + 0.9 * sin(i * 2.1) * (1.0 - on) + up, sin(a) * 5.7), -a - PI / 2)


static func step_(x: float) -> float:
	return 1.0 if x > 0.0 else 0.0
