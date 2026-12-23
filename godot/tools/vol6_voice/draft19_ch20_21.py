"""Vol 6 voice pass, fork draft E (2026-12-22): Ch 20-21 — the bridge (Jesse and
the band; Chess and Ramón at The Foxhole), the prints (Jesse and his father at the
kitchen table; Eileen and the piano), Maya's solo Saturday at Cosmic (the Speak &
Spell picks Tom Bell), and the porch with her grandmother.

Second half: its own register kept (Jim's halting care, Linda's elder calm, the
long introspective narration). Changed: the band's chorus of "Yeah"s becomes
banter; Jesse stumbles everywhere except when he talks about sound or plays (he's
fluent with Chess about the eighty hertz, and gets the song's meaning right because
he's rehearsed it); Maya is funnier, more anxious, and texts in full sentences with
periods (her habit since Ch 3); Hal's repeated questions are a bad phone line; the
narration's stopwatch (four-twelve, four-forty-eight, eight-thirty-nine, ten-eleven,
nine forty-six, eleven fifteen, three oh-six, eight twenty-six ...) goes where it
only logged coordinates. Every fact kept.
Left alone on purpose (knots for Andy, see E_notes.md): every line that makes
Jesse TWENTY (bridge 27-28, 80, 224; prints 68), and Linda's 1991 / 2003 repair
dates (the grandfather "gone" since 1989 elsewhere).
Rules: lore/_VOL6_VOICES.md.
"""

BR = "vol6_ch20_bridge"
PR = "vol6_ch20_prints"
CC = "vol6_ch21_cosmic"
PO = "vol6_ch21_porch"

TEXT = {
    # ── Ch 20: the bridge ──────────────────────────────────────────────────
    (BR, 5): "[trip:1.2][mood:dusk][shot:insert notebook]The bridge lives on a spiral notebook page Jesse has been carrying in his back pocket since Wednesday, and he hasn't tried it with music until this afternoon, in his bedroom, with the unplugged Telecaster in his lap.",
    (BR, 7): "The fourth chord is a little suspended thing he never meant to play. It just happened under his fingers Thursday afternoon, running the three, when he let the third one hang a beat too long.",
    (BR, 10): "The bridge, with four chords, is — by the gut sense he's only lately started to trust — the bridge.",
    (BR, 12): "They're the eight lines that, when Em hears them this evening, are going to be the lines. He's almost sure. He's maybe sure.",
    (BR, 18): "[shot:establish]Practice is at his garage today. Carl pulls up with the snare. Nate comes over with the bass.",
    (BR, 19): "Em shows up last, with the little portable mic stand she's brought to every practice since June, in the soft case her mother gave her at her high school graduation.",
    (BR, 23): "I — yeah. Maybe. I think so.",
    (BR, 24): "Show me. Don't apologize first. Just show me.",
    (BR, 33): "Is it — it's bad. It's bad, right? I can fix the—",
    (BR, 34): "Shut up. It's not bad.",
    (BR, 35): "It's so not bad.",
    (BR, 39): "[shot:closeup person_b]Dude.",
    (BR, 40): "Run it with the band. From the top of the song. Nobody noodle.",
    (BR, 48): "That's — yeah. That's the song.",
    (BR, 49): "That's the song, Jess.",
    (BR, 50): "...Oh. Okay. Oh.",
    (BR, 52): "[shot:closeup person_b]Second. Okay. Second.",
    (BR, 53): "Three more times. Then Box Fan, then Blowback, then Here Comes Your Man. Then the whole set top to bottom, in order, no stopping, no noodling, Nate. Then we go home.",
    (BR, 59): "By the time the light through the garage vent goes orange, practice is done.",
    (BR, 71): "The bridge is yours. I told you Wednesday what it needed. You wrote it. Me telling you doesn't make it mine. Take this one. I mean it.",
    (BR, 73): "Em—",
    (BR, 74): "What.",
    (BR, 75): "[shot:closeup person]Thanks. I — thanks. I had a whole thing to say. Thanks.",
    (BR, 76): "Don't make it a thing. Go to sleep. Tomorrow's — tomorrow's going to be tomorrow.",
    (BR, 79): "[shot:establish]Jesse stands alone in his driveway for a while after the band's gone.",
    (BR, 89): "Jesse eats the sandwich at the counter. He'll take the Civic past the strip mall on the way to nothing in particular. Just the drive-by. It's not a big deal. It's never a big deal. He's been doing it since June.",
    (BR, 95): "The unit is dark tonight. The papered-over front window is — Jesse slows the Civic to look — still papered over.",
    (BR, 102): "Jesse pulls into a spot and sits. Somebody's in there. Going by the Tacoma and the lighting van, almost certainly DJ Chess. Tomorrow at nine he opens for her. Tonight she's right there, through that door.",
    (BR, 116): "Yeah. Suburban Blight. I was — I was driving by. The door was open. I'm not — I'm not a creep. I'm the opener.",
    (BR, 118): "[shot:closeup person]Okay. Yes. Okay.",
    (BR, 124): "[shot:closeup person]There's a bass thing on the back wall. Every third beat. It's doubling. Not bad. It's just — it's a thing. You can feel it right here.",
    (BR, 126): "Yeah. I mean — yeah. Every third beat.",
    (BR, 130): "[shot:closeup person]Yeah. That's — yeah. That's clean now.",
    (BR, 146): "Hey. Hi, Ramón.",
    (BR, 150): "[shot:closeup person]I can stay for a while. Not all night — I've got a thing early tomorrow. A morning thing.",
    (BR, 152): "Cool. Okay. Cool.",
    (BR, 165): "[shot:closeup person]I have no idea what to do with that one. I don't know what that song is doing. Is that bad to say?",
    (BR, 170): "When does that one go in your set?",
    (BR, 172): "Okay. So it's the bridge. Of the set. Sorry — that's how my brain does it.",
    (BR, 177): "[shot:closeup person]Yeah. I'm — I'm in a band. We spent all week fighting about set order. Em won. Em always wins.",
    (BR, 179): "Yeah. That's us. That's — yeah.",
    (BR, 181): "Five songs. Grid Failure opens. Then a new one — we only finished it, like, today. Then Box Fan, which is literally just a song about a box fan. Then Blowback. Then Here Comes Your Man, the Pixies one, with Em singing lead.",
    (BR, 183): "Because it's the — it's the song. Em says by the second song the room's still warming up but it's already paying attention, and the new one's the one we want them to remember.",
    (BR, 185): "She usually is. It's kind of annoying.",
    (BR, 186): "What's the new one about?",
    (BR, 188): "It's — it's about the substation. The one that closed in April. It's about the people who are still here, who knew about it when it was running, and who are still — this summer — in the parking lot. It's better as a song. Everything I say is better as a song.",
    (BR, 193): "When Jesse finally checks his phone, he's been in the venue about an hour and a half. At Chess's rate — a cue every twenty-some minutes — he's helped lock four. The fifth is in progress. He should go.",
    (BR, 194): "Tonight he met the person whose name is on the flyer next to his. Tomorrow she's going to remember him as the kid who heard the bass on the back wall, if she remembers him at all. That's fine.",
    (BR, 195): "That's how this works.",
    (BR, 196): "Chess. I gotta — sorry. I gotta head.",
    (BR, 200): "[shot:closeup person]Thanks for letting me stay. It was — good to meet you. See you tomorrow. Obviously. I'm the opener.",
    (BR, 209): "I'll — I'll be in the room. I mean I'll be there. In the room. Watching. Not watching. Listening.",

    # ── Ch 20: the prints ──────────────────────────────────────────────────
    (PR, 5): "[mood:night]He doesn't take the back road past the strip mall on the way home. He takes the front road, which is faster. He's done enough driving past things for one night.",
    (PR, 6): "[sfx:vn_pull_in 0.25]He pulls into the driveway. His mom's car is there. His dad's truck is there too. The kitchen light's on.",
    (PR, 20): "I — I drove past the venue. The DJ was in there doing her lights. So I — I went in. Is that weird? I went in.",
    (PR, 22): "She used me. In a good way. She stuck me at the back of the room listening to her cues. She wanted somebody whose ears weren't already used to the room.",
    (PR, 24): "It was generous the way working people are generous. She got use out of me. I got an hour and a half in a room with a real working DJ. I would've paid.",
    (PR, 26): "Sit. You want coffee?",
    (PR, 30): "What's the assignment?",
    (PR, 38): "Yeah. The pot's the whole picture. The shadow makes it. I wouldn't have thought a picture of the back of our shed would be one I'd want to look at twice. I want to look at this one twice.",
    (PR, 41): "You're — yeah. I mean it, Dad.",
    (PR, 43): "How was practice?",
    (PR, 44): "[shot:closeup person_b]We — we got the bridge. The new one. Substation Nine. The bridge is the song. We're playing it second tomorrow. Em decided. Em decides things.",
    (PR, 45): "What's the song about?",
    (PR, 53): "I — I should've told you before now. I'm — I'm telling you now. That's — yeah.",
    (PR, 54): "I know you are.",
    (PR, 56): "Are you in the parking lot? In the song.",
    (PR, 57): "[shot:closeup jesse]I'm — yeah. The bridge is — the bridge is 'here we are anyway.' The bridge is the parking lot.",
    (PR, 60): "[shot:closeup jim]The song's going to land tomorrow, son. The room is going to know what you're saying. Anybody in The Foxhole on a Saturday night in this town knows what the substation is.",
    (PR, 61): "Some of them are going to hear it and get uncomfortable.",
    (PR, 62): "Some of them are going to hear it and be — be glad somebody finally said it. The room is going to be both of those things at once.",
    (PR, 63): "You'll feel it from the stage. You play through it.",
    (PR, 64): "[shot:closeup jesse]Okay. Okay, Dad.",
    (PR, 65): "[shot:closeup jim]Don't apologize for the song. Don't introduce it with some little I'd like to dedicate this to. Just play it. The song does the work. An introduction would only — it would only undercut it.",
    (PR, 66): "[shot:closeup jesse]No dedication. Got it. I was — I was totally going to do a dedication.",
    (PR, 67): "[shot:closeup jim]I'm — I'm going to be glad about it, Jesse. For the rest of my life. That song is the one this town didn't know it needed somebody to write. You wrote it.",
    (PR, 72): "Are you — are you coming tomorrow?",
    (PR, 75): "...Yeah?",
    (PR, 78): "Dad. You don't — you don't have to come. Seriously. It's a bar. It's fine.",
    (PR, 82): "Okay. Okay, Dad. That's — okay.",
    (PR, 85): "Thanks, Dad. For — for telling me the leaving part. Before.",
    (PR, 88): "Eileen comes downstairs in her robe.",
    (PR, 96): "Mom. Oh my God. Okay. Yeah.",
    (PR, 102): "...Okay.",
    (PR, 113): "She really is.",
    (PR, 115): "Going. I'm going.",
    (PR, 119): "The print of the pot is — it's really good. I'm going to — I'm going to keep thinking about it.",
    (PR, 121): "Yeah. Please. Yes.",
    (PR, 131): "Lying there, he doesn't know what. Not all of it.",

    # ── Ch 21: Cosmic, Saturday ────────────────────────────────────────────
    (CC, 6): "Maya notices it at the front door of Cosmic Comics, with the ring in her hand: it's the first Saturday in five weeks the keys haven't been heavy. They're the same keys.",
    (CC, 11): "The morning light comes in slanting through the painted Galactus on the front window",
    (CC, 21): "She's ready. Probably. Yes. Ready.",
    (CC, 24): "[shot:insert arrivals]The early customers are mostly regulars. Phil — who asked about the Saga hardcover on Tuesday and has been back twice since — comes in before eleven to look at the new arrivals.",
    (CC, 31): "I'll find it. Is it the one with the audio? I'll find it.",
    (CC, 33): "[shot:closeup person_b]I will. Promise.",
    (CC, 36): "Hal calls a little after eleven.",
    (CC, 40): "Better than I expected. Twelve in already. The Comicpalooza halo is real, Hal. It's, like, scientifically real.",
    (CC, 41): "Say again? You're breaking up, kid.",
    (CC, 42): "TWELVE. Customers. Already.",
    (CC, 43): "Comicpalooza what?",
    (CC, 44): "[shot:closeup person_b]Halo. It's — never mind. It's busy.",
    (CC, 45): "How many through the door now?",
    (CC, 46): "Fifteen. Sixteen. Sorry — customer.",
    (CC, 51): "[shot:establish]By a quarter to one the shop's had twenty-two customers, and the floor's at fifteen people at once — three at the new arrivals shelf, four at the back issues, two at the manga wall, two at the Pokémon section, two at YA,",
    (CC, 74): "Sir? I'm going to take that, okay? It's just an old display piece. I keep it in the back.",
    (CC, 80): "Just an old display thing I keep in the back. You okay? You kind of zoned out there for a second.",
    (CC, 82): "Yeah, the AC's fighting for its life today. Take your time. There's water up front by the register if you want it.",
    (CC, 92): "[shot:insert door]The wanderer comes back a little after one. He's — Maya clocks him at the door — completely himself again. The not-quite-present look is gone. He comes in like any returning customer.",
    (CC, 98): "[shot:closeup person_b]Go for it.",
    (CC, 106): "Around three, a woman in her thirties comes in asking about a graphic novel her therapist recommended for her seventeen-year-old daughter, who's going through some specific small thing this summer.",
    (CC, 110): "Hal calls again right after.",
    (CC, 114): "Thirty-eight in. The floor's at, like, twenty. This is the busiest Saturday all summer. It's a lot. It's good. It's a lot.",
    (CC, 118): "[shot:closeup maya]Okay. Quick weird thing. The Speak & Spell did the thing. A customer picked it up and just — walked it around the store, like a metal detector. I got it back. He was confused, snapped out of it fast, no harm. It went dim the second I took it. It's under the register now. I'm fine. My hands are shaking a little, but I'm fine.",
    (CC, 121): "Yeah. He came back. Bought three issues. Told me his name. He was embarrassed, but he didn't seem — he didn't seem touched. You know?",
    (CC, 126): "No. That's — no. That was the whole weird thing.",
    (CC, 131): "She doesn't text Rick all afternoon. Around three-thirty she decides she'll do it at close. Fine. A plan. She files it, handles the floor, moves on.",
    (CC, 135): "[sfx:vn_shop_bell @64%]The regular buys five and leaves. The bell chimes. The shop is empty.",
    (CC, 139): "Her face does absolutely nothing about this. Inside, she is running a very small, very private victory lap.",
    (CC, 142): "Then the close is done.",
    (CC, 148): "Hey Rick. Quick one. The S&S went red today for a customer. Tom Bell, comes in monthly. He picked it up and walked it around. I intercepted. He snapped out of it fast. Came back after,",
    (CC, 149): "[shot:closeup person]fine. Bought three issues. No harm. It stayed dim under the register the rest of the day. Note on your desk. Sorry this is long. See you tomorrow.",
    (CC, 154): "[shot:insert phone]Maya reads the reply twice. She puts the phone in her bag, goes out the back, locks it, tests the deadbolt, tests it again, and walks to her bike at the rack.",
    (CC, 157): "The light is the lavender Texas does in the long Saturday dusk. The cicadas on the cedar route are going full volume. The air is finally starting to drop into something a person can breathe.",
    (CC, 161): "I'm sixteen.",
    (CC, 163): "For four months I've been getting trained for something I don't have a name for. I don't know if it's going to be a job. I don't know if it's a part-time thing through senior year.",
    (CC, 164): "I don't know if the paid part comes later or never.",
    (CC, 165): "[shot:establish]I just know these four months have been turning me into somebody who can be alone in a shop on a busy Saturday and not fall apart because she's alone.",
    (CC, 169): "I'm going to ask Rick next week if I can keep working through senior year. Two days a week. Saturdays, maybe Wednesdays. He'll probably say yes. I'm going to ask anyway. I might make a card.",

    # ── Ch 21: the porch ───────────────────────────────────────────────────
    (PO, 11): "Fifty-four customers. Curtis's good-Saturday number is forty-five. I beat it. I'm not bragging. I'm a little bragging.",
    (PO, 14): "Yeah. He is. He'll survive.",
    (PO, 19): "Maya tells her. Quickly. The wanderer. The device. The slow walk through the back of the store. The intercept. The blink. Must have been the heat. The recovery. The call with Hal. Rick's reply. She doesn't dramatize. Mostly.",
    (PO, 24): "Why did it pick him?",
    (PO, 27): "Grandma. Can I ask you something?",
    (PO, 29): "Has it ever picked somebody it shouldn't have? Somebody the network didn't want it to pick?",
    (PO, 35): "[shot:closeup person]And the 2003 one?",
    (PO, 40): "Today's was the right person? Tell me today's was the right person.",
    (PO, 47): "[shot:closeup person]I'm going to ask Rick to let me keep working through senior year.",
    (PO, 49): "How do you always know?",
    (PO, 51): "I'm going to ask. I don't want to just assume. Assuming is how you end up looking dumb in front of people.",
    (PO, 53): "Maya, in the second chair, drinks her iced tea. The two of them sit on the porch in the quiet of a Saturday night.",
    (PO, 57): "Maya doesn't answer right away. Her throat's doing a thing.",
    (PO, 73): "[view:caldwell_porch_night_car][shot:insert car]A car comes down the street. Not a car Maya knows. It's going slow — the way cars go slow on a residential street when the driver is looking for an address.",
    (PO, 76): "She thinks, with the careful attention she's been training all summer: probably nothing.",
}

CHAR = {}
OPTS = {}
RETIRE = {}
CARD = {}
