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
## A longer night (full_house.json) is the same sentence with more in the room, each switched on by a word in its scenario:
##   wants     somebody wants a plate, not a coffee; plates come from "plates" and one can carry one of each
##   minds     whoever has seen you puts right what the room does at their own table, as long as they stay
##   two_from  from that turn on the room does two things at once, never in the same place
##   stays     how much longer somebody stays once they have seen you · left: what it costs when one goes who hasn't
##   words     (the_split_shift.json) people who won't cross the floor to each other: each has "beats", and one carries what they say. A beat
##             can "need" a word brought to them, and "gives" one to carry on; "room" is how many one can keep straight at a time.
##             A hit of "forget" drives the last one out of your head: whoever said it has to be asked again.
##             They have seen you once every beat of theirs is over. "sits": how much longer a coffee keeps somebody
##   orders    (the_rush.json) a plate is somebody's: talking takes the order, the kitchen has it up the turn after, and it stays hot for
##             "hot" turns, on the counter or in your hand. Cold, it goes back and costs one. "hands": how much one carries, coffee
##             included. "waits": how much longer somebody stays once they have ordered. A hit of "burn" sends back what stands ready
##   gift      a small thing that is there only once its owner has seen you · swap: what one carries can be changed for another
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
var plate := false
var held := {}                          ## stick | cloth | small -> which thing
var people := {}                        ## id -> {here, came, gone, coffee, talked, seen, goes}
var faith := 0                          ## 0 under the counter, 1 listening, 2 at heel
var cards: Array[String] = []
var omens: Array = []                   ## the room's next moves: entries of "omens", and "ok" once one is put right
var omen: Dictionary:                   ## the first of them that is still to come
	get:
		for o: Dictionary in omens:
			if not bool(o["ok"]):
				return o
		return omens[0] if not omens.is_empty() else {}
var talking := ""
var beat := -1                          ## which beat of theirs, on a night with words
var words: Array[String] = []           ## what one is carrying for somebody, oldest first
var lost: Array[String] = []            ## what the room has talked out of one's head: whoever said it will say it again
var room_for := 2
var fire: Array = []                    ## on a night with orders: what is cooking, {who, at: the turn it is up}
var up: Array = []                      ## what stands ready, {who, hot: turns left}
var tray: Array = []                    ## and what one is carrying
var still := false                      ## the Moon is out: inertia doesn't rise this turn
var free_walk := false
var roam := false                       ## the Chariot is out: walking costs nothing this turn
var known := false                      ## the High Priestess is out: the next one you talk to needs nothing brought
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
		people[id] = {"here": int(p["comes"]) <= 1, "gone": false, "coffee": false, "talked": false, "seen": false, "goes": int(p["goes"]), "done": []}
	room_for = int(d.get("room", 2))
	var ev: Array = [{"ev": "turn", "turn": 1}]
	if guided:
		ev.append(_guide_event())
	return ev


# ── what can be done ──

func bundle() -> bool:
	return held.size() >= kinds().size()


## what has to be carried out of here
func kinds() -> Array[String]:
	var out: Array[String] = []
	for t: Dictionary in (d["things"] as Dictionary).values():
		if not String(t["one_of"]) in out:
			out.append(String(t["one_of"]))
	return out


func open_omens(at := "") -> Array:
	return omens.filter(func(o: Dictionary) -> bool: return not bool(o["ok"]) and (at == "" or String(o["at"]) == at))


func wish(who: String) -> String:
	return String(d["people"][who].get("wants", "coffee"))


func has_for(who: String) -> bool:
	if wish(who) == "plate" and d.has("orders"):
		return tray.any(func(p: Dictionary) -> bool: return p["who"] == who)
	return plate if wish(who) == "plate" else coffee


func hands_full() -> bool:
	return d.has("orders") and tray.size() + int(coffee) >= int(d["orders"]["hands"])


## what can be said in answer, now
func replies() -> Array:
	var p: Dictionary = d["people"][talking]
	return p["beats"][beat]["replies"] if beat >= 0 else p["replies"]


## what there is to say to somebody just now: what they want carried, and what was brought for them
func open_beats(who: String) -> Array[int]:
	var out: Array[int] = []
	var bs: Array = d["people"][who].get("beats", [])
	for i in bs.size():
		if not i in people[who]["done"] and (not (bs[i] as Dictionary).has("needs") or String(bs[i]["needs"]) in words):
			out.append(i)
	return out


## whom they know they are waiting to hear from
func hears(who: String) -> Array[String]:
	var out: Array[String] = []
	var bs: Array = d["people"][who].get("beats", [])
	for i in bs.size():
		if not i in people[who]["done"] and (bs[i] as Dictionary).has("needs") and not (bs[i] as Dictionary).has("gives"):
			out.append(String(d["words"][bs[i]["needs"]]["from"]))
	return out


## what one is carrying for them
func word_for(who: String) -> bool:
	return words.any(func(w: String) -> bool: return String(d["words"][w]["to"]) == who)


## whether they have said what they want carried
func asked(who: String) -> bool:
	var bs: Array = d["people"][who].get("beats", [])
	for i in bs.size():
		if not (bs[i] as Dictionary).has("needs") and not i in people[who]["done"]:
			return false
	return true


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
		var k := kinds().size() - held.size()
		out.append(["", "one more thing to carry" if not held.is_empty() else "one thing to carry", "two more things to carry", "three things to carry"][k])
	var s := int(d["need_seen"]) - seen()
	if s > 0:
		out.append("someone to have seen you" if s == 1 else "%s people to have seen you" % ["", "", "two", "three", "four", "five", "six"][s])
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
		for r: Dictionary in replies():
			out.append({"id": "reply:%d" % i, "say": r["say"], "label": "", "cost": 0, "on": talking, "hides": bool(r.get("hides", false)), "card": String(r.get("card", ""))})
			i += 1
		return out
	if not here:
		return [_offer("walk:" + at, "Walk there", 0 if free_walk or roam else 1, "spot:" + at)]
	for o: Dictionary in open_omens(at):
		out.append(_offer("settle", String(o["fix"]), 1, "omen"))
	for id: String in people:
		var p: Dictionary = people[id]
		if String(d["people"][id]["at"]) != at or not p["here"]:
			continue
		if has_for(id) and not p["coffee"] and not p["seen"]:
			out.append(_offer("give:" + id, "Set the %s down" % wish(id), 1, id))
		if d.has("words"):
			for i: int in open_beats(id):
				var b: Dictionary = d["people"][id]["beats"][i]
				var o := _offer("talk:%s:%d" % [id, i], "Ask what it is" if not b.has("needs") else "Pass it on: %s" % d["words"][b["needs"]]["about"], 1, id)
				if not b.has("needs") and words.size() >= room_for and b.has("gives"):
					o["why"] = "You are carrying enough"
				out.append(o)
			for w: String in lost:
				if String(d["words"][w]["from"]) == id:
					var o := _offer("again:" + w, "Ask again: %s" % d["words"][w]["about"], 1, id)
					if words.size() >= room_for:
						o["why"] = "You are carrying enough"
					out.append(o)
		elif not p["talked"]:
			out.append(_offer("talk:" + id, "Talk" if not d.has("orders") or wish(id) != "plate" else "Take the order", 1, id))
	for t: String in d["things"]:
		var th: Dictionary = d["things"][t]
		if String(th["at"]) != at or held.get(th["one_of"], "") == t or (held.has(th["one_of"]) and not bool(d.get("swap", false))) or (th.has("gift") and not people[th["gift"]]["seen"]):
			continue
		var o := _offer("take:" + t, "Take it" if not held.has(th["one_of"]) else "Take it instead", 1, t)
		if th.has("after"):
			var p: Dictionary = people[th["after"]]
			if p["here"] and not p["seen"]:
				o["why"] = "His elbow is on it"
		out.append(o)
	if at == String(d.get("plates", "")) and d.has("orders"):
		for p: Dictionary in up:
			var o := _offer("plate:" + String(p["who"]), "Take %s plate" % whose(p["who"]), 1, "pass")
			if hands_full():
				o["why"] = "Your hands are full"
			out.append(o)
	elif at == String(d.get("plates", "")) and not plate:
		out.append(_offer("plate", "Take the plate", 1, "pass"))
	if at == String(d["start"]):
		if not coffee:
			var o := _offer("pour", "Pour a coffee", 1, "coffee")
			if hands_full():
				o["why"] = "Your hands are full"
			out.append(o)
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
		if s != spot and (free_walk or roam or breaths > 0) and allowed("walk:" + s):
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
			return not open_omens().is_empty()
		"star":
			return inertia > 0
		"moon":
			return not still
		"strength":
			return not free_walk and not roam
		"chariot":
			return not roam
		"priestess":
			return not known and room_for <= int(d.get("room", 2))
		"empress":
			if d.has("orders"):
				return not fire.is_empty() or (up + tray).any(func(p: Dictionary) -> bool: return int(p["hot"]) < int(d["orders"]["hot"]))
			return not coffee or (d.has("plates") and not plate)
		"sun":
			return not waiting().is_empty()
	return true


## who is here and hasn't seen you yet
func waiting(at := "") -> Array[String]:
	var out: Array[String] = []
	for id: String in people:
		if people[id]["here"] and not people[id]["seen"] and (at == "" or String(d["people"][id]["at"]) == at):
			out.append(id)
	return out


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
			if free_walk and not roam:
				free_walk = false
			elif not roam:
				breaths -= 1
			ev.append({"ev": "walk", "from": spot, "to": which})
			spot = which
		"pour":
			breaths -= 1
			coffee = true
			ev.append({"ev": "pour", "line": "pour"})
		"plate":
			breaths -= 1
			if d.has("orders"):
				for p: Dictionary in up.duplicate():
					if p["who"] == which:
						up.erase(p)
						tray.append(p)
			else:
				plate = true
			ev.append({"ev": "plate", "who": which, "line": String(d.get("plate_line", ""))})
		"give":
			breaths -= 1
			if wish(which) == "plate":
				plate = false
				tray = tray.filter(func(p: Dictionary) -> bool: return p["who"] != which)
			else:
				coffee = false
			people[which]["coffee"] = true
			ev.append({"ev": "give", "who": which, "what": wish(which), "line": String(d["people"][which]["give"])})
			people[which]["goes"] = int(people[which]["goes"]) + int(d.get("sits", 0))
			_see(which, ev)
		"again":
			breaths -= 1
			lost.erase(which)
			words.append(which)
			ev.append({"ev": "again", "who": String(d["words"][which]["from"]), "line": String(d["people"][String(d["words"][which]["from"])].get("again", ""))})
			ev.append({"ev": "word", "word": which})
		"talk":
			breaths -= 1
			talking = which
			beat = int(id.get_slice(":", 2)) if d.has("words") else -1
			ev.append({"ev": "talk", "who": which, "line": String(d["people"][which]["hello"] if beat < 0 else d["people"][which]["beats"][beat]["hello"])})
		"reply":
			var who := talking
			var r: Dictionary = replies()[int(which)]
			var of: Dictionary = d["people"][who]["beats"][beat] if beat >= 0 else {}
			talking = ""
			ev.append({"ev": "reply", "who": who, "line": r["say"], "back": r["back"], "hides": bool(r.get("hides", false))})
			if bool(r.get("hides", false)):      # back to being the waiter: it costs nothing now
				breaths += 1
				_gain(1, ev)
			elif beat >= 0:
				(people[who]["done"] as Array).append(beat)
				if of.has("needs"):
					words.erase(String(of["needs"]))
					ev.append({"ev": "said", "word": of["needs"], "who": who})
				if of.has("gives"):
					words.append(String(of["gives"]))
					ev.append({"ev": "word", "word": of["gives"]})
				if (people[who]["done"] as Array).size() >= (d["people"][who]["beats"] as Array).size():
					people[who]["card"] = String(r.get("card", ""))
					people[who]["talked"] = true
					_saw(who, ev)
				elif r.has("card"):
					_deal(String(r["card"]), ev)
			else:
				people[who]["talked"] = true
				people[who]["card"] = String(r["card"])
				if known and not people[who]["coffee"]:
					known = false
					people[who]["coffee"] = true
				elif d.has("orders") and wish(who) == "plate":
					fire.append({"who": who, "at": turn + 1})
					people[who]["goes"] = int(people[who]["goes"]) + int(d["orders"].get("waits", 0))
					ev.append({"ev": "ticket", "who": who})
				_see(who, ev)
		"take":
			breaths -= 1
			var kind := String(d["things"][which]["one_of"])
			ev.append({"ev": "take", "what": which, "line": String(d["things"][which]["line"]), "back": String(held.get(kind, ""))})
			held[kind] = which
			if bundle() and kinds().size() > 1:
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
			_settle(open_omens(spot)[0], ev)
		"card":
			cards.erase(which)
			ev.append({"ev": "card", "card": which})
			match which:
				"magician":
					breaths += 2
				"hermit":
					for o: Dictionary in open_omens():
						_settle(o, ev)
				"moon":
					still = true
				"star":
					_gain(-2, ev)
				"justice":
					breaths += 1
					_gain(-1, ev)
				"strength":
					free_walk = true
				"chariot":
					roam = true
				"priestess":
					if d.has("words"):
						room_for += 1
					else:
						known = true
				"empress":
					if d.has("orders"):
						for p: Dictionary in up + tray:
							p["hot"] = int(d["orders"]["hot"])
						_cooked(ev, 99)
					else:
						coffee = true
						plate = d.has("plates")
				"sun":
					for w: String in waiting():
						people[w]["goes"] = int(people[w]["goes"]) + 2
		"leap":
			breaths -= leap_cost()
			over = "leap"
			left_by = which
			ev.append({"ev": "leap", "by": which, "line": String(d["doors"][which]["line"]), "end": String(d["things"][held["small"]].get("end", ""))})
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
		_saw(who, ev)


func _saw(who: String, ev: Array) -> void:
	var p: Dictionary = people[who]
	p["seen"] = true
	p["goes"] = int(p["goes"]) + int(d.get("stays", 0))
	ev.append({"ev": "seen", "who": who})
	_gain(-1, ev)
	if String(p["card"]) != "":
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


func _settle(o: Dictionary, ev: Array) -> void:
	o["ok"] = true
	ev.append({"ev": "settled", "omen": o["id"], "line": "om_%s_ok" % o["id"]})


## somebody at that table who has seen you, and so sees to it
func minder(at: String) -> String:
	if bool(d.get("minds", false)):
		for id: String in people:
			if people[id]["here"] and people[id]["seen"] and String(d["people"][id]["at"]) == at:
				return id
	return ""


func _room_moves(ev: Array) -> void:
	var next := int(d["breaths"])
	ev.append({"ev": "room"})
	for om: Dictionary in open_omens():
		if over != "":
			break
		var by := minder(String(om["at"]))
		if by != "":
			om["ok"] = true
			ev.append({"ev": "minded", "omen": om["id"], "who": by, "line": String(d["people"][by].get("minds", ""))})
			continue
		var hit: Dictionary = om["hit"]
		var line := "om_%s_hit" % om["id"]
		if hit.has("dog"):
			line = "faith_back" if faith == 2 else ""
		if hit.has("forget"):
			line = String(om.get("forget_line" if not words.is_empty() else "idle_line", line))
		if hit.has("burn") and not up.is_empty():
			line = String(om.get("burn_line", line))
		ev.append({"ev": "landed", "omen": om["id"], "line": line})
		if hit.has("forget") and not words.is_empty():
			lost.append(words.pop_back())
			ev.append({"ev": "forgot", "word": lost[-1]})
		next += int(hit.get("breath", 0))
		if bool(hit.get("cold", false)) and coffee:
			coffee = false
			ev.append({"ev": "cold"})
		if hit.has("burn"):
			for p: Dictionary in up:
				fire.append({"who": p["who"], "at": turn + 2})
			up = []
			ev.append({"ev": "pass"})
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
	roam = false
	wiped = 0
	omens = []
	for p: Dictionary in up + tray:
		p["hot"] = int(p["hot"]) - 1
		if int(p["hot"]) <= 0:
			up.erase(p)
			tray.erase(p)
			fire.append({"who": p["who"], "at": turn + 2})
			ev.append({"ev": "sent_back", "who": p["who"], "line": String(d["orders"].get("cold", ""))})
			_gain(1, ev)
			if over != "":
				return
	for id: String in people:
		var p: Dictionary = people[id]
		if p["here"] and turn >= int(p["goes"]):
			p["here"] = false
			p["gone"] = true
			for l: Array in [fire, up, tray]:                 # and nobody is waiting for that plate any more
				for o: Dictionary in l.duplicate():
					if o["who"] == id:
						l.erase(o)
			ev.append({"ev": "goes", "who": id, "says": String(d["people"][id].get("says", "")), "line": String(d["people"][id].get("go", ""))})
			if not p["seen"] and int(d.get("left", 0)) > 0:
				_gain(int(d["left"]), ev)
				if over != "":
					return
	var could := 0
	for p: Dictionary in people.values():
		could += 1 if p["seen"] or not p["gone"] else 0
	if could < int(d["need_seen"]):
		over = "empty"
		ev.append({"ev": "lost", "why": "empty", "line": String(d.get("lose_empty", "lose_empty"))})
		return
	turn += 1
	breaths = maxi(next, 1)
	ev.append({"ev": "turn", "turn": turn})
	for id: String in people:
		var p: Dictionary = people[id]
		if not p["here"] and not p["gone"] and int(d["people"][id]["comes"]) <= turn:
			p["here"] = true
			ev.append({"ev": "comes", "who": id, "line": String(d["people"][id].get("come", ""))})
	_cooked(ev, turn)
	if turn == int(d.get("two_from", 999)):
		ev.append({"ev": "two", "line": String(d.get("two", ""))})
	_next_omen(ev)


func _cooked(ev: Array, by: int) -> void:
	for p: Dictionary in fire.duplicate():
		if int(p["at"]) <= by:
			fire.erase(p)
			up.append({"who": p["who"], "hot": int(d["orders"]["hot"])})
			ev.append({"ev": "up", "who": p["who"]})


## "Frasier's", "the patron's"
func whose(who: String) -> String:
	return String(d["people"][who]["name"]).replace("The ", "the ") + "'s"


## never the same twice until all of them have been; the guide says which comes first
func _next_omen(ev: Array) -> void:
	var pick := ""
	if guided:
		for i in range(step, (d["guide"] as Array).size()):
			if (d["guide"][i] as Dictionary).has("omen"):
				pick = String(d["guide"][i]["omen"])
				break
	for k in 2 if turn >= int(d.get("two_from", 999)) else 1:
		if pick == "":
			pick = _draw_omen()
		_deck.erase(pick)
		for o: Dictionary in d["omens"]:
			if String(o["id"]) == pick:
				var mine := o.duplicate(true)
				mine["ok"] = false
				omens.append(mine)
		ev.append({"ev": "omen", "omen": pick, "line": "om_" + pick})
		pick = ""


func _draw_omen() -> String:
	if _deck.is_empty():
		_deck = (d["omens"] as Array).map(func(o: Dictionary) -> String: return o["id"])
		for i in range(_deck.size() - 1, 0, -1):
			var j := _rng.randi_range(0, i)
			var a: String = _deck[i]
			_deck[i] = _deck[j]
			_deck[j] = a
	for i in range(_deck.size() - 1, -1, -1):           # not where the room is busy already
		for o: Dictionary in d["omens"]:
			if String(o["id"]) == _deck[i] and open_omens(String(o["at"])).is_empty():
				return _deck[i]
	_deck.clear()
	return _draw_omen()
