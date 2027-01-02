extends RefCounted
## PlayNight — the rules of a night that is a play (draft 1, 2027-01-01). No pictures, no sound, no nodes: RoomPlay.gd shows it, play_bot.gd plays it.
##
## Andy, 2027-01-01: "I want each to feel like a living one act play." "More to see, do, and consider." "There doesn't need to be persistence."
## "The kitchen should be working and have someone working the grill. I do like the menu and people ordering different favorites for the
## different scenarios. The pace of greet, take order, deliver order in waves, if they order a lot of food, and manage entropy, which maybe
## shouldn't always be a negative effect every turn." "You can drop the bill for a character early if they don't ask, sometimes they're cool
## with this, sometimes they're not … if they're regulars like the stranger, they just leave cash and leave." "Bills can only be printed after
## a customer has ordered. Sometimes they will add more to their bill, and if you've already printed you can reprint it, or make the mistake of
## giving them the wrong bill."
##
## There are no breaths and no turns to end: whatever you do takes a minute, and the evening goes on around it. The Blackout has four parts:
##   1  dinner, with the lamps on: orders, the grill, plates in waves, bills, and people who talk to each other
##   2  the power is out. One of them did it. In the light they are polite; in the dark they say what is so
##   3  headlights: somebody has come for one of them
##   4  after that: the lights, and what you say about them
## Who did it, who is looked for and by whom, who is there, and what they eat is drawn anew every time.
##
##   var n := PlayNight.new(); n.begin(scenario, seed, guided)
##   n.offers("booth")  -> [{id, label, on}]        what can be done there
##   n.act("order:frasier") -> [event, …]           what came of it, in order; [] when it can't be done
##   n.over -> "" or how it ended; n.won: 1 a win, 0 neither, -1 a loss

# what GauntletRoom asks of any night, and a play has none of: no breaths, no cards, no errands for a door
var guided := false
var step := 0
var breaths := 99
var free_walk := true
var roam := false
var faith := 0
var plate := false
var coffee := false
var cards: Array = []
var held := {}
var tray: Array = []
var words: Array = []
var turn: int:
	get:
		return clock

func want() -> String: return ""
func wants() -> PackedStringArray: return PackedStringArray()
func allowed(id: String) -> bool: return id in can()
func open_omens(_where := "") -> Array: return []
func minder(_where: String) -> String: return ""
func seen() -> int: return 0

const PAIRS := [["frasier", "elicia", "graphite"], ["elicia", "stranger", "scrap"], ["stranger", "caller", "rain"], ["caller", "patron", "quarter"], ["patron", "nicola", "tidy"], ["nicola", "frasier", "red"]]
const FEET := [["stranger", "patron", "slow", ["frasier", "nicola"]], ["nicola", "elicia", "heels", ["caller", "stranger"]], ["caller", "frasier", "mutter", ["elicia", "patron"]]]
const HANDS := 3

var play := true
var d: Dictionary
var part := 1
var clock := 0                          ## minutes gone
var dark_at := 0
var inertia := 3
var spot := "counter"
var people := {}
var culprit := ""
var decoy := ""
var sought := ""
var means := "hard"                     ## what whoever is looking for them wants: hard or kind
var trace := ""
var feet := ""
var pad: Array = []                     ## orders taken and not handed in yet: {who, item}
var rail: Array = []
var cook: Array = []                    ## on the grill: {who, item, left}
var up: Array = []                      ## ready: {who, item, age}
var hands: Array = []                   ## carried: {item, age}
var slips: Array = []                   ## bills in the apron: {who, items, total}
var notes: Array[String] = []           ## what has been found out, as keys
var light := false                      ## the flashlight is in hand
var candles := 0
var pot := 5
var hl := {}                            ## the one outside: {left, heard, seen}
var hl_end := ""                        ## taken, met, covered, sent
var known := false                      ## they have said it to you themselves
var kept := false                       ## and you said it would be a fuse
var talking := ""
var rows: Array = []                    ## what can be said just now: {id, say | text, hides}
var over := ""
var won := 0
var end_lines: Array[String] = []
var tips := 0.0
var lost := 0
var colds := 0
var served := 0
var hints := false
var _rng := RandomNumberGenerator.new()
var _conv_at := 3
var _hap_at := 6
var _told := {}                         ## conversations and happenings that have been
var _lines := {}
var _hush := -1
var _busy := false                      ## this minute already has something in it


func begin(scenario: Dictionary, seed_: int, guide: bool) -> Array:
	d = scenario
	hints = guide
	_rng.seed = seed_
	spot = String(d["start"])
	var all: Array = (d["people"] as Dictionary).keys()
	_mix(all)
	var here: Array = all.slice(0, int(d["many"]))
	var late := 0
	var first: Array = here.slice(0, 3)
	if "stranger" in here and not "stranger" in first:               # he is always there already
		here.erase("stranger")
		here.push_front("stranger")
	for i in here.size():
		var who: String = here[i]
		var g: Dictionary = d["people"][who]
		var alt: String = ["a", "b"][_rng.randi() % 2]
		var comes := 0 if i < 3 else 3 + 5 * late
		late += int(i >= 3)
		people[who] = {"here": comes == 0, "gone": false, "comes": comes, "alt": alt, "waves": (g["orders"][alt] as Array).duplicate(true), "stage": "new", "wave": 0, "due": [], "tab": [], "eats": 0,
			"trust": 0, "ease": int(g["ease"]), "lit": false, "last": 0, "billed": false, "add": String(g["add"]) if _rng.randf() < 0.55 else "", "said": {}, "up": false, "goes": -1, "waited": 0, "since": 0}
	culprit = here[_rng.randi() % here.size()]
	var mine: Array = PAIRS.filter(func(p: Array) -> bool: return culprit in p)
	_mix(mine)
	mine.sort_custom(func(a: Array, b: Array) -> bool: return _other(a, culprit) in here and not _other(b, culprit) in here)
	trace = mine[0][2]
	for f: Array in FEET:
		if culprit in f:
			feet = f[2]
	var not_these: Array = [culprit, _other(mine[0], culprit)]
	var may: Array = here.filter(func(w: String) -> bool: return not w in not_these)
	var best: Array = may.filter(func(w: String) -> bool: return not _shares_feet(w))
	decoy = (best if not best.is_empty() else may)[_rng.randi() % (best if not best.is_empty() else may).size()]
	sought = here[_rng.randi() % here.size()]
	if sought == culprit and _rng.randf() < 0.7:
		sought = decoy
	means = "hard" if _rng.randf() < 0.55 else "kind"
	return [{"ev": "says", "who": "", "line": "bo_st_in"}] if "stranger" in here else []


static func _other(p: Array, w: String) -> String:
	return p[1] if p[0] == w else p[0]


func _shares_feet(w: String) -> bool:
	return FEET.any(func(f: Array) -> bool: return culprit in f and w in f)


func _mix(a: Array) -> void:
	for i in range(a.size() - 1, 0, -1):
		var j := _rng.randi() % (i + 1)
		var t: Variant = a[i]
		a[i] = a[j]
		a[j] = t


func key(who: String, what: String) -> String:
	return "bo_%s_%s" % [d["people"][who]["short"], what]


func present() -> Array:
	return people.keys().filter(func(w: String) -> bool: return bool(people[w]["here"]))


func at(where: String) -> Array:
	return present().filter(func(w: String) -> bool: return String(d["people"][w]["at"]) == where and not bool(people[w]["up"]))


func dark() -> bool:
	return part >= 2


func dish(item: String) -> Dictionary:
	return d["menu"][item]


func total(items: Array) -> float:
	var t := 0.0
	for i: String in items:
		t += float(dish(i)["price"])
	return t


# ── what can be done ──

func offers(where := "") -> Array:
	var out: Array = []
	if over != "" or talking != "":
		return out
	var s := spot if where == "" else where
	for who: String in at(s):
		var p: Dictionary = people[who]
		if p["stage"] == "new":
			out.append(_o("order:" + who, who, "Take the order"))
		elif p["stage"] == "more":
			out.append(_o("add:" + who, who, "See what else"))
		var had := {}
		for h: Dictionary in hands:                       # what they are waiting for first
			if not had.has(h["item"]) and not bool(h.get("free", false)) and h["item"] in p["due"]:
				had[h["item"]] = true
				out.append(_o("put:%s:%s" % [who, h["item"]], who, "Set down the " + String(dish(h["item"])["short"])))
		if part == 3 and who == sought and bool(hl.get("heard", false)) and not p["said"].has("told"):
			out.append(_o("tell:" + who, who, "Tell them who's outside"))
		if not dark():
			if p["stage"] != "new" and not p["said"].has("hello"):
				out.append(_o("talk:" + who, who, "Talk for a minute"))
		elif part != 3 or who != sought or p["said"].has("told") or not bool(hl.get("heard", false)):
			if not _asks(who).is_empty():
				out.append(_o("quiet:" + who, who, "Put out the candle and talk" if p["lit"] else ("Cover the light and talk" if light else "Talk in the dark")))
			if light and not p["said"].has("lit") and not p["lit"]:
				out.append(_o("bylight:" + who, who, "Talk with the light on"))
		if dark() and p["lit"]:
			out.append(_o("unlit:" + who, who, "Take the candle away"))
		elif dark() and candles > 0:
			out.append(_o("lit:" + who, who, "Leave a candle"))
		if not p["billed"]:
			for i in slips.size():
				out.append(_o("bill:%s:%d" % [who, i], who, "Give a bill: " + slip_says(slips[i])))
		if hands.any(func(h: Dictionary) -> bool: return bool(h.get("free", false))) and p["stage"] != "new":
			out.append(_o("gift:" + who, who, "Give them the extra pie"))
	match s:
		"counter":
			if not pad.is_empty():
				out.append(_o("rail", "hector", "Hand in the order" if pad.size() == 1 else "Hand in %d orders" % pad.size()))
			for i in up.size():
				if hands.size() < HANDS:
					out.append(_o("take:%d" % i, "pass", "Take the " + String(dish(up[i]["item"])["short"])))
			if dark() and not "up" in notes:
				out.append(_o("ask", "hector", "Ask who was up"))
			elif not _told.has("hk3"):
				out.append(_o("chat", "hector", "Talk to Hector"))
			if hands.size() < HANDS and pot > 0:
				out.append(_o("pour", "coffee", "Pour a coffee" + ("" if not dark() else "  (%d left)" % pot)))
			if people.values().any(func(p: Dictionary) -> bool: return p["here"] and not (p["tab"] as Array).is_empty() and not p["billed"]):
				out.append(_o("print", "till", "Print a bill" if not dark() else "Write out a bill"))
			if dark() and not light:
				out.append(_o("light", "light", "Find the flashlight"))
			for h: Dictionary in hands:
				if not present().any(func(w: String) -> bool: return h["item"] in people[w]["due"]) and not bool(h.get("free", false)):
					out.append(_o("back:" + String(h["item"]), "pass", "Put back the " + String(dish(h["item"])["short"])))
					break
			if not _told.has("dog2"):
				out.append(_o("pet", "faith", "Say her name"))
			if part == 4 and present().size() >= 3 and present().all(func(w: String) -> bool: return (people[w]["due"] as Array).is_empty() and people[w]["stage"] != "new"):
				out.append(_o("sit", "stool", "Leave it dark, and sit down"))
		"kitchen":
			if dark():
				if not trace in notes:
					out.append(_o("panel", "panel", "Look at the breaker box"))
				out.append(_o("lights", "panel", "Turn the lights on"))
		"door":
			if part == 3:
				out.append(_o("knock", "glass", "See what they want" if not bool(hl["heard"]) else "Go back to the glass"))
	return out


func _o(id: String, on: String, label: String) -> Dictionary:
	return {"id": id, "on": on, "label": label, "cost": 0, "why": ""}


func slip_says(s: Dictionary) -> String:
	var n := {}
	for i: String in s["items"]:
		n[i] = int(n.get(i, 0)) + 1
	var out := PackedStringArray()
	for i: String in n:
		out.append(String(dish(i)["short"]) + ("" if n[i] == 1 else " x%d" % n[i]))
	return "%s, $%.2f" % [", ".join(out), s["total"]]


func can() -> Array:
	var out: Array = []
	if over != "":
		return out
	if talking != "":
		for i in rows.size():
			out.append("reply:%d" % i)
		return out
	for o: Dictionary in offers():
		out.append(o["id"])
	for s: String in d["spots"]:
		if s != spot:
			out.append("walk:" + s)
	out.append("wait")
	return out


## what can be asked of somebody in the dark
func _asks(who: String) -> Array:
	var said: Dictionary = people[who]["said"]
	var out: Array = []
	if not said.has("heard"):
		out.append({"id": "heard", "say": "bo_j_heard"})
	if not said.has("kind"):
		out.append({"id": "kind", "say": key(who, "dr_kind")})
	if not said.has("owned") and not known and (people[who]["trust"] > -2) and int(said.get("denied", -9)) != int(people[who]["trust"]):
		out.append({"id": "you", "say": "bo_j_you"})
	if not said.has("fine"):
		out.append({"id": "fine", "say": "bo_j_fine", "hides": true})
	return out if out.size() > 1 else []


# ── doing it ──

func act(id: String) -> Array:
	if not id in can():
		return []
	var ev: Array = []
	var w := id.get_slice(":", 1)
	_busy = false
	match id.get_slice(":", 0):
		"walk":
			ev.append({"ev": "walk", "from": spot, "to": w})
			spot = w
			_tick(ev)
		"wait":
			var k := "bo_listen" if not _told.has("listen") else "bo_listen_2"
			_told["listen"] = true
			_conv_at = mini(_conv_at, clock + 1)
			ev.append({"ev": "wait", "line": k if int(_told.get("listens", 0)) < 2 else ""})
			_told["listens"] = int(_told.get("listens", 0)) + 1
			_tick(ev)
		"order":
			var p: Dictionary = people[w]
			p["stage"] = "eating"
			p["last"] = clock
			for wave: Array in p["waves"]:
				(p["tab"] as Array).append_array(wave)
			p["due"] = (p["waves"][0] as Array).duplicate()
			_to_pad(w, p["waves"][0])
			ev.append({"ev": "order", "who": w, "line": key(w, "order_" + String(p["alt"]))})
			_tick(ev)
		"add":
			var p: Dictionary = people[w]
			var item := String(p["add"])
			p["add"] = ""
			p["stage"] = "eating"
			p["tab"].append(item)
			p["due"] = [item]
			_to_pad(w, [item])
			ev.append({"ev": "order", "who": w, "line": "bo_add_%s_%s" % [item, d["people"][w]["short"]]})
			_tick(ev)
		"rail":
			rail.append_array(pad)
			pad = []
			ev.append({"ev": "rail", "line": _once("bo_rail")})
			_swap(ev)
			_light_grill()
			_tick(ev)
		"take":
			var q: Dictionary = up[int(w)]
			up.remove_at(int(w))
			hands.append({"item": q["item"], "age": q["age"], "free": q["who"] == ""})
			ev.append({"ev": "take", "item": q["item"]})
			_tick(ev)
		"pour":
			if dark():
				pot -= 1
			hands.append({"item": "coffee", "age": 0})
			ev.append({"ev": "pour", "line": _once("bo_pour") if pot > 0 else "bo_pour_last"})
			_tick(ev)
		"back":
			for h: Dictionary in hands:
				if h["item"] == w:
					hands.erase(h)
					break
			ev.append({"ev": "back", "item": w, "line": ""})
			_tick(ev)
		"gift":
			for h: Dictionary in hands:
				if bool(h.get("free", false)):
					hands.erase(h)
					break
			people[w]["trust"] += 1
			people[w]["last"] = clock
			_ink(-1, ev)
			ev.append({"ev": "put", "who": w, "item": "pie", "line": "bo_gift"})
			_tick(ev)
		"put":
			_put(w, id.get_slice(":", 2), ev)
			_tick(ev)
		"chat":
			var i := 0
			while _told.has("hk%d" % i):
				i += 1
			_told["hk%d" % i] = true
			_ink(-1 if i > 0 else 0, ev)
			ev.append({"ev": "says", "who": "hector", "line": ["bo_hk_hello", "bo_hk_talk_1", "bo_hk_talk_2", "bo_hk_talk_3"][i]})
			_tick(ev)
		"ask":
			_note("up", ev)
			var two: Array = [culprit, decoy]
			_mix(two)
			ev.append({"ev": "says", "who": "hector", "line": "bo_hk_who"})
			for t: String in two:
				ev.append({"ev": "says", "who": "hector", "line": "bo_hk_up_" + t})
			_tick(ev)
		"print":
			talking = "till"
			rows = []
			for who: String in present():
				if not (people[who]["tab"] as Array).is_empty() and not people[who]["billed"]:
					rows.append({"id": who, "text": "%s: %s" % [d["people"][who]["name"], slip_says({"items": people[who]["tab"], "total": total(people[who]["tab"])})]})
			rows.append({"id": "", "text": "Leave it"})
			ev.append({"ev": "ask", "of": "till"})
		"light":
			light = true
			candles = int(d["candles"])
			ev.append({"ev": "light", "line": "bo_light_on"})
			_tick(ev)
		"pet":
			_told["dog2" if _told.has("dog1") else "dog1"] = true
			_ink(-1, ev)
			ev.append({"ev": "pet", "line": "bo_dog_2" if dark() else "bo_dog"})
			_tick(ev)
		"lit":
			candles -= 1
			people[w]["lit"] = true
			people[w]["ease"] = mini(int(people[w]["ease"]) + 1, int(d["people"][w]["ease"]))
			people[w]["last"] = clock
			ev.append({"ev": "candle", "who": w, "on": true, "line": _once("bo_candle_set")})
			_tick(ev)
		"unlit":
			candles += 1
			people[w]["lit"] = false
			ev.append({"ev": "candle", "who": w, "on": false, "line": "bo_candle_take"})
			_tick(ev)
		"talk":
			people[w]["said"]["hello"] = true
			people[w]["last"] = clock
			talking = w
			rows = [{"id": "r1", "say": key(w, "r_1")}, {"id": "r2", "say": key(w, "r_2")}, {"id": "r3", "say": key(w, "r_3"), "hides": true}]
			ev.append({"ev": "says", "who": w, "line": key(w, "hello")})
			ev.append({"ev": "ask", "of": w})
		"bylight":
			people[w]["said"]["lit"] = true
			people[w]["last"] = clock
			ev.append({"ev": "says", "who": w, "line": key(w, "lit")})
			_tick(ev)
		"quiet":
			var p: Dictionary = people[w]
			p["last"] = clock
			ev.append({"ev": "cover", "who": w, "line": _once("bo_cover") if not p["lit"] and light else ("bo_candle_out" if p["lit"] else ""), "candle": p["lit"]})
			p["was_lit"] = p["lit"]
			if p["lit"]:
				candles += 1
			p["lit"] = false
			if not p["said"].has("dark"):
				p["said"]["dark"] = true
				ev.append({"ev": "says", "who": w, "line": key(w, "dark")})
			talking = w
			rows = _asks(w)
			ev.append({"ev": "ask", "of": w})
		"bill":
			_bill(w, int(id.get_slice(":", 2)), ev)
			_tick(ev)
		"panel":
			_note(trace, ev)
			ev.append({"ev": "panel", "line": "bo_panel"})
			ev.append({"ev": "says", "who": "", "line": "bo_tr_" + trace})
			_tick(ev)
		"lights":
			ev.append({"ev": "panel", "line": "bo_up_1"})
			if part == 2:                                  # the hand is on the switch when they come
				_headlights(ev)
			elif part == 3:
				_come_in(ev)
			else:
				talking = "lights"
				rows = [{"id": "fuse", "say": "bo_say_fuse"}]
				for who: String in present():
					rows.append({"id": "name:" + who, "say": "bo_name_" + who})
				rows.append({"id": "me", "say": "bo_say_me"})
				ev.append({"ev": "ask", "of": "lights"})
		"knock":
			if not hl["heard"]:
				hl["heard"] = true
				ev.append({"ev": "voice", "line": "bo_vo_%s_%s" % [d["people"][sought]["short"], means]})
			talking = "door"
			rows = [{"id": "nobody", "say": "bo_j_nobody"}]
			if not hl["asked"]:
				rows.append({"id": "asks", "say": "bo_j_asks"})
			if people[sought]["here"]:
				rows.append({"id": "fetch", "say": "bo_j_fetch"})
			rows.append({"id": "wait", "say": "bo_j_wait"})
			ev.append({"ev": "ask", "of": "door"})
		"tell":
			people[w]["said"]["told"] = true
			people[w]["last"] = clock
			people[w]["trust"] += 2
			ev.append({"ev": "says", "who": "john", "line": "bo_j_door"})
			ev.append({"ev": "says", "who": w, "line": key(w, "told_" + means)})
			if means == "kind":
				ev.append({"ev": "goes", "who": w, "how": "met", "line": "bo_hl_met"})
				_gone(w)
				_drive_off("met", ev, "")
			_tick(ev)
		"sit":
			ev.append({"ev": "sit", "line": "bo_dark_1"})
			_finish("dark", 1, ["bo_dark_2"], ev)
		"reply":
			_reply(rows[int(w)], ev)
	return ev


func _once(k: String) -> String:
	if _told.has(k):
		return ""
	_told[k] = true
	return k


func _to_pad(who: String, items: Array) -> void:
	for i: String in items:
		if i != "coffee":
			pad.append({"who": who, "item": i})


func _put(who: String, item: String, ev: Array) -> void:
	var p: Dictionary = people[who]
	var i := 0
	while hands[i]["item"] != item or bool(hands[i].get("free", false)):
		i += 1
	var h: Dictionary = hands[i]
	hands.remove_at(i)
	p["last"] = clock
	(p["due"] as Array).erase(item)
	p["since"] = int(p["waited"])
	p["waited"] = 0
	served += 1
	var cold: bool = int(h["age"]) > 7
	var line := ""
	if cold:
		colds += 1
		line = "bo_cold" if colds == 1 else "bo_cold_%d" % (2 + (colds - 2) % 4)
		_ink(1, ev)
	elif item != "coffee" or not p["said"].has("fed"):
		line = _once(key(who, "give"))
		p["said"]["fed"] = true
	if dark():
		p["ease"] = mini(int(p["ease"]) + 1, int(d["people"][who]["ease"]) + 1)
	ev.append({"ev": "put", "who": who, "item": item, "line": line})
	if (p["due"] as Array).is_empty():
		if int(p["since"]) < 12 and not p["said"].has("quick"):      # fed before they had to wonder about it
			p["said"]["quick"] = true
			p["trust"] += 1
		p["eats"] = 5 if item != "coffee" else 3


# ── what is said ──

func _reply(r: Dictionary, ev: Array) -> void:
	var of := talking
	talking = ""
	var id := String(r["id"])
	rows = []
	if of == "till":
		if id != "":
			slips.append({"who": id, "items": (people[id]["tab"] as Array).duplicate(), "total": total(people[id]["tab"])})
			if slips.size() > 4:
				slips.pop_front()
			ev.append({"ev": "slip", "who": id, "line": _once("bo_print" if not dark() else "bo_write")})
		else:
			ev.append({"ev": "left"})
		return
	if r.has("say"):
		ev.append({"ev": "says", "who": "john", "line": r["say"]})
	if of == "door":
		_at_door(id, ev)
		return
	if of == "lights":
		_lights_on(id, ev)
		return
	var p: Dictionary = people[of]
	match id:
		"r1", "r2":
			p["trust"] += 1
			_ink(-1, ev)
			ev.append({"ev": "says", "who": of, "line": key(of, "a_" + id.right(1))})
		"r3":
			_ink(1, ev)
			ev.append({"ev": "says", "who": "", "line": key(of, "a_3")})
		"heard":
			p["said"]["heard"] = true
			var who_heard: Array = []
			for f: Array in FEET:
				if f[2] == feet:
					who_heard = f[3]
			if of in who_heard:
				_note(feet, ev)
				ev.append({"ev": "says", "who": of, "line": "bo_sd_%s_%s" % [feet, d["people"][of]["short"]]})
			else:
				ev.append({"ev": "says", "who": of, "line": key(of, "nothing")})
		"kind":
			p["said"]["kind"] = true
			p["trust"] += 1
			_ink(-1, ev)
			ev.append({"ev": "says", "who": of, "line": key(of, "secret")})
			if of == sought and part < 4:
				_note("sought", ev)
				ev.append({"ev": "says", "who": of, "line": key(of, means)})
		"fine":
			p["said"]["fine"] = true
			p["ease"] = mini(int(p["ease"]) + 1, int(d["people"][of]["ease"]))
			p["trust"] -= 1
			_ink(1, ev)
			ev.append({"ev": "says", "who": "", "line": "bo_j_fine_a"})
		"you":
			if of == culprit and int(p["trust"]) >= 2:
				p["said"]["owned"] = true
				known = true
				_note("owned", ev)
				_ink(-1, ev)
				ev.append({"ev": "says", "who": of, "line": key(of, "own_1")})
				ev.append({"ev": "says", "who": of, "line": key(of, "own_2")})
				talking = of
				rows = [{"id": "keep", "say": "bo_j_why_keep"}, {"id": "tell", "say": "bo_j_why_tell"}]
				ev.append({"ev": "ask", "of": of})
				return
			if of != culprit:
				p["trust"] -= 1
			p["said"]["denied"] = int(p["trust"])            # the same question gets another answer only once something has changed between you
			ev.append({"ev": "says", "who": of, "line": key(of, "deny")})
		"keep":
			kept = true
			p["trust"] += 1
			ev.append({"ev": "says", "who": "", "line": "bo_keep_a"})
		"tell":
			ev.append({"ev": "says", "who": "", "line": "bo_tell_a"})
	ev.append({"ev": "uncover", "who": of, "candle": bool(p.get("was_lit", false))})
	if bool(p.get("was_lit", false)):
		p["was_lit"] = false
		p["lit"] = true
		candles -= 1
	_tick(ev)


func _note(k: String, ev: Array) -> void:
	if not k in notes:
		notes.append(k)
		ev.append({"ev": "note", "k": k})


func _ink(by: int, ev: Array) -> void:
	if by == 0:
		return
	var was := inertia
	inertia = clampi(inertia + by, 0, int(d["inertia_full"]))
	if was != inertia:
		ev.append({"ev": "inertia", "by": inertia - was})


# ── bills ──

func _bill(who: String, i: int, ev: Array) -> void:
	var s: Dictionary = slips[i]
	slips.remove_at(i)
	var p: Dictionary = people[who]
	p["last"] = clock
	var g: Dictionary = d["people"][who]
	if String(s["who"]) != who:
		ev.append({"ev": "bill", "who": who, "how": "wrong", "line": key(who, "bill_wrong")})
		p["trust"] += int(g["wrong"])
		_ink(-1 if int(g["wrong"]) > 0 else 1, ev)
		if who == "patron":                               # pays it, whoever it was
			p["billed"] = true
			tips += 0.0
			_will_go(who, 4)
		return
	if s["items"] != p["tab"]:
		ev.append({"ev": "bill", "who": who, "how": "old", "line": "bo_stale"})
		return
	p["billed"] = true
	var done: bool = p["stage"] in ["done", "more"]
	p["add"] = ""
	if p["stage"] == "more":
		p["stage"] = "done"
	ev.append({"ev": "bill", "who": who, "how": "ok" if done else "early", "line": key(who, "bill_ok" if done else "bill_early")})
	tips += float(s["total"]) * float(g["tip"]) * (1.0 if done else float(g["early_tip"])) + (10.0 if who == "nicola" and done else 0.0)
	if not done:
		p["trust"] += int(g["early"])
		_ink(-1 if int(g["early"]) > 0 else (1 if int(g["early"]) < 0 else 0), ev)
	else:
		_ink(-1, ev)
	var after := int(g["leaves_ok" if done else "leaves_early"])
	if after >= 0:
		_will_go(who, after)


func _will_go(who: String, after: int) -> void:
	people[who]["goes"] = clock + after


# ── a minute goes by ──

func _tick(ev: Array) -> void:
	if over != "":
		return
	clock += 1
	_people(ev)
	_kitchen(ev)
	if over != "":
		return
	if part == 1:
		if clock % 6 == 0:
			_ink(1, ev)
		_toward_dark(ev)
	else:
		_in_the_dark(ev)
	if not _busy and part != 3 and over == "" and _hush < 0:
		_talk_among(ev)
		if not _busy:
			_happens(ev)
	if inertia >= int(d["inertia_full"]) and over == "":
		_finish("furniture", -1, ["bo_furniture"], ev)


func _people(ev: Array) -> void:
	for who: String in people.keys():
		var p: Dictionary = people[who]
		if not p["here"]:
			if not p["gone"] and clock >= int(p["comes"]) and part == 1 and _hush < 0:
				p["here"] = true
				p["last"] = clock
				_busy = true
				ev.append({"ev": "comes", "who": who, "line": key(who, "in")})
			continue
		if p["up"]:
			continue
		if int(p["goes"]) >= 0 and clock >= int(p["goes"]) and not _busy and (part == 2 and who != culprit or part == 4 or part == 1 and not who in [culprit, decoy, sought] and present().size() > 4 and _hush < 0):
			p["goes"] = -1
			_busy = true
			ev.append({"ev": "goes", "who": who, "how": "paid", "says": key(who, "goes") if who == "stranger" else "", "line": "bo_leaves_cash" if who == "stranger" else ""})
			_gone(who)
			continue
		if int(p["eats"]) > 0:
			p["eats"] -= 1
			if int(p["eats"]) == 0:
				p["wave"] += 1
				if int(p["wave"]) < (p["waves"] as Array).size():
					p["due"] = (p["waves"][p["wave"]] as Array).duplicate()
					for i: String in p["due"]:
						if i != "coffee":
							rail.append({"who": who, "item": i})
					ev.append({"ev": "wave", "who": who, "line": _once("bo_wave"), "says": _once("bo_hk_wave")})
					_swap(ev)
				elif String(p["add"]) != "" and _can_make(String(p["add"])):
					p["stage"] = "more"
					ev.append({"ev": "more", "who": who})
				else:
					p["stage"] = "done"
					if who == "stranger" and not p["billed"]:         # he never asks for it
						tips += 2.0
						_will_go(who, 8)
					ev.append({"ev": "done", "who": who})
		elif not (p["due"] as Array).is_empty() or p["stage"] == "new":
			p["waited"] += 1
			if int(p["waited"]) == 14:
				p["trust"] -= 1
	if dark() and part != 3 and over == "" and (lost >= 3 or present().is_empty() and lost >= 1):
		_finish("empty", -1, ["bo_empty"], ev)


func _gone(who: String) -> void:
	var p: Dictionary = people[who]
	p["here"] = false
	p["gone"] = true
	if p["lit"]:
		p["lit"] = false
		candles += 1
	pad = pad.filter(func(q: Dictionary) -> bool: return q["who"] != who)
	rail = rail.filter(func(q: Dictionary) -> bool: return q["who"] != who)
	cook = cook.filter(func(q: Dictionary) -> bool: return q["who"] != who)


# ── the grill ──

func _can_make(item: String) -> bool:
	return not dark() or String(dish(item).get("needs", "")) != "power"


func _light_grill() -> void:
	while cook.size() < 2 and not rail.is_empty():
		var q: Dictionary = rail.pop_front()
		cook.append({"who": q["who"], "item": q["item"], "left": int(dish(q["item"])["cook"])})


func _kitchen(ev: Array) -> void:
	_light_grill()
	for q: Dictionary in cook:
		q["left"] -= 1
	for q: Dictionary in cook.filter(func(c: Dictionary) -> bool: return int(c["left"]) <= 0):
		cook.erase(q)
		up.append({"who": q["who"], "item": q["item"], "age": 0})
		ev.append({"ev": "up", "item": q["item"], "line": ["bo_hk_up", "bo_hk_up_2", ""][mini(int(_told.get("ups", 0)), 2)]})
		_told["ups"] = int(_told.get("ups", 0)) + 1
	for q: Dictionary in up + hands:
		q["age"] += 1
	_light_grill()


## with the power out some of it can't be made: they get what Hector gives them, and a bill that was printed before is wrong now
func _swap(ev: Array) -> void:
	if not dark():
		return
	var any := false
	for q: Dictionary in pad + rail + cook:
		if not _can_make(q["item"]):
			var p: Dictionary = people[q["who"]]
			var now := "skillet"
			(p["due"] as Array).erase(q["item"])
			(p["tab"] as Array).erase(q["item"])
			p["due"].append(now)
			p["tab"].append(now)
			for wave: Array in p["waves"]:
				if q["item"] in wave:
					wave.erase(q["item"])
					wave.append(now)
			q["item"] = now
			any = true
	if any:
		ev.append({"ev": "says", "who": "hector", "line": _once("bo_hk_swap")})


# ── before the dark, and in it ──

func _toward_dark(ev: Array) -> void:
	if _hush >= 0:
		_hush += 1
		var two: Array = [culprit, decoy]
		if int(hash(clock * 31 + served)) % 2 == 0 and _hush == 1:
			_told["swap2"] = true
		if _told.has("swap2"):
			two.reverse()
		if _hush <= 2:
			people[two[_hush - 1]]["up"] = true
			ev.append({"ev": "gets_up", "who": two[_hush - 1]})
		else:
			_hush = -1
			part = 2
			dark_at = clock
			for w: String in people:
				people[w]["up"] = false
				people[w]["last"] = clock
				people[w]["said"].erase("denied")
			ev.append({"ev": "click", "lines": ["bo_click", "bo_click_2", "bo_click_3"]})
			ev.append({"ev": "says", "who": "hector", "line": "bo_hk_dark"})
			_swap(ev)
			_conv_at = clock + 4
			_hap_at = clock + 6
			_busy = true
		return
	var all_in := people.values().all(func(p: Dictionary) -> bool: return p["here"] or p["gone"])
	var ordered := people.values().filter(func(p: Dictionary) -> bool: return p["stage"] != "new").size()
	if all_in and clock >= 20 and (served >= int(d["dark_after"]) and ordered >= 4 or clock >= 44):
		_hush = 0
		_busy = true


func _in_the_dark(ev: Array) -> void:
	var gone_by := clock - dark_at
	if part == 3:
		hl["left"] -= 1
		if int(hl["left"]) <= 0:
			ev.append({"ev": "voice", "line": "bo_vo_late"})
			_come_in(ev)
		elif int(hl["left"]) == 4:
			ev.append({"ev": "knocks"})
		return
	if gone_by % 5 == 0:
		for who: String in present():
			var p: Dictionary = people[who]
			if p["lit"] or who == "stranger" or clock - int(p["last"]) < 6:
				continue
			p["ease"] -= 1
			if int(p["ease"]) == 1 and not p["said"].has("uneasy") and not _busy:
				p["said"]["uneasy"] = true
				_busy = true
				ev.append({"ev": "says", "who": who, "line": key(who, "uneasy"), "aside": true})
			elif int(p["ease"]) <= 0 and not _busy:
				_busy = true
				lost += 1
				ev.append({"ev": "goes", "who": who, "how": "lost", "says": key(who, "goes"), "line": ""})
				_gone(who)
				_ink(1, ev)
	if part == 2 and gone_by >= int(d["lights_after"]) + (hash(culprit + sought + means) % 5) and not _busy:
		_headlights(ev)


# ── what the room does by itself ──

func _talk_among(ev: Array) -> void:
	if clock < _conv_at:
		return
	var may: Array = (d["talks"] as Array).filter(func(c: Dictionary) -> bool:
		return not _told.has("cv_" + String(c["id"])) and String(c["when"]) == ("dark" if dark() else "light") and (c["who"] as Array).all(func(w: String) -> bool: return w == "hector" or people.has(w) and people[w]["here"] and not people[w]["up"]))
	if may.is_empty():
		_conv_at = clock + 3
		return
	var c: Dictionary = may[_rng.randi() % may.size()]
	_told["cv_" + String(c["id"])] = true
	_conv_at = clock + 3 + _rng.randi() % 3
	_busy = true
	if _told.get("listens", 0) > 0 and ev.any(func(e: Dictionary) -> bool: return e["ev"] == "wait"):
		_ink(-1, ev)
	ev.append({"ev": "among", "who": c["who"], "lines": c["lines"]})


func _happens(ev: Array) -> void:
	if clock < _hap_at:
		return
	_hap_at = clock + 5 + _rng.randi() % 4
	var lit: Array = present().filter(func(w: String) -> bool: return people[w]["lit"])
	var may: Array = []
	if not dark():
		may = ["moth", "tip", "clock", "rain", "glass", "ring"]
		if not cook.is_empty():
			may.append("burn")
		if clock > 8:
			may.append("extra")
	else:
		may = ["flash", "share", "hum", "pan", "flame"]
		if not lit.is_empty():
			may.append_array(["draft", "draft"])
	may = may.filter(func(h: String) -> bool: return not _told.has("hp_" + h))
	if may.is_empty():
		return
	var h: String = may[_rng.randi() % may.size()]
	_told["hp_" + h] = true
	_busy = true
	var line := ("bo_hd_" if dark() else "bo_hp_") + h
	match h:
		"moth":
			_ink(-1, ev)
		"tip":
			_ink(-1, ev)
			tips += 5.0
		"clock", "ring":
			_ink(1, ev)
		"rain":
			for w: String in people:
				if int(people[w]["goes"]) >= 0:
					people[w]["goes"] = int(people[w]["goes"]) + 4
		"glass":
			_ink(-1, ev)
		"burn":
			cook[0]["left"] = int(dish(cook[0]["item"])["cook"]) + 1
			line = "bo_hk_burn"
		"extra":
			up.append({"who": "", "item": "pie", "age": 0})
			line = "bo_hk_extra"
		"flash", "flame", "pan", "hum", "share":
			for w: String in present():
				if h != "flash" and (h != "flame" or d["people"][w]["at"] == "counter"):
					people[w]["ease"] = mini(int(people[w]["ease"]) + 1, int(d["people"][w]["ease"]))
		"draft":
			var w: String = lit[_rng.randi() % lit.size()]
			people[w]["lit"] = false
			candles += 1
			ev.append({"ev": "candle", "who": w, "on": false, "line": ""})
	ev.append({"ev": "happens", "what": h, "line": line, "says": "hector" if line.begins_with("bo_hk") else ""})


# ── the headlights ──

func _headlights(ev: Array) -> void:
	part = 3
	_busy = true
	hl = {"left": int(d["patience"]), "heard": false, "seen": false, "asked": false}
	ev.append({"ev": "headlights", "lines": ["bo_hl_1", "bo_hk_lights", "bo_hl_2"]})


func _at_door(id: String, ev: Array) -> void:
	match id:
		"asks":
			hl["asked"] = true
			hl["left"] = maxi(int(hl["left"]) - 1, 1)
			ev.append({"ev": "voice", "line": "bo_vo_ask_" + means})
		"wait":
			pass
		"fetch":
			ev.append({"ev": "goes", "who": sought, "how": "met" if means == "kind" else "taken", "line": "bo_hl_met" if means == "kind" else "bo_hl_taken"})
			_gone(sought)
			_drive_off("met" if means == "kind" else "taken", ev, "")
			if means == "hard":
				_ink(2, ev)
		"nobody":
			if people[sought]["here"] and people[sought]["lit"]:          # they can see in: a candle has a face behind it
				if hl["seen"]:
					_come_in(ev)
				else:
					hl["seen"] = true
					ev.append({"ev": "voice", "line": "bo_vo_see"})
			else:
				if kept and people[culprit]["here"] and culprit != sought:
					ev.append({"ev": "says", "who": "", "line": "bo_hl_ally"})
				ev.append({"ev": "voice", "line": "bo_vo_go_" + means})
				_drive_off("covered" if means == "hard" else "sent", ev, "bo_hl_gone" if means == "hard" else "bo_hl_sad")
				if means == "hard":
					_ink(-2, ev)
	_tick(ev)


func _come_in(ev: Array) -> void:
	if people[sought]["here"]:
		ev.append({"ev": "goes", "who": sought, "how": "met" if means == "kind" else "taken", "line": "bo_hl_met" if means == "kind" else "bo_hl_taken"})
		_gone(sought)
		_drive_off("met" if means == "kind" else "taken", ev, "")
	else:
		_drive_off("covered", ev, "bo_hl_gone")


func _drive_off(how: String, ev: Array, line: String) -> void:
	hl_end = how
	part = 4
	_conv_at = clock + 3
	_hap_at = clock + 4
	ev.append({"ev": "drives_off", "how": how, "line": line})


# ── the lights, and how it ends ──

func _lights_on(id: String, ev: Array) -> void:
	ev.append({"ev": "lights_on", "line": "bo_up_2"})
	var taken := hl_end == "taken"
	match id:
		"fuse":
			if taken:
				_finish("taken", -1, ["bo_taken_end"], ev)
			elif known:
				_finish("kept", 1, ["bo_kept"], ev)
			else:
				_finish("never", 0, ["bo_never"], ev)
		"me":
			if taken:
				_finish("taken", -1, ["bo_taken_end"], ev)
			elif known:
				_finish("me", 1, ["bo_me"], ev)
			else:
				_finish("me_blind", 0, ["bo_me_blind"], ev)
		_:
			var who := id.get_slice(":", 1)
			if who != culprit:
				ev.append({"ev": "says", "who": who, "line": "bo_wrong_name"})
				ev.append({"ev": "goes", "who": who, "how": "lost", "line": "bo_wrong_goes"})
				_gone(who)
				_finish("wrong", -1, [], ev)
			elif taken:
				_finish("taken", -1, ["bo_right", "bo_taken_end"], ev)
			else:
				_finish("right", 1, ["bo_right_own" if int(people[who]["trust"]) >= 3 else "bo_right"], ev)


func _finish(how: String, win: int, lines: Array, ev: Array) -> void:
	over = how
	won = win
	end_lines.assign(lines)
	var of: Array = []
	for w: String in [culprit, sought, decoy] + people.keys():
		if not w in of and (people[w]["here"] or people[w]["gone"]):
			of.append(w)
	if how in ["kept", "right", "me", "dark", "never", "me_blind"]:
		for w: String in of.slice(0, 3):
			end_lines.append(key(w, "ep_stay" if people[w]["here"] and how != "dark" else "ep_gone") if how != "dark" or people[w]["gone"] else "")
		end_lines.assign(end_lines.filter(func(k: String) -> bool: return k != ""))
		end_lines.append("bo_ep_hector")
		end_lines.append("bo_last")
	else:
		end_lines.append("bo_last_lose")
	ev.append({"ev": "ends", "how": how})
