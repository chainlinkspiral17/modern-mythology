#!/usr/bin/env python3
"""Concept image → Meshy 3D pipeline for the VN cast and hero props.

Two stages per roster entry, run together or separately:

  image   Generate concept art from the roster prompt with Google
          (Gemini image models / Imagen) or Runway (gen4_image and the
          other text_to_image models). Optionally also a side + back
          view (multi-view) using the front image as a reference.
          Candidates land in  assets/concept/meshy/<slug>/ ; the chosen
          front view is copied to  <slug>/front.png .

  mesh    Send front.png (or front + side + back) to Meshy image-to-3d
          (multi-image-to-3d when several views exist), poll, download
          the GLB straight to the canonical path the game already
          expects:
              hero  → assets/3d/characters/heroes/<file>
              demon → assets/3d/characters/demons/<file>
              prop  → assets/3d/props/<file>

The roster (tools/meshy_roster.json) is the single source of truth for
who/what exists, the prompts, and the canonical filenames.  The HTML
front-end (tools/hero_uploader/index.html) is a viewer/queue builder on
top of this script; run `serve` to drive everything from the browser.

Requirements (stdlib only — urllib, json, base64, http.server):
  - MESHY_API_KEY       or  tools/.meshy_key      (msy_...)
  - GOOGLE_API_KEY      or  tools/.google_key     (AIza...)  [Google provider]
  - RUNWAYML_API_KEY    or  tools/.runway_key     (key_...)  [Runway provider]
  Key files are gitignored.  Only the providers you use need a key.

Usage:
  python3 godot/tools/meshy_pipeline.py list                     # roster + status
  python3 godot/tools/meshy_pipeline.py list --kind prop
  python3 godot/tools/meshy_pipeline.py image frasier_temple --provider google
  python3 godot/tools/meshy_pipeline.py image 'vol6_*' --provider runway --count 2
  python3 godot/tools/meshy_pipeline.py image frasier_temple --multiview
  python3 godot/tools/meshy_pipeline.py pick frasier_temple frasier_temple_google_gemini-2.5-flash-image_01.png
  python3 godot/tools/meshy_pipeline.py mesh frasier_temple --texture
  python3 godot/tools/meshy_pipeline.py run all --provider google --texture --dry-run
  python3 godot/tools/meshy_pipeline.py serve                    # http://127.0.0.1:8765/hero_uploader/
  python3 godot/tools/meshy_pipeline.py keys                     # paste keys (hidden), save + test
  python3 godot/tools/meshy_pipeline.py doctor                   # where are the keys, do they work

Selectors are roster slugs, globs on slug, `vol5`/`vol6`/`vol7`,
`hero`/`demon`/`prop`, or `all`.
"""

import argparse
import base64
import fnmatch
import json
import mimetypes
import os
import re
import shutil
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent          # godot/
TOOLS = REPO / "tools"
if str(TOOLS) not in sys.path:      # drive_guard sits beside this file
    sys.path.insert(0, str(TOOLS))
import space                        # FREE SPACE: what was cleared from this machine and is on the Drive only
ROSTER_PATH = TOOLS / "meshy_roster.json"
CONCEPT_ROOT = REPO / "assets" / "concept" / "meshy"
MANIFEST_PATH = CONCEPT_ROOT / "manifest.json"
CHAR_ROOT = REPO / "assets" / "3d" / "characters"
OUT_DIRS = {
    "hero": CHAR_ROOT / "heroes",
    "demon": CHAR_ROOT / "demons",
    "prop": REPO / "assets" / "3d" / "props",
    # ART (2026-10-12): 2D pictures that live ON the world's surfaces — the
    # face Lena paints on the alley wall, the photo of Sam in Diego's mirror,
    # a poster. Generated like any concept image, then INSTALLED as the
    # picture itself (no Meshy); the game lays it on the surface the entry's
    # `apply` rows name (scripts/vn/HeroArt.gd) and hides the box stand-in.
    "art": REPO / "assets" / "art" / "hero",   # (assets/art/<stick>/ is the slowsticks' tracked art)
    # SCENE2D (2026-10-17): a whole-screen picture the VN shows — a
    # background no 3D set plays (bg_places.json fit "2d") or a CG still.
    # `file` is "backgrounds/<stem>.jpg" or "cg/<stem>.jpg", the very path the
    # scene's bg / cg node names; the make step installs the chosen image
    # there as a 1920-wide JPEG (GameEngine reads it straight off disk).
    "scene2d": REPO / "assets",
}
# (2026-10-17, the user: "chapter plates should probably go to 2D hero
# assets", then "each chapter gets a plate") — a chapter plate is a scene2d
# too: vn/plates/chapter_v<N>_<chapter key>.jpg (ChapterCard.chapter_key),
# which the card prefers over the volume's generated .png sheets.
SCENE2D_FILE = re.compile(r"^((backgrounds|cg)/[a-z0-9_]+|vn/plates/chapter_v\d+_(\d+|ch\d+|ch_[a-z0-9_]+))\.jpg$")
SCENE2D_MAX_W = 1920
SCENE2D_QUALITY = 86
ART_EXTS = (".png", ".jpg", ".jpeg", ".webp")
ART_FACINGS = ("+x", "-x", "+y", "-y", "up")
KEY_FILES = {
    "google": TOOLS / ".google_key",
    "runway": TOOLS / ".runway_key",
    "openai": TOOLS / ".openai_key",      # the same file the comic tool reads
    "meshy": TOOLS / ".meshy_key",
}
KEY_ENVS = {
    "google": ["GOOGLE_API_KEY", "GEMINI_API_KEY"],
    "runway": ["RUNWAYML_API_KEY"],
    "openai": ["OPENAI_API_KEY"],
    "meshy": ["MESHY_API_KEY"],
}

VIEWS = ("front", "side", "back")
SLUG_RE = re.compile(r"[^a-z0-9._-]+")

# ── Google (Gemini API) ─────────────────────────────────────────────────────
GOOGLE_BASE = "https://generativelanguage.googleapis.com/v1beta"
# family: "gemini" → models/<m>:generateContent (accepts reference images)
#         "imagen" → models/<m>:predict          (text only, no references)
GOOGLE_MODELS = {
    "gemini-2.5-flash-image":        "gemini",
    "gemini-3.1-flash-image":        "gemini",
    "gemini-3-pro-image-preview":    "gemini",
    "imagen-4.0-generate-001":       "imagen",
    "imagen-4.0-fast-generate-001":  "imagen",
    "imagen-4.0-ultra-generate-001": "imagen",
}
GOOGLE_DEFAULT_MODEL = "gemini-2.5-flash-image"
GOOGLE_ASPECTS = {"1:1", "3:4", "4:3", "9:16", "16:9", "2:3", "3:2", "4:5", "5:4", "21:9"}

# ── Runway (dev API) ────────────────────────────────────────────────────────
RUNWAY_BASE = "https://api.dev.runwayml.com/v1"
RUNWAY_API_VERSION = "2024-11-06"
# family decides which `ratio` strings the model accepts.
RUNWAY_MODELS = {
    "gen4_image":            "gen4",
    "gen4_image_turbo":      "gen4",     # requires 1-3 reference images
    "gemini_2.5_flash":      "gemini",
    "gemini_image3.1_flash": "gemini",
    "gemini_image3_pro":     "gemini",
    "gpt_image_2":           "gpt",
    "seedream5_pro":         "seedream",
    "seedream5_lite":        "seedream",
}
RUNWAY_DEFAULT_MODEL = "gen4_image"
# aspect (roster) → ratio (Runway) per family
RUNWAY_RATIOS = {
    "gen4":     {"1:1": "1024:1024", "3:4": "1080:1440", "4:3": "1440:1080",
                 "9:16": "1080:1920", "16:9": "1920:1080"},
    "gemini":   {"1:1": "1024:1024", "3:4": "896:1152", "4:3": "1152:896",
                 "9:16": "768:1344", "16:9": "1344:768", "2:3": "832:1248",
                 "3:2": "1248:832"},
    "gpt":      {"1:1": "1920:1920", "3:4": "1440:1920", "4:3": "1920:1440",
                 "9:16": "1088:1920", "16:9": "1920:1088"},
    "seedream": {"1:1": "1024:1024", "3:4": "1080:1440", "4:3": "1440:1080",
                 "9:16": "1080:1920", "16:9": "1920:1080"},
}
RUNWAY_REF_TAG_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{2,15}$")

# ── OpenAI (GPT Image — the ChatGPT image models) ──────────────────────────
OPENAI_BASE = "https://api.openai.com/v1"
# family "free": any WIDTHxHEIGHT (multiples of 16, ratio 1:3..3:1) — exact
#               aspect ratios; "std": only 1024x1024 / 1536x1024 / 1024x1536.
OPENAI_MODELS = {
    "gpt-image-2":            "free",
    "gpt-image-2.5-sunburst": "free",    # precision tier
    "gpt-image-2.5-flare":    "free",    # fast tier
    "gpt-image-1.5":          "std",
    "gpt-image-1":            "std",
    "gpt-image-1-mini":       "std",
    "chatgpt-image-latest":   "std",
}
OPENAI_DEFAULT_MODEL = "gpt-image-2"
OPENAI_QUALITIES = ("low", "medium", "high", "xhigh", "auto")
OPENAI_SIZES = {
    "free": {"1:1": "1024x1024", "3:4": "1152x1536", "4:3": "1536x1152", "9:16": "864x1536",
             "16:9": "1536x864", "2:3": "1024x1536", "3:2": "1536x1024", "4:5": "1024x1280",
             "5:4": "1280x1024", "21:9": "1792x768"},
    "std":  {"1:1": "1024x1024", "3:4": "1024x1536", "4:3": "1536x1024", "9:16": "1024x1536",
             "16:9": "1536x1024", "2:3": "1024x1536", "3:2": "1536x1024", "4:5": "1024x1536",
             "5:4": "1536x1024", "21:9": "1536x1024"},
}

# ── Meshy (OpenAPI v1) ──────────────────────────────────────────────────────
MESHY_BASE = "https://api.meshy.ai/openapi/v1"
MESHY_MODEL_TYPES = {"standard", "smart-topology"}
MESHY_TEXTURE_RES = {"2k", "4k", "8k"}
MESHY_POSES = {"a-pose", "t-pose"}
MESHY_TEST_KEY = "msy_dummy_api_key_for_test_mode_12345678"

TERMINAL_MESHY = {"SUCCEEDED", "FAILED", "CANCELED", "CANCELLED", "EXPIRED"}
TERMINAL_RUNWAY = {"SUCCEEDED", "FAILED", "CANCELLED"}

POLL_INTERVAL_IMAGE = 4.0
POLL_INTERVAL_MESH = 10.0
POLL_TIMEOUT_IMAGE = 60 * 8
POLL_TIMEOUT_MESH = 60 * 45          # textured image-to-3d can take a while
SUBMIT_RETRIES = 4
SUBMIT_BACKOFF = 2.0
MAX_REF_BYTES = 5 * 1024 * 1024      # Runway data-URI reference cap

# Rough planning numbers only (USD). Vendors move these; check dashboards
# before a big run.
COST_HINTS = {
    "google:gemini": 0.04,
    "google:imagen": 0.04,
    "runway": 0.08,
    "openai": 0.07,            # medium quality; high is roughly 3x
    "meshy:draft": 0.20,       # untextured image-to-3d
    "meshy:textured": 0.80,    # image-to-3d with texture + PBR
}


# ── Small utilities ─────────────────────────────────────────────────────────

def now_iso():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def slugify(s):
    s = (s or "").strip().lower().replace(" ", "_")
    s = SLUG_RE.sub("", s)
    return s[:80] or "untitled"


KEY_PREFIX_HINT = {
    "google": ("AIza", "a Gemini API key from https://aistudio.google.com/apikey (starts with AIza…)"),
    "runway": ("key_", "a Runway dev API key from https://dev.runwayml.com (starts with key_…)"),
    "openai": ("sk-", "an OpenAI API key from https://platform.openai.com/api-keys (starts with sk-…)"),
    "meshy": ("msy_", "a Meshy API key from https://www.meshy.ai/api (starts with msy_…)"),
}


def clean_key(raw):
    """Tolerate the ways a key gets pasted: quotes, `export NAME=…`, a
    `Bearer ` prefix, a BOM, CRLF, trailing comments."""
    k = (raw or "").replace("\ufeff", "").strip()
    k = k.splitlines()[0].strip() if k else ""
    k = re.sub(r"^(export\s+)?[A-Z_]+\s*=\s*", "", k)          # export MESHY_API_KEY=…
    k = k.strip().strip("\"'`").strip()
    k = re.sub(r"^Bearer\s+", "", k, flags=re.I)
    k = k.split("#")[0].strip() if " #" in k else k
    return k.strip().strip("\"'`")


def key_source(provider):
    """Return (key, source). source is 'env:NAME', 'file:<path>' or ''."""
    for env in KEY_ENVS[provider]:
        k = clean_key(os.environ.get(env, ""))
        if k:
            return k, f"env:{env}"
    kf = KEY_FILES[provider]
    if kf.exists():
        try:
            k = clean_key(kf.read_text(errors="replace"))
        except OSError:
            k = ""
        if k:
            return k, f"file:{rel(kf)}"
    return "", ""


def get_api_key(provider, required=True):
    """Env var first, then the gitignored key file. Returns '' if missing
    and not required."""
    k, _ = key_source(provider)
    if k or not required:
        return k
    kf = KEY_FILES[provider]
    envs = " or ".join(KEY_ENVS[provider])
    sys.exit(
        f"{provider} API key not found.\n"
        f"  Either:  export {KEY_ENVS[provider][0]}=...\n"
        f"  Or:      echo '...' > {kf.relative_to(REPO.parent)}\n"
        f"           (env {envs}; the key file is gitignored.)\n"
        f"  Or:      paste it in Hero Studio → KEYS, or run: meshy_pipeline.py doctor"
    )


def save_key(provider, raw):
    """Write a cleaned key to the gitignored key file (mode 600)."""
    k = clean_key(raw)
    if not k:
        raise ValueError("empty key")
    kf = KEY_FILES[provider]
    kf.parent.mkdir(parents=True, exist_ok=True)
    kf.write_text(k + "\n")
    try:
        os.chmod(kf, 0o600)
    except OSError:
        pass
    return kf


def mask_key(k):
    if not k:
        return ""
    if len(k) > 12:
        return f"{k[:6]}…{k[-4:]} ({len(k)} chars)"
    return f"{k[:3]}… ({len(k)} chars)"


def _classify_http_error(msg, provider):
    m = re.search(r"HTTP (\d{3})", msg)
    code = int(m.group(1)) if m else 0
    if code in (401, 403):
        return f"rejected ({code}): the key is wrong, revoked, or not {KEY_PREFIX_HINT[provider][1]}"
    if code == 400 and provider == "google" and ("API_KEY_INVALID" in msg or "API key not valid" in msg):
        return "rejected (400 API_KEY_INVALID): not a valid Gemini API key — " + KEY_PREFIX_HINT["google"][1]
    if code == 429:
        return "key works but the account is rate-limited / out of quota (429)"
    if code == 402:
        return "key works but the account has no credits (402)"
    if code:
        return f"unexpected HTTP {code}: {msg[-200:]}"
    if "CERTIFICATE" in msg.upper() or "SSL" in msg.upper():
        return "TLS error reaching the API (network/proxy/cert): " + msg[-160:]
    if "urlopen error" in msg or "Name or service not known" in msg or "timed out" in msg.lower():
        return "network error: cannot reach the API host (" + msg[-160:] + ")"
    return msg[-240:]


PLACEHOLDER_RE = re.compile(r"^(AIza|key_|msy_|sk-)?[.…_\-x*]*$", re.I)
MIN_KEY_LEN = 20


def placeholder_reason(key):
    """Why this string cannot be a real key ('' if it might be)."""
    if not key:
        return ""
    if PLACEHOLDER_RE.match(key) or key.endswith("...") or key.endswith("…"):
        return (f"this is the placeholder text {key!r} from the README, not a key — "
                "paste the real key (Hero Studio → KEYS, or: meshy_pipeline.py keys)")
    if len(key) < MIN_KEY_LEN:
        return f"only {len(key)} characters — real keys are 35+; paste the whole key"
    if " " in key:
        return "contains a space — paste only the key"
    return ""


def check_key(provider, key):
    """One cheap authenticated call per provider. Returns {ok, message}."""
    if not key:
        return {"ok": False, "message": "no key: " + KEY_PREFIX_HINT[provider][1]}
    why = placeholder_reason(key)
    if why:
        return {"ok": False, "message": "not a key: " + why}
    warn = ""
    pref = KEY_PREFIX_HINT[provider][0]
    if not key.startswith(pref):
        warn = f" (note: expected the key to start with {pref!r})"
    try:
        if provider == "meshy":
            r = http_json("GET", f"{MESHY_BASE}/balance", headers={"Authorization": f"Bearer {key}"}, timeout=30)
            bal = r.get("result", r.get("balance"))
            return {"ok": True, "message": f"ok — balance {bal} credits" + warn}
        if provider == "runway":
            r = http_json("GET", f"{RUNWAY_BASE}/organization",
                          headers={"Authorization": f"Bearer {key}", "X-Runway-Version": RUNWAY_API_VERSION}, timeout=30)
            bal = r.get("creditBalance", "?")
            return {"ok": True, "message": f"ok — {bal} credits" + warn}
        if provider == "openai":
            r = http_json("GET", f"{OPENAI_BASE}/models", headers={"Authorization": f"Bearer {key}"}, timeout=30)
            ids = sorted(m.get("id", "") for m in r.get("data", []))
            img = [i for i in ids if i.startswith(("gpt-image", "chatgpt-image"))]
            if not img:
                return {"ok": True, "message": "ok — key works, but it lists no GPT Image models "
                        "(the organization may need verifying: platform.openai.com/settings/organization/general)" + warn}
            return {"ok": True, "message": f"ok — {len(img)} GPT Image model(s): {', '.join(img[:4])}" + warn}
        if provider == "google":
            r = http_json("GET", f"{GOOGLE_BASE}/models?pageSize=5", headers={"x-goog-api-key": key}, timeout=30)
            n = len(r.get("models", []))
            return {"ok": True, "message": f"ok — Gemini API reachable ({n}+ models listed)" + warn}
    except RuntimeError as e:
        return {"ok": False, "message": _classify_http_error(str(e), provider) + warn}
    except (urllib.error.URLError, OSError, ValueError) as e:
        return {"ok": False, "message": _classify_http_error(str(e), provider) + warn}
    except Exception as e:  # noqa: BLE001 — a doctor must not crash the runner
        return {"ok": False, "message": f"check failed: {type(e).__name__}: {e}"[:300]}
    return {"ok": False, "message": "unknown provider"}


def key_report(providers=None, check=True):
    out = {}
    for prov in providers or list(KEY_FILES):
        k, src = key_source(prov)
        row = {"present": bool(k), "source": src, "masked": mask_key(k),
               "file": rel(KEY_FILES[prov]), "env": KEY_ENVS[prov][0]}
        if check:
            row.update(check_key(prov, k))
        else:
            row.update({"ok": None, "message": ""})
        out[prov] = row
    return out


def cmd_keys(args):
    """Interactive: prompt for each key (input hidden), save, test."""
    import getpass
    provs = args.providers or list(KEY_FILES)
    bad = [x for x in provs if x not in KEY_FILES]
    if bad:
        sys.exit(f"unknown provider(s) {bad}; choose from {sorted(KEY_FILES)}")
    print("Paste each key and press Enter (input is hidden; leave blank to keep the current one).")
    for prov in provs:
        cur, src = key_source(prov)
        hint = KEY_PREFIX_HINT[prov][1]
        print(f"\n{prov}: {hint}")
        if cur:
            print(f"  current: {mask_key(cur)} from {src}")
        try:
            raw = getpass.getpass(f"  {prov} key: ")
        except (EOFError, KeyboardInterrupt):
            print("\naborted"); return 1
        k = clean_key(raw)
        if not k:
            print("  (kept)")
            continue
        why = placeholder_reason(k)
        if why:
            print(f"  NOT SAVED — {why}")
            continue
        kf = save_key(prov, k)
        print(f"  saved → {rel(kf)}  ({mask_key(k)})")
        r = check_key(prov, k)
        print(f"  test: {'OK' if r['ok'] else 'BAD'} — {r['message']}")
        env_set = [e for e in KEY_ENVS[prov] if os.environ.get(e)]
        if env_set:
            print(f"  note: env {env_set[0]} is set in this shell and takes precedence over the file")
    print("\nrun `meshy_pipeline.py doctor` any time to re-test.")
    return 0


def _git_head():
    try:
        import subprocess
        return subprocess.run(["git", "-C", str(REPO.parent), "log", "-1", "--format=%h %s"],
                              capture_output=True, text=True, timeout=5).stdout.strip()[:70] or "?"
    except Exception:  # noqa: BLE001
        return "?"


# ── SAVE TO GIT (the page's button) ─────────────────────────────────
# What Hero Studio produces that git should keep: the installed GLBs,
# each character's chosen front image + the manifest (un-ignored
# 2026-09-26), and the roster. Candidates and recovered/ stay ignored.
GIT_SAVE_PATHS = [
    "godot/assets/3d/characters",
    "godot/assets/3d/props",
    "godot/assets/art/hero",
    "godot/assets/backgrounds",          # SCENE2D pictures (tracked, like the CG)
    "godot/assets/cg",
    "godot/assets/vn/plates",            # SCENE2D chapter plates
    "godot/assets/concept/meshy",
    "godot/assets/concept/scenes",
    "godot/tools/meshy_roster.json",
    "godot/tools/meshy_tests",           # what each Meshy job asked for and got (2026-12-20)
    "godot/tools/drive_manifest.json",
    # the voice importer + the AUDIO page (2026-10-01): their audio is on
    # the Drive; git keeps the scene "voice" keys, the music catalog
    # entries and the record of what came in
    "godot/resources/scenes",
    "godot/resources/music_catalog.json",
    "godot/tools/voice_import_state.json",
    # the cast's ElevenLabs voice IDs (2026-10-18: they lived only in the
    # studio's localStorage and were lost when the port changed)
    "godot/tools/voice_map.json",
    "godot/tools/voice_map.js",            # the same cast for the studio opened as a file
    "godot/tools/tool_state",              # the tools' work (tool_store.js)
    "godot/tools/voice_ids_backup.json",
    "godot/tools/browser_rescue",        # what voice_rescue.py brought back from a browser
    "godot/tools/voice_import_report.md",
    "godot/tools/audio_sent.json",
    # (2026-12-23) what KEEP changes besides the scene key: the REWRITTEN flags
    # it clears and the levels table it drops a re-taken line from — left out
    # of SAVE, they stayed stale on the branch and a later pull that touched
    # them would have stopped on the user's own edits
    "godot/tools/voice_rewrites.json",
    "godot/tools/voice_said.json",         # what each take says (voice_said.py, 2026-12-25)
    "godot/resources/audio/voice_levels.json",
    # big files live on Google Drive, not in git (2026-09-30, the user:
    # "I don't want to crowd up git with large models and files") — even
    # a model git already tracks is not re-committed when it changes
    ":(exclude,glob)**/*.glb",
    ":(exclude,glob)**/*.png",
    ":(exclude,glob)**/*.jpg",
    ":(exclude,glob)**/*.jpeg",
    ":(exclude,glob)**/*.webp",
    ":(exclude,glob)**/*.ogv",
    ":(exclude,glob)**/*.mp3",
    ":(exclude,glob)**/*.ogg",
    ":(exclude,glob)**/*.wav",
    ":(exclude,glob)**/*.webm",
]
_git_lock = threading.Lock()


def _git(*args, timeout=60):
    import subprocess
    # (2026-12-20) never let git wait on a password prompt in the Studio's
    # terminal: on a machine git has not signed in on, a push fails at once
    # and SAVE says how to sign in (it used to sit out the 5-minute timeout)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    r = subprocess.run(["git", "-C", str(REPO.parent), *args], capture_output=True, text=True, timeout=timeout,
                       env=env)
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()


def _save_pathspecs():
    """GIT_SAVE_PATHS minus the paths that do not exist yet (git add refuses
    a pathspec that matches nothing — a checkout with no props folder) and
    minus the paths .gitignore excludes whole (2026-10-14: PAINT OR PASS's
    godot/assets/concept/scenes/ is Drive-only; once the Deck had that
    folder, `git add -A -- … concept/scenes …` refused the whole add —
    "The following paths are ignored" — and no SAVE got past its first
    step from 2026-10-11 on)."""
    out = []
    for p in GIT_SAVE_PATHS:
        if p.startswith(":"):
            out.append(p)
            continue
        if not (REPO.parent / p).exists():
            continue
        code, _, _ = _git("check-ignore", "-q", p, timeout=10)
        if code == 0:            # ignored whole: its files go to Drive, not git
            continue
        out.append(p)
    return out


def git_status():
    """{branch, head, unsaved: [paths], unpushed: n, error?} for the page's badge."""
    try:
        code, branch, err = _git("rev-parse", "--abbrev-ref", "HEAD", timeout=10)
        if code:
            return {"error": err or "not a git checkout", "unsaved": [], "unpushed": 0}
        _, porcelain, _ = _git("status", "--porcelain", "--untracked-files=all", "--", *_save_pathspecs(), timeout=30)
        unsaved = [ln[3:] for ln in porcelain.splitlines() if ln.strip()]
        unpushed = 0
        code, out, _ = _git("rev-list", "--count", "@{u}..HEAD", timeout=10)
        if code == 0 and out.isdigit():
            unpushed = int(out)
        elif branch != "HEAD":
            code2, out2, _ = _git("rev-list", "--count", f"origin/{branch}..HEAD", timeout=10)
            unpushed = int(out2) if code2 == 0 and out2.isdigit() else -1   # -1: no remote branch yet
        return {"branch": branch, "head": _git_head(), "unsaved": unsaved, "unpushed": unpushed,
                "drive": drive_status()}
    except Exception as ex:  # noqa: BLE001
        return {"error": str(ex), "unsaved": [], "unpushed": 0, "drive": drive_status()}


def _commit_push(message, steps):
    """git add the Hero Studio paths, commit, push. Appends to steps;
    returns (ok, status). A rejected push is rebased once and retried."""
    st = git_status()
    if st.get("error"):
        steps.append(st["error"])
        return False, st
    branch = st["branch"]
    if branch == "HEAD":
        steps.append("the checkout is not on a branch (detached HEAD) — check out a branch first")
        return False, st
    if st["unsaved"]:
        specs = _save_pathspecs()
        code, out, err = _git("add", "-A", "--", *specs)
        if code and "ignored by one of your .gitignore" in err:
            # belt and braces: drop whatever git names as ignored and retry
            named = {ln.strip() for ln in err.splitlines() if ln.strip() and not ln.startswith(("The following", "hint:"))}
            specs = [p for p in specs if p not in named]
            code, out, err = _git("add", "-A", "--", *specs)
        if code:
            steps.append(f"git add failed: {err}")
            return False, git_status()
        n = len(st["unsaved"])
        msg = message or f"Hero Studio: {n} file{'s' if n != 1 else ''} saved from the tool ({datetime.now().strftime('%Y-%m-%d %H:%M')})"
        code, out, err = _git("commit", "-q", "-m", msg)
        if code:
            text = err or out
            if "Author identity unknown" in text or "unable to auto-detect email" in text:
                # (2026-12-20) a NEW machine (the Steam Machine) has no git name
                # and email yet; the files are staged and wait for the next SAVE
                steps.append("git commit failed: this machine has no git name and email yet. Run once in a "
                             "terminal: git config --global user.name \"YOUR NAME\" && git config --global "
                             "user.email \"YOUR EMAIL\" (the same ones the Deck's commits carry), then press SAVE again")
            else:
                steps.append(f"git commit failed: {text}")
            return False, git_status()
        steps.append(f"committed {n} file{'s' if n != 1 else ''}: {msg}")
    else:
        code, out, _ = _git("rev-list", "--count", f"origin/{branch}..HEAD", timeout=10)
        if code == 0 and out.strip() == "0":
            steps.append("nothing new to commit")
            return True, git_status()
    for attempt in (1, 2):
        code, out, err = _git("push", "-u", "origin", f"HEAD:{branch}", timeout=300)
        if code == 0:
            steps.append(f"pushed to origin/{branch}")
            return True, git_status()
        text = (err or out)
        if attempt == 1 and ("rejected" in text or "fetch first" in text or "non-fast-forward" in text):
            steps.append("push rejected (the branch moved on the server) — rebasing onto it")
            # --autostash: the Deck usually has an unrelated dirty file (project.godot); it must not block the save
            code2, out2, err2 = _git("pull", "--rebase", "--autostash", "origin", branch, timeout=300)
            if code2:
                _git("rebase", "--abort", timeout=30)
                steps.append(f"rebase failed and was undone: {(err2 or out2)[-400:]}")
                return False, git_status()
            steps.append("rebased; pushing again")
            continue
        if ("could not read Username" in text or "Authentication failed" in text
                or "terminal prompts disabled" in text):
            # (2026-12-20) a new machine: git has never signed in to GitHub here
            steps.append("push failed: git is not signed in to GitHub on this machine. Run once in a terminal: "
                         "git config --global credential.helper store && git push — sign in with your GitHub "
                         "name and a personal access token as the password; then press SAVE again")
            return False, git_status()
        steps.append(f"push failed: {text[-400:]}")
        return False, git_status()
    return False, git_status()


# ── THE TOOLS' WORK IN FILES (2026-10-19) ─────────────────────────────
# tool_store.js mirrors these localStorage keys to godot/tools/tool_state/:
# <key>.json (what SAVE commits) and <key>.js (the same, as a script a page
# opened as a file may load). The user's work, never a key or a token.
TOOL_STATE_DIR = TOOLS / "tool_state"
TOOL_STATE_KEYS = {
    "mm_forge_user_presets",       # FORGE: user patches
    "mm_dx7_bank",                 # the DX7 bank (dx7_test.html)
    "mm_runway_presets_v1", "mm_runway_queue_v1",   # Runway studio
    "mm_resolve_actions_v1",       # Resolve studio
    "mm_fm1_checkout",             # FM-1 checkout results
    "community_planned_w1_state",  # the planned-community studio
    "mm_meshy_queue",              # the Meshy studio queue
}


def save_tool_state(key, value, saved_at=None):
    if key not in TOOL_STATE_KEYS:
        raise ValueError(f"unknown key {key!r}")
    if not isinstance(value, str):
        raise ValueError("value must be the stored string")
    if len(value) > 8 * 1024 * 1024:
        raise ValueError("too large")
    TOOL_STATE_DIR.mkdir(exist_ok=True)
    rec = {"key": key, "saved_at": int(saved_at or time.time() * 1000), "value": value}
    body = json.dumps(rec, indent=1, ensure_ascii=False) + "\n"
    (TOOL_STATE_DIR / f"{key}.json").write_text(body, encoding="utf-8")
    (TOOL_STATE_DIR / f"{key}.js").write_text(
        "// GENERATED by Hero Studio (tool_store.js): this tool's saved work. Do not edit.\n"
        "window.MM_TOOL_STATE = window.MM_TOOL_STATE || {};\n"
        f"window.MM_TOOL_STATE[{json.dumps(key)}] = " + json.dumps(rec, ensure_ascii=False) + ";\n",
        encoding="utf-8")
    return {"saved": True, "key": key, "saved_at": rec["saved_at"]}


# (2026-12-22, the Steam Machine: "it stops when I save") SAVE ran inside the
# page's request: a long Drive upload outlived the browser's patience for one
# answer (Firefox gives up after 300 s), the request failed, and the page said
# "Hero Studio is NOT running" while the Studio was still uploading. SAVE now
# runs in the background; the page starts it and asks how it is going.
_SAVE_JOB = {"running": False, "started": 0.0, "finished": 0.0, "result": None}
_SAVE_JOB_LOCK = threading.Lock()


def start_save(message=None):
    """Start SAVE in the background unless one is running. Returns the job."""
    with _SAVE_JOB_LOCK:
        if _SAVE_JOB["running"]:
            return dict(_SAVE_JOB)
        _SAVE_JOB.update(running=True, started=time.time(), finished=0.0, result=None)

    def run():
        try:
            res = git_save_push(message)
        except BaseException as ex:  # noqa: BLE001 — a SAVE that dies says so, and the Studio stays up
            res = {"ok": False, "steps": [f"SAVE stopped with an error: {type(ex).__name__}: {ex}"],
                   "status": git_status()}
            print(f"Hero Studio: SAVE stopped with an error: {type(ex).__name__}: {ex}", flush=True)
        with _SAVE_JOB_LOCK:
            _SAVE_JOB.update(running=False, finished=time.time(), result=res)
    threading.Thread(target=run, daemon=True).start()
    return dict(_SAVE_JOB)


def save_job():
    with _SAVE_JOB_LOCK:
        j = dict(_SAVE_JOB)
    j["seconds"] = round((time.time() if j["running"] else (j["finished"] or time.time())) - (j["started"] or time.time()))
    return j


def git_save_push(message=None):
    """SAVE: git FIRST (the small files — scene JSON, roster, manifest), then
    the big files to Google Drive, then the updated manifest to git.

    The order changed 2026-10-01: a 7,553-file voice upload ran past its
    2-hour limit on the Deck and the crash took the commit with it — the
    vol 6 voice keys stayed on the Deck only. Git no longer waits on the
    Drive; the Drive upload resumes where it stopped on the next SAVE."""
    steps = []
    with _git_lock:
        ok, st = _commit_push(message, steps)
        if not ok:
            return {"ok": False, "steps": steps, "status": st}
        drive_ok = True
        ds = drive_status()
        if ds["configured"]:
            try:
                dres = drive_push()
            except Exception as ex:  # noqa: BLE001
                dres = {"ok": False, "steps": [f"Google Drive upload stopped: {ex}"]}
            steps += dres["steps"]
            drive_ok = dres["ok"]
            if not drive_ok:
                steps.append("the files uploaded so far are recorded; SAVE again to carry on from there")
        elif ds["pending"]:
            drive_ok = False
            steps.append(f"Google Drive is not set up — {ds['pending']} big file(s) are NOT backed up. "
                         "Run: bash godot/tools/drive_setup.sh")
        # the manifest (what the Drive now holds) — even after a partial upload
        ok2, st = _commit_push("Hero Studio: Drive manifest (" + datetime.now().strftime('%Y-%m-%d %H:%M') + ")", steps)
        return {"ok": drive_ok and ok2, "steps": steps, "status": st}


# ── GOOGLE DRIVE (the big files) ────────────────────────────────────
# Models and pictures live in a Drive folder, not in git. rclone does the
# transfer (godot/tools/drive_setup.sh installs it and signs in once,
# scope drive.file: it sees only the files it made). A small manifest in
# git — every file's size and md5 — says what the Drive holds, so any
# checkout can `drive-pull` the models it lacks. `copy`, never `sync`:
# nothing on the Drive is ever deleted by the tool.
DRIVE_REMOTE = os.environ.get("MM_DRIVE_REMOTE", "gdrive:ModernMythology")
# (2026-10-13, the user: "my google drive should be on my google drive, not
# the one model nation drive … flag one model nation drive not to use, as
# that is a shared project, that I have no permission over.") The project's
# files go to the owner's My Drive and NEVER to a shared drive: a push
# through a connection that points at one is refused (drive_write_block).
# godot/tools/drive_rescue.py moved the files that had gone there.
DRIVE_DENY_SHARED = {"0AEnZu3oDWBFuUk9PVA": "One Model Nation"}
DRIVE_MANIFEST = TOOLS / "drive_manifest.json"
DRIVE_DIRS = [
    "godot/assets/3d/characters/heroes",
    "godot/assets/3d/characters/demons",
    "godot/assets/3d/props",
    "godot/assets/concept/meshy",
    "godot/assets/art/hero",             # ART: pictures laid on the world's surfaces (HeroArt.gd)
    "godot/assets/concept/scenes",       # PAINT OR PASS — generations + composites
    "godot/assets/video",                # the opening movie (install_intro_video.sh)
    "godot/assets/audio/voice",          # Voice Studio lines (import_voice_dropins.sh)
    "godot/tools/voice_takes",           # (2026-12-22) new takes waiting for KEEP (voice_recast.py)
    "godot/tools/voice_replaced",        # takes a new one replaced: the user's, kept
    "godot/assets/audio/drive",          # music + sound sent from the AUDIO page
]
DRIVE_EXTS = {".glb", ".png", ".jpg", ".jpeg", ".webp", ".ogv", ".mp3", ".ogg", ".wav"}
_md5_cache = {}
_drive_lock = threading.Lock()
DRIVE_LIVE = False      # the CLI sets it: rclone shows its progress in the terminal


def _rclone():
    import shutil as _sh
    found = _sh.which("rclone")
    if found:
        return found
    local = Path.home() / ".local" / "bin" / "rclone"
    return str(local) if local.exists() else None


def _drive_remote_name():
    r = DRIVE_REMOTE
    return r.split(":", 1)[0] + ":" if ":" in r and not r.startswith("/") else None


def _drive_remote_conf():
    """The rclone settings of the project's Drive connection ({} if unknown)."""
    rc = _rclone()
    name = _drive_remote_name()
    if not rc or not name:
        return {}
    import subprocess
    try:
        out = subprocess.run([rc, "config", "dump"], capture_output=True, text=True, timeout=20).stdout
        return json.loads(out or "{}").get(name[:-1], {})
    except Exception:  # noqa: BLE001
        return {}


# The Studio's code as it was when this process started: a Studio left
# running across a `git pull` keeps the OLD code in memory (2026-10-13: an
# unguarded SAVE from such a process re-created the folder on the shared
# drive). SAVE refuses until the Studio is restarted.
_CODE_FILES = [Path(__file__).resolve(), TOOLS / "drive_guard.py", TOOLS / "space.py"]
_CODE_STAMP = {str(p): (p.stat().st_mtime if p.exists() else 0.0) for p in _CODE_FILES}


def _code_changed():
    return [p.name for p in _CODE_FILES if (p.stat().st_mtime if p.exists() else 0.0) != _CODE_STAMP[str(p)]]


def drive_write_block(deep=False):
    """Why the project must not write to Drive now, or "". Every upload goes
    through drive_guard (Google is asked who owns the destination; a shared
    drive has no owner and is refused). `deep` runs Google's check; the page's
    status poll uses the config-only check."""
    changed = _code_changed()
    if changed:
        return (f"STOPPED: {', '.join(changed)} changed on disk since this Hero Studio started (a pull?). "
                f"Restart it first: bash godot/tools/hero_studio.sh. Nothing was uploaded.")
    try:
        import drive_guard
        if deep:
            drive_guard.verify_cached(DRIVE_REMOTE)
        else:
            drive_guard.verify_path_only(DRIVE_REMOTE)
            td = (_drive_remote_conf().get("team_drive") or "").strip()
            if td:
                raise drive_guard.DriveRefused(
                    f"the Drive connection points at {DRIVE_DENY_SHARED.get(td, 'a shared drive')} ({td}) — "
                    f"run: python3 godot/tools/drive_rescue.py")
    except Exception as ex:  # noqa: BLE001 — any doubt refuses
        return f"STOPPED: {ex} Nothing was uploaded."
    return ""


def drive_configured():
    rc = _rclone()
    if not rc:
        return False
    name = _drive_remote_name()
    if name is None:              # a local path (tests): always usable
        return True
    import subprocess
    try:
        out = subprocess.run([rc, "listremotes"], capture_output=True, text=True, timeout=20).stdout
    except Exception:  # noqa: BLE001
        return False
    return name in out.split()


def _drive_local_files():
    out = []
    for d in DRIVE_DIRS:
        root = REPO.parent / d
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if p.is_file() and p.suffix.lower() in DRIVE_EXTS:
                out.append(p)
    return out


def _md5(p):
    import hashlib
    st = p.stat()
    key = (str(p), st.st_size, st.st_mtime_ns)
    if key not in _md5_cache:
        h = hashlib.md5()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        _md5_cache[key] = h.hexdigest()
    return _md5_cache[key]


def load_drive_manifest():
    try:
        return json.loads(DRIVE_MANIFEST.read_text())
    except (OSError, ValueError):
        return {"remote": DRIVE_REMOTE, "files": {}}


def drive_pending():
    """Local model/picture files the Drive manifest does not hold as they are."""
    man = load_drive_manifest().get("files", {})
    pend = []
    for p in _drive_local_files():
        r = str(p.relative_to(REPO.parent))
        m = man.get(r)
        if not m or m.get("size") != p.stat().st_size or m.get("md5") != _md5(p):
            pend.append(r)
    return pend


def drive_status():
    try:
        pend = drive_pending()
    except Exception:  # noqa: BLE001
        pend = []
    return {"configured": drive_configured(), "remote": DRIVE_REMOTE, "pending": len(pend),
            "pending_files": pend[:12], "rclone": bool(_rclone()), "blocked": drive_write_block()}


def _record_on_drive(paths):
    """Write these local files into the manifest as held by the Drive."""
    man = load_drive_manifest()
    files = man.setdefault("files", {})
    now = now_iso()
    for r in paths:
        p = REPO.parent / r
        if p.is_file():
            files[r] = {"size": p.stat().st_size, "md5": _md5(p), "at": now}
    man["remote"] = DRIVE_REMOTE
    DRIVE_MANIFEST.write_text(json.dumps(man, indent=1, sort_keys=True) + "\n")
    space.forget([r for r in paths if (REPO.parent / r).is_file()])


def drive_push():
    """Copy every big file the Drive lacks up to it, in chunks (one per
    folder: a voice scene, the heroes, …), recording each chunk in the
    manifest as it lands — an interrupted upload resumes, not restarts.

    Only the pending files are sent (--files-from, --no-traverse), so a
    SAVE does not list thousands of remote files to find the new ones.
    Google Drive creates only a few files a second whatever their size
    (the 2026-10-01 voice: 7,553 lines, ~0.4 files/s on rclone's shared
    client) — there is no time limit any more; the progress line shows."""
    import subprocess
    import tempfile
    rc = _rclone()
    if not rc:
        return {"ok": False, "steps": ["rclone is not installed — run: bash godot/tools/drive_setup.sh"]}
    block = drive_write_block(deep=True)
    if block:
        return {"ok": False, "steps": [block]}
    import drive_guard
    steps = []
    with _drive_lock:
        pend = drive_pending()
        if not pend:
            return {"ok": True, "steps": ["Google Drive: already holds every big file"]}
        # chunk: <drive dir>/<first sub-folder> (or the dir itself)
        chunks = {}
        for r in pend:
            d = next((d for d in DRIVE_DIRS if r.startswith(d + "/")), None)
            if d is None:
                continue
            rest = r[len(d) + 1:]
            key = d + "/" + rest.split("/", 1)[0] if "/" in rest else d
            chunks.setdefault((d, key), []).append(r)
        # (2026-12-25) a file under the name of one FREE SPACE cleared: the
        # older one stays on the Drive beside it, under a name with the date
        over = set(space.write_over(pend))
        for (d, key), rels in list(chunks.items()):
            both = [r for r in rels if r in over]
            if both:
                chunks[(d, key + " (names used before)")] = both
                chunks[(d, key)] = [r for r in rels if r not in over]
                if not chunks[(d, key)]:
                    del chunks[(d, key)]
        done = 0
        total = len(pend)
        for (d, key), rels in sorted(chunks.items()):
            with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as tf:
                for r in rels:
                    tf.write(r[len(d) + 1:] + "\n")
                lst = tf.name
            # (2026-10-13) through drive_guard, the ONLY writer: it proves the
            # destination is the owner's My Drive before every chunk
            args = ["copy", str(REPO.parent / d), f"{DRIVE_REMOTE}/{d}", "--files-from", lst,  # drive-guarded
                    "--no-traverse", "--transfers", "8", "--checkers", "16"]
            if over.intersection(rels):
                args += [f"--suffix=.before-{datetime.now().strftime('%Y%m%d-%H%M%S')}", "--suffix-keep-extension"]
            try:
                if DRIVE_LIVE:
                    print(f"uploading {key} ({len(rels)} file(s); {done}/{total} done) …", flush=True)
                    rcode = drive_guard.rclone_write(args + ["--progress", "--stats-one-line"], live=True)
                    err = "see the lines above"
                else:
                    r = drive_guard.rclone_write(args)
                    rcode = r.returncode
                    err = (r.stderr or r.stdout or "")[-300:]
            except drive_guard.DriveRefused as ex:
                steps.append(f"STOPPED: {ex} Nothing more was uploaded ({done} of {total} file(s) up).")
                return {"ok": False, "steps": steps}
            finally:
                os.unlink(lst)
            if rcode:
                steps.append(f"Google Drive upload failed for {key}: {err} ({done} of {total} file(s) up)")
                return {"ok": False, "steps": steps}
            _record_on_drive(rels)
            done += len(rels)
        steps.append(f"Google Drive: uploaded {done} file(s) to {DRIVE_REMOTE}")
    return {"ok": True, "steps": steps}


# (2026-12-23) never pulled: a waiting take that is on the Drive but not here was
# KEPT or DISCARDED here, and pulling it back would make it wait again (KEEP ALL
# would then put an old take over the new one)
DRIVE_PULL_SKIP = {"godot/tools/voice_takes"}


def drive_pull(only=None):
    """Fetch every model, picture and voice take this checkout lacks from the
    Drive (never replacing a file it has). `only`: names that pick the folders
    (e.g. ["voice"] → godot/assets/audio/voice)."""
    import subprocess
    rc = _rclone()
    if not rc:
        return {"ok": False, "steps": ["rclone is not installed — run: bash godot/tools/drive_setup.sh"]}
    import tempfile
    steps = []
    stay = 0
    dirs = [d for d in DRIVE_DIRS if d not in DRIVE_PULL_SKIP]
    if only:
        dirs = [d for d in dirs if any(d.endswith("/" + o) or d.endswith(o) for o in only)]
        if not dirs:
            return {"ok": False, "steps": [f"no Drive folder matches {only}: " + ", ".join(DRIVE_DIRS)]}
    for d in dirs:
        dst = REPO.parent / d
        dst.mkdir(parents=True, exist_ok=True)
        # (_full/ holds the untouched originals of slimmed models: kept on
        # the Drive, never needed by a checkout)
        # drive-read: Drive → this checkout (writes only local files)
        cmd = [rc, "copy", f"{DRIVE_REMOTE}/{d}", str(dst), "--ignore-existing", "--transfers", "4", "--exclude", "_full/**"]
        # (2026-12-25) what FREE SPACE cleared from this machine stays on the Drive until it is asked back
        lines = space.pull_excludes(d)
        lst = None
        if lines:
            stay += len(lines)
            with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf:
                tf.write("\n".join(lines) + "\n")
                lst = tf.name
            cmd += ["--exclude-from", lst]
        if DRIVE_LIVE:
            # (2026-12-23) from the terminal, show it working: comparing a
            # folder of 9,000 takes with the Drive's takes minutes, silent
            print(f"pulling {d} (only what this checkout lacks) …", flush=True)
            r = subprocess.run(cmd + ["--progress", "--stats-one-line"], timeout=3600)  # drive-read
            err = "see the lines above"
        else:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600)  # drive-read
            err = (r.stderr or r.stdout or "")[-300:]
        if lst:
            os.unlink(lst)
        if r.returncode and "directory not found" not in (err or ""):
            steps.append(f"pull failed for {d}: {err}")
            return {"ok": False, "steps": steps}
    steps.append(f"pulled from {DRIVE_REMOTE}: every file this checkout lacked in " + ", ".join(dirs))
    if stay:
        steps.append(f"{stay} file(s) you cleared to free space stay on the Drive (Hero Studio, FREE SPACE, brings them back)")
    return {"ok": True, "steps": steps}


# ── AUDIO: the Drive's music + sound, sent to the game one by one ────
# (draft 1 · 2026-10-01). The user: "let's go ahead and sync up all the
# music and sound mp3s on the drive to the tool/game as well. I don't
# want to bloat it, so let's do an inventory in the tool that can send
# music files to the game." The Drive holds songs, ElevenLabs takes,
# stems and loose voice folders, scattered. SCAN lists every audio file
# on the whole Drive through the READ-ONLY connection (drive_setup.sh
# --read); the list is a local cache, never committed. SEND copies one
# file into godot/assets/audio/drive/{music,sfx}/ (Drive-backed by SAVE,
# not git) and, for music, adds a FROM THE DRIVE entry to the music
# catalog so the in-game player has it. git records only what was sent
# (tools/audio_sent.json) and the catalog line. REMOVE takes it out of
# the game; nothing on the Drive is ever deleted.
AUDIO_READ_REMOTE = os.environ.get("MM_DRIVE_READ_REMOTE", "gdrive_ro:")
AUDIO_EXTS = (".mp3", ".ogg", ".wav", ".m4a", ".flac", ".aif", ".aiff")
AUDIO_PLAYABLE = {".mp3", ".ogg", ".wav"}            # what Godot plays as-is
AUDIO_SCAN_CACHE = Path.home() / ".cache" / "modern-mythology" / "audio_scan.json"
AUDIO_SENT = TOOLS / "audio_sent.json"
AUDIO_GAME_DIR = REPO / "assets" / "audio" / "drive"
MUSIC_CATALOG = REPO / "resources" / "music_catalog.json"
AUDIO_SECTION = "FROM THE DRIVE"
_audio_lock = threading.Lock()


def audio_read_configured():
    rc = _rclone()
    if not rc:
        return False
    if ":" not in AUDIO_READ_REMOTE or AUDIO_READ_REMOTE.startswith("/"):
        return True                     # a local folder (tests)
    name = AUDIO_READ_REMOTE.split(":", 1)[0] + ":"
    import subprocess
    try:
        out = subprocess.run([rc, "listremotes"], capture_output=True, text=True, timeout=20).stdout
    except Exception:  # noqa: BLE001
        return False
    return name in out.split()


def _audio_kind_guess(path, size):
    low = path.lower()
    name = low.rsplit("/", 1)[-1]
    if "voice files" in low or name.startswith("elevenlabs_") or re.match(r"^\d{3}\.(mp3|ogg|wav|webm)$", name):
        return "voice"
    return "music" if size >= 1_500_000 else "sound"


def load_audio_sent():
    try:
        return json.loads(AUDIO_SENT.read_text())
    except (OSError, ValueError):
        return {"sent": {}}


def _write_audio_sent(data):
    AUDIO_SENT.write_text(json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n")


def audio_scan():
    """List every audio file on the Drive (read-only) into the local cache."""
    import subprocess
    rc = _rclone()
    if not rc or not audio_read_configured():
        return {"ok": False, "error": "the read-only Drive connection is not set up — run: bash godot/tools/drive_setup.sh --read"}
    args = [rc, "lsjson", AUDIO_READ_REMOTE, "-R", "--files-only", "--fast-list", "--hash",
            "--drive-skip-shortcuts", "--filter", "- /ModernMythology/**"]   # the project's own copies
    for ext in AUDIO_EXTS:
        args += ["--filter", f"+ *{ext}", "--filter", f"+ *{ext.upper()}"]
    args += ["--filter", "- **"]
    with _audio_lock:
        r = subprocess.run(args, capture_output=True, text=True, timeout=1200)
        if r.returncode:
            return {"ok": False, "error": (r.stderr or "rclone lsjson failed")[-400:]}
        rows = []
        for it in json.loads(r.stdout or "[]"):
            path = it.get("Path", "")
            size = int(it.get("Size") or 0)
            rows.append({"path": path, "size": size, "mtime": it.get("ModTime", "")[:10],
                         "md5": (it.get("Hashes") or {}).get("md5", ""), "id": it.get("ID", ""),
                         "kind": _audio_kind_guess(path, size)})
        rows.sort(key=lambda x: x["path"].lower())
        AUDIO_SCAN_CACHE.parent.mkdir(parents=True, exist_ok=True)
        AUDIO_SCAN_CACHE.write_text(json.dumps({"scanned_at": now_iso(), "files": rows}))
    return {"ok": True, "count": len(rows)}


def _game_audio_md5s():
    """md5 → game path for every audio file already in the game."""
    out = {}
    root = REPO / "assets" / "audio"
    if root.exists():
        for f in root.rglob("*"):
            if f.is_file() and f.suffix.lower() in AUDIO_PLAYABLE and f.stat().st_size >= 200_000:
                out[_md5(f)] = str(f.relative_to(REPO))
    return out


def audio_inventory():
    try:
        scan = json.loads(AUDIO_SCAN_CACHE.read_text())
    except (OSError, ValueError):
        scan = {"scanned_at": "", "files": []}
    sent = load_audio_sent().get("sent", {})
    game = _game_audio_md5s()
    for row in scan["files"]:
        s = sent.get(row["path"])
        if s:
            row["in_game"] = s.get("local", "")
            row["sent"] = s
        elif row.get("md5") and row["md5"] in game:
            row["in_game"] = game[row["md5"]]        # the same bytes the game already ships
    in_game_bytes = sum((REPO / s["local"]).stat().st_size for s in sent.values()
                        if (REPO / s.get("local", "")).is_file())
    return {"read_configured": audio_read_configured(), "scanned_at": scan.get("scanned_at", ""),
            "files": scan["files"], "sent_count": len(sent), "sent_bytes": in_game_bytes}


def _audio_row(path):
    try:
        scan = json.loads(AUDIO_SCAN_CACHE.read_text())
    except (OSError, ValueError):
        return None
    return next((r for r in scan.get("files", []) if r["path"] == path), None)


def _slug(text):
    t = re.sub(r"\.[a-z0-9]+$", "", text.lower())
    t = re.sub(r"[^a-z0-9]+", "_", t).strip("_")
    return t[:48] or "track"


def _dump_like(path, data):
    """Write JSON in the file's own existing style (indent, escaping)."""
    try:
        orig = path.read_text(encoding="utf-8")
        old = json.loads(orig)
    except (OSError, ValueError):
        orig, old = "", None
    if old is not None:
        for ind in (1, 2, 4):
            for ea in (False, True):
                for nl in ("\n", ""):
                    if json.dumps(old, indent=ind, ensure_ascii=ea) + nl == orig:
                        path.write_text(json.dumps(data, indent=ind, ensure_ascii=ea) + nl, encoding="utf-8")
                        return
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def audio_send(path, kind="music", title="", vol=0):
    """One Drive audio file → the game (+ the music catalog for music)."""
    import subprocess
    row = _audio_row(path)
    if row is None:
        raise ValueError("that file is not in the last scan — press SCAN")
    if kind not in ("music", "sound", "voice"):
        raise ValueError("kind must be music|sound|voice")
    rc = _rclone()
    ext = Path(path).suffix.lower()
    title = (title or Path(path).stem).strip()
    sub = {"music": "music", "sound": "sfx", "voice": "voice_takes"}[kind]
    with _audio_lock:
        sent = load_audio_sent()
        if path in sent["sent"]:
            return {"ok": True, "local": sent["sent"][path]["local"], "note": "already in the game"}
        dest_dir = AUDIO_GAME_DIR / sub
        dest_dir.mkdir(parents=True, exist_ok=True)
        stem = _slug(title)
        taken = {Path(s["local"]).stem for s in sent["sent"].values()}
        n, base = 2, stem
        while stem in taken or any(dest_dir.glob(stem + ".*")):
            stem, n = f"{base}_{n}", n + 1
        out_ext = ext if ext in AUDIO_PLAYABLE else ".ogg"
        dest = dest_dir / (stem + out_ext)
        tmp = dest_dir / (stem + ".part" + ext)
        # drive-read: the read-only connection → a local temp file
        r = subprocess.run([rc, "copyto", AUDIO_READ_REMOTE + path, str(tmp)], capture_output=True, text=True, timeout=1800)
        if r.returncode or not tmp.exists():
            tmp.unlink(missing_ok=True)
            raise ValueError("download failed: " + (r.stderr or "")[-300:])
        if out_ext == ext:
            tmp.rename(dest)
        else:
            ff = subprocess.run(["bash", str(TOOLS / "get_ffmpeg.sh")], capture_output=True, text=True, timeout=900).stdout.strip()
            c = subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-i", str(tmp),
                                "-vn", "-c:a", "libvorbis", "-q:a", "6", str(dest)], capture_output=True, text=True)
            tmp.unlink(missing_ok=True)
            if c.returncode:
                raise ValueError("convert failed: " + (c.stderr or "")[-300:])
        local = str(dest.relative_to(REPO))
        rec = {"local": local, "kind": kind, "title": title, "drive_id": row.get("id", ""),
               "md5": row.get("md5", ""), "at": now_iso()}
        if kind == "music":
            cat = json.loads(MUSIC_CATALOG.read_text(encoding="utf-8"))
            cid = "drive_" + stem
            cat.append({"id": cid, "vol": int(vol), "section": AUDIO_SECTION, "title": title, "src": local,
                        "composer": "—", "desc": f"From the Drive: {path}", "unlock": {}})
            _dump_like(MUSIC_CATALOG, cat)
            rec["catalog_id"] = cid
        sent["sent"][path] = rec
        _write_audio_sent(sent)
    return {"ok": True, "local": local, "catalog_id": rec.get("catalog_id", "")}


def audio_remove(path):
    """Take a sent file out of the game (its catalog line too). The Drive keeps it."""
    with _audio_lock:
        sent = load_audio_sent()
        rec = sent["sent"].pop(path, None)
        if rec is None:
            raise ValueError("that file was not sent from this page")
        (REPO / rec["local"]).unlink(missing_ok=True)
        (REPO / (rec["local"] + ".import")).unlink(missing_ok=True)
        if rec.get("catalog_id"):
            cat = json.loads(MUSIC_CATALOG.read_text(encoding="utf-8"))
            _dump_like(MUSIC_CATALOG, [e for e in cat if e.get("id") != rec["catalog_id"]])
        _write_audio_sent(sent)
    return {"ok": True, "removed": rec["local"]}


# ── PAINT OR PASS (draft 1 · 2026-10-01) ────────────────────────────
# The user: "can you compare generations built up from raw static scene
# data and paint or pass on select parts?" The raw static scene data is
# a locale's contact-sheet frame (godot/qa/contact/<preset>/<frame>.jpg,
# the 3D render). A generation sends that frame as the REFERENCE to a
# Gemini or Runway image model with a prompt that keeps the camera and
# the layout and adds the locale's own description (its builder's
# docstring); the page puts raw and generations side by side, and the
# user marks parts of the frame to PAINT (take a generation there) or
# PASS (keep the raw render). Composites + their recipe land in
# godot/assets/concept/scenes/<preset>/ (on Google Drive, not in git).
SCENE_FRAMES_ROOT = REPO / "qa" / "contact"
SCENE_PAINT_ROOT = REPO / "assets" / "concept" / "scenes"
SCENE_PAINT_STYLE = (
    "Repaint this exact frame as a finished, modern, painted background for a narrative game. "
    "Keep the camera, the composition, the perspective and every object exactly where it is and at "
    "the same size. Give every surface real material, texture, wear and light: wood grain, worn "
    "paint, tile and grout, fabric, glass that reflects. Contemporary rendering, not retro, not "
    "pixel art. No people, no text, no logos, no border.")
_SAFE_NAME = re.compile(r"^[A-Za-z0-9_\-]+$")


def _preset_builder_doc(preset):
    """The locale's own description: the docstring of the builder that
    makes the preset's GLB (Background3D.gd CAMERA_PRESETS → requires_glb)."""
    import ast as _ast
    bg = REPO / "scripts" / "vn" / "Background3D.gd"
    try:
        src = bg.read_text()
    except OSError:
        return ""
    m = re.search(r'^\t"%s": \{(.*?)^\t\},' % re.escape(preset), src, re.S | re.M)
    if not m:
        return ""
    g = re.search(r'requires_glb":\s*"res://assets/3d/locales/([a-z0-9_]+)\.glb"', m.group(1))
    if not g:
        return ""
    builder = TOOLS / "blender" / "locales" / f"build_{g.group(1)}.py"
    try:
        doc = _ast.get_docstring(_ast.parse(builder.read_text())) or ""
    except (OSError, SyntaxError, ValueError):
        return ""
    # prose only: drop rule lines (═ ─ =), the builder's own filename line
    keep = []
    for ln in doc.splitlines():
        t = ln.strip()
        if not t or re.fullmatch(r"[═─=\-·\s]+", t) or re.match(r"^build_[a-z0-9_]+\.py", t):
            continue
        if re.match(r"^(Run|Output|Geometry|Coordinate frame|Vantages?|glTF|Usage|DRAFT \d|Draft \d)\b", t):
            continue
        if re.search(r"blender --|godot/|res://|\.glb\b|\.py\b|\.tscn\b", t):
            continue
        keep.append(t)
    return " ".join(" ".join(keep).split())[:600]


def list_scene_frames():
    out = []
    if not SCENE_FRAMES_ROOT.exists():
        return out
    for d in sorted(SCENE_FRAMES_ROOT.iterdir()):
        if not d.is_dir() or d.name.startswith("_"):
            continue
        frames = []
        for f in sorted(list(d.glob("*.jpg")) + list(d.glob("*.png"))):
            stem = f.stem
            pdir = SCENE_PAINT_ROOT / d.name
            gens = sorted(pdir.glob(f"{stem}__gen_*")) if pdir.exists() else []
            final = pdir / f"{stem}__final.png"
            frames.append({
                "name": f.name, "stem": stem,
                "url": f"/qa/contact/{d.name}/{f.name}",
                "gens": [f"/assets/concept/scenes/{d.name}/{g.name}" for g in gens if g.suffix != ".json"],
                "final": f"/assets/concept/scenes/{d.name}/{final.name}" if final.exists() else None,
            })
        if frames:
            out.append({"preset": d.name, "frames": frames})
    return out


def scene_prompt(preset, note=""):
    doc = _preset_builder_doc(preset)
    p = SCENE_PAINT_STYLE
    if doc:
        p += " The place: " + doc
    if note.strip():
        p += " " + note.strip()
    return p


def paint_scene(preset, frame, provider="google", model=None, count=2, note="", log=print, prompt_override=""):
    """Generate `count` paintovers of one frame; returns their urls."""
    if not (_SAFE_NAME.match(preset or "") and re.match(r"^[A-Za-z0-9_\-]+\.(jpg|png)$", frame or "")):
        raise ValueError("bad preset or frame name")
    src = SCENE_FRAMES_ROOT / preset / frame
    if not src.exists():
        raise ValueError(f"no frame {preset}/{frame} — run the contact sheet on this machine first")
    count = max(1, min(4, int(count)))
    prompt = prompt_override.strip() or scene_prompt(preset, note)
    if provider == "runway":
        model = model or RUNWAY_DEFAULT_MODEL
        blobs = []
        for _ in range(count):
            got = runway_generate("Repaint @frame. " + prompt, "16:9", model, get_api_key("runway"),
                                  refs=[(str(src), "frame")], log=log)
            blobs += got
    elif provider == "openai":
        model = model or OPENAI_DEFAULT_MODEL
        blobs = openai_generate("Repaint the reference frame. " + prompt, "16:9", model, get_api_key("openai"),
                                refs=[str(src)], count=count, log=log)
    else:
        model = model or GOOGLE_DEFAULT_MODEL
        if GOOGLE_MODELS.get(model) != "gemini":
            raise ValueError("paint-over needs a model that takes a reference image (a gemini-* model)")
        blobs = google_generate(prompt, "16:9", model, get_api_key("google"), refs=[str(src)], count=count, log=log)
    outdir = SCENE_PAINT_ROOT / preset
    outdir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    urls = []
    for i, item in enumerate(blobs):
        data, mime = item if isinstance(item, tuple) else (item, "image/png")
        ext = ".jpg" if "jpeg" in (mime or "") else ".png"
        out = outdir / f"{Path(frame).stem}__gen_{provider}_{stamp}_{i}{ext}"
        out.write_bytes(data)
        urls.append(f"/assets/concept/scenes/{preset}/{out.name}")
    (outdir / f"{Path(frame).stem}__gen_{provider}_{stamp}.json").write_text(json.dumps(
        {"frame": frame, "provider": provider, "model": model, "prompt": prompt, "at": now_iso(),
         "outputs": [u.rsplit("/", 1)[1] for u in urls]}, indent=1))
    return {"ok": True, "gens": urls, "prompt": prompt}


def save_scene_composite(preset, stem, png_b64, recipe):
    if not (_SAFE_NAME.match(preset or "") and _SAFE_NAME.match(stem or "")):
        raise ValueError("bad preset or frame name")
    data = base64.b64decode(png_b64.split(",", 1)[-1])
    if not data.startswith(b"\x89PNG"):
        raise ValueError("not a PNG")
    outdir = SCENE_PAINT_ROOT / preset
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / f"{stem}__final.png").write_bytes(data)
    (outdir / f"{stem}__final.json").write_text(json.dumps({"at": now_iso(), "recipe": recipe}, indent=1))
    return {"ok": True, "final": f"/assets/concept/scenes/{preset}/{stem}__final.png"}


def cmd_doctor(args):
    print(f"repo: {REPO.parent}   git: {_git_head()}   python: {sys.version.split()[0]}")
    print(f"key files live in: {rel(TOOLS)}/  (.google_key  .runway_key  .openai_key  .meshy_key — gitignored)\n")
    rep = key_report(args.providers or None, check=not args.no_check)
    bad = 0
    for prov, r in rep.items():
        state = "OK " if r["ok"] else ("-- " if r["ok"] is None else "BAD")
        src = r["source"] or "MISSING"
        print(f"[{state}] {prov:7} {src:34} {r['masked']:26} {r['message']}")
        if r["ok"] is False:
            bad += 1
            if not r["present"]:
                print(f"        → python3 godot/tools/meshy_pipeline.py keys {prov}   (paste it; input is hidden)")
    if bad:
        print("\nfix the BAD rows above:  python3 godot/tools/meshy_pipeline.py keys   (or Hero Studio → KEYS)",
              file=sys.stderr)
    return 1 if bad else 0


def data_uri(path_or_bytes, mime=None):
    if isinstance(path_or_bytes, (str, Path)):
        p = Path(path_or_bytes)
        data = p.read_bytes()
        if mime is None:
            mime, _ = mimetypes.guess_type(p.name)
    else:
        data = path_or_bytes
    mime = mime or "image/png"
    return f"data:{mime};base64,{base64.b64encode(data).decode('ascii')}"


def http_json(method, url, body=None, headers=None, timeout=120):
    """JSON request → parsed JSON. Raises RuntimeError with the response
    body on HTTP errors so vendor messages reach the log."""
    hdrs = {"Accept": "application/json"}
    hdrs.update(headers or {})
    data = None
    if body is not None:
        hdrs["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return json.loads(raw.decode("utf-8")) if raw else {}
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = e.read().decode("utf-8", "replace")[:1200]
        except Exception:
            pass
        raise RuntimeError(f"HTTP {e.code} on {method} {url}: {detail}") from e


def http_download(url, out_path, timeout=300):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            with open(out_path, "wb") as f:
                shutil.copyfileobj(resp, f, 64 * 1024)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"download HTTP {e.code}: {e.reason} ({url[:80]})") from e


def with_retries(fn, log, what):
    delay = SUBMIT_BACKOFF
    last = None
    for attempt in range(SUBMIT_RETRIES):
        try:
            return fn()
        except RuntimeError as e:
            msg = str(e)
            last = e
            retryable = ("HTTP 429" in msg) or ("HTTP 5" in msg)
            if retryable and attempt < SUBMIT_RETRIES - 1:
                log(f"    {what}: {msg[:120]} — retry in {delay:.0f}s")
                time.sleep(delay)
                delay *= 2
                continue
            raise
    raise last


# ── Roster ──────────────────────────────────────────────────────────────────

REQUIRED_ENTRY_KEYS = ("slug", "kind", "name", "file", "prompt")


def load_roster(path=ROSTER_PATH):
    if not path.exists():
        sys.exit(f"roster not found: {path}")
    raw = path.read_text()
    try:
        data = json.loads(raw)
    except ValueError as ex:
        # (2026-12-22, "hero studio didn't start up") say WHY instead of a traceback
        if "<<<<<<<" in raw or ">>>>>>>" in raw:
            sys.exit(f"Hero Studio cannot start: {rel(path)} is half-merged (the last git pull stopped in a conflict). "
                     f"Send Claude the output of:  git status --short | head -20")
        sys.exit(f"Hero Studio cannot start: {rel(path)} is not readable JSON ({ex}). "
                 f"Send Claude the output of:  git status --short | head -20")
    entries = data.get("entries")
    if not isinstance(entries, list) or not entries:
        sys.exit("roster has no 'entries' list")
    seen_slugs, seen_files = set(), {}
    for i, e in enumerate(entries):
        for k in REQUIRED_ENTRY_KEYS:
            if not e.get(k):
                sys.exit(f"roster entry #{i} missing '{k}': {json.dumps(e)[:120]}")
        if e["kind"] not in OUT_DIRS:
            sys.exit(f"roster entry {e['slug']}: kind {e['kind']!r} not in {sorted(OUT_DIRS)}")
        if e["slug"] in seen_slugs:
            sys.exit(f"roster: duplicate slug {e['slug']!r}")
        seen_slugs.add(e["slug"])
        key = (e["kind"], e["file"])
        if key in seen_files:
            sys.exit(f"roster: {e['slug']} and {seen_files[key]} both target {e['kind']}/{e['file']}")
        seen_files[key] = e["slug"]
        if e["kind"] == "art":
            if not e["file"].endswith(".png"):
                sys.exit(f"roster entry {e['slug']}: an art file must end in .png")
            rows = e.get("apply")
            if not isinstance(rows, list):      # a picture that hangs nowhere at the moment: twice on 2026-12-24 one such entry kept the whole Studio from opening
                rows = e["apply"] = []
            for r in rows:
                ok = (isinstance(r, dict) and r.get("locale") and isinstance(r.get("center"), list) and len(r["center"]) == 3
                      and isinstance(r.get("size"), list) and len(r["size"]) == 2 and r.get("facing") in ART_FACINGS)
                if not ok:
                    sys.exit(f"roster entry {e['slug']}: apply rows need locale, center [x,y,z], size [w,h], facing in {ART_FACINGS}")
        elif e["kind"] == "scene2d":
            if not SCENE2D_FILE.match(e["file"]):
                sys.exit(f"roster entry {e['slug']}: a scene2d file is backgrounds/<stem>.jpg, cg/<stem>.jpg "
                         f"or vn/plates/chapter_v<N>_<chapter key>.jpg")
        elif not e["file"].endswith(".glb"):
            sys.exit(f"roster entry {e['slug']}: file must end in .glb")
        e.setdefault("vol", [])
        e.setdefault("keys", [e["slug"]])
        if e["kind"] == "art":
            # (2026-10-13, the Deck: "the hero tool description for 2D items
            # needs their 2D dimensions or it doesn't work") — the picture is
            # stretched onto a w x h quad in the game, so its aspect comes from
            # the surface, never a default
            w, h = art_size(e)
            e["size"] = [w, h]
            e["aspect"] = art_aspect(w, h)
        e.setdefault("aspect", {"prop": "1:1", "art": "4:3", "scene2d": "16:9"}.get(e["kind"], "3:4"))
        e.setdefault("pose", None if e["kind"] in ("prop", "art", "scene2d") else "a-pose")
        if e["kind"] == "prop" and e.get("tier") not in (None,) + PROP_TIERS:
            sys.exit(f"roster entry {e['slug']}: tier must be one of {PROP_TIERS}")
        e.setdefault("texture_prompt", "")
        e.setdefault("tag", "")
        e.setdefault("canon", [])
        if not isinstance(e["canon"], list):
            sys.exit(f"roster entry {e['slug']}: canon must be a list of {{src, text}}")
        e.setdefault("base", None)               # a LOOK: another age or costume of the hero `base` (2026-09-26)
        e.setdefault("look", None)
        e.setdefault("looks", [])
        e.setdefault("notes", "")
    slugs = {e["slug"]: e for e in entries}
    for e in entries:
        if e["base"]:
            if e["base"] not in slugs:
                sys.exit(f"roster entry {e['slug']}: base {e['base']!r} is not a roster slug")
            if slugs[e["base"]]["kind"] != e["kind"]:
                sys.exit(f"roster entry {e['slug']}: base {e['base']!r} is a different kind")
            if not isinstance(e["look"], dict) or not e["look"].get("label"):
                sys.exit(f"roster entry {e['slug']}: a look needs look.label")
        for s in e["looks"]:
            if s not in slugs or slugs[s].get("base") != e["slug"]:
                sys.exit(f"roster entry {e['slug']}: looks lists {s!r}, which is not a look of it")
    data.setdefault("style", {})
    data.setdefault("defaults", {})
    return data


def select_entries(roster, selectors):
    entries = roster["entries"]
    if not selectors or "all" in selectors:
        return list(entries)
    out = []
    for e in entries:
        for s in selectors:
            s = s.strip()
            if s in OUT_DIRS and e["kind"] == s:
                out.append(e); break
            if re.fullmatch(r"vol\d+", s) and int(s[3:]) in e["vol"]:
                out.append(e); break
            if fnmatch.fnmatch(e["slug"], s) or fnmatch.fnmatch(e["file"], s):
                out.append(e); break
    return out


def entry_dir(entry):
    return CONCEPT_ROOT / entry["slug"]


def entry_out_path(entry):
    if entry["kind"] == "art":
        # the installed picture keeps its source's format (a provider may hand back a JPEG)
        stem = OUT_DIRS["art"] / Path(entry["file"]).stem
        for ext in ART_EXTS:
            if stem.with_suffix(ext).exists():
                return stem.with_suffix(ext)
    return OUT_DIRS[entry["kind"]] / entry["file"]


# ART IMPORT (2026-10-14, the user: "optimize and minimize file size as
# needed for game size and performance"). The generated pictures arrive at
# 1-2k pixels whatever the object — a 16 cm ATM screen the same as a 2 m
# mural — and Godot imports a runtime-loaded PNG LOSSLESS (no 3D use is
# detected), ~16 MB of video memory for a 2048² picture. Each installed
# picture gets an .import beside it: VRAM-compressed (BPTC/S3TC, what the
# Deck's GPU samples natively), mipmapped (no shimmer on far signs), and
# capped at the pixels its surface can show: ART_PX_PER_M of its long side,
# between ART_PX_MIN and ART_PX_MAX. The full-size original stays on Drive.
ART_PX_PER_M = 1200
ART_PX_MIN = 256
ART_PX_MAX = 2048
# (2026-10-14, the user: "if images are useful for close-ups of meta-texts
# or things that add personality to the world, they can be kept large, if
# we expand the visual novel to include moments to look closer at these
# things for quiet/introspective moments away from dialogue.") An entry
# marked `inspect` (letters, flyers, photos, paintings, maps, boards — and
# whatever the prose describes) keeps its full resolution, up to this:
ART_PX_INSPECT = 4096


def art_size_limit(entry):
    if entry.get("inspect"):
        return ART_PX_INSPECT
    w, h = art_size(entry)
    px = int(max(w, h) * ART_PX_PER_M)
    if entry.get("fit") == "tile":
        # a repeated section covers only one tile's width of the band
        ratio = max(w, h) / max(min(w, h), 1e-3)
        px = int(min(w, h) * ART_PX_PER_M * min(ratio, 21 / 9))
    px = max(ART_PX_MIN, min(ART_PX_MAX, px))
    return (px + 63) // 64 * 64


def art_import_settings(entry, path, log=print):
    """Write <picture>.import so Godot imports it compressed and capped.
    The file has no [remap] path yet, so the editor (or --import) reimports
    it with these settings on its next scan."""
    path = Path(path)
    limit = art_size_limit(entry)
    imp = path.with_name(path.name + ".import")
    want = f"process/size_limit={limit}"
    if imp.exists():
        old = imp.read_text()
        if want in old and "compress/mode=2" in old and "mipmaps/generate=true" in old:
            return limit
    res = "res://" + str(path.relative_to(REPO)).replace(os.sep, "/")
    imp.write_text("\n".join([
        "[remap]", "", 'importer="texture"', 'type="CompressedTexture2D"', "",
        "[deps]", "", f'source_file="{res}"', "",
        "[params]", "",
        "compress/mode=2", "compress/high_quality=true", "compress/lossy_quality=0.8",
        "compress/hdr_compression=1", "compress/normal_map=0", "compress/channel_pack=0",
        "mipmaps/generate=true", "mipmaps/limit=-1", "roughness/mode=0", 'roughness/src_normal=""',
        "process/fix_alpha_border=true", "process/premult_alpha=false", "process/normal_map_invert_y=false",
        "process/hdr_as_srgb=false", "process/hdr_clamp_exposure=false", want, "detect_3d/compress_to=0", ""]))
    log(f"  art · {entry['slug']} · import: VRAM-compressed, mipmapped, ≤ {limit} px")
    return limit


def cmd_art_optimize(args):
    """Give every installed hero-art picture its import settings; report sizes."""
    roster = load_roster()
    n, src_bytes, est_vram = 0, 0, 0
    for e in roster["entries"]:
        if e.get("kind") != "art":
            continue
        stem = OUT_DIRS["art"] / Path(e["file"]).stem
        f = next((stem.with_suffix(x) for x in ART_EXTS if stem.with_suffix(x).exists()), None)
        if f is None:
            continue
        lim = art_import_settings(e, f, log=(lambda *a: None))
        w, h = art_size(e)
        a = min(w, h) / max(w, h, 1e-3)
        est_vram += int(lim * lim * a * 1.0 * 1.33)      # BPTC: 1 byte/px, + mips
        src_bytes += f.stat().st_size
        n += 1
    maps = 0
    for e in roster["entries"]:
        if budget_class(e) and entry_out_path(e).exists():
            maps += model_texture_settings(entry_out_path(e), budget_class(e), log=(lambda *a: None))
    if maps:
        print(f"{maps} model texture(s) set to VRAM-compressed and capped (heroes, demons, props)")
    print(f"{n} installed picture(s): {src_bytes / 1e6:.1f} MB of originals → about "
          f"{est_vram / 1e6:.1f} MB compressed in the game (all of them; a room loads only its own).")
    print("Now let Godot re-import them: open the project in the editor once, or run "
          "bash godot/tools/reimport_models.sh")
    return 0


# ── SLIM (2026-10-16 · perf draft 2) ────────────────────────────────────────
# The user: "do a quick assessment how well game is handling graphical load
# … how much it can be optimized/expanded with new content", then "Go ahead".
# PerfProbe found the hero models the install-size and memory risk: median
# 40 MB and 643k triangles, two 4096² maps each — ~180 more at that rate is
# ~7 GB. Every model Hero Studio installs now goes through Blender
# (tools/blender/slim_model.py) to a budget; the untouched original stays in
# <kind dir>/_full/ (on the Drive, gitignored, .gdignore'd so Godot neither
# imports nor ships it). `meshy_pipeline.py slim` does the ones on disk.
# (2026-10-27) MODEL BUDGETS — the roster's `budgets` is the one source (the
# page reads it too): a CLASS per entry, hero / demon by kind, a prop by its
# `tier`. `meshy` is what Meshy is asked for, `slim` what is installed. The
# table below is the fallback when the roster has none; "prop" stays as the
# medium class for anything that still names the kind.
BUDGETS_FALLBACK = {
    "hero": {"meshy": {"model_type": "standard", "texture_resolution": "4k", "pbr": True},
             "slim": {"tris": 120000, "tex": 2048, "tex_small": 1024}},
    "demon": {"meshy": {"model_type": "standard", "texture_resolution": "4k", "pbr": True},
              "slim": {"tris": 120000, "tex": 2048, "tex_small": 1024}},
    "prop_small": {"meshy": {"model_type": "smart-topology", "polycount": 4000, "texture_resolution": "2k", "pbr": False},
                   "slim": {"tris": 4000, "tex": 1024, "tex_small": 512}},
    "prop_medium": {"meshy": {"model_type": "smart-topology", "polycount": 10000, "texture_resolution": "2k", "pbr": False},
                    "slim": {"tris": 10000, "tex": 1024, "tex_small": 512}},
    "prop_large": {"meshy": {"model_type": "smart-topology", "polycount": 15000, "texture_resolution": "2k", "pbr": True},
                   "slim": {"tris": 15000, "tex": 1024, "tex_small": 512}},
}
PROP_TIERS = ("small", "medium", "large")


def _load_budgets(path=None):
    try:
        b = json.loads(Path(path or ROSTER_PATH).read_text()).get("budgets") or {}
    except (OSError, ValueError):
        b = {}
    out = {k: dict(v) for k, v in BUDGETS_FALLBACK.items()}
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(v.get("slim"), dict):
            out[k] = v
    out.setdefault("prop", out["prop_medium"])
    return out


BUDGETS = _load_budgets()
SLIM_BUDGET = {k: v["slim"] for k, v in BUDGETS.items()}


def budget_class(entry):
    """hero / demon by kind; a prop by its tier (medium when unset); None for
    pictures (art, scene2d: no model)."""
    kind = entry.get("kind")
    if kind == "prop":
        t = entry.get("tier") or "medium"
        return "prop_" + (t if t in PROP_TIERS else "medium")
    return kind if kind in SLIM_BUDGET else None


# What a model costs, by its class — an ESTIMATE until it is installed (then
# `budget` measures the file). Mirrored in hero_uploader/index.html
# (budgetEstimate). VRAM: Godot's VRAM-compressed import, S3TC on the Deck —
# base colour and metallic/roughness DXT1 (0.5 B/px), the normal map BC5
# (1 B/px), mipmaps +1/3; the mesh ~30 B a triangle.
# GLB / Drive — MEASURED 2026-10-27 on the first Hero Studio models made at
# the budgets (comic_figure_3 small 0.50 MB, crow medium 0.78, peugeot_505
# 1.07; seven slimmed heroes 4.4-5.7 MB, median 5.2): slim's JPEG maps
# ~0.17 B/px at 1024 px, ~0.09 at 2048; the mesh ~60 B a triangle in a prop
# (61-79 measured), ~37 in a 120k hero (33-42). Drive originals: a low-poly
# 2k Meshy prop 4.2-4.6 MB (~1 B per generated texel + ~20 B a triangle); a
# standard 4k hero median ~48 MB (32-106).
def budget_estimate(cls):
    b = BUDGETS.get(cls)
    if not b:
        return None
    sl, me = b["slim"], b.get("meshy", {})
    pbr = bool(me.get("pbr"))
    t, ts, tris = sl["tex"], sl["tex_small"], sl["tris"]
    mip = 4.0 / 3.0
    jpg = lambda side: side * side * (0.17 if side <= 1024 else 0.09)
    bpt = 60 if tris <= 20000 else 37
    vram = t * t * 0.5 * mip + tris * 30
    glb = jpg(t) + tris * bpt
    if pbr:
        vram += t * t * 1.0 * mip + ts * ts * 0.5 * mip
        glb += jpg(t) + jpg(ts)
    gen = {"2k": 2048, "4k": 4096, "8k": 8192}.get(me.get("texture_resolution", "2k"), 2048)
    if me.get("model_type") == "standard":
        full = 48e6
    else:
        full = gen * gen * (1.0 + (1.5 if pbr else 0)) + int(me.get("polycount", 10000)) * 20
    return {"vram": vram, "disk": glb + vram + tris * bpt, "glb": glb, "full": full, "maps": 3 if pbr else 1}
SLIM_SCRIPT = TOOLS / "blender" / "slim_model.py"


def find_blender():
    """Blender the way tools/blender/run_cathedral.sh finds it on the Deck
    (BLENDER_BIN first). Returns an argv prefix, or None."""
    import shutil as _sh
    import subprocess
    env = os.environ.get("BLENDER_BIN", "").strip()
    if env:
        return env.split()
    home = Path.home()
    for c in [home / ".local/share/Steam/steamapps/common/Blender/blender",
              home / ".steam/steam/steamapps/common/Blender/blender",
              Path("/run/media/mmcblk0p1/steamapps/common/Blender/blender"),
              Path("/run/media/deck/SDCARD/steamapps/common/Blender/blender")]:
        if c.exists() and os.access(c, os.X_OK):
            return [str(c)]
    if _sh.which("flatpak"):
        r = subprocess.run(["flatpak", "list", "--app"], capture_output=True, text=True)
        if "org.blender.Blender" in (r.stdout or ""):
            return ["flatpak", "run", "org.blender.Blender"]
    for c in sorted((home / "Downloads").glob("[bB]lender-*.AppImage")):
        if os.access(c, os.X_OK):
            return [str(c)]
    b = _sh.which("blender")
    return [b] if b else None


def glb_budget(path):
    """(triangles, largest image side) of a GLB, read from its header —
    no Blender needed. (0, 0) when the file cannot be read."""
    import struct
    try:
        b = Path(path).read_bytes()
        ln = struct.unpack_from("<I", b, 12)[0]
        j = json.loads(b[20:20 + ln])
    except (OSError, ValueError, struct.error):
        return 0, 0
    acc = j.get("accessors", [])
    tris = 0
    for m in j.get("meshes", []):
        for pr in m.get("primitives", []):
            a = pr.get("indices", pr.get("attributes", {}).get("POSITION"))
            if a is not None:
                tris += acc[a]["count"] // 3
    side = 0
    bin_at = 20 + ln + 8
    for im in j.get("images", []):
        bv = j["bufferViews"][im["bufferView"]] if "bufferView" in im else None
        if bv is None:
            continue
        d = b[bin_at + bv.get("byteOffset", 0): bin_at + bv.get("byteOffset", 0) + min(bv["byteLength"], 1 << 16)]
        if d[:4] == b"\x89PNG":
            w, h = struct.unpack(">II", d[16:24])
            side = max(side, w, h)
            continue
        i = 2
        while i + 9 < len(d) and d[i] == 0xFF:
            mk = d[i + 1]
            seg = struct.unpack(">H", d[i + 2:i + 4])[0]
            if mk in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", d[i + 5:i + 9])
                side = max(side, w, h)
                break
            i += 2 + seg
    return tris, side


def _glb_json(path):
    import struct
    try:
        b = Path(path).read_bytes()
        return json.loads(b[20:20 + struct.unpack_from("<I", b, 12)[0]])
    except (OSError, ValueError, struct.error):
        return None


def glb_pictures(path):
    """The pictures a GLB carries: [(index, map file name, bytes)], the map
    file named as Godot extracts it beside the GLB (<stem>_<image name or
    index>.jpg / .png). [] when the file is unreadable or carries none."""
    import struct
    path = Path(path)
    try:
        b = path.read_bytes()
        if b[:4] != b"glTF":
            return []
        jl = struct.unpack_from("<I", b, 12)[0]
        j = json.loads(b[20:20 + jl])
        off = 20 + jl
        bl = struct.unpack_from("<I", b, off)[0]
        binc = b[off + 8:off + 8 + bl]
    except (OSError, ValueError, struct.error):
        return []
    out = []
    views = j.get("bufferViews", [])
    for i, im in enumerate(j.get("images", [])):
        mime = im.get("mimeType") or ""
        ext = "png" if "png" in mime else "jpg" if "jpeg" in mime or "jpg" in mime else None
        bv = im.get("bufferView")
        name = im.get("name") or str(i)
        if ext is None or not isinstance(bv, int) or bv >= len(views) or not re.fullmatch(r"[A-Za-z0-9_\-]+", name):
            continue
        v = views[bv]
        o = int(v.get("byteOffset", 0))
        out.append((i, f"{path.stem}_{name}.{ext}", binc[o:o + int(v["byteLength"])]))
    return out


def sync_model_maps(glb, log=print):
    """Make the map files beside `glb` the GLB's OWN pictures (2026-12-22).

    Godot paints a model with the maps it extracted beside the GLB, and it
    only ever extracts them once: an extracted map whose .import carries no
    md5 of its own (every .import this pipeline wrote, and every one Godot
    writes for a picture that arrived by drive-pull) is never overwritten
    again. So a re-cut, a re-generated model or a pulled one kept the FIRST
    maps it was given — measured in Godot 4.6: a re-cut GLB with a red-tinted
    colour map re-imported, and the game still showed the old map. A model
    re-made from a new original (Sam, 2026-12-15) then wore the old model's
    pictures on its new texture layout: white, grey, or scrambled. The map
    files are written from the GLB's own bytes (the same bytes Godot writes
    when it extracts), so what the model carries is what the game shows.
    Returns how many files it rewrote."""
    wrote = 0
    # (2026-12-22) first the GLB itself: a JPEG in it with an ICC colour
    # profile (every one the Steam Machine's Blender writes) is one Godot 4.6
    # cannot decode, and the model imports WHITE. Dropped losslessly (jpeg_clean).
    try:
        import jpeg_clean
        fixed = jpeg_clean.clean_glb(glb)
    except ImportError:
        fixed = 0
    if fixed:
        log(f"    maps · {Path(glb).name}: {fixed} picture(s) in it had a colour profile Godot cannot read — removed")
        wrote += fixed
    for _i, fname, data in glb_pictures(glb):
        mp = Path(glb).parent / fname
        try:
            if mp.exists() and mp.read_bytes() == data:
                continue
            tmp = mp.with_name(mp.name + ".part")
            tmp.write_bytes(data)
            os.replace(tmp, mp)
            wrote += 1
        except OSError as ex:
            log(f"    maps · {fname}: not written ({ex})")
    if wrote > fixed:
        log(f"    maps · {Path(glb).name}: {wrote - fixed} map file(s) were not the model's own pictures — rewritten from the GLB")
    if wrote:
        try:
            (REPO / ".godot").mkdir(exist_ok=True)
            (REPO / ".godot" / "models_changed").touch()
        except OSError:
            pass
    return wrote


def model_texture_settings(glb, kind, log=print):
    # `kind` is a budget CLASS (budget_class(entry)); a bare kind still works
    """Write the .import of every texture Godot extracts from `glb`
    (<stem>_<image name or index>.<ext>, beside it): VRAM-compressed,
    mipmapped, capped at the kind's budget, the normal map as a normal map.
    (2026-10-16: PerfProbe found alberto's four maps loading UNCOMPRESSED —
    175.7 MB of video memory for one character; Godot's own default is
    lossless until the editor happens to notice a 3D use.) Only for maps
    Godot has already extracted — run after an import. Returns how many
    files it wrote."""
    glb = Path(glb).resolve()
    sync_model_maps(glb, log=log)
    budget = SLIM_BUDGET.get(kind)
    j = _glb_json(glb)
    if budget is None or not j:
        return 0
    tex = j.get("textures", [])

    def img_of(ref):
        ti = (ref or {}).get("index")
        return tex[ti].get("source") if isinstance(ti, int) and ti < len(tex) else None

    role = {}
    for m in j.get("materials", []):
        pbr = m.get("pbrMetallicRoughness", {})
        for i in (img_of(pbr.get("baseColorTexture")),):
            if i is not None:
                role[i] = "big"
        i = img_of(m.get("normalTexture"))
        if i is not None:
            role[i] = "normal"
    wrote = 0
    for i, im in enumerate(j.get("images", [])):
        ext = "png" if "png" in (im.get("mimeType") or "") else "jpg"
        name = im.get("name") or str(i)
        path = glb.parent / f"{glb.stem}_{name}.{ext}"
        if not path.exists():
            # Godot has not extracted it yet — and an .import written first
            # makes Godot skip the extraction and load the map UNCOMPRESSED
            # (tested 2026-10-16). The next art-optimize / slim run sets it.
            continue
        r = role.get(i, "small")
        limit = budget["tex_small"] if r == "small" else budget["tex"]
        nm = 1 if r == "normal" else 0
        want = [f"process/size_limit={limit}", "compress/mode=2", f"compress/normal_map={nm}"]
        imp = path.with_name(path.name + ".import")
        old = imp.read_text(errors="replace") if imp.exists() else ""
        # (2026-12-22) an md5 entry in generator_parameters is what lets
        # Godot's glTF import replace this map when the model changes; with
        # none it keeps the first one for good (see sync_model_maps). Any
        # value but the true one ("stale") makes the next import rewrite it
        # from the GLB and record the real one. The uid is kept, so the
        # model's imported scene still finds the texture by it.
        if old and all(w in old for w in want) and '"md5"' in old and "\nvalid=false" not in old:
            continue
        uid = re.search(r'^uid="(uid://[^"]+)"', old, re.M)
        res = "res://" + str(path.relative_to(REPO)).replace(os.sep, "/")
        imp.write_text("\n".join([
            "[remap]", "", 'importer="texture"', 'type="CompressedTexture2D"']
            + ([f'uid="{uid.group(1)}"'] if uid else [])
            + ['generator_parameters={"md5": "stale"}', "",
            "[deps]", "", f'source_file="{res}"', "",
            "[params]", "",
            "compress/mode=2", "compress/high_quality=false", "compress/lossy_quality=0.8",
            "compress/hdr_compression=1", f"compress/normal_map={nm}", "compress/channel_pack=0",
            "mipmaps/generate=true", "mipmaps/limit=-1", "roughness/mode=0", 'roughness/src_normal=""',
            "process/fix_alpha_border=true", "process/premult_alpha=false", "process/normal_map_invert_y=false",
            "process/hdr_as_srgb=false", "process/hdr_clamp_exposure=false", f"process/size_limit={limit}",
            "detect_3d/compress_to=0", ""]))
        wrote += 1
    if wrote:
        log(f"    textures · {glb.name}: {wrote} map(s) set to VRAM-compressed, ≤ {budget['tex']} px")
    return wrote


def _fetch_full(full, log=print):
    """The untouched original of a slimmed model, fetched from the Drive when
    this machine does not have it (a checkout's drive-pull leaves _full/
    out). Returns True when `full` is there afterwards."""
    import subprocess
    full = Path(full)
    if full.exists():
        return True
    rc = _rclone()
    if not rc:
        return False
    full.parent.mkdir(parents=True, exist_ok=True)
    (full.parent / ".gdignore").touch()
    log(f"    slim · fetching the original {rel(full)} from the Drive …")
    try:
        # drive-read: Drive → this checkout (writes only a local file)
        subprocess.run([rc, "copyto", f"{DRIVE_REMOTE}/{rel(full)}", str(full)],
                       capture_output=True, text=True, timeout=3600)
    except (OSError, subprocess.SubprocessError):
        return False
    return full.exists() and full.stat().st_size > 0


def slim_glb(path, kind, log=print, force=False, fresh=False, free_seams=False):
    """Cut one installed model to SLIM_BUDGET[kind] (kind: a budget class,
    budget_class(entry); a bare kind still works); the original goes to
    _full/. fresh: `path` was just downloaded — it IS the new original and
    replaces any older one in _full/. force: re-slim from _full/ even when
    in budget. free_seams (`slim --rebuild`): skip the locked cut, go straight
    to slim_model's rebuild. Returns a dict (ok, skipped, tris_in/out,
    bytes_in/out, why).

    (2026-11-10) A model that is IN SHARDS (meshy_integrity) is never
    "already in budget": it is re-cut from its original, which is fetched
    from the Drive when this machine lacks it. A shattered file is never
    taken for an original, and a cut that comes out shattered is not
    installed. The riverboat sat in the game as 2,884 loose pieces for two
    weeks because the triangle count was all this function looked at."""
    import subprocess
    import meshy_integrity
    path = Path(path)
    budget = SLIM_BUDGET.get(kind)
    if budget is None or not path.exists():
        return {"ok": False, "why": "no budget for this kind" if budget is None else "no file"}
    tris, side = glb_budget(path)
    if fresh:
        force = False
    state = meshy_integrity.measure(path) or {}
    shards = bool(state.get("shattered")) and not fresh
    if shards:
        log(f"    slim · {path.name}: IN SHARDS ({state['tris']} triangles in {state['pieces']} loose pieces) — re-cutting from its original")
        force = True
    if not force and tris and tris <= budget["tris"] * 1.05 and side <= budget["tex"]:
        model_texture_settings(path, kind, log=log)
        return {"ok": True, "skipped": True, "why": f"already in budget ({tris} triangles, {side}px)"}
    # a model that would not cut and was left whole (see slim_model 2b): not cut again each run
    kept = path.parent / "_full" / (path.stem + ".kept.json")
    if not force and kept.exists():
        try:
            if int(json.loads(kept.read_text()).get("tris", -1)) == tris:
                model_texture_settings(path, kind, log=log)
                return {"ok": True, "skipped": True,
                        "why": f"kept whole at {tris} triangles (it does not cut to {budget['tris']} without breaking)"}
        except (OSError, ValueError):
            pass
    blender = find_blender()
    if not blender:
        log(f"    slim · {path.name}: no Blender found — left full size (install Blender from Steam, then run: "
            f"python3 godot/tools/meshy_pipeline.py slim)")
        return {"ok": False, "why": "no Blender"}
    full_dir = path.parent / "_full"
    full_dir.mkdir(exist_ok=True)
    (full_dir / ".gdignore").touch()
    full = full_dir / path.name
    # (2026-12-25) an original the Drive holds and this machine does not (FREE
    # SPACE cleared it, or another machine made it): the lighter model here must
    # never be taken for it, and saved over it
    held = not fresh and not full.exists() and rel(full) in space.manifest()
    if held or (not fresh and not full.exists() and (force or shards)):
        _fetch_full(full, log=log)
    if held and (not full.exists() or space.md5(full) != space.manifest()[rel(full)].get("md5")):
        return {"ok": False, "why": f"the original of {path.name} is on your Drive and could not be fetched whole just now — "
                                    f"nothing was cut; try again when the Drive answers"}
    if shards and not full.exists():
        return {"ok": False, "why": f"{path.name} is in shards and its original ({rel(full)}) is neither on this "
                                    f"machine nor reachable on the Drive — re-install the model from Hero Studio"}
    if fresh or not full.exists():
        import shutil as _sh
        _sh.copy2(path, full)
    tmp = path.with_suffix(".slim.glb")
    cmd = blender + ["-b", "--python", str(SLIM_SCRIPT), "--", str(full), str(tmp),
                     "--tris", str(budget["tris"]), "--tex", str(budget["tex"]),
                     "--tex-small", str(budget["tex_small"])] + (["--lock", "0"] if free_seams else [])
    log(f"    slim · {path.name}: {tris} triangles, {side}px maps → Blender …")
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200)
    except (OSError, subprocess.SubprocessError) as ex:
        return {"ok": False, "why": f"Blender did not run: {ex}"}
    line = next((ln for ln in (r.stdout or "").splitlines() if ln.startswith("SLIM ")), "")
    # the SLIM line is printed after the export finished; trust it and a
    # readable file over the exit code (a teardown crash comes after both)
    if not line or not tmp.exists() or glb_budget(tmp)[0] == 0:
        tmp.unlink(missing_ok=True)
        return {"ok": False, "why": "Blender failed: " + ((r.stderr or r.stdout or "")[-400:]).strip()}
    info = json.loads(line[5:])
    after = info.get("integrity") or meshy_integrity.measure(tmp) or {}
    if after.get("shattered"):
        tmp.unlink(missing_ok=True)
        return {"ok": False, "why": f"the cut came out in shards ({after.get('tris')} triangles in "
                                    f"{after.get('pieces')} loose pieces) — not installed; the file is as it was"}
    os.replace(tmp, path)
    # Godot plays a model from its import cache: tell the launcher
    # (tools/play.sh) to re-import before the next run
    try:
        (REPO / ".godot").mkdir(exist_ok=True)
        (REPO / ".godot" / "models_changed").touch()
    except OSError:
        pass
    rb = info.get("rebuilt")
    kept = full_dir / (path.stem + ".kept.json")
    if info.get("over_budget"):
        kept.write_text(json.dumps({"tris": info["tris_out"], "budget": budget["tris"]}) + "\n")
        log(f"    slim · {path.name}: KEPT WHOLE at {info['tris_out']} triangles — it does not cut to its budget of "
            f"{budget['tris']} without breaking. (`slim {path.stem} --rebuild` makes a budget-sized stand-in; it will not look the same.)")
    else:
        kept.unlink(missing_ok=True)
    log(f"    slim · {path.name}: {info['tris_in']} → {info['tris_out']} triangles, "
        f"{info['bytes_in'] / 1e6:.1f} → {info['bytes_out'] / 1e6:.1f} MB (original in {rel(full)})"
        + ((" · REBUILT: " + ("fused into one skin, " if rb.get("fused") else "") +
            "new texture coordinates, " + " + ".join(rb.get("baked", [])) + " baked from the original"
            + (" · left as cut: " + ", ".join(rb["kept_as_cut"]) if rb.get("kept_as_cut") else ""))
           if rb else ""))
    info.update(ok=True, skipped=False)
    _drop_stale_maps(path, log)
    model_texture_settings(path, kind, log=log)
    return info


def _drop_stale_maps(glb, log=print):
    """The maps Godot extracted from the full-size model (<stem>_0.jpg … or
    <stem>_Image_0.jpg …) that the slim one no longer names: left alone they
    stay imported — and exported — at 4096. Only digit / Image_<n> names and
    the rebuild's own Slim_<Map> names."""
    glb = Path(glb)
    j = _glb_json(glb) or {}
    keep = set()
    for i, im in enumerate(j.get("images", [])):
        keep.add(im.get("name") or str(i))
    dropped = 0
    for f in glb.parent.glob(f"{glb.stem}_*"):
        m = re.fullmatch(re.escape(glb.stem) + r"_((?:Image_)?\d+|Slim_[A-Za-z]+)\.(?:jpg|jpeg|png)(\.import)?", f.name)
        if m and m.group(1) not in keep:
            f.unlink()
            dropped += 1
    if dropped:
        log(f"    slim · {glb.name}: removed {dropped} stale full-size map file(s)")


def cmd_maps(roster, args):
    """Every installed model's extracted maps made its own pictures, and their
    import settings set (see sync_model_maps). Cheap: it reads each GLB once
    and writes only what differs, so tools/play.sh runs it before each game."""
    sel = set(args.slugs or [])
    quiet = bool(getattr(args, "quiet", False))
    models = fixed = 0
    say = (lambda *_a, **_k: None) if quiet else print
    for e in roster["entries"]:
        kind = budget_class(e)
        if not kind or (sel and e["slug"] not in sel):
            continue
        out = entry_out_path(e)
        if not out.exists():
            continue
        models += 1
        n = sync_model_maps(out, log=print)
        model_texture_settings(out, kind, log=say)
        fixed += 1 if n else 0
    # (2026-12-22) every other JPEG the game reads (music sleeves, hero art,
    # panels): one with an ICC profile does not import at all (valid=false)
    pics = []
    try:
        import jpeg_clean
        pics = jpeg_clean.clean_tree(str(REPO / "assets"))
    except ImportError:
        pass
    if pics:
        print(f"maps · {len(pics)} picture(s) had a colour profile Godot cannot read — removed (the game re-imports them)")
        try:
            (REPO / ".godot").mkdir(exist_ok=True)
            (REPO / ".godot" / "models_changed").touch()
        except OSError:
            pass
    if fixed or not quiet:
        print(f"maps · {models} model(s) read · {fixed} wore pictures that were not their own or that Godot cannot read — fixed; "
              + ("the game re-imports them before it starts (tools/play.sh)" if fixed else "nothing to do"))
    return 0


def cmd_slim(args):
    """Slim every installed hero / demon / prop model that is over budget."""
    roster = load_roster()
    sel = set(args.slugs or [])
    done = skipped = failed = 0
    before = after = 0
    released = []
    for e in roster["entries"]:
        kind = budget_class(e)
        if not kind or (sel and e["slug"] not in sel):
            continue
        out = entry_out_path(e)
        if not out.exists():
            continue
        b0 = out.stat().st_size
        res = slim_glb(out, kind, force=args.force or args.free_seams, free_seams=args.free_seams)
        model_texture_settings(out, kind)
        if res.get("skipped"):
            skipped += 1
        elif res.get("ok"):
            done += 1
            if res.get("rebuilt"):
                released.append(e["slug"])
            before += b0
            after += out.stat().st_size
        else:
            failed += 1
            print(f"  {e['slug']}: {res.get('why')}")
            if res.get("why") == "no Blender":
                break
    print(f"slimmed {done} model(s) ({before / 1e6:.0f} → {after / 1e6:.0f} MB), {skipped} already in budget, {failed} failed")
    if released:
        print(f"rebuilt (new texture coordinates, maps baked from the original) — look these over in the game: {', '.join(released)}")
    if done:
        print("Godot re-imports them the next time the project opens in the editor, and `bash godot/tools/play.sh` "
              "re-imports before it starts the game (or: bash godot/tools/reimport_models.sh). "
              "Then SAVE in Hero Studio puts the slim models and the _full/ originals on the Drive.")
    return 1 if failed else 0


def install_art(entry, opts, log=print):
    """ART: the chosen front image IS the deliverable — copy it to
    assets/art/hero/<stem>.<ext>, dropping any other format of the same stem."""
    src = Path(opts["image"]) if opts.get("image") else chosen_view_path(entry, "front")
    if src is None:
        cands = candidates_for(entry, "front")
        src = cands[0] if cands else None
    stem = OUT_DIRS["art"] / Path(entry["file"]).stem
    if src is None or not Path(src).exists():
        if opts.get("dry_run"):
            log(f"  art · {entry['slug']} · [DRY] would install the chosen front image → {rel(stem.with_suffix('.png'))}")
            return None
        raise FileNotFoundError(f"{entry['slug']}: no image yet — generate one first")
    src = Path(src)
    dst = stem.with_suffix(src.suffix.lower() if src.suffix.lower() in ART_EXTS else ".png")
    if opts.get("dry_run"):
        log(f"  art · {entry['slug']} · [DRY] would install {rel(src)} → {rel(dst)}")
        return None
    dst.parent.mkdir(parents=True, exist_ok=True)
    for ext in ART_EXTS:
        old = stem.with_suffix(ext)
        if old.exists() and old != dst:
            old.unlink()
    shutil.copyfile(src, dst)
    art_import_settings(entry, dst, log=log)
    surfaces = ", ".join(f"{r['locale']} ({r.get('label', r['facing'])})" for r in entry.get("apply", []))
    log(f"  art · {entry['slug']} · installed {rel(dst)} → laid on: {surfaces}")
    append_manifest({"at": now_iso(), "stage": "art", "slug": entry["slug"], "kind": "art",
                     "input": rel(src), "output": rel(dst)})
    return dst


def _to_jpeg(src, dst, max_w, quality):
    """src → dst as a JPEG no wider than max_w; returns (w, h). Pillow when
    it is installed, else Blender (the Deck's system Python has no Pillow;
    Blender is already the slim step's tool)."""
    try:
        from PIL import Image
    except ImportError:
        Image = None
    if Image is not None:
        im = Image.open(src).convert("RGB")
        if im.width > max_w:
            im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
        im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True)
        return im.width, im.height
    import subprocess
    blender = find_blender()
    if not blender:
        raise RuntimeError("installing a picture needs Pillow (pip install pillow) or Blender (BLENDER_BIN)")
    # (2026-10-17) the Deck's first plates failed here with an empty error:
    # the script's print died unflushed in os._exit, so its size line never
    # reached us. Flush, and read the size from the JPEG itself anyway.
    # save_render applies the scene's view transform: 'Standard' keeps the
    # generated colours as they are (the default would grade them).
    script = (
        "import bpy, sys, os\n"
        "a = sys.argv[sys.argv.index('--') + 1:]\n"
        "im = bpy.data.images.load(a[0])\n"
        "w, h = im.size\n"
        "mw = int(a[2])\n"
        "if w > mw:\n"
        "    im.scale(mw, round(h * mw / w))\n"
        "sc = bpy.context.scene\n"
        "sc.view_settings.view_transform = 'Standard'\n"
        "sc.view_settings.look = 'None'\n"
        "sc.render.image_settings.file_format = 'JPEG'\n"
        "sc.render.image_settings.color_mode = 'RGB'\n"
        "sc.render.image_settings.quality = int(a[3])\n"
        "im.save_render(a[1], scene=sc)\n"
        "print('JPEG', im.size[0], im.size[1], flush=True)\n"
        "sys.stdout.flush()\n"
        "os._exit(0)\n")
    if dst.exists():
        dst.unlink()
    r = subprocess.run(blender + ["-b", "--factory-startup", "--python-expr", script, "--",
                                  str(src), str(dst), str(max_w), str(quality)],
                       capture_output=True, text=True, timeout=300)
    size = _jpeg_size(dst) if dst.exists() else None
    if size is None:
        m = re.search(r"^JPEG (\d+) (\d+)$", r.stdout or "", re.M)
        size = (int(m.group(1)), int(m.group(2))) if m and dst.exists() else None
    if size is None:
        tail = ((r.stderr or "") + (r.stdout or "")).strip()[-600:] or f"(no output; exit code {r.returncode})"
        raise RuntimeError(f"Blender could not write {dst.name}: {tail}")
    # (2026-12-22) Blender's JPEG carries an ICC profile Godot 4.6 cannot
    # decode (the picture then never imports): dropped, losslessly
    try:
        import jpeg_clean
        jpeg_clean.clean_jpeg_file(dst)
    except ImportError:
        pass
    return size


def _jpeg_size(path):
    """(w, h) from a JPEG's SOF marker, or None."""
    try:
        b = Path(path).read_bytes()
    except OSError:
        return None
    if b[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(b):
        if b[i] != 0xFF:
            i += 1
            continue
        mk = b[i + 1]
        if mk in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h = (b[i + 5] << 8) | b[i + 6]
            w = (b[i + 7] << 8) | b[i + 8]
            return (w, h)
        if mk in (0xD8, 0x01) or 0xD0 <= mk <= 0xD7:
            i += 2
            continue
        i += 2 + ((b[i + 2] << 8) | b[i + 3])
    return None


def install_scene2d(entry, opts, log=print):
    """SCENE2D: the chosen front image becomes the scene's picture — fitted
    to SCENE2D_MAX_W wide and saved as JPEG at the path the scene names
    (godot/assets/<file>). The full-size original stays in the entry's
    concept folder (Drive)."""
    src = Path(opts["image"]) if opts.get("image") else chosen_view_path(entry, "front")
    if src is None:
        cands = candidates_for(entry, "front")
        src = cands[0] if cands else None
    dst = OUT_DIRS["scene2d"] / entry["file"]
    if src is None or not Path(src).exists():
        if opts.get("dry_run"):
            log(f"  scene2d · {entry['slug']} · [DRY] would install the chosen front image → {rel(dst)}")
            return None
        raise FileNotFoundError(f"{entry['slug']}: no image yet — generate one first")
    if opts.get("dry_run"):
        log(f"  scene2d · {entry['slug']} · [DRY] would install {rel(Path(src))} → {rel(dst)}")
        return None
    dst.parent.mkdir(parents=True, exist_ok=True)
    w, h = _to_jpeg(Path(src), dst, SCENE2D_MAX_W, SCENE2D_QUALITY)
    log(f"  scene2d · {entry['slug']} · installed {rel(dst)} ({w}x{h}, "
        f"{dst.stat().st_size // 1024} KB) → {', '.join(entry.get('scenes') or []) or 'its scenes'}")
    append_manifest({"at": now_iso(), "stage": "scene2d", "slug": entry["slug"], "kind": "scene2d",
                     "input": rel(Path(src)), "output": rel(dst)})
    return dst


RUNWAY_PROMPT_BUDGET = 1000     # promptText hard cap (UTF-16 units)


def canon_text(entry, limit=None):
    """The story's own description: the entry's `canon` quotes joined, in
    order, optionally cut at a sentence boundary to fit `limit` chars."""
    quotes = [q["text"].strip() for q in (entry.get("canon") or []) if q.get("text", "").strip()]
    out = ""
    for q in quotes:
        cand = (out + " " + q).strip()
        if limit and len(cand) > limit:
            break
        out = cand
    if limit and not out and quotes:          # first quote alone is too long: hard-cut it
        out = quotes[0][:limit - 1].rsplit(" ", 1)[0] + "…"
    return out


def prompt_name(entry):
    """The subject's name as the image model reads it: `prompt_name` when the
    entry has one (a real person the text fictionalises is sent without the
    real name, so the generator draws the text's figure, not a likeness),
    else the Hero Studio label `name`."""
    return (entry.get("prompt_name") or entry["name"]).strip()


def setting_for(roster, entry):
    """Where the story around this subject is set, for the style preamble's
    {setting}: the entry's own `setting`, else the place its volumes share
    (defaults.setting_by_vol), else defaults.setting when they differ."""
    if entry.get("setting"):
        return entry["setting"].strip()
    d = roster.get("defaults") or {}
    by_vol = d.get("setting_by_vol") or {}
    found = {by_vol.get(str(v)) for v in (entry.get("vol") or [])}
    found.discard(None)
    if len(found) == 1:
        return found.pop()
    return d.get("setting", "America")


def styled(roster, entry, style):
    return style.replace("{name}", prompt_name(entry)).replace("{setting}", setting_for(roster, entry)).strip()


def description_for(roster, entry, budget=None):
    """What the image model is told the subject looks like.

    Canon quotes from the text come first and are the description when
    they exist. The hand-written `prompt` is a FALLBACK for entries the
    text never describes, unless prompt_mode is "append" (then it rides
    after the quotes as extra direction)."""
    mode = entry.get("prompt_mode") or roster["defaults"].get("prompt_mode", "fallback")
    canon = canon_text(entry, budget)
    prompt = (entry.get("prompt") or "").strip()
    if canon:
        who = prompt_name(entry)
        head = f"The story describes {who}{',' if ',' in who else ''} like this: "
        desc = head + canon
        if mode == "append" and prompt:
            desc += " Additional direction: " + prompt
        return desc
    return prompt


def art_size(entry):
    """An art entry's picture size in metres [w, h]: its own `size`, else the
    first surface it is laid on."""
    sz = entry.get("size") or (entry.get("apply") or [{}])[0].get("size") or [1.0, 1.0]
    return [round(float(sz[0]), 3), round(float(sz[1]), 3)]


def art_aspect(w, h):
    """The generator aspect nearest w:h (by ratio, in log space)."""
    import math
    want = math.log(max(w, 1e-3) / max(h, 1e-3))
    def r(a):
        x, y = a.split(":")
        return math.log(float(x) / float(y))
    return min(sorted(GOOGLE_ASPECTS), key=lambda a: abs(r(a) - want))


def art_size_text(entry):
    """The line that tells the image model the picture's real shape."""
    w, h = art_size(entry)
    shape = "landscape" if w > h * 1.05 else "portrait" if h > w * 1.05 else "square"
    def m(v):
        return f"{v * 100:.0f} cm" if v < 1.0 else f"{v:.2f} m"
    a = art_aspect(w, h)
    x, y = (float(v) for v in a.split(":"))
    ratio, img = w / max(h, 1e-3), x / y
    if entry.get("fit") != "tile" and (ratio > img * 1.15 or ratio < img / 1.15):
        # no generator frame is this shape: the game crops the middle band
        if ratio > img:
            pct = round(100 * img / ratio)
            band = f"a horizontal strip through the middle {pct}% of the image's height"
        else:
            pct = round(100 * ratio / img)
            band = f"a vertical strip through the middle {pct}% of the image's width"
        return (f"SIZE: the real object is {m(w)} wide by {m(h)} tall, narrower than this {a} image, "
                f"so the game shows only {band}. Put the whole design inside that strip; let the "
                f"background simply continue beyond it.")
    if ratio > img * 1.5:
        # wider than any generator frame: the game repeats it across the card
        n = round((w / max(h, 1e-3)) / (x / y))
        return (f"SIZE: the real object is a band {m(w)} wide by {m(h)} tall; this image is one "
                f"{a} section of it, repeated {n} times side by side in the game. Paint it so it "
                f"TILES SEAMLESSLY left to right (the left and right edges continue into each other), "
                f"with no single feature that would read as repeated.")
    return (f"SIZE: the real object is {m(w)} wide by {m(h)} tall — a {shape} picture, aspect "
            f"{a}. Compose for exactly this shape and scale (detail readable at "
            f"that size); the image's edges are the object's edges.")


def art_suffix(roster, entry, short=False):
    """The roster's closing line, and the words in the picture.

    (2026-10-27, the user: "getting upset with the 'no words legible' in
    prompts, that flies against what I asked for. I want a rich, detailed
    meta-text" — "Same with the brief one word or sentence or brief line of
    text on a full page, that's boring and not convincing.") Words that
    belong in the world are written out in full: `lettering` is the headline,
    spelled exactly; `text_body` is everything else on the surface, verbatim
    (the chapter's own words where it quotes the thing); without a body the
    model fills the surface the way a real one is filled. Only a character
    render (hero, demon) keeps the no-text line. `short`: Runway's 1000-char
    prompt — the body is cut at a line or sentence near 380 chars."""
    style = roster["style"]
    if entry["kind"] in ("hero", "demon"):
        return (style.get("suffix_hero") or style.get("suffix", "")).strip()
    suffix = style.get("suffix", "").strip()
    lettering = (entry.get("lettering") or "").strip()
    body = (entry.get("text_body") or "").strip()
    plate = entry["kind"] == "scene2d" and entry.get("role") == "plate"
    # (2026-12-23, the user: "image generations are doing a lot of the thing
    # where a sign is generated within or in the wrong spot a locale with it's
    # name" … "I was referring to signs inside a locale for a locale itself,
    # when it was just a residence and such" … "things that don't make sense")
    # A background or CG with no writing of its own named keeps the full,
    # rich world-text line, plus one rule: every word makes sense where it is,
    # and the place's own name is never a sign inside itself (the room above
    # the diner with a lit "The Missing Link / DINER" on its sill; an
    # apartment with "FOUNTAIN TERRACE" hung across its doorway). A stricter
    # draft (no names, no mottos, writing only where the text names it) came
    # back with no text at all — "it went too far".
    if (entry["kind"] == "scene2d" and entry.get("role") in ("bg", "cg")
            and not lettering and not body):
        words = (style.get("scene2d_words_short") if short else "") or style.get("scene2d_words", "")
        suffix = words.strip() or suffix
    if short and len(body) > 380:
        cut = max(body.rfind("\n", 0, 380), body.rfind(". ", 0, 380))
        body = body[:cut + 1 if cut > 120 else 380].rstrip() + " …"
    out = []
    if lettering:
        out.append(f"The main lettering reads exactly: {lettering}. Spell it exactly so.")
    if body:
        out.append("The rest of the writing on it, in full, readable, spelled exactly: " + body)
        if "[" in body:
            out.append("(A note in [square brackets] says where the writing sits; the brackets and the note "
                       "itself are not written on it.)")
    elif lettering and not plate:
        out.append("Around it, everything a real one carries is written too — fine print, dates, prices, "
                   "addresses, notes, page furniture — in real, readable English that fits it.")
    out.append(suffix)
    return " ".join(x for x in out if x)


def build_prompt(roster, entry, view="front", provider=None):
    """Description (canon quotes, else fallback prompt) + style preamble +
    view instruction. Runway's promptText is capped at 1000 chars, so for
    it the short preamble is used and the quotes are trimmed to fit."""
    style_key = entry["kind"]
    if entry["kind"] == "scene2d" and entry.get("role") == "plate":
        style_key = "plate"          # an endpaper, not a scene: its own preamble
    # an entry may name its own preamble (2026-10-27: Mackenzie over the BBS is a
    # glitched PERSON in the demons' folder, not one of the imps)
    if entry.get("style") and entry["style"] in roster["style"]:
        style_key = entry["style"]
    if provider == "runway":
        style = roster["style"].get(style_key + "_short") or roster["style"].get(style_key, "")
        style = styled(roster, entry, style)
        suffix = art_suffix(roster, entry, short=True)
        view_txt = _view_text(roster, view)
        fixed = len(style) + len(_role_text(roster, entry)) + len(_subject_text(roster, entry)) + len(suffix) + len(view_txt) + 8
        size_txt = art_size_text(entry) if entry["kind"] == "art" else ""
        fixed += len(size_txt) + 1
        desc = description_for(roster, entry, budget=max(200, RUNWAY_PROMPT_BUDGET - fixed))
        # the words ride ahead of the generic style: when the cap cuts, it cuts the style, not
        # what the picture must say (2026-10-27)
        parts = [desc, size_txt, suffix, style, _role_text(roster, entry), _subject_text(roster, entry), view_txt]
        return "\n".join(p for p in parts if p)[:RUNWAY_PROMPT_BUDGET]
    style = roster["style"].get(style_key, "")
    parts = [description_for(roster, entry), styled(roster, entry, style), _role_text(roster, entry),
             _subject_text(roster, entry), _refs_text(roster, entry)]
    if entry["kind"] == "art":
        parts.insert(1, art_size_text(entry))
    suffix = art_suffix(roster, entry)
    if suffix:
        parts.append(suffix)
    parts.append(_view_text(roster, view))
    return "\n".join(p for p in parts if p)


def _subject_text(roster, entry):
    """`subject: places` (2026-10-18: vol 7's plates kept drawing people the
    text only half describes, so they never matched the cast): the picture
    is the place and its objects, with no people in it. Any other subject
    reads style.subject_<name> — `crowd` (2026-12-23, Por Puesto: "full of
    life in motion and interrupted"): anonymous, blurred life passes through,
    and none of it is one of the story's people."""
    subject = entry.get("subject") or ""
    if not subject:
        return ""
    return roster["style"].get("subject_" + subject, "").strip()


def ref_entries(roster, entry):
    """The roster entries named in `refs` whose chosen front image exists:
    [(entry, path)]. A plate hands the image model the props' own concept
    art so the cedar bowl on the title page is the cedar bowl."""
    by_slug = {e["slug"]: e for e in roster["entries"]}
    out = []
    for slug in entry.get("refs") or []:
        e = by_slug.get(slug)
        p = chosen_view_path(e, "front") if e else None
        if p:
            out.append((e, p))
    return out


def _refs_text(roster, entry):
    got = ref_entries(roster, entry)[:3]
    if not got:
        return ""
    names = "; ".join(f"image {k + 1}: {e['name']}" for k, (e, _) in enumerate(got))
    # (2026-10-19) a CG's refs are mostly the CAST: the vol 1-4 CGs were made
    # from text alone and every face was a stranger's (Joan, Faust, Charlie…)
    if any(e.get("kind") in ("hero", "demon") for e, _ in got):
        return ("The reference images are the story's own people and things (" + names + "). Every person in the "
                "picture who is one of them is THAT person: the same face, age, build, skin, hair and, unless the "
                "text says otherwise, clothes. Draw them as the scene needs them (pose, angle, light), never as a "
                "copy of the reference's pose; anyone else in the picture is someone new.")
    return ("The reference images are the story's own objects (" + names + "). Where they appear in the picture, "
            "draw them to match the references exactly: the same shape, material, colour and wear.")


def _role_text(roster, entry):
    """A scene2d picture is a background or a CG: style.scene2d_<role>."""
    if entry["kind"] != "scene2d" or entry.get("role") == "plate":
        return ""
    return roster["style"].get("scene2d_" + (entry.get("role") or "bg"), "").strip()


def _view_text(roster, view):
    if view == "side":
        return roster["style"].get(
            "view_side",
            "Same subject, identical design, colors and details as the reference "
            "image, now seen from the left side in strict profile (90 degrees), "
            "same pose, same plain background, whole subject in frame.")
    if view == "back":
        return roster["style"].get(
            "view_back",
            "Same subject, identical design, colors and details as the reference "
            "image, now seen directly from behind (180 degrees), same pose, same "
            "plain background, whole subject in frame.")
    return ""


def texture_prompt_for(entry):
    """Meshy texture guidance (<= 600 chars): explicit texture_prompt, else
    the canon quotes, else the fallback prompt."""
    tp = (entry.get("texture_prompt") or "").strip() or canon_text(entry, 600) or entry["prompt"].strip()
    return tp[:600]


# ── Recovered models (2026-09-26) ───────────────────────────────────────────
# meshy_recover.py fetch-all pulls the account's finished tasks into
# concept/meshy/recovered/<task>.glb (+ <task>.png thumbnail) when the
# runner's own files are lost; the main page (header: "recovered · n") lets
# each be assigned to a roster entry, which is what these two do.

RECOVERED_DIR = CONCEPT_ROOT / "recovered"


def list_recovered():
    out = []
    if not RECOVERED_DIR.exists():
        return out
    for glb in sorted(RECOVERED_DIR.glob("*.glb"), key=lambda p: p.stat().st_mtime, reverse=True):
        png = glb.with_suffix(".png")
        out.append({"task_id": glb.stem, "glb": rel(glb), "size": glb.stat().st_size,
                    "thumb": ("/assets/concept/meshy/recovered/" + png.name) if png.exists() else None})
    return out


def assign_recovered(entry, task_id, overwrite=False):
    """Move recovered/<task>.glb to the entry's canonical GLB; file its
    thumbnail as a concept candidate and as front.png if none is chosen."""
    import shutil
    if not re.fullmatch(r"[0-9a-f-]{20,}", task_id or ""):
        raise ValueError("bad task id")
    src = RECOVERED_DIR / f"{task_id}.glb"
    if not src.exists():
        raise ValueError(f"{task_id} is not in recovered/ (run meshy_recover.py fetch-all)")
    out = entry_out_path(entry)
    if out.exists() and not overwrite:
        raise ValueError(f"{entry['slug']} already has {rel(out)} — tick overwrite to replace it")
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(src), str(out))
    slim_glb(out, budget_class(entry), fresh=True)
    thumb = RECOVERED_DIR / f"{task_id}.png"
    cand = None
    if thumb.exists():
        d = entry_dir(entry)
        d.mkdir(parents=True, exist_ok=True)
        cand = d / f"{entry['slug']}_front_meshy_recovered.png"
        shutil.copy2(str(thumb), str(cand))
        front = d / "front.png"
        if not front.exists():
            shutil.copy2(str(thumb), str(front))
        thumb.unlink()
    append_manifest({"at": now_iso(), "stage": "assign", "slug": entry["slug"], "kind": entry["kind"], "task_id": task_id, "glb": rel(out)})
    return {"ok": True, "slug": entry["slug"], "glb": rel(out), "candidate": rel(cand) if cand else None, "status": entry_status(entry)}


# ── Manifest ────────────────────────────────────────────────────────────────

_manifest_lock = threading.Lock()


def load_manifest():
    if MANIFEST_PATH.exists():
        try:
            data = json.loads(MANIFEST_PATH.read_text())
            if isinstance(data, list):
                return data
        except json.JSONDecodeError:
            pass
    return []


def append_manifest(entry):
    with _manifest_lock:
        m = load_manifest()
        m.append(entry)
        CONCEPT_ROOT.mkdir(parents=True, exist_ok=True)
        MANIFEST_PATH.write_text(json.dumps(m, indent=2) + "\n")


def rel(p):
    try:
        return str(Path(p).relative_to(REPO.parent))
    except ValueError:
        return str(p)


# ── Google provider ─────────────────────────────────────────────────────────

def google_generate(prompt, aspect, model, api_key, refs=(), count=1, log=print):
    """Return a list of PNG/JPEG byte blobs. `refs` = list of image paths
    used as reference (Gemini image models only)."""
    family = GOOGLE_MODELS.get(model)
    if family is None:
        raise ValueError(f"unknown Google model {model!r}; known: {sorted(GOOGLE_MODELS)}")
    headers = {"x-goog-api-key": api_key}
    images = []
    if family == "imagen":
        if refs:
            log("    note: Imagen ignores reference images (use a gemini-* model for multi-view)")
        url = f"{GOOGLE_BASE}/models/{model}:predict"
        body = {
            "instances": [{"prompt": prompt}],
            "parameters": {
                "sampleCount": max(1, min(4, count)),
                "aspectRatio": aspect,
                "personGeneration": "allow_adult",
            },
        }
        resp = with_retries(lambda: http_json("POST", url, body, headers), log, "imagen")
        for p in resp.get("predictions", []):
            b64 = p.get("bytesBase64Encoded")
            if b64:
                images.append((base64.b64decode(b64), p.get("mimeType", "image/png")))
        if not images:
            raise RuntimeError(f"Imagen returned no images: {json.dumps(resp)[:400]}")
        return images

    url = f"{GOOGLE_BASE}/models/{model}:generateContent"
    parts = []
    for r in refs:
        p = Path(r)
        mime, _ = mimetypes.guess_type(p.name)
        parts.append({"inlineData": {"mimeType": mime or "image/png",
                                     "data": base64.b64encode(p.read_bytes()).decode("ascii")}})
    parts.append({"text": prompt})
    body = {
        "contents": [{"role": "user", "parts": parts}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": aspect},
        },
    }
    for n in range(max(1, count)):
        resp = with_retries(lambda: http_json("POST", url, body, headers), log, "gemini")
        fb = resp.get("promptFeedback") or {}
        if fb.get("blockReason"):
            raise RuntimeError(f"Gemini blocked the prompt: {fb.get('blockReason')}")
        got = False
        for cand in resp.get("candidates", []):
            for part in (cand.get("content") or {}).get("parts", []):
                inline = part.get("inlineData")
                if inline and inline.get("data"):
                    images.append((base64.b64decode(inline["data"]),
                                   inline.get("mimeType", "image/png")))
                    got = True
        if not got:
            text = ""
            for cand in resp.get("candidates", []):
                for part in (cand.get("content") or {}).get("parts", []):
                    text += part.get("text", "")
                text += f" [finishReason={cand.get('finishReason')}]"
            raise RuntimeError(f"Gemini returned no image. {text[:400] or json.dumps(resp)[:400]}")
    return images


# ── Runway provider ─────────────────────────────────────────────────────────

def runway_ratio(model, aspect, explicit=None):
    if explicit:
        return explicit
    family = RUNWAY_MODELS.get(model)
    table = RUNWAY_RATIOS.get(family, RUNWAY_RATIOS["gen4"])
    if aspect not in table:
        raise ValueError(f"aspect {aspect!r} has no Runway ratio for {model}; "
                         f"use one of {sorted(table)} or pass --ratio")
    return table[aspect]


def _multipart(fields, files):
    """multipart/form-data body. files: [(field, filename, mime, bytes)]."""
    import uuid as _uuid
    boundary = "----mm" + _uuid.uuid4().hex
    out = []
    for k, v in fields.items():
        out += [f"--{boundary}\r\n".encode(),
                f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode(),
                str(v).encode("utf-8"), b"\r\n"]
    for field, fname, mime, blob in files:
        out += [f"--{boundary}\r\n".encode(),
                f'Content-Disposition: form-data; name="{field}"; filename="{fname}"\r\n'.encode(),
                f"Content-Type: {mime}\r\n\r\n".encode(), blob, b"\r\n"]
    out.append(f"--{boundary}--\r\n".encode())
    return b"".join(out), f"multipart/form-data; boundary={boundary}"


def _openai_post(path, api_key, body=None, multipart=None, timeout=300):
    """POST to the OpenAI API; JSON or multipart. Raises RuntimeError("HTTP n …")."""
    headers = {"Authorization": f"Bearer {api_key}", "Accept": "application/json"}
    if multipart is not None:
        data, ctype = multipart
    else:
        data, ctype = json.dumps(body).encode("utf-8"), "application/json"
    headers["Content-Type"] = ctype
    req = urllib.request.Request(f"{OPENAI_BASE}{path}", data=data, method="POST", headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = e.read().decode("utf-8", "replace")[:1200]
        except Exception:  # noqa: BLE001
            pass
        raise RuntimeError(f"HTTP {e.code} on POST {OPENAI_BASE}{path}: {detail}") from e


def _openai_explain(msg):
    low = msg.lower()
    if "http 403" in low and "verif" in low:
        return ("OpenAI refused: the organization must be verified to use GPT Image models — "
                "platform.openai.com/settings/organization/general. " + msg[-300:])
    if "moderation" in low or "safety system" in low:
        return "OpenAI's safety system refused this prompt (moderation_blocked). " + msg[-300:]
    if "http 401" in low:
        return "OpenAI rejected the key (401) — paste it again under KEYS. " + msg[-200:]
    if "billing" in low or "insufficient_quota" in low:
        return "OpenAI: no credit / quota on this account. " + msg[-200:]
    return msg


def openai_generate(prompt, aspect, model, api_key, refs=(), count=1, quality="medium", log=print, size=None):
    """GPT Image (the ChatGPT image models). Text only → /images/generations;
    with reference images (side/back views, scene paint-overs) →
    /images/edits as image[] files. A parameter a model rejects (size,
    quality, input_fidelity) is dropped or relaxed and the call retried."""
    family = OPENAI_MODELS.get(model, "free" if model.startswith("gpt-image-2") else "std")
    size = size if size and family == "free" else OPENAI_SIZES[family].get(aspect, "1024x1024")
    n = max(1, min(10, int(count)))
    body = {"model": model, "prompt": prompt[:32000], "n": n, "size": size}
    if quality and quality != "auto":
        body["quality"] = quality
    files = []
    for r in refs:
        rp = Path(r)
        mime = mimetypes.guess_type(rp.name)[0] or "image/png"
        files.append(("image[]", rp.name, mime, rp.read_bytes()))
    if files:
        body["input_fidelity"] = "high"      # keep the front view's design; ignored by gpt-image-2
    dropped = []
    for attempt in range(4):
        try:
            if files:
                resp = _openai_post("/images/edits", api_key,
                                    multipart=_multipart({k: v for k, v in body.items()}, files))
            else:
                resp = _openai_post("/images/generations", api_key, body=body)
            break
        except RuntimeError as e:
            msg = str(e)
            low = msg.lower()
            if "http 400" in low and attempt < 3:
                fixed = False
                for field in ("input_fidelity", "quality", "size"):
                    if field in low and field in body:
                        if field == "size" and body["size"] != "auto":
                            body["size"] = "auto"
                        else:
                            body.pop(field)
                        dropped.append(field)
                        fixed = True
                        break
                if fixed:
                    log(f"    openai: {model} refused {dropped[-1]}; retrying without it")
                    continue
            if "http 429" in low or "http 5" in low:
                if attempt < 3:
                    time.sleep(SUBMIT_BACKOFF * (2 ** attempt))
                    continue
            raise RuntimeError(_openai_explain(msg)) from e
    out = []
    for item in resp.get("data", []):
        if item.get("b64_json"):
            out.append((base64.b64decode(item["b64_json"]), "image/png"))
        elif item.get("url"):
            req = urllib.request.Request(item["url"], headers={"Accept": "*/*"})
            with urllib.request.urlopen(req, timeout=180) as r:
                out.append((r.read(), r.headers.get("Content-Type", "image/png").split(";")[0]))
    if not out:
        raise RuntimeError(f"OpenAI returned no image: {json.dumps(resp)[:300]}")
    log(f"    openai {model} · {body.get('size')} · {body.get('quality', 'auto')} quality · {len(out)} image(s)"
        + (" · from the reference" if files else ""))
    return out


def runway_generate(prompt, aspect, model, api_key, refs=(), seed=None,
                    ratio=None, log=print):
    """Submit text_to_image, poll, download. `refs` = [(path, tag)]."""
    if model not in RUNWAY_MODELS:
        raise ValueError(f"unknown Runway model {model!r}; known: {sorted(RUNWAY_MODELS)}")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "X-Runway-Version": RUNWAY_API_VERSION,
    }
    body = {
        "model": model,
        "promptText": prompt[:1000],
        "ratio": runway_ratio(model, aspect, ratio),
    }
    ref_list = []
    for path, tag in refs:
        data = Path(path).read_bytes()
        if len(data) > MAX_REF_BYTES:
            raise ValueError(f"reference {Path(path).name} is {len(data)//1024} KB; "
                             "Runway caps data-URI references at 5 MB")
        item = {"uri": data_uri(data, mimetypes.guess_type(str(path))[0] or "image/png")}
        if tag:
            if not RUNWAY_REF_TAG_RE.match(tag):
                raise ValueError(f"bad reference tag {tag!r} (3-16 chars, letter first, [A-Za-z0-9_])")
            item["tag"] = tag
        ref_list.append(item)
    if ref_list:
        body["referenceImages"] = ref_list[:3] if RUNWAY_MODELS[model] == "gen4" else ref_list
    elif model == "gen4_image_turbo":
        raise ValueError("gen4_image_turbo requires at least one reference image; use gen4_image")
    if seed is not None:
        body["seed"] = int(seed)

    resp = with_retries(lambda: http_json("POST", f"{RUNWAY_BASE}/text_to_image", body, headers),
                        log, "runway submit")
    task_id = resp.get("id")
    if not task_id:
        raise RuntimeError(f"Runway submit response missing id: {resp}")
    log(f"    runway task {task_id}")
    deadline = time.time() + POLL_TIMEOUT_IMAGE
    last = None
    while time.time() < deadline:
        t = http_json("GET", f"{RUNWAY_BASE}/tasks/{task_id}", headers=headers)
        status = t.get("status", "UNKNOWN")
        if status != last:
            log(f"    status: {status}")
            last = status
        if status in TERMINAL_RUNWAY:
            if status != "SUCCEEDED":
                raise RuntimeError(f"Runway task {status}: {t.get('failure') or t.get('failureCode') or json.dumps(t)[:300]}")
            urls = t.get("output") or []
            if not urls:
                raise RuntimeError("Runway succeeded with no output URLs")
            out = []
            for u in urls:
                req = urllib.request.Request(u, headers={"Accept": "*/*"})
                with urllib.request.urlopen(req, timeout=180) as r:
                    mime = r.headers.get("Content-Type", "image/png").split(";")[0]
                    out.append((r.read(), mime))
            return out
        time.sleep(POLL_INTERVAL_IMAGE)
    raise RuntimeError(f"Runway task {task_id} did not finish within {POLL_TIMEOUT_IMAGE}s")


# ── Meshy provider ──────────────────────────────────────────────────────────

def meshy_submit(images, opts, api_key, log=print):
    """images: list of image paths (1 → image-to-3d, 2-4 → multi-image-to-3d).
    Returns (resource, task_id)."""
    headers = {"Authorization": f"Bearer {api_key}"}
    textured = bool(opts.get("texture"))
    body = {
        "should_texture": textured,
        "target_formats": ["glb"],
    }
    if len(images) == 1:
        resource = "image-to-3d"
        body["image_url"] = data_uri(images[0])
        body["model_type"] = opts.get("model_type") or "standard"
        if body["model_type"] == "smart-topology":
            body["target_polycount"] = int(opts.get("polycount") or 10000)
        if opts.get("ultra"):
            body["ultra_mode"] = True
        if opts.get("pose") in MESHY_POSES:
            body["pose_mode"] = opts["pose"]
        if opts.get("ai_model"):
            body["ai_model"] = opts["ai_model"]
        body["image_enhancement"] = opts.get("image_enhancement", True)
        body["remove_lighting"] = opts.get("remove_lighting", True)
    else:
        resource = "multi-image-to-3d"
        body["image_urls"] = [data_uri(p) for p in images[:4]]
        body["remove_lighting"] = opts.get("remove_lighting", True)
        # (2026-10-27) multi-image has no smart-topology: a low-poly class asks
        # for a remesh to its polycount instead (meshy-6/7 do not remesh by
        # default and return the full-precision mesh)
        if opts.get("model_type") == "smart-topology":
            body["should_remesh"] = True
            body["topology"] = "triangle"
            body["target_polycount"] = int(opts.get("polycount") or 10000)
        if opts.get("ai_model"):
            body["ai_model"] = opts["ai_model"]
    if textured:
        body["enable_pbr"] = bool(opts.get("pbr", True))
        body["texture_resolution"] = opts.get("texture_resolution") or "4k"
        if opts.get("texture_prompt"):
            body["texture_prompt"] = opts["texture_prompt"][:600]
    # (2026-12-20) Meshy 7.5's one-pass low-poly copy: a second, game-ready
    # mesh (UVs + a normal map baked from the full one) in the task's
    # `low_poly`. Asked for only by name (the page's test control / --low-poly)
    # and only on 7.5, which alone takes it.
    if opts.get("low_poly") in ("low", "high"):
        if body.get("ai_model") == "meshy-7.5":
            body["add_low_poly"] = True
            body["low_poly_detail"] = opts["low_poly"]
        else:
            log(f"    (low-poly copy skipped: it needs ai_model meshy-7.5, this job asks for "
                f"{body.get('ai_model') or 'the server default'})")
    try:
        resp = with_retries(lambda: http_json("POST", f"{MESHY_BASE}/{resource}", body, headers),
                            log, "meshy submit")
    except RuntimeError as e:
        # (2026-12-20) the roster pins meshy-7.5. If Meshy refuses the pin with
        # this request's options (a mode 7.5 does not take), send it once more
        # on the server's own latest model rather than lose the job — and say so.
        msg = str(e)
        if not body.get("ai_model") or not ("HTTP 400" in msg or "HTTP 422" in msg):
            raise
        log(f"    meshy refused ai_model {body['ai_model']} for this request ({msg[:160]}) — "
            f"sending it again on Meshy's latest model")
        body.pop("ai_model", None)
        if body.pop("add_low_poly", None):
            body.pop("low_poly_detail", None)
            log("    (the low-poly copy is dropped with it: only meshy-7.5 makes one)")
        resp = with_retries(lambda: http_json("POST", f"{MESHY_BASE}/{resource}", body, headers),
                            log, "meshy submit")
    task_id = resp.get("result") or resp.get("id")
    if not task_id:
        raise RuntimeError(f"Meshy submit response missing result id: {resp}")
    return resource, task_id


def meshy_poll(resource, task_id, api_key, log=print):
    headers = {"Authorization": f"Bearer {api_key}"}
    deadline = time.time() + POLL_TIMEOUT_MESH
    last = None
    while time.time() < deadline:
        t = http_json("GET", f"{MESHY_BASE}/{resource}/{task_id}", headers=headers)
        status = t.get("status", "UNKNOWN")
        prog = t.get("progress")
        key = (status, prog)
        if key != last:
            log(f"    status: {status}" + (f"  {prog}%" if prog is not None else ""))
            last = key
        if status in TERMINAL_MESHY:
            if status != "SUCCEEDED":
                err = (t.get("task_error") or {}).get("message") or json.dumps(t)[:300]
                raise RuntimeError(f"Meshy task {status}: {err}")
            return t
        time.sleep(POLL_INTERVAL_MESH)
    raise RuntimeError(f"Meshy task {task_id} did not finish within {POLL_TIMEOUT_MESH}s")


# ── Stages ──────────────────────────────────────────────────────────────────

def candidates_for(entry, view="front"):
    d = entry_dir(entry)
    if not d.exists():
        return []
    pat = f"{entry['slug']}_{view}_"
    return sorted(p for p in d.iterdir()
                  if p.is_file() and p.name.startswith(pat) and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"))


def next_candidate_path(entry, view, provider, model):
    d = entry_dir(entry)
    d.mkdir(parents=True, exist_ok=True)
    stem = f"{entry['slug']}_{view}_{slugify(provider)}_{slugify(model)}"
    n = 1
    while True:
        p = d / f"{stem}_{n:02d}.png"
        # (2026-12-25) a name the Drive holds is in use too, also when the file
        # is not here (another machine made it, or FREE SPACE cleared it): SAVE
        # would put the new picture over the old one
        if not space.taken(p):
            return p
        n += 1


def save_image(blob, mime, path):
    ext = {"image/jpeg": ".jpg", "image/webp": ".webp"}.get(mime, ".png")
    path = path.with_suffix(ext)
    path.write_bytes(blob)
    return path


def chosen_view_path(entry, view):
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        p = entry_dir(entry) / f"{view}{ext}"
        if p.exists():
            return p
    return None


def set_chosen(entry, view, candidate):
    """Copy a candidate to <slug>/<view>.<ext> (the file the mesh stage uses)."""
    src = Path(candidate)
    if not src.is_absolute():
        src = entry_dir(entry) / src
    if not src.exists():
        raise FileNotFoundError(f"candidate not found: {candidate}")
    for ext in (".png", ".jpg", ".jpeg", ".webp"):
        old = entry_dir(entry) / f"{view}{ext}"
        if old.exists():
            old.unlink()
    dst = entry_dir(entry) / f"{view}{src.suffix.lower()}"
    shutil.copyfile(src, dst)
    return dst


def stage_image(roster, entry, opts, log=print):
    """Generate `count` front candidates (+ side/back if multiview). The first
    front candidate becomes front.png unless one is already chosen."""
    provider = opts.get("provider") or roster["defaults"].get("provider", "google")
    if provider == "google":
        model = opts.get("model") or roster["defaults"].get("google_model", GOOGLE_DEFAULT_MODEL)
    elif provider == "runway":
        model = opts.get("model") or roster["defaults"].get("runway_model", RUNWAY_DEFAULT_MODEL)
    elif provider == "openai":
        model = opts.get("model") or roster["defaults"].get("openai_model", OPENAI_DEFAULT_MODEL)
    else:
        raise ValueError(f"provider must be google, runway or openai, got {provider!r}")
    quality = opts.get("quality") or roster["defaults"].get("openai_quality", "medium")
    count = max(1, int(opts.get("count") or 1))
    aspect = opts.get("aspect") or entry["aspect"]
    if entry["kind"] == "art" and aspect != entry["aspect"]:
        log(f"  image · {entry['slug']} · aspect {aspect} ignored: the surface is "
            f"{entry['size'][0]} x {entry['size'][1]} m → {entry['aspect']}")
        aspect = entry["aspect"]
    if aspect not in GOOGLE_ASPECTS:
        raise ValueError(f"aspect {aspect!r} not in {sorted(GOOGLE_ASPECTS)}")
    views = list(VIEWS) if opts.get("multiview") and entry["kind"] not in ("art", "scene2d") else ["front"]
    dry = bool(opts.get("dry_run"))
    saved = []

    front_prompt = build_prompt(roster, entry, "front", provider)
    log(f"  image · {entry['slug']} · {provider}/{model} · {aspect} · x{count}"
        + (f" · canon quotes: {len(entry.get('canon') or [])}" if entry.get("canon") else " · NO canon quotes (fallback prompt)")
        + (" · multiview" if len(views) > 1 else ""))
    if dry:
        log("    [DRY] prompt:\n      " + front_prompt.replace("\n", "\n      "))
        return saved

    api_key = get_api_key(provider)
    gen = google_generate if provider == "google" else runway_generate

    # front (with the `refs` entries' chosen fronts as reference images)
    front_refs = [str(p) for _, p in ref_entries(roster, entry)][:3]     # Runway takes three at most
    if front_refs:
        log(f"    refs: {', '.join(e['slug'] for e, _ in ref_entries(roster, entry))}")
    if provider == "google":
        blobs = gen(front_prompt, aspect, model, api_key, refs=front_refs, count=count, log=log)
    elif provider == "openai":
        blobs = openai_generate(front_prompt, aspect, model, api_key, refs=front_refs, count=count, quality=quality, log=log)
    else:
        blobs = []
        for _ in range(count):
            blobs += gen(front_prompt, aspect, model, api_key, refs=[(p, f"ref{k + 1}") for k, p in enumerate(front_refs)],
                         seed=opts.get("seed"), ratio=opts.get("ratio"), log=log)
    for blob, mime in blobs:
        p = save_image(blob, mime, next_candidate_path(entry, "front", provider, model))
        saved.append(p)
        log(f"    saved {rel(p)}  ({len(blob)//1024} KB)")
    if saved and (opts.get("overwrite") or not chosen_view_path(entry, "front")):
        set_chosen(entry, "front", saved[0])
        log(f"    chosen front → {rel(entry_dir(entry) / 'front.png')}")

    # side / back, referencing the chosen front
    front = chosen_view_path(entry, "front")
    for view in views[1:]:
        if not front:
            break
        prompt = build_prompt(roster, entry, view, provider)
        if provider == "google":
            if GOOGLE_MODELS.get(model) == "imagen":
                log(f"    skip {view}: Imagen cannot take a reference image; use a gemini-* model")
                continue
            blobs = gen(prompt, aspect, model, api_key, refs=[front], count=1, log=log)
        elif provider == "openai":
            blobs = openai_generate("The reference image shows the front view. " + prompt, aspect, model,
                                    api_key, refs=[front], count=1, quality=quality, log=log)
        else:
            blobs = gen("@front " + prompt, aspect, model, api_key,
                        refs=[(front, "front")], seed=opts.get("seed"),
                        ratio=opts.get("ratio"), log=log)
        for blob, mime in blobs[:1]:
            p = save_image(blob, mime, next_candidate_path(entry, view, provider, model))
            saved.append(p)
            log(f"    saved {rel(p)}  ({len(blob)//1024} KB)")
            if opts.get("overwrite") or not chosen_view_path(entry, view):
                set_chosen(entry, view, p)

    append_manifest({
        "at": now_iso(), "stage": "image", "slug": entry["slug"], "kind": entry["kind"],
        "provider": provider, "model": model, "aspect": aspect,
        "views": views, "count": count, "prompt": front_prompt,
        "outputs": [rel(p) for p in saved],
    })
    return saved


def stage_mesh(roster, entry, opts, log=print):
    """Send the chosen view(s) to Meshy and install the GLB at the canonical path.
    An ART entry has no mesh: its "make" step installs the picture instead."""
    if entry["kind"] == "art":
        return install_art(entry, opts, log=log)
    if entry["kind"] == "scene2d":
        return install_scene2d(entry, opts, log=log)
    dry = bool(opts.get("dry_run"))
    out_path = entry_out_path(entry)
    explicit = opts.get("image")
    if explicit:
        images = [Path(explicit)]
    else:
        images = [p for p in (chosen_view_path(entry, v) for v in VIEWS) if p]
        if not opts.get("multiview"):
            images = images[:1]
    if not images:
        if dry:
            log(f"  mesh · {entry['slug']} · [DRY] would send {rel(entry_dir(entry) / 'front.png')} "
                f"(not generated yet) → {rel(out_path)}")
            return None
        raise FileNotFoundError(
            f"{entry['slug']}: no chosen concept image. Run the image stage first, "
            f"drop a file at {rel(entry_dir(entry) / 'front.png')}, or pass --image.")
    for p in images:
        if not p.exists():
            raise FileNotFoundError(f"image not found: {p}")

    # (2026-10-27) explicit job / flag → the entry's budget class → roster defaults
    cm = (BUDGETS.get(budget_class(entry) or "", {}) or {}).get("meshy", {})
    mopts = {
        "texture": bool(opts.get("texture", roster["defaults"].get("texture", False))),
        "pbr": opts.get("pbr", cm.get("pbr", roster["defaults"].get("pbr", True))),
        "texture_resolution": opts.get("texture_resolution") or cm.get("texture_resolution") or roster["defaults"].get("texture_resolution", "4k"),
        "texture_prompt": texture_prompt_for(entry),
        "model_type": opts.get("model_type") or cm.get("model_type") or roster["defaults"].get("model_type", "standard"),
        "polycount": opts.get("polycount") or cm.get("polycount") or roster["defaults"].get("polycount", 10000),
        "ultra": bool(opts.get("ultra", False)),
        "pose": opts.get("pose") or entry.get("pose"),
        "ai_model": opts.get("ai_model") or roster["defaults"].get("meshy_ai_model"),
        "low_poly": opts.get("low_poly") if opts.get("low_poly") in ("low", "high") else None,
        "remove_lighting": opts.get("remove_lighting", True),
        "image_enhancement": opts.get("image_enhancement", True),
    }
    if mopts["model_type"] not in MESHY_MODEL_TYPES:
        raise ValueError(f"model_type {mopts['model_type']!r} not in {sorted(MESHY_MODEL_TYPES)}")
    if mopts["texture_resolution"] not in MESHY_TEXTURE_RES:
        raise ValueError(f"texture_resolution {mopts['texture_resolution']!r} not in {sorted(MESHY_TEXTURE_RES)}")
    if entry["kind"] == "prop":
        mopts["pose"] = None

    resource = "image-to-3d" if len(images) == 1 else "multi-image-to-3d"
    log(f"  mesh · {entry['slug']} · {resource} · {mopts['model_type']}"
        + (f" {mopts['polycount']} tris" if mopts['model_type'] == "smart-topology" else "")
        + f" · budget {budget_class(entry)}"
        f" · {'textured ' + mopts['texture_resolution'] if mopts['texture'] else 'draft (untextured)'}"
        + (f" · {mopts['pose']}" if mopts['pose'] else "")
        + f" → {rel(out_path)}")
    log(f"    inputs: {', '.join(rel(p) for p in images)}")
    if out_path.exists() and not opts.get("overwrite"):
        log(f"    SKIP: {out_path.name} exists (pass --overwrite to regenerate)")
        return None
    if dry:
        log("    [DRY] would submit to Meshy")
        return None

    api_key = get_api_key("meshy")
    resource, task_id = meshy_submit(images, mopts, api_key, log=log)
    log(f"    meshy task {task_id}")
    result = meshy_poll(resource, task_id, api_key, log=log)
    glb_url = (result.get("model_urls") or {}).get("glb")
    if not glb_url:
        raise RuntimeError(f"Meshy succeeded but no GLB url: {json.dumps(result)[:300]}")
    tmp = out_path.with_suffix(".glb.part")
    http_download(glb_url, tmp)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    report = {"at": now_iso(), "slug": entry["slug"], "resource": resource, "task_id": task_id,
              "asked": {k: v for k, v in mopts.items() if k != "texture_prompt"},
              "meshy_task": _sanitized(result), "new_raw": glb_stats(tmp)}
    if out_path.exists():
        # (2026-12-20) an overwrite keeps the model it replaces, for an A/B
        # (Drive-backed with the concept pictures, never in git)
        keep = entry_dir(entry) / "replaced" / f"{entry['slug']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.glb"
        keep.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out_path, keep)
        report["replaced"] = dict(glb_stats(keep), kept_at=rel(keep))
        log(f"    kept the model it replaces: {rel(keep)}")
    os.replace(tmp, out_path)
    size_kb = out_path.stat().st_size / 1024
    log(f"    installed {rel(out_path)}  ({size_kb:.0f} KB)")
    slim_glb(out_path, budget_class(entry), log=log, fresh=True)
    report["installed"] = dict(glb_stats(out_path), path=rel(out_path))
    lp_url = _low_poly_glb_url(result)
    if mopts.get("low_poly"):
        if lp_url:
            lp = entry_dir(entry) / f"{entry['slug']}_lowpoly.glb"
            lp.parent.mkdir(parents=True, exist_ok=True)
            http_download(lp_url, lp)
            report["low_poly"] = dict(glb_stats(lp), path=rel(lp))
            log(f"    low-poly copy saved for a look (not installed): {rel(lp)} · "
                f"{report['low_poly'].get('tris')} tris")
        else:
            report["low_poly"] = {"missing": "the task carried no low-poly GLB url"}
            log("    (no low-poly GLB came back — the task record is in the report)")
    write_mesh_report(entry["slug"], report, log=log)
    thumb = result.get("thumbnail_url")
    if thumb:
        try:
            http_download(thumb, entry_dir(entry) / "meshy_thumb.png")
        except Exception as e:  # thumbnail is a nicety
            log(f"    (thumbnail download failed: {e})")
    append_manifest({
        "at": now_iso(), "stage": "mesh", "slug": entry["slug"], "kind": entry["kind"],
        "resource": resource, "task_id": task_id, "inputs": [rel(p) for p in images],
        "options": {k: v for k, v in mopts.items() if k != "texture_prompt"},
        "output": rel(out_path), "file_size_kb": round(size_kb, 1),
    })
    return out_path


# ── MESH REPORTS (2026-12-20) ─────────────────────────────────────────
# What each Meshy job asked for and what came back, as small JSON beside the
# roster (godot/tools/meshy_tests/<slug>.json, committed by SAVE): the
# model's real faces, materials, textures and size, before and after the
# slim, the model it replaced, and the 7.5 low-poly copy — so a cloud session
# can read a test the user made without the GLBs (Drive-only).
MESH_REPORT_DIR = TOOLS / "meshy_tests"


def _sanitized(v, depth=0):
    """The task record without signed-URL tokens (query strings) or bulk."""
    if depth > 6:
        return "…"
    if isinstance(v, dict):
        return {str(k): _sanitized(x, depth + 1) for k, x in list(v.items())[:80]}
    if isinstance(v, list):
        return [_sanitized(x, depth + 1) for x in v[:20]]
    if isinstance(v, str):
        if v.startswith(("http://", "https://")):
            return v.split("?", 1)[0]
        if v.startswith("data:"):
            return v[:40] + "…"
        return v[:400]
    return v


def _low_poly_glb_url(task):
    """The 7.5 low-poly GLB url, wherever this API version puts it."""
    lp = task.get("low_poly")
    if isinstance(lp, dict):
        mu = lp.get("model_urls") or {}
        if isinstance(mu, dict) and mu.get("glb"):
            return mu["glb"]
        if isinstance(lp.get("glb"), str):
            return lp["glb"]
    for k in ("low_poly_model_urls", "lowpoly_model_urls"):
        mu = task.get(k)
        if isinstance(mu, dict) and mu.get("glb"):
            return mu["glb"]
    mu = task.get("model_urls") or {}
    for k in ("low_poly_glb", "lowpoly_glb", "low_poly"):
        if isinstance(mu.get(k), str):
            return mu[k]
    return None


def glb_stats(path):
    """A GLB's shape from its JSON header: triangles, meshes, materials, which
    texture slots are used (a normal map?), image count and the bounds."""
    import struct
    out = {"size_kb": None}
    try:
        out["size_kb"] = round(Path(path).stat().st_size / 1024, 1)
        with open(path, "rb") as f:
            head = f.read(20)
            ln = struct.unpack_from("<I", head, 12)[0]
            j = json.loads(f.read(ln))
    except (OSError, ValueError, struct.error) as e:
        out["error"] = str(e)[:200]
        return out
    acc = j.get("accessors", [])
    out["tris"] = glb_header_tris(path)
    out["meshes"] = len(j.get("meshes", []))
    out["materials"] = len(j.get("materials", []))
    out["images"] = len(j.get("images", []))
    slots = set()
    for m in j.get("materials", []):
        pbr = m.get("pbrMetallicRoughness", {})
        for k in ("baseColorTexture", "metallicRoughnessTexture"):
            if k in pbr:
                slots.add(k)
        for k in ("normalTexture", "occlusionTexture", "emissiveTexture"):
            if k in m:
                slots.add(k)
    out["texture_slots"] = sorted(slots)
    lo, hi = [None] * 3, [None] * 3
    for mesh in j.get("meshes", []):
        for pr in mesh.get("primitives", []):
            a = pr.get("attributes", {}).get("POSITION")
            if a is None or a >= len(acc):
                continue
            mn, mx = acc[a].get("min"), acc[a].get("max")
            if mn and mx:
                lo = [x if l is None else min(l, x) for l, x in zip(lo, mn)]
                hi = [x if h is None else max(h, x) for h, x in zip(hi, mx)]
    if None not in lo:
        out["bounds_m"] = [round(h - l, 4) for l, h in zip(lo, hi)]
    return out


def write_mesh_report(slug, report, log=print):
    try:
        MESH_REPORT_DIR.mkdir(parents=True, exist_ok=True)
        p = MESH_REPORT_DIR / f"{slug}.json"
        p.write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        log(f"    report: {rel(p)}")
    except OSError as e:
        log(f"    (mesh report not written: {e})")


def estimate_cost(entries, opts, stages):
    total = 0.0
    provider = opts.get("provider") or "google"
    model = opts.get("model") or ""
    for e in entries:
        if "image" in stages:
            n = max(1, int(opts.get("count") or 1)) + (2 if opts.get("multiview") else 0)
            if provider == "google":
                fam = GOOGLE_MODELS.get(model or GOOGLE_DEFAULT_MODEL, "gemini")
                total += n * COST_HINTS[f"google:{fam}"]
            elif provider == "openai":
                total += n * COST_HINTS["openai"] * (3 if opts.get("quality") == "high" else 1)
            else:
                total += n * COST_HINTS["runway"]
        if "mesh" in stages and e.get("kind") not in ("art", "scene2d"):    # pictures install, they do not call Meshy
            total += COST_HINTS["meshy:textured" if opts.get("texture") else "meshy:draft"]
    return total


# ── Status (shared by `list` and the serve API) ─────────────────────────────

def entry_status(entry):
    out = entry_out_path(entry)
    d = entry_dir(entry)
    st = {
        "slug": entry["slug"],
        "glb_installed": out.exists(),
        "glb_size_kb": round(out.stat().st_size / 1024, 1) if out.exists() else None,
        "glb_tris": glb_header_tris(out) if out.exists() and out.suffix == ".glb" else None,
        "budget_class": budget_class(entry),
        "glb_path": rel(out),
        "chosen": {v: (rel(p) if p else None) for v, p in ((v, chosen_view_path(entry, v)) for v in VIEWS)},
        "candidates": {v: [rel(p) for p in candidates_for(entry, v)] for v in VIEWS},
        "meshy_thumb": rel(d / "meshy_thumb.png") if (d / "meshy_thumb.png").exists() else None,
    }
    return st


def glb_header_tris(path):
    """Triangles in a GLB from its JSON header only (no image bytes read)."""
    import struct
    try:
        with open(path, "rb") as f:
            head = f.read(20)
            ln = struct.unpack_from("<I", head, 12)[0]
            j = json.loads(f.read(ln))
    except (OSError, ValueError, struct.error):
        return 0
    acc = j.get("accessors", [])
    return sum(acc[pr.get("indices", pr.get("attributes", {}).get("POSITION"))]["count"] // 3
               for m in j.get("meshes", []) for pr in m.get("primitives", [])
               if pr.get("indices", pr.get("attributes", {}).get("POSITION")) is not None)


def set_prop_tier(slug, tier, path=None):
    """(2026-10-27) Hero Studio's tier selector: write a prop's budget tier
    into the roster — the file, never only the page. Returns the entry's new
    class and estimate."""
    path = Path(path or ROSTER_PATH)
    if tier not in PROP_TIERS:
        raise ValueError(f"tier must be one of {PROP_TIERS}")
    text = path.read_text(encoding="utf-8")
    d = json.loads(text)
    e = next((x for x in d.get("entries", []) if x.get("slug") == slug), None)
    if e is None:
        raise ValueError(f"no roster entry {slug!r}")
    if e.get("kind") != "prop":
        raise ValueError(f"{slug} is a {e.get('kind')}: only props have a tier")
    if e.get("tier") != tier:
        items = list(e.items())
        if "tier" in e:
            e["tier"] = tier
        else:
            i = [k for k, _ in items].index("file") + 1
            e.clear()
            e.update(items[:i] + [("tier", tier)] + items[i:])
        out = json.dumps(d, indent=2, ensure_ascii=False) + "\n"
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(out, encoding="utf-8")
        os.replace(tmp, path)
    cls = budget_class(e)
    return {"ok": True, "slug": slug, "tier": tier, "budget_class": cls, "estimate": budget_estimate(cls)}


HEROPROP_NODE = re.compile(r'\[node name="([^"]+)"[^\n]*\n(?:(?!\[)[^\n]*\n)*?glb_path = "res://assets/3d/props/([^"]+)"')


def set_prop_vram(tscn_text, props_by_file):
    """A set's prop video memory, the way it loads: each model once, per
    PRESET (a HeroProp named `HP_<Name>__<preset>…` loads only in those, an
    untagged one in all); the set's figure is its heaviest preset.
    Returns (vram bytes, unique models placed). prop_budget_audit and
    `budget` share it."""
    models, owners = {}, {}
    for node, glb in HEROPROP_NODE.findall(tscn_text):
        e = props_by_file.get(glb)
        if e is None:
            continue
        models[glb] = (budget_estimate(budget_class(e)) or {}).get("vram", 0)
        tags = {t for t in node.split("__")[1:] if t}
        owners[glb] = None if (not tags or owners.get(glb, set()) is None) else owners.get(glb, set()) | tags
    if not models:
        return 0, 0
    presets = set().union(*[o for o in owners.values() if o]) or {None}
    return max(sum(v for g, v in models.items() if owners[g] is None or p in owners[g]) for p in presets), len(models)


def cmd_budget(roster, args):
    """What the models cost: per class, the generation settings, the installed
    budget, and disk + video memory — measured where a GLB is installed,
    estimated where not; then the sets that load the most at once."""
    mb = lambda b: f"{b / 1e6:6.1f}"
    rows = {}
    for e in roster["entries"]:
        cls = budget_class(e)
        if not cls:
            continue
        r = rows.setdefault(cls, {"n": 0, "inst": 0, "disk": 0.0, "vram": 0.0, "full": 0.0, "measured": 0})
        est = budget_estimate(cls)
        r["n"] += 1
        out = entry_out_path(e)
        if out.exists():
            r["inst"] += 1
            size = out.stat().st_size
            r["disk"] += size + (est["vram"] if est else 0)
            r["vram"] += est["vram"] if est else 0
            r["measured"] += size
            f = out.parent / "_full" / out.name
            r["full"] += f.stat().st_size if f.exists() else 0
        elif est:
            r["disk"] += est["disk"]
            r["vram"] += est["vram"]
            r["full"] += est["full"]
    print(f"{'class':12} {'n':>4} {'inst':>4}  {'Meshy asked':34} {'installed':24} {'per model':>18}  "
          f"{'all: disk MB':>12} {'vram MB':>8} {'Drive MB':>9}")
    tot = [0.0, 0.0, 0.0]
    for cls in [c for c in BUDGETS if c in rows]:
        b, r, est = BUDGETS[cls], rows[cls], budget_estimate(cls)
        me, sl = b.get("meshy", {}), b["slim"]
        ask = (f"{me.get('model_type', '?')}"
               + (f" {me.get('polycount')}t" if me.get("model_type") == "smart-topology" else "")
               + f" {me.get('texture_resolution', '?')}" + (" pbr" if me.get("pbr") else ""))
        inst = f"{sl['tris']}t {sl['tex']}px {est['maps']} map(s)"
        per = f"~{est['disk'] / 1e6:.1f} / {est['vram'] / 1e6:.1f} MB"
        print(f"{cls:12} {r['n']:>4} {r['inst']:>4}  {ask:34} {inst:24} {per:>18}  "
              f"{mb(r['disk']):>12} {mb(r['vram']):>8} {mb(r['full']):>9}")
        tot[0] += r["disk"]; tot[1] += r["vram"]; tot[2] += r["full"]
    print(f"{'total':12} {'':>4} {'':>4}  {'':34} {'':24} {'':>18}  {mb(tot[0]):>12} {mb(tot[1]):>8} {mb(tot[2]):>9}")
    print("per model = disk (slim GLB + Godot's imported copies) / video memory; measured file sizes where installed, "
          "estimates otherwise (budget_estimate). Drive = the _full/ originals, never shipped.")
    # (2026-10-27) the ones slim missed: installed, over their class's triangle cap
    over = []
    for e in roster["entries"]:
        cls = budget_class(e)
        out = entry_out_path(e)
        if not cls or not out.exists():
            continue
        tris = glb_header_tris(out)
        cap = BUDGETS[cls]["slim"]["tris"]
        if tris > cap * 1.10:
            over.append((out.stat().st_size, e["slug"], cls, tris, cap))
    if over:
        print(f"\nOVER BUDGET — {len(over)} installed model(s); `meshy_pipeline.py slim` cuts them:")
        for size, slug, cls, tris, cap in sorted(over, reverse=True):
            print(f"  {slug:28} {cls:12} {tris:>8} triangles (cap {cap})  {size / 1e6:6.1f} MB")
    # the sets: video memory is paid per LOADED set — each prop model once,
    # however many times the set places it
    by_file = {e["file"]: e for e in roster["entries"] if e.get("kind") == "prop"}
    sets = []
    for t in sorted((REPO / "scenes").rglob("*.tscn")):
        v, k = set_prop_vram(t.read_text(errors="ignore"), by_file)
        if k:
            sets.append((v, t.stem, k))
    if sets:
        print("\nheaviest sets (prop models, video memory: each model once, the heaviest preset):")
        for v, name, k in sorted(sets, reverse=True)[:6]:
            print(f"  {name:32} {k:3} model(s)  ~{v / 1e6:.1f} MB")
        hero = budget_estimate("hero")
        print(f"  (a character on screen: ~{hero['vram'] / 1e6:.1f} MB each)")
    return 0


def cmd_list(roster, args):
    entries = select_entries(roster, args.selectors)
    if args.kind:
        entries = [e for e in entries if e["kind"] == args.kind]
    print(f"{'slug':28} {'kind':6} {'vol':8} {'img':4} {'glb':4}  file")
    for e in entries:
        st = entry_status(e)
        vols = ",".join(str(v) for v in e["vol"]) or "-"
        img = "✓" if st["chosen"]["front"] else ("·" if st["candidates"]["front"] else " ")
        glb = "✓" if st["glb_installed"] else " "
        print(f"{e['slug']:28} {e['kind']:6} {vols:8} {img:^4} {glb:^4}  {rel(entry_out_path(e))}")
    n_img = sum(1 for e in entries if chosen_view_path(e, "front"))
    n_glb = sum(1 for e in entries if entry_out_path(e).exists())
    print(f"\n{len(entries)} entries · {n_img} with a chosen concept image · {n_glb} GLBs installed")


# ── Serve mode ──────────────────────────────────────────────────────────────

class JobRunner:
    """Background jobs for the browser UI. One worker thread so vendor
    rate limits stay sane; each job keeps its own log."""

    def __init__(self, roster_path):
        self.roster_path = roster_path
        self.jobs = {}
        self.order = []
        self.lock = threading.Lock()
        self.queue = []
        self.cv = threading.Condition(self.lock)
        self.worker = threading.Thread(target=self._loop, daemon=True)
        self.worker.start()

    def submit(self, action, slug, opts):
        jid = uuid.uuid4().hex[:10]
        job = {"id": jid, "action": action, "slug": slug, "opts": opts,
               "status": "queued", "log": [], "created": now_iso(), "error": None}
        with self.cv:
            self.jobs[jid] = job
            self.order.append(jid)
            self.queue.append(jid)
            self.cv.notify()
        return job

    def snapshot(self):
        with self.lock:
            return [dict(self.jobs[j], log=list(self.jobs[j]["log"])) for j in self.order[-50:]]

    def _loop(self):
        while True:
            with self.cv:
                while not self.queue:
                    self.cv.wait()
                jid = self.queue.pop(0)
                job = self.jobs[jid]
                job["status"] = "running"
            self._run(job)

    def _run(self, job):
        def log(msg):
            print(msg, flush=True)
            with self.lock:
                job["log"].append(msg)
        try:
            roster = load_roster(self.roster_path)   # re-read: prompts may have been edited
            entry = next((e for e in roster["entries"] if e["slug"] == job["slug"]), None)
            if entry is None:
                raise KeyError(f"unknown slug {job['slug']}")
            # per-job prompt override from the UI (does not rewrite the roster)
            if job["opts"].get("prompt"):
                entry = dict(entry, prompt=job["opts"]["prompt"])
            if job["opts"].get("canon_text") is not None:
                # UI edited the quotes for this run: one synthetic quote
                ct = job["opts"]["canon_text"].strip()
                entry = dict(entry, canon=[{"src": "edited in Hero Studio", "text": ct}] if ct else [])
            if job["opts"].get("prompt_mode"):
                entry = dict(entry, prompt_mode=job["opts"]["prompt_mode"])
            if job["opts"].get("texture_prompt"):
                entry = dict(entry, texture_prompt=job["opts"]["texture_prompt"])
            # the words on it, as edited for this run (2026-10-27)
            for k in ("lettering", "text_body"):
                if job["opts"].get(k) is not None:
                    entry = dict(entry, **{k: str(job["opts"][k]).strip()})
            opts = dict(job["opts"])
            if job["action"] in ("image", "run"):
                stage_image(roster, entry, opts, log=log)
            if job["action"] in ("mesh", "run"):
                stage_mesh(roster, entry, opts, log=log)
            with self.lock:
                job["status"] = "done"
        except SystemExit as e:      # get_api_key() exits; surface it instead
            with self.lock:
                job["status"] = "error"
                job["error"] = str(e)
            log(f"ERROR: {e}")
        except Exception as e:
            with self.lock:
                job["status"] = "error"
                job["error"] = str(e)[:800]
            log(f"ERROR: {e}")


def _angle_studio():
    if str(TOOLS / "splat") not in sys.path:
        sys.path.insert(0, str(TOOLS / "splat"))
    import angle_studio
    return angle_studio


def _character_studio():
    if str(TOOLS / "figure") not in sys.path:
        sys.path.insert(0, str(TOOLS / "figure"))
    import character_studio
    return character_studio


def make_handler(runner, roster_path):
    class Handler(SimpleHTTPRequestHandler):
        # Static: /hero_uploader/... and anything under godot/tools; plus
        # /assets/... mapped to godot/assets so the page can preview
        # concept images and installed GLBs from the same origin.
        def translate_path(self, path):
            path = urllib.parse.urlparse(path).path
            path = urllib.parse.unquote(path)
            if path.startswith("/assets/"):
                base = REPO / "assets"
                sub = path[len("/assets/"):]
            elif path.startswith("/qa/"):
                base = REPO / "qa"                 # the contact-sheet frames (PAINT OR PASS)
                sub = path[len("/qa/"):]
            else:
                base = TOOLS
                sub = path.lstrip("/")
            full = (base / sub).resolve()
            if base.resolve() not in full.parents and full != base.resolve():
                return str(base / "__forbidden__")
            return str(full)

        def end_headers(self):
            # The page is edited often; never let the browser serve a stale copy.
            self.send_header("Cache-Control", "no-store, must-revalidate")
            self.send_header("Pragma", "no-cache")
            # (2026-10-19, the user: "I've added dozens of voices. There really
            # needs to be a better way of doing this.") The tools are opened as
            # FILES from the tools home page; a file page's origin is "null".
            # It may save the user's work here — the voice IDs and the tools'
            # state only, from this machine only.
            if self._file_page_save_route():
                self.send_header("Access-Control-Allow-Origin", "null")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Allow-Private-Network", "true")
            super().end_headers()

        def _file_page_save_route(self):
            path = urllib.parse.urlparse(self.path).path
            return ((path in ("/api/voice_map", "/api/tool_state") or path.startswith("/api/voice/"))
                    and self.headers.get("Origin") == "null"
                    and self.client_address[0] in ("127.0.0.1", "::1"))

        def do_OPTIONS(self):
            if not self._file_page_save_route():
                self.send_response(403)
                self.end_headers()
                return
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.end_headers()

        def log_message(self, fmt, *args):
            if self.path.startswith("/api/jobs") or self.path.startswith("/api/roster"):
                return
            super().log_message(fmt, *args)

        def _json(self, obj, code=200):
            data = json.dumps(obj).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _body(self):
            n = int(self.headers.get("Content-Length") or 0)
            return self.rfile.read(n) if n else b""

        def do_GET(self):
            p = urllib.parse.urlparse(self.path).path
            if p == "/api/recovered":
                return self._json({"recovered": list_recovered()})
            if p == "/api/tool_state":
                # (2026-10-19) the tools' work kept in files (tool_store.js)
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                k = (q.get("key") or [""])[0]
                if k not in TOOL_STATE_KEYS:
                    return self._json({"error": "unknown key"}, 400)
                f = TOOL_STATE_DIR / f"{k}.json"
                if not f.exists():
                    return self._json({})
                try:
                    return self._json(json.loads(f.read_text(encoding="utf-8")))
                except ValueError:
                    return self._json({})
            if p == "/api/voice_map":
                # the voice studio's IDs, from the repo's files (voice_ids.py)
                # (2026-10-18) plus the whole map: the studio applies its aliases,
                # walk-ons and scene aliases on every open (they were browser-only)
                import voice_ids
                try:
                    vmap = json.loads(voice_ids.MAP_PATH.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    vmap = {}
                return self._json({"ids": voice_ids.load_ids(), "map": vmap})
            if p == "/api/voice/cast":
                # (2026-12-22) the Voice Studio's PERFORMANCE panel: every voice + its lines
                import voice_recast
                return self._json({"cast": voice_recast.cast()})
            if p == "/api/voice/scene":
                import voice_recast
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self._json(voice_recast.scene_lines((q.get("id") or [""])[0]))
            if p == "/api/voice/needs":
                # (2026-12-22) the Voice Studio's NEEDS A VOICE panel: every line
                # rewritten after its take, or with no take, by volume / voice
                import voice_recast
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                g = lambda k: (q.get(k) or [""])[0]  # noqa: E731
                return self._json(voice_recast.needs(vol=g("vol") or None, what=g("what") or "both",
                                                     key=g("voice") or None,
                                                     summary_only=g("summary") == "1"))
            if p == "/api/voice/gauntlet":
                # (2027-01-01) the Voice Studio's TAROT GAUNTLET section: its scripts, and every line of one
                import voice_recast
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self._json(voice_recast.gauntlet((q.get("id") or [""])[0] or None))
            if p == "/api/voice/performance":
                import voice_recast
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self._json(voice_recast.performance((q.get("key") or [""])[0]))
            if p == "/api/angles":                  # ANGLES: a place painted from many angles → one splat
                try:
                    return self._json(_angle_studio().places({"low": 0.05, "medium": 0.07, "high": 0.12, "xhigh": 0.17}))
                except Exception as e:                  # the page says what went wrong instead of "failed to fetch"
                    import traceback; traceback.print_exc()
                    return self._json({"error": "the list of angles could not be made. Send Claude this line: %s: %s" % (type(e).__name__, str(e)[:300])}, 500)
            if p == "/api/characters":              # CHARACTERS: bones and joints for a model, and its checks
                return self._json(_character_studio().figures(load_roster(roster_path)))
            if p == "/api/space":                   # FREE SPACE: what could go from this machine, and what waits on the Drive
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    return self._json({"error": "localhost only"}, 403)
                return self._json(space.state())
            if p == "/api/angles/job":
                return self._json(_angle_studio().job())
            if p == "/api/scenes":
                return self._json({"scenes": list_scene_frames()})
            if p == "/api/audio":
                return self._json(audio_inventory())
            if p == "/api/audio/preview":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self._audio_preview((q.get("path") or [""])[0])
            if p == "/api/scenes/prompt":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self._json({"prompt": scene_prompt((q.get("preset") or [""])[0], (q.get("note") or [""])[0])})
            if p == "/api/git":
                return self._json(git_status())
            if p == "/api/git/save":
                return self._json(save_job())
            if p == "/api/roster":
                roster = load_roster(roster_path)
                for e in roster["entries"]:
                    e["status"] = entry_status(e)
                roster["keys"] = {k: bool(get_api_key(k, required=False)) for k in KEY_FILES}
                roster["key_report"] = key_report(check=False)
                roster["providers"] = {
                    "google": {"models": list(GOOGLE_MODELS), "default": GOOGLE_DEFAULT_MODEL},
                    "runway": {"models": list(RUNWAY_MODELS), "default": RUNWAY_DEFAULT_MODEL},
                    "openai": {"models": list(OPENAI_MODELS), "default": OPENAI_DEFAULT_MODEL,
                               "qualities": list(OPENAI_QUALITIES)},
                    "meshy": {"model_types": sorted(MESHY_MODEL_TYPES),
                              "texture_resolutions": sorted(MESHY_TEXTURE_RES),
                              "poses": sorted(MESHY_POSES)},
                }
                roster["aspects"] = sorted(GOOGLE_ASPECTS)
                roster["budget_estimates"] = {c: budget_estimate(c) for c in BUDGETS}
                roster["repo_root"] = str(REPO.parent)
                return self._json(roster)
            if p == "/api/jobs":
                return self._json({"jobs": runner.snapshot()})
            if p == "/api/keys":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self._json({"keys": key_report(check=q.get("check", ["0"])[0] == "1")})
            if p == "/api/prompt":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                return self._prompt_preview((q.get("slug") or [""])[0], {}, (q.get("provider") or ["google"])[0])
            if p == "/" or p == "":
                self.send_response(302)
                self.send_header("Location", "/hero_uploader/")
                self.end_headers()
                return
            return super().do_GET()

        def _audio_preview(self, path):
            # stream one Drive file straight to the page's player (rclone cat);
            # only files from the last scan, so the page cannot ask for others
            import subprocess
            row = _audio_row(path)
            rc = _rclone()
            if row is None or not rc:
                return self._json({"error": "not in the last scan"}, 404)
            ext = Path(path).suffix.lower()
            ctype = {".mp3": "audio/mpeg", ".ogg": "audio/ogg", ".wav": "audio/wav", ".m4a": "audio/mp4",
                     ".flac": "audio/flac"}.get(ext, "application/octet-stream")
            proc = subprocess.Popen([rc, "cat", AUDIO_READ_REMOTE + path], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            if row.get("size"):
                self.send_header("Content-Length", str(row["size"]))
            self.end_headers()
            try:
                for chunk in iter(lambda: proc.stdout.read(65536), b""):
                    self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                proc.kill()

        def _prompt_preview(self, slug, overrides, provider):
            roster = load_roster(roster_path)
            e = next((e for e in roster["entries"] if e["slug"] == slug), None)
            if e is None:
                return self._json({"error": "unknown slug"}, 404)
            if overrides.get("prompt"):
                e = dict(e, prompt=overrides["prompt"])
            if overrides.get("canon_text") is not None:
                ct = overrides["canon_text"].strip()
                e = dict(e, canon=[{"src": "edited", "text": ct}] if ct else [])
            if overrides.get("prompt_mode"):
                e = dict(e, prompt_mode=overrides["prompt_mode"])
            for k in ("lettering", "text_body"):
                if overrides.get(k) is not None:
                    e = dict(e, **{k: str(overrides[k]).strip()})
            return self._json({"front": build_prompt(roster, e, "front", provider),
                               "side": build_prompt(roster, e, "side", provider),
                               "back": build_prompt(roster, e, "back", provider),
                               "texture": texture_prompt_for(e),
                               "chars": len(build_prompt(roster, e, "front", provider)),
                               "budget": RUNWAY_PROMPT_BUDGET if provider == "runway" else None})

        def do_POST(self):
            p = urllib.parse.urlparse(self.path).path
            if p == "/api/quit":
                # (2026-10-13) the page's QUIT button and `meshy_pipeline.py stop`
                self._json({"quitting": True})
                print("Hero Studio: quit requested — stopping.", flush=True)
                threading.Thread(target=lambda: (time.sleep(0.3), os._exit(0)), daemon=True).start()
                return
            if p.startswith("/api/voice/"):
                # (2026-12-22) a voice's performance re-taken: a new take is saved
                # at once (voice_takes/), KEEP puts it in the game, the old take is
                # kept (voice_replaced/), RESTORE brings it back — voice_recast.py
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    return self._json({"error": "localhost only"}, 403)
                import voice_recast
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                try:
                    if p == "/api/voice/pending":
                        # (2026-12-23) not `rel`: a local of that name shadowed the module's
                        # rel() for the whole of do_POST, and every PICK (and upload) died
                        # with UnboundLocalError — "not able to select images"
                        pending = voice_recast.save_pending((q.get("scene") or [""])[0],
                                                            int((q.get("index") or ["-1"])[0]),
                                                            (q.get("ext") or ["mp3"])[0], self._body(),
                                                            (q.get("text") or [None])[0])
                        return self._json({"pending": pending, "pending_url": "/" + pending})
                    req = json.loads(self._body().decode("utf-8") or "{}")
                    if p == "/api/voice/keep":
                        done, bad = [], []
                        for it in req.get("items") or []:
                            try:
                                done.append(voice_recast.keep(str(it.get("scene")), int(it.get("index"))))
                            except (ValueError, RuntimeError, OSError) as ex:
                                bad.append({"scene": it.get("scene"), "index": it.get("index"), "error": str(ex)})
                        return self._json({"kept": done, "failed": bad})
                    if p == "/api/voice/restore":
                        return self._json(voice_recast.restore(str(req.get("scene")), int(req.get("index"))))
                    if p == "/api/voice/discard":
                        return self._json(voice_recast.discard(str(req.get("scene")), int(req.get("index"))))
                except (ValueError, RuntimeError, OSError) as ex:
                    return self._json({"error": str(ex)}, 400)
                return self._json({"error": "unknown voice route"}, 404)
            if p == "/api/tool_state":
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    return self._json({"error": "localhost only"}, 403)
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                    return self._json(save_tool_state(str(req.get("key") or ""), req.get("value"),
                                                      req.get("saved_at")))
                except Exception as ex:  # noqa: BLE001
                    return self._json({"error": str(ex)}, 400)
            if p == "/api/voice_map":
                # (2026-10-18) every voice ID the studio sets is written to
                # voice_map.json + voice_ids_backup.json at once; SAVE pushes them
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                    import voice_ids
                    sup = req.get("superseded") or {}
                    if sup:
                        # browser IDs the repo's replaced: kept in a file, never dropped
                        d = TOOLS / "browser_rescue"
                        d.mkdir(exist_ok=True)
                        f = d / "voice_studio_superseded.json"
                        try:
                            old = json.loads(f.read_text(encoding="utf-8"))
                        except (OSError, ValueError):
                            old = {}
                        old[now_iso()] = sup
                        f.write_text(json.dumps(old, indent=2) + "\n", encoding="utf-8")
                    res = voice_ids.save_ids(req.get("ids") or {}, str(req.get("source") or "voice studio"))
                    res["ids"] = voice_ids.load_ids()
                    return self._json(res)
                except Exception as ex:  # noqa: BLE001
                    return self._json({"error": str(ex)}, 400)
            if p == "/api/roster/tier":
                # (2026-10-27) a prop's budget tier, written to the roster file
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    return self._json({"error": "localhost only"}, 403)
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                    return self._json(set_prop_tier(str(req.get("slug") or ""), str(req.get("tier") or ""), roster_path))
                except Exception as ex:  # noqa: BLE001
                    return self._json({"error": str(ex)}, 400)
            if p == "/api/characters/run":
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    return self._json({"error": "localhost only"}, 403)
                try:
                    return self._json(_character_studio().start(json.loads(self._body().decode("utf-8") or "{}"), sys.modules[__name__]))
                except Exception as ex:  # noqa: BLE001
                    return self._json({"error": str(ex)}, 400)
            if p.startswith("/api/space/"):
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    return self._json({"error": "localhost only"}, 403)
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                    me = sys.modules[__name__]
                    if p != "/api/space/stop" and any(j["status"] in ("queued", "running") for j in runner.snapshot()):
                        raise ValueError("a picture or model is still being made. Try again when it has finished")
                    if p == "/api/space/look":
                        return self._json(space.look())
                    if p == "/api/space/clear":
                        if req.get("ok") is not True:
                            raise ValueError("it was not confirmed")
                        return self._json(space.clear(me, req.get("pieces")))
                    if p == "/api/space/bring":
                        return self._json(space.bring(me, req.get("pieces")))
                    if p == "/api/space/stop":
                        return self._json(space.stop())
                    return self._json({"error": "not found"}, 404)
                except Exception as ex:  # noqa: BLE001
                    return self._json({"error": str(ex)}, 400)
            if space.working() and p in ("/api/angles/run", "/api/angles/take", "/api/jobs", "/api/assign", "/api/pick", "/api/git/push",
                                         "/api/scenes/paint", "/api/scenes/save") or space.working() and p.startswith("/api/upload/"):
                self._body()
                return self._json({"error": "FREE SPACE is still working. Try again when it has finished (its page shows how far it is)"}, 409)
            if p in ("/api/angles/run", "/api/angles/take"):
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    return self._json({"error": "localhost only"}, 403)
                try:
                    if p == "/api/angles/take":
                        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                        return self._json(_angle_studio().take_picture((q.get("place") or [""])[0], int((q.get("k") or ["0"])[0]), self._body()))
                    req = json.loads(self._body().decode("utf-8") or "{}")
                    if req.get("what") == "paint" and not get_api_key("openai", required=False):
                        raise ValueError("no OpenAI key yet: add it under KEYS on the first page")
                    return self._json(_angle_studio().start(req, OPENAI_MODELS, OPENAI_QUALITIES))
                except Exception as ex:  # noqa: BLE001
                    return self._json({"error": str(ex)}, 400)
            roster = load_roster(roster_path)
            by_slug = {e["slug"]: e for e in roster["entries"]}
            if p in ("/api/scenes/paint", "/api/scenes/save"):
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                except json.JSONDecodeError:
                    return self._json({"error": "bad json"}, 400)
                try:
                    if p == "/api/scenes/paint":
                        res = paint_scene(str(req.get("preset", "")), str(req.get("frame", "")),
                                          str(req.get("provider", "google")), req.get("model") or None,
                                          int(req.get("count", 2)), str(req.get("note", "")),
                                          prompt_override=str(req.get("prompt", "")))
                    else:
                        res = save_scene_composite(str(req.get("preset", "")), str(req.get("stem", "")),
                                                   str(req.get("png", "")), req.get("recipe", {}))
                    return self._json(res)
                except Exception as ex:  # noqa: BLE001
                    return self._json({"error": str(ex)}, 400)
            if p in ("/api/audio/scan", "/api/audio/send", "/api/audio/remove"):
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                except json.JSONDecodeError:
                    return self._json({"error": "bad json"}, 400)
                try:
                    if p == "/api/audio/scan":
                        res = audio_scan()
                    elif p == "/api/audio/send":
                        res = audio_send(str(req.get("path", "")), str(req.get("kind", "music")),
                                         str(req.get("title", "")), int(req.get("vol", 0) or 0))
                    else:
                        res = audio_remove(str(req.get("path", "")))
                    return self._json(res, 200 if res.get("ok") else 409)
                except Exception as ex:  # noqa: BLE001
                    return self._json({"error": str(ex)}, 400)
            if p == "/api/git/push":
                # the SAVE button: add + commit + push what the tool produced
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                except json.JSONDecodeError:
                    req = {}
                msg = str(req.get("message") or "").strip() or None
                if req.get("wait"):          # the old one-request SAVE (scripts)
                    res = git_save_push(msg)
                    return self._json(res, 200 if res.get("ok") else 409)
                return self._json(start_save(msg), 202)
            if p == "/api/assign":
                # a recovered model (concept/meshy/recovered/<task>.glb) → a roster entry's canonical GLB
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                except json.JSONDecodeError:
                    return self._json({"error": "bad json"}, 400)
                e = by_slug.get(req.get("slug", ""))
                if e is None:
                    return self._json({"error": "unknown slug"}, 400)
                try:
                    return self._json(assign_recovered(e, str(req.get("task_id", "")), overwrite=bool(req.get("overwrite"))))
                except (OSError, ValueError) as ex:
                    return self._json({"error": str(ex)}, 400)
            if p == "/api/prompt":
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                except json.JSONDecodeError:
                    return self._json({"error": "bad json"}, 400)
                return self._prompt_preview(req.get("slug", ""), req, req.get("provider") or "google")
            if p == "/api/keys":
                # Only from the local machine: the key is written to the
                # gitignored file next to this script, then tested.
                if self.client_address[0] not in ("127.0.0.1", "::1"):
                    return self._json({"error": "keys can only be set from localhost"}, 403)
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                except json.JSONDecodeError:
                    return self._json({"error": "bad json"}, 400)
                prov = req.get("provider")
                if prov not in KEY_FILES:
                    return self._json({"error": "provider must be google|runway|openai|meshy"}, 400)
                if req.get("key"):
                    why = placeholder_reason(clean_key(req["key"]))
                    if why:
                        return self._json({"error": "not saved — " + why}, 400)
                    try:
                        kf = save_key(prov, req["key"])
                    except (ValueError, OSError) as ex:
                        return self._json({"error": str(ex)}, 400)
                    saved = clean_key(req["key"])
                    # test the key that was just saved (not whatever an env var says)
                    rep = {"present": True, "source": f"file:{rel(kf)}", "masked": mask_key(saved),
                           "file": rel(kf), "env": KEY_ENVS[prov][0]}
                    rep.update(check_key(prov, saved))
                    env_set = [e for e in KEY_ENVS[prov] if os.environ.get(e)]
                    if env_set:
                        rep["message"] += (f" (note: env {env_set[0]} is set in the runner's shell and takes "
                                           f"precedence over the file — unset it or restart serve without it)")
                    return self._json({"keys": {prov: rep}})
                return self._json({"keys": key_report([prov])})
            if p == "/api/jobs":
                try:
                    req = json.loads(self._body().decode("utf-8") or "{}")
                except json.JSONDecodeError:
                    return self._json({"error": "bad json"}, 400)
                action = req.get("action")
                slug = req.get("slug")
                if action not in ("image", "mesh", "run") or slug not in by_slug:
                    return self._json({"error": "action must be image|mesh|run and slug must be in the roster"}, 400)
                job = runner.submit(action, slug, req.get("opts") or {})
                return self._json({"job": dict(job)})
            if p == "/api/pick":
                req = json.loads(self._body().decode("utf-8") or "{}")
                e = by_slug.get(req.get("slug"))
                view = req.get("view", "front")
                if e is None or view not in VIEWS:
                    return self._json({"error": "bad slug/view"}, 400)
                cand = req.get("candidate", "")
                # accept repo-relative paths from the status payload
                cand_path = (REPO.parent / cand) if cand.startswith("godot/") else Path(cand)
                try:
                    dst = set_chosen(e, view, cand_path)
                except FileNotFoundError as ex:
                    return self._json({"error": str(ex)}, 404)
                return self._json({"chosen": rel(dst)})
            if p.startswith("/api/upload/"):
                # Raw bytes in the body: /api/upload/<slug>/<view>  (image)
                #                        /api/upload/<slug>/glb     (model)
                parts = p.split("/")[3:]
                if len(parts) != 2 or parts[0] not in by_slug:
                    return self._json({"error": "use /api/upload/<slug>/<front|side|back|glb>"}, 400)
                e = by_slug[parts[0]]
                data = self._body()
                if not data:
                    return self._json({"error": "empty body"}, 400)
                if parts[1] == "glb":
                    out = entry_out_path(e)
                    out.parent.mkdir(parents=True, exist_ok=True)
                    out.write_bytes(data)
                    return self._json({"installed": rel(out), "size_kb": round(len(data) / 1024, 1)})
                if parts[1] in VIEWS:
                    mime = self.headers.get("Content-Type", "image/png").split(";")[0]
                    cand = save_image(data, mime, next_candidate_path(e, parts[1], "upload", "manual"))
                    dst = set_chosen(e, parts[1], cand)
                    return self._json({"candidate": rel(cand), "chosen": rel(dst)})
                return self._json({"error": "bad target"}, 400)
            return self._json({"error": "not found"}, 404)

    return Handler


HERO_STUDIO_URL_FILE = TOOLS / ".hero_studio_url"


def _local_open(req, timeout=2.0):
    """urlopen for this machine's own Studio: never through a proxy (an
    http_proxy in the environment would send 127.0.0.1 off the box)."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return opener.open(req, timeout=timeout)


def _studio_answers(host, port, timeout=2.0):
    """True when a Hero Studio answers on host:port."""
    try:
        with _local_open(f"http://{host}:{port}/api/jobs", timeout=timeout) as r:
            return r.status == 200 and '"jobs"' in r.read(200).decode("utf-8", "replace")
    except Exception:  # noqa: BLE001
        return False


def _studio_pids():
    """PIDs of every other `meshy_pipeline.py serve` on this machine (via /proc)."""
    out = []
    me = os.getpid()
    for d in Path("/proc").glob("[0-9]*"):
        try:
            pid = int(d.name)
            if pid == me:
                continue
            argv = (d / "cmdline").read_bytes().split(b"\0")
        except (OSError, ValueError):
            continue
        args = [a.decode("utf-8", "replace") for a in argv if a]
        if any(a.endswith("meshy_pipeline.py") for a in args) and "serve" in args:
            out.append(pid)
    return out


def cmd_stop(args):
    """Stop every running Hero Studio: ask nicely on the known ports, then
    signal the processes by PID (TERM, then KILL)."""
    import signal
    asked = 0
    for port in {getattr(args, "port", 8877), 8877, 8765, 8766, 8767, 8878, 8879}:
        if _studio_answers("127.0.0.1", port, timeout=1.0):
            asked += 1
            try:
                import urllib.request
                _local_open(urllib.request.Request(f"http://127.0.0.1:{port}/api/quit", data=b"{}", method="POST"))
            except Exception:  # noqa: BLE001
                pass
    time.sleep(0.8)
    pids = _studio_pids()
    for pid in pids:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
    time.sleep(1.0)
    left = []
    for pid in _studio_pids():
        try:
            os.kill(pid, signal.SIGKILL)
            left.append(pid)
        except OSError:
            pass
    n = asked + len(pids)
    print(f"Hero Studio: stopped {n} running server(s)" + (f" ({len(left)} needed a hard kill)" if left else "") + "."
          if n else "Hero Studio: none was running.")
    return 0


def cmd_serve(args):
    """Serve the page. It never refuses to start (2026-10-13, the Deck: "won't
    start / won't quit"): a port held by an older Hero Studio is asked to quit;
    a port held by anything else (or a Studio that will not go) is skipped for
    the next free one. Ctrl-C and SIGTERM always end the process."""
    import signal
    runner = JobRunner(ROSTER_PATH)
    handler = make_handler(runner, ROSTER_PATH)
    srv = None
    port = args.port
    for attempt in range(30):
        try:
            srv = ThreadingHTTPServer((args.host, port), handler)
            break
        except OSError as ex:
            if ex.errno not in (98, 48, 10048):       # EADDRINUSE on Linux / macOS / Windows
                raise
        if port == args.port and _studio_answers(args.host, port):
            print(f"An older Hero Studio is on port {port} — asking it to quit …", flush=True)
            try:
                _local_open(urllib.request.Request(f"http://{args.host}:{port}/api/quit", data=b"{}", method="POST"))
            except Exception:  # noqa: BLE001
                pass
            time.sleep(1.0)
            try:
                srv = ThreadingHTTPServer((args.host, port), handler)
                break
            except OSError:
                print(f"It would not go (it predates the quit button; `meshy_pipeline.py stop` ends it).", flush=True)
        port += 1
    if srv is None:
        print(f"No free port between {args.port} and {port}. Run: python3 godot/tools/meshy_pipeline.py stop", file=sys.stderr)
        return 1
    if port != args.port:
        print(f"Port {args.port} is busy — Hero Studio is on port {port}.", flush=True)
    space.keep_quiet()
    url = f"http://{args.host}:{port}/hero_uploader/"
    try:
        HERO_STUDIO_URL_FILE.write_text(url + "\n")
    except OSError:
        pass

    def _bye(signum, frame):  # noqa: ARG001
        print("\nHero Studio stopped.", flush=True)
        os._exit(0)
    signal.signal(signal.SIGINT, _bye)
    signal.signal(signal.SIGTERM, _bye)

    rep = key_report(check=False)
    print(f"meshy_pipeline.py  {rel(Path(__file__))}  (git: {_git_head()})")
    print(f"Hero Studio  →  {url}")
    print("keys: " + "  ".join(f"{k}={r['source'] or 'MISSING'}" for k, r in rep.items()))
    print("      (paste/test keys in the page under KEYS, or run: meshy_pipeline.py doctor)")
    print("Ctrl-C (or the page's QUIT button, or `meshy_pipeline.py stop`) to stop.", flush=True)

    # (2026-10-13, the Deck: "still not even starting for me in a webpage")
    # serve never opened a page — it printed an address and waited, which
    # reads as nothing happening. Now it loads its own page once it is up,
    # says so plainly, and opens the browser on it.
    def _check_and_open():
        time.sleep(0.4)
        try:
            with _local_open(url, timeout=5) as r:
                body = r.read(4000).decode("utf-8", "replace")
            ok = "HERO STUDIO" in body.upper()
            why = "" if ok else "it answered, but not with the Studio page"
        except Exception as ex:  # noqa: BLE001
            ok, why = False, f"{type(ex).__name__}: {ex}"
        if not ok:
            print(f"!! The Studio could not load its own page ({why}).", flush=True)
            print("   Paste this terminal's output to Claude.", flush=True)
            return
        print(f"OK  the page is up. Open  {url}  in a browser.", flush=True)
        if getattr(args, "no_browser", False):
            return
        try:
            import webbrowser
            opened = webbrowser.open(url, new=2)
        except Exception:  # noqa: BLE001
            opened = False
        print("    (opened it in your browser)" if opened else
              "    (no browser could be launched from here — copy the address into one)", flush=True)
    threading.Thread(target=_check_and_open, daemon=True).start()
    srv.serve_forever()


# ── CLI ─────────────────────────────────────────────────────────────────────

def add_image_opts(ap):
    ap.add_argument("--provider", choices=["google", "runway", "openai"],
                    help="image provider (default: roster defaults.provider, else google)")
    ap.add_argument("--model", help="provider model id (see GOOGLE_MODELS / RUNWAY_MODELS)")
    ap.add_argument("--count", type=int, default=1, help="front-view candidates per entry")
    ap.add_argument("--aspect", help="override roster aspect (1:1, 3:4, 9:16, ...)")
    ap.add_argument("--ratio", help="Runway only: explicit ratio string, e.g. 1080:1440")
    ap.add_argument("--quality", choices=list(OPENAI_QUALITIES),
                    help="OpenAI only: low / medium (default) / high / auto")
    ap.add_argument("--seed", type=int, help="Runway only: seed for reproducible tweaks")
    ap.add_argument("--multiview", action="store_true",
                    help="also generate side + back views from the chosen front (feeds multi-image-to-3d)")


def add_mesh_opts(ap):
    ap.add_argument("--texture", action="store_true", help="textured output (PBR maps); the roster default")
    ap.add_argument("--no-texture", action="store_true", help="untextured draft mesh (cheaper; retexture later)")
    ap.add_argument("--no-pbr", action="store_true", help="with --texture: base color only")
    ap.add_argument("--texture-resolution", choices=sorted(MESHY_TEXTURE_RES))
    ap.add_argument("--model-type", choices=sorted(MESHY_MODEL_TYPES))
    ap.add_argument("--polycount", type=int, help="smart-topology target triangles (100-15000)")
    ap.add_argument("--ultra", action="store_true", help="standard mode: extra detail pass (costs more)")
    ap.add_argument("--low-poly", choices=("low", "high"),
                    help="meshy-7.5 only, a TEST: also make the low-poly copy (+10 credits; it lost to the budget remesh on 2026-12-20, saved for a look, never installed)")
    ap.add_argument("--pose", choices=sorted(MESHY_POSES), help="override roster pose")
    ap.add_argument("--ai-model", help="explicit Meshy ai_model (default: the roster's meshy_ai_model, meshy-7.5)")
    ap.add_argument("--image", help="explicit concept image path (single entry only)")


def common_opts(ap):
    ap.add_argument("selectors", nargs="*", default=["all"],
                    help="slugs, globs, vol5/vol6/vol7, hero/demon/prop, or all")
    ap.add_argument("--dry-run", action="store_true", help="print what would happen; no API calls")
    ap.add_argument("--overwrite", action="store_true", help="redo even if outputs exist")
    ap.add_argument("--limit", type=int, help="stop after this many entries")


def opts_from_args(args):
    o = {k: v for k, v in vars(args).items() if v not in (None, False)}
    if getattr(args, "no_pbr", False):
        o["pbr"] = False
    if getattr(args, "no_texture", False):
        o["texture"] = False
    return o


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list", help="show roster + status")
    p.add_argument("selectors", nargs="*", default=["all"])
    p.add_argument("--kind", choices=sorted(OUT_DIRS))

    p = sub.add_parser("image", help="generate concept images")
    common_opts(p); add_image_opts(p)

    p = sub.add_parser("pick", help="choose a candidate as the front/side/back view")
    p.add_argument("slug"); p.add_argument("candidate")
    p.add_argument("--view", choices=VIEWS, default="front")

    p = sub.add_parser("mesh", help="send chosen images to Meshy, install GLB")
    common_opts(p); add_mesh_opts(p)
    p.add_argument("--multiview", action="store_true",
                   help="send front+side+back (when present) to multi-image-to-3d")

    p = sub.add_parser("run", help="image then mesh")
    common_opts(p); add_image_opts(p); add_mesh_opts(p)

    p = sub.add_parser("keys", help="paste the API keys interactively (hidden input), save + test them")
    p.add_argument("providers", nargs="*", help="google runway meshy (default: all)")

    p = sub.add_parser("doctor", help="find + test the API keys (one cheap call per provider)")
    p.add_argument("providers", nargs="*", help="google runway meshy (default: all)")
    p.add_argument("--no-check", action="store_true", help="only report where keys were found")

    sub.add_parser("save", help="the page's SAVE: models + pictures to Google Drive, then git commit + push")
    sub.add_parser("drive-status", help="is Google Drive set up, and what is not on it yet")
    p = sub.add_parser("space", help="what could be cleared from this machine to free space (changes nothing), and what was cleared")
    p.add_argument("--back", default=None, metavar="WHAT", help="bring cleared files back from the Drive: all, a group, or part of a name")
    sub.add_parser("drive-push", help="upload every model and picture to Google Drive, update the manifest")
    sub.add_parser("art-optimize", help="compressed, size-capped import settings for every installed hero-art picture")
    p = sub.add_parser("slim", help="cut installed hero / demon / prop models to the game budget (Blender; originals kept in _full/)")
    p.add_argument("slugs", nargs="*", help="only these (default: every model over budget)")
    p.add_argument("--force", action="store_true", help="re-slim from the _full/ original even when in budget")
    p.add_argument("--rebuild", "--free-seams", dest="free_seams", action="store_true",
                   help="re-cut from the _full/ original by REBUILDING it (welded, fused when it is a pile of parts, new "
                        "texture coordinates, maps baked from the original): for a model the locked cut distorted. "
                        "A model in shards is rebuilt without being asked.")
    p = sub.add_parser("drive-pull", help="download the models, pictures and voice takes this checkout lacks from "
                                          "Google Drive (never replacing a file it has)")
    p.add_argument("only", nargs="*", help="only these folders, by the end of their path (e.g. voice)")
    p = sub.add_parser("maps", help="make every installed model's map files its OWN pictures (a re-cut, re-made or "
                                    "pulled model kept the maps it was first given) — tools/play.sh runs it")
    p.add_argument("slugs", nargs="*", help="only these (default: every installed model)")
    p.add_argument("--quiet", action="store_true", help="print only what changed")
    sub.add_parser("budget", help="what the models cost: per budget class, disk + video memory (measured / estimated), the heaviest sets")

    p = sub.add_parser("serve", help="serve the browser UI + JSON API")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8877)   # (2026-10-13) 8765 belongs to another program on the Deck
    p.add_argument("--no-browser", action="store_true", help="do not open the page in a browser")
    p = sub.add_parser("stop", help="stop every running Hero Studio server")
    p.add_argument("--port", type=int, default=8877)

    args = ap.parse_args()
    if args.cmd == "keys":
        return cmd_keys(args)
    if args.cmd == "doctor":
        bad = [x for x in args.providers if x not in KEY_FILES]
        if bad:
            sys.exit(f"unknown provider(s) {bad}; choose from {sorted(KEY_FILES)}")
        return cmd_doctor(args)
    if args.cmd == "serve":
        load_roster()  # validate early
        return cmd_serve(args)
    if args.cmd == "stop":
        return cmd_stop(args)
    if args.cmd in ("save", "drive-push", "drive-pull"):
        global DRIVE_LIVE
        DRIVE_LIVE = True
        if args.cmd != "drive-pull":
            n = len(drive_pending())
            print(f"{n} model/picture file(s) to put on Google Drive" + (" — this can take a few minutes" if n > 5 else ""), flush=True)
        res = (drive_pull(getattr(args, "only", None) or None) if args.cmd == "drive-pull"
               else {"save": git_save_push, "drive-push": drive_push}[args.cmd]())
        for step in res["steps"]:
            print(step)
        print("OK" if res["ok"] else "NOT OK")
        return 0 if res["ok"] else 1
    if args.cmd == "art-optimize":
        return cmd_art_optimize(args)
    if args.cmd == "slim":
        return cmd_slim(args)
    if args.cmd == "space":
        return space.main(sys.modules[__name__], args.back)
    if args.cmd == "drive-status":
        print(json.dumps(drive_status(), indent=1))
        return 0

    roster = load_roster()
    if args.cmd == "maps":
        return cmd_maps(roster, args)
    if args.cmd == "list":
        return cmd_list(roster, args)
    if args.cmd == "budget":
        return cmd_budget(roster, args)
    if args.cmd == "pick":
        e = next((e for e in roster["entries"] if e["slug"] == args.slug), None)
        if e is None:
            sys.exit(f"unknown slug {args.slug}")
        dst = set_chosen(e, args.view, args.candidate)
        print(f"chosen {args.view} → {rel(dst)}")
        return

    entries = select_entries(roster, args.selectors)
    if not entries:
        sys.exit(f"no roster entries match {args.selectors}")
    opts = opts_from_args(args)
    stages = {"image": ["image"], "mesh": ["mesh"], "run": ["image", "mesh"]}[args.cmd]
    if opts.get("image") and len(entries) != 1:
        sys.exit("--image applies to a single entry")
    est = estimate_cost(entries, opts, stages)
    print(f"{args.cmd}: {len(entries)} entr{'y' if len(entries) == 1 else 'ies'}  ~${est:.2f} estimated (rough)",
          flush=True)
    if not args.dry_run:
        # fail fast on missing keys before spending anything
        if "image" in stages:
            get_api_key(opts.get("provider") or roster["defaults"].get("provider", "google"))
        if "mesh" in stages:
            get_api_key("meshy")

    done = errors = 0
    for i, e in enumerate(entries):
        print(f"\n[{i+1}/{len(entries)}] {e['kind']}/{e['slug']} — {e['name']}", flush=True)
        try:
            if "image" in stages:
                stage_image(roster, e, opts)
            if "mesh" in stages:
                stage_mesh(roster, e, opts)
            done += 1
        except (RuntimeError, ValueError, FileNotFoundError, KeyError) as ex:
            errors += 1
            print(f"    ERROR: {ex}", file=sys.stderr, flush=True)
        if args.limit and done >= args.limit:
            print(f"\nhit --limit {args.limit}, stopping", file=sys.stderr)
            break
    print(f"\nsummary: selected={len(entries)} ok={done} errors={errors}", file=sys.stderr)
    print(f"manifest: {rel(MANIFEST_PATH)}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main() or 0)
