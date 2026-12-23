#!/usr/bin/env python3
"""manuscript_vn.py — a volume manuscript as visual-novel scenes, draft 1 (2026-12-23).

The user: "look at the latest rough drafts of scumm and por puesto on the
drive and begin building out the basic text version of their visual novels
leaving room for all the features and improvements we currently have."

Reads the Markdown manuscripts manuscript_ingest.py keeps under
lore/manuscripts/<volume>/ (in the order the volume's vn.json lists them) and
writes one scene JSON per section into godot/resources/scenes/vol<N>/, plus
the volume's list in index.json. CANON = THE TEXT, so the words are kept,
every one (`--check` proves it, word for word, against the manuscript):

  * the structure — "# Part", "## Chapter", "### Section" and "* * *" — is the
    scene layout: a scene per section, a part card and a chapter card where
    they begin, a `jump` to the next scene, the book's reading order in the
    index;
  * prose becomes `narrate` pages at sentence boundaries (page_split.py's
    rule: a page packs to ~230 visible characters, so the box never shrinks
    the type), italics as [i]…[/i], bold as [b]…[/b]; a lineated block (a
    lyric, a list, a set list) keeps its line breaks;
  * a line of dialogue becomes a `say` only when the manuscript names who
    says it — "“It’s not much,” Doll said." is Doll saying "It’s not much."
    (the bare tag is the nameplate now). Where the speaker has to be worked
    out ("he said" with one man in the exchange; an untagged line in a
    two-person back-and-forth) the node carries "speaker_guess" so the next
    pass can check it. A paragraph that mixes speech and narration ("“That’s
    awful,” said the boy, delighted.") stays prose, quotes and all: nothing
    of the writing is lost, and staging it is draft 2's job.

The staging pass (draft 2) files its calls beside the manuscript, not in the
scenes: staging/ch<N>.json maps a paragraph (stage_key: the paragraph before
it and its own first words) to the nodes it becomes — Andy, 2026-12-23: "if a
speaker is speaking, give it over to a character, take out the he saids and
such" — so a revised manuscript can be ingested and converted again without
losing them (a call that no longer matches a paragraph is named).

The places pass (draft 3) files where each passage happens the same way:
places.json beside the manuscript names the places (the manuscript's own
words for each, which a picture is painted from) and, per chapter, the
paragraph (its stage_key) where the reader arrives in one, at an hour of the
day. The converter puts the place's picture there — a `bg` node, or the
scene's opening picture when nothing has been said in it yet; a chapter's
opening before its first named place shows that first place. One picture per
place, painted at the hour the text most often visits it; another hour gets
its own picture once the text goes there VARIANT_MIN times
(assets/backgrounds/vol<N>_<place>[_<hour>].jpg). manuscript_pictures.py
lists them as roster entries for the user to generate.

What drafts 1-3 leave room for, and do not do: 3D views (a chapter with no
named place keeps one placeholder `bg`, named in vn.json or after the
chapter), [mood:] / [shot:] / [air:] / [sfx:] cues, music (the
MusicDirector's direction.json), portraits and expressions, voices (no line
has a take: the Voice Studio's 1c lists them all as NEVER VOICED), choices.

    python3 godot/tools/manuscript_vn.py lore/manuscripts/vol8_scumm            # write
    python3 godot/tools/manuscript_vn.py lore/manuscripts/vol8_scumm --dry-run  # report only
    python3 godot/tools/manuscript_vn.py lore/manuscripts/vol8_scumm --check    # coverage only

It never overwrites a scene someone has worked on since it was written: each
file's hash is kept in godot/tools/manuscript_vn_state.json, and a scene whose
file no longer matches its hash is left alone and named (`--force` to replace
it anyway). Once a volume's scenes have absorbed later drafts, edit them; do
not re-run this over them.
"""
import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
GODOT = TOOLS.parent
ROOT = GODOT.parent
SCENES = GODOT / "resources" / "scenes"
STATE = TOOLS / "manuscript_vn_state.json"

sys.path.insert(0, str(TOOLS / "audit"))
import page_split as PS  # noqa: E402  (the house page rule)

TARGET = PS.TARGET
LIMIT = PS.LIMIT
MAX_TEXT_NODES = 150          # a longer section is split into _b, _c … at a paragraph
STANZA_LINES = 6              # a lineated page holds at most this many lines
BREAK_SCENE_AT = 40           # a "* * *" after this many text nodes starts a new scene

VERBS = (r"said|says|asked|asks|whispered|whispers|shouted|shouts|called|calls|answered|answers|"
         r"replied|replies|murmured|murmurs|yelled|yells|cried|cries|repeated|repeats|added|adds|"
         r"snapped|snaps|sang|sings|breathed|demanded|demands|insisted|insists|offered|offers|"
         r"told|tells|wrote|writes|read|reads|prayed|prays|announced|announces|went on|goes on")
OBJ = r"(?:her|him|them|me|us|you)"
PRON = {"he": "m", "she": "f", "they": "n"}
# A descriptor the text uses as a speaker's name ("said the sculptor", "said
# her father") becomes that nameplate, title-cased, as the scene names them;
# the voice map's scene_aliases can point one at a cast voice later. These
# few name nobody in particular, so their lines stay prose.
VAGUE = {"the voice", "the other", "the other one", "the first", "the second", "the third",
         "the white", "the black skull", "the apprentices always", "the others", "the rest"}
TAIL_WORDS = {"always", "finally", "again", "too", "then", "now", "still", "once", "aloud", "back"}
MALE = {"man", "boy", "father", "son", "brother", "husband", "grandfather", "king", "foreman", "priest",
        "uncle", "grandson", "nephew", "professor", "kid"}
FEMALE = {"woman", "girl", "mother", "daughter", "sister", "wife", "grandmother", "queen", "aunt",
          "granddaughter", "niece", "widow", "nurse", "eldest", "nun"}

QUOTE = re.compile(r"“([^“”]*)”")
ITAL = re.compile(r"(?<![\\*])\*(?!\*)(.+?)(?<![\\*])\*(?!\*)", re.S)
BOLD = re.compile(r"\*\*(.+?)\*\*", re.S)


# ── reading the manuscript ───────────────────────────────────────────────────

def blocks_of(md_text):
    """[(kind, text)]: kind is part / chapter / section / break / bold / list /
    lines / para."""
    md_text = re.sub(r"<!--.*?-->", "", md_text, flags=re.S)
    out = []
    for chunk in re.split(r"\n\s*\n", md_text):
        chunk = chunk.strip("\n")
        if not chunk.strip():
            continue
        first = chunk.split("\n", 1)[0]
        if first.startswith("### "):
            out.append(("section", first[4:].strip()))
        elif first.startswith("## "):
            out.append(("chapter", first[3:].strip()))
        elif first.startswith("# "):
            out.append(("part", first[2:].strip()))
        elif chunk.strip() == "* * *":
            out.append(("break", ""))
        elif re.fullmatch(r"\*\*.+\*\*", chunk.strip(), re.S):
            out.append(("bold", chunk.strip()[2:-2]))
        elif all(re.match(r"(- |\d+\. )", ln) for ln in chunk.split("\n") if ln.strip()) \
                and "\n" in chunk.strip():
            out.append(("list", chunk.strip()))
        elif "  \n" in chunk:
            out.append(("lines", chunk.strip()))
        else:
            out.append(("para", " ".join(chunk.split("\n")).strip()))
    return out


def markup(md):
    """Manuscript Markdown → the dialogue box's BBCode."""
    s = BOLD.sub(lambda m: "[b]" + m.group(1) + "[/b]", md)
    s = ITAL.sub(lambda m: "[i]" + m.group(1) + "[/i]", s)
    return s.replace("\\*", "*").replace("  \n", "\n")


def plain(s):
    return re.sub(r"\[/?[a-z]+\]", "", s)


def slug(s, n=5):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    words = [w for w in re.findall(r"[a-z0-9]+", s.lower())]
    while words and words[0] in ("the", "a", "an") and len(words) > 1:
        words = words[1:]
    return "_".join(words[:n]) or "x"


# ── pages ────────────────────────────────────────────────────────────────────

def _balance(pages):
    """An [i] or [b] span cut by a page turn is closed on its page and opened
    again on the next, so no page carries a dangling tag."""
    out, carry = [], []
    for p in pages:
        p = "".join("[" + t + "]" for t in carry) + p
        open_ = []
        for m in re.finditer(r"\[(/?)([ib])\]", p):
            if m.group(1):
                if open_ and open_[-1] == m.group(2):
                    open_.pop()
            else:
                open_.append(m.group(2))
        carry = list(open_)
        p += "".join("[/" + t + "]" for t in reversed(open_))
        # an empty pair left at a page edge
        p = re.sub(r"\[([ib])\]\s*\[/\1\]", "", p).strip()
        out.append(p)
    return [p for p in out if plain(p).strip()]


# a stop after these is not a sentence end ("Mrs. Kettering", "Dra. Benavides")
ABBREV = re.compile(r"\b(Mr|Mrs|Ms|Dr|Dra|Sr|Sra|Srta|St|Sta|Jr|Prof|Fr|Gen|Lt|Sgt|Capt|Col|Mt|No|vs|etc|Av|Ave)\. ")


def prose_pages(text):
    """page_split's rule, measured on the visible text."""
    if len(plain(text)) <= LIMIT:
        return [text]
    units = PS.units_of(ABBREV.sub(lambda m: m.group(1) + ".\ue000", text))
    units = [u.replace(".\ue000", ". ") if u else u for u in units]
    pages, cur = [], ""
    for u in units:
        if u is None:
            if cur:
                pages.append(cur)
            cur = ""
            continue
        if cur and len(plain(cur)) + 1 + len(plain(u)) > TARGET:
            pages.append(cur)
            cur = u
        else:
            cur = (cur + " " + u) if cur else u
    if cur:
        pages.append(cur)
    return _balance(pages)


def line_pages(text):
    """A lineated block: whole lines, at most STANZA_LINES and ~LIMIT a page."""
    lines = text.split("\n")
    pages, cur = [], []
    for ln in lines:
        if cur and (len(cur) >= STANZA_LINES or len(plain("\n".join(cur + [ln]))) > LIMIT):
            pages.append("\n".join(cur))
            cur = []
        cur.append(ln)
    if cur:
        pages.append("\n".join(cur))
    return _balance(pages)


# ── where it happens (draft 3) ───────────────────────────────────────────────

VARIANT_MIN = 2      # another hour of a place gets its own picture once the text goes there this often


def load_places(folder):
    try:
        return json.loads((Path(folder) / "places.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def place_pictures(places):
    """{place: {"base": hour, "variants": [hours], "count": n}} — one picture
    per place, painted at the hour the text most often visits it ("" when it
    never says); another hour gets its own once it is visited VARIANT_MIN
    times."""
    from collections import Counter
    counts = {}
    for ch in sorted(places.get("chapters", {}), key=int):
        for v in places["chapters"][ch].values():
            counts.setdefault(v["place"], Counter())[v.get("time", "")] += 1
    out = {}
    for slug, c in counts.items():
        timed = Counter({t: n for t, n in c.items() if t})
        base = timed.most_common(1)[0][0] if timed else ""
        out[slug] = {"base": base, "count": sum(c.values()),
                     "variants": sorted(t for t, n in timed.items() if t != base and n >= VARIANT_MIN)}
    return out


def place_src(prefix, slug, hour, pics):
    if hour and hour in pics.get(slug, {}).get("variants", ()):
        return f"assets/backgrounds/{prefix}_{slug}_{hour}.jpg"
    return f"assets/backgrounds/{prefix}_{slug}.jpg"


# ── errata (2026-12-23) ──────────────────────────────────────────────────────

class Errata:
    """Andy: "fix contradictions." errata.json beside the manuscript holds the
    smallest edits that make the text agree with itself ({file, old, new,
    why}); they are applied here, paragraph by paragraph, as the text is read,
    so a re-ingest from the Drive keeps them. The staging and place files stay
    keyed on the paragraph as ingested (the key is taken before the fix), and a
    staged line takes the same fix. An edit whose `old` is gone is reported
    (Andy carried it into the draft, or the passage changed)."""

    def __init__(self, folder):
        try:
            data = json.loads((Path(folder) / "errata.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            data = {}
        self.edits = [e for e in data.get("edits", []) if e.get("old") and "new" in e]
        self.applied = set()

    def fix(self, text, fname):
        for i, e in enumerate(self.edits):
            if e.get("file") == fname and e["old"] in text:
                text = text.replace(e["old"], e["new"], 1)
                self.applied.add(i)
        return text

    def fix_line(self, text):
        """A staged line (part of a paragraph): the same edits, wherever they fall."""
        for e in self.edits:
            if e["old"] in text:
                text = text.replace(e["old"], e["new"], 1)
            # a staged line without its speech tag needs the edit in that form
            for old, new in e.get("staged", []):
                if old in text:
                    text = text.replace(old, new, 1)
        return text

    def missing(self):
        return [e for i, e in enumerate(self.edits) if i not in self.applied]


# ── who is speaking ──────────────────────────────────────────────────────────

def fingerprint(md_para):
    """A paragraph's first 60 visible characters, quotes and markup aside."""
    t = plain(markup(md_para)).replace("“", "").replace("”", "")
    return re.sub(r"\s+", " ", t).strip()[:60]


def stage_key(chapter, prev_md, md_para):
    """Where a staging call is filed: the chapter, the first 40 characters of
    the paragraph before (a "“Yes.”" is many lines), the paragraph's own 60.
    staging/ch<N>.json keys drop the chapter (the file is the chapter)."""
    return f"{chapter}|{fingerprint(prev_md or '')[:40]}|{fingerprint(md_para)}"


class Cast:
    def __init__(self, cfg):
        self.names = cfg.get("names", {})                  # spelling in the tag → display name
        self.gender = cfg.get("gender", {})                # display name → m / f / n
        self.chapter_alias = cfg.get("descriptors", {})    # "12": {"the boy": "Dickens"}
        self.narrators = cfg.get("narrators", {})          # "12": "Hedda" — whose "I said"
        # the staging pass's calls, kept beside the manuscript so they outlive a
        # re-ingest (staging/ch<N>.json): a paragraph's key → its nodes
        self.staging = {}
        self.used = set()
        for f in sorted((cfg.get("_folder") or Path(".")).glob("staging/ch*.json")):
            try:
                ch = int(re.sub(r"\D", "", f.stem))
                for k, segs in json.loads(f.read_text(encoding="utf-8")).items():
                    if not k.startswith("_"):
                        self.staging[f"{ch}|{k}"] = segs
            except (ValueError, OSError):
                continue
        self.known = set(self.gender) | set(self.names.values())

    def staged(self, chapter, prev_md, md_para):
        k = stage_key(chapter, prev_md, md_para)
        segs = self.staging.get(k)
        if segs is not None:
            self.used.add(k)
        return segs

    def display(self, raw, chapter):
        al = self.chapter_alias.get(str(chapter), {})
        low = raw.lower()
        if low in al:
            return al[low]
        if raw in al:
            return al[raw]
        if raw in self.names:
            return self.names[raw]
        if low.startswith(("the ", "his ", "her ", "their ")):
            last = low.split()[-1]
            if low in VAGUE or last.endswith("ly") or last in TAIL_WORDS:
                return None
            d = " ".join(w.capitalize() for w in raw.split())
            if d not in self.gender:
                self.gender[d] = "m" if last in MALE else "f" if last in FEMALE else None
            return d
        if raw.split()[0] in ("And", "But", "So", "Then"):
            return None
        return raw

    def mentioned(self, text):
        """Display names a passage mentions, in order."""
        found = []
        t = plain(text)
        for name in sorted(self.known | set(self.names), key=len, reverse=True):
            if re.search(r"(?<![\w’])" + re.escape(name) + r"(?![\w’])", t):
                d = self.names.get(name, name)
                if d not in found:
                    found.append(d)
        return found


NAME = (r"(?:[A-Z][\w’.\-]*(?: (?:de |del |la |el )?[A-Z][\w’\-]*){0,2}"
        r"|the [A-Za-z][a-z]+(?: [A-Za-z][a-z]+)?|(?:his|her|their) [a-z]+|he|she|they|I|we)")
TAG_AFTER = re.compile(r"^(?P<who>" + NAME + r") (?P<v>" + VERBS + r")(?: " + OBJ + r")?$")
TAG_INV = re.compile(r"^(?P<v>" + VERBS + r") (?P<who>" + NAME + r")$")


def _is_tag(t):
    return bool(t) and "*" not in t and bool(TAG_AFTER.match(t) or TAG_INV.match(t))


def split_dialogue(md_para):
    """(quotes, tag, tail) when the paragraph is speech plus at most a bare
    speech tag — and, optionally, narration that follows it as sentences of
    its own ("“You’re the owner,” Gregor said. He hadn’t meant to."): the
    tail is kept as prose after the line. None when narration is woven into
    the speech itself. A quote that does not close (speech running on into
    the next paragraph) is not dialogue here."""
    txt = md_para.strip()
    if not txt.startswith("“") or txt.count("“") != txt.count("”"):
        return None
    quotes = [m.group(1) for m in QUOTE.finditer(txt)]
    rest_parts = QUOTE.split(txt)[0::2]          # text before, between and after the quotes
    between = [r.strip(" ,.;:—-") for r in rest_parts[1:-1]]
    after = rest_parts[-1].strip()
    tag, tail = None, ""
    mids = [b for b in between if b]
    if len(mids) > 1:
        return None
    if mids:
        if not _is_tag(mids[0]):
            return None
        tag = mids[0]
        if after:
            if not re.match(r"[A-Z(]", after):
                return None
            tail = after
    elif after:
        m = re.match(r"^([^.!?;:—]+?)[.!?]\s*(.*)$", after)
        head = after.strip(" ,.;:—-")
        if _is_tag(head):
            tag = head
        elif m and _is_tag(m.group(1).strip(" ,")) and (not m.group(2) or re.match(r"[A-Z(]", m.group(2))):
            tag, tail = m.group(1).strip(" ,"), m.group(2).strip()
        else:
            return None
    if tail and "“" in tail:
        return None
    return quotes, tag, tail


def say_text(quotes):
    """The spoken words: the quotes joined, the tag's comma made a stop."""
    parts = []
    for i, q in enumerate(quotes):
        q = q.strip()
        if q.endswith(",") and (i == len(quotes) - 1 or True):
            q = q[:-1].rstrip() + "."
        elif q.endswith(("—", "–")) and i < len(quotes) - 1:
            pass
        parts.append(q)
    return " ".join(parts)


class Speakers:
    """The current exchange: who has spoken, in order, since the last long
    stretch of prose."""

    def __init__(self, cast, chapter):
        self.cast = cast
        self.chapter = chapter
        self.exchange = []          # display names, most recent last
        self.recent = []            # names mentioned in the last few blocks

    def prose(self, text):
        names = self.cast.mentioned(text)
        self.recent = (self.recent + names)[-8:]
        if len(plain(text)) > 140:
            self.exchange = []

    def resolve(self, quotes, tag):
        """(display name or None, guess kind or None)."""
        if tag:
            m = TAG_AFTER.match(tag) or TAG_INV.match(tag)
            who = m.group("who")
            low = who.lower()
            if low in PRON:
                # only inside a two-person exchange of a man and a woman (or
                # one "they"): the classic case a reader resolves without
                # thinking. Narration's people are not counted — it calls
                # them by descriptors this table cannot see.
                g = PRON[low]
                pair = [n for n in self.exchange[-4:] if n != "?"]
                if "?" in self.exchange[-2:] or len(set(pair)) != 2:
                    return None, None
                fit = [n for n in set(pair) if self.cast.gender.get(n) == g]
                other = [n for n in set(pair) if n not in fit]
                if len(fit) == 1 and other and self.cast.gender.get(other[0]) not in (None, g):
                    return fit[0], "pronoun"
                return None, None
            if low in ("i", "we"):
                n = self.cast.narrators.get(str(self.chapter))
                return (n, None) if n and low == "i" else (None, None)
            d = self.cast.display(who, self.chapter)
            return d, None
        # untagged: the other half of a two-person back-and-forth
        ex = self.exchange
        if len(ex) >= 2 and "?" not in ex[-3:] and ex[-1] != ex[-2]:
            pair = set(ex[-4:])
            if len(pair) == 2 and "?" not in pair:
                return ex[-2], "turn"
        return None, None

    def spoke(self, who):
        self.exchange.append(who)
        self.recent = (self.recent + [who])[-8:]


# ── the volume ───────────────────────────────────────────────────────────────

ROMAN = re.compile(r"^(?:[^,]+, )?(Part [IVXLC]+:.*)$")


def parse_chapter_heading(h):
    m = re.match(r"^(?:Chapter )?(\d+)[.:]\s*(.+)$", h)
    if not m:
        return None, h
    return int(m.group(1)), m.group(2).strip()


def build_volume(cfg, folder):
    cfg = dict(cfg, _folder=folder)
    vol = int(cfg["vol"])
    prefix = f"vol{vol}"
    cast = Cast(cfg)
    skip = set(cfg.get("skip_lines", []))
    skip_parts = set(cfg.get("skip_parts", []))
    part_short = cfg.get("part_short", {})
    bgs = cfg.get("chapter_bg", {})
    places = load_places(folder)
    pics = place_pictures(places)
    errata = Errata(folder)
    arrivals = places.get("chapters", {})
    arrived = set()
    scenes = []                   # dicts
    cur = None
    state = {"part": None, "part_card_due": False, "chapter": None, "chapter_title": "",
             "chapter_card_due": False, "section": None, "section_n": 0,
             "place_src": None, "chapter_first_scene": 0}
    used_ids = set()
    words_in = []

    def new_scene(section_title=None, cont=False):
        nonlocal cur
        drop_trailing_break()
        ch = state["chapter"]
        if section_title and re.fullmatch(r"\d+\.?", section_title):
            base = f"{prefix}_ch{ch}_" + slug(state["chapter_title"], 4) + "_" + section_title.strip(".")
        else:
            base = f"{prefix}_ch{ch}_" + slug(section_title or state["chapter_title"])
        sid = base
        k = 1
        while sid in used_ids:
            k += 1
            sid = f"{base}_{chr(ord('a') + k - 1)}"
        used_ids.add(sid)
        title = state["chapter_title"]
        if section_title and not re.fullmatch(r"\d+\.?", section_title):
            title = f"{title} — {section_title}"
        bg = (state["place_src"] or bgs.get(str(ch))
              or f"assets/backgrounds/{prefix}_ch{ch}_{slug(state['chapter_title'], 4)}.jpg")
        nodes = [{"t": "bg", "src": bg}, {"t": "hide", "pos": "left"}, {"t": "hide", "pos": "center"},
                 {"t": "hide", "pos": "right"}]
        part_label = part_short.get(state["part"] or "", state["part"] or "")
        if state["part_card_due"]:
            nodes.append({"t": "interlude", "text": state["part"], "sub": cfg.get("title", ""),
                          "duration": 2400})
            state["part_card_due"] = False
        if state["chapter_card_due"]:
            sub = part_label
            if section_title:
                sub = f"{part_label} · {section_title}" if part_label else section_title
            nodes.append({"t": "interlude", "text": state["chapter_title"], "sub": sub,
                          "duration": 2200})
            state["chapter_card_due"] = False
        elif section_title:
            nodes.append({"t": "interlude", "text": section_title, "sub": state["chapter_title"],
                          "duration": 1600})
        cur = {"id": sid, "vol": vol, "chapter": ch, "type": "chapter", "title": title,
               "part": state["part"], "nodes": nodes, "_text": 0,
               "_speakers": Speakers(cast, ch), "_section": section_title}
        scenes.append(cur)

    def drop_trailing_break():
        # a "* * *" card right before a section card or a chapter's end is the
        # same pause twice
        if scenes and scenes[-1]["nodes"] and scenes[-1]["nodes"][-1].get("text") == "* * *":
            scenes[-1]["nodes"].pop()

    def ensure_scene():
        if cur is None or cur.get("_closed"):
            new_scene()

    def arrive(md_para):
        """The places pass: the reader arrives somewhere at this paragraph."""
        key = stage_key(state["chapter"], state.get("prev_md", ""), md_para).split("|", 1)[1]
        hit = arrivals.get(str(state["chapter"]), {}).get(key)
        if not hit:
            return
        arrived.add(f"{state['chapter']}|{key}")
        src = place_src(prefix, hit["place"], hit.get("time", ""), pics)
        if src == state["place_src"]:
            return
        first = state["place_src"] is None
        state["place_src"] = src
        if first:
            # the chapter's opening, before its first named place, is there too
            for sc in scenes[state["chapter_first_scene"]:]:
                if sc["nodes"] and sc["nodes"][0].get("t") == "bg":
                    sc["nodes"][0]["src"] = src
            return
        if cur is None or cur.get("_closed") or cur["_text"] >= MAX_TEXT_NODES:
            return               # the next scene opens on it
        if cur["_text"] == 0:
            cur["nodes"][0]["src"] = src
            return
        cur["nodes"].append({"t": "bg", "src": src})

    def add(node):
        ensure_scene()
        if cur["_text"] >= MAX_TEXT_NODES and node.get("t") in ("narrate", "say") and node.get("_para_start"):
            sec = cur["_section"]
            new_scene(sec, cont=True)
        node.pop("_para_start", None)
        cur["nodes"].append(node)
        if node["t"] in ("narrate", "say", "think"):
            cur["_text"] += 1

    for fname in cfg["files"]:
        md = (folder / fname).read_text(encoding="utf-8")
        for kind, orig in blocks_of(md):
            # `orig` keys the staging and place calls; `text` is what is shown
            text = errata.fix(orig, fname)
            if kind == "part":
                if text in skip_parts:
                    continue
                m = ROMAN.match(text)
                state["part"] = m.group(1) if m else text
                state["part_card_due"] = True
                cur = None
                continue
            if kind == "chapter":
                drop_trailing_break()
                n, title = parse_chapter_heading(text)
                state["chapter"] = n
                state["chapter_title"] = title
                state["chapter_card_due"] = True
                state["prev_md"] = ""
                state["place_src"] = None
                state["chapter_first_scene"] = len(scenes)
                cur = None
                words_in.append((n, title))
                continue
            if state["chapter"] is None:
                continue             # front matter before the first chapter
            if kind == "para" and plain(markup(orig)) in skip:
                continue
            if kind == "section":
                new_scene(text)
                words_in.append((state["chapter"], text))
                continue
            if kind == "break":
                # the author's "* * *": a new scene once this one is long
                # enough to stand alone, else a short card inside it
                if cur is not None and cur["_text"] >= BREAK_SCENE_AT:
                    new_scene(None)
                elif cur is not None and cur["_text"] > 0:
                    cur["nodes"].append({"t": "interlude", "text": "* * *", "sub": "", "duration": 900})
                continue
            if kind == "bold":
                words_in.append((state["chapter"], text))
                arrive(orig)
                for i, pg in enumerate(prose_pages("[b]" + markup(text) + "[/b]")):
                    add({"t": "narrate", "text": pg, "_para_start": i == 0})
                continue
            if kind in ("list", "lines"):
                words_in.append((state["chapter"], text))
                arrive(orig)
                for i, pg in enumerate(line_pages(markup(text))):
                    add({"t": "narrate", "text": pg, "_para_start": i == 0})
                ensure_scene()
                cur["_speakers"].prose(markup(text))
                continue
            # a paragraph
            words_in.append((state["chapter"], text))
            arrive(orig)
            ensure_scene()
            sp = cur["_speakers"]
            prev_md, state["prev_md"] = state.get("prev_md", ""), orig
            segs = cast.staged(state["chapter"], prev_md, orig)
            if isinstance(segs, list) and segs:
                # the staging pass's reading: speech to its speaker, the tags
                # gone, the narration around it kept (Andy, 2026-12-23)
                for seg in segs:
                    kind_s, body = seg[0], seg[-1] if seg[0] == "narrate" else seg[2]
                    body = errata.fix_line(body)
                    if kind_s == "say":
                        who_s = cast.names.get(seg[1], seg[1])      # one nameplate per person
                        expr = seg[3] if len(seg) > 3 and seg[3] else "neutral"
                        for i, pg in enumerate(prose_pages(markup(body))):
                            add({"t": "say", "char": who_s, "expr": expr, "text": pg, "_para_start": i == 0})
                        sp.spoke(who_s)
                    else:
                        for i, pg in enumerate(prose_pages(markup(body))):
                            add({"t": "narrate", "text": pg, "_para_start": i == 0})
                continue
            d = split_dialogue(text)
            who, guess = (None, None)
            if d is not None:
                quotes, tag, _tf = d
                who, guess = sp.resolve(quotes, tag)
            if d is not None and who:
                line = markup(say_text(d[0]))
                for i, pg in enumerate(prose_pages(line)):
                    node = {"t": "say", "char": who, "expr": "neutral", "text": pg, "_para_start": i == 0}
                    if guess:
                        node["speaker_guess"] = guess
                    add(node)
                sp.spoke(who)
                if d[2]:
                    for pg in prose_pages(markup(d[2])):
                        add({"t": "narrate", "text": pg})
                    sp.recent = (sp.recent + cast.mentioned(markup(d[2])))[-8:]
            else:
                for i, pg in enumerate(prose_pages(markup(text))):
                    add({"t": "narrate", "text": pg, "_para_start": i == 0})
                if d is not None:
                    sp.exchange.append("?")      # a line nobody was named for breaks the pairing
                else:
                    sp.prose(markup(text))
    # chain and tidy
    drop_trailing_break()
    for i, s in enumerate(scenes):
        if i + 1 < len(scenes):
            s["nodes"].append({"t": "jump", "scene": scenes[i + 1]["id"]})
        for k in [k for k in s if k.startswith("_")]:
            s.pop(k)
        if not s.get("part"):
            s.pop("part", None)
    stale = sorted(set(cast.staging) - cast.used)
    gone = errata.missing()
    if gone:
        print(f"   {len(gone)} erratum/errata found no text to fix (carried into the draft already, or the "
              "passage changed): " + "; ".join(f"ch {e.get('chapter')}: {e['old'][:40]}" for e in gone[:5]))
    lost = [f"{ch}|{k}" for ch, e in arrivals.items() for k in e if f"{ch}|{k}" not in arrived]
    if lost:
        print(f"   {len(lost)} place arrival(s) match no paragraph now (the manuscript changed?): "
              + "; ".join(lost[:5]))
    return scenes, words_in, stale


# ── checks ───────────────────────────────────────────────────────────────────

def _words(s):
    s = plain(markup(s)) if "*" in s else plain(s)
    s = s.replace("“", " ").replace("”", " ")
    return re.findall(r"[\w’'\-]+", s)


def coverage(scenes, words_in):
    """Every word of the manuscript's chapters, in order, against the scenes'
    words in order (cards included), chapter by chapter. Returns (manuscript
    words, missing, added) — the missing are the bare speech tags a `say`
    turned into its nameplate."""
    import difflib
    src_by, out_by = {}, {}
    for ch, w in words_in:
        src_by.setdefault(ch, []).extend(_words(w))
    for s in scenes:
        out = out_by.setdefault(s["chapter"], [])
        for n in s["nodes"]:
            if n.get("t") in ("narrate", "say", "think"):
                out += _words(n["text"])
            elif n.get("t") == "interlude" and n.get("duration", 0) < 2400:
                out += _words(n.get("text", ""))
                if n.get("sub") and "·" in n.get("sub", ""):
                    out += _words(n["sub"].split("·", 1)[1])
    total, missing, added = 0, [], []
    for ch, src in src_by.items():
        out = out_by.get(ch, [])
        total += len(src)
        sm = difflib.SequenceMatcher(None, src, out, autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag in ("delete", "replace"):
                missing.append(" ".join(src[i1:i2]))
            if tag in ("insert", "replace"):
                added.append(" ".join(out[j1:j2]))
    return total, missing, added


def file_text(scene):
    return json.dumps(scene, indent=1, ensure_ascii=False) + "\n"


def main(argv):
    import signal
    if hasattr(signal, "SIGPIPE"):
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)     # `--check | head` is fine
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder", help="lore/manuscripts/<volume> (holds vn.json)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true", help="coverage report only")
    ap.add_argument("--force", action="store_true", help="replace scenes edited since they were written")
    a = ap.parse_args(argv)
    folder = Path(a.folder).resolve()
    cfg = json.loads((folder / "vn.json").read_text(encoding="utf-8"))
    scenes, words_in, stale_staging = build_volume(cfg, folder)
    vol = int(cfg["vol"])
    n_text = sum(1 for s in scenes for n in s["nodes"] if n["t"] in ("narrate", "say"))
    n_say = sum(1 for s in scenes for n in s["nodes"] if n["t"] == "say")
    n_guess = sum(1 for s in scenes for n in s["nodes"] if n.get("speaker_guess"))
    chapters = sorted({s["chapter"] for s in scenes})
    total, missing, added = coverage(scenes, words_in)
    dropped = sum(len(m.split()) for m in missing)
    print(f"vol {vol}: {len(scenes)} scenes · {len(chapters)} chapters · {n_text} text nodes "
          f"({n_say} say, {n_guess} with a speaker_guess) · {total} words, {dropped} not in a node "
          f"(bare speech tags)")
    if stale_staging:
        print(f"   {len(stale_staging)} staging call(s) match no paragraph now (the manuscript changed?): "
              + "; ".join(stale_staging[:5]))
    if a.check:
        from collections import Counter
        c = Counter(missing)
        for m, k in c.most_common(30):
            print(f"   dropped ×{k}: {m}")
        extra = Counter(added)
        for m, k in extra.most_common(10):
            print(f"   added ×{k}: {m}")
        return 0
    if a.dry_run:
        return 0
    out_dir = SCENES / f"vol{vol}"
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        state = json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        state = {}
    hashes = state.setdefault(f"vol{vol}", {})
    kept, wrote = [], 0
    for s in scenes:
        p = out_dir / f"{s['id']}.json"
        txt = file_text(s)
        if p.exists() and not a.force:
            have = p.read_text(encoding="utf-8")
            if have == txt:
                continue
            if hashes.get(s["id"]) != hashlib.sha1(have.encode()).hexdigest():
                kept.append(s["id"])
                continue
        p.write_text(txt, encoding="utf-8")
        hashes[s["id"]] = hashlib.sha1(txt.encode()).hexdigest()
        wrote += 1
    ids = [s["id"] for s in scenes]
    stale = [p.stem for p in out_dir.glob(f"vol{vol}_*.json") if p.stem not in ids and p.stem in hashes]
    for sid in stale:
        (out_dir / f"{sid}.json").unlink()
        hashes.pop(sid, None)
    STATE.write_text(json.dumps(state, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    idx_p = SCENES / "index.json"
    idx_txt = idx_p.read_text(encoding="utf-8")
    idx = json.loads(idx_txt)
    idx[str(vol)] = ids
    idx = {k: idx[k] for k in sorted(idx, key=lambda k: int(k))}
    idx_p.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {wrote} scene(s) to {out_dir.relative_to(ROOT)} · index.json vol {vol}: {len(ids)}"
          + (f" · left {len(kept)} edited scene(s) alone: {', '.join(kept[:8])}" if kept else "")
          + (f" · removed {len(stale)} stale" if stale else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
