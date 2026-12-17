extends Node
## MOOD LIGHTS GATE (2026-12-17, pass 736). From 2026-10-27 to 2026-12-17
## no mood moved a light in any frame rendered by a tool: MoodCycler looked
## for its lights under get_tree().current_scene, and the tools put the game
## under the tree's ROOT. Night frames were read with their suns on.
##
## This puts a room where the tools put the game (under the root, NOT under
## this scene), applies a night mood and a day mood, and checks the lights
## the cycler is supposed to move:
##   · the cycler holds the room's daylight / nightlight lights at all
##   · under `night` every daylight light is off and every nightlight is on
##   · under `day_bright` they are the other way round, at their energies
##
##   godot --headless --path godot res://tools/MoodLightsGate.tscn [-- --presets a,b]
##
## One line: `[MoodLightsGate] N room(s) · M light(s) follow the mood · K finding(s)`.

const BG_SCENE := preload("res://scenes/vn/Background3D.tscn")
## a day/night porch, a road with a sun and night-tagged sodium lamps
const DEFAULT_PRESETS: Array[String] = ["cabin_porch_ch13", "cypress_motel"]


func _ready() -> void:
	var presets: Array[String] = DEFAULT_PRESETS
	var ua: PackedStringArray = OS.get_cmdline_user_args()
	for i in ua.size():
		if ua[i] == "--presets" and i + 1 < ua.size():
			presets = []
			for p: String in ua[i + 1].split(",", false):
				presets.append(p)
	var findings: int = 0
	var lights_n: int = 0
	var rooms: int = 0
	for preset: String in presets:
		var bg: Node = BG_SCENE.instantiate()
		# where VnLineShot and VnAutoTrace put the game: beside this scene
		get_tree().root.add_child.call_deferred(bg)
		await get_tree().process_frame
		await get_tree().process_frame
		if not bool(bg.call("load_location", preset)):
			print("   ✗ %s did not load" % preset)
			findings += 1
			bg.queue_free()
			continue
		for i in 8:
			await get_tree().process_frame
		rooms += 1
		var mc: Node = bg.call("get_locale_mood_cycler")
		var day: Array[Light3D] = []
		var night: Array[Light3D] = []
		var base: Dictionary = {}
		for n: Node in bg.find_children("*", "Light3D", true, false):
			var l: Light3D = n as Light3D
			if l.has_meta("daylight"):
				day.append(l)
			elif l.has_meta("nightlight"):
				night.append(l)
		if mc == null:
			print("   ✗ %s has no mood cycler" % preset)
			findings += 1
		elif day.is_empty() and night.is_empty():
			print("   ✗ %s carries no daylight or nightlight light: pick another room for this gate" % preset)
			findings += 1
		else:
			mc.call("apply_style_or_mood", "day_bright")
			for i in 4:
				await get_tree().process_frame
			for l: Light3D in day:
				base[l.get_instance_id()] = l.light_energy
				if not l.visible or l.light_energy <= 0.0:
					print("   ✗ %s · %s is off under day_bright" % [preset, l.name])
					findings += 1
			for l: Light3D in night:
				if l.visible and l.light_energy > 0.0:
					print("   ✗ %s · %s (a night light) is on under day_bright" % [preset, l.name])
					findings += 1
			mc.call("apply_style_or_mood", "night")
			for i in 4:
				await get_tree().process_frame
			for l: Light3D in day:
				if l.visible and l.light_energy > 0.0:
					print("   ✗ %s · %s (energy %.2f) is still on under night: the mood did not reach it" % [preset, l.name, l.light_energy])
					findings += 1
			for l: Light3D in night:
				if not l.visible or l.light_energy <= 0.0:
					print("   ✗ %s · %s (a night light) is off under night" % [preset, l.name])
					findings += 1
			lights_n += day.size() + night.size()
		bg.queue_free()
		for i in 4:
			await get_tree().process_frame
	print("[MoodLightsGate] %d room(s) · %d light(s) follow the mood · %d finding(s)" % [rooms, lights_n, findings])
	get_tree().quit(1 if findings > 0 else 0)
