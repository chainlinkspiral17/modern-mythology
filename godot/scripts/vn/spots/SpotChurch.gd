extends "res://scripts/vn/MapSpot.gd"
## V, the Hierophant: St. Jude's (draft 1, 2026-12-24). Frasier's own notes on
## his model: "the only church Frasier built. He gave it disproportionate
## detail: rose window, vestibule booth … a tiny phone receiver." Chapter 5:
## the steps, "a long black car idling by the curb", the bandstand, and "The
## crow on the bandstand watched him go. The crow would remember."
## What it hides: the phone rings in the vestibule, the car's lamps come on,
## and the crow turns its head and looks at whoever is looking.

const WALL := Color(0.72, 0.66, 0.56)
const STONE_ := Color(0.58, 0.53, 0.46)
const TIN := Color(0.30, 0.37, 0.47)
const COPPER := Color(0.16, 0.36, 0.30)
const BARK := Color(0.20, 0.14, 0.10)

var _bell := 0.0
var _bell_v := 0.0
var _toll := 9.0
var _head := 0.0
var _car := 0.0


func _paint() -> void:
	_tone = Color(0.3, 0.6, 1.0)
	board(-26, -26, 26, 26, Color(0.040, 0.100, 0.062))
	var cx := -7
	glow(Vector3(cx, 0.6, 30), 30.0, Color(0.05, 0.045, 0.11), 6, 1.0, 1.2)
	# the walk and the kerb and a strip of wet street
	box(cx - 4, 1, 14, cx + 4, 1, 18, STONE_ * 0.8)
	for x in range(-26, 27):
		put(x, 1, 18, STONE_ * 0.62)
		for z in range(19, 27):
			if absi(x) == 26 and z == 26:
				continue
			put(x, 0, z, Color(0.115, 0.106, 0.110))
			if z == 26 and posmod(x, 6) < 3:
				put(x, 0, z, Color(0.55, 0.40, 0.14))
	# the nave
	box(cx - 8, 1, -24, cx + 8, 1, 7, STONE_)
	box(cx - 7, 2, -23, cx + 7, 13, 6, WALL)
	for z in range(-24, 8):                    # its roof
		for k in 9:
			for s in [-1, 1]:
				put(cx + s * (8 - k), 14 + k, z, TIN * (1.0 if posmod(z, 3) != 0 else 1.28))
				if z == 6 or z == -23:
					for y in range(14, 14 + k):
						put(cx + s * (8 - k), y, z, WALL)
	for z in [-24, 7]:                         # nothing of it in front of the gable
		for k in 9:
			for s in [-1, 1]:
				put(cx + s * (8 - k), 14 + k, z, TIN * 1.35)
	for i in 4:                                # buttresses, and between them the coloured glass
		for s in [-1, 1]:
			var z0 := -21 + i * 8
			box(cx + s * 8, 2, z0, cx + s * 8, 10, z0 + 1, STONE_ * 1.05)
			if i < 4:
				for z in range(z0 + 3, z0 + 6):
					for y in range(5, 12):
						if z > 5 or (y == 11 and z != z0 + 4):
							continue
						var c: Color = [Color(0.16, 0.42, 1.0), Color(0.10, 0.70, 0.90), Color(0.95, 0.55, 0.16), Color(0.75, 0.14, 0.24)][int(h(z * 3.0 + y * 7.0 + i) * 3.99)]
						put(cx + s * 7, y, z, c.lerp(Color(0.16, 0.42, 1.0), 0.45), GLASS, 1.0)
	# the tower
	box(cx - 4, 2, 5, cx + 4, 25, 13, WALL * 1.05)
	for y in [14, 25]:
		box(cx - 5, y, 4, cx + 5, y, 14, STONE_ * 1.1)
	for y in range(2, 25):
		for x in [cx - 4, cx + 4]:
			put(x, y, 14, STONE_)
	# the doors: a pointed arch, red brown, a crack of light; and in it, low, the booth's small green lamp
	for x in range(-3, 4):
		for y in range(2, 11):
			if absi(x) + maxi(0, y - 7) > 3:
				continue
			var edge := absi(x) + maxi(0, y - 7) == 3
			put(cx + x, y, 13, STONE_ * 1.25 if edge else (Color(1.0, 0.62, 0.24) if x == 0 or y > 7 else Color(0.26, 0.10, 0.06)), STONE if edge or not (x == 0 or y > 7) else WINDOW, 1.0, 0.4)
	put(cx + 2, 5, 14, Color(0.35, 1.0, 0.55), LAMP, 2)
	put(cx + 2, 4, 14, Color(0.10, 0.09, 0.08))
	glow(Vector3(cx + 2, 5, 15), 6.0, Color(0.10, 0.42, 0.20), 2, 2)
	for s in 3:
		box(cx - 5 - s / 2, 3 - s, 14, cx + 5 + s / 2, 3 - s, 15 + s, STONE_ * (1.15 - 0.08 * s))
	for y in range(4, 11):
		for x in range(-2, 3):
			_cells[0].erase(Vector3i(cx + x, y, 14)) if x != 2 or y > 5 else null
	# the rose window
	for x in range(-4, 5):
		for y in range(-4, 5):
			var r := Vector2(x, y).length()
			if r > 4.4:
				continue
			var a := atan2(x, y)
			if r > 3.4:
				put(cx + x, 19 + y, 14, STONE_ * 1.35)
			elif r < 0.6:
				put(cx + x, 19 + y, 13, Color(1.0, 0.80, 0.36), GLASS, 1.0, 0.1)
			else:
				var leaf := int(floorf((a / TAU + 0.5) * 8.0 + 0.5)) % 2
				put(cx + x, 19 + y, 13, Color(1.0, 0.16, 0.30) if leaf == 0 else Color(0.16, 0.44, 1.0), GLASS, 1.0, 0.1 + 0.1 * leaf)
	glow(Vector3(cx, 19, 15), 9.0, Color(0.10, 0.075, 0.16), 2, 1)
	# the belfry, open on four sides
	for x in [cx - 3, cx - 2, cx + 2, cx + 3]:
		for z in [6, 7, 11, 12]:
			if absi(x - cx) == 2 and (z == 7 or z == 11):
				continue
			for y in range(26, 34):
				put(x, y, z, WALL)
	box(cx - 4, 33, 5, cx + 4, 34, 13, STONE_ * 1.1)
	for x in range(cx - 2, cx + 3):
		put(x, 32, 6, WALL)
		put(x, 32, 12, WALL)
	for z in range(7, 12):
		put(cx - 3, 32, z, WALL)
		put(cx + 3, 32, z, WALL)
	for y in range(35, 47):                    # the spire
		var r := int(roundf(3.4 * (46.0 - y) / 11.0))
		box(cx - r, y, 9 - r, cx + r, y, 9 + r, TIN * (1.0 if y % 2 == 0 else 1.22))
	for y in range(47, 53):
		put(cx, y, 9, Color(0.95, 0.74, 0.36), NEON)
	for x in range(-2, 3):
		put(cx + x, 50, 9, Color(0.95, 0.74, 0.36), NEON)
	part(1)                                    # the bell
	for x in range(-1, 2):
		for z in range(-1, 2):
			put(x, -2, z, Color(0.80, 0.52, 0.18))
			put(x, -3, z, Color(0.92, 0.62, 0.22))
	put(0, -1, 0, Color(0.55, 0.36, 0.14))
	put(0, -4, 0, Color(0.30, 0.20, 0.10))
	part(0)
	# the bandstand
	var bx := 15
	var bz := 7
	for x in range(-7, 8):
		for z in range(-7, 8):
			var r := maxf(maxf(absf(x), absf(z)), (absf(x) + absf(z)) * 0.72)
			if r <= 7.0:
				put(bx + x, 1, bz + z, STONE_ * 0.7)
				put(bx + x, 2, bz + z, Color(0.34, 0.24, 0.16))
			if r <= 7.3 and r > 6.2:
				put(bx + x, 11, bz + z, COPPER * 0.85)
			for k in 5:
				if r <= 7.0 - k * 1.5 and r > 5.0 - k * 1.5:
					put(bx + x, 12 + k, bz + z, COPPER * (1.0 + 0.10 * k))
	for p: Vector2i in [Vector2i(-6, -3), Vector2i(-6, 3), Vector2i(6, -3), Vector2i(6, 3), Vector2i(-3, -6), Vector2i(3, -6), Vector2i(-3, 6), Vector2i(3, 6)]:
		for y in range(3, 12):
			put(bx + p.x, y, bz + p.y, Color(0.62, 0.55, 0.45))
	for x in range(-7, 8):                     # its rail, open towards the street
		for z in range(-7, 8):
			var r := maxf(maxf(absf(x), absf(z)), (absf(x) + absf(z)) * 0.72)
			if r <= 6.6 and r > 5.7 and not (z > 4 and absi(x) < 3):
				put(bx + x, 5, bz + z, Color(0.52, 0.45, 0.36))
	put(bx, 10, bz, Color(1.0, 0.72, 0.36), LAMP, 5)
	glow(Vector3(bx, 9, bz), 8.0, Color(0.20, 0.11, 0.04), 2, 5)
	for i in 2:
		put(bx, 17 + i, bz, COPPER * 1.4)
	part(2)                                    # the crow
	var ink := Color(0.075, 0.085, 0.13)
	for x in range(-2, 2):
		put(x, 1, 0, ink)
	for x in range(-1, 2):
		put(x, 2, 0, ink * 1.5)
	put(-3, 1, 0, ink * 0.8)
	put(-4, 0, 0, ink * 0.8)
	put(1, 0, 0, Color(0.30, 0.22, 0.12))
	part(3)
	put(0, 0, 0, ink * 1.7)
	put(0, 1, 0, ink * 1.9)
	put(1, 0, 0, Color(0.24, 0.21, 0.18))
	for z in [-0.30, 0.30]:                    # two eyes, seen from in front; one from the side
		loose(Vector3(0.36, 1.12, z), Color(1.0, 0.86, 0.50), EYE, 4, 0.5)
	part(0)
	# a live oak behind it, with its moss
	for y in range(1, 13):
		var r := 2 if y < 4 else 1
		for x in range(-r, r + 1):
			for z in range(-1, 2):
				put(15 + x + (y - 4) / 5, y, -12 + z, BARK)
	for k in 5:
		for s in [-1, 1]:
			put(15 + s * (2 + k), 10 + k / 2, -12 + (k % 2), BARK)
	for m: Array in [[0, 0, 0, 7.5], [-6, -2, 3, 5.4], [6, -1, -2, 5.8], [1, -2, 6, 5.0], [-3, 1, -5, 5.2], [3, 3, 1, 5.0]]:
		var r: float = m[3]
		for x in range(-8, 9):
			for y in range(-6, 7):
				for z in range(-8, 9):
					var e := Vector3(x, y * 1.35, z).length() / r
					var n := h(floorf((x + m[0]) / 2.0) * 3.0 + floorf((y + m[1]) / 2.0) * 7.0 + floorf((z + m[2]) / 2.0) * 11.0)
					if e > 0.86 + 0.22 * n or e < 0.6:
						continue
					var up := clampf(0.42 + (y + m[1]) * 0.085 + n * 0.30, 0.0, 1.0)
					put(15 + x + int(m[0]), 18 + y + int(m[1]), -12 + z + int(m[2]), Color(0.030, 0.070, 0.045).lerp(Color(0.19, 0.30, 0.12), up), LEAF, 0.25 + 0.25 * up)
	for i in 15:                               # Spanish moss
		var a := h(i * 2.0) * TAU
		var r := 5.0 + 5.0 * h(i + 40.0)
		var px := 15 + int(cos(a) * r)
		var pz := -12 + int(sin(a) * r * 0.85)
		for k in 3 + int(h(i + 80.0) * 5.0):
			put(px, 14 - k, pz, Color(0.34, 0.38, 0.27) * (1.0 - k * 0.06), LEAF, 0.25 * (k + 1))
	# the long black car at the kerb
	part(4)
	var paint := Color(0.085, 0.080, 0.105)
	box(-9, 1, -2, 8, 2, 2, paint)
	box(-5, 3, -2, 3, 4, 2, paint * 1.25)
	for x in range(-4, 3):
		if x == -1:
			continue
		put(x, 3, 2, Color(0.42, 0.50, 0.62) * 0.8)
		put(x, 3, -2, Color(0.42, 0.50, 0.62) * 0.8)
	for z in [-1, 0, 1]:
		put(4, 3, z, Color(0.42, 0.50, 0.62) * 0.8)
	for x in range(-9, 9):
		put(x, 1, 2, Color(0.50, 0.46, 0.40) if x != -6 and x != 5 else Color(0.03, 0.03, 0.03))
	for x in [-6, -5, 5, 6]:
		put(x, 0, 2, Color(0.03, 0.03, 0.035))
		put(x, 0, -2, Color(0.03, 0.03, 0.035))
	for x in [-5.5, 5.5]:
		for z in [-2.25, 2.25]:
			loose(Vector3(x, 0.55, z), Color(0.58, 0.54, 0.48), TYPE, 0.0, 0.7)
	for z in [-2, 2]:
		put(9, 2, z, Color(1.0, 0.92, 0.72), LAMP, 3)
		put(-10, 2, z, Color(1.0, 0.10, 0.06), LAMP, 6)
	put(9, 1, 0, Color(0.60, 0.55, 0.48))
	glow(Vector3(11, 2, 0), 9.0, Color(0.42, 0.34, 0.20), 2, 3, 1.5)
	glow(Vector3(-11, 2, 0), 5.0, Color(0.26, 0.02, 0.01), 2, 6)
	for n in 3:
		for k in 3:
			loose(Vector3(-11, 1, 1), Color(0.30, 0.27, 0.26), SMOKE, 9.0, n / 3.0 + 0.02 * k)
	part(0)
	# a lamp post by the steps
	for y in range(1, 12):
		put(cx + 9, y, 16, Color(0.10, 0.10, 0.10))
	put(cx + 9, 12, 16, Color(1.0, 0.74, 0.40), LAMP, 5)
	put(cx + 9, 13, 16, Color(0.10, 0.10, 0.10))
	glow(Vector3(cx + 9, 12, 16), 7.0, Color(0.26, 0.15, 0.06), 2, 5)
	lamps[0] = 1.0


func _found() -> void:
	burst = 0.0


func _alive(delta: float) -> void:
	# somebody goes by inside with a light
	lamps[1] = 0.86 + 0.14 * sin(clock * 0.31) + 0.05 * sin(clock * 2.7)
	lamps[5] = 0.95 + 0.05 * sin(clock * 1.7) * sin(clock * 0.6)
	# the bell: a slow swing now and then, that dies away
	_toll -= delta
	if _toll < 0.0:
		_toll = rng.randf_range(17.0, 26.0)
		_bell_v += 2.6
	_bell_v += (-9.0 * _bell - 0.42 * _bell_v) * delta
	_bell += _bell_v * delta
	rigs[1] = Transform3D(Basis(Vector3.BACK, clampf(_bell, -0.9, 0.9)), Vector3(-7, 32, 9) * V)
	# the phone: two short and a rest, three times over
	var ring := 0.0
	if burst < 5.4:
		var t := fposmod(burst, 1.8)
		ring = 1.0 if (t < 0.34 or (t > 0.5 and t < 0.84)) else 0.0
		lamps[1] += 0.10 * ring
	lamps[2] = lerpf(lamps[2], 0.16 + 1.25 * ring, 1.0 - exp(-24.0 * delta))
	quick = lerpf(quick, 0.75 * ring, 1.0 - exp(-7.0 * delta))      # and the call goes out along the board
	# somebody's driver hears it
	var on := 1.0 if burst > 2.1 and burst < 9.0 else 0.0
	_car = move_toward(_car, on, delta * 2.2)
	lamps[3] = 0.14 + 1.15 * _car
	lamps[6] = 0.55 + 0.5 * _car
	rigs[4] = at_(-3.0, 0.55, 22.0)              # its wheels are on the street (Andy, Dec 24)
	# the crow: looks along the street, looks at the doors; and then at you
	var want := 0.0
	var k := floorf(clock * 0.21)
	want = [0.0, 2.5, 0.35, -0.5, 2.9][int(h(k) * 4.99)]
	if burst > 2.9 and burst < 8.0:
		var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
		if cam != null:
			var to := to_local(cam.global_position) - Vector3(16, 22, 7) * V
			want = atan2(-to.z, to.x)
	_head = lerp_angle(_head, want, 1.0 - exp(-11.0 * delta))
	lamps[4] = 0.55 + (0.9 if burst > 3.1 and burst < 8.0 else 0.0)
	var hop := 0.0
	rigs[2] = at_(15.0, 18.5 + hop, 7.0)
	rigs[3] = Transform3D(Basis(Vector3.UP, _head), Vector3(16.6, 21.2 + 0.12 * sin(clock * 1.1), 7.0) * V)
