"""Vol 6 voice pass, draft 7 (2026-12-22): Sam's Ch 6-9 — Friday at the Kwik
Stop (Jen; Ben's slushie), Saturday's call with Graciela, Tuesday at the safehouse.

Also, from draft 6's read-through: Graciela told Sam "your father turned himself in
yesterday" (gone with the delayed turn), and the courthouse's chief "slept at the
station" now follows the Sunday-night chicken. Diego's own voice (Ch 9) is kept.
Rules: lore/_VOL6_VOICES.md.
"""

KO = "vol6_ch6_kwik_stop_open"
SL = "vol6_ch6_kwik_stop_slushie"
SF = "vol6_ch7_safehouse"
S9 = "vol6_ch9_safehouse"
CH = "vol6_ch8_courthouse"

TEXT = {
    # ── Friday morning, Jen ────────────────────────────────────────────────
    (KO, 5): "[mood:morning_bright][shot:establish]Sam clocks in. Jen's at the back counter doing morning prep — the coffee carafes, the breakfast burrito warmer, the stack of New Auburn Sentinels by the register.",
    (KO, 9): "Morning, sunshine. You look like death.",
    (KO, 10): "[shot:closeup sam]Thanks, Jen. Morning to you too.",
    (KO, 11): "[shot:closeup jen]Jen looks at her a second longer than usual.",
    (KO, 14): "You good today, baby?",
    (KO, 15): "Totally. Super good. Never better. Why.",
    (KO, 16): "Uh huh. You need a break, you take one. Don't ask me. Just go. I'm here all day.",
    (KO, 17): "...Okay. Thanks.",
    (KO, 18): "[shot:closeup jen~]Jen doesn't ask about Diego. On Wednesday, after Detective Ramirez left, Jen had come out of the back office where she'd been doing inventory and said, quietly: Sammy.",
    (KO, 19): "I don't know what's going on, and I'm going to act like I don't know what's going on, because I think that's what you need from me. But I'm here. Sam had nodded. Jen had gone back to inventory.",
    (KO, 20): "It was the most grown-up thing anybody but Graciela had said to her all week.",
    (KO, 21): "[shot:insert clock]Sam puts on her apron. Stocks the front cooler. Watches the lot. Watches the clock — the real one, by the office door, not the microwave, which runs nine minutes fast and lies to everyone.",
    (KO, 22): "Somewhere this morning, on some highway, somebody's going to stop a van. And I'm going to be ringing up breakfast burritos.",
    (KO, 23): "She works. It's the only thing she can do.",

    # ── Friday noon, Ben's slushie ─────────────────────────────────────────
    (SL, 9): "[shot:closeup customer]Ben. In his Pit Stop shirt, apron off, walking with the very specific casualness of a guy trying extremely hard to walk casually — which, if you know how to read Ben, is a tell the size of a billboard.",
    (SL, 10): "Sam's heart starts doing a slow, heavy thing.",
    (SL, 11): "[shot:insert slushie]Ben goes to the machine. Picks a blue raspberry cup. Fills it. Brings it to the counter and sets it down very carefully, like it's evidence.",
    (SL, 15): "He's out. He's alive. Concussion, dehydrated. But alive. They got him out of the subdivision Wednesday night, and this morning they got him off the van.",
    (SL, 16): "Boyd — the one who hurt him — is headed for Nevada. Vince walked. Tomé took the money. And Sam. When Doyle put him in the car, the first thing he said was your name. First word.",
    (SL, 17): "[beat:lift][shot:closeup sam~]Sam stands there holding the five. She doesn't make change. She doesn't do anything.",
    (SL, 18): "Then her face does the thing a face does when what it's been holding for five days finally — finally — has somewhere to go.",
    (SL, 19): "[shot:insert register]She puts the five in the register. Counts out his change, a dollar seventy-one, and puts it in his palm, and closes his fingers over it with both her hands.",
    (SL, 20): "[shot:closeup sam]She does not cry at the counter. The store's empty, but the camera in the corner is on, and Sam Miller has spent five days learning to live like every camera is always recording.",
    (SL, 21): "Thank you for choosing Kwik Stop, sir. Have a. Have a great day.",
    (SL, 23): "[shot:insert door]He turns and walks to the door, pushes it open, and stops halfway out to say over his shoulder, in his normal voice:",
    (SL, 25): "Yeah. Yeah, Ben. I'm good.",
    (SL, 29): "[shot:establish]Sam stands behind the counter for a minute. Two. Then she goes in the back, to the tiny employee bathroom, turns the tap on so nobody can hear, leans her forehead against the cold sink, and cries —",
    (SL, 30): "quietly, with the efficient relief of somebody who's been carrying five days of grief and has just been told she can start setting it down.",
    (SL, 31): "Two minutes. Then she washes her face, fixes her ponytail, and goes back out and finishes her shift, because the slushie machine doesn't care.",

    # ── Saturday, Graciela on the phone ────────────────────────────────────
    (SF, 16): "He asked about you again this morning. Twice. He asked when he can see you. The doctor says Monday, maybe Tuesday. Diego says Monday. The doctor says we will see how Diego feels.",
    (SF, 17): "[shot:closeup person]He asked about your father, mija. Whether your father knew where he was, all those days. I did not answer him. He cried. He cried because he had been afraid your father would — I will not say it.",
    (SF, 22): "Graciela — tell him I love him. Tell him he's an idiot for carrying me, he's such an idiot. Tell him I've been carrying him too. Tell him — tell him Monday. Tell him Monday.",
    (SF, 31): "[shot:establish]Sam sits in the car another five minutes.",
    (SF, 32): "Then she goes back in, finishes her break, and works her shift.",
    (SF, 33): "And the shift is easy. It's just a shift. She'd forgotten a shift could be just a shift.",

    # ── Tuesday, the safehouse ─────────────────────────────────────────────
    (S9, 18): "Hi. Hi, Diego. Hi.",
    (S9, 24): "[shot:closeup person]It's okay. I dreamed about your hair too. It was long. You looked like you were in a band. Like, Jesse's band. No offense to Jesse.",
    (S9, 27): "Yeah?",
    (S9, 29): "[shot:closeup person]Five days, Diego. We got you out Friday morning. It's Tuesday.",
    (S9, 32): "I know. It felt like a year out here, too.",
    (S9, 35): "Diego. That was Friday morning. About an hour before they got you out. I was at the Kwik Stop, on my break, in the bathroom, with my hand on my own forehead because I had the worst headache of my life.",
    (S9, 36): "And I was thinking about you. I was thinking, I hope he can feel this. Which is a crazy thing to think. I don't know how to talk about this stuff yet. But I felt it go somewhere.",
    (S9, 41): "Okay. This is going to sound insane. There's a man named Frasier Temple. He has these things called imps, and he sent one to you. Maya's going to explain it — she's way better at it, she'll probably bring diagrams. There's a network. We're inside it. We're okay. You're okay. You're going to be okay.",
    (S9, 43): "You will. Soon. Not today. Today's just me.",
    (S9, 47): "Yes. Obviously. Yes.",

    # ── the courthouse: Sunday night came first ────────────────────────────
    (CH, 43): "He left right after dinner last night — the chicken, the best one she ever made — and slept at the station. Her mother told her. He looks like he slept fine.",
}

CHAR = {}
OPTS = {}
RETIRE = {}
