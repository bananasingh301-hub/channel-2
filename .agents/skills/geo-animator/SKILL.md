---
name: geo-animator
description: Sequences downloaded Google Flow images with animated India-accurate maps, HyperFrames continuous inserts, real Playwright article screenshots, watermark removal (watermark_remover.py), plate QC (asset_qc.py), and Whisper word-locked timing (run_whisper.py -> animlib.py align-words -> anchor_words.py --strict -> build_subtitles.py -> render_geo.py).
---
# Geo Animator (Channel 2)

Defer visual grammar and easing rules to `visual_style.md` and `docs/SCHEMAS.md`.

1. **Clean Watermarks & Build Plate QC Sheet:**
   - `python tools/watermark_remover.py projects/<slug>/plates --in-place`
   - `python engine/asset_qc.py build-sheets projects/<slug>/geo_blueprint.json --assets-dir projects/<slug> --out-dir projects/<slug>/qc_sheets`
   - Pass `asset-qc-director` (`ASSET_QC_VERDICT: APPROVED`) on `qc_plates.png` before rendering.
2. **Timestamp Pipeline (VO → Whisper → Align → Strict Anchor → Subtitles):**
   - `python tools/run_whisper.py projects/<slug>/voiceover.wav --glossary-file projects/<slug>/script.txt --out projects/<slug>/words_raw.json`
   - `python engine/animlib.py align-words projects/<slug>/words_raw.json projects/<slug>/script_tts.txt --out projects/<slug>/words.json`
   - `python tools/anchor_words.py projects/<slug>/geo_blueprint.json projects/<slug>/words.json --out projects/<slug>/geo_blueprint_timed.json --strict`
   - `python engine/build_subtitles.py projects/<slug>/words.json --blueprint projects/<slug>/geo_blueprint_timed.json --format B --out projects/<slug>/subtitles_seed.json`
3. **HyperFrames Continuous Inserts (`motion_design/` + `render_continuous.py`):**
   - Reuse `motion_design/tokens.css`, pre-baked `motion_design/assets/grain_tile.png` (never live SVG `<feTurbulence>`), and `data/world_countries_ind_10m.geojson` for all maps.
   - Use continuous connectors (`red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`, `quote_vs_calendar`) — zero blank slide resets.
4. **Validate, Render (`render_geo.py`) & QA Contact Sheets:**
   - `python engine/render_geo.py projects/<slug>/geo_blueprint_timed.json --validate-only` (`0 error(s)` required — enforces `2.0s` static / `4.0s` active / `6.0s` map & article caps, `<= 20.0s` article cap, disk file existence, and plate anti-repetition)
   - `python engine/render_geo.py projects/<slug>/geo_blueprint_timed.json --out projects/<slug>/silent.mp4`
   - `python engine/qa_sheets.py projects/<slug>/final.mp4 --full-video --blueprint projects/<slug>/geo_blueprint_timed.json --out-prefix projects/<slug>/qa_sheets`
