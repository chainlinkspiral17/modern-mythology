extends "res://scripts/vn/spots/SpotKit.gd"
## VI, the Lovers: the roadside chapel (draft 1, 2026-12-25). Andy's locale
## map: "Tiny limestone chapel on raised mound in the cane fields, single bell
## tower, walled garden". Chapter 6 has "the frantic chirping of some
## unidentifiable bird just outside the window … The bird had been at it since
## six." What it hides: look at it and the bird stops, and so does the wind in
## the cane; it looks at you; and then "the unidentifiable bird resumed".

const LIME := Color(0.78, 0.72, 0.60)
const SLATE := Color(0.30, 0.33, 0.38)

var _head := 0.4
var _bell := 0.0


func _paint() -> void:
	board(-17, -17, 17, 17, Color(0.060, 0.080, 0.035))
	ground(-17, -17, 17, 17, Color(0.105, 0.095, 0.045), 0.5)
	for k in 4:                                # the mound
		disc(0, 1 + k, -3, 13.0 - k * 1.6, Color(0.115, 0.18, 0.065).lerp(Color(0.20, 0.27, 0.10), k * 0.25), 13.0 - (k + 1) * 1.6 - 1.2)
	for z in range(7, 18):                     # a shell path, and steps up to the door
		for x in range(-1, 3):
			put(x, 0, z, Color(0.60, 0.53, 0.42) * (0.85 + 0.3 * h(x * 3.0 + z * 5.0)))
	for k in 5:
		for x in range(-1, 3):
			for z in range(3, 9 - k):
				put(x, k, z + (1 if k == 0 else 0), LIME * 0.72)
	brick(-4, 5, -11, 5, 12, 1, LIME, 0.12)
	gable(-5, -12, 6, 2, 13, SLATE, 0, 1, LIME)
	for z: int in [-9, -5]:                    # narrow windows, candle light in them
		for x: int in [-4, 5]:
			for y in range(7, 11):
				put(x, y, z, Color(1.0, 0.62, 0.26), LAMP, 1)
				put(x, y, z + 1, Color(0.55, 0.20, 0.42), LAMP, 1)
			put(x, 11, z, LIME * 1.2)
	brick(-2, 5, 1, 3, 19, 4, LIME * 1.05, 0.12)      # the tower
	for x in range(0, 2):
		for y in range(5, 10):
			put(x, y, 4, Color(0.24, 0.13, 0.08) if y < 9 else Color(1.0, 0.66, 0.30), STONE if y < 9 else LAMP, 1)
	for x in [-1, 2]:
		for y in range(5, 11):
			put(x, y, 5, LIME * 0.85)
	for x in range(-1, 3):
		put(x, 10, 5, LIME * 1.15)
	cut(-1, 14, 1, 2, 18, 4)
	for y in range(14, 19):
		for z in range(2, 4):
			_cells[0].erase(Vector3i(-2, y, z))
			_cells[0].erase(Vector3i(3, y, z))
	for x in range(-3, 5):
		for z in range(0, 6):
			put(x, 19, z, LIME * 1.15)
	for k in 4:
		box(-2 + k, 20 + k * 2, 1 + mini(k, 1), 3 - k if k < 3 else 1, 21 + k * 2, 4 - mini(k, 1), SLATE * (1.0 + 0.1 * k)) if k < 3 else null
	for y in range(26, 31):
		put(0, y, 2, Color(0.92, 0.74, 0.40))
	put(-1, 29, 2, Color(0.92, 0.74, 0.40))
	put(1, 29, 2, Color(0.92, 0.74, 0.40))
	part(1)
	for x in range(0, 2):
		for z in range(0, 2):
			put(x, -1, z, Color(0.74, 0.50, 0.20))
			put(x, -2, z, Color(0.88, 0.60, 0.22))
	part(0)
	glow(Vector3(0.5, 9, 6), 8.0, Color(0.26, 0.14, 0.05), 2, 1)
	# the garden, inside a low wall
	for a in 120:
		var t := a * TAU / 120.0
		var x := int(roundf(cos(t) * 14.0))
		var z := int(roundf(sin(t) * 13.6)) - 1
		if z > 8 and absi(x) < 4:
			continue
		for y in range(0, 3 + (1 if posmod(a, 15) == 0 else 0)):
			put(x, y, z, LIME * (0.62 + 0.10 * y))
	for i in 46:
		var a := h(i) * TAU
		var r := 9.0 + 4.0 * h(i + 60.0)
		var x := int(cos(a) * r)
		var z := int(sin(a) * r) - 2
		if absi(x) < 3 and z > 0 or _cells[0].has(Vector3i(x, 4, z)):
			continue
		var y := 1
		while _cells[0].has(Vector3i(x, y, z)):
			y += 1
		put(x, y, z, Color(0.14, 0.25, 0.09), LEAF, 0.2)
		if i % 2 == 0:
			put(x, y + 1, z, [Color(0.95, 0.34, 0.40), Color(1.0, 0.85, 0.55), Color(0.80, 0.55, 0.95)][i % 3], LEAF, 0.35)
	# cane all round it, higher than the wall
	for x in range(-17, 18):
		for z in range(-17, 18):
			var out := Vector2(x, z + 1).length()
			if out < 15.6 or posmod(x + z, 2) != 0 or (z > 8 and absi(x - 1) < 4) or (absi(x) == 17 and absi(z) == 17):
				continue
			var tall_ := 7 + int(6.0 * h(x * 3.1 + z * 7.3)) - (4 if z > 9 else 0)
			var tone := h(floorf(x / 3.0) * 5.0 + floorf(z / 3.0) * 3.0)
			for y in range(0, tall_):
				var c := Color(0.17, 0.20, 0.055).lerp(Color(0.42, 0.46, 0.13), float(y) / tall_ * (0.7 + 0.5 * tone))
				put(x, y, z, c if y < tall_ - 1 else Color(0.66, 0.58, 0.36), LEAF, 1.5 * pow(float(y) / 13.0, 1.6))
	# the bird, on the gatepost
	for y in range(0, 5):
		put(5, y, 11, LIME * 0.8)
		put(-4, y, 11, LIME * 0.8)
	part(2)
	var up := Color(0.86, 0.48, 0.16)
	var back := Color(0.30, 0.30, 0.40)
	put(0, 1, 0, up)
	put(-1, 1, 0, back)
	put(-1, 2, 0, back * 1.1)
	put(0, 2, 0, up * 1.15)
	put(-2, 1, 0, back * 0.8)
	put(-3, 0, 0, back * 0.7)
	loose(Vector3(0, 0.2, 0), Color(0.4, 0.28, 0.14), TINY, 0.0, 0.5)
	part(3)
	put(0, 0, 0, back * 1.25)
	loose(Vector3(0.62, -0.05, 0), Color(1.0, 0.78, 0.25), TINY, 0.0, 0.5)
	for z in [-0.55, 0.55]:
		loose(Vector3(0.18, 0.12, z), Color(1.0, 0.95, 0.80), EYE, 4, 0.5)
	part(4)                                    # its song: three strokes from the beak
	for m: Array in [[0.5, 3], [0.0, 4], [-0.5, 3]]:
		for k in int(m[1]):
			loose(Vector3(cos(m[0]), sin(m[0]), 0) * (1.6 + k * 0.55), Color(1.0, 0.86, 0.36), TINY, 5.0, 0.5)
	part(0)
	for i in 7:                               # fireflies in the cane
		loose(Vector3((h(i) - 0.5) * 30, 8 + 5 * h(i + 5.0), (h(i + 9.0) - 0.5) * 30), Color(0.85, 1.0, 0.40), MOTE, 3.0, h(i + 20.0))
	lamps[7] = 0.0


func _alive(delta: float) -> void:
	var still := between(burst, 0.0, 5.0, 0.35)
	wind = 1.0 - 0.94 * still
	lamps[1] = 0.88 + 0.12 * sin(clock * 6.1) * sin(clock * 2.3) + 0.25 * still
	var t := fposmod(clock, 3.4)
	var song := 0.0
	if t < 2.3:
		song = maxf(0.0, sin(t * (17.0 if t < 1.2 else 26.0)))
	if burst > 5.0 and burst < 7.5:
		song = maxf(0.0, sin(clock * 29.0))      # it had something to say
	song *= 1.0 - still
	lamps[3] = song
	var want := 0.5 + 0.5 * sin(floorf(clock * 0.9) * 2.1)
	if still > 0.3:
		var to := eye() - Vector3(5, 7, 11)
		want = atan2(-to.z, to.x)
	_head = lerp_angle(_head, want, 1.0 - exp(-13.0 * delta))
	lamps[4] = 0.85
	var hop := 0.25 * song
	rigs[2] = stand(Vector3(5, 5 + hop, 11), 0.25)
	rigs[3] = stand(Vector3(5.6, 8.0 + hop + 0.25 * song, 10.9), _head)
	rigs[4] = stand(Vector3(5.8, 8.0, 11), 0.35) if song > 0.05 else GONE
	_bell = 0.12 * sin(clock * 1.4) * wind
	rigs[1] = Transform3D(Basis(Vector3.BACK, _bell), Vector3(0, 19, 2) * V)
