extends Node3D
## StageOutlook — what lies outside a window, from the one painting that looks
## out of it (tools/splat/outlook.py; draft 1, 2026-12-25). The picture is laid
## over the ground and over the far side of the street as seen from where it was
## painted, so it moves as a street does when the camera goes to and fro. Past
## its edges it goes on mirrored.
##   "outlook": {"picture", "eye": [x,y,z], "panes": [u0,v0,u1,v1], "ground": -3.4, "far": 36, "past": -5.72, optional "gain": [r,g,b], "sat" and "curve"}
##   a window in another wall: "turn" (radians left of north) and "cut": [x0,y0,z0,x1,y1,z1], the set's own outside, in place of "past"
## The set's own outside past `past` is cut away (SplatStage.recut).

const SHADER := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled;
uniform sampler2D picture : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 eye;
uniform float curve = 2.2;
uniform vec4 panes;
uniform vec3 in_gain = vec3(1.0);
uniform float in_sat = 1.0;
uniform vec3 out_gain = vec3(1.0);
uniform float out_sat = 1.0;
uniform vec3 out_lift = vec3(0.0);
varying vec3 at;
void vertex() { at = VERTEX; }
float back(float x) { x = mod(x, 2.0); return x > 1.0 ? 2.0 - x : x; }
void fragment() {
	vec3 d = at - eye;
	vec2 p = d.xy / max(-d.z, 0.01);
	vec2 q = (p - panes.xy) / (panes.zw - panes.xy);
	vec2 g = vec2(dFdx(q.x), dFdy(q.y));
	vec3 r = textureGrad(picture, vec2(back(q.x), 1.0 - back(q.y)), vec2(g.x, 0.0), vec2(0.0, g.y)).rgb;
	r = pow(r, vec3(curve));
	float grey = dot(r, vec3(0.30, 0.59, 0.11));
	ALBEDO = mix(vec3(grey), r, out_sat) * out_gain + out_lift;
}
"""
var mat := ShaderMaterial.new()


func open(d: Dictionary) -> bool:
	var img := Image.load_from_file(ProjectSettings.globalize_path(String(d["picture"])))
	if img == null:
		return false
	img.generate_mipmaps()
	mat.shader = Shader.new()
	mat.shader.code = SHADER
	mat.set_shader_parameter("picture", ImageTexture.create_from_image(img))
	var eye := Vector3(d["eye"][0], d["eye"][1], d["eye"][2])
	var low := float(d.get("ground", -3.4))
	if d.has("turn"):                 # a window in another wall than the north one: how far left of north it looks, in radians
		position = eye
		rotation.y = float(d["turn"])
		low -= eye.y
		eye = Vector3.ZERO
	mat.set_shader_parameter("eye", eye)
	mat.set_shader_parameter("panes", Vector4(d["panes"][0], d["panes"][1], d["panes"][2], d["panes"][3]))
	if d.has("gain"):                 # a room whose hour stands still: how bright and how strong in colour its outside is
		mat.set_shader_parameter("out_gain", Vector3(d["gain"][0], d["gain"][1], d["gain"][2]))
		mat.set_shader_parameter("curve", float(d.get("curve", 2.2)))
		mat.set_shader_parameter("out_sat", float(d.get("sat", 1.0)))
	var far := float(d.get("far", 36.0))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 48
	for i in n:
		var a := (float(i) / n - 0.5) * PI * 0.97
		var b := (float(i + 1) / n - 0.5) * PI * 0.97
		var p := Vector3(sin(a), 0, -cos(a)) * far + Vector3(eye.x, low, eye.z)
		var q := Vector3(sin(b), 0, -cos(b)) * far + Vector3(eye.x, low, eye.z)
		var up := Vector3(0, far * 2.0, 0)
		var near := Vector3(eye.x, low, eye.z)
		for v: Vector3 in [p, q, q + up, p, q + up, p + up, near, q, p]:
			st.add_vertex(v)
	var mi := MeshInstance3D.new()
	mi.mesh = st.commit()
	mi.material_override = mat
	mi.extra_cull_margin = 100.0
	add_child(mi)
	return true
