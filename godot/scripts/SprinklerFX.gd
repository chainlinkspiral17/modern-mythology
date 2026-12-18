# SprinklerFX.gd — lawn sprinklers as PARTICLES (2026-09-07)
# ════════════════════════════════════════════════════════════════
# Meadowlark Circle's opening: "The sprinklers activate in sequence,
# lot by lot, traveling east down the block." Draft 1 drew each fan
# as a tinted slab (this pipeline has no alpha — they rendered as
# opaque blue rectangles: "what are these blue rectangles in front of
# the home?"); draft 2 drew five thin tubes ("still look ridiculous,
# consider particles or transparent images"). Draft 3: water is
# particles.
#
# Draft 4 (2026-09-24, the user: "sprinklers should do the rotational
# chug-chug-chug thing and there should be more in a single yard and
# they should have wider arcs"): IMPACT sprinklers. Each head throws one
# narrow jet (plus a short break-up spray at the nozzle) and steps it
# across its arc in ticks — STEP_DEG every TICK_SECONDS, the arm kicking
# back each time — then swings fast back to the start and goes again,
# spraying throughout, the way a Rain Bird does. Three heads per lawn;
# the arc is read from the head's name, Sprinkler_Head_<lot>_<k>_a<from>_<to>
# (degrees counter-clockwise from +X in the BUILDER's frame). The lots
# come on in sequence, west to east, and stay on.
#
# Miller_Cracked_Head keeps its fixed thin arc to the sidewalk (the
# cracked housing is jammed — it does not turn).
#
# Draft 5 (2026-12-18, the Deck: "not all sprinklers are rotating and
# resetting position", screenshots of square drops): every impact head
# was stepping and swinging back (a headless probe logged all twenty),
# but the prelude's sprinkler frame showed only the Miller head — the one
# the text jams — and its arc flew INTO the lawn: the jet's -Z is the
# house on the north side. The arc is now aimed at the stripe it etched
# (Sidewalk_Etch_Stripe, "a thin surgical arc that reaches the
# sidewalk"), launched at the angle that lands it there. The drops were
# 5 cm squares: a particle billboard drops its scale unless told to keep
# it, so scale_amount never applied and every drop drew as the full
# untextured quad. They are round soft drops now, sized in metres.
#
# Draft 6 (2026-12-18): THE LINE TURNS THEM ON. They ran whenever the set
# loaded — at the prelude's first frame, before "The sprinkler systems on
# Meadowlark Circle come on at 6:12", and on through "At 6:28, the
# sprinklers … finish their cycle". In the VN they now wait for the scene's
# [fx:sprinklers on] (GameEngine._cue_fx): the lots come on west to east,
# the Miller head last; [fx:sprinklers off] ends the cycle, the cracked
# head sputtering once before it goes still. A set loaded after the cue
# (a cut back to the street) finds them already running. Off the VN (no
# "vn_fx_state" meta) they run from load, as before.
#
# Attach to a Node3D in the locale .tscn. On _ready it walks the scene
# for MeshInstance3Ds named Sprinkler_Head_* / Miller_Cracked_Head and
# parents the emitters at each. CPU particles so the Compatibility
# renderer never has a say. World geometry, not HUD: F4 leaves it alone.
# ════════════════════════════════════════════════════════════════
extends Node3D

const TICK_SECONDS: float = 0.16       # one "chug"
const STEP_DEG: float = 6.0            # how far the arm advances per chug
const RETURN_DEG_PER_S: float = 140.0  # the fast swing back
const JET_SPEED: float = 7.0           # m/s · ~3.7 m throw at 24° up
const JET_ELEV_DEG: float = 24.0
const ARC_SPEED: float = 4.2           # the cracked head's thin arc
const ARC_TARGET: String = "Sidewalk_Etch_Stripe"   # where its arc lands
const LOT_STAGGER: float = 2.0         # s between lots coming on (the line tells them in turn)
const WATER: Color = Color(0.86, 0.92, 0.98, 0.55)
const WATER_ARC: Color = Color(0.95, 0.98, 1.0, 0.95)
# the sound of it: three impact heads out of phase over the spray's hiss,
# rendered by tools/audio/sprinkler_chug.py as a seamless 8 s loop
const CHUG_PATH: String = "res://assets/audio/sfx/env/sprinkler_chug_loop.wav"
const CHUG_DB: float = -13.0

class Head:
	var jet: CPUParticles3D
	var mist: CPUParticles3D
	var arm: MeshInstance3D
	var a0: float = 0.0
	var a1: float = 0.0
	var angle: float = 0.0
	var returning: bool = false
	var tick_t: float = 0.0
	var start_at: float = 0.0
	var started: bool = false

var _heads: Array[Head] = []
var _t: float = 0.0
var _chug: AudioStreamPlayer = null
var _running: bool = false
var _seq_t0: float = 0.0               # when the cycle began
var _arc: CPUParticles3D = null        # the Miller head's jammed arc
var _arc_at: float = 0.0               # its turn in the sequence (after the last lot)
var _arc_on: bool = false
var _ready_done: bool = false
var _pending: String = ""              # a cue that came before the heads were found


func _ready() -> void:
	add_to_group("vn_fx")
	# The glb's meshes arrive with the parent; wait one frame so the
	# instance tree is complete before walking it.
	await get_tree().process_frame
	var root: Node = get_parent()
	if root == null:
		return
	var found: Array[MeshInstance3D] = []
	_collect(root, found)
	# lots west → east for the sequence (godot x ascending) — by the
	# meshes' CENTRES: the builder bakes every part at the origin, so
	# global_position.x was 0 for all of them and the lots came on in
	# whatever order the glb listed them (2026-12-18)
	found.sort_custom(func(a: MeshInstance3D, b: MeshInstance3D) -> bool:
		return (a.global_transform * a.get_aabb().get_center()).x \
			< (b.global_transform * b.get_aabb().get_center()).x)
	var lot_order: Dictionary = {}
	for mi in found:
		var centre: Vector3 = mi.global_transform * mi.get_aabb().get_center()
		var nm: String = String(mi.name)
		if nm.begins_with("Miller_Cracked"):
			var arc: CPUParticles3D = _make_jet(true)
			add_child(arc)
			arc.global_position = centre + Vector3(0.0, 0.04, 0.0)
			_aim_at_stripe(arc, root)
			arc.emitting = false
			_arc = arc
			continue
		var h: Head = Head.new()
		var parts: PackedStringArray = nm.split("_")
		# Sprinkler_Head_<lot>_<k>_a<from>_<to>
		var lot: String = parts[2] if parts.size() > 2 else "0"
		if not lot_order.has(lot):
			lot_order[lot] = lot_order.size()
		var lot_i: int = int(lot_order[lot])
		h.a0 = 0.0
		h.a1 = 90.0
		for i in range(parts.size()):
			if parts[i].begins_with("a") and parts[i].substr(1).is_valid_int() and i + 1 < parts.size():
				h.a0 = float(parts[i].substr(1).to_int())
				h.a1 = float(parts[i + 1].to_int())
		h.angle = h.a0
		h.start_at = float(lot_i) * LOT_STAGGER
		h.jet = _make_jet(false)
		h.mist = _make_mist()
		h.arm = _make_arm()
		add_child(h.jet)
		add_child(h.mist)
		add_child(h.arm)
		var nozzle: Vector3 = centre + Vector3(0.0, 0.06, 0.0)
		h.jet.global_position = nozzle
		h.mist.global_position = nozzle
		h.arm.global_position = nozzle
		h.jet.emitting = false
		h.mist.emitting = false
		_aim(h)
		_heads.append(h)
	if not _heads.is_empty() and ResourceLoader.exists(CHUG_PATH):
		var st: AudioStreamWAV = load(CHUG_PATH) as AudioStreamWAV
		if st != null:
			st.loop_mode = AudioStreamWAV.LOOP_FORWARD
			st.loop_begin = 0
			st.loop_end = int(st.get_length() * float(st.mix_rate))
			_chug = AudioStreamPlayer.new()
			_chug.name = "Sprinkler_Chug"
			_chug.stream = st
			_chug.volume_db = CHUG_DB
			if AudioServer.get_bus_index("SFX") >= 0:
				_chug.bus = "SFX"
			add_child(_chug)
	# the Miller head comes on after the last lot ("Then 1428, which is the
	# Miller house")
	var last_at: float = 0.0
	for h in _heads:
		last_at = maxf(last_at, h.start_at)
	_arc_at = last_at + LOT_STAGGER
	_ready_done = true
	if not Engine.has_meta("vn_fx_state"):
		_begin(false)                     # off the VN: the cycle runs from load
	elif _pending != "":
		on_fx_cue("sprinklers", _pending)
	else:
		var st: Dictionary = Engine.get_meta("vn_fx_state", {})
		if String(st.get("sprinklers", "")) == "on":
			_begin(true)                  # cued before this set loaded: already running


## GameEngine's [fx:] cue (group "vn_fx").
func on_fx_cue(fx_name: String, state: String) -> void:
	if fx_name != "sprinklers":
		return
	if not _ready_done:
		_pending = state
		return
	if state == "on":
		if not _running:
			_begin(false)
	elif state == "off":
		_end_cycle()


## Start the cycle: lot by lot from now, or (`all_now`) every head already on.
func _begin(all_now: bool) -> void:
	_running = true
	_seq_t0 = _t - (1000.0 if all_now else 0.0)
	for h in _heads:
		h.started = false


## 6:28: "the sprinklers … finish their cycle. The cracked head on the
## Miller lawn sputters once and goes still, leaving a last thin arc of
## water that catches the early light for a moment and then falls."
## The drops in the air finish their fall; nothing new is thrown.
func _end_cycle() -> void:
	_running = false
	for h in _heads:
		h.started = false
		h.returning = false
		h.jet.emitting = false
		h.mist.emitting = false
	if _chug != null and _chug.playing:
		var tw: Tween = create_tween()
		tw.tween_property(_chug, "volume_db", -60.0, 1.2)
		tw.tween_callback(_chug.stop)
		tw.tween_callback(func() -> void: _chug.volume_db = CHUG_DB)
	if _arc != null and _arc_on:
		_arc_on = false
		var arc: CPUParticles3D = _arc
		var sp: Tween = create_tween()
		sp.tween_callback(func() -> void: arc.emitting = false)
		sp.tween_interval(0.35)
		sp.tween_callback(func() -> void: arc.emitting = true)      # the sputter
		sp.tween_interval(0.22)
		sp.tween_callback(func() -> void: arc.emitting = false)     # still


# The cracked head's arc lands on the stripe it has etched: find the
# stripe, and launch at the (low) angle whose range is that distance.
func _aim_at_stripe(arc: CPUParticles3D, root: Node) -> void:
	var stripe: Node = root.find_child(ARC_TARGET, true, false)
	if not (stripe is MeshInstance3D):
		return
	var smi: MeshInstance3D = stripe as MeshInstance3D
	var land: Vector3 = smi.global_transform * smi.get_aabb().get_center()
	var flat: Vector3 = Vector3(land.x - arc.global_position.x, 0.0, land.z - arc.global_position.z)
	var dist: float = flat.length()
	if dist < 0.2:
		return
	# range on level ground R = v^2 sin(2e) / g; the low root, clamped
	var s2: float = clampf(dist * 9.8 / (ARC_SPEED * ARC_SPEED), 0.05, 1.0)
	var elev: float = 0.5 * asin(s2)
	var hdir: Vector3 = flat / dist
	arc.direction = Vector3(hdir.x * cos(elev), sin(elev), hdir.z * cos(elev))


func _collect(node: Node, acc: Array[MeshInstance3D]) -> void:
	if node is MeshInstance3D:
		var nm: String = node.name
		if nm.begins_with("Sprinkler_Head") or nm.begins_with("Miller_Cracked_Head"):
			acc.append(node as MeshInstance3D)
	for child in node.get_children():
		_collect(child, acc)


# builder heading (deg, CCW from +X in the builder's x/y) → godot direction
func _heading(deg: float, elev_deg: float) -> Vector3:
	var a: float = deg_to_rad(deg)
	var e: float = deg_to_rad(elev_deg)
	return Vector3(cos(a) * cos(e), sin(e), -sin(a) * cos(e))


func _aim(h: Head) -> void:
	h.jet.direction = _heading(h.angle, JET_ELEV_DEG)
	h.mist.direction = _heading(h.angle, 40.0)
	# the arm points along the jet (godot yaw: +X rotated by the heading)
	h.arm.rotation = Vector3(0.0, deg_to_rad(h.angle), 0.0)


static var _drop_tex: GradientTexture2D = null


# a round drop, soft at the rim (no square corners for the edge pass to ink)
func _drop_texture() -> GradientTexture2D:
	if _drop_tex != null:
		return _drop_tex
	var g: Gradient = Gradient.new()
	# a long soft falloff: overlapping drops make one plume, and a plume
	# with no hard rim gives the painted pass's ink nothing to outline
	g.set_color(0, Color(1.0, 1.0, 1.0, 0.75))
	g.set_color(1, Color(1.0, 1.0, 1.0, 0.0))
	g.add_point(0.4, Color(1.0, 1.0, 1.0, 0.32))
	var t: GradientTexture2D = GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 32
	t.height = 32
	_drop_tex = t
	return t


# size: the drop's diameter in metres at scale 1 (scale_amount varies it)
func _water_mesh(size: float) -> QuadMesh:
	var quad: QuadMesh = QuadMesh.new()
	quad.size = Vector2(size, size)
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.billboard_keep_scale = true
	mat.vertex_color_use_as_albedo = true
	mat.albedo_color = Color(0.94, 0.97, 1.0, 0.85)
	mat.albedo_texture = _drop_texture()
	quad.material = mat
	return quad


func _make_jet(is_cracked: bool) -> CPUParticles3D:
	var p: CPUParticles3D = CPUParticles3D.new()
	p.name = "Spray_Arc" if is_cracked else "Spray_Jet"
	# a lifetime just past the landing: the old 1.25-1.4 s spent more than
	# half of every jet's drops falling on under the lawn, unseen
	p.amount = 240 if is_cracked else 200
	p.lifetime = 0.55 if is_cracked else 0.7
	p.local_coords = false
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINT
	# the cracked head's arc goes to the sidewalk (+Z godot on the north
	# lots; _aim_at_stripe puts it on the stripe when the stripe is there)
	p.direction = Vector3(-0.4, 0.5, 0.77) if is_cracked else Vector3(1.0, 0.45, 0.0)
	p.spread = 1.0 if is_cracked else 2.5     # the crack's arc is surgical: one line
	var v: float = ARC_SPEED if is_cracked else JET_SPEED
	p.initial_velocity_min = v * 0.94
	p.initial_velocity_max = v * 1.04
	p.gravity = Vector3(0.0, -9.8, 0.0)
	p.scale_amount_min = 0.7
	p.scale_amount_max = 1.3
	# the cracked head's arc is one thin bright line "that catches the early light"
	p.color = WATER_ARC if is_cracked else WATER
	p.mesh = _water_mesh(0.04 if is_cracked else 0.11)
	return p


func _make_mist() -> CPUParticles3D:
	# the break-up at the nozzle: the impact arm knocks the jet apart
	var p: CPUParticles3D = CPUParticles3D.new()
	p.name = "Spray_Mist"
	p.amount = 60
	p.lifetime = 0.6
	p.local_coords = false
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_POINT
	p.spread = 22.0
	p.initial_velocity_min = 1.6
	p.initial_velocity_max = 2.8
	p.gravity = Vector3(0.0, -9.8, 0.0)
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.2
	p.color = WATER
	p.mesh = _water_mesh(0.09)
	return p


func _make_arm() -> MeshInstance3D:
	# the swinging impact arm: a short dark bar along the jet's heading
	var mi: MeshInstance3D = MeshInstance3D.new()
	mi.name = "Impact_Arm"
	var box: BoxMesh = BoxMesh.new()
	box.size = Vector3(0.14, 0.014, 0.018)
	var mat: StandardMaterial3D = StandardMaterial3D.new()
	mat.albedo_color = Color(0.22, 0.24, 0.22, 1.0)
	box.material = mat
	mi.mesh = box
	return mi


func _process(delta: float) -> void:
	_t += delta
	if not _running:
		return                            # the cycle has not begun (or is over)
	var run_t: float = _t - _seq_t0
	if _arc != null and not _arc_on and run_t >= _arc_at:
		_arc_on = true
		_arc.emitting = true
	for h in _heads:
		if not h.started:
			if run_t < h.start_at:
				continue
			h.started = true
			h.jet.emitting = true
			h.mist.emitting = true
			if _chug != null and not _chug.playing:
				_chug.play()
		if h.returning:
			h.angle -= RETURN_DEG_PER_S * delta
			if h.angle <= h.a0:
				h.angle = h.a0
				h.returning = false
				h.tick_t = 0.0
			_aim(h)
			continue
		h.tick_t += delta
		if h.tick_t >= TICK_SECONDS:
			h.tick_t -= TICK_SECONDS
			h.angle += STEP_DEG
			if h.angle >= h.a1:
				h.angle = h.a1
				h.returning = true
			_aim(h)
			# the arm's kick: a quick sideways flick on each chug
			h.arm.rotation.y += deg_to_rad(9.0)
		elif h.tick_t > TICK_SECONDS * 0.35:
			h.arm.rotation.y = deg_to_rad(h.angle)
