"""Vol 6 voice pass, draft 10 (2026-12-22): the early scenes without Sam — the
Gas & Go handoff (Ch 1), Monday's roll call (Ch 2), Ben's legal pad (Ch 3).

Andy: "It should feel like we're going on a journey with them, not being told of
their coordinates at all times." Ch 2's roll call ("Sam Miller has the
noon-to-eight. Maya Daigle has Cosmic Comics until five ...") was coordinates and
nothing else; each shift now says how that kid is. The handoff loses its stopwatch
(15:04, 15:11, 15:14, 15:16, 15:17). Ben's legal pad keeps every entry, in Ben's
own block-letter voice. The chief's PENDING — R folder (four others, the oldest
from 2019) is kept: it is his menace. Rules: lore/_VOL6_VOICES.md.
"""

GG = "vol6_ch1_gas_and_go"
GO = "vol6_ch2_gas_oracles"
PO = "vol6_ch3_pit_stop_office"

TEXT = {
    # ── Ch 1: the handoff behind the car wash ──────────────────────────────
    (GG, 9): "[shot:insert pickup][sfx:vn_pull_in 0.25]Midafternoon, a black pickup with Louisiana plates pulls into the lot. It doesn't pull up to a pump.",
    (GG, 13): "[shot:insert van]A few minutes later a white NexCorp Residential Solutions van comes in and parks beside the pickup. Two men get out — navy polos with the NexCorp logo on the chest, khakis, work boots.",
    (GG, 16): "Words get exchanged that Skip can't hear. It takes a couple of minutes. Skip looks up from his phone once, sees nothing through the window that needs him, and looks back down.",
    (GG, 17): "[mood:fluorescent_corridor][shot:insert envelope~]The pickup's driver hands one of the NexCorp men a small manila envelope. Not sealed. The man opens it, looks inside, folds it once, and puts it in his back pocket. He nods.",
    (GG, 21): "[shot:insert pickup]When Skip finally looks up again, he can just see the back corner of the pickup — the tailgate, the Louisiana plate — parked behind the car wash, engine off, the driver presumably still in it.",
    (GG, 25): "[shot:insert pickup]The driver reaches into the glovebox and takes out a little stack of index cards held together with a rubber band. Every card has a handwritten address on it.",

    # ── Ch 2: Monday, where everybody is (and how) ─────────────────────────
    (GO, 9): "Sam has the noon-to-eight at the Kwik Stop, and has already checked her phone forty times since she woke up.",
    (GO, 10): "Maya has the comic shop until five, alone, with a long box of back issues and a bad feeling she can't name yet.",
    (GO, 11): "Jesse is closing at the Pit Stop, three to eleven — eight hours of not thinking about his father's darkroom, if he's lucky.",
    (GO, 12): "And Ben has the morning prep at the Pit Stop, six to two, plus an optional double if Jesse needs help — which Jesse, without knowing it yet, is going to.",
    (GO, 14): "His shift supervisor, Skip Donnelly, filed the notation first thing this morning in the little checkbox field the NexCorp employment system provides for exactly this. Filing it, he did not call Diego's grandmother.",
    (GO, 15): "The little checkbox field is cross-referenced, per NexCorp HR protocol, straight to Chief Miller's office. A minute later.",
    (GO, 16): "[shot:closeup miller]Chief Miller reads the notification.",
    (GO, 17): "Chief Miller does nothing about it.",

    # ── Ch 3: Ben's legal pad ──────────────────────────────────────────────
    (PO, 6): "[mood:day_bright][shot:closeup ben]Ben is at the little desk in the back office. His shift ended at two. He isn't technically supposed to be back here. He's here because he's writing.",
    (PO, 7): "It's a list, and the list is starting to feel like something he's going to have to show somebody.",
    (PO, 8): "[shot:insert list]The list, in his careful block letters, says —",
    (PO, 9): "1. RAMOS. Gone since Saturday night, around midnight (neighbors → Jen → Sam → me; my math). Grandmother didn't report it. PSA didn't log it. Nobody's saying anything. The nothing IS the information.",
    (PO, 10): "2. Black pickup, Louisiana plates, in our lot Sunday AND Monday. Driver never comes in. LA 7R3-G92.",
    (PO, 11): "Same truck I saw at the McClary fence Saturday after the match. Almost sure. Same truck. Different guy driving? Don't know.",
    (PO, 12): "3. White sedan at the Kwik Stop. Two people, press lanyard. Not threatening. Probably on our side? NOT confirmed. Guessing. (Write it down when you're guessing, Ben.)",
    (PO, 13): "Shows up at the Kwik Stop and the comic shop within 90 minutes of Sam, both times. It's moving WITH her, not against her.",
    (PO, 14): "4. Unmarked NexCorp van, Gas & Go lot, Sunday afternoon. Handoff with the Louisiana pickup. Envelope. Cash.",
    (PO, 15): "Skip Donnelly didn't see it because Skip was on his phone. Starting to think that's not Skip being lazy. Starting to think somebody pays Skip to be on his phone.",
    (PO, 16): "5. Jesse's dad. Developing pictures with people in them who weren't there. Jesse has the eight-by-tens. I have pictures of the pictures.",
    (PO, 17): "6. The backyard wrestling. Getting worse. Saturday a cop picked my match. That was a test. Of what? Whether I'd get in the ring? Whether I'd lose nice?",
    (PO, 18): "Guess: they're looking for kids who'll do what they're told. Me. Jesse next. Diego — already?",
    (PO, 19): "7. Diego. Already taken? The red dots on his phone — he was tracking Gas & Go shifts. He saw something. He told somebody. The wrong somebody. Now he's where?",
    (PO, 20): "[mood:fluorescent_corridor][shot:closeup ben~]Ben puts the pen down and reads it back.",
    (PO, 21): "He isn't, he realizes, a guy with a legal pad for a hobby anymore.",
    (PO, 22): "He's building a case. And the case is getting big enough that pretty soon he's going to have to decide what he's actually willing to do about it.",
    (PO, 23): "He's seventeen. He's six-foot-four. He's about to be late for the double Jesse asked him to cover this morning.",
    (PO, 24): "[shot:insert list]He puts the list in the bottom drawer, under the folded apron, closes the drawer, and goes out to the grill.",
    (PO, 25): "[shot:establish]The grill is hot. The grill doesn't know about the list, and couldn't do anything about it if it did. Ben picks up the spatula and gets to work.",
}

CHAR = {}
OPTS = {}
RETIRE = {}
