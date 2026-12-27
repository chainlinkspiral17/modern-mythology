extends RefCounted
## Fingers — five fingers for a hand that was made with one mitten (draft 1, 2026-12-25).
##
## The heroes' hands are sculpted with every finger apart, but their skeleton
## had two bones for all four and one for the thumb: whatever a hand did, it did
## as a claw. Andy: "Usual issues with hands and holding and such." Here each hand
## gets three joints to a finger when the figure is loaded, and the skin of the
## hand is dealt out to them. The models on the disk stay as they are.
##
##   Fingers.fit(skeleton, "john_frank")     before anybody reads the skeleton's bones
##   Fingers.shape("pat")                     a hand's shape by name (resources/figures/hands.json)
##   Fingers.mix(a, b, k)                     between two shapes
##   Fingers.bend(skeleton, "r", shape)       {bone: how it is turned from rest, in the figure's space}
##
## A shape: index, middle, ring, pinky: [knuckle, middle, end, spread] in degrees,
## 0 is a straight finger in the plane of the palm; spread is toward the thumb.
## thumb: three directions, x to the thumb's side, y along the fingers, z out of
## the palm. The same shape is the same hand on everybody.

const FILE := "res://resources/figures/hands.json"
const LONG := ["index", "middle", "ring", "pinky"]
const ALL := ["index", "middle", "ring", "pinky", "thumb"]

static var _book: Dictionary = {}


static func _open() -> Dictionary:
	if _book.is_empty():
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE)) if FileAccess.file_exists(FILE) else null
		_book = j if j is Dictionary else {"hands": {}, "poses": {}}
	return _book


static func shape(p: Variant) -> Dictionary:
	if p is Dictionary:
		if (p as Dictionary).has("like"):               # {"like": "pat", "index": [...]}: that shape, but for this finger
			var out := shape(p["like"]).duplicate()
			out.merge(p, true)
			return out
		return p
	return _open()["poses"].get(String(p), _open()["poses"].get("easy", {}))


## the shape with its thumb going from letter to letter: `ways` are the two ends of the keys, three directions each, with a fourth number a row that says how far the tip dips when it strikes
static func tapping(p: Variant, ways: Array, t: float) -> Dictionary:
	var out := shape(p).duplicate()
	var n := floorf(t)
	var f := t - n
	var from := fposmod(sin(n * 12.9898) * 43758.5, 1.0)
	var to := fposmod(sin((n + 1.0) * 12.9898) * 43758.5, 1.0)
	var k := lerpf(from, to, smoothstep(0.0, 0.62, f))
	var dip := smoothstep(0.62, 0.80, f) * (1.0 - smoothstep(0.84, 1.0, f))
	var th := []
	for i in 3:
		var a: Array = ways[0][i]
		var b: Array = ways[1][i]
		th.append([lerpf(a[0], b[0], k), lerpf(a[1], b[1], k), lerpf(a[2], b[2], k) - dip * (0.0 if i == 0 else 0.10 * i)])
	out["thumb"] = th
	return out


static func mix(a: Dictionary, b: Dictionary, k: float) -> Dictionary:
	var out := {}
	for f: String in LONG:
		var row := []
		for i in 4:
			row.append(lerpf(float(a[f][i]), float(b[f][i]), k))
		out[f] = row
	var th := []
	for i in 3:
		var u := Vector3(a["thumb"][i][0], a["thumb"][i][1], a["thumb"][i][2]).normalized()
		var v := Vector3(b["thumb"][i][0], b["thumb"][i][1], b["thumb"][i][2]).normalized()
		var w := u.lerp(v, k).normalized()
		th.append([w.x, w.y, w.z])
	out["thumb"] = th
	return out


# the hand's own space at rest: across (to the thumb), along, out of the palm; `m` is -1 where that is a mirror
static func _space(sk: Skeleton3D, s: String) -> Dictionary:
	var h := sk.get_bone_global_rest(sk.find_bone("hand_" + s)).origin
	var y := (sk.get_bone_global_rest(sk.find_bone("fing2_" + s)).origin - h).normalized()
	var x_ := 1.0 if s == "l" else -1.0
	var z := Vector3(-x_, 0, -0.1)
	z = (z - y * z.dot(y)).normalized()
	var x := y.cross(z) * (-1.0 if s == "l" else 1.0)
	return {"o": h, "x": x, "y": y, "z": z}


static func fit(sk: Skeleton3D, who: String) -> bool:
	var book: Dictionary = _open()["hands"]
	if sk == null or sk.find_bone("fi_index1_r") >= 0 or sk.find_bone("fi_index1_l") >= 0:
		return sk != null
	var sides: Array = []
	for s: String in ["l", "r"]:
		if book.has(who + "." + s) and sk.find_bone("hand_" + s) >= 0:
			sides.append(s)
	if sides.is_empty():
		return false
	_part(sk, who)
	var joints := {}
	for s: String in sides:
		var g := _space(sk, s)
		var hand_ := sk.find_bone("hand_" + s)
		var rows := {}
		for f: String in ALL:
			var up := hand_
			var pts := []
			for p: Array in book[who + "." + s][f]:
				pts.append((g["o"] as Vector3) + (g["x"] as Vector3) * float(p[0]) + (g["y"] as Vector3) * float(p[1]) + (g["z"] as Vector3) * float(p[2]))
			for i in 3:
				var b := sk.add_bone("fi_%s%d_%s" % [f, i + 1, s])
				sk.set_bone_parent(b, up)
				var here := Transform3D(Basis.IDENTITY, pts[i])
				sk.set_bone_rest(b, sk.get_bone_global_rest(up).affine_inverse() * here)
				sk.reset_bone_pose(b)
				up = b
			rows[f] = pts
			sk.set_meta("fi_tip_%s_%s" % [f, s], pts[3])
		joints[s] = rows
	for n: Node in sk.find_children("*", "MeshInstance3D", true, false):
		_deal(n as MeshInstance3D, sk, sides, joints)
	return true


## Some coats were made in one piece with the arm in front of them, and went wherever the hand went:
## NAME.skin.json says which of that skin is arm and which is cloth (tools/figure/coat_from_arm.py).
## It can also move a few spots of the cloth, where a fold was made too sharp (tools/figure/smooth_sleeves.py)
static func _part(sk: Skeleton3D, who: String) -> void:
	var file := "res://resources/figures/%s.skin.json" % who
	if not FileAccess.file_exists(file):
		return
	var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(file))
	if not j is Dictionary:
		return
	var n := int(j.get("count", 0))
	var raw := _column(j, "skin", "size")
	var ns := int(j.get("shape_count", 0))
	var raws := _column(j, "shape", "shape_size")
	if raw.size() != n * 15 or raws.size() != ns * 18:
		push_warning("Fingers: %s could not be read" % file)
		return
	if sk.find_bone("nk1") >= 0:           # tools/figure/solid_body.py has parted arm and coat in the figure itself
		n = 0
		if ns == 0:
			return
	var cell := _cells(raw, n)
	var cells := _cells(raws, ns)
	var low := float(j.get("cut_below", -9.0))
	for m: Node in sk.find_children("*", "MeshInstance3D", true, false):
		var mi := m as MeshInstance3D
		if mi.skin == null or not mi.mesh is ArrayMesh or mi.mesh.get_blend_shape_count() > 0:
			continue
		var bind := {}
		for i in mi.skin.get_bind_count():
			var nm := String(mi.skin.get_bind_name(i))
			bind[nm if nm != "" else sk.get_bone_name(mi.skin.get_bind_bone(i))] = i
		var to := PackedInt32Array()
		for nm: String in j.get("bones", []):
			to.append(bind.get(nm, 0))
		var rows: Array = mi.mesh.get("_surfaces")
		var hit := 0
		for si in rows.size():
			var row: Dictionary = rows[si]
			var a := mi.mesh.surface_get_arrays(si)
			var at: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
			if (a[Mesh.ARRAY_BONES] as PackedInt32Array).size() != at.size() * 4:
				continue
			var skin: PackedByteArray = row["skin_data"]
			var body: PackedByteArray = row["vertex_data"]
			var plain := (int(row["format"]) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES) == 0 and int(row["format"]) & Mesh.ARRAY_FORMAT_NORMAL != 0
			var turn := 8 if int(row["format"]) & Mesh.ARRAY_FORMAT_TANGENT else 4
			var kind := PackedByteArray()          # 0 nobody asked, 1 cloth, 2 arm
			kind.resize(at.size())
			for v in at.size():
				var p := at[v]
				if p.y > 1.35 or p.y < 0.55:
					continue
				if ns > 0 and plain:
					var u := _find(cells, p)
					if u >= 0:
						hit += 1
						for c in 3:
							body.encode_float(v * 12 + c * 4, raws.decode_s16((ns * (3 + c) + u) * 2) * 5e-5)
						var o := Vector3(raws.decode_s16((ns * 6 + u) * 2), raws.decode_s16((ns * 7 + u) * 2), raws.decode_s16((ns * 8 + u) * 2)).normalized().octahedron_encode()
						body.encode_u16(at.size() * 12 + v * turn, clampi(roundi(o.x * 65535.0), 0, 65535))
						body.encode_u16(at.size() * 12 + v * turn + 2, clampi(roundi(o.y * 65535.0), 0, 65535))
				var i := _find(cell, p) if n > 0 else -1
				if i < 0:
					continue
				hit += 1
				kind[v] = 1 + raw[n * 14 + i]
				for c in 4:
					skin.encode_u16(v * 16 + c * 2, to[raw[n * (6 + c) + i]])
					skin.encode_u16(v * 16 + 8 + c * 2, raw[n * (10 + c) + i] * 257)
			if hit == 0:
				continue
			row["skin_data"] = skin
			row["vertex_data"] = body
			row["index_data"] = _apart(row["index_data"], at, kind, low)
			var lods: Array = row.get("lods", [])
			for l in range(1, lods.size(), 2):
				lods[l] = _apart(lods[l], at, kind, low)
			row["lods"] = lods
			rows[si] = row
		if hit == 0:
			continue
		var over := []
		for si in rows.size():
			over.append(mi.get_surface_override_material(si))
		var mesh := ArrayMesh.new()
		mesh.set("_surfaces", rows)
		mi.mesh = mesh
		for si in over.size():
			mi.set_surface_override_material(si, over[si])


static func _column(j: Dictionary, k: String, size: String) -> PackedByteArray:
	return Marshalls.base64_to_raw(j[k]).decompress(int(j[size]), FileAccess.COMPRESSION_DEFLATE) if j.has(k) else PackedByteArray()


# a place, to a fifth of a millimetre -> its row
static func _cells(raw: PackedByteArray, n: int) -> Dictionary:
	var out := {}
	for i in n:
		var key := Vector3i(roundi(raw.decode_s16(i * 2) / 4.0), roundi(raw.decode_s16((n + i) * 2) / 4.0), roundi(raw.decode_s16((n * 2 + i) * 2) / 4.0))
		if not out.has(key):
			out[key] = i
	return out


static func _find(cell: Dictionary, p: Vector3) -> int:
	var q := p * 5000.0
	var key := Vector3i(q.round())
	var i: int = cell.get(key, -1)
	if i < 0:                                      # on the edge between two cells
		var near := Vector3i((q + (q - Vector3(key)).sign()).round())
		for k in range(1, 8):
			i = cell.get(Vector3i(near.x if k & 1 else key.x, near.y if k & 2 else key.y, near.z if k & 4 else key.z), -1)
			if i >= 0:
				break
	return i


# the few triangles that tie the arm to the cloth, folded away
static func _apart(ix: PackedByteArray, at: PackedVector3Array, kind: PackedByteArray, low: float) -> PackedByteArray:
	var wide := 4 if at.size() > 65536 else 2
	var c := PackedInt32Array()
	c.resize(3)
	for t in range(0, ix.size(), wide * 3):
		var have := 0
		var top := 0.0
		for e in 3:
			c[e] = ix.decode_u32(t + e * 4) if wide == 4 else ix.decode_u16(t + e * 2)
			have |= kind[c[e]]
			top = maxf(top, at[c[e]].y)
		if have == 3 and top < low:
			for e in range(1, 3):
				if wide == 4: ix.encode_u32(t + e * 4, c[0])
				else: ix.encode_u16(t + e * 2, c[0])
	return ix


## the skin of the hand, given to the fingers
static func _deal(mi: MeshInstance3D, sk: Skeleton3D, sides: Array, joints: Dictionary) -> void:
	if mi.skin == null or not mi.mesh is ArrayMesh:
		return
	var skin := mi.skin.duplicate() as Skin
	var bind := {}                                 # bone name -> its number in the skin
	for i in skin.get_bind_count():
		var nm := String(skin.get_bind_name(i))
		bind[nm if nm != "" else sk.get_bone_name(skin.get_bind_bone(i))] = i
	if not bind.has("hand_l") and not bind.has("hand_r"):
		return
	var base: Transform3D = skin.get_bind_pose(bind.get("hand_r", bind.get("hand_l")))      # mesh space to the figure's
	base = sk.get_bone_global_rest(sk.find_bone("hand_r" if bind.has("hand_r") else "hand_l")) * base
	var mesh: ArrayMesh = null
	for si in mi.mesh.get_surface_count():
		var a := mi.mesh.surface_get_arrays(si)
		var at: PackedVector3Array = a[Mesh.ARRAY_VERTEX]
		var bo: PackedInt32Array = a[Mesh.ARRAY_BONES]
		var we: PackedFloat32Array = a[Mesh.ARRAY_WEIGHTS]
		var ix: PackedInt32Array = a[Mesh.ARRAY_INDEX]
		if bo.is_empty():
			continue
		var per := bo.size() / at.size()
		var raw := PackedByteArray()
		for s: String in sides:
			if not bind.has("hand_" + s):
				continue
			var old := [bind["hand_" + s], bind.get("fing1_" + s, -1), bind.get("fing2_" + s, -1), bind.get("thumb_" + s, -1)]
			var lots := {}                         # vertex -> how much of it is this hand's
			for v in at.size():
				var sum := 0.0
				for j in per:
					if old.has(bo[v * per + j]):
						sum += we[v * per + j]
				if sum > 0.02:
					lots[v] = sum
			if lots.is_empty():
				continue
			for f: String in ALL:
				for i in 3:
					var nm := "fi_%s%d_%s" % [f, i + 1, s]
					if not bind.has(nm):
						var b := sk.find_bone(nm)
						bind[nm] = skin.get_bind_count()
						skin.add_named_bind(nm, sk.get_bone_global_rest(b).affine_inverse() * base)
			if raw.is_empty():
				raw.resize(at.size() * per * 4)
				for i in bo.size():                    # four numbers, then their four shares, vertex by vertex
					var o := (i / per) * per * 4 + (i % per) * 2
					raw.encode_u16(o, bo[i])
					raw.encode_u16(o + per * 2, clampi(roundi(we[i] * 65535.0), 0, 65535))
			var share := _shares(at, ix, lots, joints[s], base)
			for v: int in share:
				var have := {}
				for j in per:
					if we[v * per + j] > 0.0 and not old.has(bo[v * per + j]):
						have[bo[v * per + j]] = we[v * per + j]
				var row: PackedFloat32Array = share[v]
				for k in 16:
					if row[k] > 0.002:
						var b_: int = bind["hand_" + s] if k == 0 else bind["fi_%s%d_%s" % [ALL[(k - 1) / 3], (k - 1) % 3 + 1, s]]
						have[b_] = float(have.get(b_, 0.0)) + row[k] * float(lots[v])
				var ids := have.keys()
				ids.sort_custom(func(p: int, q: int) -> bool: return have[p] > have[q])
				ids = ids.slice(0, per)
				var all := 0.0
				for b2: int in ids:
					all += have[b2]
				for j in per:
					var o := v * per * 4 + j * 2
					raw.encode_u16(o, ids[j] if j < ids.size() else 0)
					raw.encode_u16(o + per * 2, clampi(roundi(have[ids[j]] / all * 65535.0), 0, 65535) if j < ids.size() else 0)
		if raw.is_empty():
			continue
		if mesh == null:
			mesh = mi.mesh.duplicate() as ArrayMesh       # other pictures of the same person keep theirs
		RenderingServer.mesh_surface_update_skin_region(mesh.get_rid(), si, 0, raw)
	if mesh != null:
		var over := []
		for si in mi.mesh.get_surface_count():
			over.append(mi.get_surface_override_material(si))
		mi.mesh = mesh
		for si in over.size():
			mi.set_surface_override_material(si, over[si])
		mi.skin = skin


static func _near(p: Vector3, pts: Array) -> float:
	var d := 9.0
	for i in 3:
		d = minf(d, p.distance_to(Geometry3D.get_closest_point_to_segment(p, pts[i], pts[i + 1])))
	return d


## whose a spot of the hand is: [the hand, index 1..3, middle 1..3, …, thumb 1..3], together 1
static func _shares(at: PackedVector3Array, ix: PackedInt32Array, lots: Dictionary, J: Dictionary, base: Transform3D) -> Dictionary:
	var place := {}
	var weld := {}                                 # places that are one, though the skin has a seam there
	var one := {}
	for v: int in lots:
		var p := base * at[v]
		place[v] = p
		var key := Vector3i((p / 0.0003).round())
		if not weld.has(key):
			weld[key] = v
		one[v] = weld[key]
	var next := {}
	for t in range(0, ix.size(), 3):
		if lots.has(ix[t]) and lots.has(ix[t + 1]) and lots.has(ix[t + 2]):
			var c := [one[ix[t]], one[ix[t + 1]], one[ix[t + 2]]]
			for e in 3:
				var u: int = c[e]
				var w: int = c[(e + 1) % 3]
				if u != w:
					if not next.has(u): next[u] = []
					if not next.has(w): next[w] = []
					next[u].append(w)
					next[w].append(u)
	# two fingers that touch are still two: a spot belongs to the tip that is nearest along the skin
	var best := {}
	var whose := {}
	var heap := []                                 # few enough spots for buckets of a millimetre
	heap.resize(400)
	for i in heap.size():
		heap[i] = []
	for f in ALL.size():
		var pts: Array = J[ALL[f]]
		var tip: Vector3 = (pts[3] as Vector3) + ((pts[3] as Vector3) - (pts[2] as Vector3)).normalized() * 0.006
		var near := -1
		var d := 9.0
		for v: int in next:
			var q := (place[v] as Vector3).distance_to(tip)
			if q < d:
				d = q
				near = v
		if near < 0:
			continue
		var head := 0.150 - ((pts[0] as Vector3).distance_to(pts[1]) + (pts[1] as Vector3).distance_to(pts[2]) + (pts[2] as Vector3).distance_to(pts[3]))      # a long finger starts sooner, so that they meet at the knuckles
		best[near] = head
		whose[near] = f
		heap[int(head * 1000.0)].append(near)
	for b in heap.size():
		var row: Array = heap[b]
		while not row.is_empty():
			var v: int = row.pop_back()
			var d0: float = best[v]
			if int(d0 * 1000.0) < b:
				continue
			for w: int in next[v]:
				var d1 := d0 + (place[v] as Vector3).distance_to(place[w])
				if d1 < float(best.get(w, 9.0)) - 1e-6 and d1 < 0.399:
					best[w] = d1
					whose[w] = whose[v]
					(heap[int(d1 * 1000.0)] as Array).append(w)
	var along := []
	var out_ := {}
	for f in ALL.size():
		var p: Array = J[ALL[f]]
		var a := ((p[1] as Vector3) - (p[0] as Vector3)).normalized()
		var b := ((p[2] as Vector3) - (p[1] as Vector3)).normalized()
		var c := ((p[3] as Vector3) - (p[2] as Vector3)).normalized()
		along.append([a, (a + b).normalized(), (b + c).normalized()])
	var palm: Vector3 = J["palm"] if J.has("palm") else Vector3.ZERO
	if palm == Vector3.ZERO:                       # out of the palm: across the knuckles, by the way the fingers go
		var ac: Vector3 = (J["index"][0] as Vector3) - (J["pinky"][0] as Vector3)
		palm = ac.cross(((J["middle"][1] as Vector3) - (J["middle"][0] as Vector3))).normalized()
		if palm.dot((J["thumb"][3] as Vector3) - (J["middle"][0] as Vector3)) < 0.0:
			palm = -palm
	for v: int in lots:
		var q: Vector3 = place[v]
		var d := PackedFloat32Array()
		var least := 99.0
		var past := -1.0
		for f in 5:
			d.append(_near(q, J[ALL[f]]) / (0.0115 if f == 4 else 0.0088))
			least = minf(least, d[f])
			if f < 4:
				past = maxf(past, (q - (J[ALL[f]][0] as Vector3)).dot(along[f][0]))
		var sum := 0.0
		var soft := PackedFloat32Array()
		for f in 5:
			soft.append(exp(-(d[f] * d[f] - least * least) / 0.16))
			sum += soft[f]
		var row := PackedFloat32Array()
		row.resize(16)
		var mine: int = whose.get(one[v], -1)
		for f in 5:
			var p0: Vector3 = J[ALL[f]][0]
			var up := (q - p0).dot(along[f][0])
			var t := smoothstep(0.004, 0.02, up) if f == 4 else smoothstep(0.012, 0.024, past)
			var hard := 0.0 if mine != f else (1.0 - smoothstep(1.5, 2.7, d[f]) if f == 4 else 1.0)
			var reach := 1.0 - smoothstep(1.35, 3.1, d[f]) if f == 4 else 1.0 - smoothstep(1.7, 2.6, d[f])
			var into := smoothstep(-0.006, 0.016, up) if f == 4 else smoothstep(-0.007, 0.009, up - 0.32 * maxf(0.0, (q - p0).dot(palm)))
			into *= lerpf(soft[f] / sum * reach, hard, t)
			var a1 := smoothstep(-0.0055, 0.0055, (q - (J[ALL[f]][1] as Vector3)).dot(along[f][1]))
			var a2 := smoothstep(-0.0045, 0.0045, (q - (J[ALL[f]][2] as Vector3)).dot(along[f][2]))
			row[1 + f * 3] = into * (1.0 - a1)
			row[2 + f * 3] = into * a1 * (1.0 - a2)
			row[3 + f * 3] = into * a1 * a2
		var rest := 1.0
		for k in range(1, 16):
			rest -= row[k]
		row[0] = maxf(0.0, rest)
		out_[v] = row
	return out_


static func _axes(x: Vector3, y: Vector3) -> Basis:
	return Basis(x, y, x.cross(y))


static func _between(a: Vector3, b: Vector3) -> Basis:
	var q := Quaternion(a.normalized(), b.normalized())
	return Basis(q)


## how each joint is turned from rest for this shape, in the figure's own space with the hand at rest
static func bend(sk: Skeleton3D, s: String, sh: Dictionary) -> Dictionary:
	var out := {}
	var g := _space(sk, s)
	var x: Vector3 = g["x"]
	var y: Vector3 = g["y"]
	var z: Vector3 = g["z"]
	var J := {}
	for f: String in ALL:
		var pts := []
		for i in 3:
			pts.append(sk.get_bone_global_rest(sk.find_bone("fi_%s%d_%s" % [f, i + 1, s])).origin)
		J[f] = pts
	for f: String in LONG:
		var a: Array = sh[f]
		var tip := tip_of(sk, s, f)
		var y0: Vector3 = tip - (J[f][0] as Vector3)
		y0 = (y0 - z * y0.dot(z)).normalized()
		var x0 := y0.cross(z)
		var b := deg_to_rad(float(a[3]))
		var y1 := x * sin(b) + y * cos(b)
		var x1 := y1.cross(z)
		var sum := 0.0
		for k in 3:
			var from: Vector3 = J[f][k]
			var to: Vector3 = J[f][k + 1] if k < 2 else tip
			var r := (to - from).normalized()
			var xr := (x0 - r * x0.dot(r)).normalized()
			sum += deg_to_rad(float(a[k]))
			var d := y1 * cos(sum) + z * sin(sum)
			out["fi_%s%d_%s" % [f, k + 1, s]] = _axes(x1, d) * _axes(xr, r).transposed()
	var turned := Basis.IDENTITY
	var th_tip := tip_of(sk, s, "thumb")
	for k in 3:
		var from: Vector3 = J["thumb"][k]
		var to: Vector3 = J["thumb"][k + 1] if k < 2 else th_tip
		var w: Array = sh["thumb"][k]
		var d := (x * float(w[0]) + y * float(w[1]) + z * float(w[2])).normalized()
		turned = _between(turned * (to - from).normalized(), d) * turned
		out["fi_thumb%d_%s" % [k + 1, s]] = turned
	return out


static func tip_of(sk: Skeleton3D, s: String, f: String) -> Vector3:
	return sk.get_meta("fi_tip_%s_%s" % [f, s], Vector3.ZERO)


## where a thing lies in a hand, in the hand's own space (BodyPlay.grip), as tried on the skin; a left hand is the mirror of a right one
static func hold(thing: String, s: String) -> Dictionary:
	var h: Dictionary = _open().get("holds", {}).get(thing, {})
	if h.is_empty():
		return {}
	var m := -1.0 if s == "l" else 1.0
	var ax: Array = h["axes"]
	var b := Basis(Vector3(ax[0][0] * m, ax[0][1], ax[0][2]) * m, Vector3(ax[1][0] * m, ax[1][1], ax[1][2]), Vector3(ax[2][0] * m, ax[2][1], ax[2][2]))
	return {"pose": h["pose"], "at": Transform3D(b.orthonormalized(), Vector3(float(h["pos"][0]) * m, h["pos"][1], h["pos"][2]))}


## from the head's joint to between the lips, as the model was made
static func lips(who: String) -> Vector3:
	var at: Array = _open().get("lips", {}).get(who.trim_suffix("_live"), [0.0, 0.02, 0.095])
	return Vector3(at[0], at[1], at[2])


## where a spot of a held thing is, in the hand's own space
static func point(thing: String, s: String, at: Vector3) -> Vector3:
	var h := hold(thing, s)
	return Vector3.ZERO if h.is_empty() else (h["at"] as Transform3D) * at
