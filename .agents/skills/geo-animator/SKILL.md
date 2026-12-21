---
name: geo-animator
description: Renders Channel 2 continuous HyperFrames + India-accurate map scenes using motion_design/, word-locked Whisper timestamps (run_whisper.py -> animlib.py align-words -> anchor_words.py -> build_subtitles.py), and render_geo.py fallback/validation.
---
# Geo Animator (Channel 2)

Defer visual grammar and easing rules to `E:\channel 2\visual_style.md`.

1. **Per-video cutouts:**
   `python engine/cast_manager.py --project projects/<slug> import-cutout <raw.png> --leader <id> --style <style1|style3> --pose <pose> --bg white`
2. **Timestamp Pipeline (VO → Whisper → Align → Anchor → Subtitles):**
   - `python tools/run_whisper.py projects/<slug>/voiceover.wav --model small.en --glossary-file projects/<slug>/script.txt --out projects/<slug>/words_raw.json`
   - `python engine/animlib.py align-words projects/<slug>/words_raw.json --script projects/<slug>/script.txt --out projects/<slug>/words.json`
   - `python tools/anchor_words.py projects/<slug>/geo_blueprint.json projects/<slug>/words.json --out projects/<slug>/geo_blueprint_timed.json`
   - `python engine/build_subtitles.py projects/<slug>/words.json --blueprint projects/<slug>/geo_blueprint_timed.json --format B --out projects/<slug>/subtitles_seed.json`
3. **HyperFrames Continuous Capture (`motion_design/`):**
   - Reuse `motion_design/tokens.css`, pre-baked `motion_design/assets/grain_tile.png` (never live SVG `<feTurbulence>`), and `world_countries_ind_10m.geojson` for all maps.
   - Capture via Playwright Chromium (`jpeg q=92` for fast CPU renders) → pipe to FFmpeg (`libx264 yuv420p 30 fps`).
   - Use continuous connectors (`red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`) — zero blank slide resets.
   - Anchor callouts/badges/stat cards strictly **`top-right` or `bottom-right`** (never center), skip cheap repeated rubber stamps.
   - Use `engine/render_geo.py` `pose_cycle` (`0.10s` `±5%` squash-pop) on `[VOICE:]` switches & questions (`I9O5UBbLcjU` pattern), and `type: "ai_loop"` for targeted `3s` `360p` `1 take` `Omni 1.2 Flash` loops (never official leader clips).
4. **Blueprint Validator, QA Sheets & Cutout Render:**
   - `python engine/render_geo.py projects/<slug>/geo_blueprint_timed.json --validate-only` (`0 error(s)` required)
   - `python engine/render_geo.py projects/<slug>/geo_blueprint_timed.json --out projects/<slug>/silent.mp4`
   - `python engine/qa_sheets.py projects/<slug>/final.mp4 --full-video --blueprint projects/<slug>/geo_blueprint_timed.json --out-prefix projects/<slug>/qa_sheets`
