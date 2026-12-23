"""Vol 6 voice pass, draft 9 (2026-12-22): Ch 7-8 without Sam — Ben and Eileen at
the Pit Stop (Ben's moment), Mr. Henderson comes up the stairs, the porch, the
hospital (Ben: "Stay at my house"), Anita's kitchen.

Ben in the booth was the book's other recitation ("Three things. The first is the
easiest. Your husband came in here on Wednesday at eleven-fifteen ..."); it is a
seventeen-year-old who practised in the walk-in, with every fact kept. Mr.
Henderson's own broken confession is kept as written. Continuity: the darkroom is
no longer a "broom closet" (the prelude, Andy: the half-bath off the garage), and
Saturday night's "tomorrow's the courthouse" (it is Monday) is fixed.
Rules: lore/_VOL6_VOICES.md.
"""

PS = "vol6_ch7_pit_stop"
HK = "vol6_ch7_henderson_kitchen"
HD = "vol6_ch7_henderson_driveway"
HO = "vol6_ch7_hospital"
KK = "vol6_ch8_kowalski_kitchen"

TEXT = {
    # ── the Pit Stop booth ─────────────────────────────────────────────────
    (PS, 10): "[shot:closeup eileen]He stands up when she comes through the door. He doesn't do the overfamiliar diner hello Brenda trains the front-of-house to do.",
    (PS, 11): "He just waits at the booth until she gets there, and then says, in the steady voice he's been practicing in the walk-in since six:",
    (PS, 12): "Mrs. Henderson. Thanks for coming. I — thanks.",
    (PS, 16): "Sit down, Ben. You're making the booth nervous.",
    (PS, 21): "He also agreed because, in the eight days since Diego went missing, he's found a small, specific peace in being told what to do by somebody he's started to trust.",
    (PS, 22): "He's in the kitchen now, doing the eggs, and burning one.",
    (PS, 28): "Okay. Your text said you needed to talk to me about Jim. Before my coffee. Which I'm choosing to find charming.",
    (PS, 34): "Three things. The first one's the easiest. Wednesday your husband came in and sat in this booth for forty-one minutes. Didn't order. Lydia tried twice. He said no thank you both times.",
    (PS, 35): "He looked like a man trying to decide whether to come back to the kitchen and say something to me. He didn't. When he left, he left a ten on the table.",
    (PS, 38): "On the back, in pencil — it's his handwriting, Jesse checked — there's a note.",
    (PS, 47): "Second. Since Sunday, Jesse's been finding prints in your husband's darkroom. Eight-by-tens. The Gas & Go. Meadowlark. The front gate.",
    (PS, 48): "[shot:closeup person]There are people in them. Specific people. Jesse checked the negatives. The people aren't on the negatives. Just the prints.",
    (PS, 51): "[shot:closeup person]We've figured out two of them. One's a man in a charcoal suit, looking straight at the camera. We don't know who he is.",
    (PS, 52): "The other one's about four feet tall, in a wide hat, holding a hand-rolled cigarette. I can't ask you to take that seriously. I'm asking you to anyway.",
    (PS, 54): "Third. He's fighting it. Whatever it is. I don't know what it is. I don't know how it works.",
    (PS, 55): "But Jesse and I think the note was him telling us he's trying to come back from wherever it's put him. He came in here because he was trying.",
    (PS, 56): "He wrote it knowing one of us would read it. I think — Eileen, I think it's what he could get out before it made him stop.",
    (PS, 62): "The photographs? Jesse says since the start of May. Maybe before.",
    (PS, 69): "Because — this isn't the only thing happening in town this week. A kid got taken. Diego Ramos. As of last night, he's safe.",
    (PS, 70): "Jesse, me, Sam Miller, Maya Daigle — we've been on it. The grown-ups did the rescue. We've been holding the information. We couldn't tell anybody anything new until it was done.",
    (PS, 71): "I'm sorry. Friday had to happen first.",
    (PS, 79): "Okay. So. You four kids. Against — whatever this is.",
    (PS, 84): "Ben. I'm going to tell you something, and I want you to file it, because I think you and I are about to be on the same side of something for a while, and you should know what you're working with.",
    (PS, 86): "I've known something was wrong with Jim for fourteen months. I didn't have a name for it. I started keeping a list right about when you started yours.",
    (PS, 91): "I haven't shown it to anyone. I haven't told Jim I keep it. For fourteen months I've been waiting for somebody to walk up to me with one sentence that would let me believe my own list. You just did.",
    (PS, 94): "Don't be sorry, Ben. Be glad. I've been alone with this. I'm not anymore. That's what your sentence did. That's what Jesse did. That's what Jim did, writing what he wrote on that bill.",
    (PS, 101): "[shot:closeup ben]Step one — you and Jesse and me sit down with Mr. Henderson when he comes out of the darkroom. We don't confront him. We don't push. We just sit in the kitchen with him. We eat.",
    (PS, 102): "If he wants to write things down, we give him a pen. If he wants the lights off, we turn them off. If he wants quiet, we're quiet. I will come back when I can — that means sometimes he does.",
    (PS, 103): "So we're there when he does.",
    (PS, 105): "[shot:closeup ben]Step two — there's a man in Graustark named Frasier Temple. He runs — digital things. Imps. He's been watching this town through them. He's who's been telling us things.",
    (PS, 106): "He might know what's using your husband. I can ask Maya to ask him. If he knows, we'll know.",
    (PS, 108): "[shot:closeup ben]Step three — I don't have a step three. I think step three is whatever step two tells us. One and two first.",
    (PS, 118): "We're all lucky. In the group. I'm kind of just figuring that out.",

    # ── Mr. Henderson comes up ─────────────────────────────────────────────
    (HK, 8): "[shot:insert basement]For four hours the smell has been rising through the house — past the laundry room, down the basement stairs, into the darkroom, where Mr.",
    (HK, 25): "It's a lot, isn't it.",
    (HK, 26): "[shot:closeup person]Yeah, Mom. It's — yeah. It's so much.",
    (HK, 96): "Mr. Henderson. There's a man in Graustark named Frasier Temple. He runs the kind of system that probably knows what got put in your camera.",
    (HK, 97): "Maya — Maya Daigle, she's one of our friends — has a way to ask him. We can find out what it is. And whether it can come out.",

    # ── the porch ──────────────────────────────────────────────────────────
    (HD, 11): "He's going to be — is he going to be okay? He's okay. Right?",
    (HD, 13): "You sure?",
    (HD, 15): "Like — sure sure? How?",
    (HD, 19): "[shot:closeup jesse]I love him, Ben. That's a weird thing to say on a porch. I love him.",
    (HD, 25): "Get some sleep, Jess. Monday they put Sam's dad under oath. We're not all going. But she's going to need texts. We're on text duty.",
    (HD, 26): "I'll text her. In the morning. I'll write it out first, so it comes out right.",
    (HD, 30): "Thanks. For — the whole — thank you.",

    # ── the hospital ───────────────────────────────────────────────────────
    (HO, 19): "She's — she's going to be okay. They said the surgery's straightforward. She's seventy-one but she's tough. Three weeks of rehab. Then home. That's what they said. I wrote it down.",
    (HO, 25): "[shot:closeup maya~]She's been carrying this for thirty-seven years. Since my grandfather. And then I showed up, and then this week happened, and she — she put it down. Just enough to fall. That's on me. Right? Kind of?",
    (HO, 31): "I know. I know. Okay.",
    (HO, 36): "[shot:closeup person_b]I — I don't know. The social worker came down. I told her I have a friend. Apparently I don't technically have a guardian alternate listed. I didn't know that was a form. Everything is a form.",
    (HO, 43): "[shot:closeup person]Are you sure? Your family doesn't even know me. I'm a lot.",
    (HO, 46): "I'm sure.",

    # ── Anita's kitchen ────────────────────────────────────────────────────
    (KK, 22): "Yes. Eggs. Please. Thank you. Sorry — yes.",
}

CHAR = {}
OPTS = {}
RETIRE = {}
