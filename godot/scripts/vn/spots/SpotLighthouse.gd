extends "res://scripts/vn/spots/SpotKit.gd"
## IX, the Hermit: the bayou lighthouse (draft 1, 2026-12-25). Andy's locale
## map: "18m tall whitewashed brick lighthouse on a cypress-pile platform,
## single dwelling at the base, deep south end of the bayou". Chapter 9 has the
## company: "The three-legged calico cat with eyes like chips of obsidian", the
## crow that "had begun, two months ago, to leave Joanna gifts", and "Once,
## memorably, a small flat key". What it hides: the crow comes with the key.

const WHITE := Color(0.84, 0.80, 0.72)
const CYPRESS := Color(0.34, 0.24, 0.16)
const CRAYON := Color(0.15, 0.17, 0.27)

var _sweep := 0.0


func _paint() -> void:
	board(-17, -17, 17, 17, Color(0.020, 0.040, 0.050))
	for x in range(-17, 18):                   # still water, black, with the town in it
		for z in range(-17, 18):
			if absi(x) == 17 and absi(z) == 17:
				continue
			var n := h(floorf(x / 3.0) * 3.0 + z * 7.0)
			put(x, 0, z, Color(0.018, 0.042, 0.052) * (0.8 + 0.6 * n))
			if n > 0.86:
				loose(Vector3(x, 0.55, z), Color(0.85, 0.55, 0.20) if x % 2 == 0 else Color(0.20, 0.55, 0.62), GLINT, 0.0, h(x * 3.0 + z * 5.0))
	# the platform on its piles
	for x in range(-9, 10):
		for z in range(-10, 6):
			put(x, 4, z, CYPRESS * (1.0 if posmod(z, 2) == 0 else 0.8))
			if x in [-9, 9] or z in [-10, 5]:
				put(x, 3, z, CYPRESS * 0.65)
	for x in [-9, -3, 3, 9]:
		for z in [-10, -4, 5]:
			for y in range(0, 4):
				put(x, y, z, CYPRESS * 0.6)
	# the tower: it narrows as it goes up
	for y in range(5, 35):
		var r := 4.4 - 1.5 * (y - 5) / 30.0
		disc(-3, y, -4, r, WHITE * (0.94 + 0.10 * h(y * 3.0)) if y % 12 > 2 or y > 30 else Color(0.62, 0.12, 0.09), r - 1.3)
	for y: int in [11, 18, 25]:
		put(-3, y, 0 if y < 18 else -1, AMBER, WINDOW, 0.9, 0.3)
		put(-3, y + 1, 0 if y < 18 else -1, AMBER, WINDOW, 0.9, 0.3)
	for x in range(-4, -1):
		for y in range(5, 9):
			put(x, y, 1, Color(0.20, 0.30, 0.30) if y < 8 else WHITE * 0.7)
	disc(-3, 35, -4, 4.6, Color(0.24, 0.24, 0.26))
	for i in 24:
		var a := i * TAU / 24.0
		put(-3 + int(roundf(cos(a) * 4.6)), 37, -4 + int(roundf(sin(a) * 4.6)), IRON * 1.6)
		if i % 4 == 0:
			put(-3 + int(roundf(cos(a) * 4.6)), 36, -4 + int(roundf(sin(a) * 4.6)), IRON * 1.6)
	for y in range(36, 41):                    # the lamp room
		for q: Vector2i in [Vector2i(-2, -2), Vector2i(2, -2), Vector2i(-2, 2), Vector2i(2, 2)]:
			put(-3 + q.x, y, -4 + q.y, IRON * 1.5)
	for y in range(37, 40):
		disc(-3, y, -4, 1.1, Color(1.0, 0.92, 0.66), -1.0, LAMP, 1)
	for k in 4:
		disc(-3, 41 + k, -4, 3.2 - k * 0.95, Color(0.50, 0.13, 0.10) * (1.0 + 0.1 * k))
	put(-3, 45, -4, IRON * 1.5)
	glow(Vector3(-3, 38, -4), 15.0, Color(0.50, 0.40, 0.22), 2, 1)
	# the keeper's house
	brick(2, 5, -8, 8, 10, 0, Color(0.50, 0.56, 0.52), 0.08)
	gable(1, -9, 9, 1, 11, Color(0.36, 0.20, 0.15), 0, 1, Color(0.50, 0.56, 0.52), 0.2)
	pane(4, 7, 0, 3, 2, AMBER, 1.0, 0, WHITE * 0.8)
	pane(8, 7, -5, 2, 2, AMBER, 1.0, 1, WHITE * 0.8)
	glow(Vector3(5, 8, 2), 6.0, Color(0.20, 0.11, 0.04))
	put(7, 14, -6, Color(0.40, 0.20, 0.14))
	put(7, 15, -6, Color(0.40, 0.20, 0.14))
	for n in 3:
		for k in 2:
			loose(Vector3(7, 16, -6), Color(0.40, 0.36, 0.34), SMOKE, 11.0, n / 3.0 + 0.03 * k)
	# the jetty
	for z in range(6, 16):
		for x in range(-2, 4):
			put(x, 4, z, CYPRESS * (1.15 if posmod(z, 2) == 0 else 0.92))
	for z in [9, 15]:
		for x in [-2, 3]:
			for y in range(0, 7 if z == 15 else 4):
				put(x, y, z, CYPRESS * 0.7)
	put(3, 7, 15, AMBER, LAMP, 2)
	glow(Vector3(3, 7, 15), 7.0, Color(0.32, 0.18, 0.06), 2, 2)
	glow(Vector3(3, 0.6, 16), 8.0, Color(0.24, 0.13, 0.04), 6, 2)
	cypress(13, -9, 20)
	cypress(-14, 5, 15)
	cypress(-13, -13, 22)
	for i in 14:                               # knees, and reeds
		var x := int((h(i) - 0.5) * 32)
		var z := int((h(i + 30.0) - 0.5) * 32)
		if absi(x) < 11 and z < 7 or absi(x) < 5:
			continue
		for y in 1 + int(h(i + 60.0) * 4):
			put(x, y, z, Color(0.24, 0.28, 0.12) if i % 2 == 0 else Color(0.22, 0.17, 0.13), LEAF if i % 2 == 0 else STONE, 0.3 * y)
	part(1)                                    # the beam: one way, and the other
	glow(Vector3(0.5, 0, 0), 62.0, Color(0.34, 0.29, 0.17), 10, 1, 0.26)
	part(2)
	glow(Vector3(0.5, 0, 0), 62.0, Color(0.34, 0.29, 0.17), 10, 1, 0.26)
	part(3)                                    # the cat: cream, orange and black, and three legs
	var cream := Color(0.88, 0.80, 0.68)
	var rust := Color(0.78, 0.40, 0.14)
	var ink := Color(0.10, 0.085, 0.085)
	for m: Array in [[-1, 1, cream], [0, 1, rust], [1, 1, cream], [-1, 2, rust], [0, 2, ink], [1, 2, cream], [-1, 0, cream], [1, 0, cream]]:
		put(m[0], m[1], 0, m[2])
	put(0, 1, 1, cream)
	put(0, 2, 1, rust)
	put(-1, 0, 1, cream * 0.9)
	part(4)
	put(0, 0, 0, cream)
	put(0, 0, 1, rust)
	put(1, 0, 0, cream)
	put(1, 0, 1, ink)
	loose(Vector3(0.3, 0.72, -0.2), ink, TINY, 0.0, 0.5)
	loose(Vector3(0.3, 0.72, 1.2), rust, TINY, 0.0, 0.5)
	for z in [0.15, 0.85]:
		loose(Vector3(1.42, 0.12, z), Color(0.42, 0.62, 0.58), EYE, 3, 0.5)
	part(5)
	for k in 3:
		put(-k, k / 2, 0, [rust, ink, ink][k])
	part(6)                                    # the crow
	for x in range(-1, 2):
		put(x, 0, 0, CRAYON * 1.4)
	put(-2, 0, 0, CRAYON)
	put(2, 1, 0, CRAYON * 1.9)
	loose(Vector3(2.7, 0.9, 0), Color(0.34, 0.30, 0.24), TINY, 0.0, 0.5)
	for z in [-0.5, 0.5]:
		loose(Vector3(2.15, 1.15, z), Color(1.0, 0.86, 0.50), EYE, 3, 0.5)
	for s in 2:
		part(7 + s)
		for k in 3:
			put(0, 0, (1 if s == 0 else -1) * (1 + k), CRAYON * (1.5 - 0.3 * k))
			if k < 2:
				put(-1, 0, (1 if s == 0 else -1) * (1 + k), CRAYON * 1.2)
	part(9)                                    # the key: small and flat
	for q: Array in [[0, 0], [1, 0], [0, 1], [1, 1], [2, 0.5], [3, 0.5], [4, 0.5], [4, -0.3], [3, -0.3]]:
		if q != [0, 0] or true:
			loose(Vector3(float(q[0]) * 0.5, 0, float(q[1]) * 0.55), Color(1.0, 0.80, 0.32), TINY, 6.0, 0.5)
	glow(Vector3(1, 0.4, 0), 4.5, Color(0.52, 0.36, 0.10), 2, 4)
	part(0)


func _alive(delta: float) -> void:
	_sweep += delta * 0.42
	lamps[1] = 0.95 + 0.05 * sin(clock * 3.0)
	lamps[2] = 0.88 + 0.12 * sin(clock * 5.3) * sin(clock * 2.1)
	lamps[3] = 1.0
	rigs[1] = stand(Vector3(-3, 38, -4), _sweep, Vector3(0, 0, -0.10))
	rigs[2] = stand(Vector3(-3, 38, -4), _sweep + PI, Vector3(0, 0, -0.10))
	wash = Color(1.0, 0.86, 0.55) * 0.55
	wash_at = Vector3(-3 + cos(_sweep) * 26.0, 14, -4 - sin(_sweep) * 26.0)
	wash_far = 14.0
	# the cat: tail, breath; and the head goes to whatever is worth it
	var cat := Vector3(-0.6, 5, 11)
	rigs[3] = big_(cat, 0.15)
	rigs[5] = big_(cat + Vector3(-2, 1.5, 0.2) * 1.4, 0.15 + 0.5 * sin(clock * 1.7) * absf(sin(clock * 0.31)))
	var look_ := -0.9 + 0.8 * sin(floorf(clock * 0.45) * 2.3)
	var t := burst
	var there := Vector3(2.6, 5.4, 8.6)
	var from := Vector3(-30, 40, 22)
	var off := Vector3(28, 46, -20)
	var at := there
	var flap := 0.0
	var yaw := 0.0
	if t < 2.4:
		var k := 1.0 - pow(1.0 - t / 2.4, 2.0)
		at = from.lerp(there, k) - Vector3(0, 7.0 * sin(k * PI), 0)
		yaw = atan2(-(there - from).z, (there - from).x)
		flap = 1.0
	elif t < 6.4:
		at.y += 0.5 * absf(sin(t * 6.0)) * between(t, 3.3, 4.3, 0.2)
		yaw = lerpf(atan2(-(there - from).z, (there - from).x), -2.4, ease_(t, 2.4, 2.9))
		if t > 4.4:
			var to := eye() - there
			yaw = lerp_angle(yaw, atan2(-to.z, to.x), ease_(t, 4.4, 4.7))
	elif t < 9.2:
		var k := pow((t - 6.4) / 2.8, 1.5)
		at = there.lerp(off, k) + Vector3(0, 3.0 * sin(k * PI), 0)
		yaw = atan2(-(off - there).z, (off - there).x)
		flap = 1.0
	if t < 9.2:
		rigs[6] = big_(at, yaw)
		look_ = atan2(-(at - cat).z, (at - cat).x) if t < 6.8 else look_
		var beat := sin(clock * 15.0) * flap
		for s in 2:
			rigs[7 + s] = rigs[6] * Transform3D(Basis(Vector3.RIGHT, (-1.0 if s == 0 else 1.0) * (0.9 * beat if flap > 0.0 else -0.95)), Vector3(0, 0.2, 0) * V)
	else:
		for s in 3:
			rigs[6 + s] = GONE
	if t < 3.0:
		rigs[9] = rigs[6] * stand(Vector3(3.0, 0.3, 0), 0.8) if t < 2.9 else stand(there + Vector3(-1.0, 0.0, 1.4), 0.5)
	elif t < 17.0:
		rigs[9] = stand(Vector3(1.0, 4.85, 9.8), 0.5)
	else:
		rigs[9] = GONE
	lamps[4] = (0.35 + 0.65 * pow(maxf(sin(t * 3.0 - 2.0), 0.0), 3.0)) * (1.0 - smoothstep(16.0, 17.0, t)) * smoothstep(2.6, 3.0, t)
	if t > 7.4 and t < 16.0:
		look_ = -0.2 if t < 10.0 else -1.2
	rigs[4] = big_(cat + Vector3(1.4, 3, -0.4) * 1.4, look_)


## the animals are not to scale; they never are
static func big_(p: Vector3, a := 0.0) -> Transform3D:
	return stand(p, a) * Transform3D(Basis.from_scale(Vector3.ONE * 1.4), Vector3.ZERO)
