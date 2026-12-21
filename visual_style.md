# Channel 2 Visual & Motion Engine (`visual_style.md`)

> **Visual Identity:** **Colored 2D Ink Explainer** — crisp Ink-Explainer clarity upgraded with **rich vibrant colors** (bold `#111111` ink outlines + flat-plus-one-shadow color fills — NEVER plain black-and-white stickmen) fused with **kinetic `2.0s` cuts / `4.0s` active camera holds**, **camera-angle variety**, **smooth transitions & diegetic FX**, **tactile paper receipts**, and **offline India-accurate colored vector maps**.
>
> Defer policy/voice rules to [`GEMINI.md`](GEMINI.md) and [`voice_style.md`](voice_style.md).

---

## 1. Colored 2D Ink Style Lock (`style="ink"` Default)
- **Linework & Color:** Uniform crisp `#111111` ink outlines with **vibrant, curated flat-plus-one-shadow colors** (navy, saffron/amber `#f59e0b`, crimson `#ef4444`, teal `#0ea5e9`, warm cream `#fdfae7`, olive/slate).
- **Full Colored Story Scenes + Clean Editorial Data Canvases:**
  - **Story Beats:** Full colored 2D ink illustrated backgrounds (`plate`) matching the location/era (parliaments, ports, shipping lanes, trading floors, historic rooms) with optional soft `plate_blur: "auto"` when the narrator speaks.
  - **Data / Receipts / Maps:** Clean warm cream `#fdfae7` / crisp white editorial canvases and flat colored vector maps (`map_engine.py` / `india_map.py`) so numbers, charts, and routes read instantly.
  - **High-Stakes Accent (`style3`):** Optional deeper high-contrast colored ink palette on Gear 4 crises, military strikes, or sharp verdict beats. Never mix conflicting cutout styles inside the same frame.
- **Permanent Recurring Narrator + Per-Video Dynamic Cast:**
  - **Narrator (`cast/narrator/`):** The exact same colored 2D ink host appears in **every** video (`neutral`, `explaining`, `pointing`, `smirk`, `skeptical`, `shocked`).
  - **Episode Cast (`projects/<slug>/cast/`):** Leaders, diplomats, bankers, and citizens are generated per video on the **exact same colored 2D ink base** so everyone belongs to one cohesive universe.

---

## 2. Mandatory `2.0s` Cut & `4.0s` Active-Hold Law
Never leave a dead static drawing sitting on screen.

| Shot Type | Max Duration | Requirement |
| :--- | :--- | :--- |
| **Standard Cut** | **`<= 2.0s` (Mandatory)** | Clean cut, new camera angle, new pose, or new visual beat every `<= 2.0s`. |
| **Active-Motion Hold** | **`2.0s – 4.0s` (Hard Cap)** | Allowed **ONLY** when visibly animated throughout via `camera.keys[]` (`zoom`/`pan`/`focus_target`), `pose_cycle` swaps, `path_move` (tankers/jets/props), animated map route draws, diegetic `fx[]`, or `stat_card` reveals. |

### Camera Choreography & Angle Variety (Ported from `change-`)
- **Angle Rotation:** Mix **`eye_level`**, **`TOP_DOWN`** (map/table/desk), **`OTS`** (over-the-shoulder), **`CUTAWAY`** (cross-section), **`low_angle`**, **`high_angle`**, **`side_profile`**, and **2-way `split_screen`**. Never ping-pong the exact same `(pose, plate, framing)` back-to-back.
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
  - `target_reticle` (red crosshair lock-on for chokepoints/strikes)
  - `smoke_plume` / `recoil_blast` / `fire_aura` (strictly for literal strikes, energy/fire, or impact beats)
  - `sweat_drops` (compact outer-temple reaction drops for Gear 1–2 sarcasm — **OFF** on Gear 4)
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
- **Targeted `3s` `ai_loop` (`360p`, `1 take`, `Omni 1.2 Flash`):** Allowed strictly for complex hero actions or living ambient loops. **HARD BAN:** zero official leader video/audio clips (`type: "clip"` disabled), zero lower-third source credits, zero living-leader deepfake speech.
- **Subtitle Safe Zone:** Keep HUDs/cards above `y = 0.80` (`16:9`) and `y = 0.68` (`9:16`). Subtitles sit at `y = 0.88` (`16:9`) / `y = 0.76` (`9:16`) — bold white with thick dark stroke, **`#FFD166` active spoken word** (`[HOST]`) and **`#7DD3FC` soft cyan** (`[VOICE:]` cameo).
- **Gear-Matched Gag Density:** Gear 1 (playful ink gags) → Gear 2 (dry irony + occasional sweat-drop) → Gear 3 (crisp maps/charts/arrows) → Gear 4 (**ZERO** goofy bubbles/gags/meme SFX).

---

## 6. Timestamp-Locked Render Pipeline
1. **Voiceover First:** Generate `[HOST]` + optional `[VOICE:]` chunks → `tools/merge_vo.py` (`-15.0 LUFS`/chunk, 48 kHz mono PCM) → `voiceover.wav`.
2. **Whisper Extraction:** `tools/run_whisper.py voiceover.wav --model small.en --glossary-file script.txt --out words_raw.json`.
3. **Script Alignment:** `python engine/animlib.py align-words words_raw.json --script script.txt --out words.json`.
4. **Word-Anchor Visual Locking:** `python tools/anchor_words.py geo_blueprint.json words.json --out geo_blueprint_timed.json`.
5. **Pre-Render 2-Sheet Asset QC:** `python engine/asset_qc.py build-sheets projects/<slug>/geo_blueprint_timed.json --assets-dir projects/<slug> --out-dir projects/<slug>/qc_sheets` → pass `asset-qc-director`.
6. **Subtitles:** `python engine/build_subtitles.py words.json --blueprint geo_blueprint_timed.json --format B --out subtitles_seed.json`.
7. **Render & Master:** `engine/render_geo.py --validate-only` → render `silent.mp4` → `geo-audio-designer/scripts/mix_audio.py` using `audio_library/` (`-14.0 ± 0.5 LUFS`, `TP = -1.5 dBTP`).
