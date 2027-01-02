extends SceneTree
## play_bot.gd — plays a night that is a play without a picture (draft 1, 2027-01-01), to tune it and to test the rules (PlayNight.gd).
##     godot --headless --path godot -s res://tools/gauntlet/play_bot.gd [-- the_blackout 300]
## "careful" feeds them, listens, keeps candles on whoever is uneasy and puts two and two together; "waiter" only ever serves, then turns the
## lights on; "lost" does anything at all. Every line that is named has to exist, and no evening may get stuck.

const Night := preload("res://scripts/gauntlet/PlayNight.gd")
var lines := {}
var used := {}
var bad := 0

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://resources/games/gauntlet_room/%s.json" % (a[0] if a.size() > 0 else "the_blackout")))
	var many := int(a[1]) if a.size() > 1 else 300
	for x: Dictionary in (JSON.parse_string(FileAccess.get_file_as_string("res://resources/scenes/gauntlet/%s.json" % d["script"])) as Dictionary)["nodes"]:
		lines[String(x["key"])] = x
	for k: String in d["open"]:
		used[k] = true
	for who: String in ["careful", "waiter", "lost"]:
		var by := {}
		var outside := {}
		var did := 0
		var said := 0
		var words := 0
		var wins := 0
		var dark := 0
		for s in many:
			var n := Night.new()
			for e: Dictionary in n.begin(d, s, false): used[String(e["line"])] = true
			var k := 0
			while n.over == "" and k < 400:
				k += 1
				var id := _choose(n, who, s * 977 + k)
				var ev := n.act(id)
				if ev.is_empty():
					print("REFUSED ", id, " seed ", s, " at ", n.clock); bad += 1; break
				for e: Dictionary in ev:
					for l: String in _said(e):
						used[l] = true
						said += 1
						if not lines.has(l): print("NO LINE ", l); bad += 1
						else: words += String(lines[l]["text"]).split(" ").size()
				for r: Dictionary in n.rows:
					if r.has("say"):
						used[String(r["say"])] = true
						if not lines.has(String(r["say"])): print("NO LINE ", r["say"]); bad += 1
				bad += _check(n)
			if k >= 400:
				print("never ends, seed ", s, " ", who, " part ", n.part, " clock ", n.clock); bad += 1
			for l: String in n.end_lines:
				used[l] = true
				if not lines.has(l): print("NO LINE ", l); bad += 1
			by[n.over] = int(by.get(n.over, 0)) + 1
			outside[n.hl_end] = int(outside.get(n.hl_end, 0)) + 1
			did += k
			wins += int(n.won > 0)
			dark += n.dark_at
		print("%-8s won %5.1f%%, %.0f things done, dark at %.0f, %.0f lines of %.0f words   %s   outside %s" % [who, 100.0 * wins / many, float(did) / many, float(dark) / many, float(said) / many, float(words) / many, by, outside])
	var never: Array = lines.keys().filter(func(k: String) -> bool: return not used.has(k))
	print("never said: ", never)
	print("the rules hold" if bad == 0 else "%d things wrong" % bad)
	quit(0 if bad == 0 else 1)

func _said(e: Dictionary) -> Array:
	var out: Array = []
	for k: String in ["line", "says"]:
		if String(e.get(k, "")).begins_with("bo_"):
			out.append(e[k])
	for l: Variant in e.get("lines", []):
		out.append(l if l is String else l[1])
	return out

func _check(n: Night) -> int:
	var b := 0
	if n.hands.size() > 3: print("too many hands"); b += 1
	var lit := n.people.values().filter(func(p: Dictionary) -> bool: return p["lit"]).size()
	if n.light and n.candles + lit != int(n.d["candles"]) and n.talking == "": print("candles ", n.candles, " + ", lit); b += 1
	if n.over == "" and n.talking == "":
		for s: String in n.d["spots"]: n.offers(s)
	return b

func _choose(n: Night, who: String, s: int) -> String:
	var can: Array = n.can()
	var h := absi(hash(s))
	if who == "lost":
		return can[h % can.size()]
	if n.talking != "":
		return "reply:%d" % _say(n, who, h)
	# what stands right here
	var here: Array = n.offers().map(func(o: Dictionary) -> String: return o["id"])
	for o: String in ["order:", "add:", "put:", "gift:", "rail", "take:", "light"]:
		for id: String in here:
			if id.begins_with(o) and not (id == "lights"): return id
	if "pour" in here and _wants_coffee(n) > n.hands.filter(func(q: Dictionary) -> bool: return q["item"] == "coffee").size():
		return "pour"
	if n.clock > 150 and n.part == 4: return "lights" if "lights" in here else _go(n, "kitchen")
	if who == "careful":
		for o: String in ["tell:", "quiet:", "talk:", "ask", "panel", "chat", "pet"]:
			for id: String in here:
				if id.begins_with(o) and not (o == "quiet:" and (n.known and n.part != 2 or _idle(n, id.get_slice(":", 1)))): return id
		if n.part in [2, 4] and n.candles > 0:
			for id: String in here:
				if id.begins_with("lit:") and int(n.people[id.get_slice(":", 1)]["ease"]) <= 3: return id
		if n.part == 3 and n.people[n.sought]["lit"] and "unlit:" + n.sought in here: return "unlit:" + n.sought
		if "knock" in here and (not n.hl["heard"] or not n.people[n.sought]["here"] or n.people[n.sought]["said"].has("told")): return "knock"
	elif "knock" in here: return "knock"
	for id: String in here:
		if id.begins_with("bill:") and n.people[id.get_slice(":", 1)]["stage"] == "done" and n.slips[int(id.get_slice(":", 2))]["who"] == id.get_slice(":", 1): return id
	if "print" in here and n.slips.is_empty() and _done(n) != "": return "print"
	# where to go
	if n.part == 3 and who == "careful" and n.hl["heard"] and n.people[n.sought]["here"] and not n.people[n.sought]["said"].has("told"): return _go(n, String(n.d["people"][n.sought]["at"]))
	if n.part == 3: return _go(n, "door")
	if not n.up.is_empty() and n.hands.size() < 3 or not n.pad.is_empty() or n.dark() and not n.light: return _go(n, "counter")
	for w: String in n.present():
		if not n.people[w]["up"]:
			var p: Dictionary = n.people[w]
			if p["stage"] in ["new", "more"] or n.hands.any(func(q: Dictionary) -> bool: return q["item"] in p["due"]) or n.slips.any(func(q: Dictionary) -> bool: return q["who"] == w and p["stage"] == "done" and not p["billed"]): return _go(n, String(n.d["people"][w]["at"]))
	if _wants_coffee(n) > 0 or _done(n) != "" and n.part != 2: return _go(n, "counter")
	if n.part == 1: return "wait" if who == "waiter" or h % 3 == 0 else _go(n, ["window", "booth", "counter", "door"][h % 4])
	if who == "waiter": return "lights" if "lights" in here else _go(n, "kitchen")
	if n.dark():
		if not "up" in n.notes: return _go(n, "counter")
		if not n.trace in n.notes: return _go(n, "kitchen")
		for w: String in n.present():
			if not _idle(n, w) and not n.known: return _go(n, String(n.d["people"][w]["at"]))
		for w: String in n.present():
			if int(n.people[w]["ease"]) <= 3 and w != "stranger" and not n.people[w]["lit"] and n.candles > 0: return _go(n, String(n.d["people"][w]["at"]))
		if n.part == 4 or n.known: return "lights" if "lights" in here else _go(n, "kitchen")
	return "wait"

func _go(n: Night, to: String) -> String:
	return "walk:" + to if to != n.spot else "wait"

func _wants_coffee(n: Night) -> int:
	if n.pot <= 0: return 0
	return n.present().filter(func(w: String) -> bool: return "coffee" in n.people[w]["due"]).size()

func _done(n: Night) -> String:
	for w: String in n.present():
		if n.people[w]["stage"] == "done" and not n.people[w]["billed"] and not n.slips.any(func(q: Dictionary) -> bool: return q["who"] == w): return w
	return ""

## who it could be, from what has been found out: what a person who reads it would think
func _may(n: Night) -> Array:
	var out: Array = n.people.keys()
	if "up" in n.notes: out = [n.culprit, n.decoy]
	for p: Array in Night.PAIRS:
		if p[2] in n.notes: out = out.filter(func(w: String) -> bool: return w in p)
	for f: Array in Night.FEET:
		if f[2] in n.notes: out = out.filter(func(w: String) -> bool: return w in f)
	return out

func _idle(n: Night, w: String) -> bool:
	var said: Dictionary = n.people[w]["said"]
	return said.has("kind") and said.has("heard") and not (w in _may(n) and _may(n).size() == 1 and not n.known and not int(said.get("denied", -9)) == int(n.people[w]["trust"]))

func _say(n: Night, who: String, h: int) -> int:
	var ids: Array = n.rows.map(func(r: Dictionary) -> String: return r["id"])
	if n.talking == "till":
		return maxi(ids.find(_done(n)), 0)
	if who == "waiter":
		return [ids.find("fuse"), ids.find("nobody"), ids.size() - 1].filter(func(i: int) -> bool: return i >= 0)[0]
	if n.talking == "door":
		var p: Dictionary = n.people[n.sought]
		if p["here"] and not p["said"].has("told") and "wait" in ids: return ids.find("wait")
		return ids.find("nobody")
	if n.talking == "lights":
		if n.known: return [ids.find("fuse"), ids.find("me"), ids.find("name:" + n.culprit)][h % 3] if n.people[n.culprit]["here"] else ids.find("fuse")
		var may := _may(n).filter(func(w: String) -> bool: return n.people[w]["here"])
		return ids.find("name:" + String(may[0])) if may.size() == 1 else ids.find("fuse")
	if ids.has("you") and _may(n).size() == 1 and n.talking in _may(n) and int(n.people[n.talking]["trust"]) >= 2: return ids.find("you")
	for k: String in ["keep", "kind", "heard", "r1", "you"]:
		if k in ids: return ids.find(k)
	return 0
