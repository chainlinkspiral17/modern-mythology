"""Vol 6 voice pass, draft 21 (2026-12-22): a fix-up after the full-book pass.

ch13_home #6 lost "at eleven fifty-two" and #36 its "noon news" in draft 16; the mood_clock_audit reads the
narration's time words against the [mood:day_bright] cue, and without the noon the
passage read as night. The noon goes back.
"""

TEXT = {
    ("vol6_ch13_home", 6): "[view:kowalski_front_yard][sfx:vn_pull_in 0.4]He pulls into the driveway a little before noon.",
    ("vol6_ch13_home", 36): "[shot:insert tv]He watches the noon news with the sound off — the same story about the heat that's been on every noon broadcast for three weeks, which says, today, that the heat breaks by Tuesday.",
}
CHAR = {}
OPTS = {}
RETIRE = {}
