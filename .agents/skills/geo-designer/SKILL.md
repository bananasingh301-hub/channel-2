---
name: geo-designer
description: Stages Channel 2 Colored 2D Ink Explainer geo_blueprint.json scenes combining the permanent recurring narrator (cast/narrator/), per-video dynamic colored ink cast, strict literal visual matching (zero generic/empty-grid plates or misplaced FX), pixel-locked face-only lip-sync/blink variants, smart straight-vs-curved India-sovereign map routes, REAL Playwright article screenshots (zero fake text boxes), and mandatory 2s/4s pacing.
---
# Geo Designer (Channel 2)

Defer rules to `GEMINI.md`, `visual_style.md`, and `docs/SCHEMAS.md`.

1. **Permanent Recurring Narrator + Per-Video Dynamic Cast (ZERO Hand Movement on Lip-Sync/Blink):**
   - Reuse the permanent recurring narrator from `cast/narrator/` (`leader: "narrator"`) across every video.
   - Register episode-specific characters inside `projects/<slug>/cast/` via:
     `python engine/cast_manager.py --project projects/<slug> register --leader <id> --name "..." --outfit "..." --appearance "..."`
   - **STRICT LIP-SYNC & BLINK LOCK:** `_talk` and `_blink` variants MUST ONLY change the mouth (for `_talk`) or ONLY change the eyes (for `_blink`) — **ZERO hand, arm, finger, or torso movement**. Always import them with `--base-pose` so `cast_manager.py` pixel-locks the body/hands below the neck, and NEVER map a `_talk` pose from a different body stance onto `pointing` or `smirk`.
2. **Literal Story-Matched Visuals & Props (HARD RULE):**
   - Every plate MUST literally illustrate the spoken line (e.g., *"Every phone in India trusts an American satellite"* → show a smartphone GPS map + orbiting satellite over India, **NOT** an empty cafe exterior; *"Indian soldier requesting GPS in Kargil"* → show a freezing mountain command tent/ridge, **NOT** an ISRO coastal rocket launch control room).
   - **Zero Empty Grid Backdrops:** Never leave the narrator standing on a blank grid for multiple scenes when the script is describing concrete tech/events.
   - **Literal FX Only:** Use `target_reticle` strictly on military/chokepoint/satellite targets (NEVER on a coffee shop or scooter).
3. **Real Playwright Article Screenshots ONLY (Fake Boxes BANNED):**
   - **NEVER** create fake typed-out white rectangular article boxes.
   - Capture every `[ARTICLE:]` receipt directly from the verified source URL using:
     `python engine/article_clip.py capture-url "<URL>" --highlight "<exact phrase>" --out projects/<slug>/articles/<id>.png`
   - Reference that real `screenshot_path` inside `type: "article"` scenes (`render_geo.py --validate-only` hard-blocks missing `screenshot_path`).
4. **Smart Map Routing (`map_engine.py`):**
   - Domestic overland routes default to **clean straight lines** (`curve: "straight"` — no forced ovals!).
   - Use `curve: "arc"` or `waypoints[]` **ONLY** when routing around a landmass/peninsula or across open ocean.
   - Domestic `IND -> IND` routes automatically stay strictly inside `IND` and NEVER cross Pakistan or hostile territory.
5. **Hard Anti-Repetition & Mandatory `2.0s` / `4.0s` Pacing:**
   - Max **2 scenes** per plate in Shorts (`<= 65s`), max **3** in long-form; zero back-to-back duplicate `(plate, camera_angle)`.
   - Keep standard cuts **`<= 2.0s`**; active-motion holds **`<= 4.0s`** (`camera.keys[]`, `pose_cycle`, `speaking_windows`, `path_move`, `fx[]`, `stat_card`).
   - Rotate `camera_angle` across `eye_level`, `TOP_DOWN`, `OTS`, `CUTAWAY`, `low_angle`, `side_profile`, and `split_screen`; anchor stat cards strictly **`top-right` / `bottom-right` ONLY**; zero `clip` scenes, zero lower-thirds, zero deepfakes.
6. Pass `geo_blueprint.json` to `geo-shot-list-gatekeeper` before TTS/render.
