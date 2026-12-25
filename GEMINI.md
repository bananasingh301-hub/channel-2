# Channel 2 — Pure Photorealistic DSLR Geopolitics Explainer (`GEMINI.md` Single Source of Truth)

All skills, QA agents, and scripts in this repository defer exclusively to this file (voice/story rules live in `voice_style.md`; visual/camera rules live in `visual_style.md` — never duplicate them).

## 1. Mission & Formats
Fast, credible, conversational **Indian Hinglish geopolitics explainers** narrated by **`Finn`** (`hi-IN`, single-pass TTS, `108–120 WPM`) in a **Pure Photorealistic DSLR Documentary** style (`style="dslr"` default — zero 2D cartoon cutouts on DSLR plates, offline India-sovereign maps for routes/locations only, real Playwright article screenshots `<= 20.0s` total, aggressive `focus_target` camera choreography `1.0–3.2x`, diegetic `motion_cards.py` UI, mandatory `3s` `360p` `1 take` `Omni 1.2 Flash` `ai_loop` hero clips, zero real-world leader clips / zero deepfake speech).

- **Main Format (`16:9`, `1920x1080`, 30 fps):** **5–12 minutes**.
- **Companion Shorts (`9:16`, `1080x1920`, 30 fps):** **45–58 seconds** (strictly `< 60s`).

## 2. India Map Sovereignty Rule (HARD BLOCKER)
- **Aksai Chin, Shaksgam Valley, PoK (Azad Kashmir & Gilgit-Baltistan), and Siachen Glacier MUST always appear strictly inside India (`IND`).**
- Offline maps use `data/world_countries_ind_10m.geojson` via `engine/india_map.py` and `engine/map_engine.py` (`style="dslr"`). Never render maps placing Aksai Chin or PoK outside `IND`.

## 3. Topic Radar (70/30 Hybrid) & 2-Source Accuracy Gate
- **70% Competitor Velocity Outlier Radar (`competitor_radar.py`):** Poll `channels_radar.json` via the **built-in YouTube search & video-details system** (NEVER YouTube Data API key, `.env`, or `yt-dlp`) and score via `competitor_radar.py --input <yt_raw.json> --out <out_dir>/radar_today.json` (`>= 1.6x` velocity ratio or 2+ channel spike). Never fall back to evergreen memory topics; never copy or translate competitor transcripts.
- **30% Tier-1 Breaking News Radar (`news_radar.py`):** First-mover coverage on major verified global shocks.
- **5-Lens Angle Collision & `TOPIC_GATE`:** Follow `.agents/skills/geo-topic-radar/SKILL.md`, deduplicate against `covered_topics.md`, enforce **>= 2 independent credible sources** (or 1 primary official gov/UN doc) on every claim, and **HARD STOP at `TOPIC_GATE`**.

## 4. Voice, Story Craft & Zero-Clip Policy (Defer Details to `voice_style.md`)
- **Voice & Language:** Urban Indian **Hinglish** (zero bookish Hindi) in **`Finn`** (`hi-IN`, clean single-pass TTS only, `108–120 WPM`, zero multi-voice stitching).
- **Story-First Gate:** Follow `voice_style.md` (Climax-First backward writing, natural fact-grounded hook — never invent fake contradictions, zero flat wire-headline openers, zero meta-signposting like *"asli twist yeh hai"*, zero obvious filler, 3-beat Shorts micro-story budget, max 1 number/date per spoken sentence).
- **Linter & QA:** Must pass `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)`), `tools/tts_scrub.py`, and `.agents/plugins/geo-qa/agents/fact-script-director.md` (`VERDICT: APPROVED`) before **`SCRIPT_GATE` HARD STOP**.
- **Hard Red Lines:** Zero `[CLIP:]` cues, zero real-world news/leader video or audio clips, zero lower-third source credit bars, zero deepfake AI leader speech, zero ethnic/national stereotyping or gloating.

## 5. Pure Photorealistic DSLR Visual Engine & Flow Batching (Defer Details to `visual_style.md`)
- **Style Lock:** `style="dslr"` default (100% photorealistic 24–35mm plates with `actors: []`, concrete physical visual gags, zero 2D cartoon cutouts on DSLR plates). Legacy `style="ink"` applies only when explicitly requested (if used: `<= 20%` narrator cap, `<= 40%` total cutout cap, `>= 60%` full-frame scenes).
- **Google Flow Batches:**
  - **Batch 1 (Parallel Images):** Queue independent prompts ~1s apart (`Nano Banana 3 2k` → fallback `Nano Banana 2.1` → `Nano Banana 2 Lite`). Target `10–14` unique plates per Short (`<= 65s`) and `8–10/min` on long-form. Separate same-style left/right plates for `type: "split"`.
  - **Batch 3 (Mandatory `ai_loop` Hero Clips):** Flow Video mode locked to **`3s`, `360p`, `1 take`, `Omni 1.2 Flash`** — **`>= 2` clips** in Shorts (`<= 65s`) and **`>= max(2, int(runtime_s // 60))`** in long-form (`> 65s`).
  - **Local Download:** `python tools/flow_scraper.py --url "<flow_url>" --out projects/<slug>/downloads`.
- **Hard Timing & Anti-Repetition Caps (Enforced by `render_geo.py --validate-only`):**
  - Static cut `<= 2.0s`; animated active hold `<= 4.0s` (`<= 6.0s` max for `map`/`article`).
  - Plate reuse max `2` scenes in Shorts (`<= 65s`) and `3` in long-form; zero back-to-back identical `(plate, camera_angle)`; `<= 1` blank-grid scene.
  - Real Playwright article screenshots ONLY (`engine/article_clip.py capture-url`, `--portrait` on 9:16), **`<= 20.0s` total combined screen time** across the entire video.
  - Maps strictly for routes/locations (`engine/india_map.py verify` must pass).
- **Stage 4.5 Asset QC:** Run `engine/asset_qc.py build-sheets` and pass `asset-qc-director` (`ASSET_QC_VERDICT: APPROVED`) before rendering.

## 6. Timestamp-Locked Pipeline, Mastering & Pre-Publish
1. `tools/lint_script.py` → `tools/tts_scrub.py` → single-pass `Finn` `voiceover.wav` (48 kHz mono PCM)
2. `tools/run_whisper.py` → `engine/animlib.py align-words` → `tools/anchor_words.py --strict` → `engine/build_subtitles.py` (white bold text + `#FFD166` active word, `y=0.88` landscape / `y=0.76` portrait)
3. `engine/render_geo.py --validate-only` (`0 error(s)`) → render `silent.mp4`
4. `mix_audio.py`: **`-14.0 ± 0.5 LUFS`**, `<= -1.0 dBTP`, `-20.0 dB` BGM bed (`-4.0 dB` vocal dip at `2200 Hz`), Frame-0 impact SFX, `1–2` hard `silence_drops` (`0.3–0.8s`), mood-matched BGM switching (comedy SFX blocked on Gear 4).
5. Full-video `visual-qa-director` (`VERDICT: APPROVED`), upload Unlisted first for Copyright check, update `covered_topics.md`, include verified sources + `pinned_comment.txt`.
