"""Vol 6 voice pass, draft 1 (2026-12-22): Sam's first scenes.

The prelude's Sam and kitchen beats; Ch 1 — the stranger, the shift change,
Graciela, the garage, the bedroom; Ch 2 — the Kwik Stop, the Gas & Go lot and
dinner. Rules: lore/_VOL6_VOICES.md. Applied by godot/tools/vol6_voice_pass.py.
"""

P = "vol6_ch0_prelude"
ST = "vol6_ch1_stranger"
SC = "vol6_ch1_shift_change"
GR = "vol6_ch1_graciela"
GA = "vol6_ch1_garage"
BR = "vol6_ch1_bedroom"
KS = "vol6_ch2_kwik_stop"
GG = "vol6_ch2_gas_go_lot"

TEXT = {
    # ── the prelude: Sam awake ─────────────────────────────────────────────
    (P, 15): "She woke in the dark out of a dream that is already leaving — water, and [wave amp=6 freq=2]a door that wouldn't close[/wave] — and the dream went, and the feeling it left behind did not: something is wrong.",
    (P, 16): "Something's wrong. Something is wrong and I can't find it, which is so much worse.",
    (P, 17): "This is not how she works. Sam Miller finds things — lost keys, lost cats, the one bad egg in the carton before anybody cracks it. Her dad calls it her superpower. He says it like a compliment. It has never totally sounded like one.",
    (P, 19): "[shot:insert window]The window goes black to grey to the washed-out paper color of a Texas June that hasn't decided yet how hot it's going to be.",
    (P, 20): "Diego. Still nothing. Diego, I swear to God.",
    (P, 21): "[shot:insert phone]She checks anyway. Two texts, both delivered, neither read: you alive? and then, later, because she has no pride, DIEGO. Which is not weird. Not by itself.",
    (P, 22): "Diego Ramos once took sixteen hours to answer a text and then answered it with k. She has it screenshotted. It's evidence.",
    (P, 23): "But something's wrong. I know it. I know it the way you know there's a step missing in the dark.",
    (P, 24): "[shot:insert window]She sits up. Outside, the busted sprinkler head flicks its crooked little jet across the sidewalk the way it does every Sunday, like nothing's different. She waits for the light on the wall to turn into actual morning. Then she gets up.",
    # the chief at his counter (Andy: he resents that this boy is taking his daughter away)
    (P, 107): "Sammy's been chewing on NexCorp since March. I told her it was nothing. She looked at me like she was taking notes. She was always going to be a better cop than me. That's the problem.",
    (P, 108): "I looked. I found exactly what I expected: nothing on paper that shouldn't be there. Which means there's nothing. Or the paper is very, very clean.",
    (P, 109): "And the Ramos boy is gone, and his grandmother hasn't called it in, and there's a reporter texting me before sunrise. And some part of me — the part I don't take to church — is relieved. That boy was going to take her out of this town. She'd already half gone with him.",
    # the kitchen: the chief calls up the stairs
    (P, 121): "Samantha. You up?",
    (P, 122): "...Define up.",
    (P, 123): "Kitchen. Five minutes. We need to talk.",
    (P, 125): "[shot:closeup person]Is it a good talk or a bad talk?",
    (P, 126): "He doesn't answer. Which is an answer.",
    (P, 127): "She stands at the top of the stairs a second longer than she has to, with the bad feeling sitting on her chest like a cat, waiting — the way she has been waiting since the dark — for somebody to finally say it out loud.",

    # ── Ch 1 · the man at the cooler ───────────────────────────────────────
    (ST, 5): "Sam Miller is forty-five minutes into a shift that already feels like a hostage situation.",
    (ST, 8): "Sam named him Gary. Gary has been through a lot.",
    (ST, 9): "[shot:insert phone]Her phone is face-up by the register, just in case. Nothing. Not from Diego. Not from anybody. Not even her mom asking if they need milk.",
    (ST, 10): "[shot:insert microwave]The microwave clock runs nine minutes fast because Jen swears it makes the closers hustle. Sam does the subtraction in her head every time she looks at it, and today she has looked at it a lot.",
    (ST, 16): "\"Hey — welcome to Kwik Stop. Hot dogs are… technically available.\"",
    (ST, 19): "[beat:chill][mood:fluorescent_corridor][shot:closeup sam~]He's not looking at the beer. Oh my God. He's looking at me. He's looking at me in the glass.",
    (ST, 21): "[shot:closeup customer]Then he turns, grabs one tallboy, and brings it up. Pays with a five. Doesn't look at her once while she rings it — not once — takes his change, nods, and goes.",
    (ST, 23): "[shot:insert lot][sfx:vn_pull_away 0.25 @92%]He gets into a white sedan at the edge of the lot and just — sits there. Doesn't crack the beer. Sits, looking at nothing, long enough to be weird. Then he pulls out.",
    (ST, 24): "No front plate. Texas requires a front plate. Dad has a whole speech about front plates.",
    (ST, 25): "[shot:insert phone]She types hey where r u and deletes it, because she is not that girl, and types bored. u alive? and sends that, which is the same thing in a cooler font. Delivered. Not read. She watches it not get read for three whole minutes.",

    # ── Ch 1 · Jen ─────────────────────────────────────────────────────────
    (SC, 4): "[mood:lunch]\"Talk to me, Sammy. How bad.\"",
    (SC, 5): "\"One beer. One guy who stared at himself in the cooler for ten minutes. And Buzz is back.\"",
    (SC, 6): "\"Buzz never left. Corporate sent a guy last week. Guy looked right at Buzz, said 'that light's fine,' and billed us ninety dollars.\"",
    (SC, 7): "\"Buzz is NOT fine. Buzz is trying to tell us something.\"",
    (SC, 8): "\"Then Buzz can file a ticket like everybody else.\"",
    (SC, 9): "[shot:insert register]They count the drawer the way they always do — fast, a little competitive, Jen licking her thumb, Sam two bills ahead and not saying so. Nobody lets the count get sloppy. It's the one sacred thing.",
    (SC, 10): "[mood:macro_haze][shot:closeup customer]\"Hey. Did Diego come by today?\"",
    (SC, 11): "Sam looks up. Jen asked it too lightly — so lightly it lands like something dropped.",
    (SC, 12): "\"No? Why — did he say he was coming? He's not answering me, he's in a whole mood, or his phone's dead, or—\"",
    (SC, 13): "\"His grandma was here. Around two, before you clocked in. Sammy, she was in her church clothes. Didn't come inside. Just stood out there looking in the window like she was checking the aisles for him.",
    (SC, 14): "Then she walked the whole building. Stood on the curb and stared at the Gas & Go for, like, two minutes. Then she got in her car and left. By herself.\"",
    (SC, 15): "[shot:closeup customer]\"Call her. Tonight. Before you talk to anybody. Before your dad.\"",
    (SC, 17): "\"Because she'd been crying, baby. And she came here. Not the police. Here.\"",
    (SC, 18): "[shot:establish]\"Clock out. I've got the floor. Eat something that didn't come off the roller. Call her.\"",

    # ── Ch 1 · Graciela ────────────────────────────────────────────────────
    (GR, 3): "[mood:kitchen_practical]Late May light comes in flat and white over the lawns of Ashberry Drive and lies down on everything like it's tired.",
    (GR, 4): "[shot:closeup graciela]Graciela Ramos is at the little round table under the window.",
    (GR, 5): "[shot:insert phone]A rosary she isn't using. Coffee she isn't drinking. And the old cordless phone nobody has touched in years — plugged in now, charging, face-up, like she's waiting for it to ring.",
    (GR, 7): "\"Mija. Sit, sit. Are you hungry? There's conchas. Eat one, you look like paper.\"",
    (GR, 8): "\"Did you call your father on the way over?\"",
    (GR, 9): "[shot:closeup person]\"No — Jen said not to. Graciela, what's going on? Jen said you were at the store, she said you were—\"",
    (GR, 10): "\"Good. Good girl. Sit down. Please.\"",
    (GR, 11): "[beat:hit][mood:macro_haze][shot:closeup graciela~]\"Somebody took my grandson last night, mija. Ten minutes to midnight. I heard his truck leave.\"",
    (GR, 12): "\"What? No. No, he — he probably just left, he does that, he goes driving when he's in his head—\"",
    (GR, 13): "\"He kissed me goodnight. On a Saturday. He told me he loved me — Diego, out loud, without me making him. Like a boy saying goodbye who didn't know yet that's what he was doing.\"",
    (GR, 14): "\"Okay, but that's not — people say I love you, that doesn't mean — how do you know somebody took him?\"",
    (GR, 15): "\"Because I have listened to that boy back out of this driveway a thousand times. Slow, slow, like an old man. And then fourth gear the whole street, because he's lazy. Last night it went into third at the corner. Diego never takes third. That was not Diego driving.\"",
    (GR, 16): "\"And your father was here this morning. Parked at the end of my driveway and sat in his truck a long time. Then he left. He never came to the door.\"",
    (GR, 17): "[shot:closeup sam]Sam can't feel her hands. All day the cold has been following her around — the store, the cooler, her bedroom in the dark — and now it stops moving, and settles, right in the middle of her chest.",
    (GR, 18): "From there, very calmly, from very far away, she watches herself understand what Graciela is saying.",
    (GR, 19): "[shot:closeup graciela]\"I think Diego saw something at the Gas & Go he was not supposed to see. I think he told somebody. And I think somebody told somebody else.\"",
    (GR, 20): "\"You think my dad — you think he—\"",
    (GR, 21): "\"I don't know what your father did, mija. Maybe nothing. Maybe he only knows. I've been on my knees since before the sun came up, and God keeps giving me the same answer, and I don't like it either.\"",
    (GR, 22): "\"You live in that house. You eat at that table. You hear things I will never hear.\"",
    (GR, 23): "[shot:closeup sam]\"You want me to spy on my dad. Oh my God. You want me to spy on the chief of police. Who is my dad.\"",
    (GR, 24): "[shot:closeup graciela]\"I want you to listen to your dad. Spying is with binoculars.\"",
    (GR, 25): "\"I know what I'm asking. You can say no, and I'll still feed you every Sunday until one of us dies. But Diego loves you. And I— mija, I love you too. For a while now. You're stuck with me.\"",
    (GR, 27): "[shot:closeup sam]\"Okay. Okay. I'll do it. I have no idea how. But I'll— yeah. I'll do it.\"",
    (GR, 28): "[shot:closeup graciela]\"Gracias, mija.\"",
    (GR, 29): "\"Now listen. Sleep. Eat. Be boring. Do not go looking for that truck. If they wanted it lost, it would be lost. The truck is the bait.\"",
    (GR, 30): "[shot:closeup sam]\"Bait for who? Who's they? Graciela. Who's they?\"",
    (GR, 31): "[shot:closeup graciela]\"That, mija, is the part we don't know yet.\"",
    (GR, 32): "[mood:kitchen_practical][shot:insert phone]Graciela puts her hand over Sam's, and they sit like that, and the kitchen is very quiet, and the cordless phone blinks its little green light at nobody,",
    (GR, 33): "[shot:insert window]and outside, Ashberry Drive goes right on being a nice street on a nice Sunday, like nothing ever happened on it at all.",
    (GR, 34): "[shot:establish]\"Go home. If anything happens, call me. Not from the house — from a parking lot. And take a concha.\"",
    (GR, 35): "\"I'm sorry you have to have this day, mija. It isn't fair. I know.\"",

    # ── Ch 1 · the garage (the chief) ──────────────────────────────────────
    (GA, 4): "[trip:1.2][mood:dusk][shot:closeup miller][sfx:vn_pull_in 0.35 @36%]Her dad's in the garage on the phone, talking low. When the Corolla pulls in he looks up and says into the phone, \"Gotta go. She's back,\" and the phone disappears into his chest pocket like a magic trick.",
    (GA, 5): "Then the smile. The big easy Dad smile she's been getting her whole life. She has never once, until right now, wondered what's behind it.",
    (GA, 6): "\"Your shift ended at four.\"",
    (GA, 7): "\"Hi. Hey. Hi, Dad.\"",
    (GA, 8): "\"It's after five, Sam.\"",
    (GA, 9): "\"I got a slushie. Is that — am I under arrest? Should I call a lawyer?\"",
    (GA, 10): "\"Don't get smart.\" A beat. The smile again, like it never left. \"Dinner's at six-thirty. Be at it.\"",
    (GA, 11): "[mood:macro_haze][shot:closeup sam~]She gets out and goes past him into the house, smiling too hard. She can feel him watching her back all the way to the door — a beat longer than he ever has. Then it lifts. Her hands are shaking. She sits on them.",

    # ── Ch 1 · the bedroom ─────────────────────────────────────────────────
    (BR, 3): "[shot:insert phone][mood:dusk][sfx:vn_phone_buzz @46%]Upstairs. Door shut. She sits on the edge of the bed and her phone buzzes — Graciela: You made it home? Sam types: yes. talking to him tomorrow. please sleep. Then a heart. Then she deletes the heart. Then she puts it back.",
    (BR, 4): "[shot:insert fan][sfx:vn_fan_click 0.35 @37%]The fan's doing its thing, clicking every third turn like it's trying to tell her something. She counts the clicks anyway. Three, six, nine. Old habit.",
    (BR, 5): "[shot:closeup sam]Okay. Okay okay okay. I can listen. I'm good at listening. I'm literally the best listener I know.",
    (BR, 6): "I just have to be Dad's kid in Dad's house while Dad does something he won't tell me about. Easy. Totally normal. Super chill.",
    (BR, 7): "And I'm going to find you, Diego. You absolute idiot. I'm going to find you.",
    (BR, 8): "Under the panic, under the jokes she keeps making to nobody, something has already been decided. Whatever this costs, she's going to pay it.",
    (BR, 9): "[shot:insert window]She goes to the window. The cul-de-sac is doing nothing. Green lawns. Sprinklers off. Across the street, the NexCorp logo on a mailbox catches the last of the light.",
    (BR, 10): "A black cat — small, nobody's — crosses the far end of the cul-de-sac like it has somewhere to be. Sam watches it until it's gone, and has the weirdest feeling that it saw her, too. Saw her, and counted her, and kept walking.",
    (BR, 13): "Then she turns away from the window and goes downstairs to practice having an ordinary day in front of her father.",
    (BR, 14): "She is going to be terrible at it. At first.",

    # ── Ch 2 · the Kwik Stop: Sunburn Man comes back ───────────────────────
    (KS, 6): "[mood:fluorescent_corridor][shot:closeup customer]Sam is behind the counter when Sunburn Man comes back.",
    (KS, 8): "Same golf shirt as yesterday. Same sunburn. This time he doesn't even pretend to want the beer.",
    (KS, 9): "His eyes go to her in the convex mirror — the same three-second look as yesterday, she'd know it anywhere now — and then to the snack rack, where he picks up pretzels and a Snickers like a normal person.",
    (KS, 19): "[shot:closeup person](to the pretzels, not to her) \"Hot one.\"",
    (KS, 20): "\"Ha — yeah. So hot. Record hot. They say that every day, but. Today they mean it.\"",
    (KS, 21): "\"You on tomorrow?\"",
    (KS, 22): "\"I'm — yeah. Yes. Why?\"",
    (KS, 23): "\"Morning or night?\"",
    (KS, 24): "[shot:closeup sam]Sam's throat goes tight. Here's the cold again.",
    (KS, 25): "(and the lie just comes out, smooth as anything) \"Mornings. Six to two. Living the dream.\"",
    (KS, 26): "She's off tomorrow. She doesn't work again until Wednesday. She has no idea where that came from. Okay — she has some idea. Her dad lies like that. Easy. Like breathing.",
    (KS, 27): "[shot:insert receipt][sfx:vn_shop_bell @86%]He nods. Pays cash. Takes the receipt. Doesn't say another word. The bell does its cheerful little chime on his way out like nothing happened.",
    (KS, 29): "She watches him cross the lot to the white sedan — and he gets in the passenger side.",
    (KS, 30): "Somebody's driving. A woman, younger, invisible behind the tint until the door swings open.",
    (KS, 31): "She's wearing a press lanyard. It flashes when he hands her the Snickers.",
    (KS, 32): "[sfx:vn_pull_away 0.25]The sedan pulls out. Still no front plate. Of course.",
    (KS, 33): "[shot:insert door]Sam stares at the door until the bell stops swinging. Then she texts Graciela, thumbs not totally working:",
    (KS, 34): "THE SEDAN CAME BACK. 2 people this time. one of them has a PRESS lanyard?? i think they're watching me. what do i do. what do i do",
    (KS, 35): "The answer comes back before she's even done panicking.",
    (KS, 36): "Mija. Breathe. Delete this after you read it. They are not watching you. They are watching OUT for you. Don't go to them. Don't hide from them. Be boring. — G.",
    (KS, 37): "[shot:insert phone]Sam reads it three times. Delete this. Watching out for me. From what, Graciela. Watching out for me from WHAT.",
    (KS, 38): "[shot:establish]She looks around the empty store — the slushie machines churning, Buzz buzzing in the stockroom, Gary on the window with his one good eye,",
    (KS, 39): "[shot:insert microwave]the microwave lying about the time like always — and she thinks, very clearly, in the new quiet voice that's been in her head since yesterday:",
    (KS, 40): "[mood:macro_haze][shot:closeup sam]I'm inside something. I've been inside it way longer than I knew. And I'm not the first one who noticed — other people have been noticing for a long time, and some of them are apparently looking out for me. Which is nice. And also the scariest sentence I've ever thought.",
    (KS, 41): "I'm going to have to get used to being protected by people I can't see. Great. Love that for me.",
    (KS, 42): "Graciela knew about the sedan. Graciela answered in, like, forty seconds. Graciela has people. My boyfriend's abuela has people.",
    (KS, 43): "She doesn't have a word for it yet — for Graciela, for the sedan, for whatever shape this is.",
    (KS, 44): "The word will come from Maya Daigle, weeks from now, across a table at the back of Cosmic Comics, over two iced coffees — \"node,\" Maya will say. \"That's what F.T. called them. It's the least wrong word I've got.\"",
    (KS, 45): "Sam will say, who's F.T.? Maya will say, still working on that.",
    (KS, 46): "But that's weeks away.",
    (KS, 47): "Today Sam only has the little word thing, and the feeling of standing on a dock that's started moving.",

    # ── Ch 2 · the Gas & Go lot ────────────────────────────────────────────
    (GG, 6): "Skip Donnelly's gone. There's a woman behind the Gas & Go counter Sam has seen exactly once, and Sam is watching her from the Kwik Stop lot across the street like a total creep.",
    (GG, 8): "[shot:closeup sam]Sam's off shift. Sam is supposed to be home. Sam has been sitting in her parked Corolla, both hands on the wheel, for an amount of time she refuses to look at.",
    (GG, 9): "She is not going over there. She just had a whole argument with herself about it, and lost.",
    (GG, 10): "Or won. Depends which Sam is keeping score.",
    (GG, 11): "Graciela said don't go looking for the truck. Technically, Sam isn't. Sam is looking at the place the truck was the day before it wasn't. Different thing.",
    (GG, 12): "It is not a different thing.",
    (GG, 13): "[shot:insert phone]She opens her thread with Diego.",
    (GG, 15): "Still unread. She doesn't send another one. She is being SO mature about this.",
    (GG, 16): "Instead she opens a thread with Maya Daigle — a number she's had since bio lab last September and has used exactly zero times:",
    (GG, 17): "hey!! it's sam miller. from bio?? random i know. are you working at cosmic comics tomorrow",
    (GG, 18): "The reply takes forever, by which she means four minutes.",
    (GG, 19): "[shot:closeup person]I know who you are. Yes. 10 to 5. Do you want to come by.",
    (GG, 20): "Sam stares at it. Do you want to come by — with a period. Not a question mark. A period.",
    (GG, 21): "Sam was raised by a cop. She knows what a period means. A period means you're in trouble. (It does not occur to her until much later that a period can also mean somebody typed it four times and was too nervous to leave a question hanging.)",
    (GG, 22): "yes!! is 11 ok??",
    (GG, 23): "Yes. Sorry. I mean yes, 11 is fine. Come in the back if that's okay? Rear of the strip mall. It's unlocked 10:45 to 11:15 because that's when I take the boxes out. Sorry. That's a lot of logistics.",
    (GG, 24): "[shot:closeup person_b]lol ok. see u then",
    (GG, 25): "[shot:insert phone]She tosses the phone on the seat, starts the Corolla, and drives home with the radio up too loud so she doesn't have to think.",
    # dinner
    (GG, 30): "[trip:1.2][shot:establish]Dinner. Meatloaf. Her mom's at the stove fussing over green beans and her dad's already at the table, and the kitchen smells like every Monday night of her entire life.",
    (GG, 32): "\"You were out.\"",
    (GG, 33): "\"Hi, Dad. Hi, Mom. Smells amazing. Hi.\"",
    (GG, 34): "\"Plate's in the microwave.\" He doesn't look up. \"Where'd you go after work?\"",
    (GG, 35): "\"Drove around. Music. Teen stuff. I'm very mysterious.\"",
    (GG, 36): "She gets the plate and sits and eats, and the meatloaf is good, because it's always good — it's the thing she'd miss first if she ever left. She concentrates on it very hard.",
    (GG, 37): "[mood:macro_haze][shot:insert phone~]Her dad's phone is in his lap under the table, tipped so she can't see the screen. He isn't eating. He's typing.",
    (GG, 38): "He finishes. Turns the phone face-down by his plate. Picks up his fork. Smiles at her.",
    (GG, 39): "\"Sell any beer?\"",
    (GG, 40): "\"Whole bunch. Kwik Stop's a hotbed. Very exciting.\"",
    (GG, 41): "\"Mm.\"",
    (GG, 42): "\"One, actually.\" She keeps her voice flat. \"Same guy as yesterday. Golf shirt. Weird sunburn.\"",
    (GG, 43): "[shot:closeup miller]She watches his face when she says it. His face does not change. Not even a little.",
    (GG, 44): "(easily) \"Lot of regulars at a gas station.\" He takes a bite. Chews. \"Stay behind the counter, Sam. Let the cameras do the watching.\"",
    (GG, 45): "\"...Copy that.\"",
    (GG, 46): "[shot:insert nook_tv]The news above the breakfast nook cuts to weather: a thunderstorm Wednesday, the first of the season. Her mom turns from the stove.",
    (GG, 48): "\"I have literally zero plans, Mom. I'm a hermit. I'm practically furniture.\"",
    (GG, 50): "\"Yes ma'am. Canceling my nonexistent plans.\"",
    (GG, 51): "[shot:closeup sam]Under the table, her dad starts typing again. Sam doesn't look at him for the rest of dinner. She can feel him not looking at her, too.",
}

CHAR = {
    (GR, 12): ("Sam", "neutral"),
    (GR, 14): ("Sam", "neutral"),
    (GR, 20): ("Sam", "neutral"),
}

OPTS = {
    (SC, 16): ["\"Jen. Why. You're scaring me.\"", "[Don't say anything. Let her finish.]"],
    (GR, 26): ["\"I'll do it.\"", "[She's been alone in this kitchen with this since before the sun came up.]"],
}

RETIRE = {}
