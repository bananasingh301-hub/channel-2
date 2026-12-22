---
name: geo-designer
description: Stages Channel 2 Colored 2D Ink Explainer geo_blueprint.json scenes combining the permanent recurring narrator (cast/narrator/, <= 20% cap), per-video dynamic colored ink cast (including stylized 2D ink leaders/people when the script fits), strict literal visual matching (max 1 blank-grid cutout), pixel-locked face-only lip-sync/blink + Batch 2 reaction poses, maps strictly for routes/locations, REAL Playwright article screenshots (<= 20s total across the whole video), separate plates for kinetic split scenes, style3 dramatic contrast, and mandatory 2s/4s pacing.
---
# Geo Designer (Channel 2)

Defer rules to `GEMINI.md`, `visual_style.md`, and `docs/SCHEMAS.md`.

1. **Permanent Recurring Narrator (60-Pose Library, COMPULSORY `<= 20%` Cap) + Per-Video Dynamic Cast:**
   - Reuse the permanent recurring narrator from `cast/narrator/` (`leader: "narrator"`, **20 base poses × 3 states `base`/`_talk`/`_blink` = 60 poses**).
   - **COMPULSORY 20% Narrator Screen-Time Cap:** On any episode with `>= 5` scenes, `leader: "narrator"` may appear in **at most `20%` of scenes** (including `split.left/right.actors`) so the video never feels repetitive. The remaining **`>= 80%`** showcases episode characters, literal story-matched plates, maps (routes/locations only), real Playwright article screenshots (`<= 20s` total), split panels, continuous connectors, and props (`render_geo.py --validate-only` hard-blocks `> 20%`).
   - **Stylized 2D Ink Leaders & People ARE Allowed:** Channel 2 ONLY bans **real-world video/audio clips** (news footage, official leader clips) and **deepfake speech** — it does **NOT** ban stylized Colored 2D Ink illustrations or cutouts of real politicians, leaders, or people. Never add `"NO real politician likenesses"` or `"zero people"` when the spoken line actually calls for a leader or person.
   - Register episode-specific characters inside `projects/<slug>/cast/` via:
     `python engine/cast_manager.py --project projects/<slug> register --leader <id> --name "..." --outfit "..." --appearance "..."`
   - **STRICT LIP-SYNC & BLINK LOCK:** `_talk` and `_blink` variants MUST ONLY change the mouth (for `_talk`) or ONLY change the eyes (for `_blink`) — **ZERO hand, arm, finger, or torso movement**. Always chain them from their exact matching base pose via `reference_image` in Flow AND import with `--base-pose` so `cast_manager.py` auto-locks the body/hands outside the head column. Never assign `neutral_blink` onto `explaining` or `pointing`.
2. **Visual Story Brief (Script-First Creative Guide):**
   - Before writing `prompts.json` or calling Flow, check the exact estimated runtime from `tools/lint_script.py` (or actual `voiceover.wav` duration when VO is generated first) and sketch a lightweight visual brief (`projects/<slug>/visual_brief.md`):
     - **Episode Cast Sheet (only when characters fit the story):** Pick **2–4 recurring characters/archetypes** for this episode with locked outfits and roles (real leaders in stylized 2D ink, diplomats, analysts, viewer skeptic, etc.).
     - **Optional Intro Beat (first appearance only):** When a key character enters for the first time, consider a clean establishing shot (`slide_left`/`pop`, slight `focus_target` punch-in, short role label kept above `y = 0.80`).
     - **One-Line Scene Intent → `prompts.json`:** Note `hero_subject`, literal plate prompt that fits the exact spoken line, `style` (`"ink"` default vs. `"style3"` for crisis/war/high-stakes/verdict contrast on **plate-only / map / article / connector beats** — never mix inside the same frame, and never put an `ink`-only actor cutout inside a `style3` scene unless matching `style3` cutouts are generated), and optional reaction arc (`setup_pose → trigger_word → reaction_pose`) where the spoken line has a turn or punchline.
     - **Gear-Matched Reaction Restraint:** Gear 1–2 (sharper dry-irony reactions) → Gear 3 (calm analytical reactions) → Gear 4 (**ZERO** goofy reactions — `serious_stern`, maps, and real article receipts only).
3. **Google Flow Multi-Batch Queue, Plate Budget, Fallback & Local Downloader (`tools/flow_scraper.py`):**
   - **Batch 1 (Parallel ~1s apart):** Queue all independent prompts (no `reference_image`) back-to-back in Flow so they render in parallel.
     - **Plate Budget:** Shorts (`<= 65s`) target **`~10–14+` unique plates**; Long-form (`> 65s`) budget **`~8–10` unique plates per minute of non-map/article/connector runtime** (matching `tools/lint_script.py`'s suggested plate range) so `<= 4.0s` holds and `<= 3×` reuse caps are never strained.
   - **Batch 2 (Reference-Chained Acting, Reactions & Lip-Sync):** Attach finished Batch 1 base tiles as `reference_image` to queue:
     - **2–3 Pose-0-locked acting/reaction poses** for key recurring episode characters (so `pose_cycle` works instead of single-pose statues), AND
     - Exact matching `_talk`, `_blink`, and camera-angle variants.
   - **Batch 3 (Optional `3s` `ai_loop`):** Video mode locked strictly to `3s`, `360p`, `1 take`, `Omni 1.2 Flash`.
   - **Clean Flow Prompt Hygiene:** NEVER paste raw `#HEX` color codes (e.g., `#FDFAE7`, `#F59E0B`) or bracketed layout tags (`[LEFT_OPEN]`, `[RIGHT_OPEN]`) inside the actual Flow prompt text strings — keep layout notes as JSON metadata and translate colors/framing into natural art descriptions (*"warm cream paper"*, *"subject framed on the right third with uncluttered wall space on the left"*).
   - **Model Fallback Chain:** `Nano Banana 3` (`2k`) → `Nano Banana 2.1` → `Nano Banana 2 Lite` (retry failed tiles on the lower model; NEVER silently switch to built-in `image-generator` unless all 3 Flow models hit limits).
   - **Local Download:** Close the Flow tab after rendering finishes and run `python tools/flow_scraper.py --url "https://flow.google.com/project/<id>" --out projects/<slug>/downloads` (uses `tools/chrome_profile/`; run `--login` once if signed out) instead of downloading one-by-one inside the browser subagent. Verify exact file count against `prompts.json`.
4. **Literal Story-Matched Visuals, Separate Split Plates & Tonal Contrast (HARD RULES):**
   - Every plate MUST literally fit the spoken line — never force filler objects when a leader/person fits the line, and never force characters onto beats where a literal scene, map, or receipt fits better.
   - **No Baked Split-Screens:** For any side-by-side comparison or contrast beat, generate **two separate plates** (`*_left` and `*_right`) and stage them in a kinetic `type: "split"` scene — NEVER bake a static 2-panel split into a single 16:9 image.
   - **`style3` Dramatic Contrast:** Use `style: "ink"` as default and switch to `style: "style3"` (high-contrast dramatic colored 2D ink) on crisis, war/blockade, or sharp verdict beats so high-stakes chapters visually stand apart from lighter beats. Because `cast_manager.py` does not fall back from `style3` to `ink`, keep `style: "style3"` on **plate-only / map / article / connector beats** unless matching `style3` actor cutouts exist (zero `ink`/`style1` + `style3` mixing in the same frame).
   - **Blank-Grid Cap (Enforced in `render_geo.py`):** Max **1** `cutout` scene without a `plate` per episode (`>= 4` scenes).
   - **Literal FX Only:** Use `target_reticle` strictly on military/chokepoint/satellite targets; use `cinematic_fx` / `procedural_fx` overlays (e.g., `sweat_drops`) instead of baking static comic sweat lines into plates.
5. **Real Playwright Article Screenshots ONLY (`<= 20.0s` Total Cap Across Whole Video):**
   - Capture every `[ARTICLE:]` receipt directly from the verified source URL using:
     `python engine/article_clip.py capture-url "<URL>" --highlight "<exact phrase>" --out projects/<slug>/articles/<id>.png`
   - Reference that real `screenshot_path` inside `type: "article"` scenes (`render_geo.py --validate-only` hard-blocks missing or nonexistent `screenshot_path`).
   - **HARD TOTAL CAP (Enforced in `render_geo.py`):** Total combined screen time of ALL `type: "article"` scenes across the entire video MUST be **`<= 20.0s`** (keep each receipt punchy — e.g., 3–4s each — never exceeding 20s total).
6. **Maps STRICTLY for Routes & Locations + HyperFrames Connectors:**
   - **Maps (`map_engine.py` & `india_map.py`):** Use maps **ONLY** to explain **routes** or **locations/geography** — never as generic filler backgrounds. Domestic overland routes default to **clean straight lines** (`curve: "straight"` — no forced ovals); use `curve: "arc"` or `waypoints[]` **ONLY** when routing around a landmass/peninsula or across open ocean. Domestic `IND -> IND` routes automatically stay strictly inside `IND` and NEVER cross Pakistan or hostile territory.
   - **HyperFrames Connectors:** Keep using continuous connectors (`red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`) at major chapter/beat shifts for high-craft transitions.
7. **Hard Anti-Repetition (incl. `split` panels) & Mandatory `2.0s` / `4.0s` / `6.0s` Pacing:**
   - Max **2 scenes** per plate in Shorts (`<= 65s`), max **3** in long-form — **including `split.left/right.plate`**; zero back-to-back duplicate `(plate, camera_angle)`.
   - Keep standard cuts **`<= 2.0s`**; active-motion holds **`<= 4.0s`**; `map`/`article` holds **`<= 6.0s`**.
   - Rotate `camera_angle` across `eye_level`, `TOP_DOWN`, `OTS`, `CUTAWAY`, `low_angle`, `side_profile`, and `split_screen`; anchor stat cards strictly **`top-right` / `bottom-right` ONLY**; zero `clip` scenes, zero lower-thirds, zero deepfakes.
8. Pass `visual_brief.md` + `prompts.json` (pre-Flow) and `geo_blueprint.json` (pre-render) to `geo-shot-list-gatekeeper` before Flow/TTS/render.
