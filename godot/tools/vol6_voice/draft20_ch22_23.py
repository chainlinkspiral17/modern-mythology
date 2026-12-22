"""Vol 6 voice pass, fork F (2026-12-22): Ch 22-23, the book's ending — Bianca's
Saturday (Carlos, Rosa, Eileen's kouglof), the Centro inventory (Diego, BT, Doug),
Vinton (Ben at TE-1, the two coaches' wives), the Foxhole (Jesse's bridge), the
town at one fifteen, the Sunday (Gracie's sticker queen ceremony, Linda's porch,
Sammy and UT-Austin, Bianca's letter to Mike), and Sleep.

Andy: "the second half has its own vibe" — its slow, repeating, adult register is
kept (Bianca's four-eleven, Don's five oh-two light, the Rosa call, Doug's
reveal, the Spanish kitchen, Bianca's letter, the closing roll of the town are
untouched). What changes: the teens stop answering in "Yeah" and "Okay" (Jesse
trips over the words he means — "I played the — yeah"; Sammy talks a mile a
minute about early decision; Maya hedges and jokes; Ben gets his line on Linda's
porch — "I'm not going far"); adults get a little more spark (Eileen K.: "I married
the quiet kind"); and the stopwatch narration goes (four oh-three, six forty-two,
seven twenty-eight, five fifty-two, nine forty-three, midnight oh-six, twelve
thirty-one, ten forty-five ...) — clock times kept only where they are a
character's own motif (Bianca's four-eleven, ten-fourteen; Don's light; Diego's
three forty-two; Ricky's call times). Interlude cards lose their clock times.

Continuity fixed (see F_notes.md): Bianca told Carlos on Saturday that Sammy had
told her about UT-Austin "Wednesday", but Sammy tells her on Sunday as news (and
Bianca's letter says "this afternoon") — Saturday's Bianca now only sees it coming.
Jessa on Saturday morning said "Tonight is Friday night"; now "Friday's the
regular shift". Jesse at the Foxhole had been "buying [beer] at this venue since he
was nineteen" — he is seventeen; the age claim is gone. No other fact changed.
Rules: lore/_VOL6_VOICES.md.
"""

BI = "vol6_ch22_bianca"
IN = "vol6_ch22_inventory"
VI = "vol6_ch22_vinton"
FX = "vol6_ch22_foxhole"
SU = "vol6_ch22_sunday"
S23 = "vol6_ch23_sunday"
SL = "vol6_ch23_sleep"

TEXT = {
    # ── Bianca's Saturday ──────────────────────────────────────────────────
    (BI, 26): "[shot:insert clock][sfx:vn_fridge_cycle 0.4 @37%]The kitchen clock, on the wall above the toaster, ticks. The refrigerator hums itself up, and after a while hums itself back down. The cul-de-sac stays dark.",
    (BI, 46): "Carlos. You actually did it.",
    (BI, 52): "Course. Don't make it a whole thing.",
    (BI, 54): "So. How are you. Really. Not the fine one.",
    (BI, 59): "Yeah?",
    (BI, 69): "Sammy's going to be all right. She's been working at the Kwik Stop. She's been — Carlos, she's been so brave this summer it scares me.",
    (BI, 71): "She's going to apply early to UT-Austin. She hasn't told me yet. She will. I can see it on her every time she walks past the computer.",
    (BI, 176): "I'm sorry, I should've called. I was at the bakery and I bought too much — I always buy too much — and I've been walking it around the cul-de-sac like a stray. Anita wasn't home.",
    (BI, 177): "Maya's grandmother is asleep on her porch, and I am not waking that woman up. You're home. Please. Take a kouglof.",

    # ── the Centro inventory ───────────────────────────────────────────────
    (IN, 6): "[mood:kitchen_practical][shot:insert scanner]By the time the sky outside the loading dock is going grey, Diego is in canned soup, on his fourth pass, with Russell at the head of the aisle reading codes off the master sheet in the half-voice Russell uses for inventory nights —",
    (IN, 17): "I know, Russell.",
    (IN, 19): "[shot:closeup person]Stragglers always count. You say it every aisle. I'm going to hear it in my sleep.",
    (IN, 37): "Before six he had passed the head of the cereal aisle. BT had looked up. BT had nodded. Diego had nodded. Nothing else. They have not spoken since the taqueria run Tuesday morning.",
    (IN, 66): "[shot:closeup bt]Just before seven, BT comes around the end of the aisle.",
    (IN, 104): "That's a whole conversation, for Doug.",
    (IN, 125): "When canned soup is done, Russell is already waiting at the end of the aisle.",
    (IN, 128): "Forty minutes. Sure. Easy.",
    (IN, 130): "A little before eight, the inventory is done.",
    (IN, 151): "Anytime. Thanks for scanning. My wrist says thanks.",
    (IN, 156): "The dock door closes.",
    (IN, 204): "Jessa comes in a few minutes later. She does not, on entering, ask what is happening. Jessa is fifty-two and has been running this night team for nine years and can read a break room. She crosses to the coffee pot.",
    (IN, 222): "[shot:closeup jessa]Jessa comes back. She sits in the chair across from him.",
    (IN, 229): "Okay. Thanks. I — okay.",
    (IN, 244): "...Okay. I'll — okay, Jessa.",
    (IN, 246): "Sleep good. Friday's the regular shift. I'll see you at ten.",

    # ── Vinton ─────────────────────────────────────────────────────────────
    (VI, 5): "[mood:day_bright][shot:insert bus]The Vinton bus pulls into the lot just after four.",
    (VI, 12): "The Vinton kids start coming off. They are, by their bulk through the bus door, about the same size as the Texas team. Their pads are a different color.",
    (VI, 35): "[shot:closeup eileen]Eileen is in the parking lot.",
    (VI, 125): "[shot:establish]Then it's halftime.",
    (VI, 138): "[shot:closeup linda]Linda Guidry comes up the bleacher steps.",
    (VI, 150): "Yeah. That's — yeah.",
    (VI, 152): "Then you know.",
    (VI, 203): "[shot:insert booth]Coach K had emailed Coach Guidry on Wednesday to tell him about it. The Vinton team — twenty kids — pulls in after ten. Coach Guidry has the long booth at the back. The Vinton team takes the two tables in the corner.",
    (VI, 205): "[shot:insert register]Hugo at the window is, two minutes later, running orders through faster than he has ever run orders through on a Saturday night.",
    (VI, 212): "Is that a prescription?",
    (VI, 214): "[shot:closeup person]Colorado.",
    (VI, 218): "All right, Linda. You win.",
    (VI, 220): "It's all right. I married the quiet kind. Bossy's a nice change.",
    (VI, 226): "The two of them, across the table at the taqueria in mid-August in Texas, late, after their first game day together in five months, look at each other without performing anything.",

    # ── the Foxhole ────────────────────────────────────────────────────────
    (FX, 6): "[sfx:vn_engine_off 0.35 @72%][sfx:vn_pull_in 0.4]Jesse pulls into the lot a little before six. The Civic has been making a noise since June that he has been not addressing. The noise had been louder on the drive over. He cuts the engine. He sits for a count with both hands on the wheel.",
    (FX, 15): "[shot:insert unit]Two doors down at the back of the strip mall is the unit — the unit Jesse has been watching since June, the unit with the white panel van that comes Tuesday and Wednesday nights between eleven and one, the unit that is, this evening, dark.",
    (FX, 30): "Em. Hey. Hi.",
    (FX, 33): "[shot:closeup person_b]Fine. They're fine. They're hands.",
    (FX, 35): "Some? Like — some. Four hours. In the car. That counts.",
    (FX, 37): "Got it. Mostly. I've got it. Ask me again in an hour.",
    (FX, 51): "The sound check moves through the kit, through Nate's bass, through Em's mic, through Jesse's Telecaster. Ricky takes about twenty minutes, and then he is satisfied.",
    (FX, 69): "[shot:closeup person_b]Yeah. Yes. I'm — yeah. Good. I'm good. Is it hot in here? It's hot in here.",
    (FX, 71): "Root walk. High-hat. Bridge does what it does. Okay. Yeah, Carl.",
    (FX, 73): "What. Yeah?",
    (FX, 82): "[sfx:vn_knock_two @30%]Then Ricky knocks on the door. He says: Five. He goes.",
    (FX, 95): "[shot:insert setlist]The set list — written on the back of the same flyer the bridge is on — is at his feet, taped to the floor with the masking tape Ricky put down at sound check.",
    (FX, 148): "[sfx:vn_applause 0.4 @22%]And then the set is over. The applause is what a small Texas venue audience gives a band that, in forty-five minutes, they have decided to remember.",
    (FX, 167): "Yeah. I — yeah.",
    (FX, 169): "[shot:closeup person_b]I played it. I played it, Em. I played the — yeah.",
    (FX, 175): "You too. Good — you were — good work. Yeah.",
    (FX, 185): "[shot:insert beer]Jesse, at the bar in the back, drinks a beer he is nowhere near old enough to buy. The bartender, who knows, does not ask. The bartender slides him the bottle. He drinks.",
    (FX, 195): "[shot:closeup person]I'm gonna — I should go. I'm gonna head.",
    (FX, 202): "The lot after midnight is mostly cars. The Civic is two rows back. He starts walking toward it. He gets halfway across the lot.",
    (FX, 209): "He doesn't find out tonight which one it is.",
    (FX, 213): "[sfx:vn_door_open 0.4 @81%]He pulls into his parents' driveway. The kitchen light is on. He gets out. He goes up the walk. He opens the front door quietly.",
    (FX, 219): "[shot:closeup doorway]Jesse, in the kitchen doorway, has no idea what to say. He has just spent forty-five minutes saying things into a microphone, and there is nothing left.",

    # ── the town at one fifteen ────────────────────────────────────────────
    (SU, 8): "Jim is already asleep with the shirt on, which is the first time in four years Jim has, on a Saturday, fallen asleep in a shirt he means to wear in the morning.",
    (SU, 20): "Sammy had come home from her shift smelling like hot dogs and glass cleaner, and they had eaten dinner together, and Sammy had gone out to some thing one of her friends was doing and come back by ten, talking a mile a minute about nothing in particular.",
    (SU, 32): "[sfx:vn_lock 0.45 @18%]She goes inside. She locks the back door. She goes upstairs. She passes the door to Sammy's room — open about three inches, the way Sammy sleeps. She does not look in. She gets into bed.",

    # ── Sunday ─────────────────────────────────────────────────────────────
    (S23, 16): "You're the best, abuela.",
    (S23, 20): "[shot:closeup person]Don't remind me.",
    (S23, 22): "Senior year. Somehow.",
    (S23, 53): "In the next cul-de-sac over, the Caldwell front yard has been arranged for the small specific event Anita has been organizing for two weeks.",
    (S23, 66): "[shot:insert cake]The Hendersons arrive first. Eileen has the cinnamon coffee cake in the small white box from the bakery. Jim is beside her, in the careful clothes he has been wearing this summer for any public appearance.",
    (S23, 70): "Ben arrives right behind them. He is in the same clothes he wore to the Caldwell porch on Friday night, plus a clean t-shirt and, by his own small Sunday concession to the occasion, a button-down over the t-shirt that he has not buttoned.",
    (S23, 73): "The thing begins exactly on time, because Bill.",
    (S23, 100): "[shot:insert photo]The picture is taken by Maya with Anita's phone. The picture is Gracie in the center, holding the third sticker book up, with Bill at her left and Anita at her right, the cake in front of them on the table.",
    (S23, 106): "The thing ends when the cake does.",
    (S23, 121): "The three of them sit on the porch in the Sunday quiet.",
    (S23, 123): "Yes ma'am.",
    (S23, 124): "Ugh. Yes.",
    (S23, 126): "I'm not going far. Wherever it is. I'm not going far.",
    (S23, 127): "[shot:closeup person_b]He says that now.",
    (S23, 133): "[shot:closeup person]You could've just said 'be nice to each other,' Grandma. But okay. That was better.",
    (S23, 135): "Eventually Ben gets up. He hugs Linda. He hugs Maya — awkwardly, the way you hug somebody you're going to see tomorrow. He drives home.",
    (S23, 140): "Yeah. If I can make my mouth do it.",
    (S23, 144): "Two days a week. Saturdays and one weeknight. Probably Wednesdays. I made a chart. Don't laugh.",
    (S23, 146): "Wednesday is the day the week settles. That's going on a T-shirt.",
    (S23, 156): "Okay. You wanted to talk. You have the face.",
    (S23, 157): "I don't have a face. Okay. I have a face.",
    (S23, 159): "[shot:closeup sammy]Mom. I'm applying early to UT-Austin. That's — that's the thing. That's the whole thing. I'm doing it.",
    (S23, 161): "I've been thinking about it all summer. I decided last week. I wanted to tell you before school, so you'd know going in, and not, like, find the application on the printer.",
    (S23, 163): "And early decision is binding. If I get in, I go. There's no — there's no take-backs. No opt-out clause. I checked. Twice.",
    (S23, 172): "Okay. Wow. Okay. That was a lot of deciding.",
    (S23, 174): "[shot:closeup person_b]Yeah?",
    (S23, 179): "Mom. You're going to make me cry into my cereal.",
    (S23, 181): "Okay. Early. I'm applying early.",
    (S23, 186): "When I'm in Austin — if — when — I'm going to come home a lot. I'm not going to be one of those college kids who just disappears.",

    # ── Sleep ──────────────────────────────────────────────────────────────
    (SL, 14): "Mom. Is this — this is the pot roast.",
    (SL, 16): "I haven't had this pot roast since — since April. I counted. I didn't mean to count.",
    (SL, 25): "[shot:closeup person_b]What — what piano? We have a piano? Since when do we have a piano?",
    (SL, 27): "You're buying a piano. An actual piano. A piano.",
    (SL, 31): "Where does a piano even go?",
    (SL, 39): "Mom. Dad. I'm — this is — I'm really glad. That came out small. I'm really, really glad.",
    (SL, 47): "[mood:night][shot:insert notebook]Later, Jesse is in his bedroom. He has the small spiral notebook with the bridge lyric on the page. He has a different notebook open beside it — the one he uses for general song-writing, the one he has been using since 2023.",
    (SL, 61): "Ben gets home in time for dinner.",
    (SL, 66): "Yep. Day one.",
    (SL, 69): "Senior year. Weird.",
    (SL, 76): "...Thank you. Really.",
    (SL, 78): "[shot:closeup person]Okay. No thing. Not making a thing.",
    (SL, 90): "[shot:insert backpack]After dinner Ben goes upstairs. He packs his backpack for the morning. He sets the alarm for six. He's in bed before ten, like he told Linda he would be.",
    (SL, 94): "Tomorrow: early bird. Homeroom. Practice at three-thirty. Senior year. Ben runs the list twice, the way he runs every list, and then makes himself stop.",
    (SL, 103): "[shot:insert bed]She gets in bed.",
    (SL, 105): "[view:maya_bedroom_asleep]She thinks, just before sleep: Rick will say yes. Probably. Rick will say yes.",
    (SL, 110): "[shot:closeup diego]Diego, in his room, is at the desk again.",
    (SL, 120): "[shot:closeup bianca]Bianca is in bed.",
    (SL, 121): "[shot:insert book]The book — the one about the woman in her late forties and the bee balm — is on the nightstand. She had finished it on the porch this evening. The ending was — by her own internal sense — fine. Not the ending she would have written. Fine.",
    (SL, 126): "[shot:insert window~]The Geller porch light at the end of the Marin cul-de-sac is on. Don's silhouette is at the window.",
    (SL, 133): "In a different cul-de-sac, the Henderson living room light goes off. Eileen and Jim climb the stairs together.",
    (SL, 142): "[view:meadowlark_circle_night][shot:closeup bianca]In a different cul-de-sac, the Marin house has the kitchen light still on. Bianca, who had gone to bed, has gotten up again for a glass of water, is downstairs, has not yet gone back up.",
}

CHAR = {}
OPTS = {}
RETIRE = {}

CARD = {
    (BI, 4): {"text": "Saturday", "sub": "Saturday — Bianca's Kitchen"},
    (IN, 4): {"text": "Inventory", "sub": "Saturday — Centro Foods"},
    (VI, 4): {"text": "Vinton", "sub": "Saturday — School Field"},
    (FX, 4): {"text": "The Foxhole", "sub": "Saturday — New Auburn"},
    (SU, 4): {"text": "1:15 AM", "sub": "Sunday — The Town"},
    (S23, 4): {"text": "Sunday", "sub": "Sunday — Home"},
}
