---
name: geo-video-producer
description: Script-first producer for Channel 2 Geopolitics Explainer videos (Main 16:9 5-12 min explainers and Companion 9:16 45-58s Shorts, both locked to deep-research Style 1 Breathless Domino Flow and Style 5 Crime-Scene Rewind) in Indian Hinglish using bananasingh301-hub/channel-2 and Google Drive (Channel2_Pipeline/). Phase 1 enforces strict today-or-yesterday topic freshness (never 2+ days old), stops strictly after script approval, and outputs both the full script and stripped script_for_flow.txt with runtime-scaled MAP, HYPERFRAME, and ARTICLE lines removed. No image prompt generation, no scene designer, no on-screen narrator cutouts, and no 3-second ai_loop videos.
---
# Geo Video Producer

Streamlined orchestrator for **Channel 2 Geopolitics Explainers** (**Main 16:9**, 5-12 min, and **Companion Short 9:16**, 45-58s) using `bananasingh301-hub/channel-2` and Google Drive (`Channel2_Pipeline/`).

**Single Source of Truth:** Defer all scripting, voice, storytelling, and rendering rules strictly to `GEMINI.md`, `voice_style.md`, `visual_style.md`, and `docs/SCHEMAS.md` in `bananasingh301-hub/channel-2`.

## Locked Channel 2 Defaults

- **Language & Host Voice:** 100% urban Indian **Hinglish** (Career247 / Prashant Dhawan conversational style, zero bookish Hindi) narrated by **`Finn`** (`hi-IN`, warm & soothing) in **clean single-pass TTS ONLY** (`108-120 WPM`: `~90-110` words = `45-58s` Short; `~500-600` words = 5 min; `~1,080-1,200` words = 10 min). Never stitch multi-voice chunks; never use coarse `Charon`.
- **Zero On-Screen Narrator Cutouts:** The narrator does **not** appear in any scene (`0` narrator scenes).
- **Strict Topic Freshness Rule (HARD BLOCKER):** Every topic pitched at `TOPIC_GATE` MUST be from **today or at most yesterday** (strictly `<= 1 day old` / within 24–36 hours). **NEVER** pitch stories from 2+ days ago unless explicitly requested by the user.
- **Pro-India Editorial Framing:** Where contextually relevant and natural, highlight and praise India, Indian Armed Forces' bravery, readiness, and capability, and call out adversary propaganda or fake hype.
- **Locked Narrative Styles (`voice_style.md` Section 2 & 4 — BOTH Shorts AND Long-Form):** Write strictly in **Style 1 (Breathless Domino Flow — Curious Motion style, clause-welded with zero exit points)** and **Style 5 (Crime-Scene Rewind — open on a concrete named real-world casualty/consequence first, then rewind to the geopolitical cause)**, closing with a **Plant & Payoff** callback. Never write flat news summaries, bio clutter, greetings, `"Imagine..."`, or meta-signposting (*"asli twist yeh hai"*).
- **Audio-First Delivery:** Present generated audio narration directly without dumping full script text in chat unless explicitly asked.
- **Preserved Visual Systems & Runtime-Scaled Caps (HARD RULE — Google Flow Carries ~85–90%+):**
  - **10-Min Video (`~1,080–1,200` words):** HyperFrames **`<= 30s`** · Animated Maps **`<= 20s`** · Playwright Articles **`<= 20s`**.
  - **5-Min Video (`~500–600` words):** HyperFrames **`<= 15s`** (~28 words max) · Animated Maps **`<= 10s`** (~19 words max) · Playwright Articles **`<= 10s`** (~19 words max).
  - **45–58s Short (`~90–110` words):** HyperFrames **`<= 5s`** (max 1 beat) · Animated Maps **`<= 5s`** (max 1 beat) · Playwright Articles **`<= 5s`** (max 1 beat).

## Phase 0: Load Live Repo (`bananasingh301-hub/channel-2` - Always First)

Shallow-clone or fetch `main` of `bananasingh301-hub/channel-2` first and read `GEMINI.md`, `voice_style.md`, `covered_topics.md`, plus the active stage skill under `.agents/skills/` and QA rubric under `.agents/plugins/geo-qa/agents/`.

## Phase 1: Topic Radar → Deep Research → Dual Script ONLY (Hard Stop After Script)

Phase 1 produces **only the script package** and stops immediately after `SCRIPT_GATE`. Do **NOT** generate image prompts (`prompts.json`), run a scene designer, run a shot-list gatekeeper, or plan 3-second `ai_loop` videos.

1. **Topic Discovery & `TOPIC_GATE` (HARD STOP — TODAY OR YESTERDAY ONLY):**
   - **Strict Freshness Gate:** Filter all radar candidates strictly to **today or yesterday** (`<= 1 day old` / `--max-age-h 36`). Reject anything 2+ days old.
   - Skip duplicates in `covered_topics.md`.
   - Run 70/30 hybrid radar: poll `channels_radar.json` via built-in YouTube search & video-details (**zero** YouTube Data API key, `.env`, or `yt-dlp`), score with `competitor_radar.py --input <out_dir>/yt_raw.json --max-age-h 36 --out <out_dir>/radar_today.json` (`>= 1.6x` outliers), and run `tools/news_radar.py`. Never fall back to evergreen memory topics.
   - Apply 5-Lens Angle Collision across 3-5+ sources, enforce 2-Source Accuracy Gate, pass `fact-script-director.md` (`VERDICT: APPROVED`), and **HARD STOP at `TOPIC_GATE`**.

2. **Mandatory Deep Web Research Pass (BEFORE Writing):**
   - Never draft solely from a competitor YouTube video's surface talking points. Search across primary, economic, and defence sources (PIB, ministry docs, think tanks, financial press, trade councils) to lock:
     - **Named real-world casualties / entities** (specific companies, contracts, ports, trade councils).
     - **At least 1 hidden structural mechanism or loophole** (treaty clause, tariff asymmetry, legal backdoor) for a real *"Wait — I didn't know THAT!"* reveal.
     - **A multi-step domino chain** (*Action A → Retaliation B → Escalation C → Backfire D*).

3. **2-Pass Write-First-Then-Tag Script, Flow-Strip & `SCRIPT_GATE` (HARD STOP - END OF PHASE 1):**
   - **Pass 1 (Pure Story):** Draft the complete spoken Hinglish script in **Style 5 + Style 1** with **zero visual tags** so the flow never gets chopped.
   - **Pass 2 (Tag & Strip):** Insert `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` tags strictly inside the runtime-scaled caps above, write `sources.md` and `pinned_comment.txt`, and run:
     - `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required)
     - `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`
     - `python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt --manifest projects/<slug>/special_visuals_map.json`
   - Pass `fact-script-director.md` (**including Gate 6 positive depth checks + anti-news-bulletin lock** -> `VERDICT: APPROVED`).
   - **HARD STOP (`SCRIPT_GATE` - END OF PHASE 1):** Present the full spoken script (`script_tts.txt`), the stripped `script_for_flow.txt` (ready to paste into Google Flow), the reserved map/hyperframe/article breakdown verifying it stays inside the runtime-scaled caps, word count, `108-120 WPM` runtime range, `sources.md`, and `pinned_comment.txt`, then **STOP**.

## Phase 2: Pull from Drive, Maps/HyperFrames/Articles, Asset QC, Render, Master & Deliver

1. Pull `Channel2_Pipeline/projects/<slug>/raw_assets/` (images from external Google Flow tool only — **no 3-second `ai_loop` videos, no on-screen narrator cutouts**) and `Channel2_Pipeline/audio_library/` from Drive.
2. Synthesize clean single-pass `Finn` (`hi-IN`) `voiceover.wav` if not already present, align via `tools/run_whisper.py` + `engine/animlib.py align-words` -> `words.json`, and snap all visual beats (Flow images + animated maps + HyperFrames + articles) to real spoken timestamps via `tools/anchor_words.py --strict`.
3. Clean watermarks, capture real Playwright articles (`--portrait` on 9:16; obey runtime-scaled cap), render HyperFrames motion graphics (`motion_design/`, `render_continuous.py`, `motion_cards.py`), verify animated India map sovereignty (`engine/india_map.py verify`), and pass Stage 4.5 `asset-qc-director.md` (`ASSET_QC_VERDICT: APPROVED`).
4. Run `engine/build_subtitles.py`, `engine/render_geo.py --validate-only` (`0 error(s)`), render `silent.mp4`, and master via `mix_audio.py` (`-14.0 +/- 0.5 LUFS`, `<= -1.0 dBTP`, `-20 dB` BGM bed, 1-2 hard `silence_drops`).
5. Pass full-video `visual-qa-director.md` (`VERDICT: APPROVED`), upload `final_<slug>.mp4` + `thumbnail_<slug>.png` to `Channel2_Pipeline/outbox/`, update `covered_topics.md`, and share Drive links + `pinned_comment.txt` + Unlisted Copyright Check reminder.

## Hard Bans

- Separate Drive workspace (`Channel2_Pipeline/` only; never `Video_Pipeline/`).
- India Map Sovereignty (Aksai Chin, Shaksgam Valley, PoK, Siachen strictly inside `IND`).
- **Strict Topic Freshness:** Zero topics older than yesterday (`> 1 day old` / `> 36h`) unless explicitly requested.
- Zero `[CLIP:]`, real-world leader footage, lower-third source credit bars, or deepfake AI leader speech.
- **Zero on-screen narrator cutouts** (`0` narrator scenes).
- **Zero 3-second `ai_loop` videos** anywhere in Phase 1 or Phase 2.
- **Zero prompt generation, scene staging, or `prompts.json` in Phase 1** - stop strictly after `SCRIPT_GATE`.
- Never exceed runtime-scaled caps for HyperFrames, Maps, or Playwright Articles.
- Never skip `TOPIC_GATE`, deep web research, `SCRIPT_GATE`, Stage 4.5 `asset-qc-director`, or final `visual-qa-director`.
