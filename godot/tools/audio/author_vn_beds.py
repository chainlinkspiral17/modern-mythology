#!/usr/bin/env python3
"""author_vn_beds.py — the volumes that played vol5's music (2026-09-11).

WHAT THIS FOUND. Thirty-six catalog tracks are NAMED BY A CHAPTER and
had no file at the path the catalog gave. GameEngine hands those
entries to AudioMgr.set_chapter(); the file isn't there, the chapter's
track list resolves to nothing, and AudioMgr falls through to "the
unlocked playlist" — which is vol5's four beds. So volumes 1, 2, 3, 4,
6 and 7 have all been playing D'Ambrosio's at Dawn and the cicadas,
wherever you were.

TWO CAUSES, and the second one matters more:
  · 26 were never rendered at all. The Kwik Stop's sodium
    fluorescents, Substation Nine's transformer, the hymn from another
    room — a description and nothing else.
  · 10 WERE RENDERED, as .wav, and sat on disk the whole time while
    their catalog entries pointed at a .mp3 or .ogg nobody ever made
    (see ON_DISK). Same silence, better music, worse bug. Those are
    repointed, never re-authored — this pass overwrote all ten once
    before the git status was read, which is the lesson.

For the 26, the catalog's own `desc` is the spec: each entry already
says what its track is made of. One composition each, through the
project's synth (slowstick_synth.py, stdlib-only, deterministic).

DRAFT 1 CHOICES, and what draft 2 should revisit:
  · 22050 Hz mono. These are beds — drone, hum, rain, pad — and the
    rate halves 74 MB of WAV to 37. The hiss-forward ones (rest-stop
    wind, the cicada field, the thermal above Kestrel) are the ones to
    listen to first: if they read dull on the Deck, re-render those at
    44100 by dropping `sample_rate` from the spec.
  · ~40 s at 52-64 BPM. SEAMLESS since 2026-09-12: every bed that is
    not a sting or a signature (`is_oneshot`) renders with the synth's
    `loop: true` — the boundary notes are held 2 s past the loop bar
    and the overrun is crossfaded into the head, so the world hum
    (which loops the whole file) never dips at the top. Re-render a
    bed with `--keep-level` so its normalized peak does not move.
  · Room tone, not melody. Only the hymn fragment, the Casio in the
    comic shop, the El Rancho guitar and the four stings carry a line;
    everything else is texture, because that is what the catalog's own
    prose asks for.

    python3 godot/tools/audio/author_vn_beds.py --list
    python3 godot/tools/audio/author_vn_beds.py [track_id …]
    python3 godot/tools/audio/author_vn_beds.py --keep-level [track_id …]
        (re-render at the peak the previous file had — a spec or synth
         fix that must not move a bed's normalized level)

Writes `godot/tools/audio/compositions/vn/<id>.json` (editable, the
authoring artifact) and `godot/assets/audio/bgm/<id>.wav`.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SYNTH = os.path.join(HERE, "slowstick_synth.py")
COMPS = os.path.join(HERE, "compositions", "vn")
OUT = os.path.join(ROOT, "godot", "assets", "audio", "bgm")

SR = 22050


def n(pitch, bar, beat, dur, vel):
    return {"pitch": pitch, "bar": bar, "beat": beat, "dur": dur, "vel": vel}


def hold(pitches, bar, dur, vel):
    """A chord held from the top of `bar`."""
    return [n(p, bar, 1, dur, vel) for p in pitches]


def track(instrument, gain, notes):
    return {"instrument": instrument, "gain": gain, "notes": notes}


# ── the beds ───────────────────────────────────────────────────────
# Each entry: id, tempo, and the layers. The `note` is the authorial
# read of the catalog description — keep them in sync.
BEDS = {}


def bed(tid, tempo, note, layers, trim=1.0):
    """`trim` multiplies every layer's gain at compose time — a level
    knob for the SIGNATURES, whose voices differ 20 dB in raw output
    (the fluorescent hum is a whisper, the bass thump is not) and are
    heard one at a time against the same bed."""
    BEDS[tid] = {"tempo": tempo, "note": note, "layers": layers, "trim": trim}


# ── beds that WERE rendered, under a name the catalog didn't use ───
# Ten tracks existed on disk as .wav the whole time while their catalog
# entries pointed at a .mp3 / .ogg that was never made. Same silence,
# different cause, and the more embarrassing one: the music was there.
# Nothing is authored for these — only the `src` is repointed. Do NOT
# add specs for them; rendering over an authored track is how this pass
# nearly destroyed ten of them.
ON_DISK = (
    "vol1_club_thump", "vol1_diner_ambient", "vol1_dream_drone",
    "vol1_drive_night", "vol2_ambient", "vol2_rest_stop_wind",
    "vol2_seagash_drone", "vol6_ambient", "vol7_apartment_rain",
    "vol7_rain_on_roof",
)


# ── VOLUME 1 · the diner at the crossroads ─────────────────────────
bed("vol1_ambient", 58,
    "The diner at the crossroads. D minor, the room's own hum under a "
    "pad that turns over twice and a single high note that answers "
    "nothing.",
    [track("ambient_drone", 0.30, [n("D2", 1, 1, 40, 0.42)]),
     track("fluorescent_hum", 0.10, [n("A2", 1, 1, 40, 0.30)]),
     track("slowstick_pad", 0.20,
           hold(["D3", "F3", "A3"], 1, 20, 0.28)
           + hold(["A#2", "D3", "F3"], 6, 20, 0.26)),
     track("soft_sine", 0.14, [n("A4", 4, 3, 6, 0.22),
                               n("F4", 9, 1, 8, 0.20)])])

bed("vol1_pharmacy", 54,
    "The pharmacy mirror. Bright fixtures and a tritone that will "
    "not resolve — the room is fine, the reflection is not.",
    [track("fluorescent_hum", 0.20, [n("C3", 1, 1, 38, 0.38)]),
     track("ambient_drone", 0.24, [n("A2", 1, 1, 38, 0.34)]),
     track("slowstick_pad", 0.18,
           hold(["A3", "C4", "E4"], 1, 18, 0.24)
           + hold(["A3", "C4", "D#4"], 6, 18, 0.24)),
     track("soft_sine", 0.13, [n("D#5", 4, 1, 7, 0.20),
                               n("D#5", 9, 1, 6, 0.18)])])

bed("vol1_painting", 60,
    "The painting. F major, warm, and the melody is four notes long "
    "because that is all anyone gets to see of it.",
    [track("ambient_drone", 0.20, [n("F2", 1, 1, 40, 0.30)]),
     track("slowstick_pad", 0.24,
           hold(["F3", "A3", "C4"], 1, 16, 0.28)
           + hold(["D3", "F3", "A3"], 5, 16, 0.26)
           + hold(["A#2", "D3", "F3"], 9, 14, 0.26)),
     track("soft_sine", 0.20,
           [n("C5", 2, 1, 3, 0.26), n("A4", 2, 4, 3, 0.24),
            n("F4", 3, 3, 5, 0.24), n("G4", 10, 1, 6, 0.22)])])

bed("vol1_title", 64,
    "Crossroads · title. The five-note statement, once plain and "
    "once underneath.",
    [track("ambient_drone", 0.24, [n("D2", 1, 1, 40, 0.36)]),
     track("slowstick_bass", 0.20,
           [n("D1", 1, 1, 8, 0.30), n("A#0", 5, 1, 8, 0.28),
            n("F1", 9, 1, 8, 0.28)]),
     track("slowstick_pad", 0.20,
           hold(["D3", "F3", "A3"], 1, 16, 0.26)
           + hold(["A#2", "D3", "F3"], 5, 16, 0.24)
           + hold(["F3", "A3", "C4"], 9, 14, 0.24)),
     track("slowstick_lead", 0.20,
           [n("D4", 2, 1, 2, 0.26), n("F4", 2, 3, 2, 0.24),
            n("A4", 3, 1, 3, 0.26), n("G4", 3, 4, 2, 0.22),
            n("F4", 4, 2, 5, 0.24),
            n("D4", 10, 1, 3, 0.18), n("F4", 10, 4, 5, 0.16)])])

bed("vol1_milestone_choice", 60,
    "The choice, resolved. Three notes up and the pad opens to "
    "major. Twenty-five seconds; it is a release, not a theme.",
    [track("slowstick_pad", 0.26,
           hold(["D3", "F3", "A3"], 1, 10, 0.26)
           + hold(["D3", "F#3", "A3"], 4, 12, 0.28)),
     track("ambient_drone", 0.22, [n("D2", 1, 1, 24, 0.34)]),
     track("slowstick_lead", 0.22,
           [n("A4", 3, 3, 2, 0.26), n("C#5", 4, 1, 2, 0.26),
            n("D5", 4, 3, 6, 0.28)])])

# ── VOLUME 2 · the small wood, the falls, the coast ────────────────
bed("vol2_briar_falls_night", 54,
    "Briar Falls after dark. Water in the middle distance, two "
    "chords, nothing arriving.",
    [track("rain", 0.22, [n("C3", 1, 1, 38, 0.28)]),
     track("ambient_drone", 0.26, [n("E2", 1, 1, 38, 0.36)]),
     track("slowstick_pad", 0.18,
           hold(["E3", "G3", "B3"], 1, 18, 0.24)
           + hold(["A2", "C3", "E3"], 6, 18, 0.22)),
     track("soft_sine", 0.11, [n("B4", 8, 3, 5, 0.16)])])

bed("vol2_graveyard_solo", 50,
    "The graveyard. One line, alone, over almost nothing — the solo "
    "is the point.",
    [track("ambient_drone", 0.16, [n("A1", 1, 1, 38, 0.26)]),
     track("soft_sine", 0.26,
           [n("A4", 1, 3, 4, 0.26), n("C5", 2, 3, 3, 0.24),
            n("B4", 3, 2, 5, 0.22), n("E4", 5, 1, 6, 0.24),
            n("G4", 7, 1, 4, 0.22), n("A4", 8, 2, 8, 0.24)])])

bed("vol2_milestone_seagash", 58,
    "Seagash, closed. B minor lifts to B major and holds; the siren "
    "note comes once and stops.",
    [track("ambient_drone", 0.24, [n("B1", 1, 1, 26, 0.34)]),
     track("slowstick_pad", 0.26,
           hold(["B2", "D3", "F#3"], 1, 10, 0.26)
           + hold(["B2", "D#3", "F#3"], 4, 12, 0.28)),
     track("soft_sine", 0.22, [n("F#4", 4, 2, 8, 0.26)])])

# ── VOLUME 3 · the station ─────────────────────────────────────────
bed("vol3_ambient", 60,
    "Station Omega-14. A room whose air is manufactured: hum high in "
    "the mix, a slow arp that is machinery and not music.",
    [track("ambient_drone", 0.30, [n("C1", 1, 1, 40, 0.42)]),
     track("fluorescent_hum", 0.18, [n("C3", 1, 1, 40, 0.34)]),
     track("slowstick_pad", 0.18,
           hold(["C3", "D#3", "G3", "D4"], 1, 22, 0.22)
           + hold(["G#2", "C3", "D#3"], 7, 20, 0.22)),
     track("chiptune_arp", 0.08,
           [n(p, b, be, 0.3, 0.14)
            for b in (4, 9)
            for be, p in ((1, "C5"), (2, "D#5"), (3, "G5"), (4, "D#5"))])])

bed("vol3_call_drop", 56,
    "The call drops. Everything is here and then the line isn't: the "
    "pad and the tone stop mid-bar and the drone keeps going alone.",
    [track("ambient_drone", 0.28, [n("C2", 1, 1, 34, 0.38)]),
     track("slowstick_pad", 0.22, hold(["C3", "D#3", "G3"], 1, 14, 0.26)),
     track("soft_sine", 0.20, [n("G4", 2, 1, 11, 0.24)]),
     track("fluorescent_hum", 0.12, [n("A2", 6, 1, 20, 0.26)])])

bed("vol3_milestone_choice", 54,
    "Decompression. The drone steps down a whole tone and the pad "
    "lets go of it.",
    [track("ambient_drone", 0.28, [n("C2", 1, 1, 12, 0.38),
                                   n("A#1", 4, 1, 14, 0.34)]),
     track("slowstick_pad", 0.24,
           hold(["C3", "D#3", "G3"], 1, 10, 0.26)
           + hold(["A#2", "D3", "F3"], 4, 12, 0.26))])

# ── VOLUME 4 · five AM ─────────────────────────────────────────────
bed("vol4_ambient", 52,
    "Five AM, no one around. Street air very dark, an A minor that "
    "turns once to F major seven and no one hears it.",
    [track("rain", 0.18, [n("D#1", 1, 1, 42, 0.28)]),
     track("ambient_drone", 0.28, [n("A1", 1, 1, 42, 0.40)]),
     track("slowstick_pad", 0.20,
           hold(["A2", "C3", "E3"], 1, 20, 0.26)
           + hold(["F2", "A2", "C3", "E3"], 7, 20, 0.24)),
     track("soft_sine", 0.12, [n("E4", 5, 3, 7, 0.18)])])

bed("vol4_standoff_strings", 56,
    "Five AM strings. A cluster that will not open — A, B-flat and E "
    "together — and a repeated note counting.",
    [track("ambient_drone", 0.26, [n("A1", 1, 1, 40, 0.36)]),
     track("slowstick_pad", 0.24,
           hold(["A2", "A#2", "E3"], 1, 20, 0.28)
           + hold(["A2", "A#2", "F3"], 7, 18, 0.26)),
     track("soft_sine", 0.16,
           [n("E5", b, 1, 1.5, 0.20) for b in (3, 4, 5, 8, 9)])])

bed("vol4_milestone_standoff", 58,
    "The standoff, resolved. The cluster resolves outward and the "
    "line comes down instead of holding.",
    [track("ambient_drone", 0.24, [n("A1", 1, 1, 26, 0.34)]),
     track("slowstick_pad", 0.26,
           hold(["A2", "A#2", "E3"], 1, 8, 0.26)
           + hold(["A2", "C#3", "E3"], 3, 14, 0.28)),
     track("slowstick_lead", 0.20,
           [n("E5", 3, 3, 2, 0.24), n("C#5", 4, 1, 2, 0.22),
            n("A4", 4, 3, 7, 0.24)])])

# ── VOLUME 6 · New Auburn ──────────────────────────────────────────
bed("vol6_kwik_stop_interior", 58,
    "The Kwik Stop at 11:47 PM. Sodium fluorescents forward, the "
    "beer-cooler compressor as the drone, the door chime twice.",
    [track("fluorescent_hum", 0.26, [n("A2", 1, 1, 40, 0.40)]),
     track("ambient_drone", 0.24, [n("C2", 1, 1, 40, 0.34)]),
     track("slowstick_pad", 0.14,
           hold(["C3", "D#3", "G3"], 1, 20, 0.20)
           + hold(["A#2", "D3", "F3"], 6, 20, 0.20)),
     track("soft_sine", 0.15, [n("G5", 3, 1, 2, 0.22),
                               n("D5", 3, 2, 3, 0.18),
                               n("G5", 8, 3, 2, 0.20),
                               n("D5", 8, 4, 3, 0.16)])])

bed("vol6_cosmic_comics_interior", 72,
    "Cosmic Comics, Saturday pull. A 60 Hz CRT in the back, mylar "
    "shuffle as texture, and the hand-me-down Casio's demo loop "
    "running four bars at a time because nobody stops it.",
    [track("fluorescent_hum", 0.16, [n("A2", 1, 1, 42, 0.30)]),
     track("rain", 0.10, [n("C4", 1, 1, 42, 0.18)]),
     track("slowstick_pad", 0.18,
           hold(["F3", "A3", "C4"], 1, 20, 0.24)
           + hold(["D3", "F3", "A3"], 6, 20, 0.22)),
     track("chiptune_arp", 0.14,
           [n(p, b, be, 0.45, 0.20)
            for b in (2, 3, 7, 8)
            for be, p in ((1, "F5"), (2, "A5"), (3, "C6"), (4, "A5"))])])

bed("vol6_gas_and_go_interior", 60,
    "NexCorp Gas & Go, locker four. Canopy fans as the floor, the "
    "ice-maker cycling, and the office printer ginning out the daily "
    "report in short irregular runs.",
    [track("rain", 0.20, [n("A#1", 1, 1, 42, 0.30)]),
     track("ambient_drone", 0.26, [n("D2", 1, 1, 42, 0.36)]),
     track("fluorescent_hum", 0.14, [n("A2", 1, 1, 42, 0.28)]),
     track("chiptune_arp", 0.07,
           [n("D6", 4, 1, 0.2, 0.14), n("D6", 4, 1.6, 0.2, 0.12),
            n("D6", 4, 2.1, 0.2, 0.12), n("D6", 7, 3, 0.2, 0.14),
            n("D6", 7, 3.5, 0.2, 0.12), n("D6", 10, 1, 0.2, 0.12)])])

bed("vol6_el_rancho_interior", 64,
    "El Rancho, late plate. One norteño chord held a bar longer than "
    "it should be, the dishwasher's last cycle under it.",
    [track("rain", 0.16, [n("C3", 1, 1, 42, 0.26)]),
     track("ambient_drone", 0.22, [n("A1", 1, 1, 42, 0.32)]),
     track("slowstick_pad", 0.24,
           hold(["A2", "C#3", "E3"], 1, 24, 0.28)
           + hold(["D3", "F#3", "A3"], 8, 16, 0.26)),
     track("slowstick_lead", 0.16,
           [n("E4", 5, 1, 2, 0.22), n("C#4", 5, 3, 2, 0.20),
            n("A3", 6, 1, 6, 0.22)])])

bed("vol6_live_oak_field", 60,
    "Live Oak field, two-a-days. Cicadas at 6:15 AM bright over the "
    "grass; the whistle's three short bursts once, a long way off.",
    [track("rain", 0.22, [n("A4", 1, 1, 42, 0.26)]),
     track("ambient_drone", 0.26, [n("G1", 1, 1, 42, 0.36)]),
     track("slowstick_pad", 0.16,
           hold(["G2", "B2", "D3"], 1, 20, 0.22)
           + hold(["C3", "E3", "G3"], 6, 20, 0.22)),
     track("soft_sine", 0.13, [n("D6", 5, 1, 0.6, 0.18),
                               n("D6", 5, 2, 0.6, 0.18),
                               n("D6", 5, 3, 0.9, 0.16)])])

bed("vol6_substation_nine", 56,
    "Substation Nine. The transformer is the whole piece — 60 Hz and "
    "the chain-link ringing with it. One grackle, twice, that will "
    "not leave.",
    [track("fluorescent_hum", 0.34, [n("A2", 1, 1, 40, 0.46)]),
     track("ambient_drone", 0.26, [n("A1", 1, 1, 40, 0.36)]),
     track("slowstick_lead", 0.10, [n("A#5", 4, 2, 0.5, 0.18),
                                    n("A#5", 9, 1, 0.4, 0.16)])])

bed("vol6_corporate_hum", 60,
    "Sixty-eight, year-round. The HVAC and one sine near 68 Hz. "
    "Clean. Inhuman. Nothing else is allowed in.",
    [track("rain", 0.14, [n("G1", 1, 1, 32, 0.24)]),
     track("ambient_drone", 0.34, [n("C#2", 1, 1, 32, 0.46)])])

bed("vol6_new_auburn_kitchen", 56,
    "A New Auburn house at rest — the Millers, the Hendersons, the "
    "Kowalskis. A window unit two rooms over, a refrigerator that "
    "cycles, a clock in the hall. Warm where vol6_ambient is not: "
    "these houses are inside Harmony Creek and are not of it.",
    [track("ambient_drone", 0.26, [n("G1", 1, 1, 40, 0.36)]),
     track("rain", 0.09, [n("D#1", 1, 1, 40, 0.20)]),
     track("slowstick_pad", 0.22,
           hold(["G3", "A#3", "D4"], 1, 20, 0.26)
           + hold(["D#3", "G3", "A#3"], 6, 20, 0.24)),
     track("soft_sine", 0.11, [n("D5", 4, 3, 5, 0.16),
                               n("A#4", 9, 1, 6, 0.14)])])

# ── OUTDOOR ROOM TONES (2026-12-18, THE SOUND PASS draft 6) ────────
# Twenty-five outdoor views played an indoor tone: every New Auburn porch
# and yard hummed like a kitchen ("a window unit two rooms over, a
# refrigerator that cycles"), Cape Perpetua like a Louisiana apartment.
# These three are ROOM TONES only (see ROOM_TONES below): they play on the
# Ambient bus under a view and are not catalog tracks.
bed("vol6_new_auburn_night", 54,
    "A New Auburn yard after dark — the Caldwell porch, the Kowalski "
    "driveway at ten, the Hendersons' front walk. The cicadas are loud "
    "and are most of it; under them the neighbourhood's air "
    "conditioners, a long way off. No refrigerator, no hall clock: this "
    "is outside the house.",
    [track("rain", 0.26, [n("D5", 1, 1, 42, 0.30)]),
     track("rain", 0.07, [n("D#1", 1, 1, 42, 0.18)]),
     track("ambient_drone", 0.18, [n("D1", 1, 1, 42, 0.30)]),
     track("slowstick_pad", 0.12,
           hold(["D3", "F3", "A3"], 1, 20, 0.20)
           + hold(["A#2", "D3", "F3"], 6, 20, 0.18))])

bed("vol6_new_auburn_day", 60,
    "A New Auburn yard by day — heat on the lawn, the cicadas thinner "
    "and higher than at night, a mower three streets off that never "
    "gets nearer. A parking lot at eight in the morning is the same "
    "air.",
    [track("rain", 0.20, [n("F5", 1, 1, 42, 0.26)]),
     track("ambient_drone", 0.20, [n("G1", 1, 1, 42, 0.32)]),
     track("slowstick_bass", 0.07,
           [n("G1", b, 1, 3.5, 0.18) for b in (2, 5, 8, 11)]),
     track("slowstick_pad", 0.13,
           hold(["G3", "B3", "D4"], 1, 20, 0.22)
           + hold(["E3", "G3", "B3"], 6, 20, 0.20))])

# ── THE WEATHER (2026-12-18, THE SOUND PASS draft 7) ───────────────
# Layers, not rooms: `[air:rain]` on a line plays one of these OVER the
# view's room tone, through every cut of view, until `[air:clear]`
# (AudioMgr.set_weather; resources/audio/weather.json holds their levels
# indoors, outdoors and in a car). Noise only — a pad here would be a
# second chord against whatever the room is humming. The drops are short
# bursts of the same noise at many pitches (each pitch seeds its own
# burst), scattered by a fixed sequence so every render is the same file.
_DROP_PITCHES = ["C4", "D4", "E4", "F#4", "G#4", "A#4", "C5", "D5", "E5", "F#5",
                 "G#5", "A#5", "C6", "D6", "E6", "F#6", "C#4", "D#4", "F4", "G4",
                 "A4", "B4", "C#5", "D#5", "F5", "G5", "A5", "B5", "C#6", "D#6"]


def _drops(count, beats, seed, lo_vel, hi_vel, lo_dur=0.14, hi_dur=0.42):
    """`count` drops over `beats` beats (the caller keeps them out of the
    last bar: the synth holds a note that ends there to the loop point)."""
    out = []
    x = seed
    for _k in range(count):
        x = (x * 1103515245 + 12345) & 0x7fffffff
        pos = (x >> 8) % 100000 / 100000.0 * beats
        x = (x * 1103515245 + 12345) & 0x7fffffff
        pitch = _DROP_PITCHES[(x >> 8) % len(_DROP_PITCHES)]
        x = (x * 1103515245 + 12345) & 0x7fffffff
        vel = lo_vel + (hi_vel - lo_vel) * ((x >> 8) % 1000 / 1000.0)
        x = (x * 1103515245 + 12345) & 0x7fffffff
        dur = lo_dur + (hi_dur - lo_dur) * ((x >> 8) % 1000 / 1000.0)
        out.append(n(pitch, 1 + int(pos // 4), 1 + round(pos % 4, 3), round(dur, 3), round(vel, 3)))
    return out


# 240 bpm: a beat is a quarter second, a bar one second, so the tickless
# last bar of the loop is one second in forty.
bed("air_rain", 240,
    "Steady rain: the hiss of it on everything, a body under the hiss, "
    "and the nearer drops. No pitch, no rhythm.",
    [track("rain", 0.30, [n("G5", 1, 1, 160, 0.30)]),
     track("rain", 0.20, [n("C4", 1, 1, 160, 0.28)]),
     track("rain", 0.12, [n("C2", 1, 1, 160, 0.24)]),
     track("rain", 0.26, _drops(520, 154.0, 7401, 0.10, 0.40))])

bed("air_rain_light", 240,
    "Thin rain, the kind a person walks in without getting wet: mostly "
    "the separate drops, a little hiss behind them.",
    [track("rain", 0.16, [n("G5", 1, 1, 160, 0.26)]),
     track("rain", 0.08, [n("C4", 1, 1, 160, 0.22)]),
     track("rain", 0.24, _drops(260, 154.0, 7402, 0.08, 0.34))])

bed("air_storm", 240,
    "A thunderstorm's rain: heavy, close, the low end of it up; the "
    "thunder is a spot effect (vn_thunder), not part of the loop.",
    [track("rain", 0.36, [n("G5", 1, 1, 160, 0.34)]),
     track("rain", 0.30, [n("C4", 1, 1, 160, 0.32)]),
     track("rain", 0.26, [n("C2", 1, 1, 160, 0.30)]),
     track("rain", 0.30, _drops(900, 154.0, 7403, 0.14, 0.46))])

bed("vol1_apron_night", 240,
    "The Missing Link's apron at night: an open lot beside a highway "
    "nobody is on, the wind across it, the hum of the awning's tube "
    "lights. The rain on it is the weather layer's.",
    [track("wind", 0.44, [n("D2", 1, 1, 160, 0.30)]),
     track("wind", 0.12, [n("C4", 1, 1, 160, 0.20)]),
     track("fluorescent_hum", 0.30, [n("A#2", 1, 1, 160, 0.30)])])

bed("vol6_two_lane", 62,
    "The New Auburn two-lane from inside the cab. Tire hiss, the "
    "engine's note, and a figure that comes around every eight bars "
    "the way the mile markers do.",
    [track("rain", 0.20, [n("A#1", 1, 1, 42, 0.30)]),
     track("ambient_drone", 0.24, [n("D2", 1, 1, 42, 0.34)]),
     track("slowstick_bass", 0.16,
           [n("D1", b, 1, 2.0, 0.26) for b in range(1, 12)]),
     track("slowstick_pad", 0.16,
           hold(["D3", "F3", "A3"], 1, 20, 0.22)
           + hold(["A#2", "D3", "F3"], 6, 20, 0.20)),
     track("soft_sine", 0.10, [n("A4", 5, 1, 3, 0.16),
                               n("F4", 5, 4, 4, 0.14)])])

# ── VOLUME 7 · Smolvud ─────────────────────────────────────────────
bed("vol7_ambient", 54,
    "Smolvud. Coastal air very low, E minor turning to C major seven "
    "— the town knows you have arrived before you do.",
    [track("rain", 0.13, [n("F1", 1, 1, 42, 0.24)]),
     track("ambient_drone", 0.28, [n("E1", 1, 1, 42, 0.40)]),
     track("slowstick_pad", 0.22,
           hold(["E3", "G3", "B3"], 1, 16, 0.26)
           + hold(["C3", "E3", "G3", "B3"], 5, 16, 0.24)
           + hold(["A2", "C3", "E3"], 9, 14, 0.24)),
     track("soft_sine", 0.13, [n("B4", 4, 3, 6, 0.18),
                               n("E5", 10, 1, 6, 0.16)])])

bed("vol7_hymn_fragment", 60,
    "A German hymn on a far piano in another room of the house. Six "
    "notes, played twice, the second time quieter — it is not for "
    "you and it does not finish.",
    [track("ambient_drone", 0.16, [n("G1", 1, 1, 42, 0.26)]),
     track("slowstick_pad", 0.14,
           hold(["G2", "B2", "D3"], 1, 20, 0.20)
           + hold(["C3", "E3", "G3"], 7, 18, 0.18)),
     track("slowstick_lead", 0.18,
           [n("G4", 1, 3, 2, 0.24), n("A4", 2, 1, 2, 0.22),
            n("B4", 2, 3, 2, 0.24), n("G4", 3, 1, 2, 0.22),
            n("D5", 3, 3, 3, 0.24), n("B4", 4, 2, 5, 0.22),
            n("G4", 7, 3, 2, 0.16), n("A4", 8, 1, 2, 0.14),
            n("B4", 8, 3, 2, 0.16), n("G4", 9, 1, 6, 0.14)])])

bed("vol7_bread_table", 58,
    "Bread, table, family. Kitchen fire low in the room, C major "
    "warm, and the hymn from the other room reaching four notes in.",
    [track("rain", 0.16, [n("G1", 1, 1, 42, 0.26)]),
     track("ambient_drone", 0.22, [n("C2", 1, 1, 42, 0.32)]),
     track("slowstick_pad", 0.24,
           hold(["C3", "E3", "G3"], 1, 20, 0.28)
           + hold(["F3", "A3", "C4"], 7, 20, 0.26)),
     track("slowstick_lead", 0.14,
           [n("G4", 4, 1, 2, 0.18), n("A4", 4, 3, 2, 0.16),
            n("B4", 5, 1, 2, 0.18), n("G4", 5, 3, 5, 0.16)])])

bed("vol7_cabin_woodstove", 54,
    "The cabin's woodstove. A damper tick, a log settling at the "
    "back of the firebox, and the plank floor cooling — F major with "
    "the sixth in it so the warmth has an edge.",
    [track("rain", 0.11, [n("D#1", 1, 1, 42, 0.22)]),
     track("ambient_drone", 0.26, [n("F1", 1, 1, 42, 0.36)]),
     track("slowstick_pad", 0.22,
           hold(["F3", "A3", "C4", "D4"], 1, 22, 0.26)
           + hold(["D3", "F3", "A3"], 8, 16, 0.24)),
     track("chiptune_arp", 0.06, [n("F5", 3, 2, 0.15, 0.14),
                                  n("F5", 6, 1, 0.15, 0.12),
                                  n("C5", 9, 3, 0.3, 0.12)])])

bed("vol7_kestrel_circle", 50,
    "Kestrel, wind above. The thermal is bright and continuous; the "
    "bird's cry is small, high and very far, and comes twice.",
    [track("rain", 0.28, [n("C5", 1, 1, 42, 0.30)]),
     track("ambient_drone", 0.28, [n("B1", 1, 1, 42, 0.38)]),
     track("slowstick_pad", 0.16,
           hold(["B2", "D3", "F#3"], 1, 22, 0.22)
           + hold(["G2", "B2", "D3"], 8, 16, 0.20)),
     track("soft_sine", 0.10, [n("F#6", 4, 3, 0.8, 0.16),
                               n("F#6", 9, 2, 0.7, 0.14)])])

bed("vol7_marina_morning", 62,
    "The marina. Halyard tap on an aluminum mast — irregular, never "
    "on the beat — dock-line creak underneath, one gull a long way "
    "off.",
    [track("ambient_drone", 0.24, [n("D2", 1, 1, 42, 0.34)]),
     track("slowstick_pad", 0.18,
           hold(["D3", "F#3", "A3"], 1, 20, 0.24)
           + hold(["B2", "D3", "F#3"], 7, 20, 0.22)),
     track("chiptune_arp", 0.09,
           [n("A5", 2, 1.3, 0.15, 0.16), n("A5", 3, 2.7, 0.15, 0.14),
            n("A5", 5, 1.1, 0.15, 0.15), n("A5", 6, 3.4, 0.15, 0.13),
            n("A5", 8, 2.2, 0.15, 0.15), n("A5", 10, 1.7, 0.15, 0.13)]),
     track("soft_sine", 0.10, [n("D6", 6, 1, 1.2, 0.14)])])

bed("vol7_headland", 240,
    "Cape Perpetua. The wind off the water over the spruce and the surf "
    "under it, low and wide; no town in it. (Draft 8: real wind and a "
    "ten-second swell; draft 6 had a chord and a hiss.)",
    [track("wind", 0.50, [n("D2", 1, 1, 160, 0.34)]),
     track("wind", 0.20, [n("A3", 1, 1, 160, 0.26)]),
     track("surf", 0.42, [n("B3", 1, 1, 160, 0.34)])])

bed("vol7_cedar_stand", 240,
    "Outside Tem's cabin: the porch, the clearing, the road up through "
    "the Sitka stand. Wind high in the cedars, the creek behind the "
    "cabin (\"a small cold thread of sound\"), the forest dripping. The "
    "rain itself is the weather layer's, not this tone's.",
    [track("wind", 0.46, [n("C2", 1, 1, 160, 0.32)]),
     track("wind", 0.16, [n("G3", 1, 1, 160, 0.24)]),
     track("rain", 0.07, [n("E5", 1, 1, 160, 0.22)]),
     track("rain", 0.16, _drops(90, 154.0, 7411, 0.10, 0.30, 0.10, 0.30))])

bed("vol7_smolvud_street", 240,
    "Main Street, Smolvud: a town of seventeen hundred a few blocks from "
    "the water. The wind down the street, the surf far off under it. No "
    "traffic to speak of. The rain on it is the weather layer's.",
    [track("wind", 0.40, [n("E2", 1, 1, 160, 0.30)]),
     track("wind", 0.14, [n("D4", 1, 1, 160, 0.22)]),
     track("surf", 0.14, [n("B3", 1, 1, 160, 0.26)])])

bed("vol7_shore", 240,
    "The jetty at the river mouth, Smolvud: a shorter wave than the "
    "headland's, close, and the wind along the water.",
    [track("surf", 0.46, [n("D4", 1, 1, 128, 0.34)]),
     track("wind", 0.30, [n("E2", 1, 1, 128, 0.30)])])

bed("vol7_painting_room", 50,
    "The painting room. Turpentine uncorked, a brush tap, the close "
    "attentive breath of someone looking — so three notes and a lot "
    "of room.",
    [track("ambient_drone", 0.22, [n("A1", 1, 1, 42, 0.32)]),
     track("slowstick_pad", 0.20,
           hold(["A2", "C3", "E3"], 1, 22, 0.24)
           + hold(["F2", "A2", "C3", "E3"], 8, 16, 0.22)),
     track("soft_sine", 0.18, [n("E4", 3, 1, 5, 0.22),
                               n("C5", 6, 3, 4, 0.20),
                               n("A4", 10, 1, 6, 0.18)])])

bed("vol7_loft_dust", 56,
    "The loft at four. Hayloft settle, a sparrow in the eaves, and "
    "the four-o'clock sun on warm wood — C to G, and the sparrow "
    "does not stay.",
    [track("rain", 0.10, [n("F#1", 1, 1, 42, 0.20)]),
     track("ambient_drone", 0.22, [n("C2", 1, 1, 42, 0.32)]),
     track("slowstick_pad", 0.24,
           hold(["C3", "E3", "G3"], 1, 20, 0.26)
           + hold(["G2", "B2", "D3"], 7, 20, 0.24)),
     track("soft_sine", 0.11, [n("G5", 5, 2, 0.4, 0.16),
                               n("B5", 5, 2.5, 0.4, 0.14),
                               n("G5", 5, 3.1, 0.6, 0.14)])])

bed("vol7_shop_signal_bell", 60,
    "The shop's signal bell. Door-spring chime at the top and again "
    "when someone leaves, the till's small click between, and the "
    "floorboard that always pops under the second step.",
    [track("ambient_drone", 0.22, [n("G2", 1, 1, 40, 0.32)]),
     track("slowstick_pad", 0.20,
           hold(["G3", "B3", "D4"], 1, 18, 0.24)
           + hold(["E3", "G3", "B3"], 6, 18, 0.22)),
     track("soft_sine", 0.18, [n("D6", 1, 1, 1.2, 0.24),
                               n("G5", 1, 1.6, 1.6, 0.20),
                               n("D6", 7, 1, 1.2, 0.20),
                               n("G5", 7, 1.6, 1.8, 0.18)]),
     track("chiptune_arp", 0.06, [n("B5", 4, 2, 0.12, 0.14),
                                  n("G3", 9, 3, 0.25, 0.12)])])

bed("vol7_milestone_bell", 56,
    "Aria rings the bell. Her signature made literal: a strike, "
    "three seconds of held silence, again, and the pad arriving "
    "only under the third.",
    [track("soft_sine", 0.30, [n("D6", 1, 1, 2.5, 0.30),
                               n("D6", 3, 1, 2.5, 0.28),
                               n("D6", 5, 1, 4.0, 0.30)]),
     track("ambient_drone", 0.22, [n("D2", 5, 1, 18, 0.32)]),
     track("slowstick_pad", 0.22, hold(["D3", "F#3", "A3"], 5, 16, 0.26))])


# ── VOLUME 5 · three tracks a PLAYER VERB asks for ─────────────────
# Not chapter beds. Each of these is reached by something the player
# does, and each played nothing: the Fool's diner has two jukebox 45s
# as usable items (`play_jukebox_track` in resources/games/fool/
# items.json) whose files never existed, and the Music Player's TAPE
# REEL skin unlocks on having HEARD Elicia's solo theme — a file that
# has never existed, so the skin could not be reached at all.

bed("vol5_noon_room_room", 104,
    "NOON ROOM ROOM — the lunch-service jukebox 45. An accordion "
    "B-side from a Lake Charles wedding band, 1991, and whoever set "
    "the brass mic by the dance floor heard everything in the room. A "
    "two-step in G: bass on the one and the three, the chuck between "
    "them, and a tune that goes around twice because that is how long "
    "a 45 gives you.",
    [track("slowstick_bass", 0.24,
           [n(p, b, be, 0.7, 0.30)
            for b in range(1, 17)
            for be, p in ((1, "G1"), (3, "D2"))]),
     track("chiptune_arp", 0.10,
           [n(p, b, be, 0.22, 0.16)
            for b in range(1, 17)
            for be in (2, 4)
            for p in ("G4", "B4", "D5")]),
     track("slowstick_pad", 0.14,
           hold(["G2", "B2", "D3"], 1, 16, 0.20)
           + hold(["C3", "E3", "G3"], 9, 8, 0.20)
           + hold(["D3", "F#3", "A3"], 11, 8, 0.20)
           + hold(["G2", "B2", "D3"], 13, 16, 0.20)),
     track("slowstick_lead", 0.24,
           [n("D5", 1, 1, 1, 0.28), n("G5", 1, 2, 1, 0.26),
            n("B5", 1, 3, 1, 0.26), n("A5", 1, 4, 1, 0.24),
            n("G5", 2, 1, 2, 0.28), n("D5", 2, 3, 2, 0.24),
            n("E5", 3, 1, 1, 0.26), n("D5", 3, 2, 1, 0.24),
            n("C5", 3, 3, 2, 0.26),
            n("B4", 4, 1, 2, 0.26), n("D5", 4, 3, 2, 0.24),
            n("D5", 5, 1, 1, 0.28), n("G5", 5, 2, 1, 0.26),
            n("B5", 5, 3, 1, 0.26), n("D6", 5, 4, 1, 0.24),
            n("B5", 6, 1, 2, 0.28), n("G5", 6, 3, 2, 0.24),
            n("A5", 7, 1, 1, 0.26), n("B5", 7, 2, 1, 0.24),
            n("A5", 7, 3, 2, 0.26),
            n("G5", 8, 1, 4, 0.28),
            n("E5", 9, 1, 1, 0.26), n("G5", 9, 2, 1, 0.26),
            n("E5", 9, 3, 1, 0.24), n("C5", 9, 4, 1, 0.24),
            n("E5", 10, 1, 3, 0.26),
            n("F#5", 11, 1, 1, 0.26), n("A5", 11, 2, 1, 0.26),
            n("F#5", 11, 3, 2, 0.24),
            n("D5", 12, 1, 3, 0.26),
            n("D5", 13, 1, 1, 0.28), n("G5", 13, 2, 1, 0.26),
            n("B5", 13, 3, 1, 0.26), n("A5", 13, 4, 1, 0.24),
            n("G5", 14, 1, 2, 0.28), n("D5", 14, 3, 2, 0.24),
            n("E5", 15, 1, 1, 0.26), n("D5", 15, 2, 1, 0.24),
            n("C5", 15, 3, 2, 0.26),
            n("B4", 16, 1, 1, 0.26), n("G4", 16, 2, 4, 0.28)])])

bed("vol5_where_the_bar_used_to_be", 62,
    "WHERE THE BAR USED TO BE — the evening-service 45. Solo piano, "
    "after hours, recorded in this diner in 1979 when there was still "
    "a piano. A minor, no rhythm section, and every phrase comes down "
    "instead of up. The piano was sold the year you started.",
    [track("slowstick_pad", 0.12,
           hold(["A2", "C3", "E3"], 1, 16, 0.16)
           + hold(["F2", "A2", "C3"], 5, 12, 0.15)
           + hold(["D2", "F2", "A2"], 8, 12, 0.15)
           + hold(["E2", "G#2", "B2"], 11, 10, 0.16)),
     track("slowstick_lead", 0.26,
           [n("E5", 1, 2, 2, 0.28), n("C5", 1, 4, 1, 0.24),
            n("A4", 2, 1, 3, 0.28),
            n("B4", 3, 1, 1, 0.24), n("C5", 3, 2, 1, 0.26),
            n("B4", 3, 3, 2, 0.24),
            n("A4", 4, 1, 4, 0.26),
            n("C5", 5, 2, 2, 0.26), n("A4", 5, 4, 1, 0.22),
            n("F4", 6, 1, 4, 0.26),
            n("G4", 7, 2, 1, 0.24), n("F4", 7, 3, 2, 0.24),
            n("E4", 8, 1, 4, 0.26),
            n("D5", 9, 2, 2, 0.26), n("C5", 9, 4, 1, 0.22),
            n("A4", 10, 1, 4, 0.26),
            n("B4", 11, 1, 1, 0.24), n("G#4", 11, 2, 1, 0.24),
            n("E4", 11, 3, 2, 0.26),
            n("A4", 12, 1, 6, 0.28)])])

bed("vol5_elicia_theme_solo", 54,
    "Elicia · Tape Reel. Cassette-spool noise and a soft sustained "
    "voice-tone with no vocal in it — the sound of a reel turning "
    "with someone's silence on it. This gates the Music Player's TAPE "
    "REEL skin, which nobody could reach.",
    [track("rain", 0.16, [n("A#3", 1, 1, 34, 0.24)]),
     track("ambient_drone", 0.22, [n("D2", 1, 1, 34, 0.32)]),
     track("slowstick_pad", 0.16,
           hold(["D3", "F3", "A3"], 1, 18, 0.22)
           + hold(["A#2", "D3", "F3"], 6, 14, 0.20)),
     track("soft_sine", 0.24, [n("A4", 2, 1, 9, 0.26),
                               n("F4", 6, 3, 8, 0.22)])])


# ── the gauntlet's scenario B-sides ────────────────────────────────
# Fifteen catalog entries describe one bed per (arcana × difficulty)
# across the first five arcana — twenty of the 88 scenarios. Each is
# a TIME OF DAY as much as a difficulty: easy is afternoon light,
# medium is the working evening, hard is the small hours. None had a
# file and nothing played them; every board used the location bed.
# `_BGM_BY_SCENARIO` in TarotGauntletGame now prefers these.
#
# These are longer than the chapter beds (12-14 bars) because a
# scenario run is minutes, not a page.

bed("vol5_sinking_feeling", 52,
    "Magician · easy. Afternoon sun on the cathedral skylights, low "
    "river lap outside, a distant freight horn. The riverside knowing "
    "what's coming and taking its time about it.",
    [track("rain", 0.14, [n("D#1", 1, 1, 56, 0.24)]),
     track("ambient_drone", 0.26, [n("C2", 1, 1, 56, 0.36)]),
     track("slowstick_pad", 0.20,
           hold(["C3", "E3", "G3"], 1, 24, 0.24)
           + hold(["A2", "C3", "E3"], 7, 24, 0.22)
           + hold(["F2", "A2", "C3"], 13, 12, 0.22)),
     track("soft_sine", 0.12, [n("G3", 5, 1, 6, 0.18),
                               n("G3", 11, 3, 7, 0.16)])])

bed("vol5_watch_party", 58,
    "Magician · medium. TV-room hum, the Pomegranate Hour theme "
    "bleeding through one wall, a far laugh from someone who isn't "
    "supposed to be in the house.",
    [track("fluorescent_hum", 0.16, [n("A2", 1, 1, 56, 0.30)]),
     track("ambient_drone", 0.24, [n("A1", 1, 1, 56, 0.34)]),
     track("slowstick_pad", 0.18,
           hold(["A2", "C3", "E3"], 1, 24, 0.24)
           + hold(["D3", "F3", "A3"], 7, 24, 0.22)
           + hold(["E3", "G3", "B3"], 13, 12, 0.22)),
     track("chiptune_arp", 0.08,
           [n(p, b, be, 0.35, 0.14)
            for b in (4, 10)
            for be, p in ((1, "E5"), (2, "A5"), (3, "C6"), (4, "A5"))]),
     track("soft_sine", 0.10, [n("C6", 8, 3, 0.8, 0.14)])])

bed("vol5_blow_out_the_candles", 50,
    "Magician · hard. Full moon over the river, the bank making a "
    "noise the bank should not be making, candle hiss, a rager house "
    "party a long way downstream.",
    [track("rain", 0.18, [n("A#1", 1, 1, 56, 0.28)]),
     track("ambient_drone", 0.30, [n("F1", 1, 1, 56, 0.42)]),
     track("slowstick_pad", 0.18,
           hold(["F2", "G#2", "C3"], 1, 26, 0.24)
           + hold(["D#2", "G2", "A#2"], 8, 24, 0.22)),
     track("slowstick_bass", 0.14,
           [n("F1", b, 1, 1.2, 0.24) for b in (5, 9, 13)]),
     track("soft_sine", 0.10, [n("C5", 6, 3, 5, 0.14),
                               n("G#4", 12, 1, 6, 0.12)])])

bed("vol5_cicada_session", 54,
    "Priestess · easy. 9:18 PM. The cicadas outside louder than they "
    "should be, the booth's red record light, the reel fresh.",
    [track("rain", 0.24, [n("A4", 1, 1, 56, 0.28)]),
     track("ambient_drone", 0.24, [n("E1", 1, 1, 56, 0.34)]),
     track("slowstick_pad", 0.18,
           hold(["E3", "G3", "B3"], 1, 24, 0.24)
           + hold(["C3", "E3", "G3"], 7, 24, 0.22)
           + hold(["A2", "C3", "E3"], 13, 12, 0.22)),
     track("soft_sine", 0.11, [n("B4", 6, 1, 6, 0.16)])])

bed("vol5_long_quiet", 50,
    "Priestess · medium. 11:02 PM, confessional hour. The cicadas "
    "have gone and what is left is the booth's own noise floor.",
    [track("rain", 0.10, [n("C3", 1, 1, 56, 0.20)]),
     track("ambient_drone", 0.28, [n("E1", 1, 1, 56, 0.38)]),
     track("slowstick_pad", 0.16,
           hold(["E3", "G3", "B3"], 1, 28, 0.22)
           + hold(["A2", "C3", "E3"], 9, 24, 0.20)),
     track("soft_sine", 0.12, [n("E4", 4, 1, 9, 0.16),
                               n("B4", 12, 1, 8, 0.14)])])

bed("vol5_tape_witness", 48,
    "Priestess · hard. 2:14 AM, off the books. The truth-teller is "
    "already in the booth and the cathedral is dark on the other side "
    "of the glass.",
    [track("ambient_drone", 0.32, [n("D#1", 1, 1, 56, 0.44)]),
     track("rain", 0.09, [n("A#3", 1, 1, 56, 0.18)]),
     track("slowstick_pad", 0.16,
           hold(["D#3", "F#3", "A#3"], 1, 28, 0.22)
           + hold(["C#3", "F3", "G#3"], 9, 24, 0.20)),
     track("soft_sine", 0.10, [n("A#4", 7, 3, 7, 0.14)])])

bed("vol5_static_bloom", 56,
    "Empress · easy. Friday dinner on Nicola's riverboat: first "
    "arrivals setting the long table, the garden deck still in "
    "season.",
    [track("ambient_drone", 0.22, [n("G1", 1, 1, 56, 0.32)]),
     track("slowstick_pad", 0.24,
           hold(["G3", "B3", "D4"], 1, 24, 0.26)
           + hold(["C3", "E3", "G3"], 7, 24, 0.24)
           + hold(["D3", "F#3", "A3"], 13, 12, 0.24)),
     track("soft_sine", 0.16, [n("D5", 3, 3, 5, 0.20),
                               n("B4", 9, 1, 6, 0.18),
                               n("G4", 14, 1, 6, 0.18)])])

bed("vol5_harvest_dinner", 52,
    "Empress · medium. Late autumn. Frasier on the bank walking "
    "slow. The garden deck has cooled and the table is set anyway.",
    [track("rain", 0.12, [n("F1", 1, 1, 56, 0.22)]),
     track("ambient_drone", 0.26, [n("G1", 1, 1, 56, 0.36)]),
     track("slowstick_pad", 0.20,
           hold(["G3", "A#3", "D4"], 1, 26, 0.24)
           + hold(["D#3", "G3", "A#3"], 9, 24, 0.22)),
     track("soft_sine", 0.12, [n("D5", 5, 1, 7, 0.18),
                               n("A#4", 12, 3, 6, 0.16)])])

bed("vol5_ice_in_the_river", 46,
    "Empress · hard. 11:14 PM, late February. The river has ice in "
    "it for the first time in a decade and everyone at the table "
    "knows.",
    [track("rain", 0.16, [n("C5", 1, 1, 56, 0.24)]),
     track("ambient_drone", 0.30, [n("C2", 1, 1, 56, 0.40)]),
     track("slowstick_pad", 0.16,
           hold(["C3", "D#3", "G3"], 1, 28, 0.22)
           + hold(["G#2", "C3", "D#3"], 9, 24, 0.20)),
     track("soft_sine", 0.10, [n("G5", 8, 1, 4, 0.14)])])

# ── the six B-sides whose CATALOG TEXT had drifted off the board ───
# The B-side descriptions were written for an earlier staging. Six of
# them name a room the scenario no longer happens in: the Emperor's
# three describe a COURTHOUSE (brass clock, radiator, appellate
# hearing) and the board is D'Ambrosio's riverboat; the Hierophant's
# three describe a BBS NIGHT and a ham band, and the board is a Sunday
# circuit — St Jude's after the service, table 17 at brunch, the park
# bandstand at 3:18 PM. Authored from setup_*.json, which carries the
# board as it is; RETITLE below corrects the catalog text to match.
# (The other nine descriptions had drifted only in their clock, and
# the beds read the same at any hour of an evening, so those keep
# their music and take a corrected desc.)

bed("vol5_docket", 62,
    "Emperor · easy — THE FRIDAY HELM. D'Ambrosio's, 8:14 PM, a "
    "normal Friday. The dining room through the wall, the pass bell, "
    "and a service that is running itself. D major, and the pulse is "
    "the room's, not the music's.",
    [track("ambient_drone", 0.24, [n("D2", 1, 1, 56, 0.34)]),
     track("rain", 0.13, [n("G3", 1, 1, 56, 0.22)]),
     track("slowstick_bass", 0.14,
           [n("D1", b, 1, 1.4, 0.24) for b in range(1, 15, 2)]),
     track("slowstick_pad", 0.22,
           hold(["D3", "F#3", "A3"], 1, 24, 0.26)
           + hold(["G3", "B3", "D4"], 7, 24, 0.24)
           + hold(["A2", "C#3", "E3"], 13, 12, 0.24)),
     track("chiptune_arp", 0.06, [n("A5", 4, 2.4, 0.14, 0.14),
                                  n("A5", 9, 1.7, 0.14, 0.12),
                                  n("D6", 12, 3.2, 0.14, 0.12)])])

bed("vol5_first_session", 54,
    "Emperor · medium — NINE-OH-SIX. The riverboat at 9:06 AM, the "
    "produce contract renewed or not. An empty dining room, a cooler "
    "cycling, morning light on water, and a telephone that is going "
    "to ring.",
    [track("ambient_drone", 0.26, [n("G1", 1, 1, 56, 0.36)]),
     track("rain", 0.10, [n("A#3", 1, 1, 56, 0.18)]),
     track("slowstick_pad", 0.20,
           hold(["G3", "B3", "D4"], 1, 26, 0.24)
           + hold(["E3", "G3", "B3"], 9, 24, 0.22)),
     track("soft_sine", 0.14, [n("D5", 5, 1, 7, 0.18),
                               n("B4", 12, 3, 6, 0.16)])])

bed("vol5_appeal", 66,
    "Emperor · hard — SIX WEEKS APART. Sunday brunch, the first "
    "Sunday of an even month, and the room is full. Busier than the "
    "other two: a murmur that never resolves into words, a chord that "
    "changes more often than it wants to, and a figure that keeps "
    "almost starting.",
    [track("rain", 0.20, [n("D#3", 1, 1, 56, 0.28)]),
     track("ambient_drone", 0.24, [n("A1", 1, 1, 56, 0.34)]),
     track("slowstick_pad", 0.20,
           hold(["A2", "C3", "E3"], 1, 16, 0.24)
           + hold(["D3", "F3", "A3"], 5, 16, 0.22)
           + hold(["A2", "C3", "F3"], 9, 16, 0.22)
           + hold(["E3", "G#3", "B3"], 13, 12, 0.24)),
     track("soft_sine", 0.12, [n("E5", 3, 3, 2, 0.16),
                               n("C5", 7, 1, 2, 0.15),
                               n("E5", 11, 3, 2, 0.16),
                               n("A4", 14, 1, 5, 0.14)])])

bed("vol5_green_phosphor", 50,
    "Hierophant · easy — THE SERVICE HAS ENDED. St Jude's, 10:42 AM "
    "Sunday. The nave emptying: one organ chord still coming out of "
    "the stone a long time after the hands left it, feet on tile, and "
    "the light through glass nobody has cleaned this year.",
    [track("ambient_drone", 0.30, [n("C2", 1, 1, 56, 0.40)]),
     track("slowstick_pad", 0.26,
           hold(["C3", "E3", "G3", "C4"], 1, 30, 0.28)
           + hold(["F3", "A3", "C4"], 10, 24, 0.24)),
     track("soft_sine", 0.14, [n("G4", 6, 1, 9, 0.18),
                               n("E4", 13, 1, 8, 0.16)]),
     track("chiptune_arp", 0.05, [n("C4", 4, 2, 0.2, 0.12),
                                  n("C4", 4, 2.9, 0.2, 0.10),
                                  n("C4", 8, 3.4, 0.2, 0.11)])])

bed("vol5_long_signal", 58,
    "Hierophant · medium — TABLE SEVENTEEN. D'Ambrosio's, 11:47 AM, "
    "table 17 at the stern rail. The river going past under the "
    "brunch, cutlery finding itself, and a conversation that has not "
    "started yet and both people know it.",
    [track("rain", 0.16, [n("C4", 1, 1, 56, 0.24)]),
     track("ambient_drone", 0.22, [n("F1", 1, 1, 56, 0.32)]),
     track("slowstick_pad", 0.24,
           hold(["F3", "A3", "C4"], 1, 26, 0.26)
           + hold(["A#2", "D3", "F3"], 9, 24, 0.24)),
     track("chiptune_arp", 0.06, [n("C6", 3, 1.8, 0.12, 0.13),
                                  n("F5", 6, 3.3, 0.12, 0.12),
                                  n("C6", 11, 2.1, 0.12, 0.12)]),
     track("soft_sine", 0.12, [n("C5", 7, 1, 7, 0.16)])])

bed("vol5_broadcast_night", 56,
    "Hierophant · hard — THE SECOND PHONE CALL. The park bandstand, "
    "3:18 PM, after brunch. Open air, a band shell with nothing in "
    "it, and a two-note ring that comes back once — the first call "
    "you could let go.",
    [track("rain", 0.18, [n("G3", 1, 1, 56, 0.26)]),
     track("ambient_drone", 0.26, [n("D2", 1, 1, 56, 0.36)]),
     track("slowstick_pad", 0.18,
           hold(["D3", "F3", "A3"], 1, 26, 0.24)
           + hold(["A#2", "D3", "F3"], 9, 24, 0.22)),
     track("soft_sine", 0.16, [n("A5", 5, 1, 0.7, 0.20),
                               n("F5", 5, 1.9, 0.9, 0.18),
                               n("A5", 12, 1, 0.7, 0.18),
                               n("F5", 12, 1.9, 1.1, 0.16)])])


# ── the endings ────────────────────────────────────────────────────
# Every gauntlet run ends on a win screen or on a named Finale, and
# neither played anything but a one-shot SFX. Two shared stings for
# all 22 arcana, then the eleven named Magician / Priestess finales
# that can actually fire. Stings are 6-8 bars (25-35 s): they play
# over a screen the player reads, then the rotation comes back.

bed("vol5_gauntlet_win", 56,
    "THE LEAP (won). The shared win sting. A minor opens to C major "
    "and stays there — the only cadence in the gauntlet's music, "
    "because winning is the only thing here that resolves.",
    [track("ambient_drone", 0.24, [n("A1", 1, 1, 28, 0.34)]),
     track("slowstick_pad", 0.28,
           hold(["A2", "C3", "E3"], 1, 10, 0.26)
           + hold(["C3", "E3", "G3"], 4, 16, 0.30)),
     track("slowstick_lead", 0.22,
           [n("E4", 3, 3, 2, 0.24), n("G4", 4, 1, 2, 0.26),
            n("C5", 4, 3, 8, 0.28)])])

bed("vol5_gauntlet_loss", 52,
    "TWENTY-FOUR HOURS (reversed). The shared loss sting. The same "
    "two chords as the win, taken the other way and left open: C "
    "major down to A minor and no third note.",
    [track("ambient_drone", 0.26, [n("A1", 1, 1, 28, 0.36)]),
     track("slowstick_pad", 0.26,
           hold(["C3", "E3", "G3"], 1, 10, 0.26)
           + hold(["A2", "C3", "E3"], 4, 16, 0.26)),
     track("soft_sine", 0.18, [n("C5", 3, 3, 3, 0.22),
                               n("A4", 5, 1, 9, 0.20)])])

# Magician · seven finales, seven stings.
bed("vol5_finale_steamboat_sails", 54,
    "THE STEAMBOAT SAILS. The wheel turns once though no one is "
    "touching it; then the bank slumps a long way off; then a held "
    "tone that has decided to be fine about it.",
    [track("ambient_drone", 0.26, [n("C2", 1, 1, 30, 0.36)]),
     track("chiptune_arp", 0.08, [n("C4", 2, 1, 0.3, 0.16),
                                  n("C4", 2, 2.2, 0.3, 0.14),
                                  n("C4", 2, 3.6, 0.3, 0.12)]),
     track("slowstick_pad", 0.24,
           hold(["C3", "D#3", "G3"], 1, 12, 0.26)
           + hold(["G#2", "C3", "D#3"], 5, 14, 0.24)),
     track("soft_sine", 0.16, [n("G4", 6, 1, 8, 0.20)])])

bed("vol5_finale_river_takes_bank", 50,
    "THE RIVER TAKES THE BANK. A building giving up, rendered as a "
    "half-degree slide that does not stop where a slide should.",
    [track("ambient_drone", 0.30, [n("C2", 1, 1, 28, 0.40)]),
     track("slowstick_pad", 0.24,
           hold(["C3", "D#3", "G3"], 1, 12, 0.26)
           + hold(["B2", "D3", "F#3"], 5, 14, 0.24)),
     track("rain", 0.18, [n("F1", 3, 1, 22, 0.28)])])

bed("vol5_finale_maker_breaks", 48,
    "THE MAKER BREAKS. Doubt at maximum. One pad falling a half-step "
    "under a silence, which is the last breath before the host "
    "closes his eyes for the last time.",
    [track("ambient_drone", 0.22, [n("A1", 1, 1, 28, 0.30)]),
     track("slowstick_pad", 0.28,
           hold(["A2", "C3", "E3"], 1, 12, 0.28)
           + hold(["G#2", "B2", "D#3"], 5, 14, 0.26))])

bed("vol5_finale_maker_forgets", 50,
    "THE MAKER FORGETS THE MAKE. Stagnation at maximum. The "
    "end-of-tape spool, the lights at full, and the cathedral "
    "exhaling without him.",
    [track("rain", 0.20, [n("A#3", 1, 1, 28, 0.28)]),
     track("fluorescent_hum", 0.20, [n("A2", 1, 1, 28, 0.32)]),
     track("ambient_drone", 0.20, [n("D#2", 1, 1, 28, 0.28)]),
     track("slowstick_pad", 0.18,
           hold(["D#3", "G3", "A#3"], 1, 24, 0.22))])

bed("vol5_finale_room_walked_out", 52,
    "THE ROOM WALKED OUT. Three visitors claimed. Everything has "
    "dropped out except the Demon's pad, held alone and a half-step "
    "out of tune with the room it is left in.",
    [track("slowstick_pad", 0.26, hold(["F2", "B2"], 1, 26, 0.28)),
     track("ambient_drone", 0.18, [n("F1", 1, 1, 28, 0.24)])])

bed("vol5_finale_shift_ends", 50,
    "MIDNIGHT, AND BEHIND. The workbench lamp clicks off. Then "
    "nothing, for longer than is comfortable, which is the point.",
    [track("fluorescent_hum", 0.22, [n("A2", 1, 1, 12, 0.34)]),
     track("ambient_drone", 0.24, [n("D2", 1, 1, 14, 0.32)]),
     track("slowstick_pad", 0.20, hold(["D3", "F3", "A3"], 1, 12, 0.24)),
     track("soft_sine", 0.14, [n("D4", 7, 1, 6, 0.16)])])

bed("vol5_finale_inertia_fallback", 46,
    "THE ROOM SAT ON HIM. The generic stagnation fallback: the room "
    "is exhausted, all motion has stopped, and the music is doing as "
    "little as music can do and still be there.",
    [track("ambient_drone", 0.28, [n("A#1", 1, 1, 28, 0.38)]),
     track("slowstick_pad", 0.18, hold(["A#2", "D#3"], 1, 24, 0.22))])

# Priestess · the four finales the board can actually reach.
bed("vol5_priestess_finale_session_empty", 50,
    "THE CHOOSE-YOUR-OWN DIDN'T RENDER (stagnation). The booked time "
    "ends with nothing worth keeping in it. The BLANK · don't reuse "
    "label, again.",
    [track("rain", 0.14, [n("A#3", 1, 1, 28, 0.24)]),
     track("ambient_drone", 0.24, [n("E1", 1, 1, 28, 0.32)]),
     track("slowstick_pad", 0.20,
           hold(["E3", "G3", "B3"], 1, 24, 0.22))])

bed("vol5_priestess_finale_listener_breaks", 48,
    "POMEGRANATE HOUR RETURNED (doubt). The thing she made comes "
    "back at her through the room, and she lets it record her "
    "instead.",
    [track("ambient_drone", 0.24, [n("E1", 1, 1, 28, 0.32)]),
     track("slowstick_pad", 0.26,
           hold(["E3", "G3", "B3"], 1, 12, 0.28)
           + hold(["D#3", "F#3", "A#3"], 5, 14, 0.26)),
     track("soft_sine", 0.14, [n("B4", 6, 1, 7, 0.18)])])

bed("vol5_priestess_finale_walked_out", 50,
    "THE AUDIENCE STOPPED WAITING (three claimed). The silences they "
    "left behind, played back — not nothing, the wrong thing.",
    [track("ambient_drone", 0.22, [n("A1", 1, 1, 28, 0.30)]),
     track("slowstick_pad", 0.24, hold(["A2", "C3", "F3"], 1, 26, 0.26)),
     track("soft_sine", 0.12, [n("F4", 4, 3, 8, 0.16)])])

bed("vol5_priestess_finale_shift_ends", 52,
    "THE NIGHT RAN OUT (shift over). The lamp shuts itself off on "
    "her own timer, with people still in the other room who did not "
    "get their turn.",
    [track("fluorescent_hum", 0.16, [n("A2", 1, 1, 12, 0.28)]),
     track("ambient_drone", 0.24, [n("E1", 1, 1, 14, 0.32)]),
     track("slowstick_pad", 0.20, hold(["E3", "G3", "B3"], 1, 12, 0.24)),
     track("soft_sine", 0.14, [n("E4", 7, 1, 6, 0.16)])])


# ── SIGNATURES (2026-09-12) ────────────────────────────────────────
# Forty-six catalog entries are a character's THEME ("Sharp's
# signature, played whenever Sharp shows up") and none had a file.
# These are the nineteen whose character is actually shown or speaks
# somewhere in their volume — GameEngine cues a signature once per
# scene on the first show or line, as a one-shot over the bed, and
# the hum sinks under it (AudioMgr.SIGNATURE_HUM). 12-22 s each: a
# figure, not a bed. The other 27 name characters who never appear
# under that key (the gauntlet visitors, faust3/maya_kid, Sharp, the
# vol 2-4 principals) and wait for their scenes.
#
# The synth has eight voices and no foley, so the catalog's prose is
# TRANSLATED, not rendered: pen scratch = short bursts of bright
# filtered noise; a cello = the pad on one note; a bell = the square
# wave for 150 ms; a heartbeat = two bass thumps a beat apart. Draft 2
# is what the Deck says about each translation.

# vol 1
bed("vol1_stranger_theme", 58,
    "The Stranger. A single sustained tone in the upper register, "
    "over the diner's D — he arrives at the booth and the room does "
    "not change key for him.",
    [track("soft_sine", 0.16, [n("E6", 1, 1, 14, 0.18)]),
     track("ambient_drone", 0.14, [n("D2", 1, 1, 18, 0.24)])],
    trim=2.0)

bed("vol1_faust_theme", 56,
    "Faust III. An echo of Sharp's bass but warmer — the same world "
    "from another mouth: the bass figure in D under a D MAJOR pad.",
    [track("slowstick_bass", 0.24,
           [n("D1", 1, 1, 3, 0.34), n("F1", 1, 4, 1, 0.28),
            n("D1", 2, 1, 3, 0.32), n("C1", 2, 4, 1, 0.26),
            n("D1", 3, 1, 4, 0.30),
            n("D1", 4, 1, 3, 0.26), n("F1", 4, 4, 1, 0.22),
            n("D1", 5, 1, 4, 0.24)]),
     track("slowstick_pad", 0.18, hold(["D3", "F#3", "A3"], 1, 18, 0.22)),
     track("soft_sine", 0.10, [n("A4", 3, 3, 4, 0.16)])],
    trim=0.8)

# vol 5
bed("vol5_alberto_theme", 54,
    "Alberto · Sunglasses Indoors. Bowed cello single note, dampened: "
    "the pad on one C, an octave ghost, and nothing else.",
    [track("slowstick_pad", 0.26, [n("C3", 1, 1, 10, 0.30)]),
     track("soft_sine", 0.08, [n("C4", 2, 1, 6, 0.14)]),
     track("ambient_drone", 0.12, [n("C2", 1, 1, 14, 0.20)])])

bed("vol5_frasier_theme_solo", 60,
    "Frasier · Notebook. The pen scratch behind the warehouse drone — "
    "short bright noise bursts in no rhythm at all.",
    [track("ambient_drone", 0.18, [n("D#2", 1, 1, 20, 0.28)]),
     track("rain", 0.10,
           [n("A5", 1, 2, 0.3, 0.30), n("A5", 1, 2.5, 0.2, 0.26),
            n("A5", 1, 3.2, 0.4, 0.30), n("A5", 2, 1.1, 0.25, 0.28),
            n("A5", 2, 1.6, 0.3, 0.30), n("A5", 2, 3, 0.2, 0.24),
            n("A5", 3, 2, 0.35, 0.30), n("A5", 3, 2.6, 0.2, 0.26),
            n("A5", 4, 1, 0.3, 0.28), n("A5", 4, 1.5, 0.25, 0.28),
            n("A5", 4, 3.4, 0.4, 0.30), n("A5", 5, 2, 0.2, 0.24)])],
    trim=1.5)

bed("vol5_john_theme", 60,
    "John Frank. An apron-tied phrase: a single mid-range pad, a slow "
    "heartbeat below — two bass thumps a beat, at rest.",
    [track("slowstick_pad", 0.22, hold(["G3", "B3", "D4"], 1, 18, 0.26)),
     track("slowstick_bass", 0.20,
           [x for b in range(1, 6)
            for x in (n("G1", b, 1, 0.3, 0.34), n("G1", b, 1.6, 0.25, 0.24))]),
     track("ambient_drone", 0.10, [n("G2", 1, 1, 20, 0.18)])],
    trim=0.8)

bed("vol5_mackenzie_theme", 58,
    "Mackenzie · Receiver. Phone-line static + a single piano "
    "left-hand figure, A minor, played twice and then left on the A.",
    [track("rain", 0.12, [n("C3", 1, 1, 20, 0.22)]),
     track("slowstick_bass", 0.22,
           [n("A1", 1, 1, 1.5, 0.30), n("E2", 1, 2.5, 1, 0.28),
            n("C2", 1, 3.5, 2.5, 0.30),
            n("A1", 3, 1, 1.5, 0.28), n("E2", 3, 2.5, 1, 0.26),
            n("C2", 3, 3.5, 2.5, 0.28),
            n("A1", 5, 1, 4, 0.26)]),
     track("soft_sine", 0.08, [n("A3", 3, 1, 4, 0.14)])],
    trim=1.2)

bed("vol5_the_demon_theme", 52,
    "The Man at the Bar. A cold sine pad about a half-step out of "
    "tune with everything around it: F-B under a C that will not "
    "move to the B.",
    [track("slowstick_pad", 0.22, hold(["F2", "B2"], 1, 16, 0.26)),
     track("soft_sine", 0.16, [n("C5", 1, 1, 16, 0.16)]),
     track("ambient_drone", 0.14, [n("B1", 1, 1, 18, 0.22)])])

# vol 6
bed("vol6_sam_theme", 60,
    "Sam · Eleven Forty-Seven. Register clerk's steady: a low sine "
    "held, and the entry bell half a beat behind where you'd expect, "
    "three times.",
    [track("soft_sine", 0.20, [n("C3", 1, 1, 20, 0.28)]),
     track("slowstick_pad", 0.12, hold(["C3", "G3"], 1, 20, 0.18)),
     track("chiptune_arp", 0.06,
           [n("E6", 1, 1.5, 0.15, 0.20), n("E6", 3, 1.5, 0.15, 0.18),
            n("E6", 5, 1.5, 0.15, 0.16)])],
    trim=1.3)

bed("vol6_diego_theme", 66,
    "Diego · Two-A-Days. Sneaker squeak on gym lacquer + a held "
    "breath at the line of scrimmage, then the snap.",
    [track("rain", 0.10,
           [n("A5", 1, 1, 0.15, 0.34), n("A5", 1, 2.7, 0.12, 0.30),
            n("A5", 2, 1.4, 0.15, 0.32), n("A5", 3, 3, 0.12, 0.30),
            n("A5", 4, 1.2, 0.15, 0.28)]),
     track("slowstick_pad", 0.22, hold(["E3", "G3", "B3"], 2, 11, 0.26)),
     track("slowstick_bass", 0.14, [n("E1", 5, 1, 2, 0.30)])])

bed("vol6_maya_theme", 58,
    "Maya · Bedroom Recording. Cassette-deck hiss + a half-strummed "
    "guitar through the wall: two chords, each string a hair late.",
    [track("rain", 0.10, [n("A4", 1, 1, 20, 0.20)]),
     track("slowstick_lead", 0.12,
           [n("D3", 2, 1, 3, 0.20), n("F#3", 2, 1.12, 3, 0.18),
            n("A3", 2, 1.24, 3, 0.16),
            n("G3", 4, 1, 3, 0.20), n("B3", 4, 1.12, 3, 0.18),
            n("D4", 4, 1.24, 3, 0.16)]),
     track("ambient_drone", 0.10, [n("D2", 1, 1, 20, 0.18)])],
    trim=2.5)

bed("vol6_rick_theme", 60,
    "Rick · Back-Issue Reverence. Bagged-and-boarded mylar shuffle + "
    "a vintage-store CRT hum at 60 Hz.",
    [track("fluorescent_hum", 0.16, [n("A2", 1, 1, 20, 0.30)]),
     track("rain", 0.08,
           [n("E4", 1, 2, 0.5, 0.24), n("E4", 1, 3.5, 0.4, 0.22),
            n("E4", 2, 1.5, 0.6, 0.24), n("E4", 3, 2, 0.5, 0.22),
            n("E4", 3, 4, 0.4, 0.20), n("E4", 4, 2.5, 0.6, 0.24)])],
    trim=5.0)

bed("vol6_carl_theme", 56,
    "Carl · Lunch Pail. Tin-clasp pop + a thermos pour + the "
    "unhurried exhale of a man who has done this thirty thousand "
    "times.",
    [track("chiptune_arp", 0.07, [n("C4", 1, 1, 0.08, 0.30),
                                  n("C4", 1, 1.15, 0.06, 0.20)]),
     track("rain", 0.10, [n("G3", 2, 1, 3, 0.20)]),
     track("slowstick_pad", 0.18, hold(["F2", "C3"], 3, 8, 0.22)),
     track("ambient_drone", 0.12, [n("F1", 1, 1, 18, 0.20)])],
    trim=1.6)

# vol 7
bed("vol7_marit_theme", 54,
    "Marit. An older voice humming a hymn fragment, very close to "
    "the mic — a sine in the low alto, eight notes, G.",
    [track("soft_sine", 0.20,
           [n("G3", 1, 1, 2, 0.24), n("A3", 1, 3, 1, 0.22),
            n("B3", 1, 4, 1, 0.22), n("G3", 2, 1, 2, 0.24),
            n("D4", 2, 3, 2, 0.24), n("B3", 3, 1, 2, 0.22),
            n("A3", 3, 3, 1, 0.20), n("G3", 3, 4, 3, 0.22)]),
     track("slowstick_pad", 0.10, hold(["G2", "D3"], 1, 16, 0.16))],
    trim=1.8)

bed("vol7_wren_theme", 56,
    "Wren. Two notes of a wooden whistle, the first held, the second "
    "never quite arriving.",
    [track("slowstick_lead", 0.16,
           [n("A5", 1, 1, 5, 0.22), n("C6", 2, 3, 0.12, 0.10),
            n("A5", 4, 1, 4, 0.20), n("C6", 5, 1, 0.10, 0.08)]),
     track("ambient_drone", 0.10, [n("D2", 1, 1, 20, 0.18)])],
    trim=2.8)

bed("vol7_tem_theme", 58,
    "Tem. Wool-mitten brush across a kitchen-window pane + a kettle "
    "two rooms over, climbing.",
    [track("rain", 0.09,
           [n("C4", 1, 1, 1.5, 0.20), n("C4", 1, 3, 1.5, 0.18),
            n("C4", 3, 1, 1.5, 0.20), n("C4", 3, 3, 1.5, 0.18)]),
     track("soft_sine", 0.06,
           [n("C6", 2, 1, 4, 0.10), n("C#6", 3, 1, 4, 0.11),
            n("D6", 4, 1, 4, 0.12), n("D#6", 5, 1, 3, 0.12)]),
     track("ambient_drone", 0.14, [n("F2", 1, 1, 20, 0.22)])],
    trim=2.6)

bed("vol7_petra_theme", 72,
    "Petra. A child's six-note recorder run, played twice, the second "
    "time a half-step lower.",
    [track("soft_sine", 0.18,
           [n("C5", 1, 1, 0.45, 0.26), n("D5", 1, 1.5, 0.45, 0.26),
            n("E5", 1, 2, 0.45, 0.26), n("G5", 1, 2.5, 0.45, 0.26),
            n("E5", 1, 3, 0.45, 0.24), n("C5", 1, 3.5, 1.0, 0.24),
            n("B4", 3, 1, 0.45, 0.24), n("C#5", 3, 1.5, 0.45, 0.24),
            n("D#5", 3, 2, 0.45, 0.24), n("F#5", 3, 2.5, 0.45, 0.24),
            n("D#5", 3, 3, 0.45, 0.22), n("B4", 3, 3.5, 1.0, 0.22)]),
     track("slowstick_pad", 0.08, hold(["C3", "G3"], 1, 14, 0.14))],
    trim=2.8)

bed("vol7_kai_theme", 60,
    "Kai. Boot-heel on plank pier + a single hand-line clicking, the "
    "water under the boards.",
    [track("slowstick_bass", 0.18,
           [x for b in range(1, 6)
            for x in (n("E1", b, 1, 0.2, 0.32), n("E1", b, 3, 0.2, 0.28))]),
     track("chiptune_arp", 0.05,
           [n("E6", 1, 2.3, 0.05, 0.16), n("E6", 1, 4.1, 0.05, 0.14),
            n("E6", 2, 2.6, 0.05, 0.15), n("E6", 3, 1.8, 0.05, 0.14),
            n("E6", 4, 2.2, 0.05, 0.16), n("E6", 4, 3.9, 0.05, 0.14)]),
     track("ambient_drone", 0.12, [n("E2", 1, 1, 20, 0.20)])],
    trim=2.3)

bed("vol7_per_theme", 52,
    "Per. Tarred rope laid down, a pipe-knife strop, an exhale "
    "through close-trimmed beard.",
    [track("rain", 0.09, [n("A2", 1, 1, 2, 0.24), n("A2", 3, 1, 2, 0.22)]),
     track("rain", 0.07,
           [n("A5", 2, 1, 0.3, 0.22), n("A5", 2, 1.6, 0.3, 0.22),
            n("A5", 2, 2.2, 0.3, 0.20), n("A5", 2, 2.8, 0.3, 0.20)]),
     track("slowstick_pad", 0.18, hold(["D2", "A2"], 4, 6, 0.22)),
     track("ambient_drone", 0.12, [n("D2", 1, 1, 20, 0.20)])],
    trim=2.0)

bed("vol7_finn_theme", 60,
    "Finn. A short bow across a single fiddle string + the "
    "snow-shovel scrape outside the door.",
    [track("slowstick_lead", 0.18, [n("D5", 1, 1, 2, 0.26),
                                    n("D5", 3, 1, 2.5, 0.24)]),
     track("rain", 0.08,
           [n("C3", 2, 1, 0.8, 0.24), n("C3", 2, 3, 0.8, 0.22),
            n("C3", 4, 1, 0.8, 0.22), n("C3", 4, 3, 0.8, 0.20)]),
     track("ambient_drone", 0.12, [n("D2", 1, 1, 18, 0.20)])],
    trim=2.5)

# ── the visitors (2026-09-12, second wave) ─────────────────────────
# Fifteen more themes name the TAROT GAUNTLET's visitor cast — never a
# `show` node; the board is where they appear, and the arrival card is
# the cue (TarotGauntletGame._cue_visitor_signature, any volume). The
# Magician's seven walk-ins, the Fool's five regulars, and the three
# vol 3-4 principals who come to the Emperor's and Empress's tables.

bed("vol3_antonio_theme", 66,
    "Antonio. A single piano figure on the upbeat, returning each "
    "time the call doesn't connect — three times, and no answer.",
    [track("soft_sine", 0.18,
           [n("E4", 1, 1.5, 0.5, 0.26), n("G4", 1, 2, 0.5, 0.26),
            n("B4", 1, 2.5, 1.5, 0.28),
            n("E4", 3, 1.5, 0.5, 0.24), n("G4", 3, 2, 0.5, 0.24),
            n("B4", 3, 2.5, 1.5, 0.26),
            n("E4", 5, 1.5, 0.5, 0.22), n("G4", 5, 2, 0.5, 0.22),
            n("B4", 5, 2.5, 2.0, 0.24)]),
     track("ambient_drone", 0.10, [n("A2", 1, 1, 24, 0.18)])],
    trim=3.2)

bed("vol4_dante_theme", 52,
    "Dante D'Ambrosio. A bowed double-bass note held until the bow "
    "leaves the string. The father.",
    [track("slowstick_pad", 0.26, [n("D2", 1, 1, 10, 0.32)]),
     track("ambient_drone", 0.16, [n("D1", 1, 1, 14, 0.26)])],
    trim=1.1)

bed("vol4_nicola_theme", 58,
    "Nicola. A short three-note descending figure on a detuned "
    "upright — the sine and the lead in unison, the lead's own "
    "detune doing the piano's.",
    [track("soft_sine", 0.16,
           [n("A4", 1, 1, 1, 0.26), n("F4", 1, 2, 1, 0.24),
            n("D4", 1, 3, 2.5, 0.26),
            n("A4", 3, 1, 1, 0.22), n("F4", 3, 2, 1, 0.20),
            n("D4", 3, 3, 3.0, 0.22)]),
     track("slowstick_lead", 0.06,
           [n("A4", 1, 1, 1, 0.20), n("F4", 1, 2, 1, 0.18),
            n("D4", 1, 3, 2.5, 0.20),
            n("A4", 3, 1, 1, 0.16), n("F4", 3, 2, 1, 0.14),
            n("D4", 3, 3, 3.0, 0.16)]),
     track("ambient_drone", 0.10, [n("D2", 1, 1, 18, 0.18)])],
    trim=3.0)

bed("vol5_anya_theme", 56,
    "Anya · The Recording. Found-tape hiss + an almost-melody just "
    "under the noise floor.",
    [track("rain", 0.12, [n("A4", 1, 1, 18, 0.22)]),
     track("soft_sine", 0.05,
           [n("G4", 2, 1, 2, 0.20), n("A4", 2, 3, 2, 0.20),
            n("G4", 3, 1, 2, 0.18), n("E4", 3, 3, 4, 0.18)])],
    trim=5.0)

bed("vol5_bbs_caller_theme", 60,
    "Sysop · ember.ash.rest.bbs. Modem handshake + low fluorescent "
    "buzz: the square wave says its three tones and then warbles.",
    [track("fluorescent_hum", 0.30, [n("A2", 1, 1, 16, 0.32)]),
     track("chiptune_arp", 0.07,
           [n("C6", 1, 1, 0.2, 0.22), n("G5", 1, 1.3, 0.2, 0.22),
            n("C6", 1, 1.6, 0.2, 0.22)]
           + [n("A#5" if k % 2 == 0 else "B5", 1, 2.2 + 0.12 * k, 0.1, 0.18)
              for k in range(10)]
           + [n("E5", 2, 1, 0.6, 0.16)])],
    trim=7.5)

bed("vol5_bus_kid_theme", 72,
    "The Bus Kid. A bright wood-block tap + a smile of brass. The "
    "helper's signature.",
    [track("soft_sine", 0.14,
           [n("C5", 1, 1, 0.08, 0.34), n("C5", 1, 2, 0.08, 0.30),
            n("C5", 1, 3.5, 0.08, 0.32)]),
     track("slowstick_lead", 0.10,
           hold(["C4", "E4", "G4"], 2, 3, 0.22)
           + hold(["C4", "E4", "G4"], 3, 1.2, 0.18))],
    trim=1.8)

bed("vol5_line_cook_theme", 58,
    "The Line Cook. Heat-vent hum + a single brass bell strike at "
    "the start.",
    [track("chiptune_arp", 0.06, [n("G5", 1, 1, 0.3, 0.30)]),
     track("soft_sine", 0.14, [n("G5", 1, 1, 3, 0.30)]),
     track("fluorescent_hum", 0.22, [n("A2", 1, 1, 16, 0.30)]),
     track("rain", 0.06, [n("A2", 1, 1, 16, 0.22)])],
    trim=3.0)

bed("vol5_maya_theme", 84,
    "Maya · The Trick. Music-box loop, ten seconds long, slightly "
    "varied the second time through.",
    [track("soft_sine", 0.14,
           [x for b in (1, 2, 3)
            for x in (n("E6", b, 1, 0.45, 0.24), n("G6", b, 1.5, 0.45, 0.22),
                      n("B6", b, 2, 0.45, 0.22), n("G6", b, 2.5, 0.45, 0.20),
                      n("E6", b, 3, 0.45, 0.22), n("C6", b, 3.5, 0.9, 0.20))]
           + [x for b in (5, 6, 7)
              for x in (n("E6", b, 1, 0.45, 0.22),
                        n("F#6" if b == 6 else "G6", b, 1.5, 0.45, 0.20),
                        n("B6", b, 2, 0.45, 0.20), n("G6", b, 2.5, 0.45, 0.18),
                        n("E6", b, 3, 0.45, 0.20),
                        n("D6" if b == 7 else "C6", b, 3.5, 0.9, 0.18))]),
     track("slowstick_pad", 0.06, hold(["E3", "B3"], 1, 28, 0.14))],
    trim=3.7)

bed("vol5_birdwatcher_theme", 50,
    "The Bird-Watcher. Chair creak + binocular-strap rustle + a slow "
    "patient exhale.",
    [track("rain", 0.09, [n("C3", 1, 1, 0.6, 0.24), n("C3", 4, 2, 0.6, 0.22)]),
     track("rain", 0.06,
           [n("A5", 2, 1, 0.15, 0.20), n("A5", 2, 1.3, 0.2, 0.18),
            n("A5", 2, 1.7, 0.15, 0.18)]),
     track("slowstick_pad", 0.18, hold(["F2", "C3"], 3, 6, 0.22))],
    trim=1.6)

bed("vol5_college_friend_theme", 54,
    "The College Friend. An old laugh, far in the back of the "
    "cathedral — three falling notes under the drone, and the drone "
    "does not notice.",
    [track("ambient_drone", 0.20, [n("C2", 1, 1, 18, 0.28)]),
     track("slowstick_pad", 0.12, hold(["C3", "G3"], 1, 18, 0.18)),
     track("soft_sine", 0.08,
           [n("G3", 2, 3, 0.25, 0.22), n("F3", 2, 3.3, 0.25, 0.20),
            n("D#3", 2, 3.6, 0.5, 0.18),
            n("G3", 4, 1, 0.25, 0.18), n("F3", 4, 1.3, 0.25, 0.16),
            n("D#3", 4, 1.6, 0.6, 0.14)])],
    trim=1.6)

bed("vol5_critic_theme", 60,
    "The Critic. Pen-on-notebook scratch + a single sharp inhale "
    "through the nose. No music underneath.",
    [track("rain", 0.10,
           [n("A5", 1, 1, 0.35, 0.30), n("A5", 1, 1.5, 0.25, 0.26),
            n("A5", 1, 2.4, 0.4, 0.30), n("A5", 2, 1.2, 0.3, 0.28),
            n("A5", 2, 2, 0.45, 0.30)]),
     track("rain", 0.10, [n("E4", 3, 1, 0.5, 0.30)])],
    trim=5.0)

bed("vol5_drifter_theme", 56,
    "The Drifter. Gravel under boot. A far-away match-strike. He "
    "doesn't stay long enough to leave a melody.",
    [track("rain", 0.10,
           [n("A2", 1, b, 0.25, 0.26 - 0.01 * b) for b in (1, 2, 3, 4)]
           + [n("A2", 2, b, 0.25, 0.20) for b in (1, 2)]),
     track("rain", 0.06, [n("A5", 3, 2, 0.15, 0.22)])],
    trim=10.0)

bed("vol5_drunk_uncle_theme", 63,
    "Drunk Uncle. A baseline-room thump that refuses to sync to "
    "anything else playing. A glass on wood.",
    [track("slowstick_bass", 0.20,
           [n("E1", 1, 1, 0.2, 0.34), n("E1", 1, 2.7, 0.2, 0.30),
            n("E1", 2, 1.4, 0.2, 0.32), n("E1", 2, 3.9, 0.2, 0.30),
            n("E1", 3, 2.2, 0.2, 0.32), n("E1", 4, 1.1, 0.2, 0.30),
            n("E1", 4, 3.6, 0.2, 0.28)]),
     track("chiptune_arp", 0.05, [n("C6", 3, 3.5, 0.06, 0.24)])],
    trim=1.7)

bed("vol5_superfan_theme", 80,
    "The Superfan. Too-fast breath. Paper bag. Plastic-cup tap. A "
    "loyalty that hasn't read the room.",
    [track("rain", 0.08,
           [x for b in (1, 2) for k in (1, 2, 3, 4)
            for x in (n("E4", b, k, 0.3, 0.24), n("C4", b, k + 0.5, 0.3, 0.18))]),
     track("rain", 0.08, [n("C4", 3, 1, 0.5, 0.26), n("C4", 3, 2.5, 0.4, 0.22)]),
     track("chiptune_arp", 0.05,
           [n("A5", 4, 1, 0.05, 0.22), n("A5", 4, 1.4, 0.05, 0.20),
            n("A5", 4, 1.8, 0.05, 0.20)])],
    trim=8.8)

bed("vol5_twins_theme", 56,
    "The Twins. Two of the same tone, played milliseconds apart — "
    "the same note on two tracks, twenty milliseconds between them, "
    "so the one tone beats against itself.",
    [track("soft_sine", 0.12, [n("A4", 1, 1, 8, 0.24), n("D5", 4, 1, 8, 0.22)]),
     track("soft_sine", 0.12, [n("A4", 1, 1.02, 8, 0.24), n("D5", 4, 1.02, 8, 0.22)]),
     track("ambient_drone", 0.08, [n("A2", 1, 1, 20, 0.16)])],
    trim=6.4)

# The catalog named vol 1's principal "faust3" (the title is Faust III);
# every show and line in vol 1 is keyed "faust". The theme could never
# fire. Corrected with the catalog step.
RECHAR = {
    "vol1_faust_theme": ["faust"],
}


# ── beds that were already on disk and nothing pointed at ──────────
# Six vol5 room tones were rendered at some point and never entered the
# catalog, so the arcana chapters could not use them even though they
# are exactly what those chapters want. Adopted here.
ADOPT = [
    ("vol5_diner_roomtone", "D'Ambrosio's · Room Tone",
     "The dining room with no one talking: booth vinyl, the pass-through "
     "fan, the register drawer somewhere behind you."),
    ("vol5_domestic_roomtone", "Someone's Rooms",
     "The generic Louisiana interior at rest — a window unit two rooms "
     "over, a refrigerator that cycles. Every apartment in the arcana run."),
    ("vol5_store_ambient", "The Store",
     "Aisle fluorescents and a cooler compressor. The grocery, the "
     "pharmacy, the ice company front office."),
    ("vol5_cafe_ambient", "Café · Montreal",
     "Espresso machine at the far end, chairs on tile, two conversations "
     "in a language the scene is not in."),
    ("vol5_venue_ambient", "The Room With the Bar In It",
     "Bottles, ice, a room built to hold a crowd, holding fewer."),
    ("vol5_cathedral_drone", "Cathedral of Rust and Code · Drone",
     "The warehouse's own note. Longer and lower than the vol5 warehouse "
     "drone, and it does not develop."),
]


# ── catalog text that had drifted off the board ────────────────────
# The B-side entries were written for an earlier staging of the five
# arcana. Reading them and believing them is how this pass first wrote
# a modem rack under St Jude's Sunday morning. The board of record is
# `resources/games/<arcana>/setup_*.json`; these titles and
# descriptions are corrected to it. Ids stay put — they are storage
# keys, and the Music Player shows the title.
RETITLE = {
    "vol5_docket": (
        "The Friday Helm",
        "Tarot Gauntlet · Emperor · easy-mode bed. D'Ambrosio's, 8:14 PM, "
        "a normal Friday. The dining room through the wall and a service "
        "running itself."),
    "vol5_first_session": (
        "Nine-Oh-Six",
        "Tarot Gauntlet · Emperor · medium-mode bed. The riverboat at "
        "9:06 AM, the produce contract renewed or not. Empty dining room, "
        "a cooler cycling, a telephone about to ring."),
    "vol5_appeal": (
        "Six Weeks Apart",
        "Tarot Gauntlet · Emperor · hard-mode bed. Sunday brunch, first "
        "Sunday of an even month, the room full and everyone able to hear "
        "everyone."),
    "vol5_green_phosphor": (
        "The Service Has Ended",
        "Tarot Gauntlet · Hierophant · easy-mode bed. St Jude's, 10:42 AM "
        "Sunday. The nave emptying, one organ chord still coming out of "
        "the stone."),
    "vol5_long_signal": (
        "Table Seventeen",
        "Tarot Gauntlet · Hierophant · medium-mode bed. D'Ambrosio's, "
        "11:47 AM, table 17 at the stern rail. A conversation that has "
        "not started yet."),
    "vol5_broadcast_night": (
        "The Second Phone Call",
        "Tarot Gauntlet · Hierophant · hard-mode bed. The park bandstand, "
        "3:18 PM, after brunch. A band shell with nothing in it and a ring "
        "that comes back."),
    # Right room, wrong clock — music unchanged, text corrected.
    "vol5_sinking_feeling": (
        "Sinking Feeling",
        "Tarot Gauntlet · Magician · easy-mode bed. The cathedral, 7:14 PM, "
        "a quiet evening. Low river lap outside and a distant freight horn: "
        "the riverside knowing what's coming and taking its time."),
    "vol5_cicada_session": (
        "Cicada Session",
        "Tarot Gauntlet · Priestess · easy-mode bed. Elicia's bungalow, "
        "6:42 PM, cardboard boxes half-filled. The cicadas outside louder "
        "than they should be."),
    "vol5_long_quiet": (
        "The Long Quiet",
        "Tarot Gauntlet · Priestess · medium-mode bed. The bungalow at "
        "8:14 PM, the shard on the third shelf. The cicadas have gone and "
        "what is left is the room's own noise floor."),
    "vol5_tape_witness": (
        "Tape Witness",
        "Tarot Gauntlet · Priestess · hard-mode bed. 11:42 PM, the storage "
        "closet door slightly ajar. The house is dark on the other side of "
        "the doorway."),
    "vol5_harvest_dinner": (
        "Harvest Dinner",
        "Tarot Gauntlet · Empress · medium-mode bed. The riverboat, 4:44 PM, "
        "the staff family meal before service. The deck has cooled and the "
        "table is set anyway."),
    "vol5_ice_in_the_river": (
        "Ice in the River",
        "Tarot Gauntlet · Empress · hard-mode bed. 10:42 PM, and Dante sent "
        "you down to the back room. Cold, and everyone at the table knows."),
}


def retitle_catalog(cat_path):
    cat = json.loads(open(cat_path, encoding="utf-8").read())
    by_id = {e["id"]: e for e in cat}
    changed = 0
    for tid, (title, desc) in RETITLE.items():
        e = by_id.get(tid)
        if e is None:
            print("  MISSING  %s" % tid)
            continue
        if e.get("title") != title or e.get("desc") != desc:
            print("  text   %-32s %s" % (tid, title))
            e["title"] = title
            e["desc"] = desc
            changed += 1
    with open(cat_path, "w", encoding="utf-8") as f:
        f.write(json.dumps(cat, indent=1, ensure_ascii=False) + "\n")
    print("\n%d entr(ies) retitled" % changed)


# Room tones: beds a VIEW plays (resources/audio/locale_ambient.json) and
# nothing else does. They are not catalog tracks — no Music Player entry, no
# chapter list — so --catalog leaves them out, and tools/audio/
# render_missing_sfx.py renders them on a machine that lacks the file (new
# audio binaries are not committed).
ROOM_TONES = ("vol6_new_auburn_night", "vol6_new_auburn_day", "vol7_headland",
              "vol7_cedar_stand", "vol7_shore", "vol7_smolvud_street", "vol1_apron_night",
              # the weather layers (weather.json), likewise not tracks
              "air_rain", "air_rain_light", "air_storm")
ROOM_TONE_PEAK = 0.63


def adopt_into_catalog(cat_path):
    """Point the catalog at the files that exist: rewrite the authored
    beds' `src` to the rendered .wav, and add the orphan vol5 room
    tones as entries. Idempotent."""
    cat = json.loads(open(cat_path, encoding="utf-8").read())
    by_id = {e["id"]: e for e in cat}
    changed = 0
    for tid in list(BEDS) + list(ON_DISK):
        e = by_id.get(tid)
        want = "assets/audio/bgm/%s.wav" % tid
        if e is None and tid not in BEDS:
            print("  MISSING CATALOG ENTRY  %s" % tid)
            continue
        if e is None and tid in ROOM_TONES:
            continue        # a view's tone, not a track
        if e is None:
            # A bed authored here that the catalog never imagined.
            cat.append({
                "id": tid, "vol": int(tid[3]) if tid[:3] == "vol" else 0,
                "title": BEDS[tid]["note"].split(".")[0],
                "src": want, "composer": "—",
                "desc": BEDS[tid]["note"],
                "unlock": {"type": "key", "key": "music:%s" % tid},
                "chapters": [],
            })
            by_id[tid] = cat[-1]
            print("  new    %-32s %s" % (tid, want))
            changed += 1
            continue
        if e.get("src") != want:
            print("  src  %-32s %s -> %s" % (tid, e.get("src"), want))
            e["src"] = want
            changed += 1
        if tid in RECHAR and e.get("chars") != RECHAR[tid]:
            print("  chars %-32s %s -> %s" % (tid, e.get("chars"), RECHAR[tid]))
            e["chars"] = list(RECHAR[tid])
            changed += 1
    for tid, title, desc in ADOPT:
        if tid in by_id:
            continue
        src = "assets/audio/bgm/%s.wav" % tid
        if not os.path.exists(os.path.join(ROOT, "godot", src)):
            print("  ADOPT SKIPPED (no file)  %s" % tid)
            continue
        cat.append({
            "id": tid, "vol": 5, "title": title, "src": src,
            "composer": "—", "desc": desc,
            "unlock": {"type": "key", "key": "music:%s" % tid},
            "chapters": [],
        })
        print("  adopt  %-32s %s" % (tid, src))
        changed += 1
    with open(cat_path, "w", encoding="utf-8") as f:
        f.write(json.dumps(cat, indent=1, ensure_ascii=False) + "\n")
    print("\n%d catalog change(s)" % changed)


def is_oneshot(tid):
    """Stings and signatures play once; everything else is a bed that
    loops under a room (the world hum) or a chapter."""
    return (tid.startswith("vol5_gauntlet_") or tid.startswith("vol5_finale_")
            or tid.startswith("vol5_priestess_finale_") or "_theme" in tid)


def peak_of_wav(path):
    import struct
    import wave
    try:
        w = wave.open(path)
    except Exception:
        return None
    if w.getsampwidth() != 2:
        return None
    d = w.readframes(w.getnframes())
    vals = struct.unpack("<%dh" % (len(d) // 2), d)
    return max(abs(v) for v in vals) / 32768.0 if vals else None


def match_peak(path, target):
    """Scale a fresh render so its peak equals `target` — a re-render
    that keeps the level normalize_bank gave the previous one."""
    import struct
    import wave
    w = wave.open(path)
    params = w.getparams()
    d = w.readframes(w.getnframes())
    w.close()
    vals = struct.unpack("<%dh" % (len(d) // 2), d)
    peak = max(abs(v) for v in vals) / 32768.0
    if peak <= 0.0 or target is None:
        return
    g = target / peak
    out = struct.pack("<%dh" % len(vals),
                      *[max(-32768, min(32767, int(round(v * g)))) for v in vals])
    w = wave.open(path, "wb")
    w.setparams(params)
    w.writeframes(out)
    w.close()


def compose(tid):
    spec = BEDS[tid]
    return {
        "meta": {
            "title": tid,
            "composer": "authored for the VN score",
            "for": "music_catalog.json · %s" % tid,
            "notes": spec["note"],
        },
        "tempo_bpm": spec["tempo"],
        "time_sig": [4, 4],
        "sample_rate": SR,
        # Beds loop (the synth folds the release tails onto the start);
        # stings and signatures play once and keep their tails.
        "loop": not is_oneshot(tid),
        "tracks": [dict(t, gain=round(t["gain"] * spec.get("trim", 1.0), 4))
                   for t in spec["layers"]],
    }


def main():
    if "--list" in sys.argv:
        for tid in sorted(BEDS):
            print("%-32s %s" % (tid, BEDS[tid]["note"].split(".")[0]))
        print("\n%d bed(s)" % len(BEDS))
        return 0
    cat_path = os.path.join(ROOT, "godot", "resources", "music_catalog.json")
    if "--catalog" in sys.argv:
        adopt_into_catalog(cat_path)
        return 0
    if "--retitle" in sys.argv:
        retitle_catalog(cat_path)
        return 0
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    keep_level = "--keep-level" in sys.argv
    os.makedirs(COMPS, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    total = 0
    for tid in sorted(BEDS):
        if only and tid not in only:
            continue
        cj = os.path.join(COMPS, tid + ".json")
        with open(cj, "w") as f:
            json.dump(compose(tid), f, indent=1)
            f.write("\n")
        wav = os.path.join(OUT, tid + ".wav")
        old_peak = peak_of_wav(wav) if (keep_level and os.path.exists(wav)) else None
        r = subprocess.run([sys.executable, SYNTH, "compose", cj, wav],
                           capture_output=True, text=True)
        if r.returncode != 0:
            print("FAIL %-32s %s" % (tid, r.stderr.strip()[:120]))
            continue
        if old_peak is not None:
            match_peak(wav, old_peak)
        elif tid in ROOM_TONES:
            # a tone renders straight to the level the bank's beds sit at
            # (normalize_bank brought the others to a peak near -4 dB)
            match_peak(wav, ROOM_TONE_PEAK)
        print("%-32s %s" % (tid, r.stdout.strip()))
        total += 1
    print("\n%d bed(s) rendered" % total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
