---
name: geo-shot-list-gatekeeper
description: Pre-production 8-gate auditor for Channel 2 Colored 2D Ink Explainer shot lists (geo_blueprint.json) strictly against GEMINI.md and visual_style.md. Blocks unverified claims, official leader clips, lower-third credits, deepfake speech, incorrect India borders, plate repetition, static holds >2.0s or active holds >4.0s, style mixing, and clutter before TTS/Flow/render runs.
---
# Geo Shot List Gatekeeper (8 Binary Pre-Production Gates)

Audit every scene in `geo_blueprint.json` against `GEMINI.md` and `visual_style.md`:

1. **Kinetic Cold Open & Mandatory `2.0s` / `4.0s` Pacing:** Opening 0–3s starts immediately with stakes/motion/map/impact card. **HARD REJECT** any static `cutout`/`split` hold **`> 2.0s`** without active motion (`camera.keys[]`, `pose_cycle`/`poses`, `path_move`, `fx[]`, or `stat_card`) and any `cutout`/`split` hold **`> 4.0s`**.
2. **Hard Anti-Repetition & Permanent Narrator + Dynamic Cast:** Recurring host comes from `cast/narrator/`; episode-specific characters live in `projects/<slug>/cast/`. **HARD REJECT** any background plate reused **`> 2` times in a Short (`<= 65s`)** or **`> 3` times in a long-form video (`> 65s`)**, and **HARD REJECT** back-to-back scenes repeating the exact same `(plate, camera_angle)`. Every story beat needs a fresh story-specific Colored 2D Ink plate via Google Flow.
3. **Colored 2D Ink Style Lock:** Default `style: "ink"` (bold `#111111` ink outlines + rich vibrant flat-plus-one-shadow colors — NOT plain B&W stickmen). Optional `style3` dramatic colored ink allowed on crisis/verdict beats, but **HARD REJECT** mixing `style1` and `style3` cutouts inside the same frame.
4. **Max 1 Main Card / Anchor Discipline:** Anchor stat cards/badges strictly **`top-right` or `bottom-right` ONLY** (never center). Never stack competing text boxes over subtitles; zero cheap repeated rubber stamps; zero AI-prompted gibberish text inside art.
5. **Camera Choreography, Transitions, Map Routes, `pose_cycle` & Targeted `ai_loop`:** Verify angle variety (`TOP_DOWN`, `OTS`, `CUTAWAY`, `low_angle`, `side_profile`, `split_screen`), `camera.keys[]` (`focus_target`), smooth `transition_out` (`blur_cut`, `whip_pan`, `zoom_in`, `paper_rip`, `smoke_wipe`), HyperFrames connectors (`red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`), curved `waypoints` on sea/trade routes, rapid `pose_cycle` on `[VOICE:]` switches, targeted `ai_loop` (`3s`, `360p`, `1 take`, `Omni 1.2 Flash`), and `at_word`/`at_phrase` anchors.
6. **Zero-Leader-Clip & Zero-Deepfake Gate:** **HARD REJECT** any `clip` scene, official leader video/audio clip, lower-third source credit bar, or fake/deepfake AI leader speech (even inside `ai_loop`).
7. **India Map Sovereignty & Cutout Consistency:** Maps use `data/world_countries_ind_10m.geojson` so Aksai Chin, Shaksgam Valley, PoK, and Siachen are strictly inside `IND`. Outfits, hair, glasses, and palettes match `cast/narrator/cast_manifest.json` and `projects/<slug>/cast/cast_manifest.json`.
8. **2-Source Accuracy, Conversational Tone & Monetization Safety:** Every core claim maps to `sources.md` (2+ independent sources or 1 primary official doc). Respectful serious tone on crises/casualties (zero Gear 4 gags). Subtitles readable (`y = 0.88` 16:9 / `0.76` 9:16).

Output ONLY:
- Top line: `VERDICT: APPROVED` or `VERDICT: REVISE`
- If `REVISE`, numbered list: `1. sXX (Gate #): Exact issue -> concrete fix.`
