"""Vol 7 voice pass, draft V2 (2026-12-22): Ch 3-6 — Lena and Tem on Saturday
morning (the teacher, April), the studio and Cale, Tem's drive up, Finn at the
cabin (Brandon, the bowl), Roy at Board Lords, Kai at Finn's and the drive up, and
Lena's Sunday with Cale (Nate Dean, the daughter, Estuary 7).

Rules: lore/_VOL7_VOICES.md; the trio's history: lore/_VOL7_HISTORY.md (used
sparingly — the Hatfields' apples, the porch on Cedar Place they rode past at
twelve, the tower road and "second gate", Cale knowing Lena since she was twelve).
HISTORY lines applied (lore/_VOL7_KNOTS.md): Lena "came BACK here" at twenty
(ch3_apartment #107); Cale has known her since twelve and, differently, since she
came back at twenty (ch3_studio #51-52); Kai has known Finn fifteen years, not four
(ch5_cabin #87).
Slips fixed: ch4_finn #15 ("How's the route." was Finn's, answering himself: Tem's)
and #27 ("You knew it when Finn said it"); Lena's Sunday ran on the wrong clock —
she woke at 8:12 to Tem's "Kai and Finn just got here" sent "at twelve-fourteen the
night before", saw Board Lords closed at 8:30 though Kai opened at ten and closed
after Roy at 11:18, and had "eight hours" till six: she now sleeps till after noon,
the message is twenty minutes old, the shop is closed at half past twelve, five
hours till six (ch6_cale_opening #6/#8/#10, ch6_chillwave #17/#22, ch5_cabin #121);
Cale's napkin from 2006 is forty-six years old, not sixteen (ch6_the_stick #11).
"""

TEXT = {
    ('vol7_ch3_apartment', 5): "[view:lena_apartment_bedroom][shot:insert thermostat][mood:morning_bright]Lena woke at six-forty to an apartment holding exactly the cold she'd set for it the night before. Sixty-one on the thermostat above the bed. She'd done that on purpose. She couldn't remember why.",
    ('vol7_ch3_apartment', 6): "[view:lena_apartment_couch]She put on the wool socks, the jeans, the long flannel that had been her uncle's, then her aunt's, then hers, and crossed the little hall to the main room.",
    ('vol7_ch3_apartment', 16): "I should not have slept that long. That was eight hours. I don't do eight hours.",
    ('vol7_ch3_apartment', 17): "You needed it. You looked like a ghost who'd just been fired.",
    ('vol7_ch3_apartment', 18): "I know. Don't be smug about it.",
    ('vol7_ch3_apartment', 20): "She'd counted the patches yesterday morning. Three on Friday. Four yesterday. This morning she didn't let herself count.",
    ('vol7_ch3_apartment', 23): "I'm not — I'm just saying it. I crashed at your place after a Friday where the four of us had no idea what to do. That's an asymmetry. I want to be careful with it.",
    ('vol7_ch3_apartment', 35): "[shot:closeup person]Which one. I have several failures. They're very diverse.",
    ('vol7_ch3_apartment', 36): "The one you've been failing at for two years.",
    ('vol7_ch3_apartment', 38): "...You know about that.",
    ('vol7_ch3_apartment', 52): "Have you considered — and I say this with love — making a different painting.",
    ('vol7_ch3_apartment', 53): "[shot:closeup person]Every day.",
    ('vol7_ch3_apartment', 60): "Petra. Of course it's Petra.",
    ('vol7_ch3_apartment', 62): "I'm going to have so many words with Petra.",
    ('vol7_ch3_apartment', 99): "I'm here.",
    ('vol7_ch3_apartment', 107): "I had a teacher too. Before I came back here. The year I was nineteen. She was a sculptor. She was thirty-six. Ten months. The same — the same shape. I left at twenty. I came back here. I haven't told anyone. Petra doesn't know.",
    ('vol7_ch3_apartment', 108): "Hannah doesn't know. Kai and Finn don't know — they know I stopped answering that February, and they stopped asking, and that's all they know. You're the first.",
    ('vol7_ch3_apartment', 121): "Yes.",
    ('vol7_ch3_apartment', 126): "I know what you're going to say.",
    ('vol7_ch3_apartment', 130): "I know you are.",
    ('vol7_ch3_apartment', 134): "After a while Tem looked at the clock on the stove, and her whole face went practical.",
    ('vol7_ch3_apartment', 138): "I know. I live here. I know the schedule.",
    ('vol7_ch3_apartment', 143): "What.",
    ('vol7_ch3_studio', 22): "[shot:insert canvas]When she finally got up she had put one brushstroke on the canvas — a line of bone black in the upper-left quadrant, no wider than her smallest brush, that she'd decide tomorrow whether to keep. One. In two years she'd learned to count those.",
    ('vol7_ch3_studio', 27): "[mood:dusk][shot:establish][sfx:vn_shop_bell @48%]ChillWave Video was Saturday-afternoon quiet, the way Cale ran it. The bell rang as she came in. Cale was at the counter with a paperback. There were no other customers.",
    ('vol7_ch3_studio', 31): "Lena. Look at you. Wet.",
    ('vol7_ch3_studio', 32): "Hi, Cale. Yes. It's raining. You might've heard.",
    ('vol7_ch3_studio', 38): "Great. Can I —",
    ('vol7_ch3_studio', 40): "...Okay. Where is it, then?",
    ('vol7_ch3_studio', 43): "Mm.",
    ('vol7_ch3_studio', 46): "[shot:closeup lena]Okay. Tomorrow. That's — okay.",
    ('vol7_ch3_studio', 51): "[shot:closeup cale]He smiled — the small Cale-smile she'd been getting from him since she was twelve and sneaking slow sticks off the kids' shelf with Kai and Finn, and then, differently, since she came back at twenty,",
    ('vol7_ch3_studio', 52): "off the south coast with a duffel and a set of brushes, and he'd looked at her across the counter and seen that she was going to be in the store a lot.",
    ('vol7_ch4_alone', 16): "Tem had been the older woman in the room, and the older woman in the room had been the coward. Twenty-six years old and hiding behind a coffee cup.",
    ('vol7_ch4_alone', 22): "She got to the cabin a little before one.",
    ('vol7_ch4_alone', 26): "[shot:insert south_window]She made coffee and drank it at the table. Through the south window the rain came down through the cedars at the rate it had been coming down all week. The creek behind the cabin was running. The forest dripped.",
    ('vol7_ch4_alone', 36): "She thought about how she was not going to tell Lena about the second reading, and saw the not-telling for what it was: one more small piece of management she was going to have to learn to stop doing.",
    ('vol7_ch4_finn', 6): "[view:cabin_porch_day][trip:1.2][mood:rain_interior][sfx:vn_door_open 0.4 @85%][sfx:vn_pull_in 0.25]Finn pulled into the clearing mid-afternoon. The crow was on the dashboard. He came up the porch steps with a duffel over his shoulder and a wax-paper package in his right hand, and Tem opened the door before he knocked.",
    ('vol7_ch4_finn', 15): "How was the route.",
    ('vol7_ch4_finn', 16): "Wet. There's a slide on the Tideway at the third bend. I walked the bike around it. The Hatfields sent down a bag of apples. They're in the truck. Bruised in the same spot as always.",
    ('vol7_ch4_finn', 21): "Okay. Talk.",
    ('vol7_ch4_finn', 27): "You knew it. When I said it at the table yesterday — you knew it.",
    ('vol7_ch4_finn', 28): "Of course you saw that. You're Finn.",
    ('vol7_ch4_finn', 38): "I didn't know what it had done at the time. I knew something was happening. The bench felt warm. Wood doesn't feel warm.",
    ('vol7_ch4_finn', 67): "Tem. You can't do that to her.",
    ('vol7_ch4_finn', 74): "It's gone fine. It's gone how it's gone.",
    ('vol7_ch4_finn', 75): "[shot:closeup person]Then I want this one to go better.",
    ('vol7_ch4_finn', 76): "Then it will.",
    ('vol7_ch4_finn', 88): "[shot:insert table]Finn listened. When she was done he sat for a while looking at the table between them, not at her. The tower road. The second gate. The drone that had turned the three of them around when they were sixteen. He didn't mention it.",
    ('vol7_ch4_finn', 90): "What.",
    ('vol7_ch4_finn', 112): "Then I'll be there.",
    ('vol7_ch4_finn', 121): "[shot:insert table]Later he heated up the soup she'd taken out of the cooler and cut two pieces of the bread that had come up with her on Wednesday, and they ate at the table without talking much.",
    ('vol7_ch4_finn', 123): "[shot:establish]He left a little after five.",
    ('vol7_ch5_roy', 6): "[mood:day_bright]Kai opened the shop at ten on Sunday the way he'd opened it every Sunday since 2048. Four years of Sundays. Somewhere around the second year he'd stopped thinking of it as a choice.",
    ('vol7_ch5_roy', 7): "[shot:insert window]He hadn't slept well. Three hours, up, two more, up again at six. The first thing he did at six was check the wall across Main from his apartment window.",
    ('vol7_ch5_roy', 16): "[shot:insert bell][sfx:vn_shop_bell @38%]At eleven-oh-six — Kai would remember the minute — the bell over the door rang.",
    ('vol7_ch5_roy', 19): "Kai placed him in about two seconds. Roy. He didn't know the last name. The Hawaiian-shirt guy from the south end, the porch on Cedar Place the three of them used to ride past fast when they were twelve because Lena swore he counted them. He'd been at the Daily Grind a hundred times. At the Charging Station.",
    ('vol7_ch5_roy', 27): "[shot:closeup person]That's me.",
    ('vol7_ch5_roy', 33): "Who's someone.",
    ('vol7_ch5_roy', 53): "Yes, son.",
    ('vol7_ch5_roy', 74): "[mood:day_bright][shot:establish][sfx:vn_lock 0.45 @67%]Three minutes. Five. Then he flipped the OPEN to CLOSED on a Sunday for the first time in four years, locked the front door, pulled the wax canvas back on, and walked.",
    ('vol7_ch5_cabin', 7): "The building was three blocks from Board Lords if you cut across the small wood by the path. Kai cut across. He was at Finn's door in eight minutes flat.",
    ('vol7_ch5_cabin', 19): "Hawaiian shirt. Cedar Place. The porch we used to ride past fast. The one my mom told me to stay away from when I was eighteen.",
    ('vol7_ch5_cabin', 26): "Did he say who 'they' was.",
    ('vol7_ch5_cabin', 31): "He came into your shop. On a Sunday. And asked you about me.",
    ('vol7_ch5_cabin', 38): "Two minutes. Felt like a year.",
    ('vol7_ch5_cabin', 40): "Tem went WHERE.",
    ('vol7_ch5_cabin', 41): "Tem met a man named Brandon Tillman three times in 2050, at the museum-town museum. He'd been investigating something. She told me yesterday afternoon at the cabin. He died a year ago.",
    ('vol7_ch5_cabin', 42): "The wood the crow keeps bringing me — these three — Tem thinks it's evidence Brandon collected. Meant to come to me. The crow was his.",
    ('vol7_ch5_cabin', 43): "He taught it to bring me the wood after he was gone. Nine months it's been doing that. Nine months, Kai, and I thought it just liked me.",
    ('vol7_ch5_cabin', 45): "[shot:closeup person]And you were going to tell me when, exactly.",
    ('vol7_ch5_cabin', 79): "Okay. Yeah. Okay.",
    ('vol7_ch5_cabin', 82): "Fine. You drive like somebody's grandmother, but fine.",
    ('vol7_ch5_cabin', 85): "[shot:closeup person]Okay.",
    ('vol7_ch5_cabin', 87): "[beat:still]Which Finn had also never done in the fifteen years Kai had known him, and the locking was the small thing that told him, more than anything else that morning, that something had changed.",
    ('vol7_ch5_cabin', 92): "[mood:day_bright][shot:insert patch]The drive out of town went past Board Lords. Kai looked at the sanderling patch through the rain-streaked window as they passed. He looked at his own shop with the CLOSED sign in the door on a Sunday morning.",
    ('vol7_ch5_cabin', 97): "Mm.",
    ('vol7_ch5_cabin', 100): "Cool. Great. Love that.",
    ('vol7_ch5_cabin', 102): "Okay. I believe you. I always believe you. That's the problem.",
    ('vol7_ch5_cabin', 104): "The tower? Second-gate tower?",
    ('vol7_ch5_cabin', 110): "He had skated the access road at sixteen — Finn on his bike behind him, Lena with her sketchbook — and a drone had stopped them at the second gate and asked them, in a synthesized voice, to please leave. They'd laughed about it for weeks. Second gate turned into the thing they said when something was as far as they'd go.",
    ('vol7_ch5_cabin', 114): "Second gate.",
    ('vol7_ch5_cabin', 115): "Not this time.",
    ('vol7_ch5_cabin', 121): "[shot:closeup tem]They got to the cabin a little after noon. Tem was on the porch with a coffee in her hand. She'd heard the truck on the road and come out to see who it was.",
    ('vol7_ch5_cabin', 128): "Roy Hummel came into Kai's shop forty minutes ago and asked him whether I've got materials that belong to the museum-town historical society.",
    ('vol7_ch6_cale_opening', 6): "[view:lena_apartment_bedroom]She slept until after noon.",
    ('vol7_ch6_cale_opening', 8): "[view:lena_apartment_letter][shot:insert phone]There was a message from Tem, twenty minutes old. Kai and Finn just got here. Something happened. Come up when you can.",
    ('vol7_ch6_cale_opening', 10): "Kai's truck was parked at Board Lords and the shop was dark — closed, at half past twelve on a Sunday, which it had not been in four years.",
    ('vol7_ch6_tem_call', 1): "[mood:dusk][shot:establish][air:rain_light]\"I can't get up there. The bus doesn't run Sundays. I checked twice. I checked like a crazy person.\"",
    ('vol7_ch6_tem_call', 3): "[panel:vol7_bus_schedule]\"Should I call Cale? He has a truck.\"",
    ('vol7_ch6_tem_call', 9): "\"All right,\" she said. \"Six. My place. Anything you need from me until then?\"",
    ('vol7_ch6_chillwave', 17): "\"You're early. I said afternoon. It's barely afternoon.\"",
    ('vol7_ch6_chillwave', 22): "[shot:establish]She told him. The phone call. Roy at the shop. The materials question. Tem saying it might be that bad. Lena needing to be somewhere that wasn't her apartment, or the studio, or the bookstore, for the five hours until they all met at six.",
    ('vol7_ch6_nate', 3): "\"Nate. As in — Nate Dean.\"",
    ('vol7_ch6_nate', 19): "\"And you were what? His — what were you?\"",
    ('vol7_ch6_pattern_persistence', 7): "\"And what was under the surface?\"",
    ('vol7_ch6_pattern_persistence', 20): "\"A daughter. At SIXTEEN?\"",
    ('vol7_ch6_why_lena', 8): "[beat:still][shot:closeup lena]\"Cale. Are you okay?\"",
    ('vol7_ch6_why_lena', 10): "\"You don't have to be sorry.\"",
    ('vol7_ch6_the_stick', 11): "He told me he was building a tower on the bluff above old-Yachats. He drew it for me on a napkin. He told me which floor would do what. I've thought about that napkin for forty-six years.\"",
}

CHAR = {
    ('vol7_ch4_finn', 15): ('tem', 'neutral'),
}
OPTS = {}
RETIRE = {}
CARD = {}
