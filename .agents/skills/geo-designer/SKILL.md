---
name: geo-designer
description: Stages Channel 2 Colored 2D Ink Explainer geo_blueprint.json scenes combining the permanent recurring narrator (cast/narrator/), per-video dynamic colored ink cast, strict literal visual matching (zero generic/empty-grid plates or misplaced FX), pixel-locked face-only lip-sync/blink variants, smart straight-vs-curved India-sovereign map routes, REAL Playwright article screenshots (zero fake text boxes), and mandatory 2s/4s pacing.
---
# Geo Designer (Channel 2)

Defer rules to `GEMINI.md`, `visual_style.md`, and `docs/SCHEMAS.md`.

1. **Permanent Recurring Narrator (60-Pose Library, COMPULSORY `<= 20%` Cap!) + Per-Video Dynamic Cast:**
   - Reuse the permanent recurring narrator from `cast/narrator/` (`leader: "narrator"`, **20 base poses × 3 states `base`/`_talk`/`_blink` = 60 poses**).
   - **COMPULSORY 20% Narrator Screen-Time Cap:** On any episode with `>= 5` scenes, `leader: "narrator"` may appear in **at most `20%` of scenes** (including `split.left/right.actors`). The remaining **`>= 80%`** MUST be episode characters, unique literal plates, maps, real Playwright article screenshots, split panels, continuous connectors, and props (`render_geo.py --validate-only` hard-blocks `> 20%`).
   - Register episode-specific characters inside `projects/<slug>/cast/` via:
     `python engine/cast_manager.py --project projects/<slug> register --leader <id> --name "..." --outfit "..." --appearance "..."`
   - **STRICT LIP-SYNC & BLINK LOCK:** `_talk` and `_blink` variants MUST ONLY change the mouth (for `_talk`) or ONLY change the eyes (for `_blink`) — **ZERO hand, arm, finger, or torso movement**. Always chain them from their exact matching base pose via `reference_image` in Flow AND import with `--base-pose` so `cast_manager.py` pixel-locks the body/hands below the neck. Never assign `neutral_blink` onto `explaining` or `pointing`.
2. **Visual Story Brief (Flexible Creative Guide — NOT Forced Every Scene):**
   - Before writing `prompts.json` or calling Flow, sketch a lightweight visual brief (`projects/<slug>/visual_brief.md` or notes alongside `prompts.json`):
     - **Episode Cast Sheet (only when characters fit the story):** Pick **2–4 recurring archetypes/figures** for this episode (e.g., *border truck driver*, *customs officer*, *central banker*, *skeptical viewer*) with a locked outfit and story role so they naturally carry the `80%+` non-narrator screen time.
     - **Optional Intro Beat (first appearance only):** When a key character enters for the first time, consider a clean establishing shot (`slide_left`/`pop`, slight `focus_target` punch-in, short role label kept above `y = 0.80`). Skip intros for background extras, maps, or articles.
     - **One-Line Scene Intent → `prompts.json`:** For each scene, note *who/what owns the frame* (`hero_subject`: person, prop, map, or receipt), its literal plate prompt, and an **optional reaction arc** (`setup_pose → trigger_word → reaction_pose`) *only* where the spoken line has a turn, contradiction, or punchline. Feed Batch 1 (plates + base poses) and Batch 2 (`reference_image`-chained reaction/acting variants) directly from this brief.
     - **Gear-Matched Reaction Restraint:**
       - **Gear 1–2 (Dry Irony / Receipts):** Sharper reaction beats (`skeptical → shocked`, `smirk → side_glance`, subtle `sweat_drops`) on boasts and contradictions.
       - **Gear 3 (Strategic Chess):** Calm, analytical reactions (`thinking`, `pointing`, `holding_receipt`, map punch-in).
       - **Gear 4 (Crises / Tragedies):** Zero goofy reactions — stick to `serious_stern`, maps, and real article receipts.
   - *Keep this as creative guidance, not a rigid quota:* never force a character or gag onto a scene where a map, article clipping, or quiet establishing plate serves the story better.
3. **Google Flow Multi-Batch Queue, Fallback & Local ZIP Scraper (`tools/flow_scraper.py`):**
   - **Batch 1 (Parallel ~1s apart):** Queue all independent prompts (no `reference_image`) back-to-back in Flow so they render in parallel — target **~10–14+ unique literal Colored 2D Ink plates** per 60s video.
   - **Batch 2 (Reference-Chained):** Attach finished Batch 1 base tiles to queue dependent `_talk`, `_blink`, and camera-angle variants.
   - **Batch 3 (Optional `3s` `ai_loop`):** Video mode locked strictly to `3s`, `360p`, `1 take`, `Omni 1.2 Flash`.
   - **Model Fallback Chain:** `Nano Banana 3` (`2k`) → `Nano Banana 2.1` → `Nano Banana 2 Lite` (retry failed tiles on the lower model; NEVER silently switch to built-in `image-generator` unless all 3 Flow models hit limits).
   - **Local ZIP Download:** Close the Flow tab after rendering finishes and run `python scraper/scraper_agent.py --url "<flow-project-url>" --out projects/<slug>/downloads` (using the saved `scraper/chrome_profile/` session; never delete `scraper/`) instead of downloading one-by-one inside the browser subagent. Verify exact file count against `prompts.json`.
4. **Literal Story-Matched Visuals & Props (HARD RULE):**
   - Every plate MUST literally illustrate the spoken line (e.g., *"Every phone in India trusts an American satellite"* → show a smartphone GPS map + orbiting satellite over India, **NOT** an empty cafe exterior; *"Indian soldier requesting GPS in Kargil"* → show a freezing mountain command tent/ridge, **NOT** an ISRO coastal rocket launch control room).
   - **Zero Empty Grid Backdrops:** Never leave the narrator standing on a blank grid for multiple scenes when the script is describing concrete tech/events.
   - **Literal FX Only:** Use `target_reticle` strictly on military/chokepoint/satellite targets (NEVER on a coffee shop or scooter).
5. **Real Playwright Article Screenshots ONLY (Fake Boxes BANNED):**
   - **NEVER** create fake typed-out white rectangular article boxes.
   - Capture every `[ARTICLE:]` receipt directly from the verified source URL using:
     `python engine/article_clip.py capture-url "<URL>" --highlight "<exact phrase>" --out projects/<slug>/articles/<id>.png`
   - Reference that real `screenshot_path` inside `type: "article"` scenes (`render_geo.py --validate-only` hard-blocks missing `screenshot_path`).
6. **Smart Map Routing (`map_engine.py`):**
   - Domestic overland routes default to **clean straight lines** (`curve: "straight"` — no forced ovals!).
   - Use `curve: "arc"` or `waypoints[]` **ONLY** when routing around a landmass/peninsula or across open ocean.
   - Domestic `IND -> IND` routes automatically stay strictly inside `IND` and NEVER cross Pakistan or hostile territory.
7. **Hard Anti-Repetition (incl. `split` panels!) & Mandatory `2.0s` / `4.0s` Pacing:**
   - Max **2 scenes** per plate in Shorts (`<= 65s`), max **3** in long-form — **including `split.left/right.plate`**; zero back-to-back duplicate `(plate, camera_angle)`.
   - Keep standard cuts **`<= 2.0s`**; active-motion holds **`<= 4.0s`** (`camera.keys[]`, `pose_cycle`, `speaking_windows`, `path_move`, `fx[]`, `stat_card`).
   - Rotate `camera_angle` across `eye_level`, `TOP_DOWN`, `OTS`, `CUTAWAY`, `low_angle`, `side_profile`, and `split_screen`; anchor stat cards strictly **`top-right` / `bottom-right` ONLY**; zero `clip` scenes, zero lower-thirds, zero deepfakes.
8. Pass `geo_blueprint.json` to `geo-shot-list-gatekeeper` before TTS/render.
