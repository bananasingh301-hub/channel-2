---
name: geo-animator
description: Renders Channel 2 Colored 2D Ink Explainer scenes (render_geo.py + render_continuous.py + India-accurate colored maps), runs Stage 4.5 2-sheet Asset QC (asset_qc.py), and locks timing to Whisper words (run_whisper.py -> animlib.py align-words -> anchor_words.py --strict -> build_subtitles.py).
---
# Geo Animator (Channel 2)

Defer visual grammar and easing rules to `visual_style.md` and `docs/SCHEMAS.md`.

1. **Permanent Narrator + Per-Video Cutouts & Stage 4.5 2-Sheet Asset QC:**
   - `python engine/cast_manager.py --project projects/<slug> import-cutout <raw.png> --leader <id> --style ink --pose <pose> --bg white`
   - Pass `--base-pose <base.png>` for every `_talk` / `_blink` cutout so body/hands stay 100% pixel-locked.
   - `python engine/asset_qc.py build-sheets projects/<slug>/geo_blueprint.json --assets-dir projects/<slug> --out-dir projects/<slug>/qc_sheets`
   - Pass `asset-qc-director` (`ASSET_QC_VERDICT: APPROVED`) on `qc_plates.png` + `qc_cutouts.png` before rendering.
2. **Timestamp Pipeline (VO → Whisper → Align → Strict Anchor → Subtitles):**
   - `python tools/run_whisper.py projects/<slug>/voiceover.wav --model small.en --glossary-file projects/<slug>/script.txt --out projects/<slug>/words_raw.json`
   - `python engine/animlib.py align-words projects/<slug>/words_raw.json --script projects/<slug>/script.txt --out projects/<slug>/words.json`
   - `python tools/anchor_words.py projects/<slug>/geo_blueprint.json projects/<slug>/words.json --out projects/<slug>/geo_blueprint_timed.json --strict`
   - `python engine/build_subtitles.py projects/<slug>/words.json --blueprint projects/<slug>/geo_blueprint_timed.json --format B --out projects/<slug>/subtitles_seed.json`
3. **HyperFrames Continuous Inserts (`motion_design/` + `render_continuous.py`):**
   - Reuse `motion_design/tokens.css`, pre-baked `motion_design/assets/grain_tile.png` (never live SVG `<feTurbulence>`), and `data/world_countries_ind_10m.geojson` for all maps.
   - Use continuous connectors (`red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`) — zero blank slide resets.
4. **Validate, Render (`render_geo.py`) & QA Contact Sheets:**
   - `python engine/render_geo.py projects/<slug>/geo_blueprint_timed.json --validate-only` (`0 error(s)` required — enforces `2.0s` static / `4.0s` active / `6.0s` map & article caps, `<= 20%` narrator cap, blank-grid cap, disk file existence, and style lock)
   - `python engine/render_geo.py projects/<slug>/geo_blueprint_timed.json --out projects/<slug>/silent.mp4`
   - `python engine/qa_sheets.py projects/<slug>/final.mp4 --full-video --blueprint projects/<slug>/geo_blueprint_timed.json --out-prefix projects/<slug>/qa_sheets`
