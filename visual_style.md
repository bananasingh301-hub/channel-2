# Channel 2 Visual & Motion Engine (`visual_style.md`)

> **Visual Identity:** Clean sequence of downloaded Google Flow images (`type: "image"`) combined with **offline India-accurate animated maps (routes & locations only)**, **HyperFrames continuous inserts**, **real Playwright-captured article screenshots (`<= 20.0s` total)**, **kinetic `2.0s` cuts / `4.0s` active camera holds**, **smooth transitions**, and **diegetic motion cards / FX**.
>
> Defer policy/voice rules to [`GEMINI.md`](GEMINI.md) and [`voice_style.md`](voice_style.md).

---

## 1. Streamlined Visual Model

- **Downloaded Google Flow Images (`type: "image"`):** Paste `script_for_flow.txt` into Google Flow, download images in order, strip corner watermarks with **`tools/watermark_remover.py`**, and sequence them cleanly in `geo_blueprint.json`.
- **Single Unified Theme (`default` / `ink`):** No multi-style image-generation toggles, no pasted character/cutout layers, no lip-sync sprites, and no 3-second `ai_loop` video clips.
- **Separate Split Panels (`type: "split"`):** Place two downloaded images side-by-side in `left.plate` and `right.plate`.
- **Visual Gags via `[HYPERFRAME:]` Only:** Any visual gag must use the existing `[HYPERFRAME:]` cue and stay strictly within its runtime-scaled cap.
- **60s Shorts Cue-Type Cap:** In `~60s` Shorts, use **at most TWO** of `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` (never all three).
- **Real Playwright Article Screenshots (`<= 20.0s` Total Cap):** Capture real source webpages via `python engine/article_clip.py capture-url "<URL>" --highlight "<phrase>" --out projects/<slug>/articles/<id>.png` (`--portrait` on `9:16` Shorts). Fake text-only article boxes are hard-banned.
- **Offline India-Sovereign Maps (`engine/map_engine.py`, `engine/india_map.py`):** Used **strictly** for routes or locations/geography (never generic filler). Uses `data/world_countries_ind_10m.geojson` (`style="ink"` default). Straight-by-default overland routes; curved `waypoints[]` / `curve: "arc"` only for sea lanes or landmass detours. Domestic `IND -> IND` routes never cross Pakistan.
- **Diegetic Data Cards (`scene["cards"]` via `engine/motion_cards.py`):** `doc_card`, `price_tag`, `flip_counter`, `calendar_flip`, `calendar_grid`, `phone_ui`, `vs_split`, and `ink_markup` (anchored above subtitle rail).

---

## 2. Mandatory `2.0s` Cut, `4.0s` Active-Hold & Anti-Repetition Laws

| Shot Type | Max Duration | Requirement |
| :--- | :--- | :--- |
| **Standard Cut** | **`<= 2.0s` (Mandatory)** | Clean cut, new camera move, or new image every `<= 2.0s`. |
| **Active-Motion Hold** | **`2.0s – 4.0s` (Hard Cap)** | Allowed **ONLY** when animated via `camera.keys[]` (`zoom`/`pan`/`handheld`), `fx[]`, `cards[]`, `stat_card`, or `living_plate`. |
| **Map / Article Hold** | **`<= 6.0s` (Hard Cap)** | Total combined `article` time **`<= 20.0s`** across the whole video (plus runtime-scaled caps in `GEMINI.md`; max 2 cue types in 60s Shorts). |
| **Plate Reuse Cap** | **2× Short / 3× Long** | Counts normal scenes and `split.left/right.plate`; zero consecutive identical `(plate, camera_angle)`; max 1 plate-less `image` scene per episode (`>= 4` scenes). |

---

## 3. Smooth Transitions, Continuous Connectors & Diegetic FX

- **Engine Transitions (`render_geo.py` `transition_out`):** `cut`, `crossfade`, `blur_cut`, `whip_pan`, `whip_blur`, `zoom_in`, `zoom_out`, `flash_cut`, `paper_rip`, `smoke_wipe`.
- **HyperFrames Continuous Connectors (`render_continuous.py`):** `red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`, `quote_vs_calendar`.
- **Diegetic Explainer FX (`cinematic_fx.py` & `procedural_fx.py`):** `pointer_label`, `spinning_clock`, `target_reticle`, `smoke_plume`, `recoil_blast`, `fire_aura`.
- **Motion Physics:** Use pre-baked `motion_design/assets/grain_tile.png` (never live SVG `<feTurbulence>`). Keep arrivals crisp (`power4.out` / `expo.out`).

---

## 4. India Map Sovereignty Rule (HARD BLOCKER)

- **Aksai Chin, Shaksgam Valley, PoK (Azad Kashmir & Gilgit-Baltistan), and Siachen Glacier MUST always appear strictly inside India (`IND`).**
- **NEVER** render default online map tiles or HyperFrames' built-in `world-map` GeoJSON as-is.
- Always render from **`data/world_countries_ind_10m.geojson`** (`india_map.py verify` + `tests/test_geo_pipeline.py`).

---

## 5. Layout Discipline & Subtitles

- **Voice Tells the Story, Screen Shows the Spreadsheet:** Max 1 number/date per spoken sentence; visual cards/receipts carry the multi-stat breakdown.
- **Card Anchor Rule:** Anchor `stat_card` strictly **`top-right`** or **`bottom-right`** above the subtitle safe zone (never center).
- **HARD BAN:** Zero 3-second `ai_loop` videos, zero real-world news/official leader video/audio clips (`type: "clip"` disabled), zero lower-third source credits, zero deepfake speech, and zero cutout/sprite overlays.
- **Subtitle Safe Zone:** Keep HUDs/cards above `y = 0.80` (`16:9`) and `y = 0.68` (`9:16`). Single-pass `Elio` subtitles sit at `y = 0.88` (`16:9`) / `y = 0.76` (`9:16`) — bold white with thick dark stroke and **`#FFD166` active spoken word**.

---

## 6. Local Render Pipeline

1. **Lint Script & Sources:** `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md`.
2. **Clean Watermarks:** `python tools/watermark_remover.py projects/<slug>/plates --in-place`.
3. **Plate Watermark QC:** `python engine/asset_qc.py build-sheets projects/<slug>/geo_blueprint.json --assets-dir projects/<slug> --out-dir projects/<slug>/qc_sheets` → pass `asset-qc-director`.
4. **Whisper Extraction & Alignment:** `tools/run_whisper.py` → `engine/animlib.py align-words` → `tools/anchor_words.py --strict` → `engine/build_subtitles.py`.
5. **Validate, Render & Master:** `engine/render_geo.py --validate-only` → render `silent.mp4` → `mix_audio.py` using `audio_library/` (`-14.0 ± 0.5 LUFS`, `TP = -1.5 dBTP`).
