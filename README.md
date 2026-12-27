# Channel 2 — Geopolitics Explainer Pipeline

Streamlined Hinglish geopolitics explainer toolkit featuring **Phase 1 script-first Google Flow workflow**, **Phase 1.5 `Elio` narration + Drive upload + Whisper timestamps**, **watermark removal (`tools/watermark_remover.py`)**, **local sequencing renderer (`engine/render_geo.py`)**, **animated India-accurate offline maps**, **HyperFrames motion inserts**, **real Playwright article screenshots (`<= 20.0s` cap)**, **mandatory `2.0s` cuts / `4.0s` active camera holds**, and **built-in YouTube search outlier radar**.

## Folder Map
- `GEMINI.md` — Canonical Single Source of Truth for Channel 2.
- `voice_style.md` — Everyday spoken Indian Hinglish storytelling rules (single-pass natural conversational `Elio`, domino flow, zero anchor/detective drama, zero jokes in casualty stories).
- `visual_style.md` — Streamlined visual & motion engine (`image` plates, `2s/4s` pacing, transitions, FX, India-POV maps).
- `docs/SCHEMAS.md` — Canonical JSON schemas (`geo_blueprint.json`, `continuous_spec.json`, `audio_plan.json`, `words.json`).
- `motion_design/` — Shared CSS tokens (`tokens.css`), pre-baked `assets/grain_tile.png`, offline `assets/gsap-3.14.2.min.js`, local `.woff2` fonts, and `presets/themes/`.
- `channels_radar.json` — Geopolitics competitor watchlist for built-in YouTube search velocity outlier tracking.
- `covered_topics.md` — Channel 2 deduplication log.
- `data/` — Offline Natural Earth **India-POV** GeoJSON (`world_countries_ind_10m.geojson` — Aksai Chin, Shaksgam Valley, PoK, and Siachen strictly inside `IND`).
- `engine/` — `render_geo.py`, `render_continuous.py`, `india_map.py`, `map_engine.py`, `article_clip.py`, `motion_cards.py`, `card_3d.py`, `cinematic_fx.py`, `procedural_fx.py`, `build_subtitles.py`, `asset_qc.py`, `qa_sheets.py`, `animlib.py`.
- `tools/` — `news_radar.py`, `lint_script.py`, `tts_scrub.py`, `strip_for_flow.py`, `watermark_remover.py`, `run_whisper.py`, `anchor_words.py`, `audit_channel2.py`.
- `audio_library/` — Audio manifest (`manifest.json`) & license archive (local audio files live in `sound_design/` / `audio_library/`).
- `.agents/` — Channel 2 skills and QA plugin (`geo-qa/plugin.json` with `fact-script-director`, `asset-qc-director`, `visual-qa-director`).

## One-Time Local Setup
1. Install dependencies: `pip install -r requirements.txt` and `playwright install chromium`.

## Quick CLI Runbook
1. **Topic Radar (Built-in YouTube Search + Tier-1 News):**
   ```powershell
   python .agents\skills\geo-topic-radar\scripts\competitor_radar.py --input projects\yt_raw.json --out projects\radar_today.json
   python tools\news_radar.py --out projects\news_today.json
   ```
2. **Script Lint, TTS Scrub & Strip for Google Flow:**
   ```powershell
   python tools\lint_script.py projects\<slug>\script.txt --sources projects\<slug>\sources.md
   python tools\tts_scrub.py projects\<slug>\script.txt --out projects\<slug>\script_tts.txt
   python tools\strip_for_flow.py projects\<slug>\script.txt --out projects\<slug>\script_for_flow.txt --manifest projects\<slug>\special_visuals_map.json
   ```
3. **Clean Downloaded Flow Images, Capture Articles & Watermark QC:**
   ```powershell
   python tools\watermark_remover.py projects\<slug>\plates --in-place
   python engine\article_clip.py capture-url "<VERIFIED_URL>" --highlight "<exact phrase>" --out projects\<slug>\articles\src1.png
   python engine\asset_qc.py build-sheets projects\<slug>\geo_blueprint.json --assets-dir projects\<slug> --out-dir projects\<slug>\qc_sheets
   ```
4. **Phase 1.5 / Local Whisper → Align → Strict Word-Anchor → Subtitles:**
   ```powershell
   python tools\run_whisper.py projects\<slug>\voiceover.wav --glossary-file projects\<slug>\script.txt --out projects\<slug>\words_raw.json
   python engine\animlib.py align-words projects\<slug>\words_raw.json projects\<slug>\script_tts.txt --out projects\<slug>\words.json
   python tools\anchor_words.py projects\<slug>\geo_blueprint.json projects\<slug>\words.json --out projects\<slug>\geo_blueprint_timed.json --strict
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
