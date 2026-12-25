extends "res://scripts/vn/MapSpot.gd"
## SpotKit — what the smaller places of the model city are made of (draft 1,
## 2026-12-25): walls with courses, roofs, trees, cars, people, lettering, and
## a few ways to move. Each stands on a board of 35 by 35 cells.

const INK := Color(0.055, 0.050, 0.060)
const AMBER := Color(1.0, 0.62, 0.24)
const IRON := Color(0.085, 0.085, 0.095)
const EARTH := Color(0.62, 0.32, 0.07)


# ── ground ──────────────────────────────────────────────────────────────

## a floor of its own colour over the board, its edge in the light of the streets round it
func ground(x0: int, z0: int, x1: int, z1: int, c: Color, much := 0.25, y := 0) -> void:
	for x in range(x0, x1 + 1):
		for z in range(z0, z1 + 1):
			if (absi(x) == 17 and absi(z) == 17):
				continue
			var rim := clampf(1.0 - minf(17 - absi(x), 17 - absi(z)) / 5.0, 0.0, 1.0)
			var n := 1.0 + much * (h(floorf(x / 2.0) * 3.1 + floorf(z / 2.0) * 7.7) - 0.5) * 2.0
			put(x, y, z, (c * n).lerp(EARTH, rim * rim * 0.45))


## a wet street along the front
func street(z0 := 13) -> void:
	for x in range(-17, 18):
		put(x, 1, z0 - 1, Color(0.36, 0.33, 0.29))
	ground(-17, z0, 17, 17, Color(0.120, 0.110, 0.114), 0.35)
	for x in range(-16, 17):
		if posmod(x, 6) < 3:
			put(x, 0, 16, Color(0.55, 0.40, 0.14))


# ── walls and roofs ─────────────────────────────────────────────────────

## laid in courses: odd bricks darker, every course a shade off the next
func brick(x0: int, y0: int, z0: int, x1: int, y1: int, z1: int, c: Color, much := 0.22) -> void:
	for x in range(x0, x1 + 1):
		for y in range(y0, y1 + 1):
			for z in range(z0, z1 + 1):
				if not (x == x0 or x == x1 or y == y0 or y == y1 or z == z0 or z == z1):
					continue
				var one := floorf((x + z + (y % 2)) / 2.0)
				var k := 1.0 + much * (h(one * 5.3 + y * 17.0) - 0.55) + (0.05 if y % 2 == 0 else -0.05)
				put(x, y, z, c * k)


## a window in a wall that faces z (dir 0) or x (dir 1); frame on top and below
func pane(x: int, y: int, z: int, wide: int, tall_: int, c: Color, likely := 0.6, dir := 0, frame := Color(0, 0, 0, 0), out := 1, kind := WINDOW) -> void:
	var s := h(x * 3.1 + y * 5.7 + z * 9.1)
	for i in wide:
		for j in tall_:
			put(x + (i if dir == 0 else 0), y + j, z + (i if dir == 1 else 0), c * (1.0 - 0.13 * ((i + j) % 2)), kind, likely, s)
	if frame.a > 0.0:
		for i in range(-1, wide + 1):
			for q: Array in [[-1, 1.0], [tall_, 0.82]]:
				put(x + (i if dir == 0 else out), y + int(q[0]), z + (i if dir == 1 else out), frame * float(q[1]))


## a roof with its ridge along z (dir 0) or x (dir 1): from the eaves at y, up a cell for every `run` cells in
func gable(x0: int, z0: int, x1: int, z1: int, y: int, c: Color, dir := 0, run := 1, wall := Color(0, 0, 0, 0), rust := 0.0) -> int:
	var a0 := x0 if dir == 0 else z0
	var a1 := x1 if dir == 0 else z1
	var b0 := z0 if dir == 0 else x0
	var b1 := z1 if dir == 0 else x1
	var top := y
	for a in range(a0, a1 + 1):
		var k := mini(a - a0, a1 - a) / run
		top = maxi(top, y + k)
		for b in range(b0, b1 + 1):
			var tone := c * (1.0 if posmod(b, 2) == 0 else 0.82)
			if rust > 0.0 and h(floorf(a / 3.0) * 7.1 + floorf(b / 3.0) * 3.3) < rust:
				tone = tone.lerp(Color(0.42, 0.19, 0.08), 0.35 + 0.4 * h(a * 3.0 + b * 7.0))
			if dir == 0:
				put(a, y + k, b, tone)
			else:
				put(b, y + k, a, tone)
			if wall.a > 0.0 and (b == b0 + 1 or b == b1 - 1):
				for j in range(y, y + k):
					if dir == 0:
						put(a, j, b, wall)
					else:
						put(b, j, a, wall)
	return top


## a disc or a ring, lying down
func disc(cx: float, y: int, cz: float, r: float, c: Color, inner := -1.0, kind := STONE, w := 0.0) -> void:
	for x in range(int(cx - r) - 1, int(cx + r) + 2):
		for z in range(int(cz - r) - 1, int(cz + r) + 2):
			var d := Vector2(x - cx, z - cz).length()
			if d <= r + 0.25 and d > inner:
				put(x, y, z, c, kind, w)


# ── things ──────────────────────────────────────────────────────────────

func lamp_post(x: int, z: int, tall_: int, w: float, c := Color(1.0, 0.74, 0.40), y := 1, bright := 1.0) -> void:
	for j in range(y, y + tall_):
		put(x, j, z, IRON)
	put(x, y + tall_, z, c, LAMP, w)
	put(x, y + tall_ + 1, z, IRON)
	glow(Vector3(x, y + tall_, z), 7.0, Color(c.r * 0.24, c.g * 0.20, c.b * 0.15) * bright, 2, w)
	glow(Vector3(x, y + 0.2, z), 9.0, Color(c.r * 0.22, c.g * 0.16, c.b * 0.10) * bright, 6, w)


func crown(cx: int, cy: int, cz: int, r: float, dark: Color, bright: Color, flat_ := 1.35, move := 0.4) -> void:
	var n := int(r) + 1
	for x in range(-n, n + 1):
		for y in range(-n, n + 1):
			for z in range(-n, n + 1):
				var e := Vector3(x, y * flat_, z).length() / r
				var q := h(floorf((x + cx) / 2.0) * 3.0 + floorf((y + cy) / 2.0) * 7.0 + floorf((z + cz) / 2.0) * 11.0)
				if e > 0.86 + 0.22 * q or e < 0.58:
					continue
				var up := clampf(0.46 + float(y) / (2.2 * r) + (q - 0.4) * 0.45, 0.0, 1.0)
				put(cx + x, cy + y, cz + z, dark.lerp(bright, up), LEAF, move * (0.5 + 0.5 * up))


func moss(x: int, y: int, z: int, long_: int) -> void:
	for k in long_:
		put(x, y - k, z, Color(0.34, 0.38, 0.27) * (1.0 - k * 0.06), LEAF, 0.25 * (k + 1))


## a cypress: a swollen foot, a bare trunk, thin flat crowns
func cypress(x: int, z: int, tall_: int, y := 0) -> void:
	for j in range(y, y + tall_):
		put(x, j, z, Color(0.24, 0.19, 0.15))
		if j < y + 4:
			for q: Vector2i in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				if j < y + 2 or h(q.x * 3.0 + q.y * 7.0 + j + x) > 0.5:
					put(x + q.x, j, z + q.y, Color(0.21, 0.16, 0.13))
	for k in 3:
		crown(x + (k % 2) * 2 - 1, y + tall_ - k * 4, z + (k % 3) - 1, 2.6 + 0.7 * k, Color(0.035, 0.070, 0.050), Color(0.17, 0.27, 0.14), 2.0, 0.35)
		moss(x + 2 - k * 2, y + tall_ - 2 - k * 4, z + 1, 3 + k)


## how high a car stands: its wheels are half a block in the road, so its body
## sits low on it. Black wheels on a black street, and it seemed to float
## (Andy, 2026-12-24: "make sure the cars are running on the road, not above it").
const ROAD := 0.55

func hub(x: float, y: float, z: float) -> void:
	loose(Vector3(x, y, z + 0.22 * signf(z)), Color(0.58, 0.54, 0.48), TYPE, 0.0, 0.62)


## a car that looks along +x, its wheels on y 0; 11 long, 5 across
func car(c: Color, pickup := false, head := -1.0, tail := -1.0) -> void:
	box(-5, 1, -2, 5, 2, 2, c)
	for x in range(-5, 6):
		for z in [-2, 2]:
			if x == -3 or x == 3:
				put(x, 0, z, INK * 1.5)
				put(x, 1, z, INK * 1.9)
				hub(x, 0.62, z)
	var a := -3 if not pickup else 0
	var b := 2
	for x in range(a, b + 1):
		for z in range(-2, 3):
			put(x, 3, z, Color(0.27, 0.33, 0.40) * (1.0 if absi(z) == 2 or x == a or x == b else 0.5))
			if (x > a or pickup) and x < b:
				put(x, 4, z, c * 1.22)
	if pickup:
		for x in range(-4, 0):
			for z in range(-1, 2):
				put(x, 2, z, c * 0.42)
			for z in [-2, 2]:
				put(x, 3, z, c * 0.95)
		for z in range(-2, 3):
			put(-5, 3, z, c * 0.95)
	for z in [-2, 2]:
		put(5, 2, z, Color(1.0, 0.92, 0.74), LAMP if head >= 0.0 else STONE, maxf(head, 0.0))
		put(-5, 2, z, Color(0.95, 0.10, 0.06) if tail >= 0.0 else Color(0.42, 0.06, 0.05), LAMP if tail >= 0.0 else STONE, maxf(tail, 0.0))


## somebody, 7 cells tall, who looks along +z
func person(coat: Color, legs: Color, skin: Color, hair: Color, long_hair := false) -> void:
	for x in [0, 1]:
		put(x, 0, 0, legs * 0.7)
		put(x, 1, 0, legs)
	for y in range(2, 5):
		for x in range(-1 if y > 2 else 0, 3 if y > 2 else 2):
			put(x, y, 0, coat * (1.0 if x == 0 or x == 1 else 0.82))
	for x in [0, 1]:
		put(x, 5, 0, skin)
		put(x, 6, 0, hair)
		put(x, 5, -1, hair)
		put(x, 6, -1, hair)
		if long_hair:
			put(x, 4, -1, hair)
			put(x, 3, -1, hair * 0.9)


# ── lettering ───────────────────────────────────────────────────────────

const ABC := {
	"A": ".##.|#..#|####|#..#|#..#", "B": "###.|#..#|###.|#..#|###.", "C": "###|#..|#..|#..|###", "D": "###.|#..#|#..#|#..#|###.",
	"E": "###|#..|###|#..|###", "F": "###|#..|##.|#..|#..", "G": "####|#...|#.##|#..#|####", "H": "#..#|#..#|####|#..#|#..#",
	"I": "#|#|#|#|#", "K": "#..#|#.#.|##..|#.#.|#..#", "L": "#..|#..|#..|#..|###", "M": "#...#|##.##|#.#.#|#...#|#...#",
	"N": "#...#|##..#|#.#.#|#..##|#...#", "O": "####|#..#|#..#|#..#|####", "P": "####|#..#|####|#...|#...", "R": "####|#..#|###.|#.#.|#..#",
	"S": "###|#..|###|..#|###", "T": "###|.#.|.#.|.#.|.#.", "U": "#..#|#..#|#..#|#..#|####", "V": "#...#|#...#|.#.#.|.#.#.|..#..",
	"W": "#...#|#...#|#.#.#|##.##|#...#", "X": "#...#|.#.#.|..#..|.#.#.|#...#", "Y": "#...#|.#.#.|..#..|..#..|..#..",
	"&": ".#..|#.#.|.#..|#.#.|.#.#", "'": "#|#|.|.|.", ".": ".|.|.|.|#", " ": "..|..|..|..|.."}


static func wide(s: String) -> int:
	var n := -1
	for ch in s:
		n += String(ABC[ch]).split("|")[0].length() + 1
	return n


## small letters, half a block each: w 0 painted, 1 with the neon, 2 + n with lamp n. mid: the middle of the line; run: which way it reads
func letters(s: String, mid: Vector3, c: Color, w := 1.0, run := Vector3(1, 0, 0), size_ := 0.5, worn := 0.0) -> void:
	var at := -(wide(s) - 1) * 0.5
	for ch in s:
		var rows := String(ABC[ch]).split("|")
		for r in rows.size():
			for i in rows[r].length():
				if rows[r][i] == "#" and h(at * 7.0 + i * 3.0 + r * 11.0) >= worn:
					loose(mid + run * (at + i) * size_ + Vector3(0, (2 - r) * size_, 0), c, TYPE, w, size_ * 0.99)
		at += rows[0].length() + 1


# ── moving ──────────────────────────────────────────────────────────────

const GONE := Transform3D(Basis(Vector3(0.0005, 0, 0), Vector3(0, 0.0005, 0), Vector3(0, 0, 0.0005)), Vector3(0, 0.02, 0))


## up at a, down at b, each taking `soft` seconds
static func between(t: float, a: float, b: float, soft := 0.5) -> float:
	return smoothstep(a, a + soft, t) * (1.0 - smoothstep(b - soft, b, t))


static func ease_(t: float, a: float, b: float) -> float:
	return smoothstep(a, b, t)


## standing at p (cells), looking along the yaw a (0: +x, for a car; people turn by faces())
static func stand(p: Vector3, a := 0.0, tilt := Vector3.ZERO) -> Transform3D:
	return Transform3D(Basis.from_euler(Vector3(tilt.x, a, tilt.z)), p * V)


## a place on a path of points [x, z], k 0..1, with the way it goes: [place, yaw for something that looks along +x]
static func path(pts: Array, k: float) -> Array:
	var n := pts.size() - 1
	var f := clampf(k, 0.0, 0.9999) * n
	var i := int(f)
	var u := f - i
	var q := func(j: int) -> Vector2:
		var e: Array = pts[clampi(j, 0, n)]
		return Vector2(e[0], e[1])
	var a: Vector2 = q.call(i - 1)
	var b: Vector2 = q.call(i)
	var c: Vector2 = q.call(i + 1)
	var d: Vector2 = q.call(i + 2)
	var at := b.cubic_interpolate(c, a, d, u)
	var on := b.cubic_interpolate(c, a, d, minf(u + 0.02, 1.0)) - b.cubic_interpolate(c, a, d, maxf(u - 0.02, 0.0))
	return [at, atan2(-on.y, on.x)]


## where the one who looks is, in this place's cells
func eye() -> Vector3:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	return to_local(cam.global_position) / V if cam != null else Vector3(10, 30, 80)
