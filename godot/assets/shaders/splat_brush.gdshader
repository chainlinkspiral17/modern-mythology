// splat_brush.gdshader — the last touch on a painted splat (draft 2, 2026-12-24).
// A pane over the picture, drawn after the place and before the people
// (SplatStage.gd), so whatever happens to the room, a face keeps its detail.
//   always   each spot settles to the calmest patch beside it: loose specks go,
//            edges stay, pinholes between splats fill from their neighbours
//   lens     a real lens: what is nearer or farther than `focus` goes soft,
//            lamps out there bloom into discs     (was gauss_blur, flat)
//   trip     aura on the edges of things, colour breathing in the flats, and a
//            ring of light that runs through the room from `source`
//            (was trip_sync; its rules hold: no zoom, no strobe, slow drift)
//   thin     the substrate shows in patches: places where the wall has worn
//            through to the code under it. The letters lie on the surface and
//            run down it, each column at its own pace; the edges crawl and
//            fray. Up to four spots can be named, else islands wander by
//            themselves (was ascii_render, a grid stuck to the glass)
// Andy: "The psychedelic filter or a slight blur/overlay or the substrate
// filter might be neat to revive and improve." / "Substrate works best in
// patches over certain areas, not the whole scene. Give it movement and animation."
shader_type spatial;
render_mode unshaded, depth_test_disabled, depth_draw_never, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform sampler2D deep : hint_depth_texture, repeat_disable, filter_nearest;
uniform float reach = 1.0;        // pixels between the spots it reads
uniform float calm = 90.0;        // how firmly the calmest patch wins
uniform float strength = 1.0;
uniform float lens = 0.0;         // 0 sharp .. 1 a wide-open portrait lens
uniform float focus = 3.0;        // metres
uniform float trip = 0.0;
uniform float ember = 0.0;        // 0 the whole spectrum .. 1 red, violet and black: the stranger's
uniform float ring = 0.0;         // how far the ring has run, metres
uniform vec3 source = vec3(0.0);  // where it all comes from, in the room
uniform float thin = 0.0;
uniform float spread = 30.0;      // islands only this far from `source`, metres
uniform float round_him = 0.0;    // 1: islands gather about `source` as the camera sees it, on whatever is behind
uniform vec4 worn[4];             // the named spots: x y z and how wide, metres; 0 wide is none
uniform float beat = 0.0;         // 0..1, how much is happening right now
uniform float clock = 0.0;        // its own time: a scene can hurry it or slow it down

void vertex() {
	POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0);
}

float hash(vec2 p) { return fract(sin(dot(p, vec2(41.31, 289.17))) * 43758.5453); }
float grey(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

// ten letters, dark to bright, five by five, one bit a dot
float letter(int k, vec2 f) {
	const int set[10] = {0, 4096, 131200, 14336, 459200, 145536, 15255086, 11512810, 15324974, 33080895};
	ivec2 c = ivec2(floor(f * vec2(7.0, 7.0))) - 1;
	if (c.x < 0 || c.y < 0 || c.x > 4 || c.y > 4) { return 0.0; }
	return float((set[clamp(k, 0, 9)] >> (c.y * 5 + c.x)) & 1);
}

void fragment() {
	vec2 one = 1.0 / VIEWPORT_SIZE;
	vec2 at = SCREEN_UV;
	float d0 = textureLod(deep, at, 0.0).r;
	for (int i = 0; i < 4 && d0 < 0.0000001; i++) {        // a pinhole has no place of its own
		d0 = textureLod(deep, at + vec2(float(i % 2) * 2.0 - 1.0, float(i / 2) * 2.0 - 1.0) * 2.0 * one, 0.0).r;
	}
	vec4 v4 = INV_PROJECTION_MATRIX * vec4(vec3(at, d0) * 2.0 - 1.0, 1.0);
	vec3 v = v4.xyz / v4.w;
	float far = d0 < 0.0000001 ? 60.0 : min(length(v), 60.0);
	vec3 place = (INV_VIEW_MATRIX * vec4(v, 1.0)).xyz;
	float t = clock;
	// nothing comes over the whole room evenly: it gathers here and lets go there
	float drift = 0.5 + 0.25 * sin(place.x * 1.1 + t * 0.23 + sin(place.y * 1.7 - t * 0.11) * 1.4) + 0.25 * sin(place.z * 0.9 - t * 0.19 + place.y * 1.3);
	float here = smoothstep(0.62 - 0.55 * beat, 1.05 - 0.45 * beat, drift);

	// ── trip: the flats drift like water under glass, edges hold
	if (trip > 0.0) {
		vec2 w = vec2(sin(place.y * 3.1 + t * 0.31 + place.x * 1.3), cos(place.x * 2.7 - t * 0.27 + place.z * 1.7));
		at += w * one * 5.0 * trip * VIEWPORT_SIZE.y / 720.0;
	}

	// ── the brush
	vec3 c = textureLod(screen, at, 0.0).rgb;
	if (strength > 0.0) {                                  // for splats only: a painted set (painted_set.gdshader) is clean as it is
		vec2 px = reach * one;
		vec3 sum[4] = {vec3(0.0), vec3(0.0), vec3(0.0), vec3(0.0)};
		vec3 sq[4] = {vec3(0.0), vec3(0.0), vec3(0.0), vec3(0.0)};
		float n[4] = {0.0, 0.0, 0.0, 0.0};
		for (int y = -2; y <= 2; y++) {
			for (int x = -2; x <= 2; x++) {
				vec2 uv = at + vec2(float(x), float(y)) * px;
				float w = step(0.0000001, textureLod(deep, uv, 0.0).r);
				vec3 c = textureLod(screen, uv, 0.0).rgb * w;
				vec3 cc = c * c;
				if (x <= 0 && y <= 0) { sum[0] += c; sq[0] += cc; n[0] += w; }
				if (x >= 0 && y <= 0) { sum[1] += c; sq[1] += cc; n[1] += w; }
				if (x <= 0 && y >= 0) { sum[2] += c; sq[2] += cc; n[2] += w; }
				if (x >= 0 && y >= 0) { sum[3] += c; sq[3] += cc; n[3] += w; }
			}
		}
		vec3 all = vec3(0.0);
		float weight = 0.0;
		for (int i = 0; i < 4; i++) {
			if (n[i] < 2.0) { continue; }
			vec3 m = sum[i] / n[i];
			vec3 vv = max(sq[i] / n[i] - m * m, vec3(0.0));
			float w = 1.0 / (1.0 + pow(sqrt(vv.r + vv.g + vv.b) * calm, 4.0));
			all += m * w;
			weight += w;
		}
		if (weight > 0.0) { c = mix(c, all / weight, strength); }
	}

	// ── the lens
	if (lens > 0.0) {
		float soft = lens * 15.0 * abs(far - focus) / max(far, 0.4) * VIEWPORT_SIZE.y / 720.0;
		soft = min(soft, 15.0 * VIEWPORT_SIZE.y / 720.0);
		if (soft > 0.7) {
			vec3 s = vec3(0.0);
			float sw = 0.0;
			float turn = hash(floor(SCREEN_UV * VIEWPORT_SIZE)) * 6.283;
			for (int i = 0; i < 28; i++) {
				float r = sqrt((float(i) + 0.5) / 28.0);
				float a = float(i) * 2.39996 + turn * 0.12;
				vec2 uv = at + vec2(cos(a), sin(a)) * r * soft * one;
				float dd = textureLod(deep, uv, 0.0).r;
				vec4 q = INV_PROJECTION_MATRIX * vec4(vec3(uv, dd) * 2.0 - 1.0, 1.0);
				float there = min(length(q.xyz / q.w), 60.0);
				float ok = step(0.0000001, dd) * (there < far - 0.4 && there > focus - 0.5 && there < focus + 0.5 ? 0.06 : 1.0);      // what is sharp does not bleed out
				vec3 k = textureLod(screen, uv, 0.0).rgb;
				ok *= 1.0 + 5.0 * pow(grey(k), 2.0);
				s += k * ok;
				sw += ok;
			}
			if (sw > 0.0) { c = mix(c, s / sw, smoothstep(0.7, 2.4, soft)); }
		}
	}

	float from = distance(place, source);

	// ── the substrate, where the wall has worn through
	if (thin > 0.0 && d0 > 0.0000001) {
		// how deep into a patch this spot is: below 0 outside, 1 well inside
		float fray = 0.34 * sin(place.x * 7.3 + t * 0.9 + 2.0 * sin(place.y * 5.1 - t * 0.5)) + 0.30 * sin(place.z * 6.1 - t * 0.7 + 1.7 * sin(place.x * 4.3 + t * 0.4)) + 0.22 * sin(place.y * 11.0 + t * 1.3 + place.z * 3.0);
		float deepness = -1.0;
		bool named = false;
		for (int i = 0; i < 4; i++) {
			if (worn[i].w <= 0.0) { continue; }
			named = true;
			float wide = worn[i].w * (0.86 + 0.14 * sin(t * 0.8 + float(i) * 2.1));
			deepness = max(deepness, (1.0 - distance(place, worn[i].xyz) / wide) * 2.2 + fray * 0.55);
		}
		if (!named && round_him > 0.5) {       // Andy, 2026-12-24: "Hints. Not sledgehammers.": a few letters beside him, now and then, and gone
			vec3 eye = INV_VIEW_MATRIX[3].xyz;
			float turn_ = t / 9.0;
			float k_ = floor(turn_);
			float up_ = fract(turn_);
			float shows = smoothstep(0.0, 0.30, up_) * smoothstep(0.80, 0.45, up_) * step(0.40, hash(vec2(k_, 5.0)));
			float side = hash(vec2(k_, 2.0)) < 0.5 ? -1.0 : 1.0;
			vec3 spot = source + INV_VIEW_MATRIX[0].xyz * side * (0.34 + 0.22 * hash(vec2(k_, 3.0))) + INV_VIEW_MATRIX[1].xyz * (0.34 * hash(vec2(k_, 4.0)) - 0.10);
			vec3 ahead = -INV_VIEW_MATRIX[2].xyz;
			vec3 way = place - eye;
			vec3 seen_ = eye + way * dot(source - eye, ahead) / max(dot(way, ahead), 0.05);     // where it stands in the picture, brought to his distance
			deepness = (1.0 - distance(seen_, spot) / 0.24) * 1.1 + fray * 0.22 - (1.0 - shows) * 2.4 - 0.1 * (1.0 - step(0.5, hash(vec2(floor(place.x * 9.0), floor(place.y * 9.0)))));
		} else if (!named) {
			vec3 q = place * 0.85 + vec3(t * 0.045, -t * 0.03, t * 0.038);
			float isle = sin(q.x * 1.9 + 1.3 * sin(q.z * 1.4)) * sin(q.y * 2.3 + 1.1 * sin(q.x * 1.2)) * sin(q.z * 1.7 + 0.9 * sin(q.y * 1.6)) * 2.1;
			vec3 eye = INV_VIEW_MATRIX[3].xyz;
			float beside = length(cross(normalize(place - eye), source - eye)) * 1.9 + 0.3;      // how near his outline it stands in the picture
			float near_ = mix(from, min(from, beside), round_him);
			deepness = (isle - 0.55) * 1.6 + fray * 0.35 - smoothstep(spread * 0.45, spread, near_) * 3.0 + round_him * 0.95 * smoothstep(spread * 0.75, 0.2, near_);
		}
		if (deepness > -0.25) {
			vec3 nn = normalize(cross(dFdx(place), dFdy(place)));
			vec3 an = abs(nn);
			bool flat_ = an.y > max(an.x, an.z);
			float step_ = 0.030 * exp2(floor(log2(max(far, 0.8) / 1.6) + 0.5));
			vec3 ax = flat_ ? vec3(1, 0, 0) : (an.x > an.z ? vec3(0, 0, 1) : vec3(1, 0, 0));
			vec3 ay = flat_ ? vec3(0, 0, 1) : vec3(0, -1, 0);
			vec2 g = vec2(dot(place, ax), dot(place, ay)) / step_;
			if (dot(ax, INV_VIEW_MATRIX[0].xyz) < 0.0) { g.x = -g.x; ax = -ax; }          // readable from this side
			if (flat_ && dot(ay, INV_VIEW_MATRIX[2].xyz) < 0.0) { g.y = -g.y; ay = -ay; }
			g.x *= 1.35;
			float col = floor(g.x);
			float pace = 1.2 + 3.4 * hash(vec2(col, 3.0));
			vec2 run = vec2(g.x, g.y - t * pace);                 // the column runs
			vec2 cell = floor(run);
			vec2 f = fract(run);
			float home = floor(g.y);                              // the tone comes from the place, not the letter
			vec3 mid = place + ay * (0.5 - fract(g.y)) * step_ + ax * (0.5 - f.x) / 1.35 * step_;
			vec4 clip = PROJECTION_MATRIX * VIEW_MATRIX * vec4(mid, 1.0);
			vec3 tone = textureLod(screen, clamp(clip.xy / clip.w * 0.5 + 0.5, vec2(0.0), vec2(1.0)), 0.0).rgb;
			float r = hash(cell + 7.0);
			float flip = floor(t * (0.8 + 2.5 * r) + r * 9.0);
			float bright = pow(clamp(grey(tone) * 1.9, 0.0, 1.0), 0.62);
			// a drop falls down each column with a tail behind it
			float drop = fract(home / 17.0 * (0.7 + 0.6 * hash(vec2(col, 9.0))) - t * pace / 17.0 + hash(vec2(col, 1.0)));
			float head = smoothstep(0.90, 1.0, drop);
			float tail = pow(drop, 2.2);
			int k = int(clamp(bright * 7.0 + 1.6 + hash(cell + flip) * 3.0 - 1.5 + head * 3.0, 1.0, 9.0));
			float ink = letter(k, f);
			vec3 lit = tone * 1.5 + mix(vec3(0.05, 0.30, 0.16), vec3(0.75, 1.0, 0.82), head) * (0.10 + 0.55 * tail);
			vec3 code = tone * (1.0 - 0.28 * ink) + ink * lit * (0.30 + 0.70 * tail);                    // written on the wall: the wall stays
			float broken = hash(vec2(col, home) + floor(t * 2.0 + hash(vec2(home, col)) * 5.0) * 0.37);       // letters at the edge come and go
			float open = smoothstep(-0.10, 0.45, deepness + (broken - 0.5) * 0.7);
			float rim = smoothstep(-0.2, 0.1, deepness) * smoothstep(0.55, 0.15, deepness);
			code += ink * vec3(0.10, 0.55, 0.32) * rim * 0.16;
			c = mix(c, code, open * clamp(thin * 1.8, 0.0, 0.7));
		}
	}

	// ── trip: light on the edges, colour in the flats, the ring through the room
	if (trip > 0.0) {
		float gx = 0.0;
		float gy = 0.0;
		float e = 1.6 * VIEWPORT_SIZE.y / 720.0;
		float l = grey(textureLod(screen, at + vec2(-e, 0.0) * one, 0.0).rgb);
		float rr = grey(textureLod(screen, at + vec2(e, 0.0) * one, 0.0).rgb);
		float u = grey(textureLod(screen, at + vec2(0.0, -e) * one, 0.0).rgb);
		float b = grey(textureLod(screen, at + vec2(0.0, e) * one, 0.0).rgb);
		gx = rr - l;
		gy = b - u;
		vec4 qa = INV_PROJECTION_MATRIX * vec4(vec3(at + vec2(e, 0.0) * one, textureLod(deep, at + vec2(e, 0.0) * one, 0.0).r) * 2.0 - 1.0, 1.0);
		vec4 qb = INV_PROJECTION_MATRIX * vec4(vec3(at + vec2(0.0, e) * one, textureLod(deep, at + vec2(0.0, e) * one, 0.0).r) * 2.0 - 1.0, 1.0);
		float shape = smoothstep(0.05, 0.30, (abs(length(qa.xyz / qa.w) - far) + abs(length(qb.xyz / qb.w) - far)) / max(far, 0.5));
		float line = clamp(smoothstep(0.05, 0.28, length(vec2(gx, gy))) * 0.6 + shape, 0.0, 1.0);
		float along = place.x * 0.23 + place.y * 0.31 - place.z * 0.19 + t * 0.035;
		vec3 aura = 0.5 + 0.5 * cos(6.283 * (along + vec3(0.02, 0.36, 0.62)));
		vec3 coal = mix(vec3(1.0, 0.05, 0.07), vec3(0.46, 0.05, 0.95), 0.5 + 0.5 * cos(6.283 * along * 1.6));
		aura = mix(aura, coal, ember);
		float full = trip * mix(0.45, 1.0, here);
		float wave = exp(-pow((from - ring) * 2.2, 2.0)) * smoothstep(14.0, 4.0, ring);
		c += aura * line * full * (0.20 + 0.25 * beat + 1.1 * wave);
		float g0 = grey(c);
		vec3 wash = 0.5 + 0.5 * cos(6.283 * (along * 1.7 + g0 * 0.6 + vec3(0.55, 0.12, 0.85)));
		c = mix(c, c * (0.62 + wash * 0.95) + wash * 0.030, full * 0.62 * (1.0 - ember));
		if (ember > 0.0) {                                    // the lamps go red, the dark goes violet, the rest goes out
			float s1 = 0.5 + 0.5 * sin(place.x * 1.4 + t * 0.4 + 1.6 * sin(place.y * 1.9 - t * 0.27) + place.z * 0.8);
			vec3 burnt = g0 * mix(vec3(1.55, 0.16, 0.14), vec3(0.62, 0.10, 1.35), s1);
			burnt *= smoothstep(0.02, 0.26 + 0.12 * s1, g0);
			c = mix(c, burnt, full * 1.35 * ember);
		}
		c += aura * wave * full * 0.16;
	}
	ALBEDO = c;
}
