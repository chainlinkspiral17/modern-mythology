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
## falls on it. A few pictures a frame, in turn, it sums that light at the picture —
## the room's ambient and every Light3D by Godot's own falloff, as they are
## NOW (the mood's lighting presets move them) — and scales the picture's
## lit share so its bright end (the 90th percentile of its own image) lands
## at CAP: a white page reads as paper with its type on it, and a dark
## picture is left alone. Shadows are not traced, so the sum is an upper
## bound: a picture in shade is exposed a touch under, never over.

## HOW THIS RENDERER ADDS LIGHT UP (measured in it, 2026-12-17 — the game
## runs gl_compatibility, on the Steam Machine too):
##   · ambient, the picture's own light and every light WITHOUT shadows are
##     summed in linear light and then encoded for the screen (a white quad
##     under a directional light of energy 0.5 reads 0.50 linear, an omni of
##     1.0 at 2 m in a 5 m range 0.47, ambient 0.5 reads 0.50);
##   · every light WITH shadows is drawn as a pass of its own, encoded on
##     its own and ADDED ON THE SCREEN. A grey of 0.5 under ambient 0.3 and
##     a shadowed sun reads 0.42 + 0.49 = 0.91 on the screen, where the
##     same two without shadows read 0.63. This is why a sign in daylight
##     burnt out with a lit share the linear sum called safe (the Foxhole's
##     front sign: 73 % white), and no setting turns it off;
##   · a light's colour and the ambient colour are sRGB and are made linear
##     first (ambient (0.42, 0.39, 0.33) x 0.44 arrives as 0.065, not 0.18).
## 0.80 linear is 0.91 on the screen.
const HeroArtScript := preload("res://scripts/vn/HeroArt.gd")
const CAP: float = 0.80            # where a picture's bright end lands
const CAP_GLOW: float = 0.92       # a screen, a neon sign: just under white, so it glows and keeps its picture
const K_MIN: float = 0.20          # the lit share never falls under this
const GLOW_MIN: float = 0.40       # … nor a glowing picture's own light under this share of what was authored
const EASE_PER_S: float = 2.5      # the lit share moves this fast toward its target
## FAR SCENERY UNDER THE SKY. A backlot's own light is daylight it cannot
## get from the rig (a treeline 80 m off, facing away from the sun, in a room
## whose ambient is 0.07). At night that same 0.22 made the forest wall round
## Tem's cabin the brightest thing in the frame at 10:50 PM. Its own light
## is scaled by the sky's brightness against a day sky's (the mean of the
## sky's top and horizon, linear): 1.0 by day and at dusk, about an eighth
## under a night or a storm sky.
const SKY_DAY: float = 0.30
const FAR_MIN: float = 0.12
const PER_FRAME: int = 3           # pictures exposed a frame (all of them once, on the first frame)
const RESCAN_S: float = 2.0        # the room's lights and pictures are listed again this often
## Where on a picture the light is read: a three-by-three grid out to 35 %
## from its centre, and the BRIGHTEST point counts (a menu board under its
## own lamp burnt along the top with the light averaged over it).
const SAMPLES: Array[Vector2] = [Vector2(0, 0), Vector2(-0.35, 0), Vector2(0.35, 0), Vector2(0, -0.35), Vector2(0, 0.35),
	Vector2(-0.35, -0.35), Vector2(0.35, -0.35), Vector2(-0.35, 0.35), Vector2(0.35, 0.35)]

var _lights: Array[Light3D] = []
var _quads: Array[MeshInstance3D] = []
var _scan_t: float = 99.0
var _clock: float = 0.0
var _cursor: int = 0
var _env: Environment = null
var _ambient: Vector3 = Vector3.ZERO
var _room_cap: float = 1.0
var _sky_scale: float = 1.0
## ART_EXPO_DEBUG=<part of a picture's name> prints that picture's numbers
## and every light's share at it (ART_EXPO_DEBUG=1: every picture, one line)
var _debug: bool = OS.has_environment("ART_EXPO_DEBUG")
var _debug_t: float = 99.0


func _process(delta: float) -> void:
	_clock += delta
	_scan_t += delta
	_debug_t += delta
	var room: Node = get_parent()
	if room == null:
		return
	if _scan_t >= RESCAN_S:
		_scan_t = 0.0
		_lights.clear()
		for n: Node in room.find_children("*", "Light3D", true, false):
			_lights.append(n as Light3D)
		_quads.clear()
		for qv: Node in room.get_children():
			var q: MeshInstance3D = qv as MeshInstance3D
			if q != null and q.has_meta("art_hi") and q.mesh is QuadMesh:
				_quads.append(q)
		_env = null
		for n: Node in room.find_children("*", "WorldEnvironment", true, false):
			_env = (n as WorldEnvironment).environment
			break
	if _quads.is_empty():
		return
	# THE ROOM'S OWN HEADROOM. What the room does to the picture AFTER the
	# light: its brightness adjustment, the bloom it lays over everything,
	# and the glow that takes whatever passes its threshold and adds 2.4
	# times it back. The New Auburn road blooms from 0.80 and lifts 6 %;
	# a sign exposed to 0.80 there was over the line before it was drawn.
	_ambient = Vector3.ZERO
	_room_cap = 1.0
	_sky_scale = 1.0
	if _env != null:
		if _env.background_mode == Environment.BG_SKY and _env.sky != null and _env.sky.sky_material is ProceduralSkyMaterial:
			var sm: ProceduralSkyMaterial = _env.sky.sky_material as ProceduralSkyMaterial
			var sky: float = 0.5 * (sm.sky_top_color.srgb_to_linear().get_luminance() + sm.sky_horizon_color.srgb_to_linear().get_luminance())
			_sky_scale = clampf(sky / SKY_DAY, FAR_MIN, 1.0)
		var ac: Color = _env.ambient_light_color.srgb_to_linear()
		_ambient = Vector3(ac.r, ac.g, ac.b) * _env.ambient_light_energy
		var lift: float = 1.0
		if _env.adjustment_enabled:
			lift *= maxf(_env.adjustment_brightness, 1.0) * maxf(_env.adjustment_contrast, 1.0)
		if _env.glow_enabled:
			lift *= 1.0 + _env.glow_bloom * _env.glow_intensity
			_room_cap = minf(_room_cap, _env.glow_hdr_threshold * 0.92)
		_room_cap /= lift
	var say: bool = _debug and _debug_t >= 2.0
	if say:
		_debug_t = 0.0
	# a few pictures a frame, in turn (a room of thirty pictures and thirty
	# lights summed all at once was a hitch four times a second); a picture
	# not exposed yet is done at once, so none is ever SEEN unexposed
	var budget: int = PER_FRAME
	var first: int = _cursor
	for i in _quads.size():
		var quad: MeshInstance3D = _quads[(first + i) % _quads.size()]
		if not is_instance_valid(quad) or not quad.is_visible_in_tree():
			continue
		var fresh: bool = not quad.has_meta("art_exposed")
		if not fresh and not say:
			if budget <= 0:
				continue
			budget -= 1
			if budget == 0:
				_cursor = (first + i + 1) % _quads.size()
		_expose(quad, fresh, say)


func _expose(quad: MeshInstance3D, fresh: bool, say: bool) -> void:
	var mat: StandardMaterial3D = (quad.mesh as QuadMesh).material as StandardMaterial3D
	if mat == null:
		return
	var step: float = _clock - float(quad.get_meta("art_t", _clock))
	quad.set_meta("art_t", _clock)
	var hi: float = maxf(float(quad.get_meta("art_hi")), 0.03)      # linear
	var self_light: float = float(quad.get_meta("art_self"))
	if bool(quad.get_meta("art_far", false)):
		self_light *= _sky_scale
	var glows: bool = bool(quad.get_meta("art_glow"))
	# the light on it: what is summed with the ambient (`base`), and each
	# shadow-casting light's own pass
	var passes: Array[Vector3] = []
	var base: Vector3 = _ambient + _light_on(quad, passes)
	var top: float = _enc(minf(CAP_GLOW if glows else CAP, _room_cap))
	# A PLAIN PICTURE (paper, paint, a board) gives its own light up first:
	# that light is there so a dim room does not turn it to mud, and where
	# the room lights it the room's light is the better one (it falls off,
	# it takes a shadow). Only then does its lit share come down. A GLOWING
	# one (a screen, a neon sign) is the other way round: the room's light
	# on it comes down first, and its own light only if that is not enough,
	# never under GLOW_MIN of what was authored. The screen value only
	# rises with either: bisect.
	var want: float = 1.0
	var own: float = self_light
	if _shown(hi, 1.0, own, base, passes) > top:
		if glows:
			want = _most_share(hi, own, base, passes, top)
			if _shown(hi, want, own, base, passes) > top:
				own = _most_own(hi, want, self_light * GLOW_MIN, self_light, base, passes, top)
		elif _shown(hi, 1.0, 0.0, base, passes) > top:
			own = 0.0
			want = _most_share(hi, 0.0, base, passes, top)
		else:
			own = _most_own(hi, 1.0, 0.0, self_light, base, passes, top)
	var own_now: float = float(quad.get_meta("art_own_now", float(quad.get_meta("art_self"))))   # what the material holds
	if not is_equal_approx(own_now, own):
		own_now = own if fresh else move_toward(own_now, own, EASE_PER_S * step)
		quad.set_meta("art_own_now", own_now)
		mat.emission_energy_multiplier = HeroArtScript.own_light_energy(own_now)
	# the lit share is a LINEAR factor; a material's albedo colour is sRGB
	# (0.30 written plainly is 0.07 of the light: the first draft of this
	# did that, and every exposed picture came out a third darker than asked)
	var now: float = mat.albedo_color.srgb_to_linear().r
	var k: float = want if fresh else move_toward(now, want, EASE_PER_S * step)
	quad.set_meta("art_exposed", true)
	if say:
		var which: String = OS.get_environment("ART_EXPO_DEBUG")
		if which.length() > 1 and String(quad.name).contains(which):
			for l: Light3D in _lights:
				var part: Vector3 = _one_light(l, quad)
				if part.length() > 0.004:
					print("[ArtExposure]    %-44s %s energy %.2f · reaches it as %.2f%s" % [l.name, l.get_class(), l.light_energy,
						maxf(part.x, maxf(part.y, part.z)), " · a pass of its own (shadows)" if l.shadow_enabled else ""])
		if which.length() <= 1 or String(quad.name).contains(which):
			print("[ArtExposure] %s · bright end %.2f · own light %.2f of %.2f · summed light %.2f · %d shadowed pass(es) · lit share %.2f · on screen %.2f"
				% [quad.name, hi, own, self_light, maxf(base.x, maxf(base.y, base.z)), passes.size(), want, _shown(hi, want, own, base, passes)])
	if not is_equal_approx(k, now):
		var enc: Color = Color(k, k, k).linear_to_srgb()
		mat.albedo_color = Color(enc.r, enc.g, enc.b, mat.albedo_color.a)


## The largest lit share (K_MIN at least) that keeps the bright end under `top`.
static func _most_share(hi: float, own: float, base: Vector3, passes: Array[Vector3], top: float) -> float:
	var lo: float = K_MIN
	var up: float = 1.0
	for i in 12:
		var mid: float = (lo + up) * 0.5
		if _shown(hi, mid, own, base, passes) > top:
			up = mid
		else:
			lo = mid
	return lo


## The most own light between `least` and `most` that keeps it under `top`.
static func _most_own(hi: float, k: float, least: float, most: float, base: Vector3, passes: Array[Vector3], top: float) -> float:
	var lo: float = least
	var up: float = most
	for i in 10:
		var mid: float = (lo + up) * 0.5
		if _shown(hi, k, mid, base, passes) > top:
			up = mid
		else:
			lo = mid
	return lo


## Linear light to the screen's value (sRGB).
static func _enc(v: float) -> float:
	var c: float = clampf(v, 0.0, 1.0)
	return 1.055 * pow(c, 1.0 / 2.4) - 0.055 if c > 0.0031308 else c * 12.92


## What a picture's bright end `hi` reads ON THE SCREEN at lit share `k`
## with own light `own`: the summed light and the own light in one pass,
## each shadowed light's pass added on top (the brightest channel).
static func _shown(hi: float, k: float, own: float, base: Vector3, passes: Array[Vector3]) -> float:
	var worst: float = 0.0
	for c in 3:
		var v: float = _enc(hi * (k * base[c] + own))
		for p: Vector3 in passes:
			v += _enc(hi * k * p[c])
		worst = maxf(worst, v)
	return worst


## The direct light on a picture from the lights that are summed with the
## ambient; each shadow-casting light that reaches it is appended to
## `passes` instead (it is drawn, and added, on its own).
func _light_on(quad: MeshInstance3D, passes: Array[Vector3]) -> Vector3:
	var sum: Vector3 = Vector3.ZERO
	for l: Light3D in _lights:
		var part: Vector3 = _one_light(l, quad)
		if part == Vector3.ZERO:
			continue
		if l.shadow_enabled:
			passes.append(part)
		else:
			sum += part
	return sum


## One light's share on a picture (linear RGB, a multiple of what makes a
## white lambert surface 1.0): its brightest point of SAMPLES across it.
func _one_light(l: Light3D, quad: MeshInstance3D) -> Vector3:
	if l == null or not is_instance_valid(l) or not l.is_visible_in_tree() or l.light_energy <= 0.0:
		return Vector3.ZERO
	var xf: Transform3D = quad.global_transform
	var n: Vector3 = xf.basis.z.normalized()
	var lc: Color = l.light_color.srgb_to_linear()
	var colour: Vector3 = Vector3(lc.r, lc.g, lc.b) * l.light_energy
	if l is DirectionalLight3D:
		return colour * maxf(0.0, n.dot(l.global_transform.basis.z.normalized()))
	var size: Vector2 = (quad.mesh as QuadMesh).size
	# out of its reach, or behind the picture: nothing (most lights of a
	# room, for most of its pictures)
	var reach: float = (l as OmniLight3D).omni_range if l is OmniLight3D else (l as SpotLight3D).spot_range if l is SpotLight3D else 0.0
	var off: Vector3 = l.global_position - xf.origin
	if off.length() > reach + size.length() * 0.5 or n.dot(off) <= 0.0:
		return Vector3.ZERO
	var got: float = 0.0
	for sp: Vector2 in SAMPLES:
		got = maxf(got, _point_light_at(l, xf * Vector3(sp.x * size.x, sp.y * size.y, 0.0), n))
	return colour * got


## An omni or a spot at one point `p` of a surface facing `n`: the
## renderer's own falloff, (1 - (d / range)^4)^2 * d^-decay, by the cosine.
func _point_light_at(l: Light3D, p: Vector3, n: Vector3) -> float:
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
			return 0.0
	if reach <= 0.0 or d >= reach:
		return 0.0
	var nd: float = d / reach
	nd *= nd
	nd *= nd
	nd = maxf(1.0 - nd, 0.0)
	return nd * nd * pow(maxf(d, 0.0001), -decay) * maxf(0.0, n.dot(to_l / maxf(d, 0.0001)))
