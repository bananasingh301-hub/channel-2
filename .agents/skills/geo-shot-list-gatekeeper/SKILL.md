---
name: geo-shot-list-gatekeeper
description: Pre-production 8-gate auditor for Channel 2 Colored 2D Ink Explainer shot lists (geo_blueprint.json) strictly against GEMINI.md and visual_style.md. Blocks fake rectangular article boxes (requires real Playwright screenshot_path), literal visual/prop mismatches, cross-stance lip-sync hand jumps, hostile-territory map routes, plate repetition, static holds >2.0s or active holds >4.0s, and official leader clips/deepfakes.
---
# Geo Shot List Gatekeeper (8 Binary Pre-Production Gates)

Audit every scene in `geo_blueprint.json` against `GEMINI.md` and `visual_style.md`:

1. **Kinetic Cold Open & Mandatory `2.0s` / `4.0s` Pacing:** Opening 0–3s starts immediately with stakes/motion/map/impact card. **HARD REJECT** any static `cutout`/`split` hold **`> 2.0s`** without active motion (`camera.keys[]`, `pose_cycle`/`poses`, `speaking_windows`, `path_move`, `fx[]`, or `stat_card`) and any `cutout`/`split` hold **`> 4.0s`**.
2. **Hard Anti-Repetition (incl. `split` panels), Compulsory `<= 20%` Narrator Cap & Literal Visuals:** Recurring host comes from `cast/narrator/` (60-pose library); episode-specific characters live in `projects/<slug>/cast/`. **HARD REJECT** if `leader: "narrator"` exceeds **`20%` of scenes** (on `>= 5` scenes, including `split` panels), any plate reused **`> 2` times in a Short (`<= 65s`)** or **`> 3` times in a long-form video (`> 65s`)** *(counting `split.left/right.plate`)*, back-to-back identical `(plate, camera_angle)`, empty blank grids on concrete story beats, or literal visual mismatches (e.g., cafe exterior for a phone+satellite line, rocket launchpad for a Kargil soldier, or `target_reticle` on a coffee shop).
3. **Colored 2D Ink Lock & Strict Face-Only Lip-Sync/Blink:** Default `style: "ink"`. **HARD REJECT** mixing `style1`/`style3` in the same frame, or assigning a `talk_pose`/`blink_pose` from a different body stance (lip-sync/blink variants MUST freeze 100% of hands/arms/torso — mouth or eyes ONLY).
4. **Real Playwright Article Screenshots ONLY (Zero Fake Boxes) & Anchor Discipline:** **HARD REJECT** any `type: "article"` scene without a real Playwright-captured `screenshot_path` (`article_clip.py capture-url`). Anchor stat cards strictly **`top-right` or `bottom-right` ONLY** (never center); zero cheap repeated rubber stamps.
5. **Smart Map Routing, Camera Choreography & Targeted `ai_loop`:** Domestic overland map routes use clean straight lines (no forced oval arcs; use `arc`/`waypoints` ONLY for sea lanes/landmass detours) and NEVER cross hostile territory (e.g., `IND -> IND` supply lines must stay strictly inside `IND`, never through `PAK`). Verify camera-angle variety, `camera.keys[]`, smooth `transition_out`, targeted `3s` `360p` `ai_loop`, and `at_word`/`at_phrase` anchors. *(Advisory, NOT a blocker: check that key characters introduced for the first time have clean framing and that reaction beats feel gear-appropriate without forcing them onto map/article scenes.)*
6. **Zero-Leader-Clip & Zero-Deepfake Gate:** **HARD REJECT** any `clip` scene, official leader video/audio clip, lower-third source credit bar, or fake/deepfake AI leader speech (even inside `ai_loop`).
7. **India Map Sovereignty & Cutout Consistency:** Maps use `data/world_countries_ind_10m.geojson` so Aksai Chin, Shaksgam Valley, PoK, and Siachen are strictly inside `IND`.
8. **2-Source Accuracy, Conversational Tone & Monetization Safety:** Every core claim maps to `sources.md` (2+ independent sources or 1 primary official doc). Respectful serious tone on crises/casualties (zero Gear 4 gags). Subtitles readable (`y = 0.88` 16:9 / `0.76` 9:16).

Output ONLY:
- Top line: `VERDICT: APPROVED` or `VERDICT: REVISE`
- If `REVISE`, numbered list: `1. sXX (Gate #): Exact issue -> concrete fix.`
