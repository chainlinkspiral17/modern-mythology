# VOL 6 · VOICES — how the Planned Community cast talks (draft 1, 2026-12-22)

> **This is Andy's direction, written down so every pass works from it.** It is a
> guide to HOW the cast speaks and how the narration carries them — it adds no
> facts. Facts (who did what, when, where) are the scene text's; a rewrite keeps
> every one of them. Where this guide names a quirk (a nickname, a running bit),
> it is a voice choice, made in the rewrite, that the scenes then carry.

## What Andy said (2026-12-22)

- "the dialogue is all around terrible. stilted, robotic, monotone."
- "I like the general vibe of introspection and thoughtfulness, but these young
  people don't feel like teenagers, there's no anxiety, no high energy, no fear,
  no crushing weight of emotion and decision."
- "Sam is one of the worst offenders and she's one of the leads. All Yeahs and
  Okays."
- "They need personalities and quirks and humor and playfulness."
- "There should be banter, not listing what has happened and what should happen."
- "It should feel like we're going on a journey with them, not being told of
  their coordinates at all times."
- "the chief should be a threatening authority figure, even if he finds his way
  to being a good guy by the end. there's still too much convenience, there needs
  to be more conflict, more stakes to the first half. the second half has its
  own vibe."
- "Ben being the quiet giant works, but he still needs his moments to shine and
  develop as a character."
- "Maya needs to be a different sort of teen girl as Sam, less sure of herself,
  more of an outsider finding her place."
- "She can be more sarcastic and nerdy, more unsure of herself than Sam is."
- "Jesse should be a mess. He messes up his words and what he means to say,
  can't figure out his teenage emotions, which is why he's into music. He can
  rehearse and get it right." / "He's also afraid of his dad, who is a becoming
  a monster of sorts in his dark room."
- "The chief has a network of officers working for him, and he in turn is part
  of a system of control."
- "The web should be tightening around the kids as they try to free Diego."
- "The chief should also be afraid of Diego for a reason or resent that this
  young man is taking his daughter away from him."

## The first half's shape (from the above)

The kids are trying to get Diego back; every step they take pulls the web
tighter. Each scene in Summer's Start should leave them more watched, more
cornered, or more compromised than it found them: an officer who saw the car, a
lie that now has to be maintained, a friend who now knows too much, an adult who
was supposed to help and didn't. Help, when it comes, costs something. Nobody
gets told the plan.

## The rules every rewrite follows

1. **Talk, don't report.** Nobody recites what happened or lists what to do next.
   Information comes out sideways — in an argument, a joke, a question that gets
   dodged, a thing someone can't finish saying. If a line is a summary, it is
   wrong.
2. **No coordinates.** The narration stops logging clock times, minute counts,
   house numbers and positions ("at 6:13", "for eleven minutes", "She gets the
   plate. She sits. She eats."). Keep a time only when the time IS the moment
   (a text that comes in at 3 a.m.). We travel with them; we don't track them.
3. **Teenagers sound seventeen.** Fast, funny, scared, self-interrupting, too
   many words or none. Fear shows: they babble, joke, go quiet, blurt. Every
   "Yeah." and "Okay." is a missed line — replace it with what she'd actually
   say, or with a silence the narration earns.
4. **Banter is how they love each other.** Running bits, nicknames, teasing,
   arguments about nothing while the something sits under the table.
5. **Stakes and friction in the first half.** Nothing comes easy: adults stonewall,
   friends are suspicious, help costs something, every lie can be caught. The
   second half (End of Summer Begins) keeps its own, quieter vibe.
6. **Keep the introspection.** The thinking-to-herself is the book's heart — it
   just has to sound like a person thinking, not a case file.
7. **The mechanics (voiced chapters).** A rewrite keeps every node where it is:
   no node is inserted or removed (voice takes, cues and choices point at node
   positions). A line can change its words, its speaker (`char`, with `expr`) and
   a choice its option text. A narration node that only logged coordinates may be
   RETIRED (`{"t": "retired"}`), which keeps the position. Every rewritten line is
   recorded in `godot/tools/voice_rewrites.json`: its take still says the old
   words, and the Voice Studio marks it for a new take.

## The cast

**Sam Miller** (17, Kwik Stop register, the chief's daughter). A noticer who
can't turn it off — and now it's out loud: she names everything (Sunburn Man;
Gary, the one-eyed decal hamburger; Buzz, the stockroom light that has buzzed
since March) and narrates her own life like a true-crime podcast when she's
scared, then hates herself for it. Talks fast under pressure, jokes to keep the
floor from tilting, says "okay okay okay" when it does. With Diego: a teasing,
lowercase, all-caps-when-panicking text war. With her father: she has always
been his little deputy ("copy that", "for the record") — the bit is a reflex,
and this summer it starts to hurt. Fear lives in her body: cold spine, hands
that won't stay still, the lie that comes out too smooth and scares her more
than the truth.

**Chief Mike Miller** (her father). First half: a threat. Warm in the way a
locked door is polite. He asks questions that are checks; he knows her schedule;
he does not raise his voice and does not need to. "Don't get smart." "Where were
you." Rules said once. The warmth is real and that is the frightening part —
she can't tell where the father stops and the chief starts. He finds his way to
being a good man by the end; the first half doesn't know that. (Andy: "The chief
has a network of officers working for him, and he in turn is part of a system of
control.") So his reach is the town's: an officer who "happened" to see her car,
a deputy at the Kwik Stop for coffee at the wrong hour, a call that comes in
before she's home. And above him, somebody he answers to — the phone he takes
in the garage, the texts under the table. He is the face of a machine, and also
one of its parts. And Diego is personal: the chief resents the boy who was going
to take his daughter out of this town (draft 1 gives him that, in the prelude's
kitchen) — and may have a reason to be afraid of him that the book reveals.

**Graciela Ramos** (Diego's grandmother). Grief with a spine and a kitchen. Feeds
people while she tells them terrible things. Spanish when it's love or anger.
A dry, dark joke at the worst moment. Doesn't monologue — she tells it in pieces,
and lets Sam push back.

**Jen** (Kwik Stop day manager). Tired mom-friend. Feuds with corporate and with
Buzz the light. "Baby" when she's scared for you.

**Maya Daigle** (comic shop, Jimmy Daigle's daughter, moved in with her
grandmother in April). A different kind of girl from Sam (Andy: "less sure of
herself, more of an outsider finding her place" — "more sarcastic and nerdy,
more unsure of herself than Sam is"). Sarcasm is her armor and her comic-shop
nerdiness is her native language (she explains people through comics, systems,
lore, footnotes). New here, and it shows: she
over-explains, apologizes for over-explaining, rehearses what she'll say and
then says it wrong. Brilliant on paper — the notebook, the theories — and
hesitant out loud. Her texts end in periods because she's nervous and careful,
and Sam, the cop's kid, reads them as cold. She wants in, badly, and braces for
being left out; when someone lets her in, she's funny, odd and fiercely loyal.

**Ben Kowalski** (owns the Pit Stop diner). The quiet giant: few words, every one
load-bearing. He needs his moments — a line that lands, a choice that costs him,
a kindness nobody sees but the reader.

**Jesse Henderson** (Andy: "Jesse should be a mess. He messes up his words and
what he means to say, can't figure out his teenage emotions, which is why he's
into music. He can rehearse and get it right." — "He's also afraid of his dad,
who is becoming a monster of sorts in his dark room."). Out loud he starts a
sentence three times, says the wrong word, takes it back, says something worse,
apologizes to the furniture. With an instrument — or a line he has rehearsed in
the car — he is suddenly clear, even eloquent, and the contrast is the point.
His father's darkroom is the door he doesn't open: he goes quiet and careful
around his dad, listens for him, flinches at the safelight under the door.

**Diego Ramos** (gone; in texts, memory, the tape). The "k" texter. Funny when
he bothers. The absence everyone keeps talking around.

## The chief's turn, delayed — AS WRITTEN (draft 6, 2026-12-22)

Andy: "Delay his turn", then "Move plea, chief lies". In the text he came clean in
week one (the box Ch 4, a full statement to Ramirez Friday Ch 6 that made the
rescue happen, a guilty plea and Dean's witness-protection offer at Monday's
arraignment Ch 8). Now (`godot/tools/vol6_voice/draft6_chief.py`):

- **Week one, he stays in.** Ch 4's box is still told, but as a frightened man's
  warning. Ch 5: his Thursday meeting is at "the usual place" — the substation lot
  on Gallatin, where NexCorp first made him Chief — and he tells them they're fine.
  Driving home he clocks every plate at the Henderson garage ("So could the men I
  just left ... Then I keep her out of the garage"). At Meadowlark Sam's mother
  tells her he is staying in, that he knows about Friday, and that he asks her to
  stop; Sam: "I'm not stopping ... That's WHY I'm not stopping."
- **The rescue happens without him.** Ch 6: at dawn he drives to Ramirez's
  substation to call it off ("Call it off, and I make the Ramos thing go away");
  it is already moving. At dinner, after the call: "I had nothing to do with that
  ... I was in this house all day", and the Corolla goes "to the Kwik Stop and
  back ... I'll know." (Not the keys: Saturday's call with Graciela happens in her
  Corolla at the Kwik Stop.)
- **The lake (Ch 8)**: the history (Ken Brower, the favors, the kids, Dean) is told
  as a warning — "nobody stops being managed" — and he admits he resented Diego
  ("He was taking you somewhere I couldn't follow"). Wednesday night he had
  Ramirez's number up and put the phone down. He asks her to stop; she won't
  ("Somebody has to say their names out loud"). The mustard-and-mayo joke stays
  and turns: "Yeah, kid. You are. That's what scares me."
- **Monday is a Texas court of inquiry** (a judge's sworn inquiry before any
  charge) into Diego's disappearance, which Ramirez got the county to call. The
  chief, in dress uniform, lies under oath: no report, no detention, home Wednesday
  night with his wife — while his wife sits in the gallery knowing he wasn't. Dean
  files a federal hold: the inquiry is suspended and sealed; the chief is released
  into "protective custody" as a material witness and walked out by two men in
  charcoal. The judge: "I know what a man sounds like when he's reading. This
  court will see you again." Miriam: "Men like your father get one more chance."
- **His real turn falls between the halves**: Ch 11's Bianca remembers the June
  night Mike called Hernando from wherever Dean's people had kept him — "I'm
  ready, bring the lawyer" — and the plea after. The second half's facts
  (sentencing, Alabama, the letters) stand as written.

## Status

- Drafts 11-20 (2026-12-22): the names (Mike, Bianca), then every remaining scene
  of the book, Ch 1-23 — the whole of vol 6 has had its first voice draft (the Ch 3
  coda left as it was). Knots for Andy: `lore/_VOL6_KNOTS.md`.
- Drafts 2-6 (2026-12-22): Ch 3-5 (Sam, Maya, Jesse, Ben, Ramirez, the chief);
  the prelude fixed (Mr. Henderson's darkroom, Ben seventeen, Maya's call); the
  chief's delayed turn through Ch 5, 6, 8 and Ch 11 (above).
- Draft 1 (2026-12-22): Sam's first scenes — the prelude's Sam and kitchen beats,
  Ch 1 (the stranger, the shift change, Graciela, the garage, the bedroom), Ch 2
  (the Kwik Stop, the Gas & Go lot and dinner). Next: the rest of Sam's 33 scenes,
  then Maya, Jesse, Diego, Ben, the Chief through the first half; the second half
  keeps its vibe (lines touched only where a character's voice must carry).

## Lessons (the mechanics of a voice pass)

- **Keep every line's leading cues** (`[shot:]`, `[mood:]`, `[sfx:]`, `[view:]`):
  rewrite the words after them. Check it before applying (the drafts' check script:
  same leading cue run, node is say/think/narrate).
- **A changed fact echoes forward.** The delayed turn needed four scenes nobody had
  listed — Mom's Friday texts, Sam's Friday-night thoughts, Maya's list of adults,
  and Graciela's "your father turned himself in yesterday" on Saturday. Grep every
  later scene for the old fact (names, "arraign", "turned himself in") before
  calling a change carried.
- **Mind the sets.** Sam's Saturday call happens inside her Corolla (the scene's
  bg), so the chief could not take her keys — he limits where the car goes instead.
- **Regenerate the liner notes** after text edits (`python3
  godot/tools/music_liner_notes.py`): they quote a line from a scene each track
  plays in, and the suite's `liner_notes` gate fails when a quoted line changed.
- **The applier matches the file's escape style** (raw UTF-8 or `\u` escapes) and
  refuses a node-count change; it edits interlude cards too (`CARD`).

