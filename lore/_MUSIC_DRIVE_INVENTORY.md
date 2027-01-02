# Music in the Google Drive: inventory and placeholder placements

Research draft 1, 2026-12-18. Read-only: nothing was downloaded, written, moved or shared in the Drive, and no repo file was changed. Draft 2 targets are at the end.

## 0. Summary

- **437 audio-bearing files in My Drive**, not counting voice lines:
  - 244 are music.
  - 186 are not music: true-crime podcasts, the *I Love Bees* radio drama, SFX, speech, and one zip that is probably voice.
  - 7 are One Model Nation songs, skipped.
- **Usable as music, by provenance:**
  - **The user's own project music: 15 distinct tracks (30 files).** These are `Harmony_Creek_Anthem_Part_I` ×12 takes, `Arcana_of_Decay` ×2 and `Shadows_of_Small_Wood` ×1, all named after the game's own places. They are AI-assisted, so the generating service's terms apply.
  - **Probably the user's own, unconfirmed: 7 coastal songs and 16 loops.** The songs are Salt_on_the_Line, Cedar_Rings_and_Salt, Driftwood_in_the_Marine_Layer, Bell_in_the_Gale, Harbor's_Edge, Iron_Tide and Steel_Under_The_Tide; five of them exist only as MP4. The loops are the `music1–4.wav` sets from the 2025 *scumm211* prototype.
  - **Third-party: about 150 files.** These are:
    - 109 unreleased Aphex Twin tracks.
    - King Gizzard *Omnium Gatherum* (16 tracks) and We Are Parasols *Body Horror* (8 tracks).
    - Album zips: PERTURBATOR, Macroblank, Elsehow (instrumental), Miguel Zenón and the Dandy Warhols single.
    - Fastball, a Shining Force CD audio track, and two tabletop-RPG soundtracks (Mothership *Haunting of Ypsilon 14*, Pelgrane's *Music for The Yellow King*).
- **The project's own Drive music mirror is nearly empty.** `ModernMythology/godot/assets/audio/bgm` holds only 6 files: the title theme, four Vol 5 beds and an 8 KB `vol1_ambient.mp3` stub. All are already in the repo (section 4).
- **The biggest gaps** (section 3):
  - The 20 *Whispers from the Liminal* prelude episodes: 682 nodes with no music.
  - `vol3_signal_drone`: 603 nodes. `vol4_xerox_hum`: 510 nodes.
  - `vol3_texas_summer`: 315 nodes. `vol3_club_pulse`: 301 nodes.
- **No documented path brings in an unaltered third-party recording with the flag** (section 5). The AUDIO DIRECTOR's COVER / REMIX always transform the source. That is fine for sketches, but it means a placeholder will never be "the actual song". The one tool that writes a recording as-is, `field_ingest.py fill`, does not flag it, so the release check would miss it.

## Method, scope and what was skipped

- **Tools.** Only the Google Drive connector's `search_files` and `get_file_metadata` were used.
- **Searches.**
  - By MIME type, one at a time: mp3, wav/x-wav, ogg, flac, mp4/m4a audio, aiff, midi, opus, webm.
  - By music-named folders: music, audio, sounds, band, mix, demo, stems, soundtrack and similar.
  - Album-style archives (zip / 7z) and song-titled MP4s.
  - Everything owner = me, excluding the two voice-line roots.
- **Search is not exhaustive.** Drive search is relevance-ranked. An "all audio" query missed King Gizzard, We Are Parasols and Silicon Forest; they only appeared when each type was queried on its own. A straggler or two may remain.
- **Lengths are estimates from file size.** WAVs are assumed to be 44.1 kHz / 16-bit stereo, and album MP3s 320 kbps. Drive doesn't report audio length.
- **Skipped: the One Model Nation shared drive** (`0AEnZu3o…`). Every result carrying a `sharedDriveId` was dropped unread. It holds `audio/`, `Audio/`, `AUDIO/`, `Music/`, `music/`, `bgm/`, `voice/` and `sfx/` folders, plus numbered `.ogg` lines. This includes the two "ModernMythology - Delete/Accident(al)" folders, which live on that shared drive.
- **Skipped: One Model Nation material in My Drive.** The `one model nation finale` folders hold `i am sound vocal unity.mp3`, `03 Mission To Mars (…).wav` and two copies of `01 smoke it clear vocals.mp3`. The same songs sit at the My Drive root as `Smoke it Final mix.mp3`, `i am sound short ending.mp3` and `I am sound rowdy.m4a`. They are listed below for completeness and excluded from every proposal.
- **Skipped: "Shared with me" audio.** Three WAVs owned by other people: `01 Transmission.wav`, `03 Mission To Mars (…).wav` and `07 The Summer Of Hate .wav`. They are not in My Drive. Owner details are deliberately left out.
- **Not inventoried: voice lines.** Two roots:
  - `ModernMythology/godot/assets/audio/voice` (Oct 2026).
  - A May 2026 voice export with per-scene folders (`vol5_ch1_magician`, `vol5_ch2_priestess(_b)` …; root `1vWr_wat4zhOMa4SXysCjEYSW470gcNjt`).
  - Hundreds of `NNN.mp3` files.
- **Not inventoried: video that isn't a song.** Hundreds of Runway clips and playthrough captures. Only MP4s that are one-song-per-file were kept.
- **Gap numbers.**
  - From `tools/audit/music_coverage_audit.py`: 531 scenes, 261 catalog entries, 42 ghosts, 139 problems.
  - Plus my own node count. It applies AudioMgr's real fallbacks (`.wav` / `.temp.ogg` / `.stems.json`) and the director's bgm-node and locale rules, so a scene that already gets music some other way is not counted as a gap.
  - `vol1_ambient`, `vol1_dream_drone` and `vol2_ambient` show as NOFILE in the audit but already play through approved temps. The audit tests only the `src` path.

## 1. Inventory: every music / audio file found, by Drive folder

Provenance key:
- **ORIGINAL (project):** the game's own files.
- **ORIGINAL\*:** the user's own work for this project, made with an AI music generator; its rights follow that service's plan.
- **UNKNOWN:** with a lean noted.
- **THIRD_PARTY:** someone else's copyright. Usable now only as a flagged temp.
- **SKIPPED:** One Model Nation.

Paths are relative to My Drive. Duplicates are listed: Drive holds many byte-identical copies, such as the `(1)` / `(2)` suffixes and the scumm211 files repeated in build001.

#### `My Drive/ModernMythology/godot/assets/audio/bgm` — 6 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| title_theme.ogg | ogg | 3.1 MB |  | 2026-10-01 | `12cQsD_bbEMbYrXoW01WkpPXMu4GLbUnL` | **ORIGINAL (project)** | the game's own Drive music mirror (music_drive.sh layout); already a catalog track |
| vol1_ambient.mp3 | mpeg | 8 KB |  | 2026-10-01 | `1yteYZQKIUPOQoS7rmHRStdFxaQ0fZMzh` | **ORIGINAL (project)** | the game's own Drive music mirror (music_drive.sh layout); already a catalog track |
| vol5_ambient.ogg | ogg | 2.9 MB |  | 2026-10-01 | `1kwwMbPk_ji-qcvsit7g11rIlXwweB18K` | **ORIGINAL (project)** | the game's own Drive music mirror (music_drive.sh layout); already a catalog track |
| vol5_cicadas_dusk.ogg | ogg | 2.8 MB |  | 2026-10-01 | `1Ijy_GnndlMzTNfms0pS5A-dQa1nBLq5V` | **ORIGINAL (project)** | the game's own Drive music mirror (music_drive.sh layout); already a catalog track |
| vol5_riverboat_drone.ogg | ogg | 2.9 MB |  | 2026-10-01 | `1vvraseho-m299EI4Irlf1OH3Z279Vl4t` | **ORIGINAL (project)** | the game's own Drive music mirror (music_drive.sh layout); already a catalog track |
| vol5_warehouse_drone.ogg | ogg | 2.8 MB |  | 2026-10-01 | `1UNDuQi40fhEpI-EK3gkRpbb3wdfTGNjO` | **ORIGINAL (project)** | the game's own Drive music mirror (music_drive.sh layout); already a catalog track |

#### `My Drive/ModernMythology/godot/assets/audio/sfx` — 1 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| click.wav | wav | 4 KB |  | 2026-10-01 | `1kuk7DeyaDg9TK3S2ENoP7t3-qxlKQyQg` | **ORIGINAL (project)** | the game's own SFX mirror |

#### `My Drive/…/repo/godot/assets/audio/bgm (older copy, May 2026)` — 1 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| title_theme.ogg | ogg | 3.1 MB |  | 2026-05-22 | `1tNK3HTQ1kpw5pPwTCcIQ3qW4WZrU2DyO` | **ORIGINAL (project)** | the game's own Drive music mirror (music_drive.sh layout); already a catalog track |

#### `My Drive/modern mythology build001` — 65 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| 03 The Gods Have Become Disease.m4a | x-m4a | 13.1 MB |  | 2024-03-03 | `108o17NFmwdrfLWutYendGcnqZrDFSy35` | **THIRD_PARTY (probable)** | album-track numbering ('03 …'), m4a store-style file |
| 83_BRABANT_KILLERS_FIRST_WAVE8ys3w.mp3 | mpeg | 175.6 MB |  | 2024-12-16 | `1ohWLE615jgS2aS0ajcC7tA7y4YVEwyRM` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 84_TEASER6u5ys.mp3 | mpeg | 68.5 MB |  | 2024-12-16 | `1v26O3bfRCMR-97sZ7unCMKMx92yBMrbD` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 85_aftermath_i61cgx.mp3 | mpeg | 98.4 MB |  | 2024-12-16 | `1uSjBLhfvucAR1eyq6ksTGGCJZLApH_he` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 86_aftermath_iiayhsx.mp3 | mpeg | 63.5 MB |  | 2024-12-16 | `1fet83vMbWU-UhI8auoT_7AxI65dCwdN4` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 87_TRAILER781ab (1).mp3 | mpeg | 29.1 MB |  | 2024-12-16 | `1If9eHjNrauH89TLdTAaf7JnsvnK0Wo63` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 87_TRAILER781ab.mp3 | mpeg | 29.1 MB |  | 2024-12-16 | `1CbozeXWRIHwoUtvdknCsn1N04ANFc4Vh` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 88_land_of_the_dead73iss.mp3 | mpeg | 249.1 MB |  | 2024-12-16 | `1sMdo32GIQ1GvVeY-NsnA1lb7wcCYpkQe` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 89_dutroux17bcmo.mp3 | mpeg | 175.8 MB |  | 2024-12-16 | `1RyDrYZ7nmRhVFrgCL988hWM2y80lod8b` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 90_dutroux_ii_TRAILERaw24w.mp3 | mpeg | 31.5 MB |  | 2024-12-16 | `1Fxj0E3qVq813cGl-5zMQ7vcU93PNNXmJ` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 92_DUTROUX_49i03z.mp3 | mpeg | 105.2 MB |  | 2024-12-16 | `1SwcxwdAeR0UaLrRb6mHP4EDrLhMi1Ttf` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 95_-_Dutroux_7_trailerbvdsq.mp3 | mpeg | 74.6 MB |  | 2024-12-16 | `10V8nMfeK6D4RNXCdlCfcoRwli4KVnSnR` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| 96_-_Epilogue9kbw8.mp3 | mpeg | 145.7 MB |  | 2024-12-16 | `1vWPRcK1GKzwKMqha1UXHKr1wyHOEXsTy` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| Arcana_of_Decay_2025-09-05T070722 (1).wav | wav | 18.5 MB | ~1.7 min | 2025-09-05 | `1YJZ6qMh0mZhpbojq7zkzmycTkB8YTblW` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Arcana_of_Decay_2025-09-05T070722 (2).wav | wav | 18.5 MB | ~1.7 min | 2025-09-05 | `1ogJccWUefnRvCNvCyjWaioxoot95EJgb` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Arcana_of_Decay_2025-09-05T070722 (3).wav | wav | 18.5 MB | ~1.7 min | 2025-09-05 | `1nGUsV1WjqyQvw-PrCIA5S4kKv_0L7C6E` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Arcana_of_Decay_2025-09-05T070722.wav | wav | 18.5 MB | ~1.7 min | 2025-09-05 | `1-DDEyuuyE_tsDXE5UJBTQ369yxGObktb` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Arcana_of_Decay_2025-09-05T070957 (1).wav | wav | 16.0 MB | ~1.5 min | 2025-09-05 | `1C5PjOphAiy_OEQ5_-8pGEhKMHe9gdu1Q` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Arcana_of_Decay_2025-09-05T070957.wav | wav | 16.0 MB | ~1.5 min | 2025-09-05 | `1lRIG4MEpthKOa3mDjix8cOwUzAbuJc6z` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Bell_in_the_Gale.mp4 | video mp4 | 13.4 MB |  | 2026-05-10 | `1fKN4IaDwfmG9uNZdGApaHWSf5aMILyIe` | **UNKNOWN (likely own, AI-made)** | one song per file, no artist, coastal titles that match the game's coast settings; Salt_on_the_Line sits in the planned-community build folder. Looks like the user's AI-generated songs (song + cover-art video). Confirm before marking cleared |
| Cedar_Rings_and_Salt.mp4 | video mp4 | 11.5 MB |  | 2026-05-10 | `1Y2ymHJ9VIcpI9gG5le2-PhnCz3Dl61jF` | **UNKNOWN (likely own, AI-made)** | one song per file, no artist, coastal titles that match the game's coast settings; Salt_on_the_Line sits in the planned-community build folder. Looks like the user's AI-generated songs (song + cover-art video). Confirm before marking cleared |
| Driftwood_in_the_Marine_Layer.mp4 | video mp4 | 9.9 MB |  | 2026-05-10 | `14gUW4yvF4PgrLdzvMPDcCIdvqwIIB7kK` | **UNKNOWN (likely own, AI-made)** | one song per file, no artist, coastal titles that match the game's coast settings; Salt_on_the_Line sits in the planned-community build folder. Looks like the user's AI-generated songs (song + cover-art video). Confirm before marking cleared |
| dutroux3.mp3 | mpeg | 146.6 MB |  | 2024-12-16 | `1Gkmh0jQJ76czbl4kC585JKFYrtdmWyTJ` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| dutroux5trailer.mp3 | mpeg | 36.9 MB |  | 2024-12-16 | `1Xhqy5RKrFKZd3EVyBjSyBMSybMHj8iC5` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| Elsehow - Afterimage – Instrumental Edition.zip | zip | 137.4 MB |  | 2026-05-10 | `12UQ5ATKdyN3jG8G5i7jv2m0nBw7Bk3Yg` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| Harbor’s_Edge.mp4 | video mp4 | 7.9 MB |  | 2026-05-03 | `1HLgS4p3HFTLvCUPutvWbc0RMI54qYbZR` | **UNKNOWN (likely own, AI-made)** | one song per file, no artist, coastal titles that match the game's coast settings; Salt_on_the_Line sits in the planned-community build folder. Looks like the user's AI-generated songs (song + cover-art video). Confirm before marking cleared |
| Harmony_Creek_Anthem_Part_I_2025-09-05T071823 (1).wav | wav | 15.7 MB | ~89 s | 2025-09-05 | `1RdzH1QZ9JsqO2DpK-RqK9kebS6lZxyN-` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T071823.wav | wav | 15.7 MB | ~89 s | 2025-09-05 | `1AZ9_IumTgU1facZWNIDJiJvwKe6kpXIK` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T072531.wav | wav | 11.8 MB | ~67 s | 2025-09-05 | `1lNv975XWfWXztHVYdySW1ujssdVdKsHV` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T072920.wav | wav | 11.1 MB | ~63 s | 2025-09-05 | `1Mn0E8NvPI0aynsVLgUESpzbNgLlEBi3S` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T073059 (1).wav | wav | 19.7 MB | ~1.9 min | 2025-09-05 | `1U0O_RKUJhX-Eure_ajvE2NfieeEtwj_w` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T073059.wav | wav | 19.7 MB | ~1.9 min | 2025-09-05 | `1HPo5d5TGWun_hsuRdMgy7sae_mnOZgru` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T073357.wav | wav | 29.4 MB | ~2.8 min | 2025-09-05 | `1NKhbdBRudDHfXW1twFp-1xJvpG80oErJ` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T073949 (1).wav | wav | 20.4 MB | ~1.9 min | 2025-09-05 | `1iqgfd_fHqZjvYPD3uBk4GyCE58gWqd4t` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T073949.wav | wav | 20.4 MB | ~1.9 min | 2025-09-05 | `1RkSCTa_RC-g3pqXyWnMpXDKKrNBY8bpG` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T074450 (1).wav | wav | 23.1 MB | ~2.2 min | 2025-09-05 | `1uu3o52NnigEB0QoAYGyESCFCWSI9ck0x` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T074450.wav | wav | 23.1 MB | ~2.2 min | 2025-09-05 | `1ATrHpxz9Yrz0vz4xGU_Ic_H8XFy5gIWN` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T075003 (1).wav | wav | 19.0 MB | ~1.8 min | 2025-09-05 | `1cotM5YYvrcL_vSBfp_JPGstHH2QkQCSk` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T075003.wav | wav | 19.0 MB | ~1.8 min | 2025-09-05 | `1P1K0FC-rGNc8yYUq0j0ZKudI6zXNv9Vj` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T075642 (1).wav | wav | 15.1 MB | ~86 s | 2025-09-05 | `1ecNckmkM4cejky7PsCc2CQ1G-tLiOimA` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T075642.wav | wav | 15.1 MB | ~86 s | 2025-09-05 | `1LrMExuyFlvw_Zphe_hAznGBYKCon93t7` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T075843 (1).wav | wav | 14.3 MB | ~81 s | 2025-09-05 | `1OMqHajneXtX8HCMsot0hcnecUXH7QjRM` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T075843.wav | wav | 14.3 MB | ~81 s | 2025-09-05 | `1-Xr8NA45LdsGlspRFzZQrabejOc7xdwb` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T080356.wav | wav | 14.6 MB | ~83 s | 2025-09-05 | `1JhZ45_mz43hKVoXXYboA6nM7QXig7AiC` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T080555 (1).wav | wav | 22.9 MB | ~2.2 min | 2025-09-05 | `1YVIv3uKWdL3p6OtZzAs3XFiJZmI1ytnv` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T080555 (2).wav | wav | 22.9 MB | ~2.2 min | 2025-09-05 | `1_cv_irPzsxB465luAL7pJnE2XlRFx84W` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T080555 (3).wav | wav | 22.9 MB | ~2.2 min | 2025-09-05 | `1dzYlb7jzXIqPn3ov8ltm7rum22bvPWfm` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Harmony_Creek_Anthem_Part_I_2025-09-05T080555.wav | wav | 22.9 MB | ~2.2 min | 2025-09-05 | `1hdqealgM8n_bH5a9Gw-xb0mCC0y2IEcj` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| I'd Like To Help You With Your Problem (Feat Slash)_v3_VM_4824.wav | wav | 74.3 MB | ~7.0 min | 2023-12-28 | `1dWSwhYd_PG15h5Rj5RuEhIKmP8iAQY9L` | **UNKNOWN** | a mix version ('v3_VM_4824', 'Feat Slash') — someone's session bounce; ask the user |
| Iron_Tide.mp4 | video mp4 | 10.7 MB |  | 2026-05-10 | `1Ngst2mJMCmDuW8P92CwyzNi9d9E7o1Mc` | **UNKNOWN (likely own, AI-made)** | one song per file, no artist, coastal titles that match the game's coast settings; Salt_on_the_Line sits in the planned-community build folder. Looks like the user's AI-generated songs (song + cover-art video). Confirm before marking cleared |
| King Gizzard & The Lizard Wizard - Omnium Gatherum.zip | zip | 199.2 MB |  | 2026-01-25 | `1h9mviCQUWCwKmj4hGKh7bxSrRzFiN5fR` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| Macroblank - party down in ghost town.zip | zip | 72.9 MB |  | 2026-05-10 | `1lIABCM3UN18tx5xkO1RuLufW9oQKLB10` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| Miguel Zenón - Música De Las Américas.zip | zip | 159.9 MB |  | 2026-05-10 | `1MKH28oaCZhXuWRiXxc1cJsJb4JaECJ0W` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| PERTURBATOR - Age of Aquarius.zip | zip | 148.4 MB |  | 2026-05-10 | `1T7y6Q8ZrHCWdLdbq879dXNQ09wlonDxO` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| Shadows_of_Small_Wood_2025-08-25T023917 (1).wav | wav | 19.4 MB | ~1.8 min | 2025-08-25 | `1Djg0iMie1IAzE1MysRmWkjiPDV1c1Pyu` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Shadows_of_Small_Wood_2025-08-25T023917.wav | wav | 19.4 MB | ~1.8 min | 2025-08-25 | `1AYGE23kd2ra9FgGsOb7yuTvofA2tovIF` | **ORIGINAL*** | named for the game's own places (Harmony Creek / the arcana / Small Wood), Aug–Sep 2025, in the build001 folder; the `Title_YYYY-MM-DDTHHMMSS` export name looks like an AI music generator — the user's own generation, rights follow that service's plan |
| Silicon Forest - Twilight of the Party Gods.mp3 | mpeg | 8.9 MB |  | 2026-05-10 | `1D5ab7fqIg8zNymK0uxHt2FIwItWSAMEI` | **THIRD_PARTY (probable)** | 'Artist - Title' naming of a released single; no sign it's the user's |
| Steel_Under_The_Tide.mp4 | video mp4 | 11.3 MB |  | 2026-05-10 | `1Tku-lC8Ck1StW8G3a8-avGXPNCgvFqUd` | **UNKNOWN (likely own, AI-made)** | one song per file, no artist, coastal titles that match the game's coast settings; Salt_on_the_Line sits in the planned-community build folder. Looks like the user's AI-generated songs (song + cover-art video). Confirm before marking cleared |
| TBXF2_TRAILER9jxp4.mp3 | mpeg | 9.5 MB |  | 2024-12-16 | `1LO8kP0I4TD04vR0e0nACk-b-b4ULQkkv` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| TBXF3.mp3 | mpeg | 141.7 MB |  | 2024-12-16 | `1x0UixQXD66yyGZLqNesH1NXTahLP10xr` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| tbxf5.mp3 | mpeg | 136.6 MB |  | 2024-12-16 | `141pvZUhgnqj2Jn6pL0I08nPeg7TAwtoY` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| TBXF_18nsjb.mp3 | mpeg | 107.6 MB |  | 2024-12-16 | `1PcmCNwj6YGtwGd6WMUK0dpm67mugnM_Q` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| teaserthxf42.mp3 | mpeg | 70.1 MB |  | 2024-12-16 | `1zXfcfx9znbcKo6fbixfbQL0c5nGMxwiW` | **THIRD_PARTY** | podcast episodes (true-crime series) — spoken word |
| The Dandy Warhols - Summer Of Hate (Single) (1).zip | zip | 16.8 MB |  | 2026-05-10 | `1Jx1IOb6x0PfXsLmdvJHXGa9Xw_YbD_Cr` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| The Dandy Warhols - Summer Of Hate (Single).zip | zip | 16.8 MB |  | 2026-05-10 | `1M3caBjwiWoVmXHIcJko4ImDrjRCrCjDW` | **THIRD_PARTY** | commercial release (artist – album/track naming) |

#### `My Drive/planned community - major arcana june build` — 2 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| Salt_on_the_Line.mp3 | mpeg | 3.8 MB |  | 2026-06-10 | `1Fm89OjQbVIBNYofvN79Qqye6Jj3s0QE3` | **UNKNOWN (likely own, AI-made)** | one song per file, no artist, coastal titles that match the game's coast settings; Salt_on_the_Line sits in the planned-community build folder. Looks like the user's AI-generated songs (song + cover-art video). Confirm before marking cleared |
| Salt_on_the_Line.mp4 | video mp4 | 8.8 MB |  | 2026-06-10 | `1ygp2uP9-ACJKEzmzTPyl7grgXX6SQB3N` | **UNKNOWN (likely own, AI-made)** | one song per file, no artist, coastal titles that match the game's coast settings; Salt_on_the_Line sits in the planned-community build folder. Looks like the user's AI-generated songs (song + cover-art video). Confirm before marking cleared |

#### `My Drive/scumm211` — 14 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| Glitchwave_Portrait_Video_Generation (1) [music].mp3 | mpeg | 0.2 MB |  | 2025-08-21 | `1Be2tsHiUIkoTmu88HQfAfzVWc_XgSHv9` | **UNKNOWN (AI)** | a ~15 s AI video soundtrack split into [music] / [vocals] stems (scumm211) |
| Glitchwave_Portrait_Video_Generation (1) [vocals].mp3 | mpeg | 0.2 MB |  | 2025-08-21 | `1Cls6q037WF_1PcAuuQMZE45K-Sffr-5e` | **UNKNOWN (AI)** | a ~15 s AI video soundtrack split into [music] / [vocals] stems (scumm211) |
| Glitchwave_Portrait_Video_Generation (1)[music+vocals].mp3 | mpeg | 0.3 MB |  | 2025-08-21 | `1u_s9X2UkxIgExJXErxExZQy9K9Qw-6j2` | **UNKNOWN (AI)** | a ~15 s AI video soundtrack split into [music] / [vocals] stems (scumm211) |
| Glitchwave_Portrait_Video_Generation [music].mp3 | mpeg | 0.2 MB |  | 2025-08-21 | `1T5xnz1uEj8fdoXEMxq_8cLQqnYMsslic` | **UNKNOWN (AI)** | a ~15 s AI video soundtrack split into [music] / [vocals] stems (scumm211) |
| Glitchwave_Portrait_Video_Generation [vocals].mp3 | mpeg | 0.2 MB |  | 2025-08-21 | `1OULIPkH3J-9UEv3uGGkwxo-AmKSXt0NA` | **UNKNOWN (AI)** | a ~15 s AI video soundtrack split into [music] / [vocals] stems (scumm211) |
| Glitchwave_Portrait_Video_Generation[music+vocals].mp3 | mpeg | 0.3 MB |  | 2025-08-21 | `1LlU5dJ1cDBTWVHqK3UcFeERADIgICeXr` | **UNKNOWN (AI)** | a ~15 s AI video soundtrack split into [music] / [vocals] stems (scumm211) |
| music (1).zip | zip | 24.6 MB |  | 2025-08-21 | `14hYdHw6yGeA1OlQJR-WukeFKj7K_LSp4` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music (2).zip | zip | 24.6 MB |  | 2025-08-21 | `1-MomwocnaIG-OlDh-WItXc7pKlYp4ONP` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music (3).zip | zip | 24.3 MB |  | 2025-08-21 | `1PliYYZm-mHRAaF5FxC4sfpvgHWkkZIK4` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music (4).zip | zip | 23.9 MB |  | 2025-08-21 | `1-7_q98EJ5Mdwb3NEVTAdZKYYRbz6Sxlj` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music (5).zip | zip | 23.2 MB |  | 2025-08-21 | `13Xja7vvr7TQtsBL-Q-DWd2SCHPA-AJGG` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music (6).zip | zip | 24.1 MB |  | 2025-08-21 | `18i9EtNWtxxnyvwHjfgmAnhMjhn--38L9` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music.zip | zip | 24.6 MB |  | 2025-08-21 | `14tQNuWFT6VH7MmxdIfxRkrt63AE9kEUc` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| speech.wav | wav | 0.9 MB | ~5 s | 2025-08-21 | `1kFLkHA921e_2prZOEHlJX5KbWKPM1Ls8` | **UNKNOWN** | speech, not music (scumm211) |

#### `My Drive/scumm211/music (2)` — 4 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| music1.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1vvMLG3BYp1DMmb-rT4kYSC0iG9D6Mzw0` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music2.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1VLHKuLZOLyjT0kHt5f6sWIgPESMb7f3q` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music3.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1eYKqMsl60BIIJq8zFXbp133mj3fQrT1Q` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music4.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1_C5IXQnkM9tlvOxG0SGiGdzmfEsRKOpF` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |

#### `My Drive/scumm211/music (4)` — 4 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| music1.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1UBwE0a8fF_F_7hA5oGYk7DsqceRXYrkV` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music2.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1JPwjPc0hQhjETDrV7PHvhYsXYy1r_pr3` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music3.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `14-wjtFEoNk1wRpkgg-vxdVhdXXQ2FVxV` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music4.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1_4VivkSX0dpinCubQMuMsWQjFMaEOT2p` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |

#### `My Drive/scumm211/music (5)` — 4 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| music1.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1q7RxURrEzC2ZpF9RBAF0laFiE4wr6oZ0` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music2.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1B4mhc1fi39BIxulHXAUQLpV2N3nh4fZm` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music3.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1IEdr-TnFEk_cPRwIwanBCla4i23bHgPZ` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music4.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1mhop80jhx7U3zX0AXAeccXO9hMf60n1H` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |

#### `My Drive/scumm211/music (6)` — 4 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| music1.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `10eA7qsAPSNAMq8phcN5Sz8HluODAht7c` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music2.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1kwEqnu2tlQp880jCYdjNZAqfzMMKH5k2` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music3.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1XJY0gLpeJenFmrW6AdeTV_eGjB_Jqwz2` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music4.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1dY7XQFe44Z4faJXeExV0T2x9rDdvMvft` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |

#### `My Drive/modern mythology build001/music (2)` — 4 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| music1.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1B3raLAS6SeMD5Hz5DS-qrmGJb2lwn9UR` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music2.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `150co2165FIVv_pPTcgN_5jw8pghPPPsB` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music3.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `162622pqxt2Qk6KKPAMpqSDyjEIy9yWTR` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music4.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1Gv3EJy-DQ7hlS9B_-0WKkUT0ZpnN70ZQ` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |

#### `My Drive/modern mythology build001/music (4)` — 4 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| music1.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1QY-p3E3xlnYF6tDAvW-rGut3Wks_oxmF` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music2.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `13rr0ImzgOoN2hsyCv5NVkwQfxYcdHp7X` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music3.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1h8tm_aI1gdI7igeeT24179-ykO9Ngvot` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music4.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1B809VI8EafuLE0k7lTQcG50UwVNuggpg` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |

#### `My Drive/modern mythology build001/music (5)` — 4 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| music1.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1QMXobEgdHeydOPlohR0IAJpx6Zv0DpER` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music2.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1NlJLfXxGom12GPoufvEKcmFm-L7HFIwM` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music3.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `17GvGkVVeqxAkAgl55uG0QF8YyFyILFkR` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music4.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1Wka3g9wnI-5bgI2OTNbAbVT4_LeOhLAh` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |

#### `My Drive/modern mythology build001/music (6)` — 4 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| music1.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1DOB9l7dk3t8V3Gln4KL3CAHPeLS8qem3` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music2.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1B_lloQLDYCd2iF0li3ke0_mX-nW_FdJ3` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music3.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1BUfspNtkuXs_fQk7ldau58bC3n5STtSB` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |
| music4.wav | wav | 6.3 MB | ~36 s | 2025-08-21 | `1u3Nb97wbHk4GsgC7k-SOr6qGUN3Xee7r` | **UNKNOWN (likely own)** | from the user's 2025 'scumm211' prototype; every WAV is exactly 6,291,544 bytes (a fixed-length render, ~36 s at 44.1 kHz stereo) — generated, not a commercial rip. Audition |

#### `My Drive/modern mythology build001/King Gizzard & The Lizard Wizard - Omnium Gatherum` — 16 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 01 The Dripping Tap.mp3 | mpeg | 44.1 MB | ~18.4 min | 2026-01-25 | `1EoejHugkK4zGBEZ0oA14JkvHZqXrE23O` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 02 Magenta Mountain.mp3 | mpeg | 14.7 MB | ~6.1 min | 2026-01-25 | `1HomstTGlyh3ev9vXUcg6yxhqjCVCHvS0` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 03 Kepler-22b.mp3 | mpeg | 7.9 MB | ~3.3 min | 2026-01-25 | `1su_zmmL8lp8jWolAhDM7kN6cKMo1Cwqm` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 04 Gaia.mp3 | mpeg | 12.6 MB | ~5.3 min | 2026-01-25 | `1hcV9PKIVTVBooIt0STAXOWAu7EuJbY_M` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 05 Ambergris.mp3 | mpeg | 10.8 MB | ~4.5 min | 2026-01-25 | `1KpUIwo3XtHCdi8nsj2X5DAsNoalmr37J` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 06 Sadie Sorceress.mp3 | mpeg | 7.7 MB | ~3.2 min | 2026-01-25 | `1Lx_OXZZKY2KaIlbiHgN-pfdXws7ISn9a` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 07 Evilest Man.mp3 | mpeg | 18.5 MB | ~7.7 min | 2026-01-25 | `1HWy5FdQ6TgzkQL-DYxTvVE803-KqKl2b` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 08 The Garden Goblin.mp3 | mpeg | 7.2 MB | ~3.0 min | 2026-01-25 | `1U8aaAEyEt-4bUAANGDIWdtf8SV4AzZhY` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 09 Blame It On The Weather.mp3 | mpeg | 6.2 MB | ~2.6 min | 2026-01-25 | `1p48wJb3LaDzD-mmIL-ofN2XLCKeLcxpS` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 10 Persistence.mp3 | mpeg | 9.3 MB | ~3.9 min | 2026-01-25 | `1ILZoB78Gfhme8vKkpcSUxitrkkJajWmj` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 11 The Grim Reaper.mp3 | mpeg | 7.6 MB | ~3.2 min | 2026-01-25 | `1ZkMnX2sfLcrhNyYskJH8fzgP-PORn6f7` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 12 Presumptuous.mp3 | mpeg | 11.9 MB | ~5.0 min | 2026-01-25 | `1jnDrzxeGl2nyyD00ySEA698MfIpmFsLU` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 13 Predator X.mp3 | mpeg | 9.2 MB | ~3.8 min | 2026-01-25 | `176hvDUPGyQzZ9v47DRBDdwMYu4Et6xye` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 14 Red Smoke.mp3 | mpeg | 10.6 MB | ~4.4 min | 2026-01-25 | `1NuIuorNhiBnesszRHK_fBcHNI2q_769X` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 15 Candles.mp3 | mpeg | 11.1 MB | ~4.6 min | 2026-01-25 | `1hB-tHAJSkxAIBkYbqvxDez3BWBB6G7BP` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| King Gizzard & The Lizard Wizard - Omnium Gatherum - 16 The Funeral.mp3 | mpeg | 5.9 MB | ~2.5 min | 2026-01-25 | `1ray_4DtcJUZnvE5W_8Tt91c-PxGxTxQn` | **THIRD_PARTY** | commercial release (artist – album/track naming) |

#### `My Drive/modern mythology build001/We Are Parasols - Body Horror` — 8 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| We Are Parasols - Body Horror - 01 Trauma Glam.mp3 | mpeg | 8.8 MB | ~3.7 min | 2025-12-25 | `1J8yAb7Hdl27wNXfkCw2lopCALBpN-rNs` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| We Are Parasols - Body Horror - 02 Can I Get a Little Less of Me-.mp3 | mpeg | 9.3 MB | ~3.9 min | 2025-12-25 | `1ey5wK7Gk415ymubu20uuSoBpdbMq6xoZ` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| We Are Parasols - Body Horror - 03 My Heart is all Blurred.mp3 | mpeg | 9.1 MB | ~3.8 min | 2025-12-25 | `1zcwpbUMobsCVkOdCyzY839dlD1xT7Hlx` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| We Are Parasols - Body Horror - 04 Fully Automated Luxury Communism (feat. Moriah West).mp3 | mpeg | 11.3 MB | ~4.7 min | 2025-12-25 | `1DhVagzcraFtcuHDTb7TjlMpMD94vWWnp` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| We Are Parasols - Body Horror - 05 Body Horror.mp3 | mpeg | 10.3 MB | ~4.3 min | 2025-12-25 | `1Bfmeln8L9B2XyJNXBo4SVzRmlIDAkgx9` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| We Are Parasols - Body Horror - 06 If Flesh is God.mp3 | mpeg | 7.9 MB | ~3.3 min | 2025-12-25 | `1g0QqFElDr3ozK8rWAblcBws41LJEx9Av` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| We Are Parasols - Body Horror - 07 Resistance.mp3 | mpeg | 10.1 MB | ~4.2 min | 2025-12-25 | `1Jg0wrHNOPwXOrEWbGLBfI42F0VLddFoM` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| We Are Parasols - Body Horror - 08 Forgotten (Even to the Sea).mp3 | mpeg | 9.2 MB | ~3.8 min | 2025-12-25 | `117zugbwe_H1sZyULWkjkm20BEdJSS89E` | **THIRD_PARTY** | commercial release (artist – album/track naming) |

#### `My Drive` (root, loose files) — 11 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| 01 Delta Green Final Report Mix 1.m4a | x-m4a | 12.7 MB |  | 2022-09-27 | `14RzjYAJxSjEsLbufc8fV0-16ogEG5gl7` | **UNKNOWN** | 'Final Report Mix 1' reads like a personal mix (Delta Green is a tabletop RPG); ask the user |
| 07 The Summer Of Hate .wav | x-wav | 52.7 MB | ~5.0 min | 2023-09-10 | `1nFwO3Bg20zhtkUeA_OpWQlMICru3idSu` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| 07 The Summer Of Hate .wav | x-wav | 52.7 MB | ~5.0 min | 2023-04-14 | `1nk68jETXnRi8udNPjYvxHChI-_Yog1Mm` | **THIRD_PARTY** | commercial release (artist – album/track naming) |
| 4.mp3 | mpeg | 131.4 MB |  | 2021-07-02 | `1-4rhTGbjS7MiHZtGh6Rp9ynOAGtQvqnv` | **UNKNOWN** | 131 MB (~1–2 h): a long recording or set, not a single track |
| Cedar_Rings_and_Salt.mp3 | mpeg | 3.7 MB |  | 2026-05-09 | `1SXW1Qqplot2NGLWOMfu0wMDWyhj8RfnE` | **UNKNOWN (likely own, AI-made)** | one song per file, no artist, coastal titles that match the game's coast settings; Salt_on_the_Line sits in the planned-community build folder. Looks like the user's AI-generated songs (song + cover-art video). Confirm before marking cleared |
| I am sound rowdy.m4a | mp4 | 7.1 MB |  | 2026-07-22 | `1qRUFJ2LuW7dXYZarkYgOyj6w85EavQwH` | **SKIPPED (One Model Nation)** | same songs as the 'one model nation finale' folder (smoke it / i am sound), saved at the root |
| i am sound short ending.mp3 | mpeg | 6.7 MB |  | 2026-07-31 | `1cm-kcRBlGRzK8I4h_5q66EKW_o9KMVTP` | **SKIPPED (One Model Nation)** | same songs as the 'one model nation finale' folder (smoke it / i am sound), saved at the root |
| mp3.zip | zip | 396.7 MB |  | 2026-05-28 | `1hdrBOT77dXmkxA4CcAME5pgpoZuh9Ps8` | **UNKNOWN** | 397 MB at the root, made 2026-05-28 — the same day as the May voice-line export; probably voice |
| Silicon Forest - Twilight of the Party Gods.mp3 | mpeg | 8.9 MB |  | 2026-05-10 | `1YhVCO4sfQQnaN793iODXlmQYEmUIQolU` | **THIRD_PARTY (probable)** | 'Artist - Title' naming of a released single; no sign it's the user's |
| Smoke it Final mix.mp3 | mpeg | 5.8 MB |  | 2026-07-31 | `1cmJkZkxosHQZM1vLp23NW_-zpwJSv_kK` | **SKIPPED (One Model Nation)** | same songs as the 'one model nation finale' folder (smoke it / i am sound), saved at the root |
| The Dandy Warhols - Summer Of Hate (Single).zip | zip | 16.8 MB |  | 2026-05-10 | `1diosaTotL3tdnHLtzPi0_FKEQ_d-_xh_` | **THIRD_PARTY** | commercial release (artist – album/track naming) |

#### `My Drive/fastball` — 1 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| 07 Let Love Back In Your Heart.mp3 | mpeg | 4.1 MB |  | 2024-07-04 | `15f-StW7lOs-CgTsuZlw_ceANPpMwevkE` | **THIRD_PARTY** | folder 'fastball' — the band Fastball; commercial track |

#### `My Drive/…/Shining Force CD (USA) (3R)/Shining Force CD (USA) (3R)` — 1 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| Shining Force CD (USA) (3R) (Track 07).bin | mpeg | 16.7 MB | ~95 s (CD audio) | 2016-07-27 | `1oWale_jL2CDGyCBWvaIYDCo-kVY5Cgxd` | **THIRD_PARTY** | a CD-audio track ripped from the Sega CD game Shining Force CD (raw .bin) |

#### `My Drive/rpgs` — 2 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| Gumshoe - PELG - The Yellow King - Music for The Yellow King.7z | x-7z-compressed | 31.8 MB |  | 2023-01-14 | `1NUmLniDLih-7OZRtRGl2xRhzHh7rtwuG` | **THIRD_PARTY** | a published tabletop-RPG soundtrack / audio pack |
| Mothership - Haunting of Ypsilon 14 [Audio Files].zip | zip | 108.8 MB |  | 2023-08-22 | `1vVPEG82iJXMk8dWQQ3t4bcABCPGkoHKy` | **THIRD_PARTY** | a published tabletop-RPG soundtrack / audio pack |

#### `My Drive/modern mythology build001/mekhq-0.49.19.1/data/sounds` — 1 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| call.wav | wav | 96 KB |  | 2024-05-11 | `1dS6tKXVgMiAAQsD00nSPzX9R5TRDuxT9` | **THIRD_PARTY** | a sound file inside the MekHQ app's data folder |

#### `My Drive/aphex twin unreleased dump 2015/aphex twin unreleased` — 109 file(s)

All **THIRD_PARTY** — Aphex Twin unreleased/leaked recordings (2015 dump). 489 MB total. Folder id `0BxPO5nay-qAaQ3ZseVFHZnc5ZG8`.

<details><summary>every file (name · size · id)</summary>

| name | size | file id |
|---|---|---|
| 1 chink 101.mp3 | 5.4 MB | `0BxPO5nay-qAaU1RUV0FzYVdWVTA` |
| 1 human rotation.mp3 | 4.5 MB | `0BxPO5nay-qAaMkh6RmdmNFZ2VlU` |
| 1 no cares.mp3 | 2.7 MB | `0BxPO5nay-qAaS0dwQVNLRExnR0U` |
| 10 bcr78.mp3 | 7.1 MB | `0BxPO5nay-qAaMWVxNWxpSDkwcTg` |
| 10 shit smothered.mp3 | 2.2 MB | `0BxPO5nay-qAaNHF2UUkxVGlvR1k` |
| 11 donkey rhubarb.mp3 | 4.2 MB | `0BxPO5nay-qAadXNiUjR6bDdlOW8` |
| 11 early morning clissold.mp3 | 5.7 MB | `0BxPO5nay-qAaS2NRSXl5dU9mdFE` |
| 11 phlangebeat.mp3 | 4.4 MB | `0BxPO5nay-qAaOHBGSjNiSDlQTDg` |
| 11 slo bird whistlepeel.mp3 | 3.4 MB | `0BxPO5nay-qAaeGtnMlgxdDZUa1E` |
| 12 rough beats.mp3 | 7.1 MB | `0BxPO5nay-qAaZVBnamZHdFA5R3c` |
| 12 space beat.mp3 | 4.9 MB | `0BxPO5nay-qAaZ3lNd2htLTlxZ2c` |
| 12.mp3 | 1.3 MB | `0BxPO5nay-qAadi1PbVp6NzJkVWc` |
| 13 barbarella on microdots.mp3 | 4.4 MB | `0BxPO5nay-qAaWmFWQmdhYm5zYnc` |
| 13 high hats.mp3 | 6.2 MB | `0BxPO5nay-qAaSUEydzhkRGhYMlk` |
| 13 short mental afx.mp3 | 0.4 MB | `0BxPO5nay-qAaLTNLVEFWZFRyZVk` |
| 14 07b.mp3 | 3.8 MB | `0BxPO5nay-qAaU3ZpSHBoVmd4U2c` |
| 14 make a baby.mp3 | 2.4 MB | `0BxPO5nay-qAaOXRaZzVGaW9WZTA` |
| 14 moodular acid.mp3 | 6.7 MB | `0BxPO5nay-qAaT241bUNONVVlY28` |
| 15 bradley jam pump.mp3 | 5.4 MB | `0BxPO5nay-qAacElHYnQ4U3JzeHc` |
| 15 twister.mp3 | 1.1 MB | `0BxPO5nay-qAaNGc5aW9qck53RzQ` |
| 16 fresher cleaner.mp3 | 6.2 MB | `0BxPO5nay-qAaZnZ5dmRCbmR1alU` |
| 16.mp3 | 6.4 MB | `0BxPO5nay-qAaMmEzS3B6STV4LU0` |
| 17 alis trak.mp3 | 4.1 MB | `0BxPO5nay-qAaWkNrelRneHVhUEU` |
| 17 kids beach.mp3 | 4.7 MB | `0BxPO5nay-qAaU0RuQVl6UWc4REU` |
| 18 with my family.mp3 | 4.0 MB | `0BxPO5nay-qAacWxHWjZLZExTdzQ` |
| 19 ssnb.mp3 | 5.6 MB | `0BxPO5nay-qAaMThMZGFvclJTTTg` |
| 19.mp3 | 4.6 MB | `0BxPO5nay-qAaT1RkbDV3U21LMHc` |
| 2 fx.mp3 | 6.2 MB | `0BxPO5nay-qAaWm5RY0hxVFNBaHM` |
| 2 gerald remix.mp3 | 5.2 MB | `0BxPO5nay-qAaOEhoUlNZTzloM0E` |
| 2 pcp 2.mp3 | 3.5 MB | `0BxPO5nay-qAaSWVmU2x3MldBZ1U` |
| 2 xame.mp3 | 5.5 MB | `0BxPO5nay-qAaSDR4SEhHbldrc2s` |
| 2.mp3 | 4.4 MB | `0BxPO5nay-qAaWFVQa0FRRzFnYjA` |
| 20 pink floyd.mp3 | 4.6 MB | `0BxPO5nay-qAaTHlwQ0sybXJ2ZWs` |
| 20 vtnm.mp3 | 3.1 MB | `0BxPO5nay-qAaQ2tKLWdCNVhHR28` |
| 21 hapshifter 1.mp3 | 6.0 MB | `0BxPO5nay-qAaLXdVY2ZCYlpleUk` |
| 21 vtnm2.mp3 | 4.3 MB | `0BxPO5nay-qAaSDkyN244c3BrMUE` |
| 21.mp3 | 5.3 MB | `0BxPO5nay-qAaSTlrVFNwMURwSE0` |
| 22 pearls.mp3 | 5.7 MB | `0BxPO5nay-qAaRlNMbjNGV2RyX00` |
| 23 moodular live.mp3 | 3.8 MB | `0BxPO5nay-qAaMW5XLWU1SExZbFE` |
| 24 squalitude.mp3 | 5.8 MB | `0BxPO5nay-qAaUUtnWEJqdDFYUVU` |
| 24.mp3 | 0.7 MB | `0BxPO5nay-qAaMzhBU0doSmVTQU0` |
| 25 funnel.mp3 | 3.8 MB | `0BxPO5nay-qAaa2R6Ni10OEVIMUE` |
| 26 5.mp3 | 3.0 MB | `0BxPO5nay-qAaeEdhRlYyVU5rMGc` |
| 28.mp3 | 7.1 MB | `0BxPO5nay-qAaeExvWF9NUDJuRHM` |
| 2tone.mp3 | 6.5 MB | `0BxPO5nay-qAaNEhXR1dzY1B4dE0` |
| 3.mp3 | 2.1 MB | `0BxPO5nay-qAaek51b1I0aTI5c2c` |
| 345 pe.mp3 | 7.0 MB | `0BxPO5nay-qAaQTE5RERWRndoVTA` |
| 35.mp3 | 10.9 MB | `0BxPO5nay-qAaRzk4bk1ocHdSdE0` |
| 37.mp3 | 8.8 MB | `0BxPO5nay-qAabmpMMHpRczR6cnM` |
| 38 fnkmg.mp3 | 6.4 MB | `0BxPO5nay-qAaZEZEMUotbHd2cEE` |
| 4 ach.mp3 | 7.3 MB | `0BxPO5nay-qAaZ3RpZW5LczgyRVE` |
| 4 ny groove.mp3 | 4.0 MB | `0BxPO5nay-qAaUDk3V0hVS1RBWlU` |
| 4 science.mp3 | 3.6 MB | `0BxPO5nay-qAaUUktbUg5LURmMzA` |
| 4.mp3 | 5.5 MB | `0BxPO5nay-qAaa2tsR01peTdIVDg` |
| 40 lannerlush full.mp3 | 2.9 MB | `0BxPO5nay-qAacUV3ekxzTnJIalU` |
| 5 acid music.mp3 | 3.0 MB | `0BxPO5nay-qAaQ1pna2txeU9mV3M` |
| 5 sline.mp3 | 9.2 MB | `0BxPO5nay-qAaNTRfNUFpNWVtSlE` |
| 5.mp3 | 4.7 MB | `0BxPO5nay-qAaQkZCbGJMMTZlajQ` |
| 6 fly beats.mp3 | 5.8 MB | `0BxPO5nay-qAaRDVQRF9USUFMdFU` |
| 6 plinky plonk.mp3 | 5.8 MB | `0BxPO5nay-qAaWjBRUDVlVk0zWk0` |
| 6.mp3 | 4.0 MB | `0BxPO5nay-qAaRFpKZWZGeVQxeVk` |
| 7 clapstab.mp3 | 4.1 MB | `0BxPO5nay-qAaT1VzUkhJd2pNaUk` |
| 7 cutting.mp3 | 3.8 MB | `0BxPO5nay-qAaWGdLbmVNNTZjRXc` |
| 7 f.mp3 | 3.7 MB | `0BxPO5nay-qAaQ2t2dmFmd2ZySEk` |
| 7.mp3 | 3.9 MB | `0BxPO5nay-qAaYmMxWjlpMFNPTzg` |
| 70s tune.mp3 | 4.2 MB | `0BxPO5nay-qAabEFjOTFEVUZjTDQ` |
| 71 1st bank trac.mp3 | 3.0 MB | `0BxPO5nay-qAaX3JrQ2RZd3lkZzA` |
| 8 knife fork freq.mp3 | 4.3 MB | `0BxPO5nay-qAaLXJBbHktTU5haGM` |
| 8 metal beat.mp3 | 0.9 MB | `0BxPO5nay-qAaWlFYVVZxYkNLZEU` |
| 8 utopia.mp3 | 7.0 MB | `0BxPO5nay-qAaMGtyWDV6WjEwVjQ` |
| 8 world waver.mp3 | 2.6 MB | `0BxPO5nay-qAaazRMcm5KTk5OUjA` |
| 9 leeds orbit.mp3 | 5.4 MB | `0BxPO5nay-qAaQjRKTHR1b1NwRTg` |
| 9 square dance.mp3 | 2.0 MB | `0BxPO5nay-qAaaWtfWUVUTmZsenc` |
| afx origtheme.mp3 | 4.8 MB | `0BxPO5nay-qAaclNBMUNsMHNndFU` |
| archponf.mp3 | 2.5 MB | `0BxPO5nay-qAadEdObjhnMDlnUGM` |
| bellbrk.mp3 | 5.9 MB | `0BxPO5nay-qAadWFMOHZaSVBXSk0` |
| bimbongo.mp3 | 3.1 MB | `0BxPO5nay-qAaZ0NyN0luYUUwUk0` |
| catsquidge 2.mp3 | 2.8 MB | `0BxPO5nay-qAaMFBhRFlud0FqWnc` |
| cooltempodemo.mp3 | 4.1 MB | `0BxPO5nay-qAaeG5SeDB4X1R4Vnc` |
| dance and play.mp3 | 5.0 MB | `0BxPO5nay-qAaQVhEMEs3Y1VRYkk` |
| dance2thebeat.mp3 | 4.2 MB | `0BxPO5nay-qAaVkM0T2QzZzRiSk0` |
| dixons theft mooow.mp3 | 4.3 MB | `0BxPO5nay-qAaS093VjdLY3NySTQ` |
| drone break.mp3 | 4.5 MB | `0BxPO5nay-qAacUZTd2pDOUZ5ZG8` |
| ep string.mp3 | 6.3 MB | `0BxPO5nay-qAaRUtSVFl2QThBY3c` |
| flanner b4 ardkore.mp3 | 0.9 MB | `0BxPO5nay-qAaNEppTlZfUnFKUHc` |
| fork rave.mp3 | 4.0 MB | `0BxPO5nay-qAaSEJETTl5V1FGN3M` |
| glockenspiel teac.mp3 | 3.6 MB | `0BxPO5nay-qAabmNIeTRfenNxc1E` |
| gpo beat.mp3 | 1.9 MB | `0BxPO5nay-qAaVWtJRW9iUkZPcmM` |
| how much i wanted you.mp3 | 5.3 MB | `0BxPO5nay-qAaeHhLNlVjSG5pVTQ` |
| lush ambulance 2.mp3 | 4.9 MB | `0BxPO5nay-qAaSFdJb0hGQ3dfUms` |
| martins car lpf.mp3 | 5.3 MB | `0BxPO5nay-qAaQ0JmRlpDdWtyQk0` |
| mental telepathy.mp3 | 4.6 MB | `0BxPO5nay-qAaNnpaaFNoM0VORzQ` |
| nova robotiks.mp3 | 1.4 MB | `0BxPO5nay-qAaeGZ6SVBjREY0NUE` |
| original chaos riff.mp3 | 5.0 MB | `0BxPO5nay-qAaTm1GUWY0X28teHM` |
| p string.mp3 | 6.8 MB | `0BxPO5nay-qAablVxYVpza3VFSlU` |
| parking lot.mp3 | 6.1 MB | `0BxPO5nay-qAaOGVEZzFZSmxBWTQ` |
| plinkyplonk.mp3 | 4.1 MB | `0BxPO5nay-qAaQmlRZ3U2cXNVV1E` |
| pump the shit.mp3 | 4.1 MB | `0BxPO5nay-qAaUTNvWVdqdGdSWHc` |
| quad rave teac.mp3 | 4.7 MB | `0BxPO5nay-qAaWklQcE1QY0ZOWlU` |
| red alert.mp3 | 4.6 MB | `0BxPO5nay-qAaOEY5X29BeTMzTnM` |
| renalglade sonar.mp3 | 3.4 MB | `0BxPO5nay-qAaOGNwLWtpS01YeEk` |
| sally vingoe.mp3 | 5.6 MB | `0BxPO5nay-qAaa29RbDlBVS1QUTQ` |
| sams car.mp3 | 4.8 MB | `0BxPO5nay-qAaT1MxTHJRV00xWDg` |
| somewhere.mp3 | 5.5 MB | `0BxPO5nay-qAaSDBIQU56UUcxZEU` |
| suzanne.mp3 | 3.7 MB | `0BxPO5nay-qAaaVpNNGx6S2dDdG8` |
| symbonsad.mp3 | 4.1 MB | `0BxPO5nay-qAabTRXdVdkN05lQXc` |
| thnx.mp3 | 1.6 MB | `0BxPO5nay-qAaWFNTN2F4MmlMR0k` |
| vocoder disco.mp3 | 3.4 MB | `0BxPO5nay-qAaRDQzb2FvU0kxVmc` |
| xrays.mp3 | 2.4 MB | `0BxPO5nay-qAaVnVqV2tST1ZXS1E` |

</details>


#### `My Drive/ilovebees` — 163 file(s)

All **THIRD_PARTY** — the 2004 'I Love Bees' ARG radio drama (Halo 2) — spoken word. 138 MB total. Folder id `0BxPO5nay-qAaaUV2ZFlQRTV6eWM`.

<details><summary>every file (name · size · id)</summary>

| name | size | file id |
|---|---|---|
| Chap1-01_Jan1.mp3 | 1.1 MB | `0BxPO5nay-qAaQ2lKQ3d6aURtUTg` |
| Chap1-02_Kamal1.mp3 | 0.4 MB | `0BxPO5nay-qAaVHZCQU4zbWE2R1k` |
| Chap1-03_Kamal2.mp3 | 0.4 MB | `0BxPO5nay-qAaYW5qLTk1NFRBRzg` |
| Chap1-04_Kamal3.mp3 | 0.5 MB | `0BxPO5nay-qAaTXowRURhZ01OM0k` |
| Chap1-05_Kamal4.mp3 | 0.7 MB | `0BxPO5nay-qAaNmxsWS0xeExZUEU` |
| Chap1-06_Kamal5.mp3 | 0.3 MB | `0BxPO5nay-qAaVmVrTkNXSGFEenc` |
| Chap1-07_Kamal6.mp3 | 0.5 MB | `0BxPO5nay-qAac0NKcl9yYmpETnM` |
| Chap1-08_Kamal7.mp3 | 0.7 MB | `0BxPO5nay-qAaeE5fdEtVM0pPUTA` |
| Chap1-09_Herzog1.mp3 | 1.3 MB | `0BxPO5nay-qAaakhwWmdLdkY3Tlk` |
| Chap1-10_Jersey1.mp3 | 1.5 MB | `0BxPO5nay-qAaZ1hxYnJuRWpBZVU` |
| Chap1-11_Jan2.mp3 | 1.6 MB | `0BxPO5nay-qAaUVVXNFFUVEtJQ28` |
| Chap1-12_Jan3.mp3 | 0.5 MB | `0BxPO5nay-qAaTTk4bGl0b1Z4MVU` |
| Chap1-13_Jersey2.mp3 | 0.4 MB | `0BxPO5nay-qAaeVVhdWYzV3VRMG8` |
| Chap10-01_Kamal1.mp3 | 1.1 MB | `0BxPO5nay-qAadmNOTjM0S09Ha3M` |
| Chap10-02_Kamal2.mp3 | 1.1 MB | `0BxPO5nay-qAaYnBDMDhBV2J5WXM` |
| Chap10-03_Kamal3.mp3 | 0.8 MB | `0BxPO5nay-qAaNnp5V1VORnEteVU` |
| Chap10-04_Jan1.mp3 | 1.4 MB | `0BxPO5nay-qAaMnRiaDFncjBobTA` |
| Chap10-05_Jan2.mp3 | 1.3 MB | `0BxPO5nay-qAab3E4THcwWmh6djg` |
| Chap10-06_Rani1.mp3 | 1.7 MB | `0BxPO5nay-qAaZHM4VE1zWG9LYzQ` |
| Chap10-07_Rani2.mp3 | 0.9 MB | `0BxPO5nay-qAaWTVCdEZPSVoyYnM` |
| Chap10-08_Rani3.mp3 | 1.0 MB | `0BxPO5nay-qAaeXZRNTlCWDQ2R3c` |
| Chap10-09_Jersey1.mp3 | 1.9 MB | `0BxPO5nay-qAaTWREUGNIb1BNdTQ` |
| Chap10-10_Herzog1.mp3 | 0.8 MB | `0BxPO5nay-qAaaTAxX041SGhjbjQ` |
| Chap11-01.mp3 | 0.5 MB | `0BxPO5nay-qAaQ0VMRXphRC11d2c` |
| Chap11-02.mp3 | 0.8 MB | `0BxPO5nay-qAadXdjMm9raURzV3M` |
| Chap11-03.mp3 | 1.6 MB | `0BxPO5nay-qAaUlpRYzF0bFJ0aUE` |
| Chap11-04.mp3 | 0.3 MB | `0BxPO5nay-qAacUNUbllrMHEyOTg` |
| Chap11-05.mp3 | 0.6 MB | `0BxPO5nay-qAaNElva0xtSUNRclk` |
| Chap11-06.mp3 | 0.5 MB | `0BxPO5nay-qAabHpJR1dWTjJLdFk` |
| Chap11-07.mp3 | 0.2 MB | `0BxPO5nay-qAaQTBXVWhTeVlPclE` |
| Chap11-08.mp3 | 0.4 MB | `0BxPO5nay-qAaYmh6eG52dk1Ielk` |
| Chap11-09.mp3 | 0.3 MB | `0BxPO5nay-qAaMTFpcnB3b1JXSU0` |
| Chap11-10.mp3 | 74 KB | `0BxPO5nay-qAaczlfU1ZwcGxZTWs` |
| Chap11-11.mp3 | 0.3 MB | `0BxPO5nay-qAaaVgzZk1naHJtR0E` |
| Chap11-12.mp3 | 0.2 MB | `0BxPO5nay-qAaX191cXNoMHctUDA` |
| Chap11-13.mp3 | 1.0 MB | `0BxPO5nay-qAaZ1B5Q0tPX2FOMlE` |
| Chap11-14.mp3 | 0.3 MB | `0BxPO5nay-qAaUWFmdml3RjhpQXc` |
| Chap11-15.mp3 | 0.3 MB | `0BxPO5nay-qAaQ1J2REpvcnpqV0E` |
| Chap11-16.mp3 | 0.3 MB | `0BxPO5nay-qAaVTI1ZFpMY3pxbkU` |
| Chap11-17.mp3 | 1.0 MB | `0BxPO5nay-qAaUFRKV3JXT2tjZGM` |
| Chap11-18.mp3 | 0.4 MB | `0BxPO5nay-qAabU9nRWczejBWdkE` |
| Chap11-19.mp3 | 0.4 MB | `0BxPO5nay-qAaWmNqTVo2UkloMms` |
| Chap11-20.mp3 | 0.5 MB | `0BxPO5nay-qAaby1OSVFISjJ6LUk` |
| Chap12-01_Rani1.mp3 | 1.3 MB | `0BxPO5nay-qAaT2Jvaml6RTlncms` |
| Chap12-02_Rani2.mp3 | 0.4 MB | `0BxPO5nay-qAaVkNia0hyZE9uajA` |
| Chap12-03_Jersey1.mp3 | 0.6 MB | `0BxPO5nay-qAaWkRhRFpPelZiczA` |
| Chap12-04_Jersey2.mp3 | 3.5 MB | `0BxPO5nay-qAaUlhMMkxSZ0NmdXM` |
| Chap12-05_Jan1.mp3 | 1.4 MB | `0BxPO5nay-qAaM1M2S3BtMGVxYzg` |
| Chap12-06_Jan2.mp3 | 1.5 MB | `0BxPO5nay-qAabnJ0SnVyRjlSNGs` |
| Chap12-07_Kamal1.mp3 | 2.0 MB | `0BxPO5nay-qAaZ3U2SHdad2VCWE0` |
| Chap12-08_Kamal2.mp3 | 0.8 MB | `0BxPO5nay-qAaRkc5bnhDRTVQX3M` |
| Chap12-09_Rani3.mp3 | 0.8 MB | `0BxPO5nay-qAaWDNpREpGcmtReE0` |
| Chap12-10_Jan3.mp3 | 0.6 MB | `0BxPO5nay-qAaR0NjaVBpTVhja3c` |
| Chap12-11_Jersey3.mp3 | 0.6 MB | `0BxPO5nay-qAaM3ZEajhJUWJEUUU` |
| Chap13.mp3 | 0.9 MB | `0BxPO5nay-qAaR0REaVlwYms5ZDQ` |
| Chap2-01_Kamal1.mp3 | 0.4 MB | `0BxPO5nay-qAaRHRyeFZhbVpKQVE` |
| Chap2-02_Kamal2.mp3 | 0.6 MB | `0BxPO5nay-qAaS1BhZXJLQm5zOHM` |
| Chap2-03_Kamal3.mp3 | 0.5 MB | `0BxPO5nay-qAaNTdMNzBJcl9HRE0` |
| Chap2-04_Kamal4.mp3 | 2.0 MB | `0BxPO5nay-qAaQ1hZODdPVWhMeWc` |
| Chap2-05_Kamal5.mp3 | 0.6 MB | `0BxPO5nay-qAaN2pTZXdPd213YzQ` |
| Chap2-06_Jan1.mp3 | 0.7 MB | `0BxPO5nay-qAaODdpMjlxU0NjUkk` |
| Chap2-07_Jan2.mp3 | 0.7 MB | `0BxPO5nay-qAaU0ZHY29TS2lIb2s` |
| Chap2-08_Jan3.mp3 | 0.7 MB | `0BxPO5nay-qAaakNTUEJtdTE0STA` |
| Chap2-09_Jan4.mp3 | 0.8 MB | `0BxPO5nay-qAaU3NvcXZnNlVhb3M` |
| Chap2-10_Herzog1.mp3 | 0.7 MB | `0BxPO5nay-qAaSjRfM0t6aHpUYzQ` |
| Chap2-11_Jersey1.mp3 | 1.9 MB | `0BxPO5nay-qAaRjhTTTBhMjZ2dTA` |
| Chap3-01_Jan1.mp3 | 1.4 MB | `0BxPO5nay-qAaVklLckI3QnlSZ2c` |
| Chap3-02_Jan2.mp3 | 0.9 MB | `0BxPO5nay-qAaNWRodjdmVkJYNEE` |
| Chap3-03_Jan3.mp3 | 0.4 MB | `0BxPO5nay-qAaamRKam9aNmlwbEE` |
| Chap3-04_Jan4.mp3 | 0.4 MB | `0BxPO5nay-qAaMm9teGVzQzFncG8` |
| Chap3-05_Jersey1.mp3 | 1.7 MB | `0BxPO5nay-qAackJSRmtKUnl3ODQ` |
| Chap3-06_Herzog1.mp3 | 1.2 MB | `0BxPO5nay-qAackRteWxFVkJNQnM` |
| Chap3-07_Kamal1.mp3 | 0.3 MB | `0BxPO5nay-qAaZ3AxM3NzYWJDbEk` |
| Chap3-08_Kamal2.mp3 | 0.9 MB | `0BxPO5nay-qAaanp4SjNuNXRhMVk` |
| Chap3-09_Kamal3.mp3 | 1.4 MB | `0BxPO5nay-qAaTFBRMTFYTE9HcUE` |
| Chap3-10_Kamal4.mp3 | 0.6 MB | `0BxPO5nay-qAadnU2amZHVlZIbTg` |
| Chap4-01_Kamal1.mp3 | 0.6 MB | `0BxPO5nay-qAaWXZXRTd6aXUzNnM` |
| Chap4-02_Kamal2.mp3 | 1.1 MB | `0BxPO5nay-qAaTkQyS0cydDZ5Z28` |
| Chap4-03_Kamal3.mp3 | 0.7 MB | `0BxPO5nay-qAaRUIxYmoxeXhMTU0` |
| Chap4-04_Jan1.mp3 | 1.0 MB | `0BxPO5nay-qAaYkVVWFdwcXVFbVk` |
| Chap4-05_Jan2.mp3 | 2.0 MB | `0BxPO5nay-qAaU2NlZmhXb1NScFk` |
| Chap4-06_Jan3.mp3 | 0.6 MB | `0BxPO5nay-qAacU80aDcxVlJvNkE` |
| Chap4-07_Jersey1.mp3 | 1.6 MB | `0BxPO5nay-qAaU2xkQnh2WWZzSWM` |
| Chap4-08_Rani1.mp3 | 0.9 MB | `0BxPO5nay-qAaZG0tczhZc2tPVFU` |
| Chap4-09_Rani2.mp3 | 0.6 MB | `0BxPO5nay-qAaR1FpaHhKOWY0UHM` |
| Chap4-10_Rani3.mp3 | 0.4 MB | `0BxPO5nay-qAacDg5UkotRS13Yjg` |
| Chap4-11_Rani4.mp3 | 0.5 MB | `0BxPO5nay-qAaU296c1I1cm9SRHM` |
| Chap4-12_Rani5.mp3 | 0.6 MB | `0BxPO5nay-qAaN1dlMEFGUDlZUWs` |
| Chap4-13_Rani6.mp3 | 0.5 MB | `0BxPO5nay-qAaNFU0UjZxcHVydjA` |
| Chap4-14_Jersey2.mp3 | 0.4 MB | `0BxPO5nay-qAaU3NNbmpIZ2NEZ00` |
| Chap4-15_Herzog1.mp3 | 0.9 MB | `0BxPO5nay-qAabmI5VlByNEhEeVE` |
| Chap5-01_Kamal1.mp3 | 1.2 MB | `0BxPO5nay-qAaaERvV3dkWkpkeTg` |
| Chap5-02_Kamal2.mp3 | 0.3 MB | `0BxPO5nay-qAaOVAyRXdBY0t2VlU` |
| Chap5-03_Kamal3.mp3 | 0.6 MB | `0BxPO5nay-qAaeUZyMFMySk9jQmc` |
| Chap5-04_Kamal4.mp3 | 0.5 MB | `0BxPO5nay-qAaOFlmelJ1eXJYZHc` |
| Chap5-05_Kamal5.mp3 | 0.5 MB | `0BxPO5nay-qAacFI1MFkwU2dYNUE` |
| Chap5-06_Rani1.mp3 | 1.0 MB | `0BxPO5nay-qAaU0V6Yld5b1AxTGM` |
| Chap5-07_Rani2.mp3 | 0.6 MB | `0BxPO5nay-qAaM3lmSmRrQjVVU3c` |
| Chap5-08_Rani3.mp3 | 0.6 MB | `0BxPO5nay-qAaSXVldGY2a29yRjQ` |
| Chap5-09_Rani4.mp3 | 0.5 MB | `0BxPO5nay-qAaQ2VLQWdMaGVZWHM` |
| Chap5-10_Rani5.mp3 | 0.7 MB | `0BxPO5nay-qAaVGxTVFR2WHZxNTA` |
| Chap5-11_Jan1.mp3 | 1.3 MB | `0BxPO5nay-qAaQ0J5aFNCZ1pIT1E` |
| Chap5-12_Jan2.mp3 | 1.1 MB | `0BxPO5nay-qAaVVFiZnRoZkNyMkU` |
| Chap5-13_Jan3.mp3 | 0.3 MB | `0BxPO5nay-qAabUFOSW1iM1k5Q00` |
| Chap5-14_Jan4.mp3 | 0.3 MB | `0BxPO5nay-qAaZFI2OGlXcjlrcjQ` |
| Chap5-15_Jersey1.mp3 | 1.6 MB | `0BxPO5nay-qAadWYyVmpYUzNyWjA` |
| Chap5-16_Herzog1.mp3 | 1.1 MB | `0BxPO5nay-qAaTkw3SkhVU2RTZlk` |
| Chap6-01_Kamal1.mp3 | 1.1 MB | `0BxPO5nay-qAaRDU3QS1tWHJxOEk` |
| Chap6-02_Kamal2.mp3 | 0.6 MB | `0BxPO5nay-qAaZzZqVmtNamprWjA` |
| Chap6-03_Jan1.mp3 | 0.5 MB | `0BxPO5nay-qAaTnV1ZVZBX2ZKTTg` |
| Chap6-04_Jan2.mp3 | 0.6 MB | `0BxPO5nay-qAaaVNJOTh3M3U1TTQ` |
| Chap6-05_Jan3.mp3 | 2.8 MB | `0BxPO5nay-qAaQkFQVlItQVNNVU0` |
| Chap6-06_Jersey1.mp3 | 0.2 MB | `0BxPO5nay-qAaeEh0SjF0Yzc0bnc` |
| Chap6-07_Jersey2.mp3 | 1.1 MB | `0BxPO5nay-qAaRDAwamdkcFFJLUk` |
| Chap6-08_Jersey3.mp3 | 0.2 MB | `0BxPO5nay-qAaWWp6RHZoelptVzQ` |
| Chap6-09_Rani1.mp3 | 0.8 MB | `0BxPO5nay-qAaNTQ1bTlrSTl2QVk` |
| Chap6-10_Rani2.mp3 | 0.5 MB | `0BxPO5nay-qAaTTNsQUxVRDJvTk0` |
| Chap6-11_Rani3.mp3 | 0.5 MB | `0BxPO5nay-qAab3JwOGhkbFhwVWM` |
| Chap6-12_Rani4.mp3 | 0.5 MB | `0BxPO5nay-qAadHN5R1g2dGhuWGs` |
| Chap6-13_Herzog1.mp3 | 0.4 MB | `0BxPO5nay-qAabjV5MEtIT2tfOU0` |
| Chap6-14_Herzog2.mp3 | 0.5 MB | `0BxPO5nay-qAaTWNuYXhBTHlSNGs` |
| Chap7-01_Rani1.mp3 | 0.8 MB | `0BxPO5nay-qAaN203N1VDdnpZV2s` |
| Chap7-02_Rani2.mp3 | 0.6 MB | `0BxPO5nay-qAaTHFLaVYzN2hPb00` |
| Chap7-03_Rani3.mp3 | 0.5 MB | `0BxPO5nay-qAaQzlmbk1DeFJYREk` |
| Chap7-04_Rani4.mp3 | 1.7 MB | `0BxPO5nay-qAaaGxTWGtBcTc0RGc` |
| Chap7-05_Kamal1.mp3 | 0.8 MB | `0BxPO5nay-qAaMVhGNnpJdThlZ1U` |
| Chap7-06_Kamal2.mp3 | 0.4 MB | `0BxPO5nay-qAaWXBHTm5rcFJLWUk` |
| Chap7-07_Kamal3.mp3 | 0.7 MB | `0BxPO5nay-qAaZmg3VHhuMFR0RzA` |
| Chap7-08_Kamal4.mp3 | 0.9 MB | `0BxPO5nay-qAad250OXJjSXI3cUk` |
| Chap7-09_Jan1.mp3 | 1.1 MB | `0BxPO5nay-qAaTUJmbk9TY2Vic3M` |
| Chap7-10_Jan2.mp3 | 1.2 MB | `0BxPO5nay-qAaeFFTdjRwaHoxdlE` |
| Chap7-11_Jersey1.mp3 | 1.2 MB | `0BxPO5nay-qAaTmduc1JudmNDNDg` |
| Chap7-12_Jan3.mp3 | 0.6 MB | `0BxPO5nay-qAaQ0YwQm8yUEhyNGs` |
| Chap7-13_Herzog1.mp3 | 1.0 MB | `0BxPO5nay-qAaeWN0dG9NTmNMOHc` |
| Chap8-01_Kamal1.mp3 | 0.3 MB | `0BxPO5nay-qAaNjlRWjc0R1RCVWs` |
| Chap8-02_Kamal2.mp3 | 1.8 MB | `0BxPO5nay-qAad3BnbHJFVUdkNEE` |
| Chap8-03_Kamal3.mp3 | 0.4 MB | `0BxPO5nay-qAaSzlRaXRpbzViMmc` |
| Chap8-04_Kamal4.mp3 | 0.4 MB | `0BxPO5nay-qAaR3RmdUZpQVdFSWM` |
| Chap8-05_Jersey1.mp3 | 1.2 MB | `0BxPO5nay-qAaeXliLU5NQXZOcFE` |
| Chap8-06_Jan1.mp3 | 0.6 MB | `0BxPO5nay-qAaNUR4UkxWRzF2YWM` |
| Chap8-07_Jan2.mp3 | 0.9 MB | `0BxPO5nay-qAabGZLUVN2YWpJdkE` |
| Chap8-08_Jan3.mp3 | 0.7 MB | `0BxPO5nay-qAaUVRENTJiQzRveUU` |
| Chap8-09_Jan4.mp3 | 0.5 MB | `0BxPO5nay-qAac29VaTBlbjBnS3c` |
| Chap8-10_Jersey2.mp3 | 0.9 MB | `0BxPO5nay-qAaaTJPYXNKQVFuc3M` |
| Chap8-11_Rani1.mp3 | 0.4 MB | `0BxPO5nay-qAab2VfWFRwZkZodG8` |
| Chap8-12_Rani2.mp3 | 0.9 MB | `0BxPO5nay-qAaVXB1cWdQV0MxM0k` |
| Chap8-13_Rani3.mp3 | 1.3 MB | `0BxPO5nay-qAaaEk1Sk1YRzQtNTQ` |
| Chap8-14_Rani4.mp3 | 0.5 MB | `0BxPO5nay-qAadTBrTmNWTTB3U0U` |
| Chap8-15_Rani5.mp3 | 0.3 MB | `0BxPO5nay-qAaTW1ienljWWhadUE` |
| Chap8-16_Herzog1.mp3 | 0.7 MB | `0BxPO5nay-qAaY2NDNTFrWEpXdXM` |
| Chap9-01_Kamal1.mp3 | 1.2 MB | `0BxPO5nay-qAaWUc4Z2V0S2NXeWs` |
| Chap9-02_Kamal2.mp3 | 1.5 MB | `0BxPO5nay-qAadmJleGxDNGd6OXc` |
| Chap9-03_Kamal3.mp3 | 1.4 MB | `0BxPO5nay-qAadGsyaGkwV1lCN1k` |
| Chap9-04_Jan1.mp3 | 0.8 MB | `0BxPO5nay-qAabjNxNGdBVXBac3M` |
| Chap9-05_Jan2.mp3 | 1.6 MB | `0BxPO5nay-qAabU5jRXdXMmFtQVE` |
| Chap9-06_Jan3.mp3 | 1.6 MB | `0BxPO5nay-qAaWTRKNGJkaHlhQ1U` |
| Chap9-07_Jersey1.mp3 | 1.7 MB | `0BxPO5nay-qAaLTJtZm82Uk1mUDQ` |
| Chap9-08_Rani1.mp3 | 1.8 MB | `0BxPO5nay-qAaQjRaMVZzMThiRVU` |
| Chap9-09_Rani2.mp3 | 0.5 MB | `0BxPO5nay-qAaTTVCOFZPYkhDTU0` |
| Chap9-10_Rani3.mp3 | 0.3 MB | `0BxPO5nay-qAaUHNiX2g4ZmpHMnc` |
| Chap9-11_Rani4.mp3 | 1.4 MB | `0BxPO5nay-qAadjFGMGxaR0FTRnc` |
| Chap9-12_Herzog1.mp3 | 0.7 MB | `0BxPO5nay-qAaZ0lfRlNISUNoX1E` |
| RadioDrama.m3u | 19 KB | `0BxPO5nay-qAaREd0Y3l0OG5lb0U` |

</details>


#### `My Drive/one model nation finale` — 2 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| 03 Mission To Mars (There's No Need to Mess Up The Trip).wav | wav | 43.7 MB | ~4.1 min | 2026-07-09 | `1VKZw7Jr4FSxhFFc6dDUwReyo5v-RBhK6` | **SKIPPED (One Model Nation)** | in the One Model Nation project's folders — someone else's project |
| i am sound vocal unity.mp3 | mpeg | 8.1 MB |  | 2026-07-09 | `1QZCXnRYxUmYN2xKxx5MLcBGI-TFNUZv9` | **SKIPPED (One Model Nation)** | in the One Model Nation project's folders — someone else's project |

#### `My Drive/one model nation finale/one model nation finale work/claude reference and output/opening act and venue reference` — 1 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| 01 smoke it clear vocals.mp3 | mpeg | 6.6 MB |  | 2026-06-26 | `1ZdE6ShReFDv7RUC_uVWJI58EM1rU_GtU` | **SKIPPED (One Model Nation)** | in the One Model Nation project's folders — someone else's project |

#### `My Drive/one model nation finale/one model nation finale/drive-download-20260623T180148Z-3-001` — 1 file(s)

| name | type | size | est. length | modified | file id | provenance | why |
|---|---|---|---|---|---|---|---|
| 01 smoke it clear vocals.mp3 | mpeg | 6.6 MB |  | 2026-04-14 | `19_MhqZ8ItZbhySQN1oQTOEJcr_C38RdA` | **SKIPPED (One Model Nation)** | in the One Model Nation project's folders — someone else's project |

## 2. Provenance rollup and reasoning

| Group | Files (distinct) | Call | Why |
|---|---|---|---|
| Project mirror `ModernMythology/godot/assets/audio/{bgm,sfx}` + older `…/repo/godot/assets/audio/bgm` | 8 | ORIGINAL (project) | the game's own Drive mirror; all already in the repo (section 4) |
| `Harmony_Creek_Anthem_Part_I_*`, `Arcana_of_Decay_*`, `Shadows_of_Small_Wood_*` (build001, Aug–Sep 2025) | 30 (15) | **ORIGINAL\*** | Named for Harmony Creek (Vol 6), the arcana (Vol 5) and Small Wood (Vol 2). The many timestamped takes (`Title_2025-09-05T075642.wav`) are the export pattern of an AI music generator. These are the user's own generations, but import them as *cleared* only if that service's plan grants the rights; otherwise flag them like third-party. |
| Coastal songs: `Salt_on_the_Line` (.mp3 + .mp4, in *planned community - major arcana june build*), `Cedar_Rings_and_Salt` (.mp3 + .mp4), `Driftwood_in_the_Marine_Layer`, `Bell_in_the_Gale`, `Harbor’s_Edge`, `Iron_Tide`, `Steel_Under_The_Tide` (.mp4) | 9 (7) | UNKNOWN, lean own / AI-made | One song per file, no artist, sitting next to the user's project builds. They look like AI song exports with cover-art video, and likely have vocals. Ask the user. |
| `music1–4.wav` ×8 folders + 7 `music*.zip` (*scumm211*, copied into build001) | 39 (16) | UNKNOWN, lean own | Every WAV is exactly 6,291,544 bytes, a fixed-length generated render of about 36 s, not a rip. They come from the user's 2025 SCUMM-style prototype. Audition them. |
| `Glitchwave_Portrait_Video_Generation` [music] / [vocals] / [music+vocals] | 6 | UNKNOWN (AI) | a ~15 s AI-video soundtrack split into stems |
| Aphex Twin unreleased | 109 | THIRD_PARTY | leaked / unreleased Aphex Twin, from the 2015 dump |
| King Gizzard *Omnium Gatherum* (16 + zip), We Are Parasols *Body Horror* (8) | 25 | THIRD_PARTY | commercial albums |
| Album zips: PERTURBATOR *Age of Aquarius*, Macroblank *party down in ghost town*, Elsehow *Afterimage (Instrumental)*, Miguel Zenón *Música De Las Américas*, Dandy Warhols *Summer Of Hate* (×3 zip + 2 wav) | 9 | THIRD_PARTY | commercial releases |
| Fastball `07 Let Love Back In Your Heart.mp3`, `Shining Force CD (USA) (3R) (Track 07).bin` | 2 | THIRD_PARTY | a commercial track; a Sega CD game's audio track |
| `rpgs/`: Mothership *Haunting of Ypsilon 14 [Audio Files]*.zip, Pelgrane *Music for The Yellow King*.7z | 2 | THIRD_PARTY | published tabletop-RPG audio packs |
| `Silicon Forest - Twilight of the Party Gods.mp3` (×2), `03 The Gods Have Become Disease.m4a` | 3 | THIRD_PARTY (probable) | artist–title or track-number naming of a released record |
| `I'd Like To Help You With Your Problem (Feat Slash)_v3_VM_4824.wav`, `01 Delta Green Final Report Mix 1.m4a`, `4.mp3` (131 MB) | 3 | UNKNOWN | The first two read like session bounces or personal mixes. `4.mp3` is a 1–2 hour recording. Ask the user. |
| Podcasts (Brabant Killers / Dutroux / TBXF episodes), *ilovebees* radio drama, `speech.wav`, `call.wav` (MekHQ app data), `mp3.zip` (397 MB, made the same day as the May voice export) | 186 | not music | excluded from placement |
| One Model Nation songs (My Drive) | 7 | SKIPPED | someone else's project |

## 3. Placement proposal: what could fill the biggest gaps

**How the gap is counted.** "Gap" means scene nodes that play no chapter music today. It includes:
- chapters whose only catalog track has no file, even after AudioMgr's `.wav` / `.temp.ogg` / `.stems.json` fallbacks;
- SILENT scenes that no catalog entry names and that get no bgm node or locale track from the director.

**Route column:**
- **fill**: the track's catalog id exists and its chapters already name the scenes, so giving the id audio is enough.
- **+name**: the scenes also have to be named. Either add them to the track's chapters in `project/vn-music.jsx` and re-export, or add direction.json `scenes` cue sheets. That is a repo change for Claude after the user picks; never hand-edit `music_catalog.json`.

**Recipe** is the AUDIO DIRECTOR REMIX / COVER recipe a third-party or unconfirmed file would go through (section 5).

| # | Gap (nodes) | Target track (catalog brief) | Route | Drive file (id) | Provenance | Why it fits |
|---|---|---|---|---|---|---|
| 1 | **682** (20 SILENT eps) + 16 | `vol5_whispers_theme` *Whispers from the Liminal*: "a channel page past midnight; late-night broadcast theme" | fill + name ep01–ep23 | `Arcana_of_Decay_2025-09-05T070722.wav` (`1-DDEyuuyE_tsDXE5UJBTQ369yxGObktb`, ~1.7 min) or `…T070957.wav` (`1lRIG4MEpthKOa3mDjix8cOwUzAbuJc6z`, ~1.5 min) | ORIGINAL\* | Every prelude episode is titled "Whispers from the Liminal — ep. N" in its scene JSON. The track is named for the arcana, whose register is "swampy + arcade". The user's own material covers the single biggest silence. |
| 2 | **603** (12 chapters) + 28 (`vol3_ch6_binder` bgm node) | `vol3_signal_drone` *The Transmission*: "the ruined-future carrier wave; the time pod humming" | fill | Mothership *Haunting of Ypsilon 14 [Audio Files]*.zip (`1vVPEG82iJXMk8dWQQ3t4bcABCPGkoHKy`): a station-hum cue → STRETCH. Alt: Aphex `drone break.mp3` (`0BxPO5nay-qAacUZTd2pDOUZ5ZG8`) | THIRD_PARTY | A sci-fi-horror ambience pack is the nearest thing in the Drive to a carrier-wave hum. STRETCH keeps it a bed, not a song. |
| 3 | **510** (16 chapters) + 32 (bgm nodes in `vol4_index_cards`, `vol4_drawer`) | `vol4_xerox_hum` *Scraps*: "the desk after midnight, copier idling… the zine table" | fill | scumm211 `music1–4.wav`, 16 distinct loops (e.g. `scumm211/music (2)/music1.wav` `1vvMLG3BYp1DMmb-rT4kYSC0iG9D6Mzw0`); audition first. Alt: Aphex `glockenspiel teac.mp3` (`0BxPO5nay-qAabmNIeTRfenNxc1E`) → TAPE | UNKNOWN (lean own) / THIRD_PARTY | The only non-third-party loops in the Drive. TAPE turns any source into "a copy of a copy". The Vol 4 zine / scrap / drawer / poem families add another ~500 silent nodes (`vol4_zine` alone 227) that could be named onto this same track. |
| 4 | **315** | `vol3_texas_summer` *Last Weekend of Summer*: "Texas after rain, strip-mall sodium light" | fill | Fastball `07 Let Love Back In Your Heart.mp3` (`15f-StW7lOs-CgTsuZlw_ceANPpMwevkE`) → COVER or UNDERSCORE | THIRD_PARTY | Fastball is a 90s Texas guitar-pop band. The three *acceptable losses* scenes open on an August ballfield dugout and a pizza parlor in rain (their bg names). |
| 5 | **301** | `vol3_club_pulse` *Friday, 1 A.M.*: "industrial downtown, a kick drum through two walls" | fill | PERTURBATOR *Age of Aquarius*.zip (`1T7y6Q8ZrHCWdLdbq879dXNQ09wlonDxO`) → DUB. Alt: We Are Parasols *Trauma Glam* (`1J8yAb7Hdl27wNXfkCw2lopCALBpN-rNs`) | THIRD_PARTY | Darksynth for an industrial club. DUB's drop-outs and filter sweeps read as music heard through walls. |
| 6 | **187** | `vol4_photocopier_drone` *Generation Loss*: "every copy a little further from the first" | fill | Macroblank *party down in ghost town*.zip (`1lIABCM3UN18tx5xkO1RuLufW9oQKLB10`) → TAPE or STRETCH | THIRD_PARTY | A degraded-loop source plus TAPE's wow and flutter is generation loss, literally. |
| 7 | **183** | `vol3_neon_drift` *Names in Neon*: "a synth pad under buzzing tubes" | fill | We Are Parasols *My Heart is all Blurred* (`1zcwpbUMobsCVkOdCyzY839dlD1xT7Hlx`) → UNDERSCORE; alt a PERTURBATOR track | THIRD_PARTY | A neon synth register. UNDERSCORE drops the drums so it sits under the four *invitation / names in neon / the coast* scenes. |
| 8 | **180** | `vol4_classroom_hum` *In/Flux*: "a Texas middle school: before the bell, between periods" | fill | Elsehow *Afterimage – Instrumental Edition*.zip (`12UQ5ATKdyN3jG8G5i7jv2m0nBw7Bk3Yg`) → UNDERSCORE | THIRD_PARTY | An instrumental edition has no vocals fighting the dialogue. Genre unverified, so audition. |
| 9 | **168** | `vol3_hospital_hum` *Houston, After Hours*: "the ward at night; monitor pips, air handlers" | fill | Aphex `lush ambulance 2.mp3` (`0BxPO5nay-qAaSFdJb0hGQ3dfUms`) → STRETCH; alt a Mothership ambience cue | THIRD_PARTY | Night-ward ambience. STRETCH turns it into air-handler-like pads. |
| 10 | **162** | `vol3_pulp_theme` *Earthman!*: "forties serial fanfare worn to a whisper… the time pod" | fill | King Gizzard *Kepler-22b* (`1su_zmmL8lp8jWolAhDM7kN6cKMo1Cwqm`) → DREAM; alt *Predator X* (`176hvDUPGyQzZ9v47DRBDdwMYu4Et6xye`) | THIRD_PARTY | A sci-fi-titled psych tune. DREAM halves the tempo and drops the drums, which is "worn to a whisper". |
| 11 | **136** + 34 (`vol4_goggles` bgm node) | `vol4_glass_tower` *Glass Tower on the Pacific*: "monitors on in a tower over the water" | fill | `Harbor’s_Edge.mp4` (`1HLgS4p3HFTLvCUPutvWbc0RMI54qYbZR`) → STRETCH | UNKNOWN (lean own) | A water-titled song stretched into a bed. Its audio has to come out of the MP4 first. |
| 12 | **117** | `vol2_scumm_adlib` *Sixteen Colors*: "dream journal, 1994; a point-and-click nightmare on a cheap FM sound card" | fill | scumm211 `music1–4.wav` (16 loops). Alt: `Shining Force CD (USA) (3R) (Track 07).bin` (`1oWale_jL2CDGyCBWvaIYDCo-kVY5Cgxd`) | UNKNOWN (lean own) / THIRD_PARTY | Music from the user's own SCUMM prototype is the natural source for a point-and-click nightmare. Shining Force CD is mid-90s game audio, the right era but third-party. |
| 13 | **~103** (`vol2_ch10_frank` 38, `vol2_drift_wood` 21, `vol2_end` / `vol2_finale` / `vol2_bf_end` 28, `vol2_graveyard` 16) | Vol 2's silent run, which has no NOFILE track of its own | name (new entry or cue sheets) | `Shadows_of_Small_Wood_2025-08-25T023917.wav` (`1AYGE23kd2ra9FgGsOb7yuTvofA2tovIF`, ~1.8 min) | ORIGINAL\* | Vol 2 is Small Wood: `vol2_ambient` is "Small Wood Variations", and drift wood's bg is `vol2_small_wood_scrapbook`. It is the user's own Small Wood piece. It could also later replace `vol2_ambient`'s synthesized temp with real audio. |
| 14 | **99** | `vol4_beach_wind` *Low Tide, Four A.M.*: "one image at low tide; wind across an open mic" | fill | `Salt_on_the_Line.mp3` (`1Fm89OjQbVIBNYofvN79Qqye6Jj3s0QE3`) or `Driftwood_in_the_Marine_Layer.mp4` (`14gUW4yvF4PgrLdzvMPDcCIdvqwIIB7kK`) → STRETCH | UNKNOWN (lean own) | Coastal titles. STRETCH removes the song shape and the vocals, leaving the tide. |
| 15 | **97** + 30 (`vol4_video_tests` bgm node) | `vol4_machine_hum` *The Machine*: "the office after hours; fans, the star key, static electric" | fill | Aphex `nova robotiks.mp3` (`0BxPO5nay-qAaeGZ6SVBjREY0NUE`) → CHOP; alt `Glitchwave_Portrait_Video_Generation [music].mp3` (`1T5xnz1uEj8fdoXEMxq_8cLQqnYMsslic`, ~15 s loop) | THIRD_PARTY / UNKNOWN | Mechanical, beat-sliced, static. |

**More candidates, lower in the queue:**
- **16.** `vol3_arcadeum_lobby` *Arcadeum · Lobby, Honolulu 1991* (75 nodes) ← the Shining Force CD track (era mismatch: a 1994 game in a 1991 lobby, so placeholder only). Its brief: "a boutique game shop's demo loop leaking through glass".
- **17.** `vol4_chiptune_loop` *Last Quarters* (63) ← scumm211 loops. Its brief: "the SCUMM addendum… a square-wave attract loop".
- **18.** `vol4_por_puesto_night` *Por Puesto* (42, `vol4_board`) ← Miguel Zenón *Música De Las Américas*.zip (`1MKH28oaCZhXuWRiXxc1cJsJb4JaECJ0W`). Its brief: "a Caracas jitney idling at night… a bolero leaking from the dash". The scene text itself reads "Caracas, 1978".
- **19.** `vol6_milestone_phc` *The Community (acknowledged)* (a ghost, played by its milestone system), or COMMUNITY PLANNED ← one of the 12 `Harmony_Creek_Anthem_Part_I` takes. The longest is `…T073357.wav` (`1NKhbdBRudDHfXW1twFp-1xJvpG80oErJ`, ~2.8 min). It is an anthem for Harmony Creek, Vol 6's planned community. ORIGINAL\*.
- **20.** `vol2_drift_wood` (21) ← Dandy Warhols `07 The Summer Of Hate .wav` (`1nFwO3Bg20zhtkUeA_OpWQlMICru3idSu`). The Drift Wood strip `dw_2000-10-02_bags` dresses Chloe in a "dandy warhols tee". THIRD_PARTY; pick this or #13 for that scene.
- **21.** `vol4_radio_static` *Between Stations* (128; "the dial never landing") ← Pelgrane *Music for The Yellow King*.7z (`1NUmLniDLih-7OZRtRGl2xRhzHh7rtwuG`) or Aphex `red alert.mp3` (`0BxPO5nay-qAaOEY5X29BeTMzTnM`), through DUB.
- **22.** `vol3_signal_ambient` *Non-Stop Flights* (60), plus the silent Vol 3 ch5 / ch6 runs (127 + 243 nodes, if named onto it) ← Aphex `early morning clissold.mp3` (`0BxPO5nay-qAaS2NRSXl5dU9mdFE`) or `mental telepathy.mp3` (`0BxPO5nay-qAaNnpaaFNoM0VORzQ`), through STRETCH.

**No good Drive fit for:**
- `vol3_radio_1945` (168): wants 1945 radio. Nothing period-correct is in the Drive; public-domain 1940s recordings would be the clean source.
- `vol3_ambient_home` (167): a fridge, clock and screen door. That is a FIELD RECORDER job, not music.
- `vol4_cc_ambient` (125).
- The Vol 1 silent chapters (~400 nodes): nothing for Vol 1 is in the Drive. Section 6 has cheaper wins.

The remaining King Gizzard / We Are Parasols / Aphex / Silicon Forest tracks are available as extra flagged sketch sources, but I won't place them without a listen.

## 4. Drive files already in the repo / catalog (do not double count)

| Drive file (id) | Catalog id | In the repo? |
|---|---|---|
| `title_theme.ogg` (`12cQsD_bbEMbYrXoW01WkpPXMu4GLbUnL`) + older copy (`1tNK3HTQ1kpw5pPwTCcIQ3qW4WZrU2DyO`) | `title_theme` | yes, `godot/assets/audio/bgm/title_theme.ogg` (git-tracked) |
| `vol5_ambient.ogg` (`1kwwMbPk_ji-qcvsit7g11rIlXwweB18K`) | `vol5_ambient` | yes |
| `vol5_cicadas_dusk.ogg` (`1Ijy_GnndlMzTNfms0pS5A-dQa1nBLq5V`) | `vol5_cicadas_dusk` | yes |
| `vol5_riverboat_drone.ogg` (`1vvraseho-m299EI4Irlf1OH3Z279Vl4t`) | `vol5_riverboat_drone` | yes |
| `vol5_warehouse_drone.ogg` (`1UNDuQi40fhEpI-EK3gkRpbb3wdfTGNjO`) | `vol5_warehouse_drone` | yes |
| `vol1_ambient.mp3` (`1yteYZQKIUPOQoS7rmHRStdFxaQ0fZMzh`, **8 KB stub**) | `vol1_ambient` (src `.wav`) | the repo has `vol1_ambient.mp3` plus an approved temp. The Drive copy is not a track. |
| `click.wav` (sfx) | — (SFX) | — |

Nothing else matches by name:
- No other Drive file matches a catalog id or title.
- None matches `temp_approvals.json` (9 approved temps).
- None matches the one imported third-party source already in the game: `vol7_cabin_woodstove` ← a Grails cover, flagged `third_party`, whose source file is not in the Drive.
- Near-misses that are *new* material, not duplicates:
  - `Harmony_Creek_Anthem` vs `vol6_ambient` "Harmony Creek Estates".
  - `Shadows_of_Small_Wood` vs `vol2_ambient` "Small Wood Variations".

## 5. Bringing chosen files in on the Steam Deck (existing tools only)

**Step 0: get the files out of Drive.**
- `godot/tools/music_drive.sh pull` only mirrors `My Drive/ModernMythology/godot/assets/audio/`. None of the candidates are in that folder: it holds only the 6 files in section 4.
- No repo tool pulls an arbitrary Drive folder. `comic_drive.py`, `meshy_pipeline.py` and `import_voice_dropins.sh` each read only their own folders.
- So the user downloads the chosen files from drive.google.com in the browser (right-click → Download) into `~/Downloads`.
- **Zips / 7z** need unpacking first.
- **The MP4 songs** need their audio taken out. `field_ingest.py fill --convert` hands the file to ffmpeg, which reads mp4 / m4a / mp3 directly.
- **The Shining Force `.bin`** is headerless CD audio. No repo tool reads it; it would need a manual ffmpeg conversion.

**Path A: the user's own music** (ORIGINAL\* once rights are confirmed, or anything confirmed as theirs). This is `field_ingest.py fill`, which writes real audio at the track's own path:

```bash
cd /home/deck/Downloads/modern-mythology && python3 godot/tools/field_ingest.py fill vol5_whispers_theme ~/Downloads/Arcana_of_Decay_2025-09-05T070722.wav --convert
```

- Without `--convert` it writes a 16-bit `.wav` (~10 MB/min) at `assets/audio/bgm/<id>.wav`.
- With `--convert` (needs ffmpeg) it writes the catalog's own `.ogg` / `.mp3`, which honours the "no 20 MB tracks" rule. It also accepts mp3 / m4a / mp4 input.
- This audio is **not flagged**. `music_release_check.py` never touches real audio at a catalog path, so use this path only for music the user owns.

**Path B: third-party, or anything not yet confirmed. Flag it.**
1. Open the AUDIO DIRECTOR (`godot/tools/audio_director.html`, from the tools home page).
2. Use **♫ COVER A SONG…**, or REMIX → **⇪ IMPORT AUDIO…**, with RIGHTS = *someone else's music*.
3. Pick the target track (catalog id) and a recipe (section 3's column), then ⤳ MAKE, audition, and APPROVE.

What that does:
- The import lands in `assets/audio/imports/`, which is git-ignored and `.gdignore`d.
- Every take carries `third_party`. APPROVE writes `<base>.temp.ogg` plus `.stems.json` with the flag.
- A release build never plays it, and `python3 godot/tools/music_release_check.py --strip` removes it before an export.
- This is the path already used once, for `vol7_cabin_woodstove`.

**Plain limitation:** there is no documented path that puts an *unaltered* third-party recording into the game with the flag.
- REMIX / COVER always transform the source.
  - The NOTES recipes (COVER / RESTYLE / UNDERSCORE / DREAM …) re-play a transcription with the project's own instruments.
  - The AUDIO recipes (CHOP / DUB / STRETCH / TAPE) keep the recording only as a processed layer under new drums and bass. STRETCH is the closest to "the record as a bed".
- The only as-is route, `field_ingest.py fill`, writes it as unflagged real audio that the release check will not catch. **Do not use `fill` for third-party files.**
- Playing third-party songs as-is with the flag needs a tool change, for example an "as-is / sample" recipe, or a `--third-party` option on `fill` that writes the flag into a manifest.

**Path C: making the SILENT scenes hear a track.** Filling a catalog id only helps chapters that the catalog already names (the "fill" rows). The "+name" rows need their scene ids added in `project/vn-music.jsx` → `tools/export_music_catalog.py`, or as `direction.json` cue sheets. That is a repo change for Claude once the user picks.

**Afterwards:**
- The AUDIO DIRECTOR writes `resources/music/temp_approvals.json`, which is tracked. Commit it with the user's work, and never stash it.
- The new audio files are git-ignored, so for now they live only on the Deck. See the flag in section 7 before using `music_drive.sh push`.

## 6. Cheaper wins already on disk (no Drive needed)

Several SILENT scenes have a name-matched track that already has audio in the repo, but that no chapter names. They need only the "+name" step:

| SILENT scene(s) | Track on disk |
|---|---|
| `vol1_title` | `vol1_title` (approved temp) |
| `vol1_ch2_painting` (+`_b`) | `vol1_painting` (`.wav`) |
| `vol1_ch2_pharmacy`, `vol1_ch2_pharmacy_mirror` | `vol1_pharmacy` (`.wav`) |
| `vol1_end` / `vol1_finale` | `vol1_milestone_choice` (`.wav`) |
| `vol2_graveyard` | `vol2_graveyard_solo` (approved temp) |
| `vol2_bf_end` | `vol2_briar_falls_night` (approved temp) |
| `vol2_end` / `vol2_finale` | `vol2_milestone_seagash` (`.wav`) |
| `vol3_the_choice` / `vol3_finale` | `vol3_milestone_choice` (`.wav`) |
| `vol4_standoff` | `vol4_standoff_strings` / `vol4_milestone_standoff` (`.wav`) |

These pairings are inferred from names. Confirm them against the scene text before naming.

## 7. Flags found along the way

- **`drive_write_audit.py` misses `music_drive.sh`'s Drive writes.**
  - Its shell pattern matches `rclone`, `"$RC"` or `$RC` before a verb. `music_drive.sh` calls `"$RCLONE" copy` (push, line 40), `"$RCLONE" mkdir` (setup, line 75) and `"$RCLONE" deletefile` (tidy, line 162).
  - Those are Drive writes outside `drive_guard.py` that the audit reports as **0 unguarded writes**.
  - Until that is looked at, I would not tell the user to run `music_drive.sh push`, `setup` or `tidy`. `pull` is a read.
- **`music_coverage_audit.py` NOFILE is stale for temp-backed tracks.** It reports `vol1_ambient`, `vol1_dream_drone` and `vol2_ambient` as missing, but they play through approved temps; it tests only the `src` path. 139 "problems" therefore overstates the gap slightly.
- **The project's Drive music mirror is thin.** Only 6 bgm files are in `ModernMythology/godot/assets/audio/bgm`; the 239 git-tracked bgm files and the temps exist only in the repo / on the Deck.

## 8. Draft 2 targets

- The user picks: which ORIGINAL\* takes (12 Harmony Creek, 2 Arcana, 1 Small Wood) are theirs to clear, and which UNKNOWN files (coastal songs, scumm211 loops, Delta Green mix, `I'd Like To Help You…`, `4.mp3`) are theirs.
- Audition the scumm211 loops and the coastal songs (vocals or not) before committing rows 3, 11, 12, 14 and 17.
- Decide whether third-party placeholders may play as-is. If yes, that needs a flagged as-is import (a tool change, section 5).
- Once picks land: the "+name" edits in `project/vn-music.jsx` / `direction.json` (rows 1 and 13, the section 6 wins, the Vol 4 zine family), then `music_direction.py validate` and the coverage audit.
- A second Drive sweep by folder walk (not search) if the user wants certainty that nothing was missed.

## 7 (follow-up). `My Drive/public domain and creative commons tunes`: files and licences

**What the folder holds.** It was created 2026-12-18 and holds **671 MP3s** in 93 subfolders.
- It has **no README, licence, credits or Internet Archive metadata file**, and the files carry no Drive description. Licence calls therefore come from collection names plus what is publicly known about each artist; "unverified" means check the release page before marking a file cleared.
- Despite its name, **about half of the folder (334 of 671 files) is commercial, all-rights-reserved music**: the Taproot box, Human League albums, a Radiohead bootleg, the Deftones demo, Peterpan, 80s Italo hits, a JoJo anime theme, DJ mixes and a game soundtrack. Those can only be flagged placeholders.
- The placements (30 catalog tracks) are in `pd_cc_placements.json` next to this file.

**No flagged as-is path, again.** CC0 files can go in as-is with `field_ingest.py fill`, and so can CC-BY / BY-SA ones once verified, with the credit kept. Everything flagged `license_check` or `third_party` has no tool path that keeps the recording unaltered *and* flags it: the AUDIO DIRECTOR transforms it, and `fill` doesn't flag (section 5).
- ND licences forbid derivatives, so a REMIX of an ND track is itself a derivative. NC forbids commercial use.
- No tool records an attribution string for a real fill. The credits need a home, for example the catalog's `composer` field via `project/vn-music.jsx`.

| Collection | Files | Licence (best call) | Flag | Evidence |
|---|---|---|---|---|
| `Wisp` | 158 | unknown (lean all-rights-reserved) | license_check | the IDM artist Wisp's discography (20 releases); no licence evidence, and the artist has label releases — 'SAW 2 Reworked' reworks Aphex Twin material |
| `Taproot-Besides-8CD-2018-FLAC` | 115 | all rights reserved | third_party | Taproot's 8-CD B-sides/demos set (commercial band) |
| `mp3` | 96 | all rights reserved (presumed) | third_party | a video-game soundtrack (cues for Central Ossex, Hollowers Guild, Nox's Bayou, Thorne — they match Yacht Club Games' Mina the Hollower); commercial |
| `ecaclv2` | 81 | unknown | license_check | 'Exquisite Corpse Audio Chain Letter' vol 2, a collaborative chain-letter collage archive; no licence file in the Drive |
| `The Human League` | 57 | all rights reserved | third_party | The Human League albums/rarities (commercial) |
| `auboutdufil-archives` | 45 | CC (variant unverified) | license_check | a mirror of the au bout du fil blog's Creative Commons picks; each track's CC variant (BY / BY-SA / BY-NC …) lives on its release page, not in the Drive |
| `Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)` | 28 | all rights reserved | third_party | a soundboard bootleg of Radiohead's 2006 Bonnaroo set — copyrighted songs; a bootleg is not a licence |
| `deftoneslikelinus1993` | 15 | all rights reserved | third_party | Deftones' 1993 'Like Linus' demo (commercial band) |
| `LeSangDesHommes` | 14 | unknown | license_check | archive item of a French band (Le Sang des Hommes); no licence evidence |
| `(top level)` | 13 | all rights reserved | third_party | 6 80s Italo-disco singles, the JoJo 'Pillar Men' theme, 4 Mike Dred DJ mixtapes, 2 deep-house DJ mixes |
| `Monplaisir-FreeToUse` | 13 | CC0 | none | Monplaisir publishes his catalogue as CC0 (public-domain dedication); the album is literally 'Free To Use'. Verify on the release page |
| `grave-house` | 12 | unknown | license_check | archive item (horror-synth titles); no licence evidence |
| `Nickolai-theInstallment` | 11 | unknown | license_check | netlabel-style archive item; no licence evidence in the Drive |
| `peterpan-bintang-di-surga` | 10 | all rights reserved | third_party | Peterpan's album Bintang di Surga (commercial) |
| `The Leon Suites` | 3 | unknown | license_check | three long suites; no artist or licence evidence |

**Every file** (path under the folder · licence · flag · file id). Rows marked `→ <catalog id>` are placed.

<details><summary>671 files</summary>

| path | MB | licence | flag | file id | placed |
|---|---|---|---|---|---|
| 01. Lee Marrow - Don't Stop The Music ( 1987 ).mp3 | 14.5 | all rights reserved | third_party | `1FmkzaaMKunyhk7LMlaFl-ZUOiHvzOU96` |  |
| 05. Radiorama - Vampires ( 1986 ).mp3 | 15.1 | all rights reserved | third_party | `1IoHsR6x4jfocjW1poG1pv29oklRiAN7I` |  |
| 08. Laserdance - Humanoid Invasion ( Original Mix 1986 ).mp3 | 17.4 | all rights reserved | third_party | `18N7VF3rXvC_IP5dBPfjwEWwG0jtfyfFj` |  |
| 10. C.C. Catch - Soul Survivor ( Long Version - Survivor Mix 1987 ).mp3 | 12.8 | all rights reserved | third_party | `1EM0EoB494m-4TjH_slm_oC2D3--2QYL9` |  |
| 11. Alphaville - Big In Japan ( 1984 ).mp3 | 11.5 | all rights reserved | third_party | `1N-IhhnsLjAIB93BCzOR1m-Abwm1cPImQ` | → vol3_coast_radio |
| 12. Baltimora - Tarzan Boy ( 1984 ).mp3 | 9.2 | all rights reserved | third_party | `1XZiIPYfoJjTJ2J7ABSeZmkYYgxKyDtfv` |  |
| Awaken Pillar Men Theme.mp3 | 4.8 | all rights reserved | third_party | `1aBT-v7-eIibvUCFUUKoO3tzKdJN2JXzV` |  |
| MC_Deep_House_A.mp3 | 111.4 | all rights reserved (presumed) | third_party | `1n4RJ1azmgy8sCjg9yiqmzOoYv6J0anbj` |  |
| MC_Deep_House_B.mp3 | 112.9 | all rights reserved (presumed) | third_party | `1XJwPC7sycBhp5nAauQgPI_rT3eCseagO` |  |
| MikeDredOriginalMixTapes_16.mp3 | 90.1 | all rights reserved (presumed) | third_party | `1q0mYvTTn1ZMNwjKishPjI7HGWcnYr9Sc` |  |
| MikeDredOriginalMixTapes_19.mp3 | 99.1 | all rights reserved (presumed) | third_party | `1xP9DBgnG2877FWDPeaRijr3p7-QCgdbA` |  |
| MikeDredOriginalMixTapes_21.mp3 | 93.7 | all rights reserved (presumed) | third_party | `1UYluwtccFAw6dFK0jvZggGd8RMXHNv1C` |  |
| MikeDredOriginalMixTapes_Pro02.mp3 | 92.1 | all rights reserved (presumed) | third_party | `1d14AqAes6Faxb97jmiz_8kWwuUF1w6DM` |  |
| LeSangDesHommes/01 - Intro Saxo-Lsdh N°1-L'Esnad Vaudou.mp3 | 20.0 | unknown | license_check | `1tNbDSL5_2KWxt8npHebFZmjFr8vUL4u7` |  |
| LeSangDesHommes/02 - Le Vampire Est Las-Lsdh N°2.mp3 | 10.8 | unknown | license_check | `1HIVIl0hpY7TzWwhOXy1dwBa-KlSHSmXp` |  |
| LeSangDesHommes/03 - Dorque.mp3 | 11.9 | unknown | license_check | `1WX8n0mowHzdK5x9ZOF--PIERL5XEeEzK` |  |
| LeSangDesHommes/04 - Sans Requin.mp3 | 6.7 | unknown | license_check | `1KqyqXREVjw00X2PwMrnrbx5Bk_5tEGNN` |  |
| LeSangDesHommes/05 - Lsdh N°3-Plus personne.mp3 | 10.8 | unknown | license_check | `1tB6oyoITXv_qDDbXZLynNfByRtYS11JI` |  |
| LeSangDesHommes/06 - L'Escargot-Lsdh N°4.mp3 | 11.7 | unknown | license_check | `1AL22LrBGl5PiJrzU-jkYYqwYFkz7Qk0d` |  |
| LeSangDesHommes/07 - Dans La Tête.mp3 | 7.7 | unknown | license_check | `1PjBPTmnOUiGR1PYSKapBOiMKwt5GrrOl` |  |
| LeSangDesHommes/08 - Landru.mp3 | 13.9 | unknown | license_check | `1yVH5pafnl_15TzDNDoLMR4SgD-c7DnoT` |  |
| LeSangDesHommes/09 - J'Attends.mp3 | 8.2 | unknown | license_check | `1ARwB7b3K7Ig7Zk_gV99PMqcO8T8WOelZ` |  |
| LeSangDesHommes/10 - Lsdh N°5-Arzew.mp3 | 8.1 | unknown | license_check | `18zwnEmhYjI0RcOu4LifsW2vwj3aeJ4D2` |  |
| LeSangDesHommes/11 - Madame Rêve.mp3 | 8.6 | unknown | license_check | `1o3O0zUucf_gQdz1j42MXxtcl_v1MrDhf` |  |
| LeSangDesHommes/12 - Il A Réussi.mp3 | 9.3 | unknown | license_check | `1rIbwynSQq35p7bdmoijbthjI_3murYnB` |  |
| LeSangDesHommes/13 - Hiroshima.mp3 | 11.8 | unknown | license_check | `1GAYrdmtfxkNRrr3ylIoxJI5SRjUcY4Qi` |  |
| LeSangDesHommes/14 - Lsdh N°6-Bouffer Les Mains-Le Sang Des Hommes.mp3 | 49.0 | unknown | license_check | `1k9R-gJKGshjA1R4NaMJetB-VgkXP0p6H` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 01 Free To Use 1.mp3 | 4.6 | CC0 | none | `1etMgGfUiRdptlmYR3bTsj4ZpoHpwnAcH` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 02 Free To Use 2.mp3 | 3.9 | CC0 | none | `1J4yCh4wexfLfl0wBB5ZcsrITTNX_WTea` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 03 Free To Use 3.mp3 | 4.6 | CC0 | none | `1hmQwt-avW_mH8g3DlN8Jz1KL7MO8Mvcy` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 04 Free To Use 4.mp3 | 1.9 | CC0 | none | `18fcREh4PfKGtELlR8q0ABPiVWXsOZD_-` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 05 Free To Use 5.mp3 | 2.0 | CC0 | none | `1w6qvhwMg3LHUl4bizJ7kOxUYaIDulrTh` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 06 Free To Use 6.mp3 | 2.3 | CC0 | none | `1SpGUhcwD7FbJe4CR8XMQ4JsVW1SPSamL` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 07 Free To Use 7.mp3 | 1.2 | CC0 | none | `1yzhRPz5QcDD6EJ-uwdNFNlz6wFhPcK7c` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 08 Free To Use 8.mp3 | 1.4 | CC0 | none | `1PHO4rvovtbs428YD7TIkU1QcX3FS59us` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 09 Free To Use 9.mp3 | 4.3 | CC0 | none | `1YIPCxeNK4E-QNkonsKyigrbJ165V8nFW` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 10 Free To Use 10.mp3 | 1.7 | CC0 | none | `1rrPQxYpDHwgdlGtIhcH0fWRh1Q54gajk` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 11 Free To Use 11.mp3 | 4.1 | CC0 | none | `1H5Hxr1UE2hLEiGfbijHDyRknd6ZkVQgl` | → vol4_machine_hum |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 12 Free To Use 12.mp3 | 3.1 | CC0 | none | `16Nbyr25WhQaK80V9Gh4cr9wQrH4-iK52` |  |
| Monplaisir-FreeToUse/Monplaisir - Free To Use - 13 Free To Use 13.mp3 | 5.0 | CC0 | none | `1MSzxJXvXva5o0P3OH7GdcwqdXof_2n70` | → vol4_xerox_hum |
| Nickolai-theInstallment/01WildRice.mp3 | 1.9 | unknown | license_check | `10_zFPf2KEgJVOFCdKPK35zmiq3VDUtdE` |  |
| Nickolai-theInstallment/02Apricot.mp3 | 1.4 | unknown | license_check | `1WbWXf9lX1TcWd3nGVMPX3hUVnmnPsjOr` |  |
| Nickolai-theInstallment/03Rutabegga.mp3 | 1.3 | unknown | license_check | `1ED7VPRt_EYF0PYBKLkl50p53sIKsXFtZ` |  |
| Nickolai-theInstallment/04Msg.mp3 | 2.8 | unknown | license_check | `13L9It2rYQywcBTA4u-TVTZ6ZuXtenuSv` |  |
| Nickolai-theInstallment/05Ricksha.mp3 | 2.0 | unknown | license_check | `1zoM06Yb6uaEGcULJd_-YHSqw6jwzB1Ua` |  |
| Nickolai-theInstallment/06Celery.mp3 | 3.7 | unknown | license_check | `1S1kjgsCh2gPTltxyI2IQZdOTOa5fyngG` |  |
| Nickolai-theInstallment/07Manhattans.mp3 | 2.2 | unknown | license_check | `1qCPFnzcUholHHIeaQUs1w9rJ1sA7jeQY` |  |
| Nickolai-theInstallment/08PorkChops.mp3 | 2.1 | unknown | license_check | `1GQcbG2U47JP5dQXeUO8n9cA9a1EHJMKq` |  |
| Nickolai-theInstallment/09KittyCat.mp3 | 1.3 | unknown | license_check | `1h1nlX8xRtAqJN2c5yzOjcaGs5soNwOQq` |  |
| Nickolai-theInstallment/10Lag-time.mp3 | 2.3 | unknown | license_check | `1pf1FiTBVDWD05AAfRaP6W71AVjeu_Lyh` |  |
| Nickolai-theInstallment/Turmeric.mp3 | 3.1 | unknown | license_check | `1S1c3grXJC67cOf48uZIBnA9ZVMJJfyAw` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/01 - There There.mp3 | 9.4 | all rights reserved | third_party | `12f-I5C5L-J5vFF19DAvoALKgfsqNk8tQ` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/02 - 2+2=5.mp3 | 5.8 | all rights reserved | third_party | `1irFhW4YqKYXjP-jit8cyLWXyg1zHsiy1` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/03 - 15 Step.mp3 | 7.4 | all rights reserved | third_party | `1AZIwoQ7A0zHg84s-577fnX0RKbTPLtt7` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/04 - Weird Fishes-Arpeggi.mp3 | 6.7 | all rights reserved | third_party | `1V8ycKEnQxzJmDCElitJWzo-6MQH0m5AC` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/05 - Exit Music (For A Film).mp3 | 6.6 | all rights reserved | third_party | `1LtXBtsr6YyYvjpl-iTZLl81Tn0dse4_0` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/06 - Kid A.mp3 | 5.4 | all rights reserved | third_party | `1lE-SIp-OCs_NjghbPKueuw6YrfoybHjN` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/07 - Dollars And Cents.mp3 | 8.1 | all rights reserved | third_party | `12VFC_LKcSjRjjTKLWVJNYgfmKGFF7zYx` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/08 - Videotape.mp3 | 7.3 | all rights reserved | third_party | `1DTCssgrBH3XoKrsGGHAZYpW_PC55ld-J` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/09 - No Surprises.mp3 | 6.3 | all rights reserved | third_party | `1oAvvXtCKONcMqxwyCGGcLJXYkrEhdpgN` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/10 - Paranoid Android.mp3 | 9.5 | all rights reserved | third_party | `1Pm25RRJcrZUTpkn0JolNYVJha5ft4eE-` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/11 - The Gloaming.mp3 | 5.6 | all rights reserved | third_party | `1tD7MdisZqt7ad1JVFh5O8ELxdh0kLw6E` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/12 - The National Anthem.mp3 | 6.9 | all rights reserved | third_party | `1kDtRWrxvgHtBXRv_DhKcoObsKNu-Ke2n` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/13 - Climbing Up The Walls.mp3 | 7.4 | all rights reserved | third_party | `1DpJx6dGnCwvYgnxiz_VXFbekPTi9q4j0` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/14 - Nude.mp3 | 7.1 | all rights reserved | third_party | `18rFusDsrLOqbSf2DnSOYL7mVYjgzNB84` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 01/15 - Street Spirit (Fade Out).mp3 | 6.5 | all rights reserved | third_party | `11jXLxnm4BvgLTetTIro89qwgbW49ZUza` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/02 - Myxomatosis.mp3 | 6.2 | all rights reserved | third_party | `1POL8L81B2pJhSdDRGExdChHDPT5XYeEW` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/03 - How To Disappear Completely.mp3 | 12.8 | all rights reserved | third_party | `1xDtg9sUxUWUg6Ay1Ao7zDN-rH4L8BMMr` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/04 - (Encore Break 1).mp3 | 1.2 | all rights reserved | third_party | `1Gk8Q6zk7v49ymvTqhRwzeYy3f3pNFaX9` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/05 - You And Whose Army.mp3 | 4.9 | all rights reserved | third_party | `1GjLwNK0V_4N9yX0fPQ1uHm7ko6N3tTim` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/06 - Pyramid Song.mp3 | 7.0 | all rights reserved | third_party | `1yjOzPsz_mTGiWEYMRBGcSqrhTnTyYdjR` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/08 - Fake Plastic Trees.mp3 | 7.6 | all rights reserved | third_party | `1XrfxTiLIbEZsja2ryoSP1DVThwFLVerg` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/09 - Bodysnatchers.mp3 | 7.7 | all rights reserved | third_party | `1yDHJVNHzVlfNjVG3kX_gQ9h8ZhLoR8ye` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/10 - Lucky.mp3 | 6.5 | all rights reserved | third_party | `1ZpCxGhg-svKMSKrWtV0wzCkqB8PVOamr` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/11 - Idioteque.mp3 | 7.4 | all rights reserved | third_party | `12Rd1NXd9iWLwmiAGCvP7_LQ41ODDMDbY` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/12 - Karma Police.mp3 | 7.7 | all rights reserved | third_party | `1z9pE6ahbCjor7Z0DEgLwe9lfscynxkiA` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/13 - (Encore Break 2).mp3 | 2.0 | all rights reserved | third_party | `1Rp5COVd3E6Rc1gR-7sZt5-igJFDhpBwe` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/14 - House Of Cards.mp3 | 8.5 | all rights reserved | third_party | `1C2PF_IB47P97cTxGQhC-dTFD99BAtok0` |  |
| Radiohead 2006-06-17 Bonnaroo Festival (Fixed SBD)/Disc 02/15 - Everything In It's Right Place.mp3 | 12.9 | all rights reserved | third_party | `1yWsfDOXE4NGg6rqaAqu2RbqsP0BekgY5` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/02 - Str8 Edge.mp3 | 5.0 | all rights reserved | third_party | `1p-RqdmXC5xi4SfITcvYsj6nSiP99C0xc` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/03 - Can't Not.mp3 | 3.9 | all rights reserved | third_party | `1a8AcDMhgzfnoJGIDqZtnphaUerj-Qid8` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/04 - Sick.mp3 | 3.4 | all rights reserved | third_party | `1H5mn64TalKXA3F8FrEW1CMjRXC-UWY33` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/05 - Lowlife (V1997).mp3 | 5.6 | all rights reserved | third_party | `1dCUo5qy-wbTkqhXQQsyJyJxagH5m2FOr` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/06 - Negative Rein4sment.mp3 | 6.3 | all rights reserved | third_party | `1cajumrf0UvzvlYKecqfU1nrwifCf4Ey1` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/07 - Clueless.mp3 | 4.1 | all rights reserved | third_party | `1ufBkyLQQPtkWE9_XxO4j5GifOdeHLofZ` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/08 - Sound Control.mp3 | 7.3 | all rights reserved | third_party | `1-PTUNclTorq0mW6gzrhs06kYqWSLvIYK` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/09 - 11 Months.mp3 | 5.2 | all rights reserved | third_party | `135MWanDvYf8Y_Z1JPWqGnHgkaZ4Jm7-z` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/10 - Scapegoat, Get Outta My Dreams.mp3 | 10.0 | all rights reserved | third_party | `1V96EeAdWKzXkxlXZHYpJkINMMhzU8Csp` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/11 - Lowlife (V1998).mp3 | 4.4 | all rights reserved | third_party | `13BW41OqLj9C-xz0z-T6fFK_KOw1krTRn` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/13 - Flatline.mp3 | 6.0 | all rights reserved | third_party | `1AvYnYMOwKgi1hUGBdfQCnOTl-QqrmPnS` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/14 - Fear To See.mp3 | 5.0 | all rights reserved | third_party | `1RexrMDWBcMuFTEWQrRyNZykHLM02lhSX` |  |
| Taproot-Besides-8CD-2018-FLAC/CD1-Independent/15 - Outro.mp3 | 1.2 | all rights reserved | third_party | `1kg7vPWlQxV5JWHI67y_HvyL3mYBKOtnB` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/02 - Thriftwhore.mp3 | 4.9 | all rights reserved | third_party | `1mjDf4lPftRz0UeB8Q7BPFXBizq7GJdZm` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/03 - 1 Nite Stand (Indep).mp3 | 4.9 | all rights reserved | third_party | `1NjxmUXOZ_68STqzkg4abwuUan1SlidrW` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/05 - Comeback (Indep).mp3 | 5.4 | all rights reserved | third_party | `11jpdsnxCqOeX2yIcK9hhvdi6XGTTDM70` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/06 - Mentobe (Indep).mp3 | 5.3 | all rights reserved | third_party | `1-EKv0UD2isu8npeiORgbzolD7a87kPD6` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/07 - Mirror's Reflection (Indep).mp3 | 4.4 | all rights reserved | third_party | `1gxFzKoDtJ_gdytFeskljd-0-HL5DxoFA` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/08 - Believed (Indep).mp3 | 6.6 | all rights reserved | third_party | `1kp5hytoYxwHVzm4E1EmqNP2TaZ_tP479` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/10 - Emotional Times (Demo).mp3 | 4.3 | all rights reserved | third_party | `1t44s3f_ubGaV0rHBRbj3XklJeDTDC-0p` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/11 - Impact (Demo).mp3 | 3.8 | all rights reserved | third_party | `1fVOU6hiSQlC0DdTAElrLNji0FHpmL7be` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/12 - Day By Day (Demo).mp3 | 4.6 | all rights reserved | third_party | `1gVCzSPUHUJwiUDYIhAWGxwBAdG3JrUpP` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/13 - Thriftwore (Demo).mp3 | 4.5 | all rights reserved | third_party | `1Smuvnxd4MWQRF1JRIXBjR3AIIslVxohy` |  |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/14 - Mirror's Reflection (Live 1998).mp3 | 3.8 | all rights reserved | third_party | `1w_qTVkG9G_wSgOGUGi0XAQuH4VYY42zu` | → vol5_prelude_low_bar |
| Taproot-Besides-8CD-2018-FLAC/CD2-Gift Era/15 - Again & Again (Live Studio).mp3 | 5.8 | all rights reserved | third_party | `1cjdLDe1o4aKNlwWcXCPJpDVegCusBSlj` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/03 - Can't Believe.mp3 | 5.1 | all rights reserved | third_party | `1IWbIOdQYXQjLNodNV4alchE3KMeMh2T9` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/04 - Indecisive.mp3 | 4.4 | all rights reserved | third_party | `1-qJQhZLIpgehCSCCfYDxNMXo80pw43IT` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/05 - Can You.mp3 | 4.3 | all rights reserved | third_party | `1K9FAONWDflVCD3fjAKB2wAF8TQRfAjrj` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/06 - Lie In My Sleep.mp3 | 4.3 | all rights reserved | third_party | `1NaS42dyA95Dd1tpjeJZV0rSbKFS0hQo-` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/07 - Head In The Clouds.mp3 | 3.7 | all rights reserved | third_party | `1jVN_alhD37HiCazw4b1M0zDhqn5EWstJ` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/08 - What Can I Say.mp3 | 5.6 | all rights reserved | third_party | `1ap1ODgoZuZG2TR1lKc0B3LZQh0ZWhbjB` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/09 - Effort.mp3 | 4.6 | all rights reserved | third_party | `1AeRHq1595Aw6-1bYHkEQSCnFCfqIqSMW` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/10 - Free (Demo).mp3 | 5.1 | all rights reserved | third_party | `1cm_qhcoNFy-pucmHvVRwLTQsajodCww7` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/11 - On My Own.mp3 | 5.1 | all rights reserved | third_party | `1zsl60oyFJHIFiMqjU7UtGFrv6nELYKPU` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/12 - Quitter.mp3 | 5.5 | all rights reserved | third_party | `1LIDDn_g3o1Ba6PILels4bRhPzWTkqKdi` |  |
| Taproot-Besides-8CD-2018-FLAC/CD3-Welcome Era Part I/13 - Boy.mp3 | 3.8 | all rights reserved | third_party | `1JIHhXvtIKVYSG4XewMXi7y3Q2KLXA18N` |  |
| Taproot-Besides-8CD-2018-FLAC/CD4-Welcome Era Part II/04 - Strive.mp3 | 5.7 | all rights reserved | third_party | `10TAi8ZbSwZ2VxjPf2XwclmvcjKQXkOjq` |  |
| Taproot-Besides-8CD-2018-FLAC/CD4-Welcome Era Part II/05 - Get Me.mp3 | 5.1 | all rights reserved | third_party | `1DIUALwgqcsolSA_cmLhydIeQhgiwVoT_` |  |
| Taproot-Besides-8CD-2018-FLAC/CD4-Welcome Era Part II/07 - Like (Demo).mp3 | 5.4 | all rights reserved | third_party | `1KzWr1bd-q7kwrk2wj-w4rPXUnoUkEsDU` |  |
| Taproot-Besides-8CD-2018-FLAC/CD4-Welcome Era Part II/08 - Sumtimes (Demo).mp3 | 5.3 | all rights reserved | third_party | `1XegRXdSmF8HS_DSIEnuh6iH7GJg59FDY` |  |
| Taproot-Besides-8CD-2018-FLAC/CD4-Welcome Era Part II/09 - Art (Demo).mp3 | 4.3 | all rights reserved | third_party | `1EmFW4Ud-Apluwm3iKzVyxt04euhyOeo3` |  |
| Taproot-Besides-8CD-2018-FLAC/CD4-Welcome Era Part II/10 - Transparent (Demo).mp3 | 5.3 | all rights reserved | third_party | `1J5onjiUJtAmE53WVjIiifLwGDuxbo1kX` |  |
| Taproot-Besides-8CD-2018-FLAC/CD4-Welcome Era Part II/11 - Dreams (Live Studio).mp3 | 5.5 | all rights reserved | third_party | `1UFNly8AG1_QEg-w2HmQBbYNvuZAhwj4g` |  |
| Taproot-Besides-8CD-2018-FLAC/CD4-Welcome Era Part II/12 - Poem (Live Studio).mp3 | 4.7 | all rights reserved | third_party | `17s3RrR1LvN69FMHMegkiM8TExhY2avJJ` |  |
| Taproot-Besides-8CD-2018-FLAC/CD4-Welcome Era Part II/13 - Again & Again, Myself (Live Studio).mp3 | 10.1 | all rights reserved | third_party | `12l7oTuVduzzEZN7ATqEsFVMhWha4Nr5e` |  |
| Taproot-Besides-8CD-2018-FLAC/CD4-Welcome Era Part II/14 - Dreams, Poem (Live Studio).mp3 | 9.0 | all rights reserved | third_party | `1x_kGssNIy6rX1CA6Ztb73NaCBm3yWi8J` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/04 - Blue-Sky Research (Full Song).mp3 | 4.5 | all rights reserved | third_party | `1-6BO7uSLVFMdQ9y4XDxskWUqIeScXRkJ` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/07 - Crying Tree.mp3 | 4.1 | all rights reserved | third_party | `1c9m-WCW4zVFkXLAsQOJjPigw9QWmnKaO` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/08 - Untitled 1 BSR.mp3 | 4.8 | all rights reserved | third_party | `12cEKUMX14TNr_VpfXE7XPD6cJpKL1jpt` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/09 - Nothing's What It Seems.mp3 | 4.4 | all rights reserved | third_party | `1v5eeDEhbE8ZOqIVGX1Y7S_CgcywUdqeR` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/10 - Bass Intro.mp3 | 4.5 | all rights reserved | third_party | `1S_7n7gm1mIqf7-4II3ycHvfgfSr1nAS_` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/11 - April Suits (Demo).mp3 | 4.5 | all rights reserved | third_party | `1o_YmyyksdoB4OyvN5Ce6oxkOdMXwtlmm` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/12 - Violent Seas (Early Demo).mp3 | 6.2 | all rights reserved | third_party | `1GKhesOhdTz78bp6n4CJMnSk7kc_QkG1k` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/13 - I Will Not Fall For You (Demo).mp3 | 4.5 | all rights reserved | third_party | `1xVuxCRKPF_vRZ7py_8yXd3t2Q8rNvIGw` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/14 - Nightmare (Demo).mp3 | 4.9 | all rights reserved | third_party | `1fg4LNOEJe2cnA9BdO5I2jy_a5uP3WbMp` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/15 - Forever Endeavor (Demo).mp3 | 5.5 | all rights reserved | third_party | `1zuBBLjaxNik1U8cP6cky1e2b0zSOKPFB` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/16 - Untitled 2 BSR.mp3 | 3.8 | all rights reserved | third_party | `1B44eYMGhmYk0s5bR8wUX6_QjxW5mWXY5` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/17 - Untitled 3 BSR.mp3 | 4.4 | all rights reserved | third_party | `10HT572_YAMcJmRtPE-hljyo4n1elGPyC` |  |
| Taproot-Besides-8CD-2018-FLAC/CD5-Blue-Sky Research Part I/18 - Birthday (Live Acoustic).mp3 | 6.0 | all rights reserved | third_party | `11_3MrM0BYGHHUbQKXfKFcgYVQV9YCc8Z` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/01 - Who's To Say.mp3 | 4.3 | all rights reserved | third_party | `1rLY-IICABhDVIXsCz6vkANzH8WRtfX8y` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/02 - So Eager (Rough Mix Entended Bridge).mp3 | 6.0 | all rights reserved | third_party | `1I4-2-oazCdaXHHhZyPYgX_rpR-4oD7KW` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/03 - Push And Pull.mp3 | 5.1 | all rights reserved | third_party | `1W1laIxKIAF7aSiE_pRMt9CdYmJJ_-w_Z` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/04 - Sock Party.mp3 | 3.9 | all rights reserved | third_party | `19740_ux90h_lHUJIrLn7MCx_iuuUIZBB` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/05 - Inside You.mp3 | 3.9 | all rights reserved | third_party | `1mWYKVW4-VJF1tZXIRlHor6mFRafYSLFJ` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/06 - Be.mp3 | 5.9 | all rights reserved | third_party | `1a5vmg4DTgLI_7-8zHkzNEk7DsTjphWEW` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/07 - State Of Affairs.mp3 | 4.4 | all rights reserved | third_party | `1ouOcXJRgkIZmY91Ef2PoCJd6Fk-US75V` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/08 - Thank You.mp3 | 5.4 | all rights reserved | third_party | `1adRUIzeA69g6urBNQyw5mEgBQGRnpVk4` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/09 - Untitled 4 BSR.mp3 | 4.3 | all rights reserved | third_party | `1S4hAL1gqvN9aXq12KepIgjZGFAUGveek` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/10 - Promise (Demo).mp3 | 4.9 | all rights reserved | third_party | `1NgjR6YYz7mydHxWHBnGnAQx0pjIe6f3w` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/11 - Calling (Reverse Drums Demo).mp3 | 5.0 | all rights reserved | third_party | `12F3CmpOsckk0foCgwIzhJXKd2BlHSPP4` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/12 - Violent Seas (Demo).mp3 | 4.7 | all rights reserved | third_party | `1kOn4JwdkqbWeuRwnQPQC7bAyN5pPVmSE` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/13 - She (Demo).mp3 | 4.6 | all rights reserved | third_party | `1ahaJH2R6VfbC4p9Oyt7VvZMHvMWknkQ6` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/14 - Lost In The Woods (Demo).mp3 | 4.5 | all rights reserved | third_party | `1V_sMmE08rJjEGD_TwCvxSJwFLJz-4nen` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/15 - Untitled 5 BSR.mp3 | 3.6 | all rights reserved | third_party | `10uvUecjqLI36e8fPebvItAERxrc7tN1g` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/16 - Untitled 6 BSR.mp3 | 4.4 | all rights reserved | third_party | `1ETBsAfcbL2LHA4CTEHabMTkxGFiUqwRg` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/17 - Untitled 7 BSR.mp3 | 5.3 | all rights reserved | third_party | `1bpB1PAQf7YZ2lvtHEWfczP2run0241wI` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/18 - Untitled 8 BSR.mp3 | 5.2 | all rights reserved | third_party | `1Ft2zf3sAlUS1mg-HuEPB9lXR455Thne9` |  |
| Taproot-Besides-8CD-2018-FLAC/CD6-Blue-Sky Research Era Part II/19 - Shenanigans.mp3 | 2.4 | all rights reserved | third_party | `1s7qS5XM1IOGKsUvQc7UdivnWgds1noI5` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/02 - Made A Choice.mp3 | 5.1 | all rights reserved | third_party | `1OYWTsNfkFG1Cc1_Ocyofg-mu-qG8-eFi` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/03 - No One.mp3 | 6.6 | all rights reserved | third_party | `1p0_cDLY4YSoPl8sHJJuBlBSLr65yNxaZ` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/04 - Sick Of The Suffering.mp3 | 5.5 | all rights reserved | third_party | `1Gc326c1eEC-uV1vYNNXJtykxqfftUYcj` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/05 - These Eyes.mp3 | 3.7 | all rights reserved | third_party | `1r_Rs_XXDa6RXBke45z4IN1KfzAvxAePI` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/06 - Children Close Your Eyes.mp3 | 4.0 | all rights reserved | third_party | `1waeucnytpi7l2lgMGh5JMpVSzOKukBEP` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/07 - All Along.mp3 | 4.6 | all rights reserved | third_party | `1Je1GhJ6fuhA2B4JWSApeWAT7o5aDvTIj` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/08 - It's Natural (Stephen Only Version).mp3 | 5.0 | all rights reserved | third_party | `1FVfMBctVq3guWbSlsgAXM38re9C5s_3C` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/09 - As One (Demo V1).mp3 | 5.3 | all rights reserved | third_party | `1xpvkLs-Q84LEtD_anmDU3PP2QCm1XhaL` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/10 - As One (Demo V2).mp3 | 6.7 | all rights reserved | third_party | `1ldeianOJAEsbyj1mev4O_9-qA8C1doST` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/11 - As One (Demo V3).mp3 | 5.1 | all rights reserved | third_party | `1FvOBpgrTC7uLVvDHBWvNKFzKisfaO6If` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/12 - Hand That Holds True (Partial Demo).mp3 | 1.8 | all rights reserved | third_party | `1JV4oKcIQ3_DPbanoUMtBBYKbx2LlFuKE` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/13 - It's Natural (Early Demo).mp3 | 5.5 | all rights reserved | third_party | `1_o0bYuWvfVYbCXI2EAKAvHm34Z4_7Kks` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/14 - It's Natural (Later Demo).mp3 | 5.2 | all rights reserved | third_party | `1ltQJuD7GylruLGrstOY8wIDuwW7pUtxq` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/15 - These Walls V2.mp3 | 4.4 | all rights reserved | third_party | `1C7YQ1Tu6bA2iAUk2W1HL0D-0wTKbDioR` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/16 - These Walls (Demo).mp3 | 4.5 | all rights reserved | third_party | `1SWnbRbGJJiUn5iPcgtciq0wo8KJ3qa5x` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/17 - Untitled 1 OLRH.mp3 | 5.3 | all rights reserved | third_party | `1M-jjIfmkbzXGjQnz6X2t0k1Jf-Xn9kR5` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/18 - Untitled 2 OLRH.mp3 | 5.2 | all rights reserved | third_party | `1vDbEqizb-1LiS-q6c9XT4Km75JV0gHS_` |  |
| Taproot-Besides-8CD-2018-FLAC/CD7-Our Long Road Home Era Part I/19 - Untitled 3 OLRH.mp3 | 5.6 | all rights reserved | third_party | `1if_I51nrpSttCmGgph670CaheqJvkb9H` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/02 - Episode 1.mp3 | 4.4 | all rights reserved | third_party | `1OWFYihOmxeXHmD0Plv77W81AxGlio5r8` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/03 - Episode 2.mp3 | 5.6 | all rights reserved | third_party | `1nsGO7EvuuE6nzv52Py-S_D56IFxX4GT3` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/04 - Episode 3.mp3 | 5.2 | all rights reserved | third_party | `183tMmlmpYkyV39jQrU4WWZJGqXchr5Mx` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/05 - Episode 4.mp3 | 6.0 | all rights reserved | third_party | `16mW_JY9hArBtZE3WnXV0tbYHrA19BYvE` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/06 - Goodnight Goodbye.mp3 | 4.0 | all rights reserved | third_party | `1-PJck0LLcmo6CogRHTlBshpisdRDt5To` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/07 - Wherever I Stand (Early Demo).mp3 | 4.5 | all rights reserved | third_party | `1zrKsI2ZZ44IHL7K135swa65BCt1A5Sj4` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/08 - Wherever I Stand (Later Demo).mp3 | 5.0 | all rights reserved | third_party | `1FSBWINO2q_U2UdB-wecKYh_19JNbDjAs` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/09 - You're Not Home Tonight (Early Demo).mp3 | 4.4 | all rights reserved | third_party | `1pa_k4e4a3wTjj857m7OJcvGH8JA3yBed` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/10 - You're Not Home Tonight (Later Demo).mp3 | 4.4 | all rights reserved | third_party | `1BiiozWJnGPuSmNtqABwAUGUFbWRuweC2` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/11 - Wake Up (Demo).mp3 | 5.4 | all rights reserved | third_party | `12TVHZHSCAzP_UuLSI7DWs6eQJT5st5GX` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/12 - Be The 1 (Early Demo).mp3 | 4.9 | all rights reserved | third_party | `1OduW_srYyW6M0NHvcXq1wZdlDZ01yfHp` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/13 - Be The 1 (Later Demo).mp3 | 4.7 | all rights reserved | third_party | `1O99kAvta196J0f3H6rY96K18Cn7jIJAr` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/14 - Footprints (Early Demo).mp3 | 4.9 | all rights reserved | third_party | `15GrbZUjn9xeLH-x-xOlRgXuPXgUl8nxt` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/15 - Blessings (Footprints Demo).mp3 | 4.9 | all rights reserved | third_party | `1dmWG5fSUV-dU3TwXjzdQA3qxyYzANL9S` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/16 - Untitled 4 OLRH.mp3 | 2.5 | all rights reserved | third_party | `1zVwUNG4Gr7trP61NiJqaC7eOSCyVYJkF` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/17 - Untitled 5 OLRH.mp3 | 6.5 | all rights reserved | third_party | `1Wiks5erBKhBjkIjSwcmH-QlKR9dwI7Jk` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/18 - Untitled 6 OLRH.mp3 | 4.1 | all rights reserved | third_party | `1kJO1qPHNNKRlvDn6I33nN0J8bErlJEcN` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/19 - You're Not Home Tonight (Acoustic).mp3 | 4.5 | all rights reserved | third_party | `1VHhfoJHnwUYU4hT8vuJkRpbBABowYYdD` |  |
| Taproot-Besides-8CD-2018-FLAC/CD8-Our Long Road Home Era Part II/21 - Growing Pains.mp3 | 1.4 | all rights reserved | third_party | `1ygU3Tq0qSnkgagI4BRJc13EmjL49Zf8f` |  |
| The Human League/Love And Dancing/Do Or Die.mp3 | 11.1 | all rights reserved | third_party | `15rRMmNgEaXuSdWjEnMAckqKP7ZK2n4lG` |  |
| The Human League/Love And Dancing/Don't You Want Me.mp3 | 17.3 | all rights reserved | third_party | `1aq5xwR0LUng2j124NhHUBxawN4pyfboz` |  |
| The Human League/Love And Dancing/Hard Times.mp3 | 13.8 | all rights reserved | third_party | `1nRtqQKHPj5j6Nu3RjBSpPS0zNHT9jzdf` |  |
| The Human League/Love And Dancing/Love Action (I Believe In Love).mp3 | 12.5 | all rights reserved | third_party | `1gXAg3GOBms85-86cKgAXbRekjfOR9jDA` |  |
| The Human League/Love And Dancing/Open Your Heart.mp3 | 6.9 | all rights reserved | third_party | `1f64z0-g9BqLMqOtf7I897-DKRVgaZCO8` |  |
| The Human League/Love And Dancing/Seconds.mp3 | 5.9 | all rights reserved | third_party | `119iyf2j9pify6iRnWO_9Xljr3vMwEIB5` |  |
| The Human League/Love And Dancing/The Sound Of The Crowd.mp3 | 6.6 | all rights reserved | third_party | `1TDFiVwYvOPx_cc913GUxeDDYZpQ-HUcZ` |  |
| The Human League/Love And Dancing/Things That Dreams Are Made Of.mp3 | 12.4 | all rights reserved | third_party | `1PLO8si8bBU9E7Le2tr8KHFrol-RWJdm6` |  |
| The Human League/Original Remixes & Rarities/(Keep Feeling) Fascination (Improvisation).mp3 | 14.8 | all rights reserved | third_party | `1gLJPhIpwz9dFVWjXtWW7_ON_xFPGlvhh` |  |
| The Human League/Original Remixes & Rarities/Being Boiled (Album Version).mp3 | 10.3 | all rights reserved | third_party | `1w2fcBWB9gtJR-fB0vduqi7EdgwXjsom4` |  |
| The Human League/Original Remixes & Rarities/Don't You Want Me (Special Extended Dance Mix).mp3 | 18.0 | all rights reserved | third_party | `1bJbT-V7EBCHMFy8FDToNKKSXkUKW3mpM` |  |
| The Human League/Original Remixes & Rarities/Hard Times (Love Action B-Side)(A. Wright; John Callis; Philip Oakley).mp3 | 11.8 | all rights reserved | third_party | `1s_nJvfqYwjH5obP93-X2q7XzXWx1zgt3` |  |
| The Human League/Original Remixes & Rarities/Heart Like A Wheel (Extended Mix).mp3 | 16.4 | all rights reserved | third_party | `1vuDHuFtDmarmm0RIOrCH_WfexhkCtvQn` |  |
| The Human League/Original Remixes & Rarities/Human (Extended Version).mp3 | 12.2 | all rights reserved | third_party | `1Ujf6e7_Os0mW7jJtuLL9yuy0rspahqGT` |  |
| The Human League/Original Remixes & Rarities/Life On Your Own (Extended).mp3 | 13.9 | all rights reserved | third_party | `1_i-YyRZgAT6CCmoSvAZfeV59XFLG6Lh1` |  |
| The Human League/Original Remixes & Rarities/Mirror Man (Extended Version).mp3 | 10.5 | all rights reserved | third_party | `19VN1m_Yjj0MDFNIoH-Q2zA6ocAeTyn2F` |  |
| The Human League/Original Remixes & Rarities/Non-Stop (Open Your Heart B-Side).mp3 | 10.4 | all rights reserved | third_party | `1VNJGOem7YcJQnfTKHHLcwZzbuEDDKsA-` |  |
| The Human League/Original Remixes & Rarities/The Lebanon (12'' Extended).mp3 | 14.2 | all rights reserved | third_party | `1Hu1AZYAViSqGF3qZ1bbIoQaJQnQUTGkQ` |  |
| The Human League/Original Remixes & Rarities/The Sound Of The Crowd (12'' Version)(Complete).mp3 | 15.7 | all rights reserved | third_party | `1yFEfQG2X32EAeLvManqxSznejEyyui0l` |  |
| The Human League/Original Remixes & Rarities/Together In Electric Dreams (Extended Giorgio Moroder Philip Oakley).mp3 | 15.4 | all rights reserved | third_party | `14X9IB-UNlLXNekRGF-RY68rDbwdg2frM` |  |
| The Human League/Original Remixes & Rarities/Total Panic (Fascination B-Side).mp3 | 8.4 | all rights reserved | third_party | `1m5hjmwINuGV6E57KXHa_BBYAhsURlHwo` |  |
| The Human League/Original Remixes & Rarities/You Remind Me Of Gold (Mirror Man B-Side).mp3 | 8.8 | all rights reserved | third_party | `1mDT8K_I4Woadv-U1ftC6dHb2tX1EybJO` |  |
| The Human League/Reproduction/Almost Medieval.mp3 | 11.2 | all rights reserved | third_party | `1NvGCsKXSswsTsdOakxHsqZrKS_X_xVcb` |  |
| The Human League/Reproduction/Austerity - Girl One [medley].mp3 | 16.1 | all rights reserved | third_party | `1H958NilH04BpajhFDuzTK_GWnHCaJoXW` |  |
| The Human League/Reproduction/Being Boiled [Fast Version].mp3 | 9.3 | all rights reserved | third_party | `1-0qh0By95q7Luot0kQDREuPsYnb023X2` |  |
| The Human League/Reproduction/Blind Youth.mp3 | 8.1 | all rights reserved | third_party | `1LZmrPMiQisocN3tLQhv7HYYzeDqJfCmJ` |  |
| The Human League/Reproduction/Circus Of Death [fast Version].mp3 | 11.3 | all rights reserved | third_party | `1btWyE4WzsVKo4W0hgS2klqrBuRE8t3z9` |  |
| The Human League/Reproduction/Circus Of Death.mp3 | 9.4 | all rights reserved | third_party | `1CHyBroWI2WU6MJe7YO5Al9G5GKINKPoF` |  |
| The Human League/Reproduction/Empire State Human.mp3 | 7.8 | all rights reserved | third_party | `1HTHHJod4RM8Notqp4Q8YKagkJd1Gyyb3` |  |
| The Human League/Reproduction/Flexi Disc.mp3 | 10.1 | all rights reserved | third_party | `1zjg6uqu9ZAk7VjTUa3JMV2XibRLsTh5t` |  |
| The Human League/Reproduction/Introducing.mp3 | 7.9 | all rights reserved | third_party | `1xxNNHZQRlMrbYzTIdgv0YbWNvx54oan8` |  |
| The Human League/Reproduction/Morale ... You've Lost That Loving Feeling.mp3 | 23.0 | all rights reserved | third_party | `1cAMkgiiVrtCcEIO3ZmURsq9JcmZpa9ux` |  |
| The Human League/Reproduction/The Dignity Of Labour [part 1].mp3 | 10.6 | all rights reserved | third_party | `1DM4Xu8KgcDxdp_0jZrn1Udpw9aGEgiTZ` |  |
| The Human League/Reproduction/The Dignity Of Labour [part 2].mp3 | 7.0 | all rights reserved | third_party | `1QZCu1KFs83kaA8JK-VRHxvjWkgZqhUuk` |  |
| The Human League/Reproduction/The Dignity Of Labour [part 3].mp3 | 9.6 | all rights reserved | third_party | `1Yf3deqvrJg3qcRSdAycSCM-RutT_cjD-` |  |
| The Human League/Reproduction/The Dignity Of Labour [part 4].mp3 | 9.4 | all rights reserved | third_party | `1PGkJyhtPPv63JX14K8DNeVfreYpNvo_9` |  |
| The Human League/Reproduction/The Path Of Least Resistance.mp3 | 8.5 | all rights reserved | third_party | `1tXfQvd5AfgEScw5_pUHsCyLsnrrrzl93` |  |
| The Human League/Reproduction/The World Before Last.mp3 | 9.7 | all rights reserved | third_party | `1O0JVzuxDOGqZzthgbV8tMARduJSWvpp6` |  |
| The Human League/Reproduction/Zero As A Limit.mp3 | 10.0 | all rights reserved | third_party | `1o8LI5nBMekVLOTUn9g_NfvQ6TBZQ6zZs` |  |
| The Human League/Travelogue/Being Boiled.mp3 | 10.6 | all rights reserved | third_party | `1Sl9UMGNI8V09E8fXy6zIwHNBm9SKFgTR` |  |
| The Human League/Travelogue/Boys And Girls.mp3 | 7.9 | all rights reserved | third_party | `1xi90LALCvdISFNKVoEl8iTvStXDKBbTD` |  |
| The Human League/Travelogue/Crow And A Baby.mp3 | 9.0 | all rights reserved | third_party | `1soXeY5mbxiLjmkH2UroXaxlIs2ZuSysB` |  |
| The Human League/Travelogue/Cruel.mp3 | 11.3 | all rights reserved | third_party | `1pyEZ5BSF1yWdbmXobap6CQgXakoy-dLx` |  |
| The Human League/Travelogue/Dancevision.mp3 | 5.8 | all rights reserved | third_party | `1CtRyIu9FDM1lXwJjWhzUh1do9LrUkLQs` |  |
| The Human League/Travelogue/Dreams Of Leaving.mp3 | 14.2 | all rights reserved | third_party | `134j6e-uF4QOJIJO9r_qhdMn5kDZN567y` |  |
| The Human League/Travelogue/Gordon's Gin.mp3 | 7.3 | all rights reserved | third_party | `1jDnZr3VUJhi_Cphqe5VdmAngFI_gbTwC` |  |
| The Human League/Travelogue/I Don't Depend On You.mp3 | 11.1 | all rights reserved | third_party | `1ku6TMrYjX1b6GH016sn2-_h-NZS3ypcc` |  |
| The Human League/Travelogue/Life Kills.mp3 | 7.6 | all rights reserved | third_party | `1uAf7hFRTtQ71q8d8DICcQHRjYYP7WyMM` |  |
| The Human League/Travelogue/Marianne (Alternate Version  The 12inch Collection).mp3 | 8.3 | all rights reserved | third_party | `1fFpR1huGo_6A8KdkQm6A6LKC4ms_gwC6` |  |
| The Human League/Travelogue/Marianne.mp3 | 8.0 | all rights reserved | third_party | `1rKt-izek_cyK-a2u01z4sFo6LYk3NvWo` |  |
| The Human League/Travelogue/Only After Dark.mp3 | 9.3 | all rights reserved | third_party | `1Nnc2VbRXd3OzuRKM77EFcydPtKx-TODq` |  |
| The Human League/Travelogue/Rock 'n' Roll  Night Clubbing.mp3 | 15.4 | all rights reserved | third_party | `1ETpls7Tnx55x035GIytNaL8kwwqcZnaH` |  |
| The Human League/Travelogue/The Black Hit Of Space.mp3 | 10.1 | all rights reserved | third_party | `1R_XM-sSHWOZY_4sNeQgzQNwe8CVqqxc9` |  |
| The Human League/Travelogue/Tom Baker.mp3 | 9.8 | all rights reserved | third_party | `102iV-3KskbhwOHv9FFNVrwh7-2wtVXnD` |  |
| The Human League/Travelogue/Touchables.mp3 | 8.2 | all rights reserved | third_party | `10CIw3HQFUpeP9VfVhzg04nHgrGnX7OPm` |  |
| The Human League/Travelogue/Toyota City.mp3 | 8.2 | all rights reserved | third_party | `1N8lvNrOoXjEKcOUGQE9pNGOb-gdgm9V0` |  |
| The Human League/Travelogue/Wxjl Tonight.mp3 | 11.5 | all rights reserved | third_party | `11yPCP3kcEGmQ8Ggbbzaub06W2xK_VK1N` |  |
| The Leon Suites/01. Suite 1- I Am With Name.mp3 | 35.9 | unknown | license_check | `1ukMBOl_TX5E26gm9jwhnFtX4g2yfvDw8` |  |
| The Leon Suites/02. Suite 2- Leon Takes Us Outside.mp3 | 35.2 | unknown | license_check | `1Zv7qeQaKiimNgn2ueWORerGk794jUMnS` |  |
| The Leon Suites/03. Suite 3- The Enemy Is Fragile.mp3 | 45.9 | unknown | license_check | `1qoR_N9HZ_zTpRaIiuuDY2pbT25eDrwsQ` |  |
| Wisp/A Thousand Tomorrows/11 Years Old.mp3 | 1.7 | unknown (lean all-rights-reserved) | license_check | `1HtiJwfG-KG_rf9nyZRpVAH6T9EqI1cgg` |  |
| Wisp/A Thousand Tomorrows/Courtyard Statues.mp3 | 3.1 | unknown (lean all-rights-reserved) | license_check | `1j3n4UPjltX1b0PpJADDyVV8FLWIf1Dzw` |  |
| Wisp/A Thousand Tomorrows/Harvesting Sunlight.mp3 | 1.4 | unknown (lean all-rights-reserved) | license_check | `19fyrGlF0JtmK29XXkYTPLNyn0jlYQMCX` |  |
| Wisp/A Thousand Tomorrows/Making Progress In The Icicle.mp3 | 4.1 | unknown (lean all-rights-reserved) | license_check | `1FO1EiX3xtZBTSVwIsrDlmh3Wkmk0EpBd` |  |
| Wisp/A Thousand Tomorrows/The Old Mountain Pass.mp3 | 4.6 | unknown (lean all-rights-reserved) | license_check | `1Q_y-iqh_jqN6MMUw_96owFiXkXwM1hNQ` |  |
| Wisp/A Thousand Tomorrows/Tin Splinters.mp3 | 5.9 | unknown (lean all-rights-reserved) | license_check | `1Lq4U1w6XwM7Tzk1BZ9eBnnIkzNw-nb4k` |  |
| Wisp/A Thousand Tomorrows/Twiddle Thy Thumbs (Baroque Ed.mp3 | 5.8 | unknown (lean all-rights-reserved) | license_check | `11srLyuZ2Ik6rYM_uyfubG0IpmI8zX7qi` |  |
| Wisp/A Thousand Tomorrows/Whisper.mp3 | 4.7 | unknown (lean all-rights-reserved) | license_check | `13TFFX7_iU6iiJUqTRtIM8sekw5IW0Ff4` |  |
| Wisp/About Things That Never Were/Aboard My Submarine.mp3 | 2.7 | unknown (lean all-rights-reserved) | license_check | `1QMmfZCw8WF2TlcONQXrXRpD_TkZ0asCj` |  |
| Wisp/About Things That Never Were/Arc Of Lens.mp3 | 6.3 | unknown (lean all-rights-reserved) | license_check | `1dOEKvfJcJH9lZq8oWeWk-c1f32npBK5t` |  |
| Wisp/About Things That Never Were/Around Corners.mp3 | 1.6 | unknown (lean all-rights-reserved) | license_check | `1RjcNy3RCE8U07CNRY1hPjVwkg8zF56dJ` |  |
| Wisp/About Things That Never Were/Bon P'ont V.2 (D.digit Mix).mp3 | 4.8 | unknown (lean all-rights-reserved) | license_check | `1blu_JCIOXrVxPBRcUNwbDv71ZeqTDyJR` |  |
| Wisp/About Things That Never Were/Brown Books.mp3 | 6.2 | unknown (lean all-rights-reserved) | license_check | `1ujcRO__BDJhj-jKzBGFUYF3CSH_kBFUe` |  |
| Wisp/About Things That Never Were/Chasing Ghosts.mp3 | 4.6 | unknown (lean all-rights-reserved) | license_check | `1xcWtw8VDx8oGP7OZnOHyhTupHA8pWfXu` |  |
| Wisp/About Things That Never Were/Gentle Slopes.mp3 | 4.1 | unknown (lean all-rights-reserved) | license_check | `1C_5n6_Y_txrSsKSL2yyX_IvTHSMnkZqm` |  |
| Wisp/About Things That Never Were/He Was A Happy Man.mp3 | 2.3 | unknown (lean all-rights-reserved) | license_check | `1mbGiMl8DJLkKCU_RR7KBPz6w9jZLU09X` |  |
| Wisp/About Things That Never Were/My Regards, Dear Jonah.mp3 | 3.4 | unknown (lean all-rights-reserved) | license_check | `1fjVdGLUlcquIWpdgIKKWBP_82KP7vsA7` |  |
| Wisp/About Things That Never Were/Rolling Into The Station..mp3 | 2.2 | unknown (lean all-rights-reserved) | license_check | `1zH9Gdh0awYGBXjFegB42ltTVK5wn2MyZ` |  |
| Wisp/About Things That Never Were/Sad Story.mp3 | 5.2 | unknown (lean all-rights-reserved) | license_check | `17X3wqj7z1ST7N1hOTJgoxh1_cDZ7C_w-` |  |
| Wisp/About Things That Never Were/Slopes.mp3 | 5.6 | unknown (lean all-rights-reserved) | license_check | `1HMhkpwqS8J_6erz7lTcjZZPi2nK2rmjf` |  |
| Wisp/About Things That Never Were/The Sincere.mp3 | 5.1 | unknown (lean all-rights-reserved) | license_check | `17PR1bu_RZyuMsDfIagnBwcLdSX3WJbp9` |  |
| Wisp/About Things That Never Were/This Will End In Tears.mp3 | 4.5 | unknown (lean all-rights-reserved) | license_check | `1RCYWyl_zpJjG2lXqIC5jb_5KYg_oNmsn` |  |
| Wisp/About Things That Never Were/To Fiddlers Green.mp3 | 4.7 | unknown (lean all-rights-reserved) | license_check | `1mp2Kp6Xjkrppwwrmdmw21HqbyYjILnU8` |  |
| Wisp/About Things That Never Were/Travellers Friend.mp3 | 3.3 | unknown (lean all-rights-reserved) | license_check | `1NdOZJMff86M-M4vv0LdC-QGRiUJlf4Li` |  |
| Wisp/About Things That Never Were/Tundra Screams.mp3 | 5.7 | unknown (lean all-rights-reserved) | license_check | `1hpHXjz6G1NCysr2L6jiFvxrSXoJPL2DP` |  |
| Wisp/About Things That Never Were/We Pretend.mp3 | 2.3 | unknown (lean all-rights-reserved) | license_check | `1cj43UAPV8v6gzmxajSmBN5l1DSuQRxuz` |  |
| Wisp/About Things That Never Were/Yggdrasil.mp3 | 5.3 | unknown (lean all-rights-reserved) | license_check | `1dBdid5iQsWNKRDYFxwsOYvvi6dYaELaI` |  |
| Wisp/About Things That Never Were/Ywasafet.mp3 | 2.2 | unknown (lean all-rights-reserved) | license_check | `1zJJdfxQKRScQFmRe3NdmSrs8FGsTAflx` |  |
| Wisp/About Things That Never Were/Zoe.mp3 | 3.5 | unknown (lean all-rights-reserved) | license_check | `1_nWhKNouf_Zt0xZCsXi9QjWaalOfqwz5` |  |
| Wisp/Building Dragons/Among The Pines.mp3 | 9.8 | unknown (lean all-rights-reserved) | license_check | `127W4lBVaqsezaMgzIjJqkkyjE-mIPocy` |  |
| Wisp/Building Dragons/Esquire!.mp3 | 8.1 | unknown (lean all-rights-reserved) | license_check | `1qHgEEu-c_bUzn-rDpBMYmMDsWzC6BYlu` |  |
| Wisp/Building Dragons/Hall Of Kings.mp3 | 7.2 | unknown (lean all-rights-reserved) | license_check | `1GZVxLrw6lbXg0iIqpJjlJkrFTckccmQy` |  |
| Wisp/Building Dragons/Roads Up Over.mp3 | 7.2 | unknown (lean all-rights-reserved) | license_check | `1NWI8WUnwbTS8ZUJj4jPsBgWRphB0hhwf` |  |
| Wisp/Building Dragons/Stoorworm.mp3 | 9.6 | unknown (lean all-rights-reserved) | license_check | `1jJq7sErRX1tjm5BX45aflXrau9ufpdVA` |  |
| Wisp/Building Dragons/The Bard.mp3 | 8.7 | unknown (lean all-rights-reserved) | license_check | `1NFcrNVP9PuY4dWPONqxx4v_5lO9PRdOQ` |  |
| Wisp/From Us To You/Balsam & Cedar.mp3 | 12.5 | unknown (lean all-rights-reserved) | license_check | `1xuLe55DcAzGhlXc1pOldMwjcYf0Wy_Jj` |  |
| Wisp/From Us To You/God Rest Ye Merry, Gentlemen.mp3 | 16.2 | unknown (lean all-rights-reserved) | license_check | `15W1pnw6Rmq15pA30Z-2tbNXpC2wY7TDW` |  |
| Wisp/From Us To You/Where It Falls.mp3 | 9.4 | unknown (lean all-rights-reserved) | license_check | `1idsyXWesZ9Yyhp-H9C52nUW_UoSdFyio` |  |
| Wisp/Frozen Days/Holiday Behind Ice.mp3 | 8.1 | unknown (lean all-rights-reserved) | license_check | `1LrtX7QYI2ip6rfWWh06SXi_SjScHdfpy` |  |
| Wisp/Frozen Days/Light Through Ice.mp3 | 1.7 | unknown (lean all-rights-reserved) | license_check | `1q0JvXz4WFTEGMEFzf7kDxxRrAQFk6Qff` |  |
| Wisp/Frozen Days/No Salt On The Streets.mp3 | 6.4 | unknown (lean all-rights-reserved) | license_check | `18CIlrKk82z-HfJLDzloQIkJvIgM788LO` |  |
| Wisp/Frozen Days/Reminder.mp3 | 7.0 | unknown (lean all-rights-reserved) | license_check | `1hYSgB-PcD9Hc2KltdaS5QK4FJPEJpNHc` |  |
| Wisp/Frozen Days/White Out.mp3 | 6.4 | unknown (lean all-rights-reserved) | license_check | `1sXgSxkF3Z7WzENcV2dkpyEWzRMhzPaBz` |  |
| Wisp/Fungusflap EP/Flabby Smuts.mp3 | 7.6 | unknown (lean all-rights-reserved) | license_check | `1HKoaUxKLeUjNUAMvZNpwvMJp8y-B0jed` |  |
| Wisp/Fungusflap EP/Lavender Spore.mp3 | 8.3 | unknown (lean all-rights-reserved) | license_check | `1b3cHDqZ7Ti8Fc0GdTOKdN-OUCgyYqb0q` |  |
| Wisp/Fungusflap EP/Peg Leg.mp3 | 7.8 | unknown (lean all-rights-reserved) | license_check | `1IYpy1BPMsvUNkZxYLNiL66yH-DzdgG4p` |  |
| Wisp/Fungusflap EP/Serpent In The Maze.mp3 | 4.8 | unknown (lean all-rights-reserved) | license_check | `1MK41GL1_sjsBku9DQmAoy7rAuZgbhgad` |  |
| Wisp/Fungusflap EP/Stubby Nubs.mp3 | 6.1 | unknown (lean all-rights-reserved) | license_check | `10wfro9e_WEDt8s5qQyQF3i8FE-w-L6O5` |  |
| Wisp/Growth EP/Death.mp3 | 13.1 | unknown (lean all-rights-reserved) | license_check | `1MSzKh0LAKhb9KVGaZvguWT-vUtAnu14J` |  |
| Wisp/Growth EP/Dormancy.mp3 | 3.1 | unknown (lean all-rights-reserved) | license_check | `1DSafAAbJQ2FbePpJ-3X5TAiasLC6aU2D` |  |
| Wisp/Growth EP/Flower.mp3 | 11.4 | unknown (lean all-rights-reserved) | license_check | `1_QKtKLyOWu8HgkU4eYGK7ngyMyRv3vbz` |  |
| Wisp/Growth EP/Growth I.mp3 | 10.6 | unknown (lean all-rights-reserved) | license_check | `1zOa18DAe3b4SFe14cnGDy8elCFXKWibS` |  |
| Wisp/Growth EP/Growth II.mp3 | 14.3 | unknown (lean all-rights-reserved) | license_check | `1vVyMqCkR4GZp4VIX5maKq2un_OcjLO1i` |  |
| Wisp/Growth EP/Seed.mp3 | 9.7 | unknown (lean all-rights-reserved) | license_check | `1s0PyW0f9GBZ9yiegflEOTNkqQJQTzJMH` |  |
| Wisp/Honor Beats/Beadumægen.mp3 | 13.2 | unknown (lean all-rights-reserved) | license_check | `1PbhqPNqkm5ykIIIp7EGDsl-VqP6p5rbR` |  |
| Wisp/Honor Beats/Clipian.mp3 | 18.2 | unknown (lean all-rights-reserved) | license_check | `1kPhKhomZjPl_HEgvKSgT9Q7EVx3qqVL8` |  |
| Wisp/Honor Beats/Drycræft.mp3 | 5.6 | unknown (lean all-rights-reserved) | license_check | `1I_vx0y9NhFuK9CNz5BTAW5mcNVyhw-s5` |  |
| Wisp/Honor Beats/Ealdgewyrht.mp3 | 9.7 | unknown (lean all-rights-reserved) | license_check | `1fKp-usDPSCU5YcFteJb72rrjd6l78u4p` |  |
| Wisp/Honor Beats/Foldbold (The Siege).mp3 | 10.8 | unknown (lean all-rights-reserved) | license_check | `1cjgidjOy33ahhHsoQ4togqUva33UouoD` |  |
| Wisp/Honor Beats/Hnipian.mp3 | 12.8 | unknown (lean all-rights-reserved) | license_check | `1p1YgO2uR0m9c6w6W4FSxL0NI1G166msu` |  |
| Wisp/Honor Beats/Lyftgeswenced.mp3 | 13.9 | unknown (lean all-rights-reserved) | license_check | `1xzjhYbF2IA0dcpJhkKoM7NNpGGiTVdXB` |  |
| Wisp/Honor Beats/Sceadugenga.mp3 | 23.5 | unknown (lean all-rights-reserved) | license_check | `1Hh0FPKZ15PlRXWlwGEW7W4_qWPkpKXWV` |  |
| Wisp/Humpelndenbeats/Brad York.mp3 | 4.4 | unknown (lean all-rights-reserved) | license_check | `1Yc4hnSpJ2AnAwDXZ7uB_vtLkVk8ytAwK` |  |
| Wisp/Humpelndenbeats/Bus Rides With People.mp3 | 3.6 | unknown (lean all-rights-reserved) | license_check | `1F1pN2Gb7znU_FqzvaOGEBrs4tCfNsnim` |  |
| Wisp/Humpelndenbeats/Deco Stop.mp3 | 3.2 | unknown (lean all-rights-reserved) | license_check | `13FX6wUU20uAIjhzKHmoT66SPEXJJS4gJ` |  |
| Wisp/Humpelndenbeats/Elf Magic!.mp3 | 3.6 | unknown (lean all-rights-reserved) | license_check | `1Z0IX7JrHXd_0h78kOETP5gYqMdbunzA9` |  |
| Wisp/Humpelndenbeats/Gummiklischeeherstellung.mp3 | 3.2 | unknown (lean all-rights-reserved) | license_check | `15sGpEtL3jkvo_l6P6Vx9lOim3tsSy6L9` |  |
| Wisp/Humpelndenbeats/Im A Cube In A Cube.mp3 | 3.9 | unknown (lean all-rights-reserved) | license_check | `1nlGVlryth6R5ZrSMMxRRXFWjBgufcBM5` |  |
| Wisp/Humpelndenbeats/In Round.mp3 | 5.4 | unknown (lean all-rights-reserved) | license_check | `1vEngM7zquzHUvi4hbM99pLen011UcTyR` |  |
| Wisp/Humpelndenbeats/Squares.mp3 | 3.0 | unknown (lean all-rights-reserved) | license_check | `1ydDyvaVSHmk5ION2-w6ADChchZRcs3nI` |  |
| Wisp/Humpelndenbeats/The Knep (Myself).mp3 | 4.7 | unknown (lean all-rights-reserved) | license_check | `1XZSrQqHJjgm03cq69WNm_zOViYmfgUmp` |  |
| Wisp/In A Blue Face/A Letter In The Mail.mp3 | 6.6 | unknown (lean all-rights-reserved) | license_check | `1Z9Sa1pIDWQBDXAeY-kupbrCeQB0RSVjz` |  |
| Wisp/In A Blue Face/Bon Pont.mp3 | 4.4 | unknown (lean all-rights-reserved) | license_check | `1lUHFKv6s7cSR--IR7HuDrK0B2gwjFQI8` |  |
| Wisp/In A Blue Face/Daffodil.mp3 | 8.8 | unknown (lean all-rights-reserved) | license_check | `1XyprRWECzs_ti4k8kTub_XSf4aNnk5Dh` |  |
| Wisp/In A Blue Face/Laff.mp3 | 4.5 | unknown (lean all-rights-reserved) | license_check | `1CD_5xD--iWbXaHyMwQaLH_kOOrMtXxQI` |  |
| Wisp/In A Blue Face/Library Grey.mp3 | 7.1 | unknown (lean all-rights-reserved) | license_check | `1ulMtjUf7D39pacLxnE5M8jbogVmYULx7` |  |
| Wisp/In A Blue Face/Many Fields.mp3 | 4.9 | unknown (lean all-rights-reserved) | license_check | `1ZNRKyNjMSH4KuZv2XW0fv_zkaKaTMoh_` |  |
| Wisp/In A Blue Face/Me.mp3 | 3.5 | unknown (lean all-rights-reserved) | license_check | `1QqTvY-BpgbxGDYRuDzZaAOHA5tqfqyQh` |  |
| Wisp/In A Blue Face/On The Rails.mp3 | 7.8 | unknown (lean all-rights-reserved) | license_check | `1wnHm4EUc0aJcY1b0R4BahIUOFzOE-9XV` |  |
| Wisp/In A Blue Face/Shep Shaep Sheep.mp3 | 6.6 | unknown (lean all-rights-reserved) | license_check | `1vfwlqRt--QVP3nXpmpkuT0JrmRJjad_S` |  |
| Wisp/In A Blue Face/Turqouis Tinged Pennies.mp3 | 5.9 | unknown (lean all-rights-reserved) | license_check | `1_BT6rpRC_RO3Lxz-XsMNTQdx7fjxw7E3` |  |
| Wisp/Katabatic/Hexenringe.mp3 | 12.5 | unknown (lean all-rights-reserved) | license_check | `1pSGoEXK5lISFiXsHFJOtOwin5SoQQbg3` |  |
| Wisp/Katabatic/Katabatic.mp3 | 6.2 | unknown (lean all-rights-reserved) | license_check | `1NLsXGhIZNP1Mt1MJxOoocgtwUQt4RhZj` |  |
| Wisp/Katabatic/Summoner's Hollow.mp3 | 13.0 | unknown (lean all-rights-reserved) | license_check | `1fhPwrjUGTsXK4ckj8TczGjnSOhx24N1P` |  |
| Wisp/Let Me See Your Shapes/By Land Or By Sea.mp3 | 14.2 | unknown (lean all-rights-reserved) | license_check | `1yJPnLWs9RoReYW6fDBKo4aNRCaDpfJzT` |  |
| Wisp/Let Me See Your Shapes/Circle.mp3 | 16.5 | unknown (lean all-rights-reserved) | license_check | `1sOfZW50Y1cbToP31cVtuTC0txdGkHKEZ` |  |
| Wisp/Let Me See Your Shapes/My Flammies.mp3 | 11.3 | unknown (lean all-rights-reserved) | license_check | `1lv3ky5TgtRwcYCuuSNsYZpXAbPT-_6dW` |  |
| Wisp/Let Me See Your Shapes/Plod Along.mp3 | 9.6 | unknown (lean all-rights-reserved) | license_check | `1Ykvrep8JWFltSrT-WbKtxF0r2RbqvL9g` |  |
| Wisp/Let Me See Your Shapes/Underhill.mp3 | 16.4 | unknown (lean all-rights-reserved) | license_check | `1hwiunlWqLVnx9Mqc1ZaKxhRcy_LPH18G` |  |
| Wisp/Let Me See Your Shapes/Upward Mobility.mp3 | 17.3 | unknown (lean all-rights-reserved) | license_check | `1UN1D00X48tFavewvKBVbRpm6yAybTH4A` |  |
| Wisp/Let Me See Your Shapes/White Shapes (Early).mp3 | 13.3 | unknown (lean all-rights-reserved) | license_check | `1x5yZLrnDCTVXexNcquMXJf8CyQkKWE55` |  |
| Wisp/Let Me See Your Shapes/White Shapes (Late).mp3 | 9.6 | unknown (lean all-rights-reserved) | license_check | `164PAF5LZCRwRbi95j5pybVCdn1ajqakl` |  |
| Wisp/Lost In A Walk EP/Calypso Fun.mp3 | 8.4 | unknown (lean all-rights-reserved) | license_check | `1gwmcsl6nzGfM_R4cLGMtw_gg8573KGHs` |  |
| Wisp/Lost In A Walk EP/Cocklebee.mp3 | 9.7 | unknown (lean all-rights-reserved) | license_check | `1TXZ5Pfufh-8sV0C5oWeA6Xwz1-q-Hf86` |  |
| Wisp/Lost In A Walk EP/Even If You Go.mp3 | 15.0 | unknown (lean all-rights-reserved) | license_check | `11kuSnmK6wUpViiTDuUrOgT7Qad1Lw8Nb` |  |
| Wisp/Lost In A Walk EP/Gate Circle.mp3 | 8.9 | unknown (lean all-rights-reserved) | license_check | `17hYIHRd3tO7C5w4uBsO9a49grIee5dYO` |  |
| Wisp/Lost In A Walk EP/Me Teslove.mp3 | 8.9 | unknown (lean all-rights-reserved) | license_check | `1frquqdC8zo3tgBMS6FAAX6S6-UuRcHiR` |  |
| Wisp/Lost In A Walk EP/Memory Ridge.mp3 | 12.1 | unknown (lean all-rights-reserved) | license_check | `17oamOWHXXpAsJ6HmZ7XGHN5HhKF12I1x` |  |
| Wisp/Lost In A Walk EP/Northeast Acid Report.mp3 | 6.9 | unknown (lean all-rights-reserved) | license_check | `1RzKlCTslBbYoV4MZrR5Jq8v2BeW5ruUo` |  |
| Wisp/NRTHNDR/1stop.mp3 | 5.1 | unknown (lean all-rights-reserved) | license_check | `1KQdLzj4gUnjiDUgPhJ5-VWKHbg1DSkYc` |  |
| Wisp/NRTHNDR/All His Might.mp3 | 16.5 | unknown (lean all-rights-reserved) | license_check | `1eJ1rfL4O17xD-gU1fofAh8hlZPZylojX` |  |
| Wisp/NRTHNDR/Closing Brydges.mp3 | 16.4 | unknown (lean all-rights-reserved) | license_check | `1s3478gCzqs8HwGTnADvUW2Gcf_5gC3uN` |  |
| Wisp/NRTHNDR/Congratulations.mp3 | 10.3 | unknown (lean all-rights-reserved) | license_check | `18tvoRVNttikEbJBXJivME7NV7KXUkpyG` |  |
| Wisp/NRTHNDR/Dead Streets.mp3 | 14.5 | unknown (lean all-rights-reserved) | license_check | `13n-rgaVsIYWtoJBIsvfgGJXT7oqEpJXP` |  |
| Wisp/NRTHNDR/Loophole.mp3 | 11.5 | unknown (lean all-rights-reserved) | license_check | `1N2NUdNfo8fFx5nLP50Rde7k4IHkviFQU` |  |
| Wisp/NRTHNDR/Negions Fail.mp3 | 14.5 | unknown (lean all-rights-reserved) | license_check | `1qCnWmY34OIDwtfwHA54fVoywdgPPtoo5` |  |
| Wisp/NRTHNDR/North.mp3 | 8.8 | unknown (lean all-rights-reserved) | license_check | `1Mi78TaAwKIdlw7Om3z1KoNPqrcrOMFro` |  |
| Wisp/NRTHNDR/See In Rainbows.mp3 | 11.5 | unknown (lean all-rights-reserved) | license_check | `1cTnHl35Z0DIxn8kMf6UEzUgsO5v2vCCh` |  |
| Wisp/NRTHNDR/Steam City.mp3 | 12.6 | unknown (lean all-rights-reserved) | license_check | `1mPGF_a8wcHiQbQEWg8thxpDf4jugL0Ux` |  |
| Wisp/NRTHNDR/Untethered.mp3 | 14.5 | unknown (lean all-rights-reserved) | license_check | `1Zp9kAQBWiIo4bFlI5YLCwMUuy_hhJGxH` |  |
| Wisp/NRTHNDR/Witches Winds.mp3 | 4.8 | unknown (lean all-rights-reserved) | license_check | `1DK2-Ebxd3Gaez6TuIhavjVk4yH3IYJjy` |  |
| Wisp/Pleeper EP/Flax Flew Far.mp3 | 6.3 | unknown (lean all-rights-reserved) | license_check | `1_2xng4tuqTDt-UrbqjItxL2qf7FsCGfc` |  |
| Wisp/Pleeper EP/Glowing Fungus.mp3 | 7.3 | unknown (lean all-rights-reserved) | license_check | `153aziPJCnAbNTxS9kdclBipgj4zRwUss` |  |
| Wisp/Pleeper EP/Lentil Soup.mp3 | 7.7 | unknown (lean all-rights-reserved) | license_check | `1Q-Tn5oQpII212iSjSqBHolkiuFYLh8DI` |  |
| Wisp/Pleeper EP/Pleeper.mp3 | 8.7 | unknown (lean all-rights-reserved) | license_check | `14hrXmQ0fG7hcsY06RFxIFOx5VJmqiyeZ` |  |
| Wisp/Pleeper EP/The Sea,and I..mp3 | 6.3 | unknown (lean all-rights-reserved) | license_check | `1TK9uPerwoC8ZMaHf7XikO9WHwK7AKr69` |  |
| Wisp/Pleeper EP/The Secret Lake.mp3 | 8.7 | unknown (lean all-rights-reserved) | license_check | `1HH5J6y9kt2Pr0A0ppJOD6WABKl9AZlT2` | → vol3_backyard_night |
| Wisp/Quest For Excalibur/Harpies15hp.mp3 | 2.9 | unknown (lean all-rights-reserved) | license_check | `1FK5E5tRLVZa6lBfH1LzXnsaarr6m06WY` |  |
| Wisp/Quest For Excalibur/Lvl Up.mp3 | 5.7 | unknown (lean all-rights-reserved) | license_check | `1F2aKcIGah5S5Z5UORCaXJM3zHIrTlV2V` |  |
| Wisp/Quest For Excalibur/My Heart Belongs To An Npc.mp3 | 3.4 | unknown (lean all-rights-reserved) | license_check | `1AlM6qknpu4NTvGNsI24iyfAMeuGYJFZk` |  |
| Wisp/Quest For Excalibur/Pause All Night.mp3 | 3.6 | unknown (lean all-rights-reserved) | license_check | `1HMLDuF1sU41NOvbQkFKL-RfKkI6uuSOV` | → vol2_scumm_adlib |
| Wisp/SAW 2 Reworked/Cliffs (1043 Mix).mp3 | 8.3 | unknown (lean all-rights-reserved) | license_check | `1ciEcz9qMjfbDs95QjmQmuWa0Snu_9KLZ` |  |
| Wisp/SAW 2 Reworked/Lichen (1136 Mix).mp3 | 5.0 | unknown (lean all-rights-reserved) | license_check | `1G2DMNXV1jslku-8YZUPO2yBSO9BBzGAf` |  |
| Wisp/SAW 2 Reworked/Rhubarb (1159 Mix).mp3 | 6.7 | unknown (lean all-rights-reserved) | license_check | `173cWYsT0PuDyijWVpKZLv9ssyXtFBY2M` |  |
| Wisp/SAW 2 Reworked/Z Twig (6040 Mix).mp3 | 7.4 | unknown (lean all-rights-reserved) | license_check | `1ToiS60TiCWhbISrTraGCF1RwcT9mkZYS` |  |
| Wisp/The Shimmering Hour/Cultus Klatawa.mp3 | 15.7 | unknown (lean all-rights-reserved) | license_check | `1jK0Ew072ILKKd2gz_jyO71P1nJPHFrXa` |  |
| Wisp/The Shimmering Hour/Flat Rock.mp3 | 9.1 | unknown (lean all-rights-reserved) | license_check | `1iuJj-OHvLdGmo-mAxSuebLZgX5bRM81V` |  |
| Wisp/The Shimmering Hour/Hexenringe.mp3 | 15.6 | unknown (lean all-rights-reserved) | license_check | `1DLU2shNvDRSqgHQtW6ie0O0FSYZgLs1T` |  |
| Wisp/The Shimmering Hour/Hidebehind.mp3 | 12.1 | unknown (lean all-rights-reserved) | license_check | `1RpL4HE3nRME6eg4TBRVOgV5b73Fzteov` |  |
| Wisp/The Shimmering Hour/Katabatic.mp3 | 8.2 | unknown (lean all-rights-reserved) | license_check | `1qOyx9jnfJCSWjuVpr5Qr1eMzaIC16rjC` |  |
| Wisp/The Shimmering Hour/Keeper Of The Hills.mp3 | 14.4 | unknown (lean all-rights-reserved) | license_check | `18EPDnKB4n7aNr2uNV1cVoZorRLELKfZt` |  |
| Wisp/The Shimmering Hour/Picatrix.mp3 | 13.3 | unknown (lean all-rights-reserved) | license_check | `1iZJcPJHTN2immhGRPyWfznPm9Im3PZ9D` |  |
| Wisp/The Shimmering Hour/Seaway Trial.mp3 | 13.5 | unknown (lean all-rights-reserved) | license_check | `1OCzbHZ62zKWzbMTsWtB3iAX18oPLQ2O7` |  |
| Wisp/The Shimmering Hour/Summoner's Hollow.mp3 | 16.9 | unknown (lean all-rights-reserved) | license_check | `1PDCFjOQBuvnjC79hiqNEasqgwQCty0v8` |  |
| Wisp/The Shimmering Hour/Teddy Oggie.mp3 | 8.0 | unknown (lean all-rights-reserved) | license_check | `13y9V_L2A0XBa0KfLRPh_Kv6QphdjInM_` |  |
| Wisp/The Shimmering Hour/The Fire Above.mp3 | 15.8 | unknown (lean all-rights-reserved) | license_check | `1pkLyuFIvNQw1I7cxmbSNlvnbCcKAS2XG` |  |
| Wisp/The Shimmering Hour/The Shaper.mp3 | 8.1 | unknown (lean all-rights-reserved) | license_check | `1L-K6YFZOEmJixm2fUz8D_vd0IpA4_4GC` |  |
| Wisp/The Shimmering Hour/Winter Of Flight.mp3 | 11.7 | unknown (lean all-rights-reserved) | license_check | `1BDwewsCT_zHBkp9LX2TTgBmk7rVcCUDj` |  |
| Wisp/The Shimmering Hour/World Rim Walker.mp3 | 11.9 | unknown (lean all-rights-reserved) | license_check | `1IBY9WmRiPl3BytK5gKwhjvboLrAjxiCj` |  |
| Wisp/We Miss You/Bottoms Up, Charlie Longfeet.mp3 | 9.6 | unknown (lean all-rights-reserved) | license_check | `1tXvdCQw8NXRmKH_40BF3ywoanCtdVGKs` |  |
| Wisp/We Miss You/Fading On Tape.mp3 | 11.1 | unknown (lean all-rights-reserved) | license_check | `19OkZlyq0DdOT5slgfyKiShKHdoDkPwej` | → vol3_projector_hum |
| Wisp/We Miss You/Four Thistles.mp3 | 13.7 | unknown (lean all-rights-reserved) | license_check | `1urnLogs2U52QkhtNH2FTd_VijBsMMIIZ` |  |
| Wisp/We Miss You/Happy Sneakers.mp3 | 12.5 | unknown (lean all-rights-reserved) | license_check | `1XE69TGR1pXWiaFfinIn4TgoJ7MZC02tC` |  |
| Wisp/We Miss You/In The Offing.mp3 | 11.9 | unknown (lean all-rights-reserved) | license_check | `1ICdfvRerL1VnMiZSEF2qOZNVbkxkwCJ2` |  |
| Wisp/We Miss You/Lords & Ladies.mp3 | 12.2 | unknown (lean all-rights-reserved) | license_check | `1kgWGGMlw2PoEQNgr5N4LFlKziFgMUM5E` |  |
| Wisp/We Miss You/Morning Myth.mp3 | 13.2 | unknown (lean all-rights-reserved) | license_check | `1KJg-ZkWWY_pdM94xRsRFCsvP2bJEDIss` |  |
| Wisp/We Miss You/Moss On Stone.mp3 | 14.1 | unknown (lean all-rights-reserved) | license_check | `1CZUqjOBG3iDvZFzvYso2pWPtvqcnWGLT` |  |
| Wisp/We Miss You/Myriad.mp3 | 12.5 | unknown (lean all-rights-reserved) | license_check | `1tYk9_ZMn72BJBzwv1CoGMgsiLOFLawXC` |  |
| Wisp/We Miss You/Pogonip.mp3 | 13.1 | unknown (lean all-rights-reserved) | license_check | `1ydFrmp06vTvWXh7hv_95P3lKdEdQnzfe` |  |
| Wisp/We Miss You/To Draw Something Beautiful.mp3 | 13.0 | unknown (lean all-rights-reserved) | license_check | `1Z1WJkXusGFrsGH4SB5FXj29r_FYNAg0B` |  |
| Wisp/We Miss You/Trees Like Toys.mp3 | 12.0 | unknown (lean all-rights-reserved) | license_check | `1aPfDkhsPk6Bx5zWJSGA2PqSFSnPHdHl4` |  |
| Wisp/We Miss You/Uriollach.mp3 | 17.1 | unknown (lean all-rights-reserved) | license_check | `1gE-rUxqh8mulSYMaYtFOJ6r4pDqknLkG` |  |
| Wisp/We Miss You/We Are Like You.mp3 | 16.2 | unknown (lean all-rights-reserved) | license_check | `1FNoMQ1DHDEVFmBOs_-gad-ftgF_z9vzq` |  |
| Wisp/Xmas 87/Candlegrove.mp3 | 7.2 | unknown (lean all-rights-reserved) | license_check | `1EY9z6j87nu0eS4bKP08eUdUhZT7VAhys` |  |
| Wisp/Xmas 87/Greensleeves.mp3 | 3.9 | unknown (lean all-rights-reserved) | license_check | `1_wTC-5BNqKYXlE1aMc264c4TxbiEeNV3` |  |
| Wisp/Xmas 87/Holly And Ivy.mp3 | 5.9 | unknown (lean all-rights-reserved) | license_check | `1qKCshSPF9ggpbCZ3QjDi_FFnj2J6SZCb` |  |
| Wisp/Xmas 87/Maeshowe.mp3 | 6.9 | unknown (lean all-rights-reserved) | license_check | `1nrYkWrjx5frL9egVAJ1hpCwY97LWIlwy` |  |
| Wisp/Xmas 87/Silent Night.mp3 | 6.2 | unknown (lean all-rights-reserved) | license_check | `1oY83KRVlKelnHuevXABTihT3JhvchHHK` |  |
| auboutdufil-archives/049/Eteinte.mp3 | 3.3 | CC (variant unverified) | license_check | `1hLzMAcL__f12Ie75ZDEb40uj3_uRJI_-` |  |
| auboutdufil-archives/051/Smiley-01-BigBang.mp3 | 8.2 | CC (variant unverified) | license_check | `1j2vlyAcTOfN1AiBDdNG3EDI076PTPuEW` |  |
| auboutdufil-archives/104/myhandsyourneck.mp3 | 2.4 | CC (variant unverified) | license_check | `1SngcYpEdoihiPaI-KplaW7TZWw9x6iTk` |  |
| auboutdufil-archives/105/holding_back_demo_011504.mp3 | 4.0 | CC (variant unverified) | license_check | `1M0u-GxETixFCxsX0r8OyMjHWYQbUhFfu` |  |
| auboutdufil-archives/108/LeCapharnaum_youwarnedme.mp3 | 4.8 | CC (variant unverified) | license_check | `1sZodEnFe7SBuWvXokT_EzCuqN6Kg21mR` |  |
| auboutdufil-archives/271/103sugarpopgirl.mp3 | 3.5 | CC (variant unverified) | license_check | `1Fty75Yr5Zq2HcELiphjfOtsv6HMeLWRl` |  |
| auboutdufil-archives/439/Strobotone - Kites.mp3 | 9.8 | CC (variant unverified) | license_check | `14DbLPRq5tVInsWcs-wC0qTa_ftu_Fhb0` |  |
| auboutdufil-archives/473/AbsconseResilience.mp3 | 13.4 | CC (variant unverified) | license_check | `1Myogzq7_RMa-Oul_7tGpa29sUDlGgbnq` |  |
| auboutdufil-archives/474/CloudKicker-IntroToWoum.mp3 | 1.8 | CC (variant unverified) | license_check | `11o45FhzRGFJZzDGqKQ7MPBk39W-1wXXP` |  |
| auboutdufil-archives/475/TheSpinWires-TheSpinWiresSampler-04GirlsLikeYou.mp3 | 7.1 | CC (variant unverified) | license_check | `1tYviZFv3GJnG-uSDELkw6MOuvU33szK2` |  |
| auboutdufil-archives/476/Dexter_Britain_-_01_-_The_Time_To_Run_Finale.mp3 | 18.0 | CC-BY-NC-SA (unverified) | license_check | `1Css2p4GGo2hlYFS4LHzKGvBRrTQ_YCDA` | → vol4_cc_ambient |
| auboutdufil-archives/477/Cudar-Cudar-02Unwanted.mp3 | 11.3 | CC (variant unverified) | license_check | `1SPAMIcEZVzROaWRoEIGfblVNEW90kW7p` |  |
| auboutdufil-archives/478/TheGrammarClub-Bioavailable-01PlasticSubmarine.mp3 | 10.4 | CC (variant unverified) | license_check | `17YlkQV_qJuokW4a3YX0WqiNNDeBGGS20` |  |
| auboutdufil-archives/479/Zweeback-GoodLuckPotato-01LongTimeExpected.mp3 | 5.8 | CC (variant unverified) | license_check | `195Yn2iXdmXuvAVfgoNPKz0q6OI2mpi-z` |  |
| auboutdufil-archives/480/UniformMotion-5-01FalseStart.mp3 | 5.6 | CC (variant unverified) | license_check | `11UGhI_zUly93rxOVJqc3dLh1QcX0KuZw` | → vol4_classroom_hum |
| auboutdufil-archives/481/BranchImmersion-Movement-02Correlation.mp3 | 5.7 | CC (variant unverified) | license_check | `1DRGOc8pQQ0BBs4YIf7_VN2p9OIG6C27b` |  |
| auboutdufil-archives/482/OttoHalmn-OttosCreativeCommonsTracks-01AirshipThunderchild.mp3 | 3.8 | CC-BY (unverified) | license_check | `1hoavm2QFcaNFfvK_J8MswTqdSRGPpRVy` | → vol3_pulp_theme |
| auboutdufil-archives/483/Jens_East_-_Daybreak_feat_Henk.mp3 | 11.3 | CC (variant unverified) | license_check | `1w2b8JBrLIET_AUn0oc8Cgf1XLIitPx9G` | → vol4_beach_wind |
| auboutdufil-archives/484/KSoviet04Final.mp3 | 5.4 | CC (variant unverified) | license_check | `17pvwiiG3Hc-gGVHUstXcosVkRvo-B9Ka` |  |
| auboutdufil-archives/485/Kubbi-Ember-04Cascade.mp3 | 8.8 | CC (variant unverified) | license_check | `1fSP8z79-4aQlLYoyTv3ge-CB1mVdaE7o` | → vol4_chiptune_loop |
| auboutdufil-archives/486/Skayaman-ComeALongWay-01ComeALongWay.mp3 | 11.5 | CC (variant unverified) | license_check | `15qLXs-kUhz0UeGOXdHHJTfU3WNkpQ3yF` |  |
| auboutdufil-archives/487/Rue_de_Prague_-_01_-_Ignite.mp3 | 12.2 | CC (variant unverified) | license_check | `1ZpWCICweiidfXnvHiehkgBhJhRaTBH-p` | → vol5_prelude_dinner_rush |
| auboutdufil-archives/488/MattiasWestlund-Miscellaneum-14WintersCall.mp3 | 10.0 | CC (variant unverified) | license_check | `1TNUvTJ2YT3muj2pD_q0K0Kej1ssxj5CL` | → vol4_cabin_hum |
| auboutdufil-archives/489/GoodbyeKumiko-MyWildArms-08HarborLightRag.mp3 | 6.8 | CC (variant unverified) | license_check | `133dXWtWxO0z05ZLi4kaKi_qEwFa0tKuR` | → vol3_radio_1945 |
| auboutdufil-archives/490/Hungry_Lucy_-_Pulse_of_the_Earth.mp3 | 7.2 | CC (variant unverified) | license_check | `1OQ3b8FqwYsbaRmDTjN0WRdE06MFfH8sz` | → vol3_club_pulse |
| auboutdufil-archives/491/Olivaw-Airwaves.mp3 | 7.5 | CC (variant unverified) | license_check | `16aoYSD6mQUbgybsNzV15WOoWfbc4t46X` | → vol4_radio_static |
| auboutdufil-archives/492/Myuu-TenderRemains.mp3 | 11.9 | CC (variant unverified) | license_check | `1Ckmdz3Bk4eNbV05RMdpB0_V0H7hKf-oc` | → vol3_hospital_hum |
| auboutdufil-archives/493/Guaz-Guaz-01Guaz.mp3 | 9.2 | CC (variant unverified) | license_check | `1vL1nYDFbotUm6cbo-Irz7SwXcR9deQj2` |  |
| auboutdufil-archives/494/KaiEngel-TheRun-02Run.mp3 | 9.8 | CC (variant unverified) | license_check | `18o_XXpDHJPyJhzStpNykR0LhVCVIsofL` |  |
| auboutdufil-archives/495/BrokeForFree-SummerSpliffs.mp3 | 9.3 | CC-BY (unverified) | license_check | `1GI-UK_RaErJ2XLNscfOihs-1sxSG02Df` | → vol3_texas_summer |
| auboutdufil-archives/496/Damiano_Baldoni_-_Andante_in_re_minore.mp3 | 9.5 | CC (variant unverified) | license_check | `1VbWz4ZMc3Y8qGlFwz2_mNYR4tWf73zBZ` |  |
| auboutdufil-archives/497/Jaunter-Reset.mp3 | 6.2 | CC (variant unverified) | license_check | `1qNILdB9dlpM1HTrNaC4yGR8iXXvH0sVU` |  |
| auboutdufil-archives/498/InClosing-DaysPast.mp3 | 11.8 | CC (variant unverified) | license_check | `16alITm-nzNHDiWCgyPFPfCWLQBjgh17P` | → vol3_ambient_home |
| auboutdufil-archives/499/DarrenCurtis-JourneysReflection.mp3 | 7.4 | CC-BY (unverified) | license_check | `1nqvr4KLycvwd5EL-KXO77LVLeI7xgkaS` | → vol3_signal_drone |
| auboutdufil-archives/500/Creo-Showdown.mp3 | 8.0 | CC-BY (unverified) | license_check | `1ZnV7pHLMLdpndAjHb1AtqRG_TfEini0e` | → vol3_arcadeum_lobby |
| auboutdufil-archives/501/Glaciaere-Hammock-02RelaxingInTheHammock.mp3 | 6.1 | CC (variant unverified) | license_check | `1HEl7BVJy3HOapnbAR23aZr1hmx08z18X` |  |
| auboutdufil-archives/502/Cybersdf-Dolling.mp3 | 5.9 | CC (variant unverified) | license_check | `1tsLI6giZziL5mdf7_Akwzp2E3LSCbRFI` |  |
| auboutdufil-archives/503/snowflake_-_A_Foolish_Game.mp3 | 3.1 | CC (variant unverified) | license_check | `1It7W8Gz7mfCO-EKM6_TS0K_yQZ1ZhF8Z` |  |
| auboutdufil-archives/504/Meydn-SynthwaveVibe.mp3 | 5.4 | CC-BY (unverified) | license_check | `1tXshT3HezeWxCNk1Vl0rb4JLxrAiVtwF` | → vol3_neon_drift |
| auboutdufil-archives/505/58-ambient-orchestral-piece.mp3 | 11.0 | unknown | license_check | `1M9Gc6HynYTxnoaH-udA10jfFOkNC-MHK` | → vol3_signal_ambient |
| auboutdufil-archives/506/PhilippWeigl-SubdivisionOfTheMasses.mp3 | 7.5 | CC-BY (unverified) | license_check | `1hNMwx9is9ABMwqWtxk-Ll4gNC32tWHtV` | → vol4_glass_tower |
| auboutdufil-archives/507/Ghost_k_-_Stop_One_More_Time_Remix_2011.mp3 | 8.8 | CC (variant unverified) | license_check | `1PTU9dywKzweoJ0yq5n5qk1el1E6qV4A1` |  |
| auboutdufil-archives/508/Shearer-NoLove.mp3 | 7.5 | CC (variant unverified) | license_check | `1mfZsEP5hDuPxpj0FcjE36VDIkSWdC0Z9` |  |
| auboutdufil-archives/509/kv-leaf-official-audio-chill-house.mp3 | 4.7 | unknown | license_check | `166s88crngzDvvIYefVeKdxS122CTeXMM` | → vol4_city_pulse |
| auboutdufil-archives/510/Another-Happy-Ukulele-Song.mp3 | 5.5 | unknown | license_check | `1WLHdXBKDtw1V9nQfc0MrDmlquv954u2U` | → vol3_suburban_hum |
| deftoneslikelinus1993/01 - Like (Linus) ,A.mp3 | 2.6 | all rights reserved | third_party | `18r-tzIe3F_CLw5ixwYFJbsUqahNMix8f` |  |
| deftoneslikelinus1993/02 - Some People.mp3 | 3.9 | all rights reserved | third_party | `1d7VjdTR-GLPlvcHpjzd5POl0JGdgLydp` |  |
| deftoneslikelinus1993/03 - Answers.mp3 | 4.2 | all rights reserved | third_party | `1cIn7jQKfPlxdCho-gP5SkOllesWipDCZ` |  |
| deftoneslikelinus1993/04 - Hump.mp3 | 2.8 | all rights reserved | third_party | `10LwhBJC9g_D8LDKh3RnT7zjS0sXd5lSq` |  |
| deftoneslikelinus1993/05 - Christmas.mp3 | 3.0 | all rights reserved | third_party | `1EbLNM8SEdMz8VVHVWIVgtBp5FxfJA_yK` |  |
| deftoneslikelinus1993/06 - Plastic.mp3 | 2.5 | all rights reserved | third_party | `1J0RocA6surHjeN6_YwHWkNFPmojMnGhW` |  |
| deftoneslikelinus1993/07 - Venision.mp3 | 2.9 | all rights reserved | third_party | `15_MegGPnMB-r-teSlENXsgx_SWVK6qIo` |  |
| deftoneslikelinus1993/08 - Gift.mp3 | 5.0 | all rights reserved | third_party | `1Sp7krXqU0LHM1eTB9YiK2g6DC8ZnO5-F` |  |
| deftoneslikelinus1993/09 - Like (Linus) ,B.mp3 | 2.7 | all rights reserved | third_party | `1sMxB5vndRzsiV7giKqVNsMr7zwldAzcW` |  |
| deftoneslikelinus1993/10 - Freaks.mp3 | 2.4 | all rights reserved | third_party | `1iHb-E5HzTyuS7ifPVoDzpVTbhVzy-wzz` |  |
| deftoneslikelinus1993/11 - Engine No.9 ,A.mp3 | 3.6 | all rights reserved | third_party | `1ktSsJLbG9UXzXIU1C3XTx9_obIcBCewC` |  |
| deftoneslikelinus1993/12 - Roots.mp3 | 3.6 | all rights reserved | third_party | `1csGWHlSTy9N5mGHZdZ7JzkH_zsrvyJGk` |  |
| deftoneslikelinus1993/13 - 7 Words.mp3 | 3.7 | all rights reserved | third_party | `1sWeZmMRCQ84qKFVRMYFaJ2H9OX3U8Aa_` |  |
| deftoneslikelinus1993/14 - Engine No.9 ,B.mp3 | 3.4 | all rights reserved | third_party | `1NYLar8sYIncyLA2jzf_L156t16Ewr7EE` |  |
| deftoneslikelinus1993/15 - Teething.mp3 | 3.4 | all rights reserved | third_party | `10h-b2QFGRU2yBvQ1eQX8cUwit9dwJ_ub` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter082.mp3 | 7.4 | unknown | license_check | `12MFuU2kkKcPSMFtDxmomyChl1VRmFLKE` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter083.mp3 | 9.5 | unknown | license_check | `1i9u_oa_sLEd9RzU9R0iRX6Q1M8m-9Hmh` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter084.mp3 | 7.8 | unknown | license_check | `1up0cQ1EdDr9rUWAYLi5FTtb_hfyOx5Ot` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter085.mp3 | 7.6 | unknown | license_check | `1-6ZEAA8mP_y--QkHr0Es1wvpdduZh7bh` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter086.mp3 | 8.9 | unknown | license_check | `1xhOxG6BObADH360KO_ZSjcXF1erJrl4N` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter087.mp3 | 8.7 | unknown | license_check | `13kb5nJgsq_SO0kaKWeMEpdxOscPTfN1G` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter088.mp3 | 7.3 | unknown | license_check | `1mWsiKL_L4-FwGsfcRiq0vYSGb_R7E6Nj` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter089.mp3 | 8.7 | unknown | license_check | `1rz4hsbRqjBBd7d9Z4p2gAKRqqf1pbxJI` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter090.mp3 | 8.0 | unknown | license_check | `1UCsmn2-cnGhWeL0vb8195706nWSdzwQD` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter091.mp3 | 7.3 | unknown | license_check | `165DvDIL-U6O5YtZi4FMQOLbichBz9rKH` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter092.mp3 | 8.6 | unknown | license_check | `1SRwkqcWI-umcbSJu_nXznWlT26ao9HP4` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter093.mp3 | 16.9 | unknown | license_check | `1m6j0uBZsBIk82w6ssZHUTMHS2NYVpQ9O` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter094.mp3 | 8.6 | unknown | license_check | `1QWWM8_TTXK-ndpdUaWmmCHBCPMO5MwSW` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter095.mp3 | 6.3 | unknown | license_check | `1gPxUZiNv9NP2BwFeJ6d5FlSmiqEYVkHe` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter096.mp3 | 7.9 | unknown | license_check | `12MrKRH7mG3Y1xk4Q7lrczN6ub_qsJ9w_` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter097.mp3 | 7.9 | unknown | license_check | `1nvXbNdcSqgJq9c-rzmfsmhLc1Y4PPei8` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter098.mp3 | 7.5 | unknown | license_check | `1OAXDinSrP4dibJ2rhSKBsp6iHle_8_PV` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter099.mp3 | 8.6 | unknown | license_check | `1ni0XNraBaZwJmqUZQqQ2K4a2n0So2vin` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter100.mp3 | 8.5 | unknown | license_check | `1qm4Az3KxwAePJksZm8r50DGUH9DdVivZ` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter101.mp3 | 8.5 | unknown | license_check | `151QxVlho_kTveHUUiCve1STJQvQgKpRQ` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter102.mp3 | 8.4 | unknown | license_check | `1hav_Cpl3GvySFatvih7u7rsO-Jdt1wRt` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter103.mp3 | 7.7 | unknown | license_check | `1dFomi6nFTmafwYEP--TLOXypWWKkhTLF` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter104.mp3 | 7.3 | unknown | license_check | `1D1cqmH7Xn3x4cGG_Ic_eTkVNiJLAnsyb` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter105.mp3 | 8.6 | unknown | license_check | `1wkIpZVQMR5c-Wd-oLFbLLTAEL7pDbPl8` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter106.mp3 | 8.7 | unknown | license_check | `1hy6b_gOpc2vZDojYdftZvFfJLqmu-UTT` | → vol4_photocopier_drone |
| ecaclv2/ExquisiteCorpseAudioChainLetter107.mp3 | 8.7 | unknown | license_check | `1hpTnqQmnUhDn3XTs3Y-pV1iYZdTucm_m` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter108.mp3 | 8.2 | unknown | license_check | `1k6XQQ6ryy5mtQPOglD0w-K8qaQMk5Osm` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter109.mp3 | 8.8 | unknown | license_check | `1SWtTViiZ3eO4gaUrkeXgrUuu2uwqoOQQ` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter110.mp3 | 7.8 | unknown | license_check | `1ZHWerwPZPpYVY0Zuwr3GI3yrGbIA3iWb` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter111.mp3 | 7.5 | unknown | license_check | `1tnEox4a_FDCl8mAulKgACrjYN3lxiiYw` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter112.mp3 | 8.7 | unknown | license_check | `1Il1Qag5quQfGfiNlqtqR8ySg1PZL1gsO` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter113.mp3 | 7.5 | unknown | license_check | `1J_i6vFCGtTZOwD-La8TyebCZMnesnUpY` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter114.mp3 | 8.6 | unknown | license_check | `12mdYhy8uPGMGq6u2hnuwgRmiKe20TVij` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter115.mp3 | 6.7 | unknown | license_check | `1yUIUjjYOzan_r7LK_VSy3fzThSsT85dV` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter116.mp3 | 8.2 | unknown | license_check | `1SKb3_TH59f_jlggBgjCvTwmms_ztjR_t` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter117.mp3 | 8.8 | unknown | license_check | `15_l0o2pNXgUs67wE4oxqiG6kLUqK1a99` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter118.mp3 | 8.7 | unknown | license_check | `1bfeftzPt-vxQockJ3y9uOrn0guXxWLoD` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter119.mp3 | 6.7 | unknown | license_check | `1j9I1Vwjv3_MPFDClr9tnaYD5ypgcokLU` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter120.mp3 | 8.3 | unknown | license_check | `1wBS63cI-AbN9SpCRscvPq-0rQfTEgtOB` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter121.mp3 | 8.3 | unknown | license_check | `1QFWGO7OVyAINqQjxV0yzsmM1XbTAulap` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter122.mp3 | 8.7 | unknown | license_check | `1dXZL3d6oEyC-IIJxp3KdiKKMWanR7KeU` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter123.mp3 | 8.2 | unknown | license_check | `1uFqJKJysgJJ7oeNUPGqcdc0Qt8ZfHKhR` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter124.mp3 | 9.5 | unknown | license_check | `12WGCBamK403F7k4qLo6vNbCz1nrcmjuc` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter125.mp3 | 8.6 | unknown | license_check | `1ibZo9uH2iy_A0-vaGF7zvJ6PEp11HhfO` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter126.mp3 | 8.6 | unknown | license_check | `1yrnAtBZgD_XHCo2on26q6QZDZY0hGMtU` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter127.mp3 | 8.8 | unknown | license_check | `1E1phU05Tc3MCE8LkPJW_h41qAr1eVhB7` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter128.mp3 | 7.0 | unknown | license_check | `10MYWaFtI9PcQO5F_vIt-QJ7w7iaNK62W` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter129.mp3 | 8.3 | unknown | license_check | `1X25y5HL7TyogFzaQo4_3Y-CcLKqvq8xM` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter130.mp3 | 8.6 | unknown | license_check | `1j04kQnNwkxj-csXfxUZ9d_eDNNE_niiP` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter131.mp3 | 7.6 | unknown | license_check | `1DZ1WvaJe2DznyguaDEOch9AUyPCtxbz8` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter132.mp3 | 7.5 | unknown | license_check | `1wFcKoikLEaVOnOhmm5CT1_wYdExM2AUx` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter133.mp3 | 8.2 | unknown | license_check | `1PiqPo10QqY_oV3jDS-V5OfQMFc3-I-YS` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter134.mp3 | 7.7 | unknown | license_check | `1UdWCNvk8MhYrdZpfzZHWVw54ms6I1o1n` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter135.mp3 | 8.3 | unknown | license_check | `1EWObz9dOujTa5pUKKoUv4MO7bQSTzF9T` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter136.mp3 | 8.4 | unknown | license_check | `1sYaMTl0FC5bhZc-quVcmP_pX9eljonvs` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter137.mp3 | 7.9 | unknown | license_check | `1on-cNrpW9e3_i_a9s1NIYg_mBWWSfxpy` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter138.mp3 | 8.4 | unknown | license_check | `1NWWY_vWhYXnEmyJVrruNbmZuSxVt8fA6` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter139.mp3 | 8.6 | unknown | license_check | `1rQz48ltZD0DRHADrgIQYTQh64p7xAZ-h` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter140.mp3 | 6.6 | unknown | license_check | `1Okh75sKEMJs_LURVjXzMKc0J1t7TkN0o` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter141.mp3 | 9.5 | unknown | license_check | `1cj2j27L9fpkOYh_M7kE6BsJv6L3rMhT0` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter142.mp3 | 7.9 | unknown | license_check | `1b-Ly_HZUf-F9W-tjl7H1qkhldTXqubFy` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter143.mp3 | 7.0 | unknown | license_check | `1vcBpV_HiARRAVxBvEW9j6NgbGLJXzx5x` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter144.mp3 | 8.5 | unknown | license_check | `1msDv9cSdS4irvoy06ZBeqhnL4dPm6p0t` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter145.mp3 | 7.9 | unknown | license_check | `1dJSXHDAAbfYtxgoCBUDD35d67VdNuxut` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter146.mp3 | 8.2 | unknown | license_check | `17jYlNcqQvkttyfAf3ZlH2N3Igy3n3YUC` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter147.mp3 | 8.0 | unknown | license_check | `1-i6XFHNpjGnmGc1iVWy_0Dq1OsiVRFPa` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter148.mp3 | 5.7 | unknown | license_check | `1S0Gdg5WG_7PZKzva-Qhcj4vIiE_N9BGZ` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter149.mp3 | 7.6 | unknown | license_check | `16ODPMKj2r3xpVQkCGV2CSfDEecRwG9HH` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter150.mp3 | 6.5 | unknown | license_check | `1OsnEa3u7yOx7bwl2P9rWsTSEtG5lhF-E` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter151.mp3 | 7.6 | unknown | license_check | `1JEVQDXpvK7cM-A6i3LhYRy71BfmP2v-f` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter152.mp3 | 7.8 | unknown | license_check | `1wKQdM2I7L175qT0C_uRgeAfPiMn4xlIS` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter153.mp3 | 6.5 | unknown | license_check | `1PANpp5V5m4gY4KjBYY_8x2VoUADSU_A6` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter154.mp3 | 7.0 | unknown | license_check | `1CnfQ0dyLwn3OLjvyPQSAjXIRsuS7P3Nw` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter155.mp3 | 8.7 | unknown | license_check | `1QIgM_l28souA71z1ybSnmys9H-oryu1T` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter156.mp3 | 8.5 | unknown | license_check | `1Z_0TQYHD9VTTrPZ41IqYfVeEbW4MirFV` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter157.mp3 | 8.0 | unknown | license_check | `1c_sPbDAg6zroHRWUZ3ki1l5xJTozKzIW` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter158.mp3 | 7.4 | unknown | license_check | `10VkKenYtDO-8hA2h9kmca1CAo-tovcu5` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter159.mp3 | 6.7 | unknown | license_check | `17MMu45lzSdOrSFrkSXrNMqh5xvIJ9LHX` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter160.mp3 | 7.4 | unknown | license_check | `1KrnclbjNG6Px6fiab3lGR9PVnAvZstDq` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter161.mp3 | 8.4 | unknown | license_check | `1sdP6KCeibqZCkBvZsS0nvMMyGzGxaVQI` |  |
| ecaclv2/ExquisiteCorpseAudioChainLetter162.mp3 | 8.8 | unknown | license_check | `1QBFPKiX3u-snxCePqmRnXdheq9JZfUhn` |  |
| grave-house/01 Fury Road.mp3 | 6.1 | unknown | license_check | `1Yp1JGbn_i8gJwE8YcxPPx0eO1VTjOVcH` |  |
| grave-house/02 Nevada.mp3 | 6.2 | unknown | license_check | `1EYiTxIxbKmh3qonkHoVo8Dm3BCy7-tus` |  |
| grave-house/03 Interstate.mp3 | 6.3 | unknown | license_check | `1xEeEoVAF8HULueRxeF1QRGbKzZA9N20x` | → vol1_drive_day |
| grave-house/04 New Rocks.mp3 | 8.0 | unknown | license_check | `1iu_U3KVA1_0GzVjHoc4L6MVky_phWONP` |  |
| grave-house/05 Goat Man.mp3 | 5.4 | unknown | license_check | `15apT4iyIA0F32LVsE2dX_thsPjTiBhAF` |  |
| grave-house/06 Orbs.mp3 | 7.0 | unknown | license_check | `1eUV-aQELn9stss38ktbc7UsJ98H677td` |  |
| grave-house/07 Skin Mask.mp3 | 6.7 | unknown | license_check | `1LWzTkzi3tBZvBYWu3u7YCTgASpoItm9f` |  |
| grave-house/08 Dead by Dawn.mp3 | 8.6 | unknown | license_check | `1Sq5SMWKOtxHreSBaPHbNXdgjeRX731_J` |  |
| grave-house/09 Fury Road 2.mp3 | 8.8 | unknown | license_check | `1AjKF8JeujprD4sSIWEYBfGQfSLA1OUX1` |  |
| grave-house/10 Ready for the House.mp3 | 9.4 | unknown | license_check | `1sJhDtpZOKRZhA2xP52WXDe-uuzcD8Aj-` |  |
| grave-house/11 Stand Your Ground.mp3 | 5.7 | unknown | license_check | `1fh0Fu47hDoaK2xUkDhfbD4OQPCeYJ55N` |  |
| grave-house/12 Broken Angel Hospital.mp3 | 10.4 | unknown | license_check | `1sfd2Gmb-RxZsi4JbuqrXsVYUJ4X6EQyO` |  |
| mp3/01 - Cinematic - Intro.mp3 | 2.1 | all rights reserved (presumed) | third_party | `1zD2f_STBOEWcbSSTHRXosxGjhqGohAyW` |  |
| mp3/02 - Title Menu.mp3 | 3.7 | all rights reserved (presumed) | third_party | `1-Lzk3HfLOxTyPXHqXV2O0BhwAsO5COyX` |  |
| mp3/03 - Profile Select.mp3 | 3.5 | all rights reserved (presumed) | third_party | `1lo0tTnAW5ucl9jp4iF7ZzkZK_6-jsLzv` |  |
| mp3/04 - Cinematic - A Most Curious Letter.mp3 | 4.9 | all rights reserved (presumed) | third_party | `1-7CeELVT86PKtxNbNIdGE9YIwHDgic63` |  |
| mp3/05 - Cinematic - Suspense.mp3 | 2.9 | all rights reserved (presumed) | third_party | `1YARJsriK9zlgXZUCyBFhW5irvi_eOHyW` |  |
| mp3/06 - Boss - Nether Kraken.mp3 | 3.1 | all rights reserved (presumed) | third_party | `1ELWM1HncvzUHTHcGWAgFqCxxx8AXXU4c` |  |
| mp3/07 - A Sinking Feeling (Loner's Landing).mp3 | 7.4 | all rights reserved (presumed) | third_party | `1Galc6xLiTBfNqv1cEksaMyX200VnlJkt` |  |
| mp3/08 - A Burning Feeling (Loner's Landing - Fire).mp3 | 3.9 | all rights reserved (presumed) | third_party | `1CVLv_iOn23XPFy8Eyu2B5sV9tMbND7u4` |  |
| mp3/09 - Ribbon Cutting Ceremony.mp3 | 3.9 | all rights reserved (presumed) | third_party | `1kRTU0h-lTxa5NmR35gDhcAs9GEiW2-L-` |  |
| mp3/10 - Boss - Thorne's Echolocation .mp3 | 2.8 | all rights reserved (presumed) | third_party | `1O9Dw5Dp2xwm2-xg6gbXaa-XrvLNm4Nz_` |  |
| mp3/11 - Central Ossex.mp3 | 5.6 | all rights reserved (presumed) | third_party | `1hn6ULRRQNW2LZm4VN4oBk6xudSEXhPag` |  |
| mp3/12 - State of the Art (Radiant Manor Foyer).mp3 | 5.0 | all rights reserved (presumed) | third_party | `1fPbk6sp1SMNzEb3agb8B8UKAE2yiOFn8` |  |
| mp3/13 - Embarked East (Outskirts).mp3 | 6.7 | all rights reserved (presumed) | third_party | `1KHL-MnJ9lfiWw2cN9XUnXQhkLeFk4O1O` |  |
| mp3/14 - Stillness (Mourner's Mile).mp3 | 6.9 | all rights reserved (presumed) | third_party | `1R7D4RAXpUF1T_gd857uEjTqfhdMOP42Z` |  |
| mp3/15 - At Last We Rest (Old Graveyard).mp3 | 5.4 | all rights reserved (presumed) | third_party | `1yk2eyVLhjK4HlCKuGr7RPUa7fTxXZ-uX` |  |
| mp3/16 - The Pallborne (Queensbury Crypt).mp3 | 5.7 | all rights reserved (presumed) | third_party | `19FDuaRN-O-3BhZp95VIoFXkPhiRN-4Ne` |  |
| mp3/17 - Boss - The Duchess.mp3 | 4.1 | all rights reserved (presumed) | third_party | `1gdUc_goBHppjCSr4_diK9IslsQxE_WfE` |  |
| mp3/18 - Boss Defeated.mp3 | 0.3 | all rights reserved (presumed) | third_party | `1ZC2UXVpXUYzEbBJjHmbdFitr3wHfKlnW` |  |
| mp3/19 - Tower Climb.mp3 | 4.8 | all rights reserved (presumed) | third_party | `1LWVA0b1DkxYkwkpdYuTPStsVqcwv8DMt` |  |
| mp3/20 - Cinematic - Activate Tower.mp3 | 0.5 | all rights reserved (presumed) | third_party | `1eHVttEryxR3N4DRTb4-BaHRmbP4n3hTG` |  |
| mp3/21 - Cinematic - Tower Letters.mp3 | 1.6 | all rights reserved (presumed) | third_party | `1LyAD0QGp3kxm0Dkl927luheIHLvZ9p1C` |  |
| mp3/22 - Boss - Miniboss A.mp3 | 3.6 | all rights reserved (presumed) | third_party | `1DvT3MIzWq3wA7KVXjF3dKx2YBUFJWgPc` |  |
| mp3/23 - Embarked West (Outskirts).mp3 | 6.9 | all rights reserved (presumed) | third_party | `1lnpDGg8rJakBxulJhv4IAgPzs7qrgDkK` |  |
| mp3/24 - Les Marais (Backwaters).mp3 | 6.6 | all rights reserved (presumed) | third_party | `1mvYJoSrFUVVs6xD3UCUdf_yjNruNGWjh` | → vol5_whispers_theme |
| mp3/25 - Gator Gallop (Nox's Bayou).mp3 | 6.9 | all rights reserved (presumed) | third_party | `1KF5dbEA4xpcafu9OYKvOl8ss2xq9iVYS` |  |
| mp3/26 - Boss - Miniboss B.mp3 | 4.8 | all rights reserved (presumed) | third_party | `1FeAmJ_-oA68iK_aikrgZJQLekWUZGt5y` |  |
| mp3/27 - My Sunken Heart (Thick Thicket).mp3 | 7.0 | all rights reserved (presumed) | third_party | `10ejgH2BsWqH63z9YijUMlVpTD3jdalBx` |  |
| mp3/28 - Boss - Nox's Beast.mp3 | 3.0 | all rights reserved (presumed) | third_party | `1YwRkr8F1q0URzotJZpOvMRzF1-9v45X_` |  |
| mp3/29 - Pit of Despair (Caves).mp3 | 2.8 | all rights reserved (presumed) | third_party | `1mcZPJ7OfFfybl1YPrdq4MvUhU5AU3223` |  |
| mp3/30 - Boss - Daring Dugin.mp3 | 2.5 | all rights reserved (presumed) | third_party | `1n5k48UNrXLY9YmD5Kh2_RQZh8Oqu0nUf` |  |
| mp3/31 - The Quiet Frontier (Kindlewood).mp3 | 7.5 | all rights reserved (presumed) | third_party | `16g_cw1ek7NNlhnvqvT1lWaCLkGx_cZT6` |  |
| mp3/32 - The Good Harvest (Septemburg).mp3 | 7.3 | all rights reserved (presumed) | third_party | `1_sV6XyAWZnAUTEF50taI3yKp1IMqfdIe` |  |
| mp3/33 - Turning of Leaves (Crow Town).mp3 | 7.6 | all rights reserved (presumed) | third_party | `1YH3ThL-X3caX5_yJkPXrnOFJ1ESul9g8` |  |
| mp3/34 - Chase Sequence.mp3 | 1.8 | all rights reserved (presumed) | third_party | `1rsFvenWruA5SqdSYFncKUdTgyxTAzTxL` |  |
| mp3/35 - Boss - The Carving Man.mp3 | 3.6 | all rights reserved (presumed) | third_party | `1SbNLpRTJPl8O0577rQ-zGwxOqbLCJj2O` |  |
| mp3/36 - Cinematic - Thorne on the Tower A.mp3 | 0.4 | all rights reserved (presumed) | third_party | `1Tm4PlDvCEaEoVyS6wzs1qDWwiAOWN4r1` |  |
| mp3/37 - Cinematic - Activate Tower (Ext).mp3 | 1.1 | all rights reserved (presumed) | third_party | `1h0ZvNbzSfATkHNdlPUSV9FIjMeIrtPPE` |  |
| mp3/38 - As One Leaves (Leaf Funeral).mp3 | 4.9 | all rights reserved (presumed) | third_party | `1Q0UlbGJn20fJx-zqqqahGgxRKApzi0Lx` |  |
| mp3/39 - Embarked South (Outskirts).mp3 | 7.3 | all rights reserved (presumed) | third_party | `13u0xMAbJ7TZ2OytTuFBd6pD8b7gLGKJo` |  |
| mp3/40 - Brackish (Sandfalls).mp3 | 4.6 | all rights reserved (presumed) | third_party | `1BYI3QZttzee9uHzk0R19cTsCbiLXUA73` |  |
| mp3/41 - Boss - Major Miner.mp3 | 3.7 | all rights reserved (presumed) | third_party | `1ya8X9Acu9qksw2dirIDQhd1ojCEsppZr` |  |
| mp3/42 - A Sickly Shore (Bone Beach).mp3 | 5.6 | all rights reserved (presumed) | third_party | `1956Wt1L7Ev2bM_uxBV8s3e0bEtbrRBS9` |  |
| mp3/43 - Horrific Voyage (Dreadworm's Maw).mp3 | 7.3 | all rights reserved (presumed) | third_party | `1rl84bL2N1WYGBw-FTeqPdYSvsJf1OClk` |  |
| mp3/44 - Boss - Mined Mind.mp3 | 3.1 | all rights reserved (presumed) | third_party | `1_BZY-C0wnz5ONr_r6ACPsQ1uzAFI-Y6v` |  |
| mp3/45 - Extra Extra! (Newspaper).mp3 | 3.5 | all rights reserved (presumed) | third_party | `1L8Ak1bHVNVMPoE-pCj3HUkOSKtZTafW-` |  |
| mp3/46 - Central Ossex - Interiors.mp3 | 5.8 | all rights reserved (presumed) | third_party | `1fDwAgk2VJ9196aSXQX-hLBoasgDUC91I` |  |
| mp3/47 - Boss - Maxi.mp3 | 3.8 | all rights reserved (presumed) | third_party | `1Hl97tl-gutJ0qbXIRlveuSm51qixsJeB` |  |
| mp3/48 - Town Hustle (Minigame).mp3 | 3.0 | all rights reserved (presumed) | third_party | `1f_Wh3KL2MunOe8Fzb4Q6I1vTtgP5fvC-` |  |
| mp3/49 - Hollowers Guild.mp3 | 5.4 | all rights reserved (presumed) | third_party | `1uPEmaNdcwa7OLgCMNDipZtu2clU4TtDd` |  |
| mp3/50 - Rhene's Garrison.mp3 | 7.2 | all rights reserved (presumed) | third_party | `1WF2aHaw0Nyw4tOiAwo7a72luN1KFaSv0` |  |
| mp3/51 - Boss - Guest Directors.mp3 | 4.2 | all rights reserved (presumed) | third_party | `1rq0kjIDQUExeGRcAyt9UrVkeBfeDxkhl` |  |
| mp3/52 - Cavernous Intrigue (Puzzle Caves).mp3 | 7.2 | all rights reserved (presumed) | third_party | `1IuoRxm_aIMCVQ9Dmz_PiKyx2Xr2MmbqG` |  |
| mp3/53 - Cinematic - Beautiful Summer Evening (Dance).mp3 | 1.8 | all rights reserved (presumed) | third_party | `1VjCTJ4mq7z6oj6JHTqseIRb7vtiVpPEd` |  |
| mp3/54 - Boss - The Jaws of Victory.mp3 | 4.5 | all rights reserved (presumed) | third_party | `1ikuiP5BVdJi1xm-_du5HhdiazXXP93GC` |  |
| mp3/55 - Gentle Carriage (Train Cabin).mp3 | 6.1 | all rights reserved (presumed) | third_party | `1sGGqccXXFQD5iMeV0ueHraz5HXmdbb20` |  |
| mp3/56 - Firebox (Coltrane Peak).mp3 | 6.6 | all rights reserved (presumed) | third_party | `1WSgy22pYULYETYpu-YbhJMDSibByqelj` |  |
| mp3/57 - Rolling Steam (Spiral Summit).mp3 | 4.8 | all rights reserved (presumed) | third_party | `1cBzX_UCOYxRUbXDROmI2_gj9VPmnqMfd` |  |
| mp3/58 - Boss - Locomotress Agnes.mp3 | 4.4 | all rights reserved (presumed) | third_party | `1AmFRByF3jLkb54EqOVxTn3EmvSl0Yn7B` |  |
| mp3/59 - Cinematic - Thorne on the Tower B.mp3 | 2.5 | all rights reserved (presumed) | third_party | `1bjYNKkGWzwkN1pI0aqE5qaH-P7erTcmL` |  |
| mp3/60 - Cinematic - Thorne on the Tower C.mp3 | 0.5 | all rights reserved (presumed) | third_party | `1mO8ffnJk2cR2PgOLw2TycK-VLZD36k1k` |  |
| mp3/61 - The Great Hereunder.mp3 | 6.4 | all rights reserved (presumed) | third_party | `1-OgwLZf-MBl0UWa0li_qN_aDsX9MoWD3` |  |
| mp3/62 - Optical Allusion (Astral Orrery Stellarium).mp3 | 6.3 | all rights reserved (presumed) | third_party | `1cjSBMNX3K54taLjLHFP_pQ5cxrBHopHP` |  |
| mp3/63 - Theory of Everything (Mirror's End).mp3 | 5.6 | all rights reserved (presumed) | third_party | `16X1mZQdJP4kCDH99oVZB8PiwNxGs14XI` |  |
| mp3/64 - Theory of Everything (Virt Mix).mp3 | 5.6 | all rights reserved (presumed) | third_party | `1-w-N33waEHOnA_spXtqLKzxLAd1XpzSi` |  |
| mp3/65 - Through the Hollow (Gravity Zone).mp3 | 7.0 | all rights reserved (presumed) | third_party | `1BX9geYeE0_DdHgjN61seD2Yc5VJV5IC8` |  |
| mp3/66 - Through the Hollow (Cube Mix).mp3 | 4.4 | all rights reserved (presumed) | third_party | `1BEPI6UM_NiTbub2wgF6TRhM3Z9TANWgt` |  |
| mp3/67 - Boss - The Congealed.mp3 | 4.0 | all rights reserved (presumed) | third_party | `1TxSuhd9-VpVcu9HqVBoiZ-Tq0Hm_9cCO` |  |
| mp3/68 - Boss - Thorne's Apprehension.mp3 | 3.3 | all rights reserved (presumed) | third_party | `1XMMoLKyJ3c2o8QZaSOjs2qerbKoP885c` |  |
| mp3/69 - Cinematic - Lionel's Banquet.mp3 | 4.0 | all rights reserved (presumed) | third_party | `1l_dE_z2-T3fWCJ-5RPXzf6yE45zReZIK` |  |
| mp3/70 - Cinematic - Window Suspense.mp3 | 1.1 | all rights reserved (presumed) | third_party | `17GKkaCMNKvD30d6L3xZ0RyAADlyVEPZN` |  |
| mp3/71 - Cinematic - Lionel's Talk.mp3 | 0.5 | all rights reserved (presumed) | third_party | `11AI8HyHE63ttYeLqQ4h2_ytX_-laNwVy` |  |
| mp3/72 - The Brilliant Truth (Radiant Manor).mp3 | 6.2 | all rights reserved (presumed) | third_party | `1S7EDO6yRvXfeM7s-2iVk7JY-hdM04-Qe` |  |
| mp3/73 - Cinematic - Trouble Apaw.mp3 | 1.3 | all rights reserved (presumed) | third_party | `1KeCXnGehK28Efg1e7y3ieeY7vrU1yYeo` |  |
| mp3/74 - Boss - Punished Furgus.mp3 | 4.0 | all rights reserved (presumed) | third_party | `1NDm2R9hzQDnOZgymZ8XdY0OhVt0i8P1u` |  |
| mp3/75 - The Last Spark (Generator Core).mp3 | 5.5 | all rights reserved (presumed) | third_party | `120fr0kpv_L6qE2cttzxZ9rD8RBItqCRW` |  |
| mp3/76 - Boss - Baron Lionel.mp3 | 3.7 | all rights reserved (presumed) | third_party | `1bdAsDsqnBtL-RXNk1zPEhVwCsuxyQVHQ` |  |
| mp3/77 - Cinematic - Thorne's Gambit.mp3 | 1.0 | all rights reserved (presumed) | third_party | `18gYXAQiddZPKhXEyOeNJXYgj5bhkkzrx` |  |
| mp3/78 - Boss - Radiant Lionel.mp3 | 3.8 | all rights reserved (presumed) | third_party | `18b4gDrFE3v50Og_ReZ3EYK0IT2bY48X0` |  |
| mp3/79 - Cinematic - Final Boss Defeat.mp3 | 0.7 | all rights reserved (presumed) | third_party | `1lQadJJngwNLIzttndvmywbl-e-U2TZcn` |  |
| mp3/80 - Ending - The Undying Spark.mp3 | 5.0 | all rights reserved (presumed) | third_party | `1r0hgsE3uh7K1ZJtyHZ8QOU62y68q9wT5` |  |
| mp3/81 - Cinematic - Set Sail.mp3 | 0.5 | all rights reserved (presumed) | third_party | `1utUIKlNd8NQ8h7m5rYXXduAnVGbxHmQ4` |  |
| mp3/82 - End Credits.mp3 | 4.1 | all rights reserved (presumed) | third_party | `16mB3nWaM5YtvCZEWDW62B1VG9D7JrDUw` |  |
| mp3/83 - Cinematic - Post-Credits.mp3 | 0.4 | all rights reserved (presumed) | third_party | `1RDOwJ-_MoWxTUVqEIbzaOyqmQYklAKkk` |  |
| mp3/84 - Scotty - Peanut Allergy.mp3 | 3.5 | all rights reserved (presumed) | third_party | `1yMJBlULViIMYMcz9qpid8trZ2l6pg_dW` |  |
| mp3/85 - Scotty - Landlubber Rag.mp3 | 3.9 | all rights reserved (presumed) | third_party | `1gcw-Fn6S6cOVkHlueHTspTFygUGvtbgK` |  |
| mp3/86 - Cliff and the Crawdads - Belle Soirée d'Été.mp3 | 5.4 | all rights reserved (presumed) | third_party | `1KsfDCOMqJz12Nuov9V-T8FsqTaLXKvuN` |  |
| mp3/87 - Cliff and the Crawdads - Hé, Bougez!.mp3 | 5.8 | all rights reserved (presumed) | third_party | `1rEyDv4APpjwXCtOPp3GhxUAOvLzutJ76` |  |
| mp3/88 - Cliff and the Crawdads - Ma Jolie Souris.mp3 | 5.7 | all rights reserved (presumed) | third_party | `1TMSl-Pl5CHbJIooxDt2Pquhm9u8xFeOp` |  |
| mp3/89 - Cat Choir - A Graceful Landing.mp3 | 2.3 | all rights reserved (presumed) | third_party | `1tu2lSskqz80DRs8lzdTPM0tgtijW_j_j` |  |
| mp3/90 - Cat Choir - A Warm Perch.mp3 | 4.3 | all rights reserved (presumed) | third_party | `1Z_IpnpLgmqDsBaa9_5V_ufku2B6ZK0ZT` |  |
| mp3/91 - Cat Choir - A Gentle Lament.mp3 | 2.1 | all rights reserved (presumed) | third_party | `1gUgYoexP-l7AsmkAwxGngYAonqB-mM-I` |  |
| mp3/92 - Cat Choir - A Gentle Lament (Arrange).mp3 | 4.5 | all rights reserved (presumed) | third_party | `1zFgxBchLrErCQJsO8hn8nmyLftqF8FEb` |  |
| mp3/93 - Trailer 1 (KS Announce).mp3 | 2.5 | all rights reserved (presumed) | third_party | `1WtfgaKd-MWmSdDru7tGDAN5lkbN9kiUQ` |  |
| mp3/94 - Trailer 2 (Demo Release).mp3 | 1.5 | all rights reserved (presumed) | third_party | `1MuS0h9H6gY28YJGHNCeAXRw2ugoedzUQ` |  |
| mp3/95 - Trailer 3 (Preview).mp3 | 1.5 | all rights reserved (presumed) | third_party | `1QmnzcynSP3h8jXRyWShxHkPEYrF0d5-9` |  |
| mp3/96 - Trailer 4 (Release).mp3 | 3.2 | all rights reserved (presumed) | third_party | `1cyHXXBp1I74gqB0UZLp1EBca88opMbTg` |  |
| peterpan-bintang-di-surga/01 Ada Apa Denganmu.mp3 | 7.0 | all rights reserved | third_party | `1rBmzeljTvkHPDtJAdGaNh4X-dQ3tQXAJ` |  |
| peterpan-bintang-di-surga/02 Mungkin Nanti.mp3 | 6.5 | all rights reserved | third_party | `1tNqX1MMxosPKq7QB72v8U1AyzgTbLGMu` |  |
| peterpan-bintang-di-surga/03 Khayalan Tingkat Tinggi.mp3 | 5.1 | all rights reserved | third_party | `1UtH82rtWT90PRQ1r40_J66ctGxe_zGwk` |  |
| peterpan-bintang-di-surga/04 Di Belakangku.mp3 | 7.4 | all rights reserved | third_party | `1fWNzJksHQgh6X3gq8PxqqhTpMgcl_UpL` |  |
| peterpan-bintang-di-surga/05 Ku Katakan Dengan Indah.mp3 | 8.3 | all rights reserved | third_party | `1VFWGQ5drxMaX8cqSrl8TYonWyK3DMEwX` |  |
| peterpan-bintang-di-surga/06 2DSD.mp3 | 5.3 | all rights reserved | third_party | `1c_2gDgw2YMKDHPBsONcvWspA4ENDSNlf` |  |
| peterpan-bintang-di-surga/07 Diatas Normal.mp3 | 5.3 | all rights reserved | third_party | `1snnSALKe-nv1nSTZVpXTeJjqV7aaWRVb` |  |
| peterpan-bintang-di-surga/08 Aku.mp3 | 4.4 | all rights reserved | third_party | `1ecCz1q1OccXbWy7C7XbmGx31Mo5FxuDj` |  |
| peterpan-bintang-di-surga/09 Masa Lalu Tertinggal.mp3 | 6.0 | all rights reserved | third_party | `1IKuATAI-JZKAHK14HQhbGoJaaz4eeX9M` |  |
| peterpan-bintang-di-surga/10 Bintang Di Surga.mp3 | 7.3 | all rights reserved | third_party | `1W5N2YHbz-rB1k2k4X0SAV7idNQrBFQIm` |  |

</details>

**auboutdufil-archives, per artist.** These are leans, all unverified:
- Probably CC-BY: Broke For Free, Otto Halmén (his album is titled *Otto's Creative Commons Tracks*), Philipp Weigl, Meydän, Darren Curtis, Creo and Kai Engel.
- Probably BY-NC-SA: Dexter Britain.
- Everyone else: unknown variant.
- The Monplaisir CC0 call rests on the artist's catalogue-wide CC0 practice and the album title. It is the only collection I'd mark `none`.

**Draft 2 targets.**
- Verify each placed CC track's variant on its release page, and replace `license_check` with the real licence and credit.
- Audition the numbered Monplaisir tracks and the ecaclv2 collage before committing rows `vol4_xerox_hum`, `vol4_machine_hum` and `vol4_photocopier_drone`.
- Decide whether the 20 Whispers episodes and Vol 2's silent run get named onto tracks; that is a catalog change.

## 9. Round 2 (2026-12-18, pass 765): the new albums and the beds

New in `public domain and creative commons tunes` (41 files + 2): `jamendo-638723` Felted Classics (10, felt
piano), `jamendo-176235` Oilboy's Aftersun (9, funk / beat instrumentals; "A love bizarre (Instrumental)" is a
cover — skipped), `jamendo-194093` Come Taste The Misery (5, goth rock), `jamendo-013681` (17 untitled
"01.mp3"…"17.mp3": names needed before use), and `Disc 02/` The Bends + Like Spinning Plates (Radiohead, all
rights reserved). Jamendo is Creative Commons, variant per release (BY / BY-SA / BY-NC / BY-NC-ND …):
`license_check` until each release page is read.

The beds (new catalog tracks for scenes no track named; `catalog_new` in `pd_cc_placements.json`, registered by
`godot/tools/audio/add_pd_beds.py`). Chosen without listening — audition and swap:

| catalog id | title | scenes | file | flag | confidence |
|---|---|---|---|---|---|
| `vol1_pd_crossroads_cards` | Crossroads · Bookends | 4 | Relaxing In The Hammock — Glaciaere | license_check | medium |
| `vol1_pd_sitting_hour` | The Sitting Hour | 2 | Elf Magic! — Wisp | license_check | low |
| `vol1_pd_wear_my_ink` | Wear My Ink | 1 | Just One More Minute of Us — Felted Classics | license_check | medium |
| `vol1_pd_drugstore` | Kingdom of Cheap Fluorescents | 2 | Free To Use 9 — Monplaisir | none | low |
| `vol1_pd_black_lodge` | Black Lodge | 2 | Dim The Lights — Come Taste The Misery | license_check | low |
| `vol1_pd_proposition` | This Fine Afternoon | 2 | Put it here — Oilboy's Aftersun | license_check | low |
| `vol1_pd_lifelines` | Lifelines | 2 | Orbs — grave-house (artist unknown) | license_check | low |
| `vol2_pd_leaving_briar_falls` | Leaving Briar Falls | 1 | Please, Stay a Little Longer — Felted Classics | license_check | medium |
| `vol2_pd_frank` | The Pull of the Moon | 1 | The Sea, and I. — Wisp | license_check | low |
| `vol2_pd_drift_wood` | Drift Wood · The Strips | 1 | Free To Use 3 — Monplaisir | none | low |
| `vol2_pd_small_mercy` | A Small Mercy | 3 | The Loneliness of an Empty Room — Felted Classics | license_check | medium |
| `vol3_pd_southbound` | Southbound | 3 | Everything I Wanted to Say — Felted Classics | license_check | medium |
| `vol3_pd_yellow_card` | The Catwalks | 1 | The Ghost of Your Footsteps — Felted Classics | license_check | medium |
| `vol3_pd_dabney_afternoon` | Dabney House, Afternoon | 2 | Open Sesame — Oilboy's Aftersun | license_check | low |
| `vol3_pd_caltech_night` | Psychophysics | 2 | Correlation — Branch Immersion | license_check | low |
| `vol3_pd_red_dust` | Red | 1 | Fury Road — grave-house (artist unknown) | license_check | medium |
| `vol3_pd_bay_seven` | Cycle Four Hundred and Twelve | 3 | Reset — Jaunter | license_check | low |
| `vol4_pd_drawer_pitches` | Oneironautics Inc. | 7 | Free To Use 1 — Monplaisir | none | low |
| `vol4_pd_drawer_stories` | Things That Never Were | 3 | Brown Books — Wisp | license_check | low |
| `vol4_pd_verse` | Loose Pages · Verse | 9 | Free To Use 12 — Monplaisir | none | low |
| `vol4_pd_darkroom` | Retinal Burn (Darkroom) | 3 | Arc Of Lens — Wisp | license_check | low |
| `vol4_pd_posts` | Scraps · The Posts | 5 | Free To Use 2 — Monplaisir | none | low |
| `vol4_pd_crackle_and_static` | Crackle and Static | 3 | Resilience — Absconse | license_check | low |
| `vol4_pd_weep_issue_six` | Weep (For the Future!) | 1 | Exquisite Corpse Audio Chain Letter 107 — various (Exquisite Corpse Audio Chain Letter, vol. 2) | license_check | low |
| `vol4_pd_casper_wall` | You Got a Tag? | 3 | Bonus beats part 99 — Oilboy's Aftersun | license_check | medium |
| `vol5_pd_very_bad_idea` | A Very Bad Idea | 3 | Picatrix — Wisp | license_check | low |
| `vol5_pd_in_flux` | In/Flux | 1 | 11 Years Old — Wisp | license_check | low |
| `vol5_pd_iris` | Iris, 1964 | 3 | Written in Dust, Not in Ink — Felted Classics | license_check | medium |
| `vol5_pd_backyard_dogs` | The Backyard Dogs | 1 | Bring back tha funk — Oilboy's Aftersun | license_check | low |
| `vol5_pd_autumn_crop` | The Autumn Crop | 2 | Harvesting Sunlight — Wisp | license_check | low |
| `vol5_pd_still_here` | Still Here | 2 | I'm Still Here, If You Care — Felted Classics | license_check | medium |
| `vol5_pd_writ_fer_rain` | Writ Fer Rain | 2 | The Rain Behind Your Smile — Felted Classics | license_check | medium |
| `vol5_pd_visitation` | A Place Where We Still Exist | 2 | A Place Where We Still Exist — Felted Classics | license_check | high |
| `vol5_pd_milk_and_honey` | Land of Milk & Honey | 1 | Self Check — Oilboy's Aftersun | license_check | low |
| `vol5_pd_one_hundred_places` | One Hundred Places | 2 | Myriad — Wisp | license_check | low |
| `vol5_pd_sisters_wyrd` | Sisters Wyrd | 1 | Andante in re minore — Damiano Baldoni | license_check | medium |

Also placed: `vol7_werner_theme` ← Felted Classics, "The Art of Letting Go Slowly" (license_check).

## 10. Round 3 (2026-12-18, pass 769): 610 files, replacements and second tracks

33 new folders under `public domain and creative commons tunes` (Mixgalaxy MIXG007/010/032; Marilyn Roxie, three
albums; Mystified; Natural Snow Buildings, *Aldebaran*; brevyn, *Short Circuits*; Monplaisir, *Un jour je saurai*
(CC0); gt390/gt458/gt536 and siro463 netlabel releases; *The Left Hand Of Darkness*, *My Vision In The Bush Of
Ghosts*, *A Flame Was Behind The Mountain*, O2 Label *Inner World*, rrrrrose azerty, Weakling, Grown-Ups (IA
uploads); a 70s disco set and Ralph Towner's *Old Friends, New Friends* (commercial, third_party); a raw LP of
standards; a punk compilation and a comedy set (excluded)). Chosen without listening — audition and swap:

| kind | catalog id | file | flag | confidence |
|---|---|---|---|---|
| replace | `vol2_scumm_adlib` | Hidden Area — brevyn | license_check | medium |
| replace | `vol3_projector_hum` | Snowtape — Marilyn Roxie | license_check | low |
| replace | `vol3_backyard_night` | Out in the Moonlight — Marilyn Roxie | license_check | medium |
| replace | `vol3_coast_radio` | Drift Along-Distortion — Marilyn Roxie | license_check | medium |
| replace | `vol5_whispers_theme` | Into the Mist — brevyn | license_check | medium |
| replace | `vol5_prelude_low_bar` | Low And Slow — unknown (Low And Slow LP) | license_check | low |
| replace | `vol4_cabin_hum` | retiens mon souffle — Monplaisir | none | medium |
| replace | `vol4_city_pulse` | Paranoia — Mystified | license_check | medium |
| replace | `vol1_pd_sitting_hour` | Potion I — Marilyn Roxie | license_check | low |
| replace | `vol1_pd_black_lodge` | Silent Nightmare — Sister Soleil | license_check | low |
| replace | `vol1_pd_lifelines` | The Summer Land — Natural Snow Buildings | license_check | medium |
| replace | `vol2_pd_frank` | Seagull Room — Marilyn Roxie | license_check | medium |
| replace | `vol3_pd_bay_seven` | conclure n’est pas un jeu — Monplaisir | none | low |
| replace | `vol4_pd_drawer_stories` | From Nowhere Into Where — unknown (The Left Hand Of Darkness) | license_check | low |
| replace | `vol4_pd_darkroom` | Micrographia — unknown (The Left Hand Of Darkness) | license_check | medium |
| replace | `vol4_pd_crackle_and_static` | Secret Tapes 4 — Mystified | license_check | medium |
| replace | `vol5_pd_very_bad_idea` | tout ça me perdra — Monplaisir | none | low |
| replace | `vol5_pd_one_hundred_places` | dot dot dot nothing happens dot dot dot — rrrrrose azerty | license_check | low |
| new beds | `vol1_pd_trap_afternoon` | Chocobeat — Zipp | license_check | low |
| new beds | `vol1_pd_joan_dressing` | perdu·e entre tes corps — Monplaisir | none | low |
| new beds | `vol3_pd_long_goodbye` | tu étais là quand on s'est séparé·e·s; tu as vu dans le reflet de ses larmes — Monplaisir | none | medium |
| new beds | `vol3_pd_carrier_wave` | SSB 1120 — Mystified | license_check | medium |
| new beds | `vol3_pd_dance_band_ghosts` | Footloose — Dog On Springs feat. Paul Whiteman | license_check | low |
| new beds | `vol3_pd_lake_house` | Aquecido — Yokandesh | license_check | low |
| new beds | `vol3_pd_nick_echo` | un triste écho trop juste — Monplaisir | none | low |
| new beds | `vol3_pd_earthman_drafts` | Jupiter Rising — PiXtar | license_check | low |
| new beds | `vol4_pd_daily_dozen` | Daily Dozen — Astat | license_check | low |
| new beds | `vol4_pd_beach_cove` | The Cove — Marilyn Roxie | license_check | medium |
| new beds | `vol4_pd_coming_days` | The Shock Of Coming Days — Mystified | license_check | medium |
| new beds | `vol5_pd_in_flux_hallway` | Off Into the World — brevyn | license_check | low |
| new beds | `vol5_pd_porch_lounge` | Olive, the Lounge cat — Marilyn Roxie | license_check | low |
| fill | `vol3_eight_track_twang` | Love Me Tender — unknown (Low And Slow LP) | license_check | low |

## 11. Round 4 (2026-12-25): the score of Volumes 5, 6 and 7

The user: "I'd like the new temp tracks and expanded soundtrack for vol 5-7 to be ready for the morning using the
google drive cc tracks." and "fill holes of style, tone, and fit where appropriate." and "I want pretty music, too
that hits a chord." Draft 1. Chosen by measuring (tempo, key, loudness, spectrum), not by ear: audition and swap.

**Licences** (each read on the album's Internet Archive or Free Music Archive page, or in the files' own tags):

- Short Circuits (2020), CC BY 4.0 on its Internet Archive page (Brevyn): 28
- Selected Recordings 2005 - 2007, CC BY 3.0 on its Internet Archive page (Marilyn Roxie): 26
- Fandorin Projet 2 (GT390, 2012), CC0 on its Internet Archive page (4.09, Galactic1, Mugwump, Mystified, Oldboy Melody, Postmeshische, Sean Derrick Cooper Marquardt, The Finer Points Of Sadism, The Human Kind, Topi Reta, Toxic Chicken, Vziel Projet vs Dylan Houser, X-zlif, Xtremlawyer): 18
- New Limerent Object (2009), CC BY 3.0 on its Internet Archive page (Marilyn Roxie): 10
- The Best of the Beginning (2008), CC BY 3.0 on its Internet Archive page (Marilyn Roxie): 9
- Ghosts I-IV (2008), released under CC BY-NC-SA (Nine Inch Nails): 8
- Wake Up, CC BY-SA 3.0 on its Free Music Archive page (The Kyoto Connection): 8
- rj001, CC BY 3.0 in the files' own tags (Bordo): 8
- Experiments at the Edge of Time (Musictrade MT007, 2006), CC BY 2.5 on its Internet Archive page (Softspace): 7
- Free To Use (2017), CC0 on its Internet Archive page (Monplaisir): 6
- My Vision In The Bush Of Ghosts (2021), CC BY-SA 4.0 on its Internet Archive page; built from Brian Eno and David Byrne's released parts, so check before a release (Mystified): 6
- Secret Ops (treetrunk 338, 2016), public domain on its Internet Archive page (Mystified): 5
- Pagans (Musictrade MT028, 2010), CC BY 3.0 in the files' own tags (Cvijaxo): 5
- The Wave My Heart Cannot Take (2021), CC0 on its Internet Archive page (Rrrrrose Azerty): 5
- The Installment (Blue Harvest, 2011), CC BY-NC-SA 3.0 on its Internet Archive page (Nickolai): 4
- A Flame Was Behind The Mountain (treetrunk 766, 2022), public domain on its Internet Archive page (Thomas Park (DJ Frankenstone)): 4
- Un jour je saurai (2019), CC0 (Monplaisir): 3
- Footage / East (Yarn Audio YARN014, 2015), CC BY in the files' own tags (Chump Change): 2
- This Silent Bloody Night (2008), CC BY 3.0 in the files' own tags (Lo-fi is sci-fi): 2
- Nothing to lose (Jamendo, 2018), CC BY 3.0 in the file's own tags (Oilboy's Aftersun): 1
- With Trains And Bones (GT458, 2012), CC0 on its Internet Archive page (Steam Flow): 1
- field recording, woods near Burlats, France, 2026, public domain on its Internet Archive page (Kaoss012 (radio aporee)): 1

The non-commercial ones (Nine Inch Nails, Nickolai, and Fosel in Volume 4) are flagged `license_check` and must be replaced before the game is sold; share-alike is flagged too.
Left out: Natural Snow Buildings and *Inner World 11* (no derivatives), Pier Solar (a commercial game's score), 1984, Noisesurfer, Wisp and Le Sang des Hommes (no licence found).

| catalog id | in the player | file | licence | flag |
|---|---|---|---|---|
| `vol5_pd_in_flux_hallway` | In/Flux (Prelude) · Second Reel | Off Into the World — brevyn | CC BY 4.0 | none |
| `vol5_pd_riverboat_sign` | Open 24 Hours | Riverboat — Brevyn | CC BY 4.0 | none |
| `vol5_pd_b_flat_dirge` | A B-Flat Dirge | In the Basement (At Night) — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_walls_are_thin` | The Walls Are Thin | Lost In Prehistory — Mystified | CC0 1.0 | none |
| `vol5_pd_paper_flower` | Something Like a Flower | Something, Softly — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_rattling_bones` | Coalesced from the Shadows | Rattling Bones — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_restless` | The Demons Are Restless | Secret Tapes 9 — Mystified | Public Domain Mark 1.0 | none |
| `vol5_pd_luminous_bruise` | A Kind of Luminous Bruise | Potion II — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_way_down` | How to Fly on the Way Down | (Re)Discovery II — Brevyn | CC BY 4.0 | none |
| `vol5_pd_booth_six_song` | The Song from Booth Six | Cafe in Paris — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_something_starting` | Something Is Starting | Turning 'Round — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_fool_took_his` | The Fool, Listening | Mountain — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_god_of_rust` | A God of Rust | 2 Ghosts I — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol5_pd_kingdom_floor` | The Kingdom Covered the Floor | Space Jungles — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_ninety_three_seven` | Ninety-Three Point Seven Percent | 6 Ghosts I — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol5_pd_gods_eye` | God's-Eye View | Yomi — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_also_lonely` | It Was Also Lonely | Moon — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_impossible_weight` | Impossible Weight | 13 Ghosts II — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol5_pd_tempting_the_void` | Tempting the Void | 18 Ghosts II — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol5_pd_soldered_on` | The Magician Soldered On | 36 Ghosts IV — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol6_pd_harmony` | The Harmony Is Aspirational | Clockwork Horse — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_missing_step` | A Step Missing in the Dark | Shh! — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_not_there` | Diego Ramos Is Not | Free To Use 4 — Monplaisir | CC0 1.0 | none |
| `vol6_pd_waiting_words` | Waiting for the Words | Hachiko (The Faithful Dog) — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol6_pd_you_have_to_wait` | You Have to Wait | Dripping Faucet — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_lists` | Lists Are the Only Way I Can Think | Indigo — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_what_i_know` | What I Know | Free To Use 10 — Monplaisir | CC0 1.0 | none |
| `vol6_pd_bruise` | The Color of a Bruise | Overshadowed — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_give_me_the_week` | Give Me the Week | West — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_buzz` | Buzz Is Not Fine | Batteries (Recharge) — Brevyn | CC BY 4.0 | none |
| `vol6_pd_man_at_cooler` | The Man at the Cooler | Tumble Out — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_not_his_problem` | Not His Problem | Happy Trails! - Intro — Brevyn | CC BY 4.0 | none |
| `vol6_pd_mural` | The Mural on Linden | Hyperion — Galactic1 | CC0 1.0 | none |
| `vol6_pd_shortwave` | 1776 kHz | track 14681419.3 — Mystified | CC BY-SA 4.0 | license_check |
| `vol6_pd_keep_noticing` | Keep Noticing | Free To Use 6 — Monplaisir | CC0 1.0 | none |
| `vol6_pd_ordinary_day` | An Ordinary Day in Front of Her Father | The Shogun's Plans — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_find_you` | I'm Going to Find You | les crocs de glaces caressent le grain de ma peau — Monplaisir | CC0 1.0 | none |
| `vol6_pd_hum_holds` | The Hum, Everywhere, Holds | Masking — Mystified | Public Domain Mark 1.0 | none |
| `vol6_pd_friend_of_friend` | The Friend of the Friend | Raqs Sharqi — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_quiet_type` | The Quiet Type | Pachyderm Road — Brevyn | CC BY 4.0 | none |
| `vol6_pd_big_thing` | It's Not a Big Thing. It's a Big Thing. | Another Sad Moment — Toxic Chicken | CC0 1.0 | none |
| `vol6_pd_negatives` | The Negatives Don't Have the People | Friggjar Rockr — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_borges_section` | The Borges Section | Rue Mariette — Cvijaxo | CC BY 3.0 | none |
| `vol6_pd_she_pedals` | She Pedals | Birds — Brevyn | CC BY 4.0 | none |
| `vol6_pd_period` | A Period Means You're in Trouble | River — Brevyn | CC BY 4.0 | none |
| `vol6_pd_done_pretending` | Done Pretending | Voyage III - The Space Between Us — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol6_pd_who_starts` | Nobody Knows Who's Supposed to Start | Free To Use 5 — Monplaisir | CC0 1.0 | none |
| `vol6_pd_nobodys_cat` | Nobody's Cat | Atnm (About That Cat) — X-zlif | CC0 1.0 | none |
| `vol6_pd_static` | Static on the Line | Radar Jam — Mystified | Public Domain Mark 1.0 | none |
| `vol6_pd_triumvirate` | Triumvirate. Correct. Try Again. | The Tower — Brevyn | CC BY 4.0 | none |
| `vol6_pd_one_who_asks` | The One Who Asks | Pharaoh — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_dr_nakamura` | Save It Under Dr. Nakamura | Credits Theme — Brevyn | CC BY 4.0 | none |
| `vol6_pd_grid_failure` | Grid Failure | Dewiacje — Bordo | CC BY 3.0 | none |
| `vol6_pd_green_pickup` | The Green Pickup | Temple — Brevyn | CC BY 4.0 | none |
| `vol6_pd_sixty_seconds` | Sixty Seconds. Fifty-Nine. | Cleanup — Brevyn | CC BY 4.0 | none |
| `vol6_pd_nine_minutes` | Nine Minutes | Demented Daze — Brevyn | CC BY 4.0 | none |
| `vol6_pd_took_so_long` | Sorry It Took So Long | Voyage I - Waterfall — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol6_pd_still_warm` | It's Still Warm | une fleur pour recouvrir mon corps — Monplaisir | CC0 1.0 | none |
| `vol6_pd_butterfly_leaves` | The Butterfly Leaves | Seaside Marketplace — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_boat_ramp` | The Boat Ramp | Sundown — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_courtroom` | Courtroom 4 | Gregorian — X-zlif | CC0 1.0 | none |
| `vol6_pd_bulb_hums` | The Bulb Hums | The Radiant Child (First Act: The Awaking Assiduous Awareness) — Sean Derrick Cooper Marquardt | CC0 1.0 | none |
| `vol6_pd_centro` | Ambient Music | Eat the beat — Oilboy's Aftersun | CC BY 3.0 | none |
| `vol6_pd_smear` | Not-Nothing | Arabian Prince — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_still_life` | The Only BT in the Car | In The Sky — Xtremlawyer | CC0 1.0 | none |
| `vol6_pd_extra_sauce` | Extra Sauce | Back To The Flower Power — Topi Reta | CC0 1.0 | none |
| `vol6_pd_four_eleven` | Four Eleven | True Story - Forest Path — Cvijaxo | CC BY 3.0 | none |
| `vol6_pd_friday_table` | The Four-Thirty Table | The Music In You — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol6_pd_say_her_name` | You Said It Today | un drapeau fait de jupons — Monplaisir | CC0 1.0 | none |
| `vol6_pd_cosmic_saturday` | I'm Not Bragging | Up a Tree — Brevyn | CC BY 4.0 | none |
| `vol6_pd_the_staying` | The Staying | Ordinary Snake (Instrumental) — Cvijaxo | CC BY 3.0 | none |
| `vol6_pd_two_a_days` | Two-a-Days | Hunt for Success — Brevyn | CC BY 4.0 | none |
| `vol6_pd_missing_bolt` | The Rack with the Missing Bolt | Birds And Tigers — Xtremlawyer | CC0 1.0 | none |
| `vol6_pd_ordinary_thing` | The First Ordinary Thing | Credits Rolling — Marilyn Roxie | CC BY 3.0 | none |
| `vol6_pd_so_open` | He Is So Open | Finale — Brevyn | CC BY 4.0 | none |
| `vol6_pd_red_peugeot` | The Red Peugeot | Table-talk 1882 — 4.09 | CC0 1.0 | none |
| `vol6_pd_one_twenty` | So This Is the Help I Can Give | Frozen Lake — Brevyn | CC BY 4.0 | none |
| `vol6_pd_every_third_beat` | Every Third Beat | East (feat. Deserved) — Chump Change | CC BY 3.0 | none |
| `vol6_pd_here_we_are` | Here We Are Anyway | Niepamiętany — Bordo | CC BY 3.0 | none |
| `vol6_pd_just_folding` | I Was Just Folding the Cardboard | Free To Use 8 — Monplaisir | CC0 1.0 | none |
| `vol6_pd_one_day_left` | One Day Left | Raindrop — Brevyn | CC BY 4.0 | none |
| `vol5_pd_option_c` | The Comforting Void | Reveal the Magic — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol5_pd_mirror_shard` | A Dozen Elicias | Fairy Music Box — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_casserole` | Casserole? | Free To Use 7 — Monplaisir | CC0 1.0 | none |
| `vol5_pd_he_waved` | He Waved | Mountain View — Brevyn | CC BY 4.0 | none |
| `vol5_pd_static_cling` | Labels Were Just Static Cling | Different But Equivalent — Oldboy Melody | CC0 1.0 | none |
| `vol5_pd_who_am_i` | Who Am I. Where Is My Father. | Ghost In The Shell — Xtremlawyer | CC0 1.0 | none |
| `vol5_pd_two_heartbeats` | Two Heartbeats. Maybe Three. | (Re)Discovery — Brevyn | CC BY 4.0 | none |
| `vol5_pd_where_were_going` | I Know Where We're Going | Tiger Lotus — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_helm_of_nothing` | At the Helm of Nothing | Entering the Citadel — Brevyn | CC BY 4.0 | none |
| `vol5_pd_calling_card` | Time's Calling Card | Sad Ballad — Mugwump | CC0 1.0 | none |
| `vol5_pd_fear_of_him` | The Fear of Him Was the Point | track 16933748.27 — Mystified | CC BY-SA 4.0 | license_check |
| `vol5_pd_tight_smiles` | Tight Smiles and Too Much Hairspray | Smiling Eyes — Softspace | CC BY 2.5 | none |
| `vol5_pd_hollandaise` | Its Own Special Circle of Hell | Asia — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_two_speeds` | Gone and About to Be Gone | Footage (feat. Deserved) — Chump Change | CC BY 3.0 | none |
| `vol5_pd_wildcard` | The Wildcard | Run — Kai Engel | CC BY 3.0 | none |
| `vol5_pd_witness_tired` | Witness-Tired | A Quiet Kind of Sadness — Felted Classics | CC BY 3.0 | none |
| `vol5_pd_straight_enough` | It's Straight Enough | track 16933748.6 — Mystified | CC BY-SA 4.0 | license_check |
| `vol5_pd_option_four` | Option Four | track 14681419.12 — Mystified | CC BY-SA 4.0 | license_check |
| `vol5_pd_operated` | I Am the Operated | track 40531585.9 — Mystified | CC BY-SA 4.0 | license_check |
| `vol5_pd_gutter_saints` | The One He Played for No Audience | Budyń — Bordo | CC BY 3.0 | none |
| `vol5_pd_the_score` | The Score | Psy — Bordo | CC BY 3.0 | none |
| `vol5_pd_ouroboros` | A Picture of Itself Eating Itself | Phase IV — lo-fi is sci-fi | CC BY 3.0 | none |
| `vol5_pd_letter_to_j` | Tell Maya I Think About Her | 1 Ghosts I — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol5_pd_library_of_decay` | The Crow Had No Name | Noah's Raven — Cvijaxo | CC BY 3.0 | none |
| `vol5_pd_chalk_verses` | I Am Only Beginning to Learn, to Read | Off Her Lips — Softspace | CC BY 2.5 | none |
| `vol5_pd_void_breathes` | The Void Breathed Up | Shadowed Forest — Softspace | CC BY 2.5 | none |
| `vol5_pd_cork_hat` | The Figure in the Cork Hat | Frog Eats Mouse (Feline Persuasion) — The Finer Points Of Sadism | CC0 1.0 | none |
| `vol5_pd_pink_one` | Pink One | West Forest (Bit Version) — Brevyn | CC BY 4.0 | none |
| `vol5_pd_temple_to_control` | A Temple to Control | Clouds Cast Shadows — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_the_wheel` | The Wheel Is Simply the Wheel | Battleground — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_kind_of_contract` | It's Not That Kind of Contract | Temple II — Brevyn | CC BY 4.0 | none |
| `vol5_pd_the_painter` | Three-Eleven AM | Guru — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_kerning` | Still Wrong | Climbing the Citadel — Brevyn | CC BY 4.0 | none |
| `vol5_pd_corporate_idol` | The Perfect Shade of Millennial Pink | M110 — Galactic1 | CC0 1.0 | none |
| `vol5_pd_older_weather` | Weather Belonging to the Older System | Contemplation — Softspace | CC BY 2.5 | none |
| `vol5_pd_step_stool` | Slightly Above the Right Shoulder | Ume No Kaori (feat. Sunawai) — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol5_pd_do_it_twice` | We'll Do It Twice | Arabian Princess — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_needle_kissed` | The Needle Kissed Anyway | UFO 1 (Mister Vapor Remix) — Mystified | Public Domain Mark 1.0 | none |
| `vol5_pd_white_rose` | Well. There You Are. | Summer Longings — Softspace | CC BY 2.5 | none |
| `vol5_pd_two_presences` | Is One of You Henry, After All | Improvised One — Softspace | CC BY 2.5 | none |
| `vol5_pd_narwhal` | The Narwhal Mug | In Cities — Cvijaxo | CC BY 3.0 | none |
| `vol5_pd_twelve_minutes` | I Want a Croissant | Back in Arabia — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_chair_down` | The Chair Had to Come Down | The Calm Before The Storm — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol5_pd_take_two` | Take Two | Voyage II - Satori — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol5_pd_begun_planting` | She Had, on Waking, Begun Planting | Regrowth — Brevyn | CC BY 4.0 | none |
| `vol5_pd_azrael` | The Mail Was Received | Final Boss — Marilyn Roxie | CC BY 3.0 | none |
| `vol5_pd_displaced_dreamers` | From a Chorus of Displaced Dreamers | track 30318078.16 — Mystified | CC BY-SA 4.0 | license_check |
| `vol5_pd_stars_collapsing` | The Sound of Stars Collapsing | Luminous Blue Variables — Postmeshische | CC0 1.0 | none |
| `vol5_pd_tem_waiting` | She Was, Without Yet Knowing It, Waiting | Glacier — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_rain_and_i` | The Rain and I Have Been Having a Conversation | Wypada tylko ładnie grać — Bordo | CC BY 3.0 | none |
| `vol7_pd_thing_again` | I Want It to Be a Thing Again | And There I Was — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_underpaintings` | Eleven Underpaintings | Take It (Interlude) — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_hot_chocolate` | Hot-Chocolate Wren | Apricot — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
| `vol7_pd_the_patch` | The Patch | Fandorin — The Human Kind | CC0 1.0 | none |
| `vol7_pd_one_repair` | This Is Going to Take Me About an Hour | Moment Many Insects — Thomas Park (DJ Frankenstone) | Public Domain Mark 1.0 | none |
| `vol7_pd_just_a_favor` | Doesn't Matter. Just Doing a Favor. | Silent Night, Bloody Night — lo-fi is sci-fi | CC BY 3.0 | none |
| `vol7_pd_anything_of_mine` | Don't Eat Anything of Mine | Pork Chops — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
| `vol7_pd_chillwave` | ChillWave Video | Manhattans — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
| `vol7_pd_four_in_the_morning` | Four in the Morning, March '94 | childhood memories are stupid trauma fuel — Rrrrrose Azerty | CC0 1.0 | none |
| `vol7_pd_yellow_slicker` | Yellow Slicker | Electronic Angel — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_the_margery` | The Margery | HMS — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_path_is_breath` | The Path Is the Breath | Approaching Lilies Breath — Thomas Park (DJ Frankenstone) | Public Domain Mark 1.0 | none |
| `vol7_pd_being_walked` | The Corridors Know They're Being Walked | Dead Secret — Steam Flow | CC0 1.0 | none |
| `vol7_pd_like_a_while` | I've Been Waiting. Like, a While. | Elemental Duel — Brevyn | CC BY 4.0 | none |
| `vol7_pd_warm_since_july` | Warm Since the Second Week of July | Nearer (Interlude) — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_the_count` | A Count of Brushstrokes | Complete Thought — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_the_shores` | The Second Stack from the Headland | The Shores — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_two_crossings` | Two Creek Crossings | Koniec okupacji — Bordo | CC BY 3.0 | none |
| `vol7_pd_your_glad` | That's Your Glad | Przemocny — Bordo | CC BY 3.0 | none |
| `vol7_pd_the_cat` | The Cat Just Got Called the Cat | Lag-time — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
| `vol7_pd_sunday_dawn` | The Brioche Is for the Listening | Sun — Softspace | CC BY 2.5 | none |
| `vol7_pd_third_watcher` | Who Did You Think Was Refilling Them, Honey? | Accomplished Before Sunset — Thomas Park (DJ Frankenstone) | Public Domain Mark 1.0 | none |
| `vol7_pd_three_hundred_loaves` | The Bread Has Been the Signal | i am the spider on the ceiling — Rrrrrose Azerty | CC0 1.0 | none |
| `vol7_pd_second_pool` | Thirty-Eight Times | 28 Ghosts IV — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol7_pd_rake_the_gravel` | Somebody's Been Keeping House for a Dead Man | Toppling Floors — Brevyn | CC BY 4.0 | none |
| `vol7_pd_south_window` | Dean Alone at the South Window | feel like i'm high on stain remover, again — Rrrrrose Azerty | CC0 1.0 | none |
| `vol7_pd_god_commute` | We Watched a God Commute | 感嘆符 (!) — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_thimble` | A Bell the Size of a Thimble | Idea leuconoe — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_empty_sky` | Remarked on the Empty Sky | Only Second Then — Thomas Park (DJ Frankenstone) | Public Domain Mark 1.0 | none |
| `vol7_pd_the_managing` | She Was Replaying What She Had Said | Exploding Head Revelation — Rrrrrose Azerty | CC0 1.0 | none |
| `vol7_pd_ferret_says` | First Time It Talked | The Man Of Tulips (pop version) — Vziel Projet vs Dylan Houser | CC0 1.0 | none |
| `vol7_pd_code_tuesday` | Code Tuesday | Dodge — Brevyn | CC BY 4.0 | none |
| `vol7_pd_turned_itself_on` | The Radio Turned Itself On | Old Tape Noise — Mystified | Public Domain Mark 1.0 | none |
| `vol7_pd_seven_and_a_half` | Seven and a Half Arms | Den of Stars — Marilyn Roxie | CC BY 3.0 | none |
| `vol7_pd_forty_one_years` | I'm Sorry It Took Me Forty-One Years | 12 Ghosts II — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol7_pd_small_things` | The Small Things the Town Was Doing | Różowy — Bordo | CC BY 3.0 | none |
| `vol7_pd_first_station` | He Was on a Path | Birdsong in the woods, Sidobre — kaoss012 (radio aporee) | Public Domain Mark 1.0 | none |
| `vol7_pd_thirty_eight` | For Finn, from the Crow | i need to focus this problem needs to be solved — Rrrrrose Azerty | CC0 1.0 | none |

## 12. Round 5 (2026-12-25): SCUMM and Por Puesto

The user: "tracks from my google drive for placeholder for SCUMM and por puesto with track art and the lore liner notes and such."
and "the tracks should pull from both chapters and major characters." Shown as a list first; the answer was "Add all 80". Draft 1.

40 for each volume: 29 for the chapters (every scene of Volumes 8 and 9 has one) and 11 character themes. Chosen by measuring,
not by ear: audition and swap. No score cue sheets were written for these volumes; the tracks are the player's and the chapter shuffle's.

- Non-commercial, to replace before a sale: 31. Share-alike: 5. All flagged `license_check`.
- Taken to be the user's own and **not confirmed** (artist "Andy (to confirm)", flagged too): `vol8_pd_carried_up`, `vol8_pd_no_such_key`, `vol8_pd_made_woman`, `vol8_pd_aria_theme`, `vol8_pd_dickens_theme`, `vol8_pd_arthur_theme`, `vol8_pd_dreamer_theme`.
- Four of the SCUMM loops are WAVs with a second WAV header inside the sound; `music_pd_pull.py` keeps the inner file, so there is no tick on the loop.
- Art: the scene's own painting, `assets/backgrounds/<name>.jpg`, else its original `assets/concept/meshy/<name>/front.png` (both from the Drive; neither is in the repo).

**Next to the 54 open slots** on `claude/mythology-game-fiction-ji1t2g` (`add_volume_tracks.py`: score notes for music still to be made, no audio):
those are the user's own score to come, these are placeholders to hear now, and both can stand in the player. To keep a later merge clean, the four
ids both drafts used are `vol8_pd_dickens_theme`, `vol8_pd_esther_theme`, `vol8_pd_wagner_theme` and `vol9_pd_torso_theme` here, and two titles
are "Crab Claw Chaos · The Cabinet" and "Who Paid for the Road · One Night Only". After the merge, run `add_pd_beds.py` and `music_liner_notes.py` again.

| catalog id | in the player | file | licence | flag |
|---|---|---|---|---|
| `vol8_pd_small_wood` | Small Wood · The Missing Link | Dim The Lights — Come Taste The Misery | CC BY 3.0 | none |
| `vol8_pd_the_coil` | The Coil | The Source — The Rogue Sources | CC0 1.0 | none |
| `vol8_pd_carried_up` | Carried Up the Hill | Salt on the Line — Andy (to confirm) | Andy's own, to confirm | license_check |
| `vol8_pd_sharp` | Sharp · Third Floor, Under Glass | Wake Up — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol8_pd_thirty_one_keys` | Thirty-One Keys | Msg — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
| `vol8_pd_crab_claw_chaos` | Crab Claw Chaos · The Cabinet | Recharge — Brevyn | CC BY 4.0 | none |
| `vol8_pd_no_such_key` | A Key That Wasn’t There | Cedar Rings and Salt — Andy (to confirm) | Andy's own, to confirm | license_check |
| `vol8_pd_made_woman` | The Made Woman | Shadows of Small Wood — Andy (to confirm) | Andy's own, to confirm | license_check |
| `vol8_pd_ariaster` | Nine in the Morning, in the Fog | Fallen — Cvijaxo | CC BY 3.0 | none |
| `vol8_pd_whistle_at_six` | Ravensway · The Whistle at Six | 11 Ghosts II — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol8_pd_through_the_wall` | Lullabies Through the Wall | This Is My Lullaby For You (live) — Vlad Shegal | CC0 1.0 | none |
| `vol8_pd_first_snow` | Places Set for the Dead | Love Is The Last Vampire — Come Taste The Misery | CC BY 3.0 | none |
| `vol8_pd_the_pour` | The Pour | Paper Pants — Graffiti Mechanism | CC0 1.0 | none |
| `vol8_pd_her_actual_face` | Her Actual Face | 17 Ghosts II — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol8_pd_the_count` | The Count | 5 Ghosts I — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol8_pd_one_tree` | Larkspur Drive · The One Tree | Ricksha — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
| `vol8_pd_freon` | Freon | No Pain No Gain — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol8_pd_ten_past_one` | Booth Six · Ten Past One | Prom Night — Fedorov Mark | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol8_pd_alvarado` | Alvarado Tire & Brake | He's A Cyborg — Hollywood Video Game Kill-bot | CC0 1.0 | none |
| `vol8_pd_fourteen_months` | Fourteen Months | Every Time I Bleed — Come Taste The Misery | CC BY 3.0 | none |
| `vol8_pd_place_at_the_table` | The Place at the Table | Você Aqui (part. Carla Villar) — Yokandesh | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol8_pd_index_everything` | Arcadeum · Index Everything | Con.science Digestion — Matt Builds Character | CC0 1.0 | none |
| `vol8_pd_the_schism` | The Schism | 14 Ghosts II — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol8_pd_index_of_lives` | The Index of Lives | Scena 3 — Bordo | CC BY 4.0 | none |
| `vol8_pd_one_point` | One Point | Transformation Of Consciousness — Evil Karma | CC0 1.0 | none |
| `vol8_pd_dreamer_kneels` | The Dreamer Kneels | 34 Ghosts IV — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol8_pd_the_letter` | The Letter | Don't Be Sad — Igor Leontyev | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol8_pd_goodbyes` | Goodbyes | Then I Believe You — lo-fi is sci-fi | CC BY 3.0 | none |
| `vol8_pd_mind_the_gulls` | Mind the Gulls | track 30318078.0 — Mystified | CC BY-SA 4.0 | license_check |
| `vol8_pd_aria_theme` | Aria · Yellow Raincoat | SCUMM loop 2 — Andy (to confirm) | Andy's own, to confirm | license_check |
| `vol8_pd_dickens_theme` | Dickens · A Bad Year | SCUMM loop 4 — Andy (to confirm) | Andy's own, to confirm | license_check |
| `vol8_pd_esther_theme` | Esther · Overnight | Insomniac — Cvijaxo | CC BY 3.0 | none |
| `vol8_pd_delia_theme` | Delia · Forks Straight | I Want to Change You — lo-fi is sci-fi | CC BY 3.0 | none |
| `vol8_pd_arthur_theme` | Arthur Finch · Plain Wood | SCUMM loop 5 — Andy (to confirm) | Andy's own, to confirm | license_check |
| `vol8_pd_ray_ruth_theme` | Ray & Ruth · Moreau’s House | If You Think I Won't Do This — lo-fi is sci-fi | CC BY 3.0 | none |
| `vol8_pd_analyst_theme` | The Analyst · Observation | Retain Decreed Permission — Thomas Park (DJ Frankenstone) | Public Domain Mark 1.0 | none |
| `vol8_pd_collector_theme` | The Collector · Item One | Tunguska In My Heart (intro) — Marsh Goblins | CC0 1.0 | none |
| `vol8_pd_dreamer_theme` | The Dreamer · Another Ripple | SCUMM loop 6 — Andy (to confirm) | Andy's own, to confirm | license_check |
| `vol8_pd_wagner_theme` | Wagner & Pearl · The Dead Hour | Coffee Break — Zipp | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol8_pd_ilse_theme` | Ilse · Toes to the Wall | Redundancy — Lezet | CC0 1.0 | none |
| `vol9_pd_the_van` | Don Ezequiel’s Van | Bus Driver — Fedorov Mark | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol9_pd_night_fares` | Three Tellings | Ghost Of Love — Come Taste The Misery | CC BY 3.0 | none |
| `vol9_pd_cart_with_one_wheel` | What the Road Carries | Dehumanizing Memorial Of Life — Steam Flow | CC0 1.0 | none |
| `vol9_pd_twenty_third_hook` | Twenty-Two | Red Pink and Blue 2 — Mystified | Public Domain Mark 1.0 | none |
| `vol9_pd_ribbon` | Ribbon | Rutabegga — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
| `vol9_pd_terminal_cielo` | Terminal Cielo | You're Assuming the Gravity Wouldn't Crush You Instantly — lo-fi is sci-fi | CC BY 3.0 | none |
| `vol9_pd_hand_in_the_dust` | The Hand in the Dust | 9 Ghosts I — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol9_pd_one_face` | The Book He Never Bound | Oil on Glass — lo-fi is sci-fi | CC BY 3.0 | none |
| `vol9_pd_first_parade` | The First Parade | Trance of Life — Cvijaxo | CC BY 3.0 | none |
| `vol9_pd_the_window` | The Professor’s Window | 30 Ghosts IV — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol9_pd_low_nest` | Low Nest | Serpent - From The Ground — Cvijaxo | CC BY 3.0 | none |
| `vol9_pd_tree_comes_down` | The Tree Comes Down | Railway To Nowhere — Steam Flow | CC0 1.0 | none |
| `vol9_pd_what_a_bird_sees` | What a Bird Sees | Shine — Cvijaxo | CC BY 3.0 | none |
| `vol9_pd_la_costilla` | La Costilla · The Crew | Turmeric — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
| `vol9_pd_cemetery_of_elevators` | The Cemetery of Elevators | Climbing The Walls (11 Mix) — Richard Wilmer | CC0 1.0 | none |
| `vol9_pd_leche_y_miel` | La Tierra de Leche y Miel | Voando Alto — Yokandesh | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol9_pd_delivery_log` | Delivery Log, Day 1 | Tem Que Sambar — Yokandesh | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol9_pd_three_point_four` | 3.4 kg. 3.4 kg. | 7 Ghosts I — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol9_pd_nesting_dolls` | Nesting Dolls | track 40531585.25 — Mystified | CC BY-SA 4.0 | license_check |
| `vol9_pd_the_apron` | The Apron | Behold The New Design — lo-fi is sci-fi | CC BY 3.0 | none |
| `vol9_pd_ruta_99` | RUTA 99 · Rehearsal, After Close | Stone Dead Ballerina — Come Taste The Misery | CC BY 3.0 | none |
| `vol9_pd_bar_with_no_name` | The Bar With No Name | Um Lugar — Yokandesh | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol9_pd_road_through_the_green` | The Road Through the Green | Forehead Tears Shall — Thomas Park (DJ Frankenstone) | Public Domain Mark 1.0 | none |
| `vol9_pd_who_paid_for_the_road` | Who Paid for the Road · One Night Only | Não Pare — Yokandesh | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol9_pd_touch` | Touch | 25 Ghosts III — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol9_pd_barrio_espejo` | Barrio Espejo | Odna Tisyacha Roz Na Zerkalnom Stole — Yuga_yg | CC0 1.0 | none |
| `vol9_pd_two_seats` | Two Seats to the Coast | Princesa, Rainha — Yokandesh | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol9_pd_page_one` | Page 1. Draft. | Celery — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
| `vol9_pd_cerro_del_ojo` | The Hotel on the Mountain | 22 Ghosts III — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol9_pd_professor_theme` | The Professor · Exact Squares | Retreat — Brevyn | CC BY 4.0 | none |
| `vol9_pd_miriam_theme` | Miriam · See | Geisha — The Kyoto Connection | CC BY-SA 3.0 | license_check |
| `vol9_pd_chupa_theme` | Chupa · The Long Way Round | 15 Ghosts II — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol9_pd_stuttgart_theme` | Stuttgart · Note to Self | Illness Expecation — Pollux | CC0 1.0 | none |
| `vol9_pd_timtam_theme` | Timtam · Named After a Biscuit | Kitty Cat — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
| `vol9_pd_torso_theme` | Torso · Every Payday Is His Birthday | Pour Quoi Royale — Zipp | CC BY-NC 3.0 (non-commercial) | license_check |
| `vol9_pd_maribel_theme` | Maribel · Keeper | 24 Ghosts III — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol9_pd_benavides_theme` | Dra. Benavides · What They Weigh | Serpent — Cvijaxo | CC BY 3.0 | none |
| `vol9_pd_mark_theme` | Mark · No Omissions | 29 Ghosts IV — Nine Inch Nails | CC BY-NC-SA 3.0 US (non-commercial) | license_check |
| `vol9_pd_colectora_theme` | La Colectora · All the Way | Cassava Piece — Chenard Walcker | CC Sampling Plus 1.0 | license_check |
| `vol9_pd_lupe_theme` | Lupe · The Way Other People Breathe | Wild Rice — Nickolai | CC BY-NC-SA 3.0 (non-commercial) | license_check |
