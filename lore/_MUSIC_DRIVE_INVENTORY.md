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
