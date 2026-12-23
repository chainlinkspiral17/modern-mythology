# Staging brief: speech to the speakers (Modern Mythology vols 8–9)

You are staging the dialogue of Andy Link's novel manuscript for its visual
novel. The worksheet you are given is the manuscript text, chapter by chapter,
in reading order. Every paragraph that contains a curly quote “ is tagged
`[P<ch>-<n>]`. Untagged paragraphs are context only.

Andy's rule (verbatim): **"if a speaker is speaking, give it over to a
character, take out the he saids and such."**

## For each tagged paragraph, decide what it becomes

Output a list of segments, in reading order. Each segment is one of:

- `["say", "<Name>", "<the spoken words>", "<expr>"]`: words a character
  speaks aloud. Put in the words inside the quotes, without the quote marks.
  When a quote ends with a comma only because a speech tag followed it
  ("“It’s not much,” Doll said."), end it with a full stop: `It’s not much.`
  Keep ? ! — and … as written. Keep inner ‘single quotes’, *italics* (as
  `*…*`) and the author's spelling exactly.
- `["narrate", "<text>"]`: narration that is more than a speech tag. This
  covers action beats ("He rubbed his face."), descriptions, and what someone
  does while speaking. Keep the author's words. When removing the tag leaves a
  fragment, make the smallest change that makes it a sentence. For example,
  "“She was an awful woman,” said the harbormaster, and laughed, a sound
  nobody…" becomes say(The Harbormaster) "She was an awful woman." plus
  narrate "He laughed, a sound nobody…". Here "and laughed" became "He
  laughed". Change nothing else.

**Take out the speech tags:** "he said", "said Doll", "she asked her that
night", "Aria said again, more quietly", "he said gently", "said the boy,
delighted". The tag's manner word (delighted, gently, quietly, finally) goes
into `expr` when one fits; otherwise it is simply dropped. Only the tag goes:
"in bed, with the rain on the roof" is scene-setting, so keep it as narration
when it is more than the tag's manner.

`expr` is one of: neutral, serious, happy, sad, warm, cold, surprised,
worried, tired, angry, hurt, thinking, softening. Use neutral when the text
gives no colour.

Use `"prose"` (the string, not a list) to keep a paragraph exactly as written
when:
- the quote is not someone speaking in the scene: a sign, a title, a song
  title, a word held up for inspection, a scare quote, a quoted phrase in
  passing (“the worry”);
- it is speech reported inside a longer narrative sentence that would not
  survive being cut, such as habitual or remembered speech ("…said what he
  said every morning, which was “Tide’s coming in,” and held out his cup");
- you cannot tell from the text who is speaking. Never guess a speaker. When
  the scene makes it clear (a two-person back-and-forth, the line after a
  beat naming the speaker, "she said" with one woman present), it is clear.

## Names

Use the name the chapter's own narration uses for the person ("Doll",
"Dickens", "Pearl", "Miriam"). For a person the text never names, use the
words it calls them by, capitalized ("The Harbormaster", "The Sculptor", "Her
Father", "His Grandmother", "The Man"). Keep one nameplate per person across
your whole worksheet; never invent a name. The names already in use for your
chapters are in the `.names.txt` file beside your worksheet: reuse them when
they fit. A first-person narrator who speaks ("I said") gets their name if the
text gives it; otherwise use "prose" for that paragraph.

## Output

Write one JSON object to the output path you are given, with an entry for
EVERY tagged id:

```json
{"P1-2": [["say", "Doll", "It’s not much.", "neutral"]],
 "P1-8": [["say", "Dickens", "That’s awful.", "happy"]],
 "P1-9": [["say", "The Harbormaster", "She was an awful woman.", "neutral"],
          ["narrate", "He laughed, a sound nobody in the Missing Link had ever heard him make, and then he picked up his cap and put it on his head and left without finishing his coffee, and Doll stood holding the pot and felt the hair go up along her arms."]],
 "P1-5": "prose"}
```

Write it with a short Python script (`json.dump(…, ensure_ascii=False)`), so
the curly quotes and accents survive. Work chapter by chapter and save as you
go: write the file after each chapter, merging what you have.

Check before you finish:
1. Every id in the worksheet has an entry.
2. Every word of each paragraph is in its segments, except the removed tags
   and the quote marks. Do not drop sentences.
3. No segment adds words beyond the smallest fix for a fragment.

Don't edit any repo file, don't run git and don't ask questions. Reply in
under 120 words: the counts (say / narrate / prose), the names you used, and
anything you were unsure of.
