extends SceneTree
## night_bot.gd — plays the new gauntlet's nights without a picture (draft 1, 2027-01-01), to tune the numbers and to test the rules.
##     godot --headless --path godot -s res://tools/gauntlet/night_bot.gd [-- the_leap 600]
## Three players: "careful" plans its errands and puts the room right when it is near; "plain" runs its errands and ignores the room;
## "lost" does anything at all. The easy night should be: careful nearly always out, plain about half the time, lost hardly ever.

const Night := preload("res://scripts/gauntlet/RoomNight.gd")

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var d: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://resources/games/gauntlet_room/%s.json" % (a[0] if a.size() > 0 else "the_leap")))
	var many := int(a[1]) if a.size() > 1 else 400
	var bad := 0
	for who: String in ["careful", "plain", "lost"]:
		var won := 0
		var turns := 0
		var by := {}
		var heat := 0
		for s in many:
			var n := Night.new()
			n.begin(d, s, false)
			var k := 0
			while n.over == "" and k < 400:
				k += 1
				var id := _choose(n, who, s * 977 + k)
				var ev := n.act(id)
				if ev.is_empty():
					print("REFUSED ", id, " turn ", n.turn); bad += 1; break
				bad += _check(n)
			if k >= 400:
				print("never ends, seed ", s); bad += 1
			by[n.over] = int(by.get(n.over, 0)) + 1
			if n.over == "leap":
				won += 1
				turns += n.turn
				heat += n.inertia
		print("%-8s out %5.1f%%  in %.1f turns, inertia %.1f at the door   %s" % [who, 100.0 * won / many, float(turns) / maxi(won, 1), float(heat) / maxi(won, 1), by])
	for s in 60 if not (d["guide"] as Array).is_empty() else 0:                                # the guide, done as it asks, then played on
		var n := Night.new()
		n.begin(d, s, true)
		var k := 0
		while n.guided and k < 60:
			k += 1
			var w := n.want()
			var id := w
			if n.talking != "":
				id = "reply:%d" % ([2, 0][1] if k % 2 == 0 else s % 2)
			elif w.begins_with("seen:"):
				id = "talk:" + w.trim_prefix("seen:")
			elif w == "card":
				id = "card:" + String(n.cards[0])
			if n.act(id).is_empty():
				print("the guide is stuck at ", w, " turn ", n.turn, " can ", n.can()); bad += 1; break
			bad += _check(n)
		if n.guided:
			bad += 1
		if s == 0:
			print("after the guide: turn %d, %d breaths, inertia %d, cards %s, seen %d" % [n.turn, n.breaths, n.inertia, n.cards, n.seen()])
		while n.over == "" and k < 400:
			k += 1
			n.act(_choose(n, "careful", s * 31 + k))
		if n.over != "leap":
			print("guided, then careful, still lost: seed ", s, " ", n.over)
	print("OK" if bad == 0 else "BAD %d" % bad)
	quit(0 if bad == 0 else 1)


func _check(n: RefCounted) -> int:
	var b := 0
	if n.breaths < 0 or n.breaths > 8 or n.inertia < 0 or n.inertia > int(n.d["inertia_full"]):
		print("out of range: ", n.breaths, " ", n.inertia); b += 1
	if n.over == "" and n.can().is_empty():
		print("nothing to do, turn ", n.turn); b += 1
	return b


func _choose(n: RefCounted, who: String, seed_: int) -> String:
	var can: Array[String] = n.can()
	if n.talking != "":
		return "reply:%d" % (absi(seed_) % (3 if who == "lost" else 2))
	if who == "lost":
		return can[absi(hash(seed_)) % can.size()]
	for id: String in can:                      # out, when one can
		if id.begins_with("leap:"):
			return id
	if who == "careful":
		for c: String in ["star", "justice"]:
			if can.has("card:" + c) and n.inertia >= 2:
				return "card:" + c
		if can.has("card:moon") and n.inertia >= 3:
			return "card:moon"
		if can.has("settle") and n.minder(n.spot) == "":
			return "settle"
		if can.has("card:hermit") and n.breaths == 0:
			return "card:hermit"
		for c: String in ["empress", "priestess"]:
			if can.has("card:" + c) and not n.waiting(n.spot).is_empty() and n.breaths > 1:
				return "card:" + c
		if can.has("card:sun") and n.waiting().size() > 1:
			return "card:sun"
	if n.breaths == 0:
		if can.has("card:magician"):
			return "card:magician"
		if who == "careful" and n.inertia <= 2 and can.has("wipe"):
			return "wipe"
		return "wait"
	var goal := _errand(n)
	if goal == "":
		return "wait"
	if can.has(goal):
		return goal
	var at := _where(n, goal)
	if at == n.spot:
		return "wait"
	for c: String in ["strength", "chariot"]:
		if can.has("card:" + c):
			return "card:" + c
	return "walk:" + at if can.has("walk:" + at) else "wait"


## the next thing worth doing: what can be done here first, then what is nearest to being finished, and whoever goes soonest
func _errand(n: RefCounted) -> String:
	if n.ready_to_leap():
		return "leap:" + ("booth" if n.spot == "booth" else "door")
	var jobs: Array[String] = []
	var who: Array[String] = n.waiting()
	who.sort_custom(func(a: String, b: String) -> bool: return _far(n, a) < _far(n, b))
	if n.seen() < int(n.d["need_seen"]):
		for id: String in who:
			var p: Dictionary = n.people[id]
			if not p["coffee"]:
				jobs.append("give:" + id if n.has_for(id) else ("plate" if n.wish(id) == "plate" else "pour"))
			if not p["talked"]:
				jobs.append("talk:" + id)
	if n.faith < 2:
		jobs.append("faith")
	var got: Array[String] = []
	for t: String in n.d["things"]:
		var th: Dictionary = n.d["things"][t]
		if n.held.has(th["one_of"]) or th.has("gift") or (th.has("after") and n.people[th["after"]]["here"] and not n.people[th["after"]]["seen"]):
			continue
		if not th["one_of"] in got or String(th["at"]) == n.spot:
			got.append(th["one_of"])
			jobs.append("take:" + t)
	if jobs.is_empty():
		return ""
	for j: String in jobs:
		if _where(n, j) == n.spot:
			return j
	return jobs[0]


func _far(n: RefCounted, id: String) -> float:
	var p: Dictionary = n.people[id]
	return int(p["goes"]) - (4.0 if p["coffee"] or p["talked"] else 0.0) - (1.5 if n.has_for(id) else 0.0)


func _where(n: RefCounted, id: String) -> String:
	var w := id.get_slice(":", 1)
	match id.get_slice(":", 0):
		"give", "talk":
			return n.d["people"][w]["at"]
		"take":
			return n.d["things"][w]["at"]
		"plate":
			return n.d["plates"]
		"leap":
			return w
	return "counter"
