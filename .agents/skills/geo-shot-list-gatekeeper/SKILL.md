---
name: geo-shot-list-gatekeeper
description: Pre-production 8-gate auditor for Channel 2 English Geopolitics Motion Explainer shot lists (geo_blueprint.json) strictly against E:\channel 2\GEMINI.md. Blocks unverified claims, official leader clips, lower-third credits, deepfake speech, incorrect India borders, dead static slideshows >5s, Style 1/Style 3 mixing in the same frame, and clutter before TTS/Flow/render runs.
---
# Geo Shot List Gatekeeper (8 Binary Pre-Production Gates)

Audit every scene in `geo_blueprint.json` against `E:\channel 2\GEMINI.md`:

1. **Kinetic Cold Open & 2–4s Visual Rhythm:** Opening 0–3s starts immediately with stakes/motion/map/impact card. No dead static cutout hold `> 5.0s` without a pose swap, entrance, or stat card.
2. **Anti-Monotony & Per-Video Cast Discipline:** Characters live inside `projects/<slug>/cast/` (created for this video only — no hardcoded global cast). Avoid repeating the exact same `(character, pose, background)` back-to-back.
3. **Dual-Style Mode Lock (`style1` vs `style3`):** Default ~75% `style1` (clean anime) for context/diplomacy/economy; reserve ~25% `style3` (editorial/seinen) for cold opens, threats, crises, verdicts. **HARD REJECT any scene mixing `style1` and `style3` cutouts inside the same frame.**
4. **Max 1 Main Card / Overlay Discipline:** Never stack multiple competing text boxes over subtitles. Zero AI-prompted gibberish readable text inside generated character art.
5. **Continuous Motion, `pose_cycle` & Targeted `ai_loop` Layers:** Defer visual craft to `visual_style.md` (`motion_design/tokens.css`, `grain_tile.png`, continuous connectors: `red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`). Allow rapid in-place **`pose_cycle` / `POSE_SEQUENCE`** swaps on `[VOICE:]` switches & questions (`I9O5UBbLcjU` pattern, `0.10s` squash-pop), plus targeted **`ai_loop`** (`3s`, `360p`, `1 take` only, `Omni 1.2 Flash`) for complex action/ambient loops. Keep cards **`top-right` / `bottom-right` ONLY** (never center), no cheap repeated rubber stamps. Word-lock key beats with `at_word`/`at_phrase`.
6. **Zero-Leader-Clip & Zero-Deepfake Gate:** **HARD REJECT** any `clip` scene, official leader video/audio clip, lower-third source credit bar, or fake/deepfake AI leader speech (even inside `ai_loop`).
7. **India Map Sovereignty & Cutout Consistency:** Maps use `data/world_countries_ind_10m.geojson` so Aksai Chin, Shaksgam Valley, PoK, and Siachen are strictly inside `IND`. Character outfits, hair, glasses, and palettes match `projects/<slug>/cast/cast_manifest.json` across `style1` and `style3`. Keyed PNGs have zero enclosed background holes or edge fringe.
8. **2-Source Accuracy, Conversational Tone & Monetization Safety:** Every core claim maps to `sources.md` (2+ independent sources or 1 primary official doc). Respectful serious tone on crises/casualties. Subtitles readable (`y = 0.88` 16:9 / `0.76` 9:16).

Output ONLY:
- Top line: `VERDICT: APPROVED` or `VERDICT: REVISE`
- If `REVISE`, numbered list: `1. sXX (Gate #): Exact issue -> concrete fix.`
