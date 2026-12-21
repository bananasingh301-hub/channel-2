---
name: geo-video-producer
description: End-to-end orchestrator for Channel 2 English Geopolitics Motion Explainer videos (16:9 6-10 min main + 9:16 45-58s Shorts). Uses GEMINI.md in E:\channel 2 as Single Source of Truth, orchestrating Competitor Velocity + Tier-1 News Radar, 2-source verification, human TOPIC_GATE and SCRIPT_GATE approvals, highlighted article cards (NO leader clips, NO lower-third credits, ZERO deepfake AI speech), per-video dynamic dual-style anime cutouts, offline India-accurate animated maps, render_geo.py, and -14 LUFS mastering.
---
# Geo Video Producer (Channel 2 Orchestrator)

Defer all thresholds and policies exclusively to `E:\channel 2\GEMINI.md`, `E:\channel 2\voice_style.md`, and `E:\channel 2\visual_style.md`.

## Phase 1: Radar, Verification & Pre-Production Gates
1. **Radar & `TOPIC_GATE` (HARD STOP):**
   - Follow `.agents/skills/geo-topic-radar/SKILL.md`: check `covered_topics.md`, run `competitor_radar.py` (70% proven `>= 1.6×` outliers / 2+ channel clusters — never normal `1.0×` daily uploads) and `news_radar.py` (30% Tier-1 global shocks).
   - Never copy/paraphrase transcripts; use `--brief-transcript` strictly to extract topic, angle, and cited reports.
   - Run the **5-Lens Multi-Source Angle Collision** across 3–5+ independent reports so zero generic summary pitches reach the user.
   - Score every candidate with the **4-Point `TOPIC_GATE` Scorecard** (*Proven Demand, Shelf Life >= 48–72h, Unfair Edge, 2-Source Proof*).
   - Submit candidate batch to `fact-script-director` (`VERDICT: APPROVED`), then present top 3–5 verified options with velocity ratios, winning lens(es), proposed angle, primary sources, and proposed slug.
   - **HARD STOP (`TOPIC_GATE`):** Wait for user approval before writing `script.txt`.
2. **Script, Article Cards & `SCRIPT_GATE` (HARD STOP):**
   - Draft `script.txt` (conversational tone per `voice_style.md`, exact dates/numbers, chapters, inline `[ARTICLE:]`, `[MAP:]`, `[CAST:]`, `[STYLE: style1|style3]` cues — **NO `[CLIP:]`, NO lower-third credits, ZERO deepfake speech**), `sources.md`, and `pinned_comment.txt` via `geo-script-writer`.
   - Generate `script_tts.txt` via `tools/tts_scrub.py`.
   - Submit to `fact-script-director` until `VERDICT: APPROVED`.
   - **HARD STOP (`SCRIPT_GATE`):** Wait for user approval before TTS or Flow generation.
3. **Direction & `geo-shot-list-gatekeeper`:**
   - Register and plan **only the characters this video needs** inside `projects/<slug>/cast/` via `cast_manager.py --project projects/<slug>`. Never assume a hardcoded global cast.
   - Build `geo_blueprint.json` with `geo-designer` (ensure India-accurate map borders with Aksai Chin, Shaksgam Valley, PoK, and Siachen strictly inside `IND`).
   - Audit every scene through `geo-shot-list-gatekeeper` until `VERDICT: APPROVED`.

## Phase 2: Assets, Render & Audio Master
4. **Asset Prep:** Import per-video Flow cutouts via `cast_manager.py --project projects/<slug> import-cutout` (run `watermark_remover.py` first if corner sparkle exists). Prepare highlighted article cards via `article_clip.py article-card`.
5. **VO, Whisper, Align, Anchor & Subtitles:** Synthesize `script_tts.txt` (`[HOST]` + optional reaction-only `[VOICE:]`) -> `tools/merge_vo.py` -> `tools/run_whisper.py --model small.en --glossary-file script.txt` -> `engine/animlib.py align-words` -> `tools/anchor_words.py` -> `engine/build_subtitles.py`.
6. **Validate & Render:** Run `engine/render_geo.py --validate-only` (`0 error(s)`) then render `silent.mp4` (includes automatic FFmpeg stream-integrity check).
7. **Master Audio & QA:** Mix via `geo-audio-designer/scripts/mix_audio.py` (`-14.0 ± 0.5 LUFS`, `<= -1.0 dBTP`), audit rendered frames via `visual-qa-director`, update `covered_topics.md`, remind user to upload **Unlisted** first for Copyright Check and pin `pinned_comment.txt`.
