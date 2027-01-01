extends RefCounted
## RoomNight — the rules of one night in a room (draft 1, 2027-01-01). No pictures, no sound, no nodes: GauntletRoom.gd shows it, night_bot.gd plays it.
##
## Andy, 2027-01-01: "a streamlined and playable version of the game … with clear and minimal UI to allow for choices."
##
## You want out. A turn is three breaths; walking anywhere is one, doing a thing is one. The room shows what it is about to do and where;
## put it right before your breaths are gone and it doesn't land. Then the room moves: inertia rises by one, and by more for what landed.
## Win: stick, cloth and a small thing, two people who have seen you (their coffee and a true word), the dog at your heel, and a door.
## Lose: inertia full, or nobody left who could see you.
##
##   var n := RoomNight.new(); n.begin(scenario, seed, guided)
##   n.offers("booth")  -> [{id, label, cost, on, why}]   what can be done there; "on" is the thing it belongs to
##   n.act("pour")      -> [event, …]                     what came of it, in order; [] when it can't be done
##   n.over             "" | "leap" | "inertia" | "empty"

var d: Dictionary                       ## the scenario
var turn := 1
var breaths := 3
var inertia := 0
var spot := "counter"
var coffee := false
var held := {}                          ## stick | cloth | small -> which thing
var people := {}                        ## id -> {here, came, gone, coffee, talked, seen, goes}
var faith := 0                          ## 0 under the counter, 1 listening, 2 at heel
var cards: Array[String] = []
var omen := {}                          ## the room's next move: an entry of "omens", and "ok" once it is put right
var talking := ""
var still := false                      ## the Moon is out: inertia doesn't rise this turn
var free_walk := false
var wiped := 0
var over := ""
var left_by := ""
var guided := false
var step := 0                           ## where in the guide
var _deck: Array = []
var _rng := RandomNumberGenerator.new()


func begin(scenario: Dictionary, seed_: int, guide: bool) -> Array:
	d = scenario
	_rng.seed = seed_
	guided = guide
	breaths = int(d["breaths"])
	spot = String(d["start"])
	for id: String in d["people"]:
		var p: Dictionary = d["people"][id]
		people[id] = {"here": int(p["comes"]) <= 1, "gone": false, "coffee": false, "talked": false, "seen": false, "goes": int(p["goes"])}
	var ev: Array = [{"ev": "turn", "turn": 1}]
	if guided:
		ev.append(_guide_event())
	return ev


# ── what can be done ──

func bundle() -> bool:
	return held.has("stick") and held.has("cloth") and held.has("small")


func seen() -> int:
	var k := 0
	for p: Dictionary in people.values():
		k += 1 if p["seen"] else 0
	return k


func ready_to_leap() -> bool:
	return bundle() and seen() >= int(d["need_seen"]) and faith >= 2


func leap_cost() -> int:
	return 2 if inertia >= int(d["far_from"]) else 1


## in a few words, what a door still waits for
func wants() -> PackedStringArray:
	var out := PackedStringArray()
	if not bundle():
		var k := 3 - held.size()
		out.append(["", "one more thing to carry", "two more things to carry", "three things to carry"][k])
	var s := int(d["need_seen"]) - seen()
	if s > 0:
		out.append("someone to have seen you" if s == 1 else "two people to have seen you")
	if faith < 2:
		out.append("the dog")
	return out


func offers(at: String = spot) -> Array:
	var out: Array = []
	if over != "":
		return out
	var here := at == spot
	if talking != "":
		var i := 0
		for r: Dictionary in d["people"][talking]["replies"]:
			out.append({"id": "reply:%d" % i, "say": r["say"], "label": "", "cost": 0, "on": talking, "hides": bool(r.get("hides", false)), "card": String(r.get("card", ""))})
			i += 1
		return out
	if not here:
		return [_offer("walk:" + at, "Walk there", 0 if free_walk else 1, "spot:" + at)]
	if not omen.is_empty() and not bool(omen["ok"]) and String(omen["at"]) == at:
		out.append(_offer("settle", String(omen["fix"]), 1, "omen"))
	for id: String in people:
		var p: Dictionary = people[id]
		if String(d["people"][id]["at"]) != at or not p["here"]:
			continue
		if coffee and not p["coffee"]:
			out.append(_offer("give:" + id, "Set the coffee down", 1, id))
		if not p["talked"]:
			out.append(_offer("talk:" + id, "Talk", 1, id))
	for t: String in d["things"]:
		var th: Dictionary = d["things"][t]
		if String(th["at"]) != at or held.has(th["one_of"]):
			continue
		var o := _offer("take:" + t, "Take it", 1, t)
		if th.has("after"):
			var p: Dictionary = people[th["after"]]
			if p["here"] and not p["seen"]:
				o["why"] = "His elbow is on it"
		out.append(o)
	if at == String(d["start"]):
		if not coffee:
			out.append(_offer("pour", "Pour a coffee", 1, "coffee"))
		if faith < 2:
			out.append(_offer("faith", "Say her name" if faith == 0 else "Say it again", 1, "faith"))
		var w := _offer("wipe", "Wipe it", 0, "rag")
		w["gives"] = "a breath, for one inertia"
		if wiped > 0:
			w["why"] = "Clean enough for this turn"
		out.append(w)
	if (d["doors"] as Dictionary).has(at):
		var o := _offer("leap:" + at, "LEAP", leap_cost(), "exit:" + at)
		if not ready_to_leap():
			o["why"] = "Not yet"
		out.append(o)
	return out


func _offer(id: String, label: String, cost: int, on: String) -> Dictionary:
	var o := {"id": id, "label": label, "cost": cost, "on": on, "why": ""}
	if cost > breaths:
		o["why"] = "Out of breath" if breaths == 0 else "Takes %d breaths" % cost
	return o


## everything that could be done now, anywhere: for the guide, the bot and the tests
func can() -> Array[String]:
	var out: Array[String] = []
	if over != "":
		return out
	for o: Dictionary in offers():
		if String(o.get("why", "")) == "" and allowed(o["id"]):
			out.append(o["id"])
	if talking != "":
		return out
	for s: String in spots():
		if s != spot and (free_walk or breaths > 0) and allowed("walk:" + s):
			out.append("walk:" + s)
	for c: String in cards:
		if allowed("card:" + c) and card_helps(c):
			out.append("card:" + c)
	if allowed("wait"):
		out.append("wait")
	return out


func spots() -> Array[String]:
	return ["counter", "kitchen", "window", "booth", "door"]


func card_helps(c: String) -> bool:
	match c:
		"hermit":
			return not omen.is_empty() and not bool(omen["ok"])
		"star":
			return inertia > 0
		"moon":
			return not still
		"strength":
			return not free_walk
	return true


# ── the guide ──

func want() -> String:
	if not guided or step >= (d["guide"] as Array).size():
		return ""
	return String(d["guide"][step]["want"])


## while the guide waits for one thing, the rest waits too
func allowed(id: String) -> bool:
	var w := want()
	if w == "" or id == w or id.begins_with("reply:"):
		return true
	if w.begins_with("seen:"):
		return id == "talk:" + w.trim_prefix("seen:")
	return w == "card" and id.begins_with("card:")


func _guide_event() -> Dictionary:
	var g: Dictionary = d["guide"][step]
	return {"ev": "guide", "line": String(g["say"]), "want": String(g["want"]), "step": step}


func _guide_on(id: String, ev: Array) -> void:
	if not guided:
		return
	var w := want()
	if w == "":
		return
	if id == w or (w == "card" and id.begins_with("card:")) or (w.begins_with("seen:") and people[w.trim_prefix("seen:")]["seen"]):
		step += 1
		while want() == "card" and cards.is_empty():
			step += 1
		if step < (d["guide"] as Array).size():
			ev.append(_guide_event())
			if want() == "":
				guided = false
				ev.append({"ev": "guide_over"})
		else:
			guided = false


# ── doing it ──

func act(id: String) -> Array:
	var ev: Array = []
	if over != "" or (id != "look:clock" and not can().has(id)):
		return ev
	var what := id.get_slice(":", 0)
	var which := id.get_slice(":", 1) if id.contains(":") else ""
	match what:
		"look":
			pass
		"walk":
			if free_walk:
				free_walk = false
			else:
				breaths -= 1
			ev.append({"ev": "walk", "from": spot, "to": which})
			spot = which
		"pour":
			breaths -= 1
			coffee = true
			ev.append({"ev": "pour", "line": "pour"})
		"give":
			breaths -= 1
			coffee = false
			people[which]["coffee"] = true
			ev.append({"ev": "give", "who": which, "line": String(d["people"][which]["give"])})
			_see(which, ev)
		"talk":
			breaths -= 1
			talking = which
			ev.append({"ev": "talk", "who": which, "line": String(d["people"][which]["hello"])})
		"reply":
			var who := talking
			var r: Dictionary = d["people"][who]["replies"][int(which)]
			talking = ""
			ev.append({"ev": "reply", "who": who, "line": r["say"], "back": r["back"], "hides": bool(r.get("hides", false))})
			if bool(r.get("hides", false)):      # back to being the waiter: it costs nothing now
				breaths += 1
				_gain(1, ev)
			else:
				people[who]["talked"] = true
				people[who]["card"] = String(r["card"])
				_see(who, ev)
		"take":
			breaths -= 1
			held[String(d["things"][which]["one_of"])] = which
			ev.append({"ev": "take", "what": which, "line": String(d["things"][which]["line"])})
			if bundle():
				ev.append({"ev": "bundle", "line": "bundle"})
		"faith":
			breaths -= 1
			faith += 1
			ev.append({"ev": "faith", "to": faith, "line": "faith_%d" % faith})
			if faith == 2 and not _had_strength:
				_had_strength = true
				_deal("strength", ev)
		"wipe":
			wiped += 1
			breaths += 1
			ev.append({"ev": "wipe", "line": "wipe_1" if wiped_ever == 0 else "wipe_2"})
			wiped_ever += 1
			_gain(1, ev)
		"settle":
			breaths -= 1
			_settle(ev)
		"card":
			cards.erase(which)
			ev.append({"ev": "card", "card": which})
			match which:
				"magician":
					breaths += 2
				"hermit":
					_settle(ev)
				"moon":
					still = true
				"star":
					_gain(-2, ev)
				"justice":
					breaths += 1
					_gain(-1, ev)
				"strength":
					free_walk = true
		"leap":
			breaths -= leap_cost()
			over = "leap"
			left_by = which
			ev.append({"ev": "leap", "by": which, "line": String(d["doors"][which]["line"]), "end": String(d["things"][held["small"]]["end"])})
			return ev
		"wait":
			_room_moves(ev)
	_guide_on(id, ev)
	return ev


var wiped_ever := 0
var _had_strength := false

func _see(who: String, ev: Array) -> void:
	var p: Dictionary = people[who]
	if p["coffee"] and p["talked"] and not p["seen"]:
		p["seen"] = true
		ev.append({"ev": "seen", "who": who})
		_gain(-1, ev)
		_deal(String(p["card"]), ev)


func _deal(card: String, ev: Array) -> void:
	cards.append(card)
	ev.append({"ev": "dealt", "card": card})


func _gain(by: int, ev: Array) -> void:
	var was := inertia
	inertia = clampi(inertia + by, 0, int(d["inertia_full"]))
	if inertia == was:
		return
	var e := {"ev": "inertia", "from": was, "to": inertia}
	for l: String in d["levels"]:
		if was < int(l) and inertia >= int(l):
			e["line"] = d["levels"][l]
	ev.append(e)
	if inertia >= int(d["inertia_full"]):
		over = "inertia"
		ev.append({"ev": "lost", "why": "inertia", "line": "lose_wipe"})


func _settle(ev: Array) -> void:
	omen["ok"] = true
	ev.append({"ev": "settled", "omen": omen["id"], "line": "om_%s_ok" % omen["id"]})


func _room_moves(ev: Array) -> void:
	var next := int(d["breaths"])
	ev.append({"ev": "room"})
	if not omen.is_empty() and not bool(omen["ok"]):
		var hit: Dictionary = omen["hit"]
		var line := "om_%s_hit" % omen["id"]
		if hit.has("dog"):
			line = "faith_back" if faith == 2 else ""
		ev.append({"ev": "landed", "omen": omen["id"], "line": line})
		next += int(hit.get("breath", 0))
		if bool(hit.get("cold", false)) and coffee:
			coffee = false
			ev.append({"ev": "cold"})
		if hit.has("dog"):
			if faith == 2:
				faith = 1
				ev.append({"ev": "faith", "to": 1, "line": ""})
			else:
				_gain(1, ev)
		if hit.has("sooner"):
			for id: String in people:
				if people[id]["here"] and not people[id]["seen"]:
					people[id]["goes"] = int(people[id]["goes"]) - int(hit["sooner"])
		if hit.has("back") and spot != String(hit["back"]):
			ev.append({"ev": "walk", "from": spot, "to": String(hit["back"]), "pulled": true})
			spot = String(hit["back"])
		if hit.has("inertia"):
			_gain(int(hit["inertia"]), ev)
	if over == "" and not still:
		_gain(1, ev)
	if over != "":
		return
	still = false
	wiped = 0
	omen = {}
	for id: String in people:
		var p: Dictionary = people[id]
		if p["here"] and turn >= int(p["goes"]):
			p["here"] = false
			p["gone"] = true
			ev.append({"ev": "goes", "who": id, "says": String(d["people"][id].get("says", "")), "line": String(d["people"][id].get("go", ""))})
	var could := 0
	for p: Dictionary in people.values():
		could += 1 if p["seen"] or not p["gone"] else 0
	if could < int(d["need_seen"]):
		over = "empty"
		ev.append({"ev": "lost", "why": "empty", "line": "lose_empty"})
		return
	turn += 1
	breaths = maxi(next, 1)
	ev.append({"ev": "turn", "turn": turn})
	for id: String in people:
		var p: Dictionary = people[id]
		if not p["here"] and not p["gone"] and int(d["people"][id]["comes"]) <= turn:
			p["here"] = true
			ev.append({"ev": "comes", "who": id, "line": String(d["people"][id].get("come", ""))})
	_next_omen(ev)


## never the same twice until all of them have been; the guide says which comes first
func _next_omen(ev: Array) -> void:
	var pick := ""
	if guided:
		for i in range(step, (d["guide"] as Array).size()):
			if (d["guide"][i] as Dictionary).has("omen"):
				pick = String(d["guide"][i]["omen"])
				break
	if _deck.is_empty():
		_deck = (d["omens"] as Array).map(func(o: Dictionary) -> String: return o["id"])
		for i in range(_deck.size() - 1, 0, -1):
			var j := _rng.randi_range(0, i)
			var a: String = _deck[i]
			_deck[i] = _deck[j]
			_deck[j] = a
	if pick == "":
		pick = _deck.pop_back()
	else:
		_deck.erase(pick)
	for o: Dictionary in d["omens"]:
		if String(o["id"]) == pick:
			omen = o.duplicate(true)
	omen["ok"] = false
	ev.append({"ev": "omen", "omen": pick, "line": "om_" + pick})
