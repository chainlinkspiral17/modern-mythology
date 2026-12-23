# GauntletCastSlots.gd
# ════════════════════════════════════════════════════════════════
# (2026-12-23, Andy: "Portraits should be the 3D, using the style of the
# visual novel as well") The visitors at the player's space, shown the
# way the visual novel shows the people in a scene: the room is only the
# set, and each person stands over it as a live Portrait3D bust (the
# VN's own scene, rig and framing; Background3D keeps bodies out of the
# set since 2026-07-12: "feature the setting and the props"). A visitor
# with no model shows their 2D face in the same slot.
#
# At most MAX_SLOTS people at once (each 3D slot is one SubViewport), in
# the open middle of the room view between the tips panel and the
# visitors panel. World, not HUD: F4 keeps them, the way the VN keeps its
# characters in a clean picture.
# ════════════════════════════════════════════════════════════════
extends Control

const PORTRAIT_SCENE := preload("res://scenes/vn/Portrait3D.tscn")
const CL := preload("res://scenes/game/CharLayer.gd")
const MAX_SLOTS := 2
const SLOT := Vector2(250, 268)
const CENTER_X := 0.51      # of the room view's width (between the side panels)
const BOTTOM_Y := 0.725     # of its height: the slots stand on the hand's panel
const WARM := Color(1.0, 0.78, 0.42)

var _slots: Dictionary = {}           # vid → Control
var _order: Array = []                # vids in slot order


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	resized.connect(_layout)


## entries: [{vid, glb (path or ""), face (Texture2D), connected, remote}]
func sync(entries: Array) -> void:
	var want: Array = []
	for e: Dictionary in entries:
		if want.size() >= MAX_SLOTS:
			break
		want.append(e)
	var keep: Dictionary = {}
	for e: Dictionary in want:
		keep[String(e.get("vid", ""))] = true
	for vid: String in _slots.keys():
		if not keep.has(vid):
			(_slots[vid] as Node).queue_free()
			_slots.erase(vid)
	_order.clear()
	for e: Dictionary in want:
		var vid: String = String(e.get("vid", ""))
		var slot: Control = _slots.get(vid, null)
		if slot == null or not is_instance_valid(slot):
			slot = _make_slot(e)
			add_child(slot)
			_slots[vid] = slot
		_set_connected(slot, bool(e.get("connected", false)))
		_order.append(vid)
	_layout()


func clear() -> void:
	sync([])


func _make_slot(e: Dictionary) -> Control:
	var slot := Control.new()
	slot.name = "slot_" + String(e.get("vid", ""))
	slot.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var remote: bool = bool(e.get("remote", false))
	slot.size = SLOT * (0.62 if remote else 1.0)
	slot.set_meta("remote", remote)
	# the warm rim a connection lights, under the figure
	var rim := Panel.new()
	rim.name = "rim"
	rim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0, 0, 0, 0)
	sb.border_color = WARM
	sb.set_border_width_all(0)
	sb.border_width_bottom = 3
	sb.shadow_color = Color(WARM.r, WARM.g, WARM.b, 0.0)
	sb.shadow_size = 18
	sb.set_corner_radius_all(10)
	rim.add_theme_stylebox_override("panel", sb)
	rim.visible = false
	slot.add_child(rim)
	var glb: String = String(e.get("glb", ""))
	if glb != "" and DisplayServer.get_name() != "headless":
		var p: SubViewportContainer = PORTRAIT_SCENE.instantiate() as SubViewportContainer
		p.name = "portrait3d"
		p.mouse_filter = Control.MOUSE_FILTER_IGNORE
		p.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		slot.add_child(p)
		p.call_deferred("load_character", glb, "neutral")
		p.call_deferred("set_shot", "mcu", "eye", abs(hash(glb)) % 100000)
		if glb.begins_with(CL.PORTRAIT_3D_DEMON_ROOT):
			p.call_deferred("set_demon_mode", true)
	else:
		var tr := TextureRect.new()
		tr.name = "face2d"
		tr.texture = e.get("face", null)
		tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		tr.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		tr.offset_left = 40
		tr.offset_right = -40
		tr.offset_top = 40
		tr.modulate = Color(1, 1, 1, 0.94)
		slot.add_child(tr)
	return slot


func _set_connected(slot: Control, on: bool) -> void:
	var rim: Panel = slot.get_node_or_null("rim") as Panel
	if rim == null:
		return
	rim.visible = on
	var sb: StyleBoxFlat = rim.get_theme_stylebox("panel") as StyleBoxFlat
	if sb != null:
		sb.shadow_color = Color(WARM.r, WARM.g, WARM.b, 0.28 if on else 0.0)


func _layout() -> void:
	var n: int = _order.size()
	if n == 0:
		return
	var total: float = 0.0
	for vid: String in _order:
		total += (_slots[vid] as Control).size.x
	var gap: float = 14.0
	total += gap * float(n - 1)
	var x: float = size.x * CENTER_X - total * 0.5
	var bottom: float = size.y * BOTTOM_Y
	for vid: String in _order:
		var s: Control = _slots[vid]
		var remote: bool = bool(s.get_meta("remote", false))
		# a voice on the line floats a little higher, smaller
		s.position = Vector2(x, bottom - s.size.y - (40.0 if remote else 0.0))
		x += s.size.x + gap
