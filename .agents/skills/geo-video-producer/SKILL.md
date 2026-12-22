---
name: geo-video-producer
description: End-to-end orchestrator for Channel 2 Pure Photorealistic DSLR Geopolitics Explainer videos (16:9 6-10 min main + 9:16 45-58s Shorts). Uses GEMINI.md as Single Source of Truth, orchestrating Competitor Velocity + Tier-1 News Radar, 2-source verification, programmatic script linting + WPM runtime/plate budgeting, human TOPIC_GATE and SCRIPT_GATE approvals, real Playwright article screenshots (<= 20s total), pure DSLR plates with auto shallow-DoF blur (plate_blur="auto"), diegetic motion_cards.py UI, mandatory 3s 360p Omni 1.2 Flash ai_loop clips (>=2 Short / >=1-per-min long-form), Stage 4.5 2-sheet Asset QC, mandatory 2s/4s pacing with aggressive focus_target camera choreography & transitions, offline India-accurate maps (routes/locations only), render_geo.py, and -14 LUFS mastering with -20.0 dB BGM, 1-2 silence_drops, and dynamic BGM switching.
---
# Geo Video Producer (Channel 2 Orchestrator)

Defer all thresholds and policies exclusively to `GEMINI.md`, `voice_style.md`, `visual_style.md`, and `docs/SCHEMAS.md`.

## Phase 1: Radar, Verification & Pre-Production Gates
1. **Radar & `TOPIC_GATE` (HARD STOP):**
   - Follow `.agents/skills/geo-topic-radar/SKILL.md`: check `covered_topics.md`, poll `channels_radar.json` via the built-in YouTube search & video-details system (no API key/.env/yt-dlp) and score via `competitor_radar.py --input` (70% proven `>= 1.6×` outliers / 2+ channel clusters) and `news_radar.py` (30% Tier-1 global shocks).
   - **NEVER** skip the radar or invent evergreen memory topics if the radar fails — report the exact scan telemetry (`backend`, `total_scanned`, `outlier_count`, live publish dates) at `TOPIC_GATE`.
   - Never copy/paraphrase transcripts; use `--brief-transcript` strictly to extract topic, angle, and cited reports.
   - Run the **5-Lens Multi-Source Angle Collision** across 3–5+ independent reports so zero generic summary pitches reach the user.
   - Score every candidate with the **4-Point `TOPIC_GATE` Scorecard** (*Proven Demand, Shelf Life >= 48–72h, Unfair Edge, 2-Source Proof*).
   - Submit candidate batch to `fact-script-director` (`VERDICT: APPROVED`), then present top 3–5 verified options with velocity ratios, winning lens(es), proposed angle, primary sources, and proposed slug.
   - **HARD STOP (`TOPIC_GATE`):** Wait for user approval before writing `script.txt`.
2. **Script, Lint & `SCRIPT_GATE` (HARD STOP):**
   - Draft `script.txt` (conversational tone per `voice_style.md`, exact dates/numbers, chapters, inline `[ARTICLE:]`, `[MAP:]`, `[VISUAL GAG:]`, `[STYLE: dslr]` cues — **NO `[CLIP:]`, NO lower-third credits, ZERO deepfake speech**), `sources.md`, and `pinned_comment.txt` via `geo-script-writer`.
   - Run `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required — also prints the WPM estimated runtime & suggested unique plate budget) and generate `script_tts.txt` via `tools/tts_scrub.py`.
   - Submit to `fact-script-director` until `VERDICT: APPROVED`.
   - **HARD STOP (`SCRIPT_GATE`):** Show clean spoken-only read-through + tagged `script.txt` and wait for user approval before TTS or Flow generation.
3. **VO Timing First (Recommended) + Direction & Pre-Flow `geo-shot-list-gatekeeper`:**
   - **Lock Real Duration Before Direction:** Synthesize `script_tts.txt` (`[HOST]` + optional reaction-only `[VOICE:]`) -> `tools/merge_vo.py` -> `tools/run_whisper.py --model small.en --glossary-file script.txt` -> `engine/animlib.py align-words` so `geo-designer` plans plate counts and timestamps against exact spoken runtime (or use `tools/lint_script.py`'s WPM estimate if pre-planning before TTS).
   - Reuse permanent recurring narrator in `cast/narrator/` (`leader: "narrator"`, `<= 20%` of scenes) and register episode-specific colored 2D ink characters (including stylized 2D ink leaders/people when they fit the script) inside `projects/<slug>/cast/` via `cast_manager.py --project projects/<slug>`.
   - Sketch `visual_brief.md` + `prompts.json` inside `geo-designer` (Pure DSLR `style="dslr"` plates with zero 2D cartoon cutouts on DSLR backgrounds, long-form plate budget, **mandatory Batch 3 `3s` `360p` `Omni 1.2 Flash` `ai_loop` clips [`>= 2` Short / `>= max(2, int(runtime_s // 60))` long-form]**, same-style separate left/right plates for `type: "split"`, clean Flow prompts with zero raw `#HEX`/`[TAG]` leaks, maps ONLY for routes/locations, Playwright articles `<= 20s` total, diegetic `motion_cards.py` UI, HyperFrames connectors).
   - Audit `visual_brief.md` + `prompts.json` (pre-Flow) and `geo_blueprint.json` (pre-render) through `geo-shot-list-gatekeeper` until `VERDICT: APPROVED`.

## Phase 2: Assets, 2-Sheet Asset QC, Render & Audio Master
4. **Asset Prep (Google Flow Multi-Batch + Local Downloader), Real Article Captures & Stage 4.5 2-Sheet Asset QC (`asset-qc-director`):**
   - Generate assets in Google Flow in **3 mandatory batches** (Batch 1 independent prompts queued **~1s apart in parallel**; Batch 2 `reference_image`-chained camera-angle/variant shots or legacy ink acting poses; **Batch 3 MANDATORY `3s` `360p` `1 take` `Omni 1.2 Flash` `ai_loop` clips — `>= 2` Short / `>= max(2, int(runtime_s // 60))` long-form**). Auto-fallback `Nano Banana 3` (`2k`) → `Nano Banana 2.1` → `Nano Banana 2 Lite` before ever asking the user.
   - Close the Flow browser tab once rendering finishes and download via `python tools/flow_scraper.py --url "https://flow.google.com/project/<id>" --out projects/<slug>/downloads` (reusing `tools/chrome_profile/`). Verify exact count/filenames against `prompts.json`.
   - Capture every `[ARTICLE:]` receipt directly from its verified URL via `python engine/article_clip.py capture-url "<URL>" --highlight "<phrase>" --out projects/<slug>/articles/<id>.png` (fake rectangular boxes are banned; total combined article time `<= 20s` across the entire video).
   - Import colored 2D ink cutouts via `cast_manager.py --project projects/<slug> import-cutout` (pass `--base-pose` for `_talk`/`_blink` so body/hands outside the head column stay pixel-frozen; run `tools/watermark_remover.py` first if corner sparkle exists).
   - Run `python engine/asset_qc.py build-sheets projects/<slug>/geo_blueprint.json --assets-dir projects/<slug> --out-dir projects/<slug>/qc_sheets` and pass `asset-qc-director` (`ASSET_QC_VERDICT: APPROVED`) before rendering.
5. **VO (if deferred), Strict Word-Anchor & Subtitles:** If `voiceover.wav` and `words.json` were not already generated in Stage 3, run `script_tts.txt` synthesis -> `tools/merge_vo.py` -> `tools/run_whisper.py --model small.en --glossary-file script.txt` -> `engine/animlib.py align-words` now. Then run `tools/anchor_words.py projects/<slug>/geo_blueprint.json projects/<slug>/words.json --out projects/<slug>/geo_blueprint_timed.json --strict` -> `engine/build_subtitles.py`.
6. **Validate & Render:** Run `engine/render_geo.py --validate-only` (`0 error(s)`, verifies disk files, `<= 20.0s` total article cap, and mandatory `ai_loop` floor) then render `silent.mp4` (includes automatic FFmpeg stream-integrity check).
7. **Master Audio & Visual QA:** Mix via `geo-audio-designer/scripts/mix_audio.py` using `audio_library/` (`-14.0 ± 0.5 LUFS`, `<= -1.0 dBTP`, `-20.0 dB` BGM bed, **1–2 `silence_drops` (`0.3–0.8s`)**, dynamic mood-matched BGM switching; Gear 4 comedy SFX hard-blocked), audit rendered frames via `visual-qa-director`, update `covered_topics.md`, remind user to upload **Unlisted** first for Copyright Check and pin `pinned_comment.txt`.
