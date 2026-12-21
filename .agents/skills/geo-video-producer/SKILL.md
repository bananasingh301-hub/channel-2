---
name: geo-video-producer
description: End-to-end orchestrator for Channel 2 Colored 2D Ink Geopolitics Explainer videos (16:9 6-10 min main + 9:16 45-58s Shorts). Uses GEMINI.md as Single Source of Truth, orchestrating YouTube Data API v3 Competitor Velocity + Tier-1 News Radar, 2-source verification, programmatic script linting, human TOPIC_GATE and SCRIPT_GATE approvals, real Playwright article screenshots, permanent narrator (<= 20% cap) + per-video dynamic colored ink cast, Stage 4.5 2-sheet Asset QC, mandatory 2s/4s pacing with camera choreography & transitions, offline India-accurate colored maps, render_geo.py, and -14 LUFS mastering.
---
# Geo Video Producer (Channel 2 Orchestrator)

Defer all thresholds and policies exclusively to `GEMINI.md`, `voice_style.md`, `visual_style.md`, and `docs/SCHEMAS.md`.

## Phase 1: Radar, Verification & Pre-Production Gates
1. **Radar & `TOPIC_GATE` (HARD STOP):**
   - Follow `.agents/skills/geo-topic-radar/SKILL.md`: check `covered_topics.md`, run `competitor_radar.py` (YouTube Data API v3 via `YOUTUBE_API_KEY_shivansh` in `.env`; 70% proven `>= 1.6×` outliers / 2+ channel clusters) and `news_radar.py` (30% Tier-1 global shocks).
   - **NEVER** skip the radar or invent evergreen memory topics if the radar fails — report the exact scan telemetry (`backend`, `total_scanned`, `outlier_count`, live publish dates) at `TOPIC_GATE`.
   - Never copy/paraphrase transcripts; use `--brief-transcript` strictly to extract topic, angle, and cited reports.
   - Run the **5-Lens Multi-Source Angle Collision** across 3–5+ independent reports so zero generic summary pitches reach the user.
   - Score every candidate with the **4-Point `TOPIC_GATE` Scorecard** (*Proven Demand, Shelf Life >= 48–72h, Unfair Edge, 2-Source Proof*).
   - Submit candidate batch to `fact-script-director` (`VERDICT: APPROVED`), then present top 3–5 verified options with velocity ratios, winning lens(es), proposed angle, primary sources, and proposed slug.
   - **HARD STOP (`TOPIC_GATE`):** Wait for user approval before writing `script.txt`.
2. **Script, Lint & `SCRIPT_GATE` (HARD STOP):**
   - Draft `script.txt` (conversational tone per `voice_style.md`, exact dates/numbers, chapters, inline `[ARTICLE:]`, `[MAP:]`, `[CAST:]`, `[STYLE: ink|style3]` cues — **NO `[CLIP:]`, NO lower-third credits, ZERO deepfake speech**), `sources.md`, and `pinned_comment.txt` via `geo-script-writer`.
   - Run `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required) and generate `script_tts.txt` via `tools/tts_scrub.py`.
   - Submit to `fact-script-director` until `VERDICT: APPROVED`.
   - **HARD STOP (`SCRIPT_GATE`):** Show clean spoken-only read-through + tagged `script.txt` and wait for user approval before TTS or Flow generation.
3. **Direction & `geo-shot-list-gatekeeper`:**
   - Reuse permanent recurring narrator in `cast/narrator/` (`leader: "narrator"`, `<= 20%` of scenes) and register episode-specific colored 2D ink characters inside `projects/<slug>/cast/` via `cast_manager.py --project projects/<slug>`.
   - Sketch a lightweight **Visual Story Brief** inside `geo-designer` to feed `prompts.json` (Flow Batch 1 + Batch 2).
   - Build `geo_blueprint.json` with `geo-designer` (literal story-matched plates, max 1 blank-grid cutout, mandatory `<= 2.0s` static cuts / `<= 4.0s` active holds / `<= 6.0s` map & article holds, hard plate anti-repetition caps, real Playwright `screenshot_path` on all `article` scenes, straight sovereign-safe map routes, and Aksai Chin/PoK strictly inside `IND`).
   - Audit every scene through `geo-shot-list-gatekeeper` until `VERDICT: APPROVED`.

## Phase 2: Assets, 2-Sheet Asset QC, Render & Audio Master
4. **Asset Prep (Google Flow Multi-Batch + Local Downloader), Real Article Captures & Stage 4.5 2-Sheet Asset QC (`asset-qc-director`):**
   - Generate assets in Google Flow in **3 batches** (Batch 1 independent prompts queued **~1s apart in parallel**; Batch 2 `reference_image`-chained `_talk`/`_blink`/angle variants; Batch 3 optional `3s` `360p` `1 take` `Omni 1.2 Flash` `ai_loop` clips). Auto-fallback `Nano Banana 3` (`2k`) → `Nano Banana 2.1` → `Nano Banana 2 Lite` before ever asking the user.
   - Close the Flow browser tab once rendering finishes and download via `python tools/flow_scraper.py --url "https://flow.google.com/project/<id>" --out projects/<slug>/downloads` (reusing `tools/chrome_profile/`). Verify exact count/filenames against `prompts.json`.
   - Capture every `[ARTICLE:]` receipt directly from its verified URL via `python engine/article_clip.py capture-url "<URL>" --highlight "<phrase>" --out projects/<slug>/articles/<id>.png` (fake rectangular boxes are banned).
   - Import colored 2D ink cutouts via `cast_manager.py --project projects/<slug> import-cutout` (pass `--base-pose` for `_talk`/`_blink` so body/hands are pixel-locked; run `tools/watermark_remover.py` first if corner sparkle exists).
   - Run `python engine/asset_qc.py build-sheets projects/<slug>/geo_blueprint.json --assets-dir projects/<slug> --out-dir projects/<slug>/qc_sheets` and pass `asset-qc-director` (`ASSET_QC_VERDICT: APPROVED`) before rendering.
5. **VO, Whisper, Align, Strict Anchor & Subtitles:** Synthesize `script_tts.txt` (`[HOST]` + optional reaction-only `[VOICE:]`) -> `tools/merge_vo.py` -> `tools/run_whisper.py --model small.en --glossary-file script.txt` -> `engine/animlib.py align-words` -> `tools/anchor_words.py --strict` -> `engine/build_subtitles.py`.
6. **Validate & Render:** Run `engine/render_geo.py --validate-only` (`0 error(s)`, verifies disk files too) then render `silent.mp4` (includes automatic FFmpeg stream-integrity check).
7. **Master Audio & Visual QA:** Mix via `geo-audio-designer/scripts/mix_audio.py` using `audio_library/` (`-14.0 ± 0.5 LUFS`, `<= -1.0 dBTP`; Gear 4 comedy SFX hard-blocked), audit rendered frames via `visual-qa-director`, update `covered_topics.md`, remind user to upload **Unlisted** first for Copyright Check and pin `pinned_comment.txt`.
