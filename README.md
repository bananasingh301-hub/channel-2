# Channel 2 — Colored 2D Ink Geopolitics Explainer Pipeline

Fast, credible, conversational English geopolitics explainer system featuring a **permanent recurring Colored 2D Ink Narrator**, **per-video dynamic cast**, **mandatory `2.0s` cuts / `4.0s` active camera holds**, **camera choreography & smooth transitions**, and **offline India-accurate maps**.

## Folder Map
- `GEMINI.md` — Canonical Single Source of Truth for Channel 2.
- `voice_style.md` — Conversational, high-retention voice system (*"The Calm Archivist with a Dry Smirk"*).
- `visual_style.md` — Colored 2D Ink Explainer visual & motion bible (bold `#111111` ink outlines + vibrant colors, `2s/4s` pacing, `focus_target` camera moves, transitions, FX, India-POV maps).
- `docs/SCHEMAS.md` — Canonical JSON schemas (`geo_blueprint.json`, `continuous_spec.json`, `audio_plan.json`, `cast_manifest.json`, `words.json`).
- `cast/narrator/` — **Permanent recurring Narrator** manifest and poses reused across every video.
- `projects/` — Per-video workspace created from scratch (`projects/<slug>/cast/` holds each episode's dynamic cast).
- `motion_design/` — **HyperFrames hub** (curated `skills/`, `presets/`, shared `tokens.css`, pre-baked `assets/grain_tile.png`, `assets/gsap-3.14.2.min.js`).
- `channels_radar.json` — Geopolitics competitor watchlist for velocity outlier tracking.
- `covered_topics.md` — Channel 2 deduplication log.
- `data/` — Offline Natural Earth **India-POV** GeoJSON (`world_countries_ind_10m.geojson` — Aksai Chin, Shaksgam Valley, PoK, and Siachen strictly inside `IND`).
- `engine/` — `render_geo.py`, `render_continuous.py`, `india_map.py`, `map_engine.py`, `cast_manager.py`, `article_clip.py`, `chroma.py`, `build_subtitles.py`, `procedural_fx.py`, `spatial_engine.py`, `cinematic_fx.py`, `asset_qc.py`, `qa_sheets.py`, `animlib.py`.
- `tools/` — `news_radar.py`, `tts_scrub.py`, `merge_vo.py`, `run_whisper.py`, `anchor_words.py`, `watermark_remover.py`, `audit_channel2.py`.
- `audio_library/` — Local audio library + `manifest.json` (118 indexed tracks; fetch royalty-free BGM on the go only if missing).
- `.agents/` — Channel 2 skills and QA plugin (`geo-qa/plugin.json` with `fact-script-director`, `asset-qc-director`, `visual-qa-director`).

## Quick CLI Runbook
1. **Topic Radar:**
   ```powershell
   python .agents\skills\geo-topic-radar\scripts\competitor_radar.py --out projects\radar_today.json
   python tools\news_radar.py --out projects\news_today.json
   ```
2. **Script & TTS Scrub (after `TOPIC_GATE` approval):**
   ```powershell
   python tools\tts_scrub.py projects\<slug>\script.txt --out projects\<slug>\script_tts.txt
   ```
3. **Permanent Narrator + Per-Video Dynamic Cast & Pre-Render 2-Sheet Asset QC (`asset-qc-director`):**
   ```powershell
   python engine\cast_manager.py prompts --leader narrator --style ink --poses neutral explaining pointing smirk
   python engine\cast_manager.py --project projects\<slug> register --leader <id> --name "Full Name" --outfit "..." --appearance "..."
   python engine\cast_manager.py --project projects\<slug> import-cutout raw.png --leader <id> --style ink --pose neutral --bg white
   python engine\asset_qc.py build-sheets projects\<slug>\geo_blueprint.json --assets-dir projects\<slug> --out-dir projects\<slug>\qc_sheets
   ```
4. **Voiceover → Whisper → Align → Word-Anchor → Subtitles:**
   ```powershell
   python tools\merge_vo.py projects\<slug>\vo_chunks\ --out projects\<slug>\voiceover.wav
   python tools\run_whisper.py projects\<slug>\voiceover.wav --model small.en --glossary-file projects\<slug>\script.txt --out projects\<slug>\words_raw.json
   python engine\animlib.py align-words projects\<slug>\words_raw.json --script projects\<slug>\script.txt --out projects\<slug>\words.json
   python tools\anchor_words.py projects\<slug>\geo_blueprint.json projects\<slug>\words.json --out projects\<slug>\geo_blueprint_timed.json
   python engine\build_subtitles.py projects\<slug>\words.json --blueprint projects\<slug>\geo_blueprint_timed.json --format B --out projects\<slug>\subtitles_seed.json
   ```
5. **Validate, Render & Master Audio:**
   ```powershell
   python engine\render_geo.py projects\<slug>\geo_blueprint_timed.json --validate-only
   python engine\render_geo.py projects\<slug>\geo_blueprint_timed.json --out projects\<slug>\silent.mp4
   python .agents\skills\geo-audio-designer\scripts\mix_audio.py projects\<slug>\audio_plan.json --vo projects\<slug>\voiceover.wav --out projects\<slug>\final_audio.wav --video projects\<slug>\silent.mp4 --out-video projects\<slug>\final.mp4
   ```
6. **Health Check & Tests:**
   ```powershell
   python tools\audit_channel2.py
   python -m unittest discover -s tests -p "test_*.py" -v
   ```
