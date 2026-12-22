"""Vol 6 voice pass, draft 5 (2026-12-22): the prelude, fixed.

Andy: "fix the prologue, I think it's wrong about the kid in the darkroom, that
should be jesse's dad, and ben should be a teen with the rest of the kids."
- The darkroom is Mr. Henderson's (Jesse's father), not Rick Salazar's — the
  half-bath off the Henderson garage (the set's avocado tile kept). Its thought
  ("Huh.") was already spoken as Henderson; it moves to Mr. Henderson. Ch 4's
  speak-and-spell called the same darkroom a broom closet: now the half-bath too.
- Ben Kowalski is seventeen, like every later scene makes him (six-foot-four, two-
  a-days, the Pit Stop's weekend grill), not the diner's fifty-four-year-old owner.
- Maya's prelude thoughts said Sam had texted her at midnight; in Ch 2 Sam texts
  her for the first time since bio lab. Maya hears about Diego the way the back
  room says she did — somebody told her before Sam knew (a call to her
  grandmother's house) — in her own voice (unsure, nerdy, sarcastic).
- The title cards' clock times and house numbers go (coordinates); the places stay.
"""

P = "vol6_ch0_prelude"
SS = "vol6_ch4_speak_spell"

CARD = {
    (P, 4): {"text": "Harmony Creek Estates", "sub": "Sunday · early June · before anyone's up"},
    (P, 11): {"text": "Sam Miller's Bedroom", "sub": "Meadowlark Circle"},
    (P, 25): {"text": "Diego Ramos's Bedroom", "sub": "Ashberry Drive"},
    (P, 34): {"text": "Graciela's Bedroom", "sub": "down the hall"},
    (P, 45): {"text": "The Darkroom", "sub": "the Henderson house · Meadowlark Circle"},
    (P, 56): {"text": "Maya Daigle's Bedroom", "sub": "her grandmother's house · Prairie View"},
    (P, 71): {"text": "Pit Stop Diner", "sub": "the back office, before opening"},
    (P, 85): {"text": "The Water Tower", "sub": "Gallatin Avenue"},
    (P, 96): {"text": "Chief Miller's Kitchen", "sub": "Meadowlark Circle"},
    (P, 112): {"text": "The Town Wakes", "sub": "Sunday morning"},
}

TEXT = {
    # the darkroom: Jesse's father
    (P, 47): "[trip:1.2]At the Henderson house on Meadowlark Circle, in the old half-bath off the garage — the 1974 avocado tile still on the walls — Jesse's father is developing photographs.",
    (P, 48): "Mr. Henderson spends more and more of his time in here lately. His wife has stopped asking about it. His son has started listening for the door.",
    (P, 49): "He'd tell you it's a hobby. He'd tell you it relaxes him. These days he doesn't tell anybody much of anything.",
    (P, 50): "[shot:insert photograph]The photographs are from Thursday. He had his camera at the corner of Gallatin and Fifth, shooting the new construction on the NexCorp lot. He doesn't know yet what's on them. That's the thing about film. You have to wait.",
    (P, 51): "[shot:insert tray]He slides the paper into the developer tray. Tongs. He watches.",
    (P, 52): "[beat:chill][panel:vol6_first_print][mood:macro_haze][shot:insert photograph~]The image comes up slow, the way they always do — a grey wash that turns into shapes that turns into a picture. The NexCorp van. Two men in navy polo shirts.",
    (P, 53): "And at the very edge of the frame, half cut off by the border, a black pickup with Louisiana plates.",
    (P, 54): "Huh.",
    (P, 55): "[panel:off]He pins it on the line and writes something in his notebook. Then he stands there in the red light for a long time, looking at the edge of the frame, and doesn't hear his son go down the hall past the door.",
    # Maya
    (P, 59): "[trip:1.2]Maya Daigle is awake because Maya Daigle is always awake at 6:16. She has been since she was nine, when her mother told her the first hour of the day belongs to you and nobody can take it.",
    (P, 60): "Her mother was wrong about almost everything. She was right about this.",
    (P, 61): "[mood:dawn_warm][shot:insert notebook]Maya is cross-legged on her bed with a spiral notebook in her lap, writing in the fast, cramped hand nobody else can read. On purpose. Mostly on purpose.",
    (P, 62): "Somebody called the house at midnight. Grandma took it in the kitchen with the door shut, which she never does. This morning she said one thing: the Ramos boy didn't come home.",
    (P, 63): "So Sam Miller finds out today. I sat next to Sam Miller in bio for a whole semester and she noticed every single thing in that room except me. Which is fine. Which is totally fine.",
    (P, 64): "Things I know (a list, because lists are the only way I can think; sorry, notebook): Diego was working on something. Diego stopped talking about it. In every story ever, that's the part where it got serious.",
    (P, 65): "He didn't tell Sam it got serious, which means he was protecting her, which means he figured she'd try to stop him. Which she would. Which means he knew it was dangerous.",
    (P, 66): "And he went anyway. Classic idiot-hero move. I already hate it.",
    # Ben, seventeen
    (P, 74): "[trip:1.2]Ben Kowalski is in the back office of the Pit Stop before anybody else, because the diner opens at seven and Ben, who works the grill on weekends, likes to get there an hour early —",
    (P, 75): "not because anyone asked him to, but because the hour before the doors open is the only quiet hour he gets. No customers. No coaches. No dad.",
    (P, 76): "[shot:insert desk]He's at the old desk in the back — the one that used to be Rick's father's — in the chair that's been reupholstered twice, his knees too big for the kneehole, a legal pad in front of him.",
    (P, 77): "[shot:insert legal_pad]On the legal pad, in careful block letters:",
    (P, 81): "He puts the pen down. He picks it back up.",
    (P, 82): "He's seventeen and six-foot-four, and most of this town decided a long time ago that he isn't much of a talker — which is fine, because it means they talk in front of him. He's been listening since March. He knows what it feels like when a situation is about to become a situation.",
    # the water tower van
    (P, 89): "[mood:macro_haze][shot:insert van]A white NexCorp Residential Solutions van is parked beside the fence, engine off. Nobody gets out. It's been there since before it got light.",
    (P, 92): "He sends a text. The answer comes back fast.",
    # the chief's kitchen
    (P, 99): "[trip:1.2]Chief Dale Miller — thirteen years running the Harmony Creek police, ex-Marine, father of one, a man who, according to his daughter, is always the last person in any room to say what he actually thinks —",
    (P, 100): "[shot:insert coffee]is at his kitchen counter waiting on the coffee, reading a text.",
    (P, 105): "He reads it twice. Puts the phone down. Pours his coffee.",
    (P, 106): "Picks the phone back up. Doesn't call. Types instead: Understood. Give me the week. Sends it. He has no idea if she'll give him the week. He's buying time, which is what he does when he doesn't know yet what he thinks.",
    (P, 114): "When the sprinklers on Meadowlark Circle finish their cycle, the cracked head on the Miller lawn sputters once and goes still, leaving one last thin arc of water that catches the early light and falls.",
    # Ch 4: the same darkroom
    (SS, 8): "[shot:insert speak_and_spell~]It is broadcasting now. Its red speaker grille is glowing faintly. Not the ordinary amber of its ordinary LED — a different red, more like the red of the darkroom safelight in the half-bath Mr. Henderson turned into a darkroom, across town.",
}

CHAR = {
    (P, 54): ("Mr. Henderson", None),
}

OPTS = {}
RETIRE = {}
