# Channel 2 Visual & Motion Engine (`visual_style.md`)

> **Visual Identity:** **Pure Photorealistic DSLR Documentary** (`style="dslr"` default — zero pasted 2D cartoon cutouts on DSLR plates, high-budget 24–35mm real-world photography + physical visual gags) fused with **kinetic `0–3s` cold opens & `2.0s` cuts / `4.0s` active camera holds**, **aggressive `focus_target` (`1.0–3.2x`) camera choreography & angle variety**, **diegetic `motion_cards.py` UI**, **smooth transitions & diegetic FX**, **mandatory `3s` `360p` `Omni 1.2 Flash` `ai_loop` clips (`>= 2` Shorts / `>= max(2, runtime_s // 60)` Long-Form)**, **real Playwright-captured article screenshots (`<= 20.0s` total)**, and **offline India-accurate vector maps (routes & locations only)**.
>
> Defer policy/voice rules to [`GEMINI.md`](GEMINI.md) and [`voice_style.md`](voice_style.md).

---

## 0. Pure Photorealistic DSLR World (`style="dslr"` Default — Ported from `change-`)

Channel 2 uses **Pure Photorealistic DSLR Documentary photography** (`style="dslr"`) — **never** mixing 2D cartoon/ink cutouts onto DSLR backgrounds.
- **60-65%+ Unified Full-Frame DSLR Shots & Physical Visual Gags (`actors: []`):** Every explanatory beat is a cohesive full-frame DSLR photograph or **3s `360p` `1 take` `Omni 1.2 Flash` hero video clip** (`>= 2` Shorts / `>= 1 per minute` Long-Form). Expressive visual gags are photographed as **real physical objects** (a real yellow auction tag hanging off a real S-400 launcher, a heavy iron padlock resting on a wax-sealed treaty on a mahogany desk, a red `"REMOVED"` stamp on a printed F-35 dossier).
- **Auto Shallow-DoF Bokeh (`plate_blur: "auto"`):** Sharp (`sigma = 0.0`) when `actors: []`; automatic DSLR shallow-DoF blur (`sigma = 4.8px`) whenever foreground subjects/elements are composited.
- **0:00-0:03 Kinetic Cold Open:** Frame 0 starts mid-action at `0.00s` (3s hero clip, immediate camera punch-in `1.0->1.35x` within `0.0-0.5s`, or `0.25-0.50s` micro-beats + Frame-0 impact SFX).
- **Aggressive Camera Choreography (`focus_target` `1.0-3.2x`):** Mix `TOP_DOWN`, `OTS_BACK_OF_HEAD`, `CUTAWAY_CROSS_SECTION`, `low_angle`, `high_angle`, `side_profile`, and `split_screen`. Never hold a plate flat at `1.0x`.
- **Diegetic In-World UI (`scene["cards"]` via `engine/motion_cards.py`):** Use `doc_card`, `price_tag`, `flip_counter`, `calendar_flip`, `calendar_grid`, `phone_ui`, `vs_split`, `ink_markup`, and `comic_bubble` (max 1 text overlay per scene, above subtitle safe zone; `pointer_label` lives in `fx[]` via `cinematic_fx.py`).

### Photorealistic DSLR Prompt Templates (Google Flow)
- **Standard / Establishing Geopolitics Scene:** `Photorealistic DSLR wide-angle photograph of [exact real-world diplomatic/military setting, hardware, lighting], 24mm lens, crisp natural/cinematic directional light, unobstructed foreground plane, straight horizon, deep focus, zero text overlays, 8k documentary detail, [9:16 OR 16:9].`
- **Physical Editorial Visual Gag (Hero Object):** `Photorealistic DSLR close-up photograph of [concrete physical metaphor — e.g., real S-400 launcher with a weathered yellow auction tag / mahogany desk with a wax-sealed treaty locked by a heavy iron padlock], 35mm lens, dramatic directional studio/natural light, shallow background depth, crisp tactile texture, 8k detail, [9:16 OR 16:9].`
- **`TOP_DOWN` / Overhead Briefing / Map Table:** `Photorealistic DSLR strict 90-degree top-down overhead photograph looking straight down at [war room table / port terminal / missile tarmac / dossier], crisp editorial lighting, 8k detail, [9:16 OR 16:9].`
- **`OTS_BACK_OF_HEAD` Over-the-Shoulder Depth:** `Photorealistic DSLR over-the-shoulder perspective photograph looking past a softly blurred foreground shoulder toward [briefing podium / Kremlin walls / fighter hangar], shallow depth-of-field, 8k detail, [9:16 OR 16:9].`
- **`CUTAWAY_CROSS_SECTION` Architectural / Infrastructure Cutaway:** `Photorealistic DSLR architectural cross-section cutaway photograph slicing cleanly vertically through [underground bunker / pipeline / naval hull / radar dome] revealing interior mechanics, crisp lighting, zero text, 8k detail, [9:16 OR 16:9].`
- **`X_LATERAL` / `Z_PERSPECTIVE` Motion Plates:** Strictly 90-degree broadside (`X_LATERAL`) or one-point vanishing-point (`Z_PERSPECTIVE`) DSLR framing for convoys, runways, and shipping lanes.

## 1. Legacy Ink Reference (Superseded by Section 0 Pure DSLR — Backward-Compatible Only)
- **Linework & Color:** Uniform crisp `#111111` ink outlines with **vibrant, curated flat-plus-one-shadow colors** (navy, saffron/amber `#f59e0b`, crimson `#ef4444`, teal `#0ea5e9`, warm cream `#fdfae7`, olive/slate). *(Translate colors into natural words inside Google Flow prompts — never paste raw `#HEX` strings or bracketed `[LEFT_OPEN]`/`[RIGHT_OPEN]` tags into Flow prompt text.)*
- **Full Colored Story Scenes + Real Article Screenshots + Offline Maps:**
  - **60-65%+ Unified Full-Frame Editorial Visual Gags (HARD RULE):** Target **60-65%+** of all scenes as **unified full-frame story-object plates (`actors: []`)**, maps, mobile-zoomed article receipts, or `ai_loop` motion clips — where the entire frame is one cohesive editorial visual (e.g., an S-400 launcher wearing a `"FOR SALE"` tag, a treaty blueprint locked with a red wax padlock, an F-35 hangar slot stamped `REMOVED`). Cap pasted cutout-actor scenes (`actors` non-empty) at **`<= 40%`** (`<= 20%` narrator + `<= 20%` episode cast reactions/speaking cameos).
  - **Zero Boring 0-3s Opener:** Shorts (`<= 65s`) MUST open at `0.00s` on a punchy unified visual gag/object or action beat — never on the narrator standing beside a generic screen.
  - **Anti-Cliché Visual Discipline:** Never fall back on generic jail bars, sniper scopes/bombed craters, or abstract glowing cyber screens when a concrete real-world object or diplomatic/military mechanism tells the beat literally.
  - **Portrait Article Readability:** On `9:16` Shorts, capture with `--portrait` (`430x932`) and let `article_clip.py` tight-crop around the headline/highlight so text fills ~92% of screen width over a sleek dark-slate backdrop.
  - **Story Beats:** Full colored 2D ink illustrated backgrounds (`plate`) literally matching the spoken line (max 1 blank-grid cutout per episode; `plate_blur: "auto"` applies subtle shallow DoF when a character is present).
  - **Separate Split Plates:** For side-by-side comparisons, generate **two separate same-style plates** (`*_left` and `*_right`) and stage them in kinetic `type: "split"` scenes — never bake a static 2-panel split into one 16:9 image, and never mix `ink` + `style3` across a split pair.
  - **Article Receipts (`<= 20.0s` Total Cap):** Real webpage screenshots captured via `python engine/article_clip.py capture-url "<URL>" --highlight "<phrase>" --out projects/<slug>/articles/<id>.png` with an animated yellow highlighter sweep. Fake typed-out rectangular article boxes are hard-banned, and **total combined `type: "article"` screen time MUST be `<= 20.0s` across the entire video** (enforced in `render_geo.py --validate-only`).
  - **Maps (Routes & Locations ONLY):** Flat colored vector maps (`map_engine.py` / `india_map.py`; pass `style="dslr"` on DSLR episodes — standalone CLI defaults to legacy `style="ink"`) used **strictly** to explain routes or locations/geography (never generic filler). Straight-by-default overland routes; curved `waypoints[]` / `curve: "arc"` only for sea lanes or landmass detours. Domestic `IND -> IND` routes never cross Pakistan.
  - **High-Stakes Accent (`style3`):** Deeper high-contrast colored ink palette on crisis, war/blockade, or sharp verdict beats. **Important:** `cast_manager.py` does NOT fall back from `style3` to `ink`, so use `style: "style3"` on **plate-only / map / article / connector beats** unless matching `style3` actor cutouts are generated. Never mix conflicting cutout styles inside the same frame.
- **Permanent Recurring Narrator (60-Pose Library, Compulsory `<= 20%` Cap) + Per-Video Dynamic Cast:**
  - **Narrator (`cast/narrator/`):** The exact same colored 2D ink host appears across episodes (**20 base poses × 3 pixel-locked states `base`/`_talk`/`_blink` = 60 poses**), capped at **`<= 20%` of scenes** (enforced in `render_geo.py --validate-only`).
  - **Episode Cast (`projects/<slug>/cast/`):** Leaders, diplomats, bankers, and citizens are generated per video on the **exact same colored 2D ink base** so everyone belongs to one cohesive universe. Stylized Colored 2D Ink illustrations/cutouts of real politicians and leaders ARE allowed whenever they fit the script (only real-world video/audio clips and deepfake speech are banned). Queue **2–3 Pose-0-locked acting/reaction poses** in Flow Batch 2 for key recurring episode characters alongside `_talk` (speaking characters only) and `_blink` (visible eyes only).
  - **Spaced Face-Only Lip-Sync & Blink:** `_talk` and `_blink` variants are imported with `--base-pose` so `cast_manager.py` auto-detects the head column and neck pinch and keeps 100% of body/arms/raised hands pixel-frozen. `render_geo.py` spaces mouth flaps naturally (`lip_open_s=0.22`, `lip_gap_s=0.28`, `pose_settle_gap_s=0.25`).

---

## 2. Mandatory `2.0s` Cut, `4.0s` Active-Hold & Anti-Repetition Laws
Never leave a dead static drawing sitting on screen.

| Shot Type | Max Duration | Requirement |
| :--- | :--- | :--- |
| **Standard Cut** | **`<= 2.0s` (Mandatory)** | Clean cut, new camera angle, new pose, or new visual beat every `<= 2.0s`. |
| **Active-Motion Hold** | **`2.0s – 4.0s` (Hard Cap)** | Allowed **ONLY** when visibly animated throughout via `camera.keys[]` (`zoom`/`pan`/`focus_target`), `pose_cycle` swaps, `speaking_windows`, `path_move`, diegetic `fx[]`, or `stat_card` reveals. |
| **Map / Article Hold** | **`<= 6.0s` (Hard Cap)** | Split longer map/article explanations into tighter zoom beats or cuts; total combined `article` time **`<= 20.0s`** across the whole video. |
| **Mandatory `ai_loop` Floor** | **`>= 2` Short / `>= 1/min` Long** | Every episode (`>= 30s`) MUST include `3s` `360p` `1 take` `Omni 1.2 Flash` `ai_loop` clips (`>= 2` Shorts `<= 65s`, `>= max(2, int(runtime_s // 60))` Long-Form `> 65s`, enforced in `render_geo.py --validate-only`). |
| **Plate Budget & Reuse Cap** | **2× Short / 3× Long** | Target `~10–14+` unique plates per 60s Short and `~8–10` per non-map/article/connector minute in long-form (`lint_script.py` prints exact target). Counts both normal scenes and `split.left/right.plate`; zero back-to-back identical `(plate, camera_angle)`; max 1 blank-grid cutout per episode. |

### Camera Choreography & Angle Variety
- **Angle Rotation:** Mix **`eye_level`**, **`TOP_DOWN`** (map/table/desk), **`OTS`** / **`OTS_BACK_OF_HEAD`** (over-the-shoulder), **`CUTAWAY`** / **`CUTAWAY_CROSS_SECTION`** (cross-section), **`low_angle`**, **`high_angle`**, **`side_profile`**, and **2-way `split_screen`**. Never ping-pong the exact same `(pose, plate, framing)` back-to-back.
- **`camera.keys[]` + `focus_target` (`1.0–3.2x`):** Punch in onto `"narrator:head"`, a guest's shocked expression, or a focal prop (`"<id>:center"`), pull back to reveal context, or add subtle `handheld: true` sway on tense beats.
- **Grounded Life (`procedural_fx.py`):** Standing cutouts use subtle ribcage breathing (`eval_grounded_breathing`, zero flag sway) + optional contact shadows (`shadow: true`), and colored plates can use `living_plate` mesh warp for waving flags or water ripples.

---

## 3. Smooth Transitions, Continuous Connectors & Diegetic FX
Pair crisp hard cuts with kinetic transitions so 2-second pacing feels smooth, never choppy:

- **Engine Transitions (`render_geo.py` `transition_out`):** `blur_cut`, `whip_pan`, `whip_blur`, `zoom_in`, `zoom_out`, `flash_cut`, `paper_rip`, `smoke_wipe`, `crossfade`.
- **HyperFrames Continuous Connectors (`render_continuous.py`):**
  - **`red_bar_slit`:** Red slash widens edge-to-edge and splits into the next scene.
  - **`orb_color_flood`:** Map pin / yellow orb expands to iris-reveal a warm `#fdfae7` receipt card.
  - **`portal_rewind`:** Red-ring portal opens onto a speeding horizontal year tape (`2026 → 1987`) for **`ARCHIVES`** precedents.
  - **`line_to_route`:** Underline stretches seamlessly into an India-accurate map shipping/strike arc.
  - **`india_map_camera`:** Smooth SVG/GSAP camera glide over `data/world_countries_ind_10m.geojson`.
- **Diegetic Explainer FX (`cinematic_fx.py` & `procedural_fx.py`):**
  - `pointer_label` (curved arrow + bold label pointing at any subject/detail)
  - `spinning_clock` (translucent spinning clock for time skips)
  - `target_reticle` (red crosshair lock-on strictly for military/chokepoint/satellite targets; tracks `actor_id`)
  - `smoke_plume` / `recoil_blast` / `fire_aura` (strictly for literal strikes, energy/fire, or impact beats)
  - `sweat_drops` (compact outer-temple reaction drops tracking `actor_id` / `attach_to` for Gear 1–2 sarcasm — **OFF** on Gear 4)
- **Motion Physics:** Arrivals use `power4.out` / `expo.out` (land cleanly, zero idle wobble); serious UI/titles have **zero bounce**. Use pre-baked `motion_design/assets/grain_tile.png` (never live SVG `<feTurbulence>`).

---

## 4. India Map Sovereignty Rule (HARD BLOCKER)
- **Aksai Chin, Shaksgam Valley, PoK (Azad Kashmir & Gilgit-Baltistan), and Siachen Glacier MUST always appear strictly inside India (`IND`).**
- **NEVER** render default online map tiles or HyperFrames' built-in `world-map` GeoJSON as-is.
- Always render from **`data/world_countries_ind_10m.geojson`** (`india_map.py verify` + `tests/test_geo_pipeline.py`).

---

## 5. Layout Discipline, Cameos & Subtitles
- **Voice Tells the Story, Screen Shows the Spreadsheet:** Spoken narration stays at max 1 number/date per sentence; visual cards/receipts carry the multi-stat breakdown.
- **Card Anchor Rule:** **NEVER** place a text box, badge, or stat card in the **center** covering the hero subject. Anchor callouts/stat cards strictly **`top-right`** or **`bottom-right`** above the subtitle safe zone.
- **NO Cheap Repeated Stamps:** Keep on-screen graphics clean, minimal, and story-driven — no slapped-on rubber stamps.
- **Voice-Switch `pose_cycle`:** On `[VOICE: <role>]` switches or skeptic questions, cycle **2–4 Pose-0-locked colored ink poses** in-place (`interval_s: 0.40–0.50`) with a crisp `0.10s` `±5%` squash-pop.
- **Mandatory `3s` `ai_loop` (`360p`, `1 take`, `Omni 1.2 Flash`):** Required **`>= 2`** per Short (`<= 65s`) and **`>= max(2, int(runtime_s // 60))`** per long-form (`> 65s`) for complex hero actions or living ambient loops. **HARD BAN:** zero real-world news/official leader video/audio clips (`type: "clip"` disabled), zero lower-third source credits, zero living-leader deepfake speech.
- **Subtitle Safe Zone:** Keep HUDs/cards above `y = 0.80` (`16:9`) and `y = 0.68` (`9:16`). Subtitles sit at `y = 0.88` (`16:9`) / `y = 0.76` (`9:16`) — bold white with thick dark stroke, **`#FFD166` active spoken word** (`[HOST]`) and **`#7DD3FC` soft cyan** (`[VOICE:]` cameo).
- **Gear-Matched Gag Density:** Gear 1 (playful ink gags) → Gear 2 (dry irony + occasional sweat-drop) → Gear 3 (crisp maps/charts/arrows) → Gear 4 (**ZERO** goofy bubbles/gags/meme SFX).

---

## 6. Timestamp-Locked Render Pipeline
1. **Lint Script & Sources (with WPM Runtime & Plate Budget):** `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md`.
2. **Voiceover First:** Generate `[HOST]` + optional `[VOICE:]` chunks → `tools/merge_vo.py` (`-15.0 LUFS`/chunk, 48 kHz mono PCM) → `voiceover.wav`.
3. **Whisper Extraction:** `tools/run_whisper.py voiceover.wav --model small.en --glossary-file script.txt --out words_raw.json`.
4. **Script Alignment:** `python engine/animlib.py align-words words_raw.json --script script.txt --out words.json`.
5. **Word-Anchor Visual Locking:** `python tools/anchor_words.py geo_blueprint.json words.json --out geo_blueprint_timed.json --strict`.
6. **Pre-Render 2-Sheet Asset QC:** `python engine/asset_qc.py build-sheets projects/<slug>/geo_blueprint_timed.json --assets-dir projects/<slug> --out-dir projects/<slug>/qc_sheets` → pass `asset-qc-director`.
7. **Subtitles:** `python engine/build_subtitles.py words.json --blueprint geo_blueprint_timed.json --format B --out subtitles_seed.json`.
8. **Render & Master:** `engine/render_geo.py --validate-only` → render `silent.mp4` → `geo-audio-designer/scripts/mix_audio.py` using `audio_library/` (`-14.0 ± 0.5 LUFS`, `TP = -1.5 dBTP`).
