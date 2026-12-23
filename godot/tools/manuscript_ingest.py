#!/usr/bin/env python3
"""manuscript_ingest.py — a volume manuscript from the Drive, as a file the repo keeps (2026-12-23).

The user: "look at the latest rough drafts of scumm and por puesto on the
drive and begin building out the basic text version of their visual novels."
The drafts are Google Docs. Their plain-text export drops the italics (a
whispered log line, a sign, a remembered voice), so the source here is the
Docs HTML export, and this turns it into a plain Markdown manuscript under
lore/manuscripts/<volume>/ that manuscript_vn.py reads. CANON = THE TEXT: the
words are copied exactly; only the layout becomes Markdown.

  <h1>                      → "# Part …"
  <h2>                      → "## Chapter …"
  <h3>, a short bold line   → "### Section …"   (e.g. "The first winter", "1.")
  a longer bold line        → "**…**"           (a document header inside the text)
  a list item               → "- …", or "N. …" in a numbered list
  "* * *"                   → "* * *"           (a break)
  italic runs               → *…*   (a literal asterisk is written \\*)
  <br> inside a paragraph   → a line break inside the block

    python3 godot/tools/manuscript_ingest.py <export.html> <out.md> --drive-id ID --title "…"

The first lines of the output record where the text came from (the Drive
file id, its title and the day it was read), so a later session can tell a
stale copy from the Drive's. Reading the Drive is the only network step, and
it happens outside this tool (the Drive connector's export, or a download the
user makes); this tool never writes to the Drive.
"""
import argparse
import html
import re
import sys
from datetime import date
from html.parser import HTMLParser
from pathlib import Path

BLOCK_TAGS = ("p", "h1", "h2", "h3", "h4", "h5", "h6", "li")


class _Doc(HTMLParser):
    """Blocks of (tag, [(text, italic, bold)]) in document order."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self.cur = None
        self.spans = []
        self.in_style = False
        self.lists = []          # open <ol>/<ul>: [kind, list class]
        self.counters = {}       # an <ol>'s class → its last number (Docs continues a list by class)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "style":
            self.in_style = True
        elif tag in ("ol", "ul"):
            cls = (a.get("class") or "").split()
            key = cls[0] if cls else f"{tag}{len(self.counters)}"
            if tag == "ol" and ("start" in cls or key not in self.counters):
                self.counters[key] = int(a.get("start") or 1) - 1
            self.lists.append([tag, key])
        elif tag in BLOCK_TAGS:
            self.cur = {"tag": tag, "runs": [], "num": None}
            if tag == "li" and self.lists and self.lists[-1][0] == "ol":
                key = self.lists[-1][1]
                self.counters[key] = self.counters.get(key, 0) + 1
                self.cur["num"] = self.counters[key]
            self.spans = []
        elif tag == "span" and self.cur is not None:
            st = (a.get("style") or "").replace(" ", "")
            self.spans.append(("font-style:italic" in st, "font-weight:700" in st))
        elif tag == "br" and self.cur is not None:
            self.cur["runs"].append(("\n", False, False))

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False
        elif tag in ("ol", "ul") and self.lists:
            self.lists.pop()
        elif tag == "span" and self.spans:
            self.spans.pop()
        elif tag in BLOCK_TAGS and self.cur is not None:
            self.blocks.append(self.cur)
            self.cur = None

    def handle_data(self, d):
        if self.in_style or self.cur is None:
            return
        it, b = self.spans[-1] if self.spans else (False, False)
        self.cur["runs"].append((d, it, b))


def _md_runs(runs):
    """The block's text with italic runs as *…* (whitespace kept outside the
    stars, so "*word* " never becomes "*word *")."""
    out = []
    for text, it, _b in runs:
        text = text.replace("\u00a0", " ").replace("*", "\\*")
        if it and text.strip():
            lead = text[: len(text) - len(text.lstrip())]
            tail = text[len(text.rstrip()):]
            out.append(f"{lead}*{text.strip()}*{tail}")
        else:
            out.append(text)
    s = "".join(out)
    # adjacent italic runs ("*a**b*") read as one span
    s = re.sub(r"(?<!\\)\*(\s*)\*(?=\S)", r"\1", s)
    return re.sub(r"[ \t]+", " ", s).strip()


def to_markdown(html_text, title="", drive_id=""):
    doc = _Doc()
    doc.feed(html_text)
    lines = [f"<!-- manuscript: {title} -->",
             f"<!-- source: Google Drive file {drive_id}, read {date.today().isoformat()} "
             f"by manuscript_ingest.py — the words are the author's; edit the Drive copy, "
             f"then ingest again -->", ""]
    for blk in doc.blocks:
        runs = blk["runs"]
        text = _md_runs(runs)
        if not text:
            continue
        plain = re.sub(r"(?<!\\)\*", "", text).replace("\\*", "*")
        tag = blk["tag"]
        all_bold = all(b for t, _i, b in runs if t.strip())
        if tag == "h1":
            lines += [f"# {plain}", ""]
        elif tag == "h2":
            lines += [f"## {plain}", ""]
        elif tag in ("h3", "h4", "h5", "h6"):
            lines += [f"### {plain}", ""]
        elif tag == "li":
            lines += ["\x00" + (f"{blk['num']}. {text}" if blk.get("num") else f"- {text}")]
            continue
        elif plain.strip() == "* * *":
            lines += ["* * *", ""]
        elif all_bold and (len(plain.split()) <= 4 or re.fullmatch(r"\d+\.", plain)):
            lines += [f"### {plain}", ""]
        elif all_bold:
            lines += [f"**{plain}**", ""]
        else:
            lines += [text.replace("\n", "  \n"), ""]
    # a list ends with a blank line (list lines carry a \x00 marker until here)
    out, prev_li = [], False
    for ln in lines:
        is_li = ln.startswith("\x00")
        if prev_li and not is_li and ln != "":
            out.append("")
        out.append(ln.lstrip("\x00"))
        prev_li = is_li
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip() + "\n"


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("html")
    ap.add_argument("out")
    ap.add_argument("--drive-id", default="")
    ap.add_argument("--title", default="")
    a = ap.parse_args(argv)
    md = to_markdown(Path(a.html).read_text(encoding="utf-8"), a.title, a.drive_id)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(md, encoding="utf-8")
    words = len(re.findall(r"\w+", md))
    print(f"{a.out}: {md.count(chr(10))} lines · {words} words")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
