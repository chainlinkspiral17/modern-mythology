#!/usr/bin/env python3
"""music_pd_pull.py — bring the assigned public-domain / Creative Commons music into the game folder.

(2026-12-18) The user: "more music in the public domain and creative commons folder on the drive. feel free to
assign and incorporate into the visual novel." resources/music/pd_cc_placements.json says which Drive file fills
which catalog track (`src` in music_catalog.json — no catalog or direction change: AudioMgr plays the file at the
src's stem with its own extension, .ogg / .wav / .mp3) and carries each file's licence and credit.

    python3 godot/tools/music_pd_pull.py            # pull every placement that is not in the game folder yet
    python3 godot/tools/music_pd_pull.py --list     # show the placements, pull nothing
    python3 godot/tools/music_pd_pull.py --force    # pull again over what is there
    python3 godot/tools/music_pd_pull.py --play     # what play.sh runs before the game: only what is missing,
                                                    # silent when nothing is, and gives up fast when offline

A READ: Drive → this machine only (rclone `backend copyid` by file id, through the read-only `gdrive_ro` remote when
it is set up, else `gdrive`). Nothing is written to Drive. Next to each file it writes <file>.credits.txt (the
attribution the licence asks for). A placement flagged `third_party` / `license_check` (non-commercial, no-derivs,
unknown) is a placeholder: godot/tools/music_release_check.py lists it and --strip removes it before an export.
Afterwards `bash godot/tools/music_drive.sh push` mirrors the files into the project's Drive audio folder (guarded).
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.normpath(os.path.join(HERE, ".."))
PLACEMENTS = os.path.join(GODOT, "resources", "music", "pd_cc_placements.json")
WORKERS = 4              # files at a time
PLAY_FIRST = "567"       # --play brings these volumes' tracks before the rest


def rclone_bin():
    for c in (shutil.which("rclone"), os.path.expanduser("~/.local/bin/rclone")):
        if c and os.path.exists(c):
            return c
    return None


def remote(rc):
    try:
        out = subprocess.run([rc, "listremotes"], capture_output=True, text=True, timeout=30).stdout.split()
    except (OSError, subprocess.SubprocessError):
        return None
    for name in ("gdrive_ro:", "gdrive:"):
        if name in out:
            return name
    return None


def target(p):
    stem = os.path.splitext(p["src"])[0]
    return os.path.join(GODOT, stem + "." + p.get("ext", "mp3").lstrip("."))


def credits_text(p):
    lines = [p.get("credit") or "%s — %s" % (p.get("title", "?"), p.get("artist", "?")),
             "licence: %s" % p.get("license", "unknown"),
             "drive file: %s" % p.get("file_id", "?")]
    if p.get("source_url"):
        lines.append("source: %s" % p["source_url"])
    if p.get("flag", "none") != "none":
        lines.append("PLACEHOLDER (%s): not for a release build — music_release_check.py strips it" % p["flag"])
    return "\n".join(lines) + "\n"


def pulled_id(dest):
    """The Drive file id a pull wrote next to dest ("" if none recorded)."""
    try:
        for line in open(dest + ".credits.txt", encoding="utf-8"):
            if line.startswith("drive file: "):
                return line[len("drive file: "):].strip()
    except OSError:
        pass
    return ""


def current(p, dest):
    """Is the file at dest this placement's file? (2026-12-18) A placement can be
    REPLACED (another file for the same catalog slot): its file_id changes, and the
    old pull must go. Pulls before that recorded no id; for those, a placement that
    names `replaced_from` is stale, any other is current."""
    if not os.path.exists(dest):
        return False
    got = pulled_id(dest)
    if got:
        return got == p.get("file_id")
    return not p.get("replaced_from")


def clear_siblings(p, dest):
    """A replacement with another extension (.mp3 → .ogg) would leave the old file
    at the same stem, and AudioMgr might play that one. Remove only files THIS tool
    pulled (they have a .credits.txt) — never a recording at the catalog path."""
    stem = os.path.splitext(dest)[0]
    for ext in (".ogg", ".wav", ".mp3"):
        sib = stem + ext
        if sib != dest and os.path.exists(sib) and os.path.exists(sib + ".credits.txt"):
            os.remove(sib)
            os.remove(sib + ".credits.txt")


def one_header(path):
    """A few of the Drive's WAVs hold a whole second WAV inside the first one's sound,
    so the inner header plays as a tick each time round. Keep the inner file (the local
    copy only). Reads the file whatever its name; anything else is left as it is."""
    with open(path, "rb") as f:
        head = f.read(64)
        if head[:4] != b"RIFF" or head[36:40] != b"data" or head[44:48] != b"RIFF" or head[52:56] != b"WAVE":
            return False
        f.seek(44)
        inner = f.read()
    with open(path, "wb") as f:
        f.write(inner)
    return True


def pull(rc, rem, p, play):
    """Bring one placement's file. Returns "" when it is here, else the reason."""
    dest = target(p)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    part = dest + ".part"                         # beside it first: an old take only goes when the new one is here
    # drive-read: Drive → this machine's game folder, by file id (the destination is local)
    cmd = [rc, "backend", "copyid", rem, p["file_id"], part]
    if play:
        cmd += ["--contimeout", "10s", "--timeout", "30s", "--retries", "1", "--low-level-retries", "2"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(part):
        if os.path.exists(part):
            os.remove(part)
        return ((r.stderr or "").strip().splitlines() or ["no file"])[-1]
    one_header(part)
    clear_siblings(p, dest)
    os.replace(part, dest)
    open(dest + ".credits.txt", "w", encoding="utf-8").write(credits_text(p))
    return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--play", action="store_true")
    a = ap.parse_args()
    data = json.load(open(PLACEMENTS, encoding="utf-8"))
    rows = data.get("placements", [])
    if a.list:
        for p in rows:
            have = "have" if current(p, target(p)) else "    "
            print("%s  %-44s ← %s  [%s%s]" % (have, p["src"], p.get("drive_path", p.get("file_id")), p.get("license", "?"),
                                             "" if p.get("flag", "none") == "none" else ", " + p["flag"]))
        return 0
    todo = [p for p in rows if a.force or not current(p, target(p))]
    if a.play:
        # unasked, it never touches a file it did not bring itself
        todo = [p for p in todo if not os.path.exists(target(p)) or pulled_id(target(p))]
        if not todo:
            return 0
    rc = rclone_bin()
    rem = remote(rc) if rc else None
    if not rem:
        print("rclone with a gdrive_ro: or gdrive: remote is needed — run: bash godot/tools/drive_setup.sh --read")
        return 2
    got = failed = 0
    skipped = len(rows) - len(todo)
    if a.play:
        # the volumes being played now come first
        todo.sort(key=lambda p: PLAY_FIRST.find(p["catalog_id"][3:4]) % 9)
        print("· music: %d temp track(s) to bring from the Drive (once) …" % len(todo), flush=True)
    down = threading.Event()

    def one(p):
        if down.is_set():
            return p, None
        return p, pull(rc, rem, p, a.play)

    # (2026-12-25) four at a time: one after another, a night's worth of new tracks kept the game waiting ten minutes
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for p, err in ex.map(one, todo):
            if err is None:
                continue
            if err:
                failed += 1
                print("  ✗ %s  (%s)" % (p["src"], err), flush=True)
                if a.play and failed >= 2 and not got:
                    down.set()
                continue
            got += 1
            print("  ✓ %d/%d %s  ← %s  [%s]" % (got, len(todo), os.path.relpath(target(p), GODOT), p.get("title", "?"),
                                                p.get("license", "?")), flush=True)
    if down.is_set():
        print("  the Drive is not answering: the game starts with the music that is here")
        return 1
    print("pulled %d, already here %d, failed %d%s" % (got, skipped, failed,
          "" if a.play else " — then: bash godot/tools/music_drive.sh push"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
