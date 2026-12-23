"""Vol 6 voice pass, fork A (2026-12-22): Ch 6-10 leftovers — the interstate
call (Frasier and Claire), the fueling station (Vince walks), Tomé, Boyd's nine
minutes, Ben gets the text, the safehouse, Daisy and the butterfly, Room 318,
Diego's nightmare (light touch), the Centro night shift, sopa de pollo.

Andy: human, anxious, funny; banter not reports; no coordinates. The heist
briefing keeps its operational times (the swap at seven-thirty, Tomé at seven
thirty-three, the van inside the perimeter by five after eight) — they matter;
the stopwatch narration around Boyd and the night shift goes. Linda's monologue,
Boyd's eerie speech, Graciela's lowercase voice, and Diego's load-bearing "Yeah"s
on the dock (the scene is about how "yeah" closes a sentence) are kept.
Continuity fixes: Tomé is paid "in twenties" (the scene had "three hundred-dollar
bills"); Doyle no longer promises Diego a call to Sam "in an hour" (Ben tells her
at noon, Diego texts that night); Ch 9's "the third gear that Boyd's grandmother
heard" is his grandmother's, and the sound now says he wasn't driving by choice.
Rules: lore/_VOL6_VOICES.md.
"""

IS = "vol6_ch6_interstate"
FS = "vol6_ch6_fueling_station"
TM = "vol6_ch6_tome"
BY = "vol6_ch6_boyd"
P6 = "vol6_ch6_pit_stop"
SH = "vol6_ch6_safehouse"
B7 = "vol6_ch7_ben_room"
H3 = "vol6_ch8_hospital_318"
R9 = "vol6_ch9_room"
N10 = "vol6_ch10_night_shift"
H10 = "vol6_ch10_home"

TEXT = {
    # ── the interstate: Frasier on the line ────────────────────────────────
    (IS, 6): "The unmarked van — the one with Diego Ramos in it, the one that's been driving slow loops through southwest Texas since Wednesday night, the one Claire Moyer and her partner have been tailing three cars back in shifts,",
    (IS, 7): "six hours on, six off — is twelve miles west of them right now, parked behind a NexCorp fueling station off the FM-3411 exit, doing what Claire's notes call a high-probability scheduled stop: fuel, driver swap, a seven-minute window.",
    (IS, 8): "[shot:insert phone]Claire's on the phone, earpiece in. The voice on the other end belongs to a man she's never heard in person — a man who, until last night, she only ever called F. when she talked about him to her partner.",
    (IS, 9): "She isn't sure, even now, that F. is Frasier Temple. Maya got the name through Rick; Claire never did. All week her instructions came through a channel that didn't use names.",
    (IS, 10): "This morning, it does.",
    (IS, 13): "[shot:closeup person]Speaking.",
    (IS, 14): "Frasier Temple. Hi. Wow. You sound exactly like your emails. That's a compliment. Mostly.",
    (IS, 15): "She smiles, despite herself. She's annoyed that she smiles.",
    (IS, 16): "[shot:closeup person]You sound nothing like yours. You use a lot of semicolons.",
    (IS, 17): "Two miles north of the marker you'll see a green pickup. Mine. The driver's Hal — runs a bookshop in New Auburn, you'll like him, everybody likes Hal, it's exhausting. He's your radio relay if your line drops. He's been sitting there since five. He'll wait.",
    (IS, 19): "FM-3411 exit, the NexCorp station. The van's at pump six, on the back side. Two operatives in the van. Driver and passenger.",
    (IS, 20): "The driver's a contractor named Vince Kane — clean on paper, dirty everywhere paper isn't, you don't need the long version. In the back: Diego Ramos, and a second contractor. Boyd.",
    (IS, 21): "[shot:closeup person_b]Boyd's the one you watch. Boyd's the one who, historically, hurts the kids.",
    (IS, 22): "[shot:closeup claire~]Claire's jaw goes tight.",
    (IS, 24): "Yes. Less than he could have. The Demons have been messing with Boyd's chain of command all week. We couldn't make him a coward. We made him hesitate. That's — that's what we could do.",
    (IS, 25): "As of Wednesday: beat up, not broken. Bruises, dehydration, a moderate concussion. Nothing broken. And Claire — nothing sexual. I wanted you to know that before you got there.",
    (IS, 26): "Claire breathes out.",
    (IS, 27): "...Okay. Okay. Thank you.",
    (IS, 28): "[shot:establish]Your window is the driver swap. Seven-thirty. Vince hands off to a third contractor, Tomé, who comes in from the south in his own car.",
    (IS, 29): "During the swap, Boyd goes inside to use the restroom. Every single time. It's the only reliable gap we've found in the whole chain.",
    (IS, 30): "So Boyd's the only problem.",
    (IS, 31): "Boyd's the problem. Vince and Tomé will drive whoever pays them — they're not loyal, they're employed. Boyd's invested. Boyd's the one who'd come after you.",
    (IS, 32): "How do you want it played?",
    (IS, 33): "[shot:closeup person_b]Your partner walks up to Vince during the swap, badge out — NAPD courtesy badge. Ramirez says you can flash it.",
    (IS, 34): "He tells Vince there's a federal task force forty-five minutes out, and Vince can walk away from that van right now and never come back, or he can be standing next to it when the feds pull in.",
    (IS, 35): "Vince walks. Vince has done this before. He'll be a free man inside an hour and a hundred miles away by noon.",
    (IS, 37): "[shot:closeup person_b]Tomé shows up at seven thirty-three. By then the van's yours. He'll see the van, no Vince, some stranger at the wheel. He'll hesitate.",
    (IS, 38): "Here's the part I need from you. You walk up to Tomé. You get in his car. You ask him to drive you to the truck stop at the next exit. You pay him two hundred, cash, for the ride.",
    (IS, 39): "You tell him plans changed and he's not needed today. You ride to the next exit, you get out, you walk away. You tip him another hundred. He isn't, in any real sense, your enemy.",
    (IS, 40): "He just doesn't want to be standing next to a van full of trouble. Pay him to leave. He'll leave.",
    (IS, 41): "I've got two hundred on me.",
    (IS, 42): "Three. I'll pay you back. I am not asking you to be poor today, Claire.",
    (IS, 43): "Three hundred. Fine. Where's Boyd in all this?",
    (IS, 44): "Boyd's in the station bathroom for nine minutes. When he comes out, the van's gone — your partner and Diego heading north on FM-3411, with Hal's green pickup leading them to the safehouse.",
    (IS, 45): "Boyd walks out, sees no van, has a very bad day. He calls his handlers. By the time they answer it's five after eight and the van's inside the safehouse perimeter.",
    (IS, 46): "[shot:closeup person]Where's the safehouse?",
    (IS, 47): "You don't need to know yet. Hal does. Trust the green pickup. Everybody should trust a green pickup once in their life.",
    (IS, 48): "Claire is quiet for a second.",
    (IS, 51): "[mood:arcana_cool][shot:closeup claire]Why is Boyd in the bathroom for exactly nine minutes.",
    (IS, 53): "Because the Demon attached to that station's plumbing is going to give him gastrointestinal distress consistent with a moderate stomach bug. Uncomfortable. Not dangerous.",
    (IS, 54): "He won't be able to leave the bathroom for the whole operation. We've, ah, been working on the technique for a while. This is the first field test. I'm a little nervous, honestly.",
    (IS, 55): "[shot:insert phone]Claire stares at her phone like it just bit her.",
    (IS, 56): "Frasier. Your imps can give a man a stomach bug from a hundred miles away.",
    (IS, 57): "[shot:closeup person_b]Through the water. Yes. We considered something more — invasive — but this felt sufficient, and ethically cleaner, and frankly funnier.",
    (IS, 61): "Yeah, Claire. I know. I'm sorry. You picked the right story. Go.",
    (IS, 64): "Claire turns to her partner — Doyle, her colleague at the Chronicle for nine years and, as a small administrative fact of their working relationship, her older brother. He's been listening on the second earpiece the whole time.",
    (IS, 65): "He gives people the runs. Through pipes.",
    (IS, 67): "Claire. We are inside a story I am never going to be allowed to write.",
    (IS, 68): "Welcome to the part of journalism nobody teaches.",

    # ── the fueling station: Vince walks ───────────────────────────────────
    (FS, 8): "Boyd — late thirties, smaller than Vince, with the tight look of a man who's been holding in a small private emergency for two minutes and is about to lose — has just gone inside the station.",
    (FS, 9): "[sfx:vn_pull_in 0.3]Claire pulls up at the far pump. She and Doyle get out. Doyle heads for the van. Claire heads for the building. Tomé's car isn't here yet.",
    (FS, 16): "Doyle holds up the NAPD courtesy badge — a little leather wallet with a New Auburn shield embossed inside, which Ramirez pressed into his palm before dawn with the words: don't lose this, I have to give it back by noon.",
    (FS, 20): "Vince. I don't have time to negotiate. Your buddy Boyd's got nine minutes in that bathroom because somebody made sure of it. Your relief's two minutes out. Keys are in the ignition. I'm getting in. I'm driving.",
    (FS, 21): "The kid in the back stays alive. So do you, if you walk now. Sixty seconds. Fifty-nine.",
    (FS, 28): "Doyle picks up the keys. Gets in the van. Starts it. His hands are shaking. He lets them.",

    # ── Tomé ───────────────────────────────────────────────────────────────
    (TM, 6): "[shot:insert counter][mood:day_bright][sfx:vn_pull_in 0.25 @34%]Claire's at the counter buying a Diet Coke and a bag of pretzels she doesn't want when Tomé's car pulls in. She watches through the front window. Tomé: the third contractor, Frasier said. Vince's relief. Boyd's swap.",
    (TM, 8): "He's calling Vince, Claire figures, to confirm Vince is at the swap. Vince doesn't pick up. Tomé waits.",
    (TM, 10): "Claire pays, walks out, crosses the lot, and goes straight to Tomé's window and knocks twice — the quick, efficient knuckle-knock of a woman who has knocked on a lot of windows in a lot of parking lots.",
    (TM, 14): "Hi. Plans changed. Vince is gone. The van's been picked up. I need a ride to the next truck stop. Two hundred for the ride. Three if you don't ask questions.",
    (TM, 15): "Tomé looks at her. He's a lot younger than Vince — twenty-six, maybe twenty-eight — with the twitchy, alert look of a guy who's only been doing this a year or two and hasn't gone hard yet.",
    (TM, 17): "[shot:closeup person]Tomé. I know your name. I know what you came here to do. I know what Vince was doing and where the van's going. I'm not a cop. I'm paying cash.",
    (TM, 18): "Drive me to the next truck stop, then keep going west and never come back to this exit. Three hundred. I've got it in twenties.",
    (TM, 23): "...Get in.",
    (TM, 24): "She gets in, buckles up, and counts fifteen twenties into his hand before he's even out of the lot.",

    # ── Boyd's nine minutes ────────────────────────────────────────────────
    (BY, 6): "[mood:fluorescent_corridor]Boyd is on the toilet, having the worst nine minutes of his professional life. He doesn't know that yet.",
    (BY, 7): "He thinks it's the regular kind of stomach bug a man gets from gas-station coffee at four in the morning and a gas-station burrito at four-fifteen, and that it'll pass in a minute.",
    (BY, 8): "It does not pass. It gets worse.",
    (BY, 9): "[shot:insert tile]By minute four Boyd has his forehead against the cool tile and is praying — not in any organized way, more the way men pray when they're stuck between two acutely uncomfortable bodily functions — for the bathroom to let him go.",
    (BY, 10): "The bathroom does not let him go.",
    (BY, 15): "At minute nine, the Demon lets him go. By the time Boyd staggers out, washes his hands, buys a Gatorade for the rehydration, and stumbles back out to pump six —",
    (BY, 21): "When the handler finally picks up, an hour and a half later, he tells Boyd that Boyd is no longer employed and should think about relocating to a state he's never lived in.",
    (BY, 24): "But that's a footnote. What matters, right now, in the lot of a NexCorp fueling station off FM-3411, is that the van is gone.",
    (BY, 30): "Diego. I'm Doyle. We've got you. We're going somewhere safe. Nobody's going to hurt you now. You're okay. You're okay.",
    (BY, 33): "She's at work, kid. She's okay. You'll talk to her soon. Just hold on for me.",

    # ── the Pit Stop: Ben gets the text ────────────────────────────────────
    (P6, 6): "[shot:insert grill][mood:morning_bright]Ben's at the grill. The breakfast rush just ended. He's wiping down the line. His phone, in his apron pocket, hasn't buzzed all morning. He's checked it anyway. Eleven times.",
    (P6, 7): "[shot:insert phone][sfx:vn_phone_buzz]Then it does.",
    (P6, 10): "[shot:insert phone][sfx:vn_door_open 0.4 @86%]H. Hal. The bookshop guy. Ben reads it. Reads it again. Puts the phone away. Breathes for about four seconds — in, out — and opens the office door.",
    (P6, 11): "The morning manager, Brenda — here since 2008, and since Wednesday treating Ben with a careful little deference he hasn't asked her to explain — looks up.",
    (P6, 13): "[shot:closeup person]Brenda. I need a forty-five at lunch. To walk over to the Kwik Stop. It's — personal.",
    (P6, 14): "Take an hour. Take two if you need, hon.",
    (P6, 17): "Yeah?",
    (P6, 19): "I'm — yeah. I'm good. I'm really good, actually.",
    (P6, 20): "Okay. Go on, then.",
    (P6, 24): "[shot:closeup ben]Maya knows. Jesse needs to. Sam doesn't yet. Diego's alive.",
    (P6, 25): "I'm going to tell Sam by walking up to the counter at noon and buying a slushie I don't want. I'm going to wait till the store's empty. And I'm going to say his name.",
    (P6, 26): "I get to be the one who says it to her.",
    (P6, 27): "My whole life I've been waiting to be the guy who walks into a convenience store with good news for a friend. I didn't know that's what I was waiting for. That's what I was waiting for.",
    (P6, 28): "He keeps wiping the line. He's smiling at it.",

    # ── the safehouse, Friday night ────────────────────────────────────────
    (SH, 10): "[shot:closeup person]He's going to be okay. Forty-eight hours of fluids and quiet. Then he needs his grandmother, his mother, and an unreasonable amount of soup.",
    (SH, 12): "Hal is in the kitchen making sandwiches, because Hal owns a bookshop, and in Hal's experience that's what you do at a safehouse on a Friday night.",

    # ── Daisy and the butterfly ────────────────────────────────────────────
    (B7, 11): "Ben. I've been here two hours. Your house is — it's just a house. It's so normal. I'm kind of freaking out about how normal it is.",
    (B7, 14): "[shot:closeup person]What'd you expect?",
    (B7, 15): "I don't know! I've been in grown-ups' houses all week where everything means something. I forgot houses could just be houses. Nothing in your house is a clue. It's incredibly relaxing.",
    (B7, 17): "My grandmother's house has Morse code in the living room, Ben.",
    (B7, 21): "[shot:closeup person_b]Gracie's great.",
    (B7, 23): "She likes you. Like, a lot. She keeps pretending she isn't watching you.",
    (B7, 24): "She likes everybody. Statistically, it's the leading personality trait of eleven-year-olds.",
    (B7, 29): "How's Eileen?",
    (B7, 30): "Eileen's — she's been alone with something for fourteen months, and as of this morning she isn't. She's steady. She's going to be okay. Better than okay. She has a list.",
    (B7, 31): "She has a LIST?",
    (B7, 32): "A list. Yeah. Steno pad. Behind the buttons.",
    (B7, 34): "[shot:closeup maya]Ben. I want to tell you something. I texted Sam last night, but I wanted to say it to you in person. Out loud. With my face.",
    (B7, 36): "F.T. — Frasier — wrote me yesterday. He said one of the grown-ups around us is going to 'have an issue' this weekend. The Demons flagged an anomaly. He didn't know which grown-up. He told me to watch faces. I'm bad at faces.",
    (B7, 39): "That was my first guess. But I think — Ben, I think Mr. Henderson is the thing that's getting better. The note on the bill. How you said Eileen was this morning. That feels like something un-breaking. Not breaking.",
    (B7, 40): "So, somebody else.",
    (B7, 41): "Yeah.",
    (B7, 43): "[shot:closeup maya~]I sat with my grandmother at the radio last night for an hour. She sent Morse to my grandfather. She's done it every night since Thursday — since you and me in the truck.",
    (B7, 44): "She's happier than I've ever seen her. She's also tired in a way I've never seen. I think — I think it might be her, Ben.",
    (B7, 45): "I think the waiting's been costing her for years, and now that I'm here she's finally letting herself feel the bill.",
    (B7, 47): "Yeah?",
    (B7, 48): "What do you think happens next?",
    (B7, 49): "[shot:closeup maya]I don't know. I'm watching her. I don't think it's something I can fix. I think she'll tell me when she needs to. I'm trying to be ready. I'm not ready.",
    (B7, 50): "[shot:closeup ben]Should somebody — should one of us be at your house?",
    (B7, 51): "[shot:closeup maya]No. Not yet. If I need it, I'll text. I think she has to get to the next thing herself.",
    (B7, 53): "[shot:closeup ben]Okay. I'm at the Hendersons' tonight. We're sitting with Mr. Henderson when he comes up out of the darkroom. If you need me, text. I'll leave. I'll just leave.",
    (B7, 56): "[shot:closeup maya]...If I do, Ben, I will. Promise.",

    # ── Room 318 ───────────────────────────────────────────────────────────
    (H3, 20): "[shot:closeup person_b]Okay, um — this is Anita Kowalski, Ben's mom, she's taking care of me till you're home, she made me eggs, they were perfect. And this is Gracie, Ben's little sister. She has a dog named Daisy. She'd like to tell you about Daisy. At length. That's a warning.",
    (H3, 41): "I've been thinking since I woke up. I want to tell you some things while I've got the strength. I'm going to be fine — the doctor says three weeks — but I want to use this morning.",
    (H3, 54): "My heart's doing the thing again. The slow, heavy thing. It's been doing it all week.",
    (H3, 97): "She cries quietly, with the careful efficiency of a sixteen-year-old who has learned these past two weeks that her body needs to cry and doesn't need to be loud about it.",
    (H3, 100): "Grandma. It's okay. It's — it's okay.",
    (H3, 104): "...Yeah. I think I am. Kind of. Yes.",
    (H3, 107): "Grandma. Um. There's a man in Graustark named Frasier Temple.",
    (H3, 110): "You KNOW him?",
    (H3, 120): "Grandma. He's — he's sad. Like, really sad. I think he needs help.",

    # ── Ch 9: Diego's nightmare (light touch) ──────────────────────────────
    (R9, 61): "He had driven the truck off the property himself, with Boyd in the passenger seat, in third gear the whole way down the street — the wrong gear, the one he never used — the sound his grandmother would hear from her window and know meant he was not driving because he wanted to.",
    (R9, 112): "Diego. I know where you are. You don't have to be scared.",
    (R9, 114): "You can be scared. You just don't have to be alone with it. I'm here. The others are coming.",
    (R9, 116): "You don't know them yet. You will. They're good. The big one's going to lift you. The one with glasses is going to make you laugh. The musician's going to give you songs. Be ready, okay?",
    (R9, 119): "We're coming, mi vida.",

    # ── Ch 10: the Centro night shift ──────────────────────────────────────
    (N10, 13): "Day side.",
    (N10, 14): "Carl again. Carl's been stacking like that since June. Carl stacks like he's mad at the cans.",
    (N10, 16): "I told Jessa. Jessa told Don. Don told Carl. Carl will learn by September. Carl is fifty-eight years old, Diego. Don't hold your breath, baby.",
    (N10, 18): "[shot:insert pallet]Diego parks the hand truck and starts pulling cases of stewed tomatoes onto the bottom shelf. At three in the morning the store has the particular quiet of a building that hasn't seen a customer since eleven.",
    (N10, 20): "by the cover, identify — has been looping since he clocked in at ten. Somewhere around midnight he stopped hearing it.",
    (N10, 24): "He's been making that distinction since his first shift here, five weeks ago. Five weeks in, he doesn't have to make it anymore. The fluorescent is a fluorescent. The hum is a hum.",
    (N10, 36): "[shot:closeup jessa]Jessa comes through Aisle Seven on her walk-through. She doesn't stop. She does the walk-through every shift, sometime between midnight and four,",
    (N10, 42): "[shot:closeup person]Carl.",
    (N10, 43): "You took the corner wide. Good.",
    (N10, 51): "He's thought about this at home. At four-thirty in the afternoon, waking up to the smell of his grandmother starting his breakfast downstairs — which is, for him, dinner.",
    (N10, 71): "[shot:closeup person]Stack the yogurt on the empty pallet by receiving. Tag it shelf-pending. Jessa'll route it in the morning.",
    (N10, 78): "Yogurt doesn't go in the cooler. Yogurt goes in the case. The case is full. Pallet. Tag. Jessa. Morning.",
    (N10, 80): "Why would Russell tell me to put it in the cooler if it doesn't go in the cooler?",
    (N10, 93): "The four a.m. break is in the break room.",
    (N10, 104): "Jessa comes in a few minutes into the break.",
    (N10, 109): "I know, Jess. I know.",
    (N10, 110): "Day side's sending three. Do not let them put the day-side three on cereal. Day side's been bad on cereal all summer. Frozen and produce.",
    (N10, 111): "Got it, boss.",
    (N10, 115): "You inventory-ready?",
    (N10, 116): "Yeah. Totally.",
    (N10, 118): "Good. Sleep this week. Sleep's the thing.",
    (N10, 123): "[shot:closeup person_b]Friday's gonna be a thing.",
    (N10, 125): "Friday's gonna be a BIGGER thing. Day side's sending Carl and Don and Patty. Patty's good. Carl and Don are not. We're gonna be carrying.",
    (N10, 128): "Diego, by the door, doesn't say anything. This summer he's the one on the team who doesn't join the inventory complaining on the four a.m. break. He knows he doesn't have to.",
    (N10, 132): "[shot:closeup person]I did one — a few years back. At a hardware store. It went late.",
    (N10, 141): "[shot:closeup person_b]It went till noon. The hardware store one.",
    (N10, 145): "The break ends.",
    (N10, 160): "[shot:closeup diego]His mind, somewhere in the middle of the toilet paper, is on Sam.",
    (N10, 161): "Sam texted him just before he left for his shift: hey. wanted to say hi. no need to reply. love u.",
    (N10, 181): "He'll check it in the morning, in his truck in the lot, with the light coming in low across the cedar scrub. Sam's reply will say: ok. i'm here when u want. no pressure. drive safe. xo.",
    (N10, 188): "[shot:insert dock]On his second break, Diego goes out the dock door.",
    (N10, 189): "[shot:establish]The dock's empty. The truck hasn't come yet — on Tuesdays it comes at six. He's got a while before the day side starts showing up and the morning load gets staged.",
    (N10, 191): "The cedar scrub is just starting to read as scrub instead of dark.",
    (N10, 214): "What are you looking at?",
    (N10, 216): "There's a — there's a haze. On the horizon.",
    (N10, 221): "That's not from here, right? That looks like something.",
    (N10, 231): "Yeah, I like it too. The team's — the team's good. Mostly.",
    (N10, 242): "[shot:closeup person_b]I'm gonna head in. Truck's coming up the road.",
    (N10, 251): "[shot:insert pallets]The truck comes. The morning load gets staged. The day side starts showing up. By the time the light's all the way up, the night team is wrapping — breaking down pallets, checking aisles, signing out.",
    (N10, 252): "Then Diego's walking out the back door with his backpack and his thermos.",
    (N10, 261): "Long one?",
    (N10, 264): "Carl.",
    (N10, 266): "BT was out on the dock with you. Second break.",
    (N10, 273): "[shot:closeup person_b]Just — Diego. You don't have to be the one who lets him in. The team's gonna do what the team does. You don't have to push against it. You don't have to sign on to it either.",
    (N10, 274): "You can just — let it happen. That's allowed. That's a thing you're allowed to do.",
    (N10, 277): "Alright. Go home. Sleep good, kid.",

    # ── Ch 10: sopa de pollo ───────────────────────────────────────────────
    (H10, 6): "[mood:morning_bright][shot:closeup graciela][sfx:vn_pull_in 0.25 @25%]His grandmother is at the kitchen window when he pulls into the driveway. She's been at that window every morning since June. She has a cup of espresso.",
    (H10, 22): "There's a guy at work. The other summer hire. He told everybody he used to be a cop.",
    (H10, 25): "And the team — they don't believe him. Or they don't trust him. They've decided about him. The way teams decide.",
    (H10, 28): "I don't know, abuela. I don't know if he's lying. I don't know if he's not. The team closed up around me and not him.",
    (H10, 29): "[shot:closeup person]And he came out on the dock with me tonight and tried to get me on his side about something. And I did what the team would do. I closed it. The conversation. I just — closed it.",
    (H10, 32): "...Yeah.",
    (H10, 67): "[view:diego_bedroom_blackout]He wakes, in his bedroom, in the late afternoon.",
    (H10, 71): "the dream was a dream.",
    (H10, 72): "I didn't deny it. On the dock. In the dream, I didn't deny it.",
    (H10, 73): "I'm going to have to figure out what I'm doing about BT. This week.",
    (H10, 88): "[shot:insert clock]The clock above the stove says he's got about five hours before his next shift.",
    (H10, 89): "For once, he doesn't count them.",
}

CHAR = {}
OPTS = {}
RETIRE = {}
CARD = {}
