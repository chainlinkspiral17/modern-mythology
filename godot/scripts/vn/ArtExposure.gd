extends Node
## ART EXPOSURE (2026-12-18). The user, over screenshots of the Missing
## Link's laminated menu burnt to a white card: "lighting is a mess,
## especially on 'look' washed out imagery."
##
## A generated picture (HeroArt) is lit like any wall, and lights itself a
## little on top (ART_SELF_LIGHT, so a dim room does not turn it to mud).
## The rooms use a linear tonemapper: whatever sums past 1.0 is white, and
## past 0.95 it blooms. The box stand-ins are mid-tone flats and never got
## there; a PAGE is 0.9 white, and under a counter lamp a metre away it
## clipped and haloed — measured on the Missing Link's look frames: 7 of 10
## burnt over 5 % of the picture (up to 21 %), against 1 of 492 frames
## rendered without pictures.
##
## This node, a child of the room, EXPOSES each picture for the light that
## falls on it. A few times a second it sums that light at the picture —
## the room's ambient and every Light3D by Godot's own falloff, as they are
## NOW (the mood's lighting presets move them) — and scales the picture's
## lit share so its bright end (the 90th percentile of its own image) lands
## at CAP: a white page reads as paper with its type on it, and a dark
## picture is left alone. Shadows are not traced, so the sum is an upper
## bound: a picture in shade is exposed a touch under, never over.

## All of this is in LINEAR light, where the renderer adds its lights up
## (checked in this renderer: a white quad under a directional light of
## energy 0.5 reads 0.50 linear, an omni of 1.0 at 2 m in a 5 m range 0.47,
## ambient 0.5 reads 0.50). 0.80 linear is 0.91 on the screen.
const HeroArtScript := preload("res://scripts/vn/HeroArt.gd")
const CAP: float = 0.80            # where a picture's bright end lands
const CAP_GLOW: float = 0.92       # a screen, a neon sign: just under white, so it glows and keeps its picture
const K_MIN: float = 0.30          # the lit share never falls under this
const GLOW_MIN: float = 0.40       # … nor a glowing picture's own light under this share of what was authored
const PERIOD_S: float = 0.25
const EASE_PER_S: float = 2.5      # the lit share moves this fast toward its target

var _t: float = 0.0
var _lights: Array[Light3D] = []
var _lights_t: float = 99.0
var _env: Environment = null
## ART_EXPO_DEBUG=1 in the environment prints each picture's numbers every two seconds
var _debug: bool = OS.has_environment("ART_EXPO_DEBUG")


func _process(delta: float) -> void:
	_t += delta
	_lights_t += delta
	if _t < PERIOD_S:
		return
	var step: float = _t
	_t = 0.0
	var room: Node = get_parent()
	if room == null:
		return
	if _lights_t >= 2.0:
		_lights_t = 0.0
		_lights.clear()
		for n: Node in room.find_children("*", "Light3D", true, false):
			_lights.append(n as Light3D)
		_env = null
		for n: Node in room.find_children("*", "WorldEnvironment", true, false):
			_env = (n as WorldEnvironment).environment
			break
	var ambient: float = 0.0
	if _env != null:
		var ac: Color = _env.ambient_light_color
		ambient = _env.ambient_light_energy * maxf(ac.r, maxf(ac.g, ac.b))
	for qv: Node in room.get_children():
		var quad: MeshInstance3D = qv as MeshInstance3D
		if quad == null or not quad.has_meta("art_hi") or not quad.is_visible_in_tree():
			continue
		var mat: StandardMaterial3D = (quad.mesh as QuadMesh).material as StandardMaterial3D
		if mat == null:
			continue
		var hi: float = maxf(float(quad.get_meta("art_hi")), 0.03)      # linear
		var self_light: float = float(quad.get_meta("art_self"))
		var glows: bool = bool(quad.get_meta("art_glow"))
		var e: float = maxf(ambient + _light_at(quad.global_position, quad.global_transform.basis.z.normalized()), 0.05)
		var cap: float = CAP_GLOW if glows else CAP
		var want: float = clampf((cap / hi - self_light) / e, K_MIN, 1.0)
		if glows:
			# a screen in a bright room: the room's light on it comes down
			# first, then (only if that is not enough) its own light a little
			var own: float = clampf(cap / hi - want * e, self_light * GLOW_MIN, self_light)
			var own_now: float = float(quad.get_meta("art_own_now", self_light))
			if not is_equal_approx(own_now, own):
				own_now = move_toward(own_now, own, EASE_PER_S * step) if quad.has_meta("art_exposed") else own
				quad.set_meta("art_own_now", own_now)
				mat.emission_energy_multiplier = HeroArtScript.own_light_energy(own_now)
		# the lit share is a LINEAR factor; a material's albedo colour is
		# sRGB (0.30 written plainly is 0.07 of the light: the first draft
		# of this did that, and every exposed picture came out a third
		# darker than asked)
		var now: float = mat.albedo_color.srgb_to_linear().r
		var k: float = move_toward(now, want, EASE_PER_S * step) if quad.has_meta("art_exposed") else want
		quad.set_meta("art_exposed", true)
		if _debug and _lights_t == 0.0:
			print("[ArtExposure] %s · bright end %.2f · own light %.2f · ambient %.2f · light %.2f · lit share %.2f"
				% [quad.name, hi, self_light, ambient, e, want])
		if not is_equal_approx(k, now):
			var enc: Color = Color(k, k, k).linear_to_srgb()
			mat.albedo_color = Color(enc.r, enc.g, enc.b, mat.albedo_color.a)


## The direct light reaching a surface at `p` facing `n`, as a multiple of
## what makes a white lambert surface 1.0 (Godot's own energies and falloff;
## the brightest channel, since that is the one that clips).
func _light_at(p: Vector3, n: Vector3) -> float:
	var sum: float = 0.0
	for l: Light3D in _lights:
		if l == null or not is_instance_valid(l) or not l.is_visible_in_tree() or l.light_energy <= 0.0:
			continue
		var c: Color = l.light_color
		var power: float = l.light_energy * maxf(c.r, maxf(c.g, c.b))
		if l is DirectionalLight3D:
			sum += power * maxf(0.0, n.dot(l.global_transform.basis.z.normalized()))
			continue
		var to_l: Vector3 = l.global_position - p
		var d: float = to_l.length()
		var reach: float = 0.0
		var decay: float = 1.0
		if l is OmniLight3D:
			reach = (l as OmniLight3D).omni_range
			decay = (l as OmniLight3D).omni_attenuation
		elif l is SpotLight3D:
			var sp: SpotLight3D = l as SpotLight3D
			reach = sp.spot_range
			decay = sp.spot_attenuation
			# outside the cone it does not light the picture at all
			var axis: Vector3 = -sp.global_transform.basis.z.normalized()
			if d > 0.0001 and axis.dot(-to_l / d) < cos(deg_to_rad(sp.spot_angle)):
				continue
		if reach <= 0.0 or d >= reach:
			continue
		# the renderer's falloff: (1 - (d / range)^4)^2 * d^-decay
		var nd: float = d / reach
		nd *= nd
		nd *= nd
		nd = maxf(1.0 - nd, 0.0)
		var atten: float = nd * nd * pow(maxf(d, 0.0001), -decay)
		sum += power * atten * maxf(0.0, n.dot(to_l / maxf(d, 0.0001)))
	return sum
