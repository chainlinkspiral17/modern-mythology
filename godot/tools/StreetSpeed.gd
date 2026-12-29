extends Node
## StreetSpeed: how fast the dressed street of the prologue runs on this machine (draft 1, 2026-12-28).
##   godot --path godot res://tools/StreetSpeed.tscn --fullscreen           (Esc stops it)
##   add  -- --from DIR/  to take street.real.bin and its pictures from another folder than assets/3d/splats/
## Flies the shot's own way three times, once for each choice of the game's 3D DETAIL setting: NATIVE, BALANCED, FAST. Then shows pictures a second for each, and the slowest hundredth.
## The numbers also go to user://street-speed.txt. Nothing else is written, nothing is sent anywhere.
## Draft 2 targets: any place, any way; the rooms too.

const P := preload("res://scripts/vn/RealPlace.gd")
const WAYS := [["NATIVE", 0, 1.0], ["BALANCED", 1, 0.75], ["FAST", 2, 0.6]]     # as the game does it under SETTINGS, 3D DETAIL: its name, RealPlace.lighter, how fine it is drawn
var place: Node3D
var cam: Camera3D
var words: Label
var move := {}
var round_ := -1
var clock := 0.0
var part := 0.0                           # --part SECONDS: only the way's first seconds, to try the test itself
var times: Array[float] = []
var told: Array[String] = []
var _was := 0


func _ready() -> void:
	add_to_group("trip_local")              # the game's psychedelic layer stays off: this measures the street, and shows it as it is
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	get_viewport().msaa_3d = Viewport.MSAA_4X
	get_window().content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED      # every dot of the screen, as the shot is filmed
	var from := P.WHERE
	var a := OS.get_cmdline_user_args()
	if a.has("--from"):
		from = a[a.find("--from") + 1]
	if a.has("--part"):
		part = float(a[a.find("--part") + 1])
	words = Label.new()
	words.position = Vector2(60, 50)
	words.add_theme_font_size_override("font_size", 40)
	words.add_theme_color_override("font_outline_color", Color.BLACK)
	words.add_theme_constant_override("outline_size", 10)
	var top := CanvasLayer.new()
	top.add_child(words)
	add_child(top)
	words.text = "Loading the street…"
	await get_tree().process_frame
	await get_tree().process_frame
	if not P.there("street", from):
		words.text = "The street's files aren't in %s yet." % from
		print(words.text)
		if a.has("--quit"):
			get_tree().quit()
		return
	move = JSON.parse_string(FileAccess.get_file_as_string("res://tools/splat/real/meadowlark_move.json"))
	place = P.new()
	add_child(place)
	place.load_place("street", from)
	place.set_all("dawn", move.get("dawn", 3.6))
	place.set_all("lamps", move.get("lamps", 12.0))
	place.set_all("exposure", 1.12)
	place.sprinklers(move["heads"])
	cam = Camera3D.new()
	add_child(cam)
	cam.current = true
	cam.near = 0.08
	cam.far = 4000.0
	cam.fov = float(move["fov"])
	print("the street is up, ", place.count())
	_next()


func _next() -> void:
	round_ += 1
	clock = -1.0                               # one second to settle, not counted
	times.clear()
	if round_ < WAYS.size():
		var w: Array = WAYS[round_]
		place.lighter(int(w[1]))
		get_viewport().scaling_3d_scale = float(w[2])
		get_viewport().msaa_3d = Viewport.MSAA_4X if round_ == 0 else Viewport.MSAA_2X
		return
	var size := Vector2(get_viewport().get_texture().get_size())
	var all := "The street on this machine, %d by %d\n%s\n\n%s\n\nThe three names are the game's own: Settings, 3D DETAIL.\nEsc closes this." % [size.x, size.y, RenderingServer.get_video_adapter_name(), "\n".join(told)]
	words.text = all
	print(all)
	var f := FileAccess.open("user://street-speed.txt", FileAccess.WRITE)
	f.store_string(all)
	if DisplayServer.get_name() == "headless" or OS.get_cmdline_user_args().has("--quit"):
		get_tree().quit()


func _process(_delta: float) -> void:
	var now := Time.get_ticks_usec()             # the engine's own delta stops at an eighth of a second
	var delta := (now - _was) / 1000000.0
	_was = now
	if Input.is_key_pressed(KEY_ESCAPE):
		get_tree().quit()
	if cam == null or round_ >= WAYS.size():
		return
	clock += delta
	var keys: Array = move["keys"]
	var last := part if part > 0.0 else float(keys[-1][0])
	if clock > 0.0:
		times.append(delta)
	if clock >= last:
		var s := times.duplicate()
		s.sort()
		var sum := 0.0
		for t: float in s:
			sum += t
		told.append("%s: %.1f pictures a second, %.1f at its slowest (%.1f ms each)" % [WAYS[round_][0], s.size() / sum, 1.0 / s[int(s.size() * 0.99)], 1000.0 * sum / s.size()])
		_next()
		return
	var q := _at(clampf(clock, 0.0, last))
	cam.position = Vector3(q[0], q[1], q[2])
	cam.rotation = Vector3(q[4], q[3], 0.0)
	place.clock = clock
	place.look(cam)
	words.text = "%s: %.0f pictures a second" % [WAYS[round_][0], Engine.get_frames_per_second()]


## the shot's way: a smooth line through its keys
func _at(t: float) -> Array:
	var k: Array = move["keys"]
	var i := 0
	while i < k.size() - 2 and t > float(k[i + 1][0]):
		i += 1
	var a: Array = k[i]
	var b: Array = k[i + 1]
	var h := float(b[0]) - float(a[0])
	var u := clampf((t - float(a[0])) / h, 0.0, 1.0)
	var out := []
	for j in range(1, 6):
		var ma := 0.6 * (float(b[j]) - float(a[j])) / h if i == 0 else (float(b[j]) - float(k[i - 1][j])) / (float(b[0]) - float(k[i - 1][0]))
		var mb := 0.35 * (float(b[j]) - float(a[j])) / h if i + 2 >= k.size() else (float(k[i + 2][j]) - float(a[j])) / (float(k[i + 2][0]) - float(a[0]))
		out.append((2 * u * u * u - 3 * u * u + 1) * float(a[j]) + (u * u * u - 2 * u * u + u) * h * ma + (-2 * u * u * u + 3 * u * u) * float(b[j]) + (u * u * u - u * u) * h * mb)
	return out
