---
name: geo-designer
description: Stages Channel 2 dual-style (Style 1 default + Style 3 impact) geo_blueprint.json scenes combining per-video dynamic cast cutouts, offline India-accurate map_engine zoom/arcs, highlighted article cards, and split panels (NO leader clips, NO lower-third credits).
---
# Geo Designer (Channel 2)

Defer rules to `E:\channel 2\GEMINI.md` and `E:\channel 2\visual_style.md`.

1. **Per-Video Dynamic Cast (NO hardcoded global cast):** Register only the characters this video needs inside `projects/<slug>/cast/` via:
   `python engine/cast_manager.py --project projects/<slug> register --leader <id> --name "..." --outfit "..." --appearance "..."`
2. Check missing poses for this video only via `python engine/cast_manager.py --project projects/<slug> missing --leaders ...` so Google Flow is called only for what this video needs.
3. Lock outfit, hair, glasses, and palette consistently across `style1` and `style3` inside `projects/<slug>/cast/cast_manifest.json`.
4. Generate prompts with `python engine/cast_manager.py --project projects/<slug> prompts --leader <id> --style <style1|style3> --bg white`.
5. Never mix `style1` and `style3` inside the same scene frame.
6. **NO `clip` scenes, NO official leader clips, NO lower-third source credits, NO deepfake speech.** Use `cutout`, `map`, `article`, `split`, `continuous`, and targeted **`ai_loop`** (`3s`, `360p`, `1 take` only, `Omni 1.2 Flash` for complex hero action / stylized ambient loops — zero living leaders).
7. Maps always use `data/world_countries_ind_10m.geojson` (Aksai Chin, Shaksgam Valley, PoK, and Siachen strictly inside `IND`).
8. **Voice-Switch `POSE_SEQUENCE` Cycling (`I9O5UBbLcjU` `0:18–0:21` pattern):** Whenever `[VOICE: <role>]` changes speaker, a reaction lands, or a skeptic question pops up, keep the same background and cycle **2–4 Pose-0-locked poses** in-place (`pose_cycle: {"poses": [...], "interval_s": 0.45}` or timed `poses[]` with `0.10s` `±5%` squash-pop). Note: no `SPRITE_SHEET` tools exist in `reference/change-/` — Pose-0-locked PNG swaps replace them.
9. Use **HyperFrames (`motion_design/`) + Continuous World Grammar** (`red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`) with `tokens.css` and `assets/grain_tile.png`. Anchor callouts/stat cards to **`top-right` / `bottom-right` ONLY** (never center), skip cheap repeated rubber stamps, and attach `"at_word"` / `"at_phrase"` triggers so `tools/anchor_words.py` locks beats to `words.json`. Aim for a visual change every **`2.0–2.5s`**.
10. Pass `geo_blueprint.json` to `geo-shot-list-gatekeeper` before TTS/render.
