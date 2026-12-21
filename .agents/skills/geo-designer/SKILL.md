---
name: geo-designer
description: Stages Channel 2 Colored 2D Ink Explainer geo_blueprint.json scenes combining the permanent recurring narrator (cast/narrator/), per-video dynamic colored ink cast, mandatory 2s cuts / 4s active camera holds (camera.keys + focus_target + angle variety + transitions + diegetic FX), offline India-accurate colored maps, highlighted article cards, and split panels (NO leader clips, NO lower-third credits).
---
# Geo Designer (Channel 2)

Defer rules to `GEMINI.md`, `visual_style.md`, and `docs/SCHEMAS.md`.

1. **Permanent Recurring Narrator + Per-Video Dynamic Cast:**
   - Reuse the permanent recurring narrator from `cast/narrator/` (`leader: "narrator"`) across every video.
   - Register episode-specific characters inside `projects/<slug>/cast/` via:
     `python engine/cast_manager.py --project projects/<slug> register --leader <id> --name "..." --outfit "..." --appearance "..."`
   - Generate Colored 2D Ink prompts (`--style ink`, bold `#111111` ink outlines + rich vibrant flat-plus-one-shadow colors — NOT plain B&W stickmen):
     `python engine/cast_manager.py --project projects/<slug> prompts --leader <id> --style ink --bg white`
2. **Mandatory `2.0s` Cut / `4.0s` Active-Hold Law:**
   - Keep standard cuts **`<= 2.0s`**.
   - Any shot holding **`2.0–4.0s`** MUST have active motion inside it: `camera.keys[]` (`zoom 1.0–3.2x`, `focus_target`), `pose_cycle` swaps, `path_move` (tankers/jets/props), animated map routes, `fx[]`, or `stat_card` reveal. Hard cap `4.0s` on `cutout`/`split` scenes.
3. **Camera-Angle Variety, Transitions & Diegetic FX:**
   - Rotate `camera_angle` across `eye_level`, `TOP_DOWN`, `OTS`, `CUTAWAY`, `low_angle`, `side_profile`, and `split_screen` (zero ping-pong reuse).
   - Add smooth `transition_out` (`blur_cut`, `whip_pan`, `whip_blur`, `zoom_in`, `zoom_out`, `flash_cut`, `paper_rip`, `smoke_wipe`) and HyperFrames continuous connectors (`red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`).
   - Use diegetic `fx[]` (`pointer_label`, `spinning_clock`, `target_reticle`, `smoke_plume`, `recoil_blast`, `sweat_drops` on Gear 1–2 only) and grounded life (`shadow: true`, `plate_blur: "auto"`, `living_plate`).
4. **NO `clip` scenes, NO official leader clips, NO lower-third source credits, NO deepfake speech.** Use `cutout`, `map`, `article`, `split`, `continuous`, and targeted `ai_loop` (`3s`, `360p`, `1 take` only, `Omni 1.2 Flash` — zero living leaders).
5. **Maps & Anchors:** Always use `data/world_countries_ind_10m.geojson` (`style: "ink"` default). Anchor stat cards strictly **`top-right` / `bottom-right` ONLY** (never center), skip cheap repeated rubber stamps, and attach `"at_word"` / `"at_phrase"` triggers for `tools/anchor_words.py`.
6. Pass `geo_blueprint.json` to `geo-shot-list-gatekeeper` before TTS/render.
