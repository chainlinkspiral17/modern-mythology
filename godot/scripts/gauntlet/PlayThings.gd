extends RefCounted
## PlayThings — what a night that is a play puts on the tables (draft 1, 2027-01-01): fifteen dishes, the flat-top Hector cooks on, candles,
## bills, and the breaker box. All of it is modelled, in metres, and stands where it is put; nothing here is a picture.
##
##   PlayThings.dish("gumbo") · dish("gumbo", true) what is left of it · pan("gumbo") · griddle() · candle() · slip(lines) · breaker()

const P := preload("res://scripts/vn/StageProps.gd")
const CHINA := Color(0.72, 0.68, 0.61)


static func _plate(n: Node3D, wide := 0.128, deep := 0.0) -> void:
	var k := wide / 0.115
	P._turned(n, [Vector2(0.0, 0.006), Vector2(0.060 * k, 0.006), Vector2(0.064 * k, 0.0), Vector2(0.070 * k, 0.0), Vector2(0.074 * k, 0.007), Vector2(0.098 * k, 0.016 + deep), Vector2(0.113 * k, 0.022 + deep), Vector2(0.115 * k, 0.025 + deep), Vector2(0.112 * k, 0.027 + deep), Vector2(0.096 * k, 0.021 + deep), Vector2(0.076 * k, 0.013), Vector2(0.0, 0.012)], CHINA)


static func _bowl(n: Node3D, soup: Color, full := true) -> void:
	P._turned(n, [Vector2(0.0, 0.004), Vector2(0.040, 0.004), Vector2(0.043, 0.0), Vector2(0.047, 0.0), Vector2(0.049, 0.008), Vector2(0.073, 0.026), Vector2(0.088, 0.052), Vector2(0.091, 0.060), Vector2(0.087, 0.0605), Vector2(0.083, 0.052), Vector2(0.068, 0.028), Vector2(0.040, 0.012), Vector2(0.0, 0.010)], CHINA)
	if full:
		P._turned(n, [Vector2(0.0780, 0.0455), Vector2(0.0760, 0.0466), Vector2(0.050, 0.0470), Vector2(0.0, 0.0474)], soup)
	else:
		P._turned(n, [Vector2(0.045, 0.0150), Vector2(0.030, 0.0140), Vector2(0.0, 0.0130)], soup)


## a rounded lump: shrimp, meatballs, potatoes
static func _lump(n: Node3D, r: Vector3, at: Vector3, c: Color, turned := Vector3.ZERO) -> void:
	var m := SphereMesh.new()
	m.radius = 1.0
	m.height = 2.0
	m.radial_segments = 18
	m.rings = 9
	P._piece(n, m, at, c, turned)
	(n.get_child(n.get_child_count() - 1) as Node3D).scale = r


## a noodle, or a bone, or the claw of a crab: a bent rod
static func _bent(n: Node3D, pts: Array, thick: float, flat: float, c: Color) -> void:
	var curve := Curve3D.new()
	for i in pts.size():
		var along: Vector3 = ((pts[mini(i + 1, pts.size() - 1)] as Vector3) - pts[maxi(i - 1, 0)]) / 6.0
		curve.add_point(pts[i], -along, along)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	var steps := 5 * (pts.size() - 1)
	var rings: Array = []
	for i in steps + 1:
		var u := float(i) / steps
		var at := curve.sample_baked(u * curve.get_baked_length(), true)
		var go := (curve.sample_baked(minf(u + 0.02, 1.0) * curve.get_baked_length(), true) - curve.sample_baked(maxf(u - 0.02, 0.0) * curve.get_baked_length(), true)).normalized()
		var side := go.cross(Vector3.UP).normalized() if absf(go.y) < 0.95 else Vector3.RIGHT
		var up := side.cross(go)
		var ring: Array = []
		for k in 7:
			var a := TAU * k / 7.0
			ring.append(at + side * cos(a) * flat + up * sin(a) * thick)
		rings.append(ring)
	for i in steps:
		for k in 7:
			for q: Vector2i in [Vector2i(0, 0), Vector2i(0, 1), Vector2i(1, 0), Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1)]:
				st.add_vertex(rings[i + q.x][(k + q.y) % 7])
	st.generate_normals()
	P._piece(n, st.commit(), Vector3.ZERO, c, Vector3.ZERO)
	((n.get_child(n.get_child_count() - 1) as MeshInstance3D).material_override as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED


static func _noodles(n: Node3D, many: int, wide: float, c: Color, flat := 0.0022, thick := 0.0017) -> void:
	for i in many:
		var a := i * 2.399
		var r := wide * (0.35 + 0.65 * fposmod(i * 0.618, 1.0))
		var h := 0.018 + 0.024 * (1.0 - r / wide) + 0.004 * (i % 3)
		var pts: Array = []
		for k in 5:
			var b := a + k * (0.55 + 0.2 * (i % 3))
			pts.append(Vector3(cos(b) * r, h + 0.006 * sin(k * 1.9 + i), sin(b) * r))
		_bent(n, pts, thick, flat, c.darkened(0.05 * (i % 4)))


static func _leaf(n: Node3D, at: Vector3, c := Color(0.16, 0.30, 0.09)) -> void:
	for i in 3:
		P._petal(n, 0.012, 0.018, 0.5, at, c.darkened(0.06 * i), Vector3(-0.35, i * 2.1, 0))


static func dish(what: String, eaten := false) -> Node3D:
	var n := Node3D.new()
	var hot := not eaten
	if eaten:
		if what in ["gumbo", "etouffee", "bisque"]:
			_bowl(n, Color(0.20, 0.10, 0.05), false)
		elif what != "cup":
			_plate(n, 0.100 if what == "pie" else 0.128)
			P._box(n, Vector3(0.006, 0.002, 0.120), Vector3(0.022, 0.0150, 0.0), Color(0.60, 0.58, 0.55), Vector3(0, 0.3, 0))
			for i in 4:
				_lump(n, Vector3(0.005, 0.002, 0.004) * (1.0 + 0.5 * (i % 2)), Vector3(-0.030 + 0.016 * i, 0.0135, 0.022 * sin(i * 2.3)), Color(0.34, 0.20, 0.10))
		return n
	match what:
		"cup":
			n.queue_free()
			return P.make("cup")
		"pie":                                              # a wedge of pecan
			_plate(n, 0.100)
			var st := SurfaceTool.new()
			for part: Array in [[0.013, 0.019, Color(0.58, 0.38, 0.18)], [0.019, 0.040, Color(0.36, 0.17, 0.05)], [0.040, 0.043, Color(0.28, 0.12, 0.04)]]:
				st.clear()
				st.begin(Mesh.PRIMITIVE_TRIANGLES)
				var tip := Vector3(0, 0, -0.062)
				var l := Vector3(-0.045, 0, 0.045)
				var r := Vector3(0.045, 0, 0.045)
				var lo := Vector3(0, part[0], 0)
				var hi := Vector3(0, part[1], 0)
				for q: Array in [[tip + hi, r + hi, l + hi], [tip + lo, l + lo, tip + hi], [l + lo, l + hi, tip + hi], [tip + lo, tip + hi, r + lo], [r + lo, tip + hi, r + hi], [l + lo, r + lo, l + hi], [r + lo, r + hi, l + hi]]:
					for v: Vector3 in q:
						st.add_vertex(v)
				st.generate_normals()
				P._piece(n, st.commit(), Vector3.ZERO, part[2], Vector3.ZERO)
				((n.get_child(n.get_child_count() - 1) as MeshInstance3D).material_override as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
			for i in 13:                                    # the nuts, in rows
				var z := -0.030 + 0.018 * (i / 3) + 0.004 * (i % 2)
				var x := (float(i % 3) - 1.0) * 0.38 * (z + 0.062)
				_lump(n, Vector3(0.0055, 0.0040, 0.0090), Vector3(x, 0.0445, minf(z, 0.036)), Color(0.42, 0.22, 0.08), Vector3(0, 0.5 * sin(i * 2.0), 0))
			P._box(n, Vector3(0.096, 0.012, 0.010), Vector3(0, 0.040, 0.047), Color(0.62, 0.42, 0.21))
			hot = false
		"grits":
			_plate(n)
			_lump(n, Vector3(0.050, 0.016, 0.046), Vector3(-0.034, 0.014, -0.018), Color(0.80, 0.76, 0.64))
			_lump(n, Vector3(0.026, 0.006, 0.022), Vector3(-0.034, 0.0275, -0.018), Color(0.62, 0.46, 0.26))
			for i in 2:
				var egg := Node3D.new()
				egg.position = Vector3(0.034, 0.0125, -0.030 + 0.062 * i)
				egg.rotation.y = 1.3 * i
				n.add_child(egg)
				P._turned(egg, [Vector2(0.036, 0.0), Vector2(0.035, 0.003), Vector2(0.028, 0.0048), Vector2(0.0, 0.0062)], Color(0.82, 0.79, 0.71))
				P._turned(egg, [Vector2(0.0140, 0.0050), Vector2(0.0135, 0.0090), Vector2(0.0100, 0.0124), Vector2(0.0, 0.0142)], Color(0.86, 0.48, 0.08))
			P._box(n, Vector3(0.055, 0.010, 0.050), Vector3(-0.036, 0.018, 0.052), Color(0.62, 0.40, 0.19), Vector3(0.1, 0.5, 0))
		"skillet":                                          # in its own black iron, on a board
			P._round(n, 0.118, 0.118, 0.014, Vector3(0, 0.007, 0), Color(0.34, 0.20, 0.10))
			P._turned(n, [Vector2(0.0, 0.015), Vector2(0.078, 0.015), Vector2(0.094, 0.044), Vector2(0.097, 0.044), Vector2(0.090, 0.038), Vector2(0.076, 0.020), Vector2(0.0, 0.020)], Color(0.055, 0.05, 0.05))
			P._box(n, Vector3(0.022, 0.009, 0.100), Vector3(0, 0.038, 0.140), Color(0.055, 0.05, 0.05))
			for i in 20:
				var a := i * 2.399
				var r := 0.072 * sqrt((i + 0.5) / 20.0)
				var at := Vector3(cos(a) * r, 0.027 + 0.006 * (i % 3), sin(a) * r)
				if i % 3 == 0:
					P._round(n, 0.0125, 0.0125, 0.008, at, Color(0.44, 0.13, 0.07), Vector3(0.4 * sin(i), 0, 0.5 * cos(i)))
				elif i % 3 == 1:
					P._box(n, Vector3(0.016, 0.013, 0.016), at, Color(0.66, 0.44, 0.17), Vector3(0.3, i, 0.2))
				else:
					P._box(n, Vector3(0.026, 0.004, 0.007), at + Vector3(0, 0.006, 0), [Color(0.56, 0.08, 0.05), Color(0.20, 0.34, 0.09)][(i / 3) % 2], Vector3(0.2, i * 1.3, 0.3))
		"gumbo":
			_bowl(n, Color(0.21, 0.085, 0.035))
			for i in 3:
				var a := 0.6 + i * 1.9
				_bent(n, [Vector3(cos(a) * 0.030, 0.044, sin(a) * 0.030), Vector3(cos(a + 0.3) * 0.052, 0.074, sin(a + 0.3) * 0.052), Vector3(cos(a + 0.7) * 0.060, 0.098, sin(a + 0.7) * 0.060), Vector3(cos(a + 1.0) * 0.050, 0.112, sin(a + 1.0) * 0.050)], 0.0080 - 0.0012 * i, 0.0100 - 0.0012 * i, Color(0.62, 0.17, 0.06))
			for i in 7:
				P._round(n, 0.0075, 0.0075, 0.004, Vector3(cos(i * 2.4) * 0.045, 0.0480, sin(i * 2.4) * 0.040), [Color(0.28, 0.36, 0.12), Color(0.44, 0.14, 0.07)][i % 2], Vector3(0.3 * sin(i), 0, 0.2))
			_lump(n, Vector3(0.022, 0.012, 0.020), Vector3(-0.006, 0.048, 0.004), Color(0.84, 0.81, 0.74))
		"etouffee":
			_bowl(n, Color(0.42, 0.16, 0.05))
			_lump(n, Vector3(0.032, 0.022, 0.030), Vector3(0, 0.046, 0), Color(0.86, 0.83, 0.76))
			for i in 9:
				var a := i * TAU / 9.0
				_bent(n, [Vector3(cos(a) * 0.046, 0.049, sin(a) * 0.046), Vector3(cos(a + 0.22) * 0.056, 0.055, sin(a + 0.22) * 0.056), Vector3(cos(a + 0.44) * 0.048, 0.050, sin(a + 0.44) * 0.048)], 0.0055, 0.0065, Color(0.74, 0.26, 0.10))
			_leaf(n, Vector3(0, 0.068, 0))
		"bisque":
			_bowl(n, Color(0.78, 0.42, 0.24))
			_lump(n, Vector3(0.014, 0.008, 0.012), Vector3(0.004, 0.050, 0.0), Color(0.86, 0.78, 0.68))
			_bent(n, [Vector3(-0.045, 0.0478, 0.010), Vector3(-0.020, 0.0480, -0.022), Vector3(0.014, 0.0480, 0.022), Vector3(0.044, 0.0478, -0.008)], 0.0006, 0.0022, Color(0.88, 0.76, 0.62))
			_leaf(n, Vector3(0.006, 0.056, 0.002))
		"calamari":
			_plate(n)
			P._box(n, Vector3(0.150, 0.0010, 0.130), Vector3(-0.006, 0.0190, 0), Color(0.76, 0.70, 0.56), Vector3(0, 0.3, 0))
			for i in 16:
				var a := i * 2.399
				var r := 0.056 * sqrt((i + 0.5) / 16.0)
				P._ring(n, 0.0075, 0.0150 + 0.002 * (i % 2), Vector3(cos(a) * r - 0.012, 0.027 + 0.008 * (i % 3), sin(a) * r), Color(0.72, 0.47, 0.20).darkened(0.07 * (i % 3)))
				(n.get_child(n.get_child_count() - 1) as Node3D).rotation += Vector3(0.5 * sin(i * 1.7), 0, 0.5 * cos(i * 2.3))
			P._round(n, 0.018, 0.022, 0.024, Vector3(0.070, 0.026, 0.020), CHINA)
			P._round(n, 0.0195, 0.0195, 0.002, Vector3(0.070, 0.0378, 0.020), Color(0.52, 0.09, 0.03))
			_lemon(n, Vector3(0.056, 0.024, -0.046))
		"surfturf":
			_plate(n, 0.138)
			P._turned(_part(n, Vector3(-0.040, 0.012, 0.0)), [Vector2(0.036, 0.0), Vector2(0.040, 0.008), Vector2(0.040, 0.024), Vector2(0.035, 0.030), Vector2(0.0, 0.031)], Color(0.20, 0.085, 0.045))
			for i in 4:
				P._box(n, Vector3(0.060, 0.0012, 0.0035), Vector3(-0.040, 0.0435, -0.021 + 0.014 * i), Color(0.07, 0.035, 0.025), Vector3(0, 0.6, 0))
			_lump(n, Vector3(0.011, 0.005, 0.010), Vector3(-0.038, 0.046, 0.0), Color(0.88, 0.76, 0.40))
			for i in 6:                                     # the tail, split, its shell in rings
				var z := -0.050 + 0.020 * i
				_lump(n, Vector3(0.026 - 0.0022 * i, 0.016 - 0.001 * i, 0.0135), Vector3(0.050, 0.020, z), Color(0.66, 0.13, 0.04).darkened(0.08 * (i % 2)))
				_lump(n, Vector3(0.013 - 0.001 * i, 0.012, 0.0115), Vector3(0.050, 0.030, z), Color(0.88, 0.76, 0.66))
			for i in 3:
				P._petal(n, 0.022, 0.034, 0.3, Vector3(0.050, 0.020, 0.062), Color(0.62, 0.12, 0.04), Vector3(-0.1, -0.5 + 0.5 * i, 0))
			_lemon(n, Vector3(0.004, 0.022, 0.066))
		"snapper", "catfish":
			_plate(n, 0.138)
			var fried := what == "catfish"
			for i in (3 if fried else 1):
				var at := Vector3(-0.012, 0.020, -0.034 + 0.034 * i) if fried else Vector3(-0.004, 0.022, -0.006)
				_lump(n, Vector3(0.066, 0.011, 0.018) if fried else Vector3(0.088, 0.013, 0.036), at, Color(0.66, 0.40, 0.14) if fried else Color(0.52, 0.21, 0.12), Vector3(0, 0.08 * (i - 1) if fried else 0.12, 0))
			if fried:
				for i in 4:
					_lump(n, Vector3.ONE * 0.014, Vector3(0.070 - 0.010 * (i % 2), 0.026, -0.030 + 0.024 * i), Color(0.58, 0.32, 0.11))
				P._round(n, 0.020, 0.024, 0.024, Vector3(-0.052, 0.024, 0.062), CHINA)
				_lump(n, Vector3(0.020, 0.008, 0.020), Vector3(-0.052, 0.036, 0.062), Color(0.70, 0.76, 0.58))
			else:
				for i in 20:
					P._box(n, Vector3(0.008, 0.007, 0.008), Vector3(-0.054 + 0.0058 * i, 0.037 - 0.00003 * pow(i - 9.0, 2.0), 0.014 * sin(i * 2.6)), [Color(0.64, 0.09, 0.05), Color(0.84, 0.80, 0.72), Color(0.18, 0.34, 0.08)][i % 3], Vector3(i, i * 1.4, 0))
				for i in 3:
					P._box(n, Vector3(0.110, 0.0015, 0.003), Vector3(-0.004, 0.0345, -0.026 + 0.021 * i), Color(0.13, 0.05, 0.03), Vector3(0, 0.5, 0))
			_lemon(n, Vector3(0.060, 0.022, 0.058))
		"chop":
			_plate(n, 0.138)
			_lump(n, Vector3(0.056, 0.017, 0.042), Vector3(-0.026, 0.026, -0.010), Color(0.34, 0.12, 0.045), Vector3(0, 0.4, 0))
			_lump(n, Vector3(0.046, 0.006, 0.034), Vector3(-0.026, 0.0395, -0.010), Color(0.52, 0.19, 0.05), Vector3(0, 0.4, 0))
			_bent(n, [Vector3(0.014, 0.026, -0.026), Vector3(0.050, 0.030, -0.046), Vector3(0.088, 0.036, -0.056)], 0.0060, 0.0085, Color(0.80, 0.72, 0.58))
			_lump(n, Vector3(0.036, 0.020, 0.032), Vector3(0.048, 0.022, 0.036), Color(0.82, 0.74, 0.54))
			_lump(n, Vector3(0.012, 0.004, 0.010), Vector3(0.048, 0.041, 0.036), Color(0.46, 0.25, 0.10))
			for i in 7:
				P._petal(n, 0.030, 0.036, 0.8, Vector3(-0.044 + 0.011 * i, 0.018 + 0.003 * (i % 3), 0.066), Color(0.13, 0.24, 0.08).darkened(0.08 * (i % 3)), Vector3(-0.4, i * 1.9, 0.3))
		"pappardelle":
			_bowl_wide(n)
			_noodles(n, 20, 0.066, Color(0.82, 0.68, 0.40), 0.0085, 0.0009)
			for i in 6:
				var a := i * TAU / 6.0
				_bent(n, [Vector3(cos(a) * 0.030, 0.046, sin(a) * 0.030), Vector3(cos(a + 0.45) * 0.046, 0.052, sin(a + 0.45) * 0.046), Vector3(cos(a + 0.9) * 0.034, 0.048, sin(a + 0.9) * 0.034)], 0.0062, 0.0072, Color(0.84, 0.44, 0.28))
			for i in 5:                                     # mussels, open
				var a := 0.5 + i * TAU / 5.0
				for s in 2:
					_lump(n, Vector3(0.020, 0.0045, 0.0105), Vector3(cos(a) * 0.068, 0.042 + 0.007 * s, sin(a) * 0.068), Color(0.06, 0.06, 0.09), Vector3(0.5 * s - 0.1, -a, 0))
				_lump(n, Vector3(0.011, 0.004, 0.006), Vector3(cos(a) * 0.068, 0.047, sin(a) * 0.068), Color(0.84, 0.52, 0.22), Vector3(0, -a, 0))
			_leaf(n, Vector3(0, 0.056, 0))
		"ravioli":
			_bowl_wide(n)
			P._turned(n, [Vector2(0.082, 0.0190), Vector2(0.060, 0.0210), Vector2(0.0, 0.0215)], Color(0.84, 0.58, 0.36))
			for i in 8:
				var a := i * TAU / 7.0
				var r := 0.048 if i < 7 else 0.0
				var at := Vector3(cos(a) * r, 0.027 + (0.010 if i == 7 else 0.003 * (i % 2)), sin(a) * r)
				P._box(n, Vector3(0.036, 0.0030, 0.036), at, Color(0.84, 0.66, 0.36), Vector3(0.08 * sin(i), a, 0.08 * cos(i)))
				_lump(n, Vector3(0.0125, 0.0070, 0.0125), at + Vector3(0, 0.001, 0), Color(0.82, 0.58, 0.28))
			for i in 12:
				P._round(n, 0.0014, 0.0014, 0.0008, Vector3(cos(i * 2.4) * 0.050, 0.0375 - 0.0004 * i, sin(i * 2.4) * 0.044), Color(0.50, 0.08, 0.03))
			_leaf(n, Vector3(0, 0.042, 0))
		"spaghetti":
			_bowl_wide(n)
			_noodles(n, 34, 0.060, Color(0.84, 0.66, 0.34))
			_lump(n, Vector3(0.042, 0.011, 0.040), Vector3(0, 0.043, 0), Color(0.50, 0.07, 0.025))
			for i in 3:
				_lump(n, Vector3.ONE * 0.0185, Vector3(cos(i * 2.1) * 0.022, 0.060, sin(i * 2.1) * 0.022), Color(0.27, 0.11, 0.05))
				_lump(n, Vector3(0.0150, 0.007, 0.0150), Vector3(cos(i * 2.1) * 0.022, 0.073, sin(i * 2.1) * 0.022), Color(0.54, 0.08, 0.03))
			for i in 16:
				P._box(n, Vector3(0.0045, 0.0008, 0.0016), Vector3(cos(i * 2.4) * 0.030, 0.076 - 0.0011 * i, sin(i * 2.4) * 0.030), Color(0.88, 0.82, 0.62), Vector3(0.3, i, 0.2))
			_leaf(n, Vector3(0, 0.074, 0))
	if hot:
		P._steam(n, Vector3(0, 0.15, 0), Vector2(0.16, 0.20), 0.7)
	return n


static func _part(n: Node3D, at: Vector3) -> Node3D:
	var k := Node3D.new()
	k.position = at
	n.add_child(k)
	return k


static func _bowl_wide(n: Node3D) -> void:
	P._turned(n, [Vector2(0.0, 0.005), Vector2(0.052, 0.005), Vector2(0.056, 0.0), Vector2(0.062, 0.0), Vector2(0.066, 0.008), Vector2(0.092, 0.024), Vector2(0.098, 0.034), Vector2(0.126, 0.040), Vector2(0.128, 0.043), Vector2(0.125, 0.045), Vector2(0.096, 0.038), Vector2(0.088, 0.026), Vector2(0.064, 0.013), Vector2(0.0, 0.011)], CHINA)


static func _lemon(n: Node3D, at: Vector3) -> void:
	_lump(n, Vector3(0.020, 0.010, 0.010), at, Color(0.80, 0.62, 0.08), Vector3(0, 0.7, 0.2))
	P._box(n, Vector3(0.034, 0.0120, 0.0010), at + Vector3(0.002, 0.004, 0.003), Color(0.86, 0.78, 0.42), Vector3(-0.5, 0.7, 0.2))


## what is on the fire: a black pan, and in it what will be that dish
static func pan(what: String) -> Node3D:
	var n := Node3D.new()
	var iron := Color(0.06, 0.055, 0.055)
	if what in ["gumbo", "etouffee", "bisque"]:
		P._turned(n, [Vector2(0.0, 0.0), Vector2(0.088, 0.0), Vector2(0.092, 0.004), Vector2(0.092, 0.095), Vector2(0.095, 0.098), Vector2(0.088, 0.098), Vector2(0.087, 0.006), Vector2(0.0, 0.006)], Color(0.34, 0.33, 0.32))
		P._turned(n, [Vector2(0.086, 0.072), Vector2(0.0, 0.074)], {"gumbo": Color(0.21, 0.085, 0.035), "etouffee": Color(0.42, 0.16, 0.05), "bisque": Color(0.78, 0.42, 0.24)}[what])
		P._box(n, Vector3(0.018, 0.008, 0.130), Vector3(0, 0.086, -0.150), Color(0.08, 0.07, 0.07), Vector3(-0.12, 0, 0))
	else:
		P._turned(n, [Vector2(0.0, 0.0), Vector2(0.092, 0.0), Vector2(0.118, 0.034), Vector2(0.121, 0.034), Vector2(0.096, 0.005), Vector2(0.0, 0.005)], iron)
		P._box(n, Vector3(0.022, 0.008, 0.150), Vector3(0, 0.032, -0.185), iron, Vector3(-0.14, 0, 0))
		var c: Color = {"surfturf": Color(0.30, 0.11, 0.06), "chop": Color(0.44, 0.17, 0.07), "snapper": Color(0.56, 0.24, 0.13), "catfish": Color(0.66, 0.40, 0.14), "pie": Color(0.50, 0.30, 0.12), "calamari": Color(0.70, 0.45, 0.19)}.get(what, Color(0.72, 0.48, 0.20))
		if what in ["surfturf", "chop", "snapper", "catfish"]:
			_lump(n, Vector3(0.056, 0.015, 0.038), Vector3(0, 0.016, 0), c, Vector3(0, 0.5, 0))
		else:
			for i in 14:
				_lump(n, Vector3(0.013, 0.008, 0.011), Vector3(cos(i * 2.4) * 0.066 * sqrt(i / 14.0), 0.012, sin(i * 2.4) * 0.066 * sqrt(i / 14.0)), c.lerp([Color(0.5, 0.1, 0.05), Color(0.2, 0.34, 0.09), c][i % 3], 0.5), Vector3(0, i, 0))
	P._steam(n, Vector3(0, 0.20, 0), Vector2(0.24, 0.34), 1.1)
	return n


## the flat-top: a thick steel plate on a low cast body, a drip edge, two knobs, and the gas under it
static func griddle() -> Node3D:
	var n := Node3D.new()
	P._box(n, Vector3(0.90, 0.075, 0.34), Vector3(0, 0.0375, 0), Color(0.24, 0.23, 0.22))
	P._box(n, Vector3(0.94, 0.018, 0.38), Vector3(0, 0.084, 0), Color(0.105, 0.095, 0.09))
	P._box(n, Vector3(0.94, 0.030, 0.012), Vector3(0, 0.100, 0.186), Color(0.20, 0.19, 0.18))
	for s: float in [-1.0, 1.0]:
		P._box(n, Vector3(0.012, 0.030, 0.38), Vector3(s * 0.466, 0.100, 0), Color(0.20, 0.19, 0.18))
	for i in 2:
		P._round(n, 0.020, 0.018, 0.022, Vector3(-0.22 + 0.44 * i, 0.038, -0.180), Color(0.10, 0.09, 0.09), Vector3(-PI / 2, 0, 0))
		P._box(n, Vector3(0.004, 0.026, 0.006), Vector3(-0.22 + 0.44 * i, 0.038, -0.193), Color(0.62, 0.58, 0.50))
	for i in 18:                                            # the slot over the knobs, and the gas in it
		P._glow(n, Vector3(0.016, 0.007, 0.004), Vector3(-0.38 + 0.0447 * i, 0.066, -0.1715), Color(0.20, 0.42, 1.0))
	for i in 7:                                             # eleven years of other people's suppers
		_lump(n, Vector3(0.030 + 0.012 * (i % 3), 0.0006, 0.020), Vector3(-0.36 + 0.12 * i, 0.0935, 0.08 * sin(i * 2.7)), Color(0.07, 0.05, 0.035))
	return n


static func candle() -> Node3D:
	var n := Node3D.new()
	P._turned(n, [Vector2(0.0, 0.003), Vector2(0.026, 0.003), Vector2(0.028, 0.0), Vector2(0.032, 0.0), Vector2(0.060, 0.010), Vector2(0.062, 0.013), Vector2(0.058, 0.013), Vector2(0.032, 0.006), Vector2(0.0, 0.006)], CHINA)
	P._turned(n, [Vector2(0.024, 0.006), Vector2(0.019, 0.010), Vector2(0.0125, 0.013), Vector2(0.0115, 0.098), Vector2(0.0090, 0.100), Vector2(0.0, 0.0965)], Color(0.86, 0.80, 0.66))
	for i in 4:                                             # where it has run
		_lump(n, Vector3(0.0028, 0.014 + 0.007 * (i % 3), 0.0028), Vector3(cos(i * 1.7) * 0.0120, 0.082 - 0.012 * (i % 3), sin(i * 1.7) * 0.0120), Color(0.88, 0.83, 0.70))
	P._round(n, 0.0009, 0.0009, 0.010, Vector3(0, 0.1015, 0), Color(0.05, 0.04, 0.04))
	return n


## a bill: a narrow strip that wants to curl up again
static func slip(rows: int) -> Node3D:
	var n := Node3D.new()
	var long := 0.070 + 0.010 * rows
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 12:
		for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
			var v := (i + c.y) / 12.0
			st.add_vertex(Vector3((c.x - 0.5) * 0.058, 0.0006 + 0.022 * pow(maxf(0.0, v - 0.55) / 0.45, 2.0) + 0.010 * pow(maxf(0.0, 0.25 - v) / 0.25, 2.0), (v - 0.5) * long))
	st.generate_normals()
	P._piece(n, st.commit(), Vector3.ZERO, Color(0.86, 0.84, 0.78), Vector3.ZERO)
	((n.get_child(0) as MeshInstance3D).material_override as StandardMaterial3D).cull_mode = BaseMaterial3D.CULL_DISABLED
	for i in rows + 1:
		var z := -long * 0.20 + 0.0085 * i
		P._box(n, Vector3(0.026 + 0.006 * ((i * 2) % 3), 0.0003, 0.0022), Vector3(-0.008, 0.0012, z), Color(0.20, 0.17, 0.30))
		P._box(n, Vector3(0.009, 0.0003, 0.0022), Vector3(0.021, 0.0012, z), Color(0.20, 0.17, 0.30))
	return n


## the breaker box: a grey door that stands open, two rows of switches, and the big one at the top, down or up
static func breaker() -> Node3D:
	var n := Node3D.new()
	var grey := Color(0.30, 0.32, 0.31)
	P._box(n, Vector3(0.05, 0.56, 0.36), Vector3(0.0, 0, 0), grey.darkened(0.25))
	P._box(n, Vector3(0.012, 0.52, 0.32), Vector3(-0.026, 0, 0), Color(0.17, 0.18, 0.18))
	for i in 12:
		var at := Vector3(-0.036, 0.085 - 0.048 * (i / 2), -0.055 + 0.110 * (i % 2))
		P._box(n, Vector3(0.014, 0.034, 0.078), at, Color(0.08, 0.08, 0.085))
		P._box(n, Vector3(0.012, 0.014, 0.022), at + Vector3(-0.010, 0, -0.018 if i % 2 == 0 else 0.018), Color(0.34, 0.33, 0.30))
		P._box(n, Vector3(0.001, 0.010, 0.030), at + Vector3(-0.0075, 0.0, 0.030 if i % 2 == 0 else -0.030), Color(0.74, 0.70, 0.58))
	P._box(n, Vector3(0.018, 0.075, 0.110), Vector3(-0.038, 0.185, 0), Color(0.07, 0.07, 0.075))
	var big := Node3D.new()
	big.name = "switch"
	big.position = Vector3(-0.048, 0.185, 0)
	n.add_child(big)
	P._box(big, Vector3(0.060, 0.018, 0.030), Vector3(-0.026, 0, 0), Color(0.46, 0.09, 0.06))
	var door := Node3D.new()
	door.name = "door"
	door.position = Vector3(-0.030, 0, 0.182)
	n.add_child(door)
	P._box(door, Vector3(0.010, 0.56, 0.36), Vector3(0, 0, -0.18), grey)
	P._box(door, Vector3(0.012, 0.050, 0.014), Vector3(-0.006, 0, -0.335), Color(0.48, 0.47, 0.44))
	P._box(door, Vector3(0.002, 0.050, 0.120), Vector3(-0.006, 0.14, -0.18), Color(0.66, 0.60, 0.20))
	return n
