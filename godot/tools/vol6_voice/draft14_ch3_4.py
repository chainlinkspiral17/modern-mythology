"""Vol 6 voice pass, draft 14 (2026-12-22): the rest of Ch 3-4 — Sam's Tuesday
night (the "catalogue", the 1 a.m. call, the dream), the storm and the sedan, the
chief's home office, the Speak & Spell, Mr. Henderson in the booth, Maya under the
floorboard.

Sam's bedtime "catalogue" was a list; it's her own scared, joking head now, same
facts. The storm's stopwatch (six-oh-four, -five, -six, -seven) goes. Ben's "Three
things" becomes a tic Jesse calls out. The chief's office keeps the delayed turn's
menace ("the kind she can get past, or the kind she can't"). Fixed: in the sedan,
"The girl?" was attributed to Claire's partner, who'd just asked the question; it
is Claire's line. Rules: lore/_VOL6_VOICES.md.
"""

SB = "vol6_ch3_sam_bedroom"
ST = "vol6_ch4_storm"
MO = "vol6_ch4_miller_office"
PS = "vol6_ch4_pit_stop"
MF = "vol6_ch4_maya_floor"
SS = "vol6_ch4_speak_spell"

TEXT = {
    # ── Sam, Tuesday night ─────────────────────────────────────────────────
    (SB, 6): "[trip:1.2][mood:night][shot:closeup sam]Sam's in bed. Lamp off. She hasn't showered. For an hour she hasn't done anything except stare at the ceiling and try — really try — to think about today in a calm, organized way, like a person in a movie who's good at this.",
    (SB, 7): "It goes something like —",
    (SB, 8): "Dad's part of it. She doesn't know how big a part. Graciela's part of a network. Maya's part of the network — somebody put her there — and Maya isn't running it either. Nobody she's met is running it. That's the scary part.",
    (SB, 9): "F.T. is running at least some of it, from New Orleans or Graustark, and knew Maya's dad, Jimmy Daigle, back before Jimmy Daigle was — whatever Jimmy Daigle is now.",
    (SB, 10): "Rick. Hal. The reporter and Sunburn Man. A Miriam, probably — nobody's said the name, but there's a Miriam-shaped hole in every story Maya tells. And at least one more grown-up she can't place. Nodes. Her life has nodes now.",
    (SB, 11): "Ben's been doing the same thing from the other end for three months without knowing there was a network. He's about to find out. She almost feels bad for him.",
    (SB, 12): "Jesse's dad is in it somehow — but more and more she thinks it's something happening TO him. Not something he's doing.",
    (SB, 13): "And Diego's alive. Diego's being held. Diego is not okay, and Maya said to take that the bad way. Sunday's the hinge. Five days to practice being somebody who can handle this. Five days. She can't even handle Tuesday.",
    (SB, 14): "She sleeps badly. But she sleeps.",
    (SB, 16): "[trip:1.2][mood:macro_haze][shot:insert door~]Sometime after one she's awake for a second, and she hears it — from her parents' room down the hall, through two walls — her father's phone buzzing. She hears him pick up.",
    (SB, 19): "She keeps both words. It's a long time before she sleeps again.",
    (SB, 25): "[view:sam_bedroom_asleep_lamp][mood:dream_blur][shot:insert notebook]She wakes a minute later and writes it all down before it can get away, and goes back to sleep, and this time she doesn't dream at all.",

    # ── the storm, the sedan ───────────────────────────────────────────────
    (ST, 8): "[shot:establish][sfx:vn_thunder 0.5]Just after dawn the first thunder rolls across the subdivision, deep and sustained, the way thunder rolls when it's been gathering off the Gulf since midnight,",
    (ST, 12): "Then the first transformer on Gallatin trips. The power flickers across four blocks. A minute later it resets itself, and the power comes back.",
    (ST, 15): "[mood:macro_haze][shot:insert sedan]In a white sedan parked at the gravel turnout past the last named road on the east side of the subdivision,",

    # ── the chief's home office ────────────────────────────────────────────
    (MO, 12): "[panel:off][shot:closeup miller~]They moved it up. That means they know something changed.",
    (MO, 13): "Sammy knows.",
    (MO, 14): "She's known since Sunday night. She hasn't said one word. She's handling it the way she handles everything — she's planning. And for the first time in her life, I can't see what she's going to do before she does it.",
    (MO, 15): "So I'm going to have to decide what kind of father I am this week. The kind she can get past. Or the kind she can't.",
    (MO, 23): "I love her.",
    (MO, 24): "And I don't know, today, what to do about that.",

    # ── the Speak & Spell ──────────────────────────────────────────────────
    (SS, 65): "Rick. Was that — was that you?",
    (SS, 67): "The Speak & Spell. It said my name. It SPELLED at me.",
    (SS, 70): "I liked it. Is that weird? I liked it.",
    (SS, 74): "[shot:closeup person_b]Who is he?",
    (SS, 78): "Does he know Diego?",
    (SS, 82): "The imps have... opinions.",
    (SS, 86): "[shot:closeup person_b]Rick. Is Frasier — is he okay? Like, okay okay?",

    # ── Mr. Henderson in the booth ─────────────────────────────────────────
    (PS, 4): "[mood:lunch][air:rain]Jesse comes in way early for his three o'clock, because Ben texted him to. Ben never texts him to.",
    (PS, 9): "Hey. You said come early. You never say come early. What happened? Is it bad?",
    (PS, 10): "Three things. One: Saturday's match got moved to Friday. McClary texted me this morning.",
    (PS, 11): "Of course it's three things. Okay. Go.",
    (PS, 12): "Two: your dad came by this morning. Bought a coffee. Sat in the back booth by the window, twenty minutes. Didn't order food. Didn't take his phone out. Just — sat.",
    (PS, 14): "[shot:closeup person]My dad was — here? My dad?",
    (PS, 16): "Why? Why would he — why.",
    (PS, 17): "Don't know. He didn't say anything to anybody. He looked — Jess. He looked like a guy trying to decide whether to come back to the office and talk to me. Deciding not to. And sitting out there long enough that I'd know he'd been there.",
    (PS, 18): "Did he see you?",
    (PS, 19): "[shot:closeup person_b]Through the pass-through, maybe. He was sitting where he could see the grill. I don't know if he looked.",
    (PS, 22): "What's — what's three.",
    (PS, 23): "[shot:closeup ben]Three. Sam Miller filed a missing-persons report on Diego this morning, from the Kwik Stop. It got deleted inside forty minutes. A New Auburn detective came in and told her. Gave her a fake-name card. Told her to stay off the PSA.",
    (PS, 26): "[shot:closeup jesse]How do you KNOW all this?",
    (PS, 27): "The detective's nephew comes in after practice every afternoon. He came in at two and said his uncle had a weird morning. He's sixteen. He doesn't know what he said. I know what he said.",
    (PS, 30): "So what do we — what are we going to do?",
    (PS, 31): "[shot:closeup ben]Breakfast with your mom Saturday, like we planned. Friday's match — I'll go, but I might not get in the ring this time. Depends how it's shaping up.",
    (PS, 32): "And if your dad shows up in the booth again, we let him sit.",
    (PS, 33): "[shot:closeup jesse]Let him — sit?",
    (PS, 34): "[shot:closeup ben]He's trying to decide something, Jess. Let him. Don't push. Don't tell him we know. If he decides on his own, it'll stick.",
    (PS, 37): "How are you so calm. How are you THIS calm? I'm the — I'm the opposite of calm.",
    (PS, 39): "Three months of watching cars. Same skill. Nobody moves fast unless they're supposed to. Most things sort themselves out if you let them breathe.",
    (PS, 40): "That's — that's terrifying, actually.",
    (PS, 42): "Okay. Okay.",
    (PS, 44): "[shot:insert bell][sfx:vn_shop_bell 0.5 @56%]A few minutes into Jesse's shift, the bell over the diner door chimes.",
    (PS, 48): "[mood:macro_haze][shot:closeup henderson~]Mr. Henderson sits in the booth for forty-one minutes. In forty-one minutes, he doesn't move.",
    (PS, 49): "[view:pit_stop_kitchen_ten][shot:insert bill][sfx:vn_shop_bell @87%]Then he gets up. He leaves a ten on the table for the coffee he never ordered. He walks out. The bell chimes.",
    (PS, 58): "He's — he's trying. Right? That's him trying.",
    (PS, 60): "He's fighting it. Whatever it — he's fighting.",
    (PS, 64): "[beat:still]Can you hold on to that? The bill. For me. I'll lose it. I'll lose it on purpose.",

    # ── Maya under the floorboard ──────────────────────────────────────────
    (MF, 10): "I know. I want to. I think. I want to.",
    (MF, 23): "Grandma? Are you — Grandma.",
    (MF, 34): "[shot:closeup person]Do you know his name?",
    (MF, 38): "Yeah. Same handle. Forty-eight years later.",
    (MF, 44): "[shot:closeup maya]Grandma. Mr. Dean was — he was at a funeral in Graustark last week. He talked to a woman named Joanna LeMoine, whose name I've ALSO heard, which, how. He's been around this whole time.",
    (MF, 46): "[shot:closeup maya]So what do I — what am I supposed to do with this?",
    (MF, 50): "[shot:closeup maya]Should I tell F.T. I've seen it?",
    (MF, 54): "Okay. One week. Okay.",
    (MF, 70): "I'm going to use every day of it.",
}

CHAR = {
    (ST, 31): ("Claire", None),
}
OPTS = {}
RETIRE = {}
