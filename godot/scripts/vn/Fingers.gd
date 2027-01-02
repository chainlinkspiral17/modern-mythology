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
const REAL := "res://resources/figures/real_hands.json"
const LONG := ["index", "middle", "ring", "pinky"]
const ALL := ["index", "middle", "ring", "pinky", "thumb"]

static var _book: Dictionary = {}


static func _open() -> Dictionary:
	if _book.is_empty():
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(FILE)) if FileAccess.file_exists(FILE) else null
		_book = j if j is Dictionary else {"hands": {}, "poses": {}}
		var r: Variant = JSON.parse_string(FileAccess.get_file_as_string(REAL)) if FileAccess.file_exists(REAL) else null
		_book["real"] = (r as Dictionary)["poses"] if r is Dictionary else {}
		_book["real_holds"] = (r as Dictionary)["holds"] if r is Dictionary else {}
	return _book


static func shape(p: Variant) -> Dictionary:
	var out_ := _shape_old(p)
	if not out_.has("real"):
		out_ = out_.duplicate()
		out_["real"] = _shape_real(p, out_)
	return out_


## a shape between two that are known by name
static func mix_real(a: String, b: String, k: float) -> Dictionary:
	return mix(shape(a), shape(b), k)


static func _shape_old(p: Variant) -> Dictionary:
	if p is String and not (_open()["poses"] as Dictionary).has(p) and (_open()["real"] as Dictionary).has(p):      # a shape only the real hands know: near enough for the others
		var r: Dictionary = _open()["real"][p]
		var near := (_open()["poses"]["easy"] as Dictionary).duplicate()
		for f: String in LONG:
			near[f] = r[f]
		return near
	if p is Dictionary:
		if (p as Dictionary).has("like"):               # {"like": "pat", "index": [...]}: that shape, but for this finger
			var out := _shape_old(p["like"]).duplicate()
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
	if out.has("real"):
		var r: Dictionary = (out["real"] as Dictionary).duplicate()
		r["thumb"] = _thumb_from(th)
		out["real"] = r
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
	if a.has("real") and b.has("real"):
		var ra: Dictionary = a["real"]
		var rb: Dictionary = b["real"]
		var r := {"cup": lerpf(float(ra.get("cup", 0.0)), float(rb.get("cup", 0.0)), k)}
		for f: String in ALL:
			var row := []
			for i in (ra[f] as Array).size():
				row.append(lerpf(float(ra[f][i]), float(rb[f][i]), k))
			r[f] = row
		out["real"] = r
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
		if sk != null and real(sk):                # hands that came with fingers: only where they end is not known yet
			for f: String in ALL:
				for s: String in ["l", "r"]:
					var b := sk.find_bone("fi_%s4_%s" % [f, s])
					if b >= 0:
						sk.set_meta("fi_tip_%s_%s" % [f, s], sk.get_bone_global_rest(b).origin)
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
	if real(sk):
		return _bend_real(sk, s, sh["real"] if sh.has("real") else _shape_real(sh, sh))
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


# ── the real hands (2027-01-01) ──
# Andy: "starting nailing basic hand and arm movement. get this right. it's never been fixed and never looked right."
# The sculpted hands were mittens with lines on them, and no dealing out of their skin could part what was never apart. So
# tools/figure/real_hands.py cuts them away at the cuff and puts on one pair that was modelled as a hand, with its own joints,
# the same for everybody but for size, build and skin. What a shape says is therefore the same hand on everybody, and a grip
# that was fitted once (tools/figure/grips.py) fits all of them.
#   finger: [knuckle, middle, end, spread], degrees from straight, as ever
#   thumb:  [out of the palm, across it, turned about itself, its middle joint, its end], degrees from where it was modelled
#   cup:    how far the ring and little finger's side of the palm folds in
# Between two bones that meet there is a third (kn_…) that turns half as far, so a bent knuckle stays round.

const ROLL := {"index": -5.0, "middle": 0.0, "ring": 7.0, "pinky": 15.0}      # how each finger's own palm side is turned about its length
const CUP := {"me_ring": 0.45, "me_pinky": 1.0}

static func real(sk: Skeleton3D) -> bool:
	return sk.find_bone("kn_index1_r") >= 0 or sk.find_bone("kn_index1_l") >= 0


static func _shape_real(p: Variant, old: Dictionary) -> Dictionary:
	var book: Dictionary = _open().get("real", {})
	var out := {}
	if p is String and book.has(p):
		out = (book[p] as Dictionary).duplicate()
	elif p is Dictionary and (p as Dictionary).has("like") and book.has(String(p["like"])):
		out = (book[String(p["like"])] as Dictionary).duplicate()
		for f: String in LONG:
			if (p as Dictionary).has(f):
				out[f] = p[f]
		if (p as Dictionary).has("thumb"):
			out["thumb"] = _thumb_from(p["thumb"])
	else:
		for f: String in LONG:
			out[f] = old[f]
		out["thumb"] = _thumb_from(old["thumb"])
	if not out.has("cup"):
		out["cup"] = clampf((float(out["pinky"][0]) - 20.0) * 0.16, 0.0, 12.0)
	return out


## a thumb told by the way its bones point, as the old shapes have it, in the real thumb's own turns
static func _thumb_from(w: Array) -> Array:
	if w.size() == 5:
		return w
	var a := Vector3(w[0][0], w[0][1], w[0][2]).normalized()
	var b := Vector3(w[1][0], w[1][1], w[1][2]).normalized()
	var c := Vector3(w[2][0], w[2][1], w[2][2]).normalized()
	var r0 := Vector3(0.66, 0.40, 0.63).normalized()                  # where its first bone points as it was modelled
	var out := rad_to_deg(asin(clampf(a.z, -1.0, 1.0)) - asin(r0.z))
	var over := rad_to_deg(atan2(a.y, a.x) - atan2(r0.y, r0.x))
	return [clampf(out, -35.0, 40.0), clampf(over, -25.0, 60.0), clampf(over * 0.8 + 8.0, 0.0, 50.0), clampf(rad_to_deg(a.angle_to(b)) - 12.0, -5.0, 55.0), clampf(rad_to_deg(b.angle_to(c)) - 6.0, -10.0, 70.0)]


## the same shape before it closes: what a hand looks like on its way to a thing
static func opened(sh: Dictionary, much := 1.0) -> Dictionary:
	var r: Dictionary = (sh["real"] as Dictionary).duplicate()
	for f: String in LONG:
		var a: Array = r[f]
		r[f] = [lerpf(a[0], minf(float(a[0]) - 14.0, float(a[0]) * 0.55), much), lerpf(a[1], float(a[1]) * 0.42 + 4.0, much), lerpf(a[2], float(a[2]) * 0.42 + 2.0, much), a[3]]
	var t: Array = r["thumb"]
	r["thumb"] = [lerpf(t[0], float(t[0]) + 6.0, much), lerpf(t[1], float(t[1]) - 16.0, much), lerpf(t[2], float(t[2]) * 0.6, much), lerpf(t[3], float(t[3]) * 0.3, much), lerpf(t[4], float(t[4]) * 0.3, much)]
	r["cup"] = float(r.get("cup", 0.0)) * lerpf(1.0, 0.4, much)
	var out := sh.duplicate()
	out["real"] = r
	return out


## between two shapes, every finger in its own time: k is 0..1 for the whole hand, `apart` how far the fingers' times lie apart.
## A hand closes from the little finger in, and opens from the forefinger out
static func roll(a: Dictionary, b: Dictionary, k: float, apart := 0.16) -> Dictionary:
	var ra: Dictionary = a["real"]
	var rb: Dictionary = b["real"]
	var closing := float(rb["middle"][1]) > float(ra["middle"][1])
	var r := {"cup": lerpf(float(ra.get("cup", 0.0)), float(rb.get("cup", 0.0)), smoothstep(0.0, 1.0, k))}
	for i in ALL.size():
		var f: String = ALL[i]
		var late := (3.0 - i) / 3.0 if i < 4 else 0.5
		if not closing:
			late = 1.0 - late
		var u := clampf((k - (1.0 - late) * apart) / (1.0 - apart), 0.0, 1.0)
		u = u * u * u * (10.0 + u * (6.0 * u - 15.0))
		var row := []
		for c in (ra[f] as Array).size():
			row.append(lerpf(float(ra[f][c]), float(rb[f][c]), u))
		r[f] = row
	var out := mix(a, b, k)
	out["real"] = r
	return out


## where a thing lies in a real hand: {"pose", "basis", "at"}, for a hand 19 cm long; a left hand is the mirror of a right one
static func real_hold(thing: String, s: String) -> Dictionary:
	var h: Dictionary = _open()["real_holds"].get(thing, {})
	if h.is_empty():
		return {}
	var c := []
	for a: Array in h["axes"]:
		c.append(Vector3(a[0] if s == "r" else -float(a[0]), a[1], a[2]))
	if s == "l":                               # a mirrored thing would be another thing: it is turned back along the side it is the same on
		var i := 2 if String(h.get("flip", "x")) == "z" else 0
		c[i] = -(c[i] as Vector3)
	return {"pose": h["pose"], "basis": Basis(c[0], c[1], c[2]).orthonormalized(), "at": Vector3(float(h["pos"][0]) * (1.0 if s == "r" else -1.0), h["pos"][1], h["pos"][2])}


## how large this hand is beside the one the holds were fitted to
static func span(sk: Skeleton3D, s: String) -> float:
	var g := _space(sk, s)
	return ((tip_of(sk, s, "middle") - (g["o"] as Vector3)).dot(g["y"])) / 0.1893


static func _palm_side(f: String, y: Vector3) -> Vector3:
	var a := deg_to_rad(float(ROLL.get(f, 0.0)))
	var n := Vector3(sin(a), 0, cos(a))
	return (n - y * n.dot(y)).normalized()


# what never changes about this skeleton's hand: its joints in the hand's own space
static func _joints_of(sk: Skeleton3D, s: String) -> Dictionary:
	var key := "real_" + s
	if sk.has_meta(key):
		return sk.get_meta(key)
	var g := _space(sk, s)
	var o: Vector3 = g["o"]
	var a := Basis(g["x"], g["y"], g["z"])                     # a mirror for one of the two: turns come out right all the same
	var at := a.transposed()
	var j := {"a": a, "t": at, "p": {}, "r": {}, "f": {}}
	for f: String in ALL:
		var p := []
		for i in 4:
			p.append(at * (sk.get_bone_global_rest(sk.find_bone("fi_%s%d_%s" % [f, i + 1, s])).origin - o))
		var r := []
		for i in 3:
			r.append(((p[i + 1] as Vector3) - (p[i] as Vector3)).normalized())
		j["p"][f] = p
		j["r"][f] = r
		if f != "thumb":
			var x: Vector3 = (r[0] as Vector3).cross(_palm_side(f, r[0]))
			var fr := []
			for i in 3:
				var xr := (x - (r[i] as Vector3) * x.dot(r[i])).normalized()
				fr.append(Basis(xr, r[i], xr.cross(r[i])).transposed())
			j["f"][f] = fr
	var th: Array = j["r"]["thumb"]
	j["hinge"] = (th[1] as Vector3).cross(th[2]).normalized()
	j["side"] = (th[0] as Vector3).cross(Vector3(0, 0, 1)).normalized()
	sk.set_meta(key, j)
	return j


static func _half(a: Basis, b: Basis) -> Basis:
	return Basis(a.get_rotation_quaternion().slerp(b.get_rotation_quaternion(), 0.5))


static func _bend_real(sk: Skeleton3D, s: String, sh: Dictionary) -> Dictionary:
	var j := _joints_of(sk, s)
	var m := {}
	var cup := deg_to_rad(float(sh.get("cup", 0.0)))
	for b: String in CUP:
		m[b] = Basis(Vector3(1, 0, 0.25).normalized(), cup * float(CUP[b]))
	for f: String in LONG:
		var a: Array = sh[f]
		var up: Basis = m.get("me_" + f, Basis.IDENTITY)
		var b := deg_to_rad(float(a[3]))
		var y1 := Vector3(sin(b), cos(b), 0)
		var n1 := _palm_side(f, y1)
		var x1 := up * y1.cross(n1)
		var sum := 0.0
		var was := up
		for k in 3:
			sum += deg_to_rad(float(a[k]))
			var d := up * (y1 * cos(sum) + n1 * sin(sum))
			var r := Basis(x1, d, x1.cross(d)) * (j["f"][f][k] as Basis)
			m["fi_%s%d" % [f, k + 1]] = r
			m["kn_%s%d" % [f, k + 1]] = _half(was, r)
			was = r
	var t: Array = sh["thumb"]
	var r0 := Basis(Vector3(0, 0, 1), deg_to_rad(float(t[1]))) * Basis(j["side"], deg_to_rad(float(t[0]))) * Basis(j["r"]["thumb"][0], deg_to_rad(float(t[2])))
	m["fi_thumb1"] = r0
	m["kn_thumb1"] = _half(Basis.IDENTITY, r0)
	for k in 2:
		var r1 := r0 * Basis(j["hinge"], deg_to_rad(float(t[3 + k])))
		m["fi_thumb%d" % (k + 2)] = r1
		m["kn_thumb%d" % (k + 2)] = _half(r0, r1)
		r0 = r1
	var out := {}
	for b: String in m:
		out[b + "_" + s] = (j["a"] as Basis) * (m[b] as Basis) * (j["t"] as Basis)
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
