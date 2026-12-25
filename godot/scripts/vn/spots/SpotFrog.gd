extends "res://scripts/vn/spots/SpotKit.gd"
## XXI, the World: Frog Knows Best (draft 1, 2026-12-25). Andy's locale map:
## "Small wooden roadside aquarium + bait shop, painted frog above the door,
## tin roof, screened porch". Chapter 21: "lookin' for all the world like he
## owns the place, which maybe he does — sits the Frog. Rollin' a cigarette
## between webbed fingers with the unhurried economy of a being who had
## learned, somewhere in the Paleozoic, that haste was a mammalian invention",
## and "He does not light it." What it hides: he does it for you, and he
## doesn't.

const WOOD := Color(0.36, 0.44, 0.40)
const TIN := Color(0.46, 0.40, 0.36)
const GREEN := Color(0.24, 0.46, 0.14)
const BELLY := Color(0.72, 0.70, 0.36)

var _lid := 0.6


func _paint() -> void:
	board(-17, -17, 17, 17, Color(0.060, 0.080, 0.045))
	ground(-17, -17, 17, 17, Color(0.23, 0.185, 0.12), 0.4)
	for x in range(9, 18):                     # the bayou has one corner of it
		for z in range(0, 18):
			if x + z < 17 + int(1.6 * sin(z * 0.9)) or (x == 17 and z == 17):
				continue
			put(x, 0, z, Color(0.022, 0.050, 0.045) * (0.8 + 0.6 * h(floorf(x / 3.0) * 3.0 + z * 7.0)))
			if h(x * 5.0 + z * 3.0) > 0.80:
				loose(Vector3(x, 0.55, z), Color(0.40, 0.80, 0.45), GLINT, 0.0, h(x * 3.0 + z * 5.0))
	# the shop, a step off the ground
	for x in range(-14, 8):
		for z in range(-13, 1):
			for y in range(1, 11):
				if x in [-14, 7] or z in [-13, 0]:
					put(x, y, z, WOOD * (0.84 + 0.30 * h(y * 7.0 + (1.0 if z == 0 else 5.0))) if y > 1 else Color(0.22, 0.17, 0.13))
	gable(-15, -14, 8, 2, 11, TIN, 1, 1, WOOD * 0.95, 0.30)
	for x in range(-15, 9):                    # the porch: a tin roof, posts, screen
		for z in range(1, 8):
			put(x, 11 - z / 3, z, TIN * (1.0 if x % 2 == 0 else 0.80) if h(floorf(x / 3.0) * 3.0 + z) > 0.22 else Color(0.44, 0.20, 0.09))
		for z in range(1, 8):
			put(x, 1, z, Color(0.34, 0.24, 0.16) * (1.0 if x % 2 == 0 else 0.85))
	for x: int in [-15, -8, -3, 2, 8]:
		for y in range(2, 9):
			put(x, y, 7, Color(0.62, 0.56, 0.45))
	for x in range(-15, 9):
		put(x, 3, 7, Color(0.55, 0.50, 0.40)) if x < -7 or x > -4 else null
		if x < -8:
			for y in range(4, 9):
				if (x + y) % 2 == 0:
					loose(Vector3(x, y, 7), Color(0.15, 0.15, 0.14), TINY, 0.0, 0.5)
	for y in range(2, 9):                      # the door, open; a lamp behind it
		for x in range(-7, -3):
			put(x, y, 0, Color(1.0, 0.64, 0.28) if x > -7 and x < -4 and y < 8 else Color(0.60, 0.54, 0.42), LAMP if x > -7 and x < -4 and y < 8 else STONE, 1)
	glow(Vector3(-5.5, 4, 5), 9.0, Color(0.26, 0.14, 0.05), 2, 1)
	for x in range(-1, 7):                     # the aquarium: it is the window
		for y in range(3, 9):
			put(x, y, 0, Color(0.10, 0.62, 0.66).lerp(Color(0.30, 0.92, 0.80), (y - 3) / 6.0), LAMP, 2)
			if x in [-1, 6] or y in [3, 8]:
				put(x, y, 0, Color(0.60, 0.54, 0.42))
	for q: Array in [[0, 4], [1, 4], [1, 5], [4, 4], [5, 4], [5, 5], [5, 6]]:
		put(q[0], q[1], 0, Color(0.10, 0.44, 0.24), LAMP, 2)
	glow(Vector3(2.5, 5, 4), 9.0, Color(0.05, 0.26, 0.24), 2, 2)
	glow(Vector3(2.5, 1.6, 6), 9.0, Color(0.05, 0.22, 0.20), 6, 2)
	for i in 3:                                # fish
		part(1 + i)
		var c: Color = [Color(1.0, 0.52, 0.16), Color(1.0, 0.86, 0.46), Color(0.95, 0.34, 0.26)][i]
		for q: Array in [[0, 0], [0.5, 0], [0, 0.4], [-0.6, 0.3], [-0.6, -0.2]]:
			loose(Vector3(q[0], q[1], 0), c, TINY, 4.0, 0.5)
	part(0)
	# the sign, and he is painted on it too
	for x in range(-14, 6):
		for y in range(12, 18):
			put(x, y, 4, Color(0.70, 0.60, 0.40) * (0.9 + 0.16 * h(floorf(y / 2.0) * 3.0 + floorf(x / 6.0))))
	for x: int in [-12, 4]:
		put(x, 11, 3, Color(0.30, 0.22, 0.16))
		put(x, 12, 3, Color(0.30, 0.22, 0.16))
	letters("FROG KNOWS", Vector3(-2.2, 16.1, 4.6), Color(0.15, 0.25, 0.12), 0.0, Vector3(1, 0, 0), 0.35)
	letters("BEST", Vector3(-2.2, 13.8, 4.6), Color(0.55, 0.15, 0.10), 0.0, Vector3(1, 0, 0), 0.42)
	for q: Array in [[0, 0], [1, 0], [2, 0], [3, 0], [0, 1], [1, 1], [2, 1], [3, 1], [0, 2], [3, 2], [-1, 0], [4, 0]]:
		loose(Vector3(-12.6 + float(q[0]) * 0.8, 14.0 + float(q[1]) * 0.8, 4.65), Color(0.20, 0.42, 0.12), TYPE, 0.0, 0.8)
	# ice chest, bait, a skiff
	box(-14, 2, 4, -11, 4, 6, Color(0.74, 0.78, 0.76))
	for x in range(-14, -10):
		put(x, 5, 5, Color(0.62, 0.14, 0.10))
		put(x, 5, 4, Color(0.62, 0.14, 0.10))
		put(x, 5, 6, Color(0.62, 0.14, 0.10))
	for x: int in [-2, 0]:
		disc(x, 2, 5, 0.8, Color(0.42, 0.44, 0.46))
	for s in 2:
		for x in range(-7, -3):
			put(x, 1 if s == 0 else 0, 8 + s, Color(0.40, 0.29, 0.19))
	part(7)
	for x in range(-4, 5):
		for z in range(-1, 2):
			if absi(x) == 4 and absi(z) == 1:
				continue
			put(x, 0, z, Color(0.26, 0.32, 0.22))
			if absi(z) == 1 or absi(x) == 4:
				put(x, 1, z, Color(0.36, 0.43, 0.30))
	part(0)
	cypress(13, -10, 21, 1)
	for i in 12:
		var x := 10 + int(h(i) * 7)
		var z := 4 + int(h(i + 30.0) * 12)
		if x + z > 18:
			for y in 2 + int(h(i + 60.0) * 4):
				put(x, y, z, Color(0.25, 0.32, 0.12), LEAF, 0.35 * y)
	# the Frog himself, on the ridge, his feet on the tin
	part(4)
	for x in range(-3, 4):
		for y in range(0, 6):
			for z in range(-2, 3):
				var e := Vector3(x / 3.6, (y - 2.0) / 3.4, z / 2.7).length()
				if e < 1.0:
					put(x, y, z, BELLY if z > 0 and absi(x) < 3 and y < 4 else GREEN * (0.85 + 0.35 * h(x * 3.0 + y * 7.0 + z)))
	for s in [-1, 1]:                          # haunches, long feet
		for q: Array in [[4, 0, 0], [4, 1, 0], [4, 2, 0], [4, 1, 1], [4, 0, 1], [4, 0, 2], [3, 0, 3], [4, 0, 3], [5, 0, 3]]:
			put(s * int(q[0]), q[1], q[2], GREEN * 0.82)
	part(5)                                    # his head: wide, unimpressed
	for x in range(-3, 4):
		for z in range(-1, 4):
			for y in range(0, 3):
				if absi(x) == 3 and (z == 3 or z == -1):
					continue
				put(x, y, z, BELLY * 0.95 if y == 0 else GREEN * (1.05 + 0.2 * h(x * 5.0 + z * 3.0)))
	for x in range(-2, 3):
		put(x, 1, 3, GREEN * 0.45)
	for s in [-1, 1]:
		put(s * 2, 3, 1, GREEN * 1.2)
		put(s * 2, 3, 0, GREEN * 1.1)
		put(s * 3, 3, 1, GREEN * 1.0)
		for q: Array in [[1.75, 3.1], [2.25, 3.1], [1.75, 2.6], [2.25, 2.6]]:
			loose(Vector3(s * float(q[0]), q[1], 1.62), Color(1.0, 0.80, 0.24), TINY, 5.0, 0.5)
		loose(Vector3(s * 2.0, 2.85, 1.92), Color(0.05, 0.04, 0.03), TINY, 0.0, 0.5)
	part(6)                                    # and his eyelids
	for s in [-1, 1]:
		for q: Array in [[1.75, 0.5], [2.25, 0.5], [1.75, 0.0], [2.25, 0.0]]:
			loose(Vector3(s * float(q[0]), q[1], 0), GREEN * 0.95, TINY, 0.0, 0.5)
	part(8)                                    # the hand it is in
	put(0, 0, 0, GREEN * 1.1)
	put(1, 0, 0, GREEN * 1.1)
	put(1, -1, -1, GREEN * 0.9)
	put(2, -2, -2, GREEN * 0.8)
	part(9)                                    # and the other
	put(0, 0, 0, GREEN * 1.1)
	put(-1, 0, 0, GREEN * 1.1)
	put(-1, -1, -1, GREEN * 0.9)
	put(-2, -2, -2, GREEN * 0.8)
	part(10)                                   # it
	for k in 5:
		loose(Vector3(k * 0.5 - 1.0, 0, 0), Color(0.96, 0.94, 0.88) if k < 4 else Color(0.72, 0.52, 0.28), TINY, 0.0, 0.5)
	part(0)
	for i in 7:
		loose(Vector3(8 + 6 * h(i), 9 + 5 * h(i + 4.0), 8), Color(0.78, 1.0, 0.36), MOTE, 5.0, h(i + 20.0))


func _alive(delta: float) -> void:
	lamps[1] = 0.88 + 0.06 * sin(clock * 1.4)
	lamps[2] = 0.86 + 0.08 * sin(clock * 0.9)
	for i in 3:
		var pace: float = [0.5, -0.36, 0.28][i]
		var a := clock * pace + i * 2.0
		var at := Vector3(2.5 + 2.1 * cos(a), 5.5 + 1.2 * sin(a * 1.7 + i), 0.75)
		rigs[1 + i] = stand(at) if -sin(a) * pace > 0.0 else Transform3D(Basis(Vector3.UP, PI), at * V)
	rigs[7] = stand(Vector3(12.5, 0.8 + 0.18 * sin(clock * 0.9), 11.5), 0.75, Vector3(0.04 * sin(clock * 0.8), 0, 0.04 * sin(clock * 1.1)))
	var t := burst
	var seat := Vector3(2, 19.5, -6)
	var breath := 0.10 * sin(clock * 1.5)
	var awake := between(t, 0.2, 11.6, 0.6)
	rigs[4] = stand(seat, 0.12)
	var to := eye() - seat
	var turn_ := lerpf(0.35 * sin(clock * 0.21), clampf(atan2(to.x, to.z), -0.9, 0.9), awake)
	var head := stand(seat + Vector3(0, 5.2 + breath, 0.3), turn_, Vector3(0.06 * between(t, 9.0, 10.4, 0.4), 0, 0))
	rigs[5] = head
	# half shut, mostly; a slow blink; and one eye for you
	var want := 0.55
	if fposmod(clock, 5.3) < 0.22:
		want = 1.0
	if awake > 0.5:
		want = 0.06
	if t > 9.3 and t < 10.1:
		want = 0.9
	_lid = lerpf(_lid, want, 1.0 - exp(-16.0 * delta))
	rigs[6] = head * at_(0, 3.15 - 0.55 * _lid, 1.72 if _lid > 0.12 else 1.0)
	lamps[3] = 0.95
	lamps[7] = 0.0
	# he rolls it; he looks at it; he puts it in the corner of his mouth, and that is all he does
	var hold := Vector3(0, 3.4, 3.9)
	var roll := sin(clock * 5.0) * (1.0 if t < 5.2 or t > 12.0 else 0.0) * (1.0 if t < 12.0 else 0.35)
	var lift := between(t, 5.4, 11.0, 0.9)
	var chest := stand(seat, 0.12)
	rigs[9] = chest * stand(hold + Vector3(-1.5 + 0.30 * roll, -0.7 * lift, 0))
	rigs[8] = chest * stand(hold + Vector3(1.4 - 0.30 * roll, 0.0, 0)) if lift < 0.02 else chest * stand((hold + Vector3(1.4, 0, 0)).lerp(Vector3(2.9, 5.0, 4.2), minf(1.0, lift) * (1.0 - 0.8 * between(t, 7.0, 10.4, 0.6))))
	if t > 6.3 and t < 10.2:
		rigs[10] = head * stand(Vector3(2.6, 1.0, 3.9), -0.6, Vector3(0, 0, 0.16 + 0.06 * sin(clock * 1.7)))
	else:
		rigs[10] = chest * stand(hold + Vector3(0, 0.62, 0.35), 0.0, Vector3(clock * 5.0 * float(t < 5.2), 0, 0)) if lift < 0.02 else rigs[8] * stand(Vector3(0.2, 0.7, 0.3))
