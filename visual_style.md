# Channel 2 Visual & Motion Engine (`visual_style.md`)

> **Visual Identity:** *"Continuous Editorial Cinema"* — **Eli Guillou (*When You Say You're a Swimmer*) / Pearson *One* continuous zero-cut morphs** fused with **Vox / Johnny Harris / *The Economist* tactile receipts** and **offline India-accurate animated war-room maps**. Built with **HyperFrames (`E:\channel 2\motion_design\`)**, GSAP, SVG, and Playwright Chromium → FFmpeg.
>
> Defer policy/voice rules to [`GEMINI.md`](GEMINI.md) and [`voice_style.md`](voice_style.md).

---

## 1. The Anti-Slop Visual Law (Continuous World, Zero Slide-Deck Resets)
Never swap isolated slides with dead fades. Every major beat transition is **carried by a real object already on screen**:

| Reusable Continuous Connector | What It Does | When to Use |
| :--- | :--- | :--- |
| **`red_bar_slit`** | A red slash/underline widens edge-to-edge and **splits straight open** into the next scene (`clip-path: inset(...)`). | Cutting from headline misconception → war-room map / crisis proof. |
| **`orb_color_flood`** | A map pin or yellow badge expands to fill the screen (`scale → 120×`) and **iris-reveals** the next world (`clip-path: circle(...)`). | Map hotspot / India impact → warm `#fdfae7` article receipt / data card. |
| **`portal_rewind`** | A dark red-ring portal opens inside a card straight into a **speeding horizontal year tape** (`2026 → 1987`) decelerating smoothly onto the target year. | Opening **`ARCHIVES`** historical precedents. |
| **`line_to_route`** | An underline, border, or marker stroke stretches seamlessly into a **map shipping arc**, **chart line**, or **timeline track**. | Connecting spoken logic (`BUT / THEREFORE`) across geography or data. |
| **`india_map_camera`** | Smooth cosine-corrected SVG/GSAP camera glide over **`data/world_countries_ind_10m.geojson`** with glowing trade/strike arcs & pulsing chokepoint rings. | All geopolitical locations, chokepoints, borders, corridors. |

### Motion Physics (GSAP Easing by Role)
- **Arrivals:** `power4.out` / `expo.out` (long tail → **land and hold dead still**; zero breathing/pulsing loops on titles).
- **Camera glides / pans:** `power2.inOut` (smooth both ways).
- **Exits / zoom-throughs:** `power3.in` (**40–50% shorter** than entrances).
- **Serious UI & titles:** **Zero bounce.** Reserve `back.out` only for playful Gear 1 gags.
- **Stagger & Overlap:** Next element enters when previous is `30–50%` done (`words 60–120 ms`, `list items 40–80 ms`).
- **Vector Law ("The Current"):** Default forward flow = **LEFT**; **Z-forward** = deeper proof; **Upward** = reveal; **3-frame dip cut** = chapter hit. Never ping-pong left-then-right back-to-back.
- **Readability Hold:** Any text the viewer must read holds **`>= 0.5s + 0.3s × word_count`** (closing question `>= 2.0s`).

---

## 2. Dual-Style Token System (`motion_design/tokens.css`)
All HyperFrames blocks and custom scenes read **one shared CSS token file** ([`motion_design/tokens.css`](motion_design/tokens.css)) and accept dynamic episode data via `window.__hyperframes.getVariables()`:

| Token | `style1` (Default ~75%: Editorial / Data / Receipts) | `style3` (Impact ~25%: Cold Open / Crisis / Verdict) |
| :--- | :--- | :--- |
| **Ground** | `#fdfae7` warm paper / `#121c2c` slate desk | `#0b0f17` deep obsidian war-room |
| **Ink / Text** | `#1a1a1a` on paper / `#f8fafc` on slate | `#f0ece5` warm cream on dark |
| **Primary Accent** | `#ffe619` Vox highlighter (L→R `0.4s` sweep) | `#ffe619` placard / `#ef4444` alert strike |
| **Secondary Accent** | `#1e2bfa` cobalt / `#3e87a8` accessible blue text | `#38bdf8` telemetry cyan |
| **Fonts** | `Libre Baskerville` (receipts), `Space Grotesk` (UI/maps), `Inter` (subtitles/body) | `Archivo Black` (hero impact), `IBM Plex Mono` (chrome/timestamps) |

- **NO RANDOM MIXING:** Never place a `style1` anime cutout and a `style3` anime cutout in the same frame.
- **Texture & Depth:** Use the pre-baked static tile **`motion_design/assets/grain_tile.png`** (NEVER live SVG `<feTurbulence>` on CPU — static tile renders 4–5× faster!) + subtle radial vignette + real layered shadows.

---

## 3. India Map Sovereignty Rule (HARD BLOCKER)
- **Aksai Chin, Shaksgam Valley, PoK (Azad Kashmir & Gilgit-Baltistan), and Siachen Glacier MUST always appear strictly inside India (`IND`).**
- **NEVER** render default online map tiles or HyperFrames' built-in `world-map` GeoJSON as-is.
- Always generate/bind map polygons straight from **`E:\channel 2\data\world_countries_ind_10m.geojson`** (verified mathematically in `tests/test_geo_pipeline.py`).

---

## 4. Anti-Fact-Dump Handoff, Cameos & Subtitles
- **Voice Tells the Story, Screen Shows the Spreadsheet:** Whenever the host says *"41 billion extra dollars"*, the receipt/chart/HUD card shows the exact breakdown (`Crude +$38B · Gas $9.1B → $12.1B · Mar–Nov 2026`).
- **HARD RULE — Text Box / Card Anchor Position:** **NEVER** place a text box, badge, or stat card in the **center/middle of the frame** covering the hero subject. Anchor callouts/badges consistently to **`top-right`** or **`bottom-right`** (above the subtitle safe zone).
- **HARD RULE — NO Cheap Repeated Stamps:** Do **NOT** slap rubber stamps (`DEMO PROOF`, `NOT A SHORTAGE`, forced stamp boxes) across frames. Keep on-screen text clean, minimal, and story-driven.
- **Camera-Angle Variety & Zero Ping-Pong:** Mix **`TOP_DOWN`**, **`OTS`**, **`CUTAWAY`**, **`low_angle`**, **`side_profile`**, and **`split_screen`**, use **`focus_target`** camera moves rather than dead static `1.0x` holds, and never ping-pong the exact same `(pose, plate, framing)` back-to-back.
- **Removed `vox_paper_receipt`:** Dropped from `render_continuous.py` and active templates — keep editorial receipts/articles integrated cleanly inside `article_clip.py` or `orb_color_flood` / `quote_vs_calendar` (no rotated red rubber stamps).
- **Pacing Standard:** Target visual beat change every **`2.0s`** (**hard limit `<= 2.5s`** for standard shots; rich living multi-layer scenes like sunrise/ship glides may run longer if visibly animating continuously).
- **Open Multi-Style Palette (5 Equal Styles — No Single Locked Look):** Switch art style *between* beats to match the story (*Clean Cel Anime*, *Vox Cut-Paper Collage*, *Seinen War-Room*, *Bold Flat Vector*, *Ink & Gouache Novel*, or *Tactical Blueprint* where needed) — **do NOT lock one style**; glue them together with consistent color DNA, typography/subtitles, grain (`grain_tile.png`), and India-accurate maps.
- **Voice-Switch / Reaction `POSE_SEQUENCE` Cycling (Reference: `I9O5UBbLcjU` `0:18–0:21`):** Whenever `[VOICE: <role>]` switches speaker, a reaction lands, or a skeptic question pops up, keep the **same blurred/still background** and cycle **2–4 Pose-0-locked poses** of that exact character in-place (`poses[]` or `pose_cycle: {"poses": [...], "interval_s": 0.45}`) with a crisp **`0.10s` `±5%` squash-pop** on every swap (`sx: 1.0→1.05→1.0`, `sy: 1.0→0.96→1.0`). Zero sprite sheets required (note: `reference/change-/` explicitly banned/removed `SPRITE_SHEET` tools in favor of Pose-0-locked PNG swaps).
- **Targeted 3s AI Video Clip Loops (`ai_loop` — `360p`, `1 take` only, `Omni 1.2 Flash`):** Reserve `type: "ai_loop"` (`clip_path` looped cleanly in `render_geo.py`) strictly for complex hero actions, multi-actor contact, or living ambient loops too awkward for 2D cutouts. **HARD BAN:** never use official leader video/audio clips (`type: "clip"` stays disabled) and never generate living-leader deepfake speech.
- **Living 2.5D Layered Scenes (No Video Model Required):** For hero moving subjects (ships, jets, missiles, country stickmen), generate an **empty background plate** + **keyed cutout sprite (`chroma.py`)** and animate depth glide, bob/pitch, wake/smoke, sky/sunrise shift, drifting soft clouds, and shimmering water in GSAP/Playwright.
- **Subtitle Safe Zone:** Keep all HUDs, pins, badges, and stamps **above `y = 0.80` (`16:9`)** and **`y = 0.68` (`9:16`)**. Subtitles sit at `y = 0.88` (`16:9`) / `y = 0.76` (`9:16`) — bold white with thick dark backing/stroke, **`#FFD166` active spoken word** (`[HOST]`) and optional **`#7DD3FC` soft cyan** (`[VOICE:]` cameo reactions).
- **Zero Lower-Third Source Credits / Zero Leader Clips:** Ignore all `lt-*` lower-third blocks from the HyperFrames registry. Source attribution lives cleanly *inside* article receipt cards.
- **Gear-Matched Gag Density:**
  - **Gear 1 (Dry Comedy):** Expressive anime reaction gags + playful pops allowed.
  - **Gear 2 (Receipt & Irony — Default):** Dry editorial stamps, ink circles, calendars, occasional subtle sweat-drop/reaction.
  - **Gear 3 (Strategic Chess):** Minimal dry irony, crisp maps, charts, flowcharts.
  - **Gear 4 (Respectful Sharp):** **ZERO** goofy bubbles/gags/meme effects.

---

## 5. Timestamp-Locked Render Pipeline
1. **Voiceover First:** Generate `[HOST]` + optional `[VOICE:]` chunks → `tools/merge_vo.py` (`-15.0 LUFS`/chunk, 48 kHz mono PCM) → `voiceover.wav`.
2. **Whisper Extraction:** `tools/run_whisper.py voiceover.wav --model small.en --glossary-file script.txt --out words_raw.json` (VAD ON, proper-noun glossary prompt).
3. **Script Alignment:** `python engine/animlib.py align-words words_raw.json --script script.txt --out words.json` (restores canonical `$41B`, `56.7%`, `NATO`, `₹`, `crore`/`lakh`, proper nouns, and `speaker` tags).
4. **Word-Anchor Visual Locking:** `python tools/anchor_words.py geo_blueprint.json words.json --out geo_blueprint_timed.json` (resolves `"at_word"` / `"at_phrase"` cues on morphs, highlights, pins, and SFX hits straight from `words.json`!).
5. **Subtitles:** `python engine/build_subtitles.py words.json --blueprint geo_blueprint_timed.json --format B --out subtitles_seed.json`.
6. **HyperFrames Capture (`motion_design/`):** Capture via Playwright Chromium using `grain_tile.png` + `jpeg` (`q=92`) for fast CPU rendering → pipe to FFmpeg (`libx264`, `yuv420p`, 30 fps). Render per-scene chunks for fast incremental edits on 6–10 min episodes.
7. **Audio Mastering (`geo-audio-designer`):** Use `E:\channel 2\sound_design\` first (skip Ch. 1 comedy/meme SFX on Gear 3/4); fetch royalty-free BGM from the web **only when a fitting bed isn't already present locally**. Master at **`-14.0 ± 0.5 LUFS`**, **`TP = -1.5 dBTP`** (guarantees `<= -1.0 dBTP`).
