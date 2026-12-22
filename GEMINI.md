# Channel 2 — Colored 2D Ink Geopolitics Explainer (`GEMINI.md` Single Source of Truth)

All skills, QA agents, and scripts in this repository defer exclusively to this file.

---

## 1. Mission & Formats
Fast, credible, conversational **English geopolitics explainers** in a **Colored 2D Ink Explainer** visual style — bold `#111111` ink outlines + vibrant flat-plus-one-shadow colors (never plain B&W stickmen, never generic dark anime war-rooms) — combining **1 permanent recurring Narrator (`cast/narrator/`)**, **per-video dynamic colored 2D ink cast (`projects/<slug>/cast/`)**, **offline India-accurate colored vector maps with sovereign-safe routes (for routes & locations only)**, **real Playwright-captured article screenshots (`<= 20s` total across the whole video)**, **virtual camera choreography (`focus_target`, `1.0–3.2x`)**, **smooth transitions & diegetic FX**, and **mandatory 3s `360p` `Omni 1.2 Flash` `ai_loop` clips** (`1 take` only, `>= 1` in Shorts `<= 65s` and `>= 2` in long-form `> 65s`, zero real-world leader clips / zero deepfake speech).

- **Main Format (`16:9`, `1920x1080`, 30 fps):** **6–10 minutes** (or up to 15 min for deep dives). Tight chapters — zero course-promo bloat.
- **Companion Shorts (`9:16`, `1080x1920`, 30 fps):** **45–58 seconds** (strictly `< 60s`).

## 2. India Map Sovereignty Rule (HARD BLOCKER)
- **Aksai Chin, Shaksgam Valley, PoK (Azad Kashmir & Gilgit-Baltistan), and Siachen Glacier MUST always appear strictly inside India (`IND`).**
- Offline maps use `data/world_countries_ind_10m.geojson` (Natural Earth India Point-of-View) via `engine/india_map.py` and `engine/map_engine.py` (`style="ink"` default). Never render maps showing Aksai Chin or PoK as part of China or Pakistan.

## 3. Topic Radar (70/30 Hybrid) & Factual Accuracy
- **70% Competitor Velocity Outlier Radar (`competitor_radar.py` + Built-in YouTube Rule):** **ALWAYS** poll `channels_radar.json` (`@adda247-skills`, `@WorldAffairsUnacademy`, `@StudyIQEducationLtd`, `@IndiaGlobalReview`, `@CaspianReport`, `@GeopoliticalEconomyReport`) using the **built-in YouTube search & video-details system** (NEVER use a YouTube Data API key, `.env`, or `yt-dlp`), then pass the collected entries into `competitor_radar.py --input <yt_raw.json> --out <out_dir>/radar_today.json`. Prioritize stories with **velocity ratio `>= 1.6×`** vs. the channel's recent median views/hour (or spiking across 2+ channels). Never blindly copy `1.0×` daily uploads, and **NEVER** silently fall back to evergreen memory topics if the radar fails.
  - **STRICT NO-COPY RULE:** Outlier videos and transcripts are **signal briefs ONLY** (topic, hook question, cited reports). **Never** translate or paraphrase another creator's script line-by-line. Always verify independently and write from scratch.
- **30% Tier-1 Breaking News Radar (`news_radar.py`):** Trigger first-mover coverage ONLY on undeniable global shocks (military strikes, wars, nuclear threats, major tariffs/sanctions, coups, major disasters with geopolitical fallout).
- **5-Lens Angle Collision & 4-Point `TOPIC_GATE` Scorecard:** Follow `.agents/skills/geo-topic-radar/SKILL.md` — collide multiple independent sources through the 5 lenses (*Contradiction/Memory, Quiet Winner, India Wallet/Security, Historical Mirror/Rulebook, Headline vs. Receipt*) and score *Proven Demand, Shelf Life (48–72h+), Unfair Edge, and 2-Source Proof* before pitching.
- **2-Source Accuracy Gate (HARD BLOCKER):** Every factual claim MUST be backed by **at least 2 independent credible sources** (or 1 primary official government/UN/agency document). Never report early unverified rumors as fact.
- **Deduplication:** Check and update `covered_topics.md` on every produced or skipped story.

## 4. Script, Conversational Voice & Zero-Clip Policy
- **Voice System:** Follow [`voice_style.md`](voice_style.md) — *"The Calm Archivist with a Dry Smirk"*: India-first analytical lens (fair, factual, never toxic), Level-3 deadpan sarcasm aimed up at official boasts/U-turns/hypocrisy, mixed dry-editorial + expressive ink reaction gags, flexible (non-mandatory) use of historical precedents/parallels, named geopolitical/economic frameworks (*Triffin Dilemma*, *Cobra Effect*, *Thucydides Trap*, etc.), *Known vs. Claimed vs. Unknown* checks, India wallet impact, *"Who Quietly Wins?"* angle, and viral myth checks.
- **Retention & Flow Architecture (HARD STANDARD — see Section 2 & Golden Reference Script in `voice_style.md`):**
  - Use the **3-Pass Backward Writing workflow** (Architect payoffs/loops first → `BUT / THEREFORE` flow → Retention pass).
  - **Nested Loops / Delayed Payoff:** Open the main question early, **explicitly bookmark it** (never answer straight away AND never ignore it sideways), drop breadcrumbs every 60–90s, pay off mini-loops with a **10-second re-hook**, and pay off the main loop near the end.
  - **Zero `"and then"` lists** — connect beats with conflict (`BUT`) or consequence (`THEREFORE`).
  - **Anti-Fact-Dump Rule (HARD STANDARD — enforced by `tools/lint_script.py`):** **Max 1 number (or date) per spoken sentence** — the spoken voice carries the headline number + plain human meaning; exact dates & detailed breakdowns live on `[ARTICLE:]` / stat cards. Must pass `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (which also prints WPM estimated runtime & suggested plate budget).
  - **Clean Read-Through Required at `SCRIPT_GATE`:** Always show a clean spoken-only script (no inline tags cluttering reading) alongside tagged `script.txt`.
- **Tone & Trust:**
  - Start directly in the story (no greetings, no early promos, no `"Imagine..."` clichés).
  - Use plain English, vivid analogies for big numbers/jargon, and natural conversational pivots.
  - Stay fair and balanced: steel-man the other side's argument and disclose pending caveats.
  - **2-Source rule applies to history & frameworks too** (verify past dates, quotes, and numbers).
  - **HARD BAN:** ethnic/national stereotyping, gloating/schadenfreude, unverified `"false flag"` leaps, partisan adjective stacking, punching down on ordinary people or victims.
- **Closing Style:** Combine **1 crisp paradox statement + 1 direct fair debate question**.
- **Dual-Script Rule:** Keep **exact dates, numbers, symbols (`$50B`, `₹50B`, `14%`, `F-35`, `UN`, `NATO`, `RBI`)** inside `script.txt` for fact-checking & on-screen cards. Run `tools/tts_scrub.py` to generate `script_tts.txt` for voice synthesis.
- **Host Voice + Optional Cameo Voices — NO Real-World Clips / NO Lower-Third Credits / ZERO Deepfake Speech:**
  - **1 conversational, authoritative English `[HOST]` voice** carries all facts, storytelling, and analysis.
  - Optional short **cameo `[VOICE: <role> — <tone>]` lines** (`~1 every 45–60s`, `8–10` per 10-min video, `1–2` per Short; 2–12 words, reaction/thought-bubble only — *generic archetypes or viewer skeptic, NEVER living leaders*, stitched via `tools/merge_vo.py` at `-15.0 LUFS`/chunk with Cross-Interrupt Continuity). Skip goofy cameos on Gear 4 wars/tragedies.
  - **DO NOT use real-world news or official leader video/audio clips.** *(Stylized Colored 2D Ink illustrations and cutouts of real politicians/leaders ARE allowed whenever they fit the script.)*
  - **DO NOT use lower-third source credit bars.**
  - **ZERO fake/deepfake AI leader speech.**

## 5. Colored 2D Ink Visual Engine, Permanent Narrator + Dynamic Cast, Anti-Repetition & 2s/4s Pacing
- **Canonical Visual Bible:** Follow [`visual_style.md`](visual_style.md) — **Colored 2D Ink Explainer** (`style="ink"` default: bold `#111111` ink outlines, rich flat-plus-one-shadow colors, full colored illustrated story scenes + warm `#fdfae7` paper/white data & real Playwright article screenshots, plus `"style3"` high-contrast dramatic colored ink on crisis, war/blockade, or sharp verdict **plate-only / map / article / connector beats** — or with matching `style3` actor cutouts, since `cast_manager.py` does not fall back from `style3` to `ink`). Never mix conflicting styles inside the same frame (including `split` left/right panels).
- **Permanent Recurring Narrator + Per-Video Dynamic Cast (`engine/cast_manager.py`):**
  - **Permanent Narrator (`cast/narrator/`):** The exact same colored 2D ink narrator anchors **every** video (`cast/narrator/cast_manifest.json` + **60-pose library**: 20 expressive base poses × 3 pixel-locked states `base`, `_talk`, `_blink`).
  - **COMPULSORY 20% Narrator Cap (Enforced in `render_geo.py --validate-only`):** On any episode with `>= 5` scenes, `leader: "narrator"` may appear in **at most `20%` of scenes** (including `split.left/right.actors`). The remaining **`>= 80%`** MUST showcase episode characters (including stylized 2D ink leaders/people when they fit the script), literal story-matched plates, India-POV maps, real Playwright article screenshots (`<= 20s` total), split panels, continuous connectors, and props.
  - **Per-Video Dynamic Cast (`projects/<slug>/cast/`):** Create episode-specific leaders, diplomats, bankers, and citizens **per video** on the exact same colored 2D ink base via `cast_manager.py --project projects/<slug>`. Never maintain a bloated global cast list of random leaders.
- **Google Flow Multi-Batch Queue, Model Fallback & Local Downloader (`tools/flow_scraper.py`):**
  - **Batch 1 (Parallel Images):** Queue all independent prompts (no `reference_image`) back-to-back **~1 second apart** in Google Flow so Flow renders them in parallel — target **~10–14+ unique plates** per 60s Short, and **`~8–10` unique plates per minute of non-map/article/connector runtime** in long-form (`> 65s`), sized to real VO duration or `tools/lint_script.py` WPM estimate. Generate **separate same-style left/right plates** for `type: "split"` scenes (never bake static 2-panel splits into one 16:9 image, and never mix `ink` + `style3` across a split pair). Keep hands/props strictly at **chest/waist level** (never touching chin/mouth/face) on any base pose that will use `_talk`, and keep raw `#HEX` codes / `[LEFT_OPEN]` tags out of Flow prompt strings.
  - **Batch 2 (Reference-Chained Acting, Reactions & Lip-Sync):** Once Batch 1 base tiles finish, attach each base tile as a `reference_image` in Flow and queue **2–3 Pose-0-locked acting/reaction poses** for key recurring episode characters plus exact matching `_talk` (**speaking characters ONLY — never silent leaders**) and `_blink` (**visible-eyes characters ONLY — skip opaque sunglasses**) and camera-angle variants. Always import `_talk`/`_blink` with `cast_manager.py import-cutout --base-pose` so body/arms outside the head column stay 100% pixel-frozen.
  - **Batch 3 (MANDATORY `3s` `360p` `ai_loop` Hero Clips):** Switch Flow to **Video** mode locked strictly to **`3s`, `360p`, `1 take` only, `Omni 1.2 Flash`**, attaching referenced Batch 1 plates/cutouts — **mandatory `>= 1` clip in every Short (`<= 65s`) and `>= 2` clips in every long-form episode (`> 65s`)**, enforced in `render_geo.py --validate-only` (zero real-world leader clips, zero deepfake speech).
  - **Automatic Model Fallback Chain (NO Silent Switch to Native Generator):** Start on **`Nano Banana 3` (`2k`)** → on quota/limit, auto-switch to **`Nano Banana 2.1`** → **`Nano Banana 2 Lite`**, deleting/retrying failed tiles on the lower model. Only stop and ask the user if **all 3 Flow models** hit limits.
  - **Local Download (`tools/flow_scraper.py`):** Close the Flow browser tab once tiles finish rendering — **do not** download images one-by-one inside the browser subagent. Run `python tools/flow_scraper.py --url "https://flow.google.com/project/<id>" --out projects/<slug>/downloads` (uses the saved `tools/chrome_profile/` session via `--login`), unzip/verify exact count against `prompts.json`, and rename into `plates/` or `cast/`.
- **Hard Anti-Repetition & Blank-Grid Law (Enforced in `render_geo.py --validate-only`):**
  - **Plate Reuse Cap (includes `split.left/right.plate`):** Max **2 scenes** per background plate in a Short (`<= 65s`) and max **3 scenes** per plate in a long-form video (`> 65s`). Generate fresh story-specific Colored 2D Ink plates via Google Flow for every new beat.
  - **Blank-Grid Cap:** Max **1** `cutout` scene without a `plate` per episode (`>= 4` scenes).
  - **Zero Back-to-Back Duplicate Framing:** Never repeat the exact same `(plate, camera_angle)` in consecutive scenes.
- **Mandatory `2.0s` Cut & `4.0s` Active-Hold Law (HARD BLOCKER):**
  - **Mandatory `<= 2.0s` standard cut:** No static visual may EVER hold longer than **`2.0s`**.
  - **Up to `4.0s` max active hold (`<= 6.0s` max for `map`/`article`):** A `cutout`/`split` scene may hold **`2.0–4.0s`** **ONLY** when visibly animated (`camera.keys[]`, `pose_cycle`, `speaking_windows`, `path_move`, diegetic `fx[]`, or `stat_card`). `render_geo.py --validate-only` enforces all caps and verifies referenced files exist on disk.
- **Camera-Angle Variety, `focus_target`, Screen-Space Cards & Smooth Transitions:**
  - Rotate camera angles across **`eye_level`, `TOP_DOWN`, `OTS`, `CUTAWAY`, `low_angle`, `high_angle`, `side_profile`, and `split_screen`**.
  - Use `camera.keys[]` (`zoom: 1.0–3.2x`, `focus_target: "<actor_id>:head|center"`, optional `handheld: true`). `stat_card` renders in screen space AFTER camera crop so zooms never clip right-edge text.
  - Pair crisp cuts with smooth `transition_out` (`blur_cut`, `whip_pan`, `whip_blur`, `zoom_in`, `zoom_out`, `flash_cut`, `paper_rip`, `smoke_wipe`) and HyperFrames continuous connectors (`red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`).
  - **Card Anchor Rule:** Anchor stat cards strictly **`top-right` or `bottom-right`** above subtitles (never center), and skip cheap repeated rubber stamps.
- **Real Playwright Article Screenshots ONLY (`engine/article_clip.py`, `<= 20.0s` Total Cap):** Capture every `[ARTICLE:]` receipt directly from its verified source URL via `python engine/article_clip.py capture-url "<URL>" --highlight "<phrase>" --out projects/<slug>/articles/<id>.png`. Fake typed-out white article boxes are hard-banned, and **total combined `type: "article"` screen time MUST NOT exceed `20.0s` across the entire video** (enforced in `render_geo.py --validate-only`).
- **Maps Strictly for Routes & Locations (`map_engine.py` & `india_map.py`):** Use maps **ONLY** to explain **routes** or **locations/geography** (never as generic filler). Domestic overland routes default to **clean straight lines** (no forced oval arcs). Use `curve: "arc"` or `waypoints[]` **ONLY** for sea lanes or landmass detours. Domestic `IND -> IND` routes automatically stay strictly inside `IND` and NEVER cross Pakistan or hostile territory.
- **Spaced Lip-Sync, Voice-Switch `pose_cycle` & Mandatory `3s` `ai_loop`:**
  - Lip-sync uses natural conversational spacing (`lip_open_s=0.22`, `lip_gap_s=0.28`, `pose_settle_gap_s=0.25`) on strict same-stance pixel-locked `_talk`/`_blink` variants.
  - Whenever `[VOICE: <role>]` switches speaker or a reaction lands, cycle **2–4 Pose-0-locked colored ink poses** in-place (`pose_cycle` with `0.10s` `±5%` squash-pop).
  - **Mandatory `type: "ai_loop"` (`3s`, `360p`, `1 take` only, `Omni 1.2 Flash`):** Include **`>= 1`** in Shorts (`<= 65s`) and **`>= 2`** in long-form (`> 65s`) for complex hero actions or living ambient loops too awkward for 2D cutouts (zero real-world leader clips, zero deepfake speech).
- **Stage 4.5 Pre-Render 2-Sheet Asset QC (`asset-qc-director`):** Before rendering, run `python engine/asset_qc.py build-sheets projects/<slug>/geo_blueprint.json --assets-dir projects/<slug> --out-dir projects/<slug>/qc_sheets` and pass `asset-qc-director` (`ASSET_QC_VERDICT: APPROVED`) across `qc_plates.png` and `qc_cutouts.png`.
- **Subtitles:** Clean bold white text with dark stroke + **`#FFD166` active spoken word** (`[HOST]`) / **`#7DD3FC` soft cyan** (`[VOICE:]` cameo) (`y = 0.88` landscape, `y = 0.76` portrait). Keep all HUDs/cards cleanly above the subtitle safe zone.

## 6. Timestamp-Locked Pipeline, Audio Mastering & Pre-Publish Hygiene
- **Voiceover → Whisper → Align → Anchor → Subtitles:**
  1. `tools/lint_script.py script.txt --sources sources.md` (Anti-Fact-Dump + 2-source gate + WPM runtime & plate budget)
  2. `tools/merge_vo.py` (`-15.0 LUFS`/chunk, 48 kHz mono PCM) → `voiceover.wav`
  3. `tools/run_whisper.py --model small.en --glossary-file script.txt` (VAD ON) → `words_raw.json`
  4. `engine/animlib.py align-words` (restores `$41B`/`56.7%`/`NATO`/`₹`/`crore` + `speaker` tags) → `words.json`
  5. `tools/anchor_words.py --strict` (resolves `"at_word"` / `"at_phrase"` cues on scenes, morphs, highlights, pins & SFX; exits non-zero on unmatched anchors) → `geo_blueprint_timed.json`
  6. `engine/build_subtitles.py` (scene-window locked, zero bleed across cuts) → `subtitles_seed.json`
- **Master Mix (`mix_audio.py`):** **`-14.0 ± 0.5 LUFS`**, true peak **`<= -1.0 dBTP`** (render with `TP=-1.5` ceiling), BGM ducked under host VO (`-11.5 dB` bed, `-2.8 dB` dip at `2200 Hz`, brief `0.4s` drops before receipts/punchlines). Pull from `audio_library/` (`audio_library/manifest.json`) first; `mix_audio.py` hard-blocks comedy/meme SFX when `meta.gear == 4`. Fetch royalty-free BGM on the go only when a fitting track is not present locally.
- **Pre-Publish:** Include verified source URLs in video description, upload **Unlisted** first for Copyright/Content-ID check, update `covered_topics.md`, and pin 1 sharp analytical question in `pinned_comment.txt`.
