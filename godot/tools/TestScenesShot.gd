extends Node
## Stills or a clip of the gallery's Test Scenes, for checking and for the
## page's own thumbnails (assets/gallery/test_scenes/<id>.jpg):
##
##   godot --path godot --rendering-driver opengl3 --resolution 1280x720 \
##     res://tools/TestScenesShot.tscn -- --out DIR [--ids a,b] [--times 2,9] [--bar 1] [--clip 48 --step 0.0833] [--page 1]

const PAGE := preload("res://scenes/menu/TestScenes.gd")
const VIEW := preload("res://scenes/menu/TestSceneView.gd")


func _ready() -> void:
	var args := {}
	var ua := OS.get_cmdline_user_args()
	for i in ua.size() - 1:
		if ua[i].begins_with("--"):
			args[ua[i].trim_prefix("--")] = ua[i + 1]
	var out := String(args.get("out", "/tmp"))
	if args.has("page"):
		var p: Control = PAGE.new()
		add_child(p)
		for f in 12:
			await get_tree().process_frame
		await _save(out + "/page.png")
	if args.has("play"):                     # live, for --write-movie: one scene, start to finish
		for s: Dictionary in PAGE.SCENES:
			if String(s["id"]) == String(args["play"]):
				var v: Control = VIEW.new()
				v.set("spec", s)
				add_child(v)
				(v.get("_bar") as Control).visible = false
				await get_tree().create_timer(float(args.get("seconds", "20"))).timeout
				get_tree().quit(0)
		return
	var ids := String(args.get("ids", "")).split(",", false)
	for s: Dictionary in PAGE.SCENES:
		if String(s["kind"]) == "book" or (ids.size() > 0 and not ids.has(String(s["id"]))) or args.has("page"):
			continue
		var v: Control = VIEW.new()
		v.set("spec", s)
		v.set("frozen", true)
		add_child(v)
		if not args.has("bar"):
			(v.get("_bar") as Control).visible = false
		await get_tree().process_frame
		if args.has("clip"):
			for k in int(args["clip"]):
				v.call("tick", k * float(args.get("step", "0.0833")) + float(args.get("from", "0")))
				await get_tree().process_frame
				await _save("%s/%s_%03d.png" % [out, s["id"], k])
		else:
			for ts: String in String(args.get("times", "3")).split(","):
				v.call("tick", float(ts))
				for f in 2:
					await get_tree().process_frame
				await _save("%s/%s_%s.png" % [out, s["id"], ts])
		v.queue_free()
		await get_tree().process_frame
	get_tree().quit(0)


func _save(path: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
