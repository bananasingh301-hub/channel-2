# Channel 2 — Geopolitics Explainer Pipeline (`bananasingh301-hub/channel-2`)

> **Backup Notice:** The previous v1 pipeline is preserved untouched on branch `v1-previous-version`.

## 1. Core Pipeline Architecture (Phase 1 Script → Phase 1.5 Narration/Drive/Whisper → Local Render — Zero Gemini Phase 2)

Channel 2 produces **Main 16:9** (5–12 min) and **Companion Short 9:16** (~60s / 55–60s) geopolitics explainers in urban Indian **Hinglish** (`hi-IN`).

* **Streamlined End-to-End Flow:**
  1. **Phase 1 — Research & Dual Script (`SCRIPT_GATE`):** Wire-first topic radar (`BLUE_OCEAN <= 18h`, `ANGLE_GAP_ONLY <= 36h`), deep web research, 2-pass Hinglish script, lint (`tools/lint_script.py` — weapon designations like `S-400`/`F-35`/`J-10CE` and fiscal years like `2024-25` are exempted from Anti-Fact-Dump number counting), scrub for TTS (`tools/tts_scrub.py`), and strip `[MAP:]`/`[HYPERFRAME:]`/`[ARTICLE:]` lines (`tools/strip_for_flow.py` → `script_for_flow.txt`). **Phase 1 explicitly notes when Whisper timestamps run: immediately after `Finn` narration is generated in Phase 1.5** (never in a removed Gemini Phase 2).
  2. **Phase 1.5 — `Finn` Narration, Drive Upload & Whisper Timestamps (Gemini Task Mode):** After `SCRIPT_GATE` approval, run Task Mode in the same chat to synthesize single-pass **`Finn` (`hi-IN`)** narration (`voiceover.wav`) from `script_tts.txt`, run Whisper word alignment (`tools/run_whisper.py` → `engine/animlib.py align-words` → `words.json`, or pass `voiceover.wav` to local runner to generate `words.json` immediately after pull), and upload `voiceover.wav` (+ `words.json` & script artifacts) to Google Drive **`Channel2_Pipeline/projects/<slug>/`**. Gemini web stops after Phase 1.5 — **no Gemini-web Phase 2**.
  3. **Google Flow Images:** Paste `script_for_flow.txt` into Google Flow and download the generated images locally (zero `prompts.json`, zero `geo-designer`, zero `geo-shot-list-gatekeeper`, zero image-gen style switching).
  4. **Local Clean, Render & Master:** Pull `voiceover.wav` (and `words.json`) from Drive, remove corner watermarks via **`tools/watermark_remover.py`**, verify plates via `engine/asset_qc.py` (`qc_plates.png`), run/verify Whisper alignment (`tools/run_whisper.py` → `engine/animlib.py align-words` → `words.json`) + `tools/anchor_words.py --strict` → `engine/build_subtitles.py`, and render/mix locally (`engine/render_geo.py`, `engine/render_continuous.py`, `engine/india_map.py`, `engine/map_engine.py`, `engine/article_clip.py`, `mix_audio.py`).
* **Preserved Core Visual Systems:**
  * **Downloaded Google Flow Images** (`type: "image"`, placed sequentially in order with virtual camera moves, transitions, and diegetic FX).
  * **Animated India-Sovereign Maps** (`engine/india_map.py`, `engine/map_engine.py`, `data/world_countries_ind_10m.geojson`) — Aksai Chin, Shaksgam Valley, PoK, and Siachen strictly inside `IND`.
  * **HyperFrames & Motion Graphics** (`motion_design/`, `engine/render_continuous.py`, `engine/motion_cards.py`, `engine/card_3d.py`, `engine/cinematic_fx.py`, `engine/procedural_fx.py`).
  * **Real Playwright Article Screenshots** (`engine/article_clip.py`).
  * **Watermark Removal** (`tools/watermark_remover.py` — required to strip Gemini stars / Flow badges before rendering).
* **STRICT Runtime-Scaled Special-Visual Caps (HARD RULE — Google Flow Images Carry ~85–90%+):**
  * **10-Min Video (`~1,400–1,450` words):** HyperFrames **`<= 30s`** total · Animated Maps **`<= 20s`** total · Playwright Articles **`<= 20s`** total.
  * **5-Min Video (`~700–725` words):** HyperFrames **`<= 15s`** total (~36 words max) · Animated Maps **`<= 10s`** total (~24 words max) · Playwright Articles **`<= 10s`** total (~24 words max).
  * **~60s Short (`55–60s`, `~138–145` words @ `~145 WPM`):** HyperFrames **`<= 5s`** (max 1 beat, `<= 12` words) · Animated Maps **`<= 5s`** (max 1 beat, `<= 12` words) · Playwright Articles **`<= 5s`** (max 1 beat, `<= 12` words).
  * Never blow a 10-minute special-visual budget inside a 5-minute video.
* **Dual Script Output for Google Flow (`tools/strip_for_flow.py`):**
  * `script.txt` / `script_tts.txt` keeps **100% of spoken lines** for `Finn` TTS narration, with `[MAP: ...]`, `[HYPERFRAME: ...]`, and `[ARTICLE: ...]` tags marking the exact lines covered by maps, motion graphics, and articles.
  * **`script_for_flow.txt`** removes those `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` lines so the user can paste **only the lines that need Google Flow images** directly into Google Flow.

---

## 2. Locked Defaults

* **Language & Host Voice:** 100% urban Indian **Hinglish** (Career247 / Prashant Dhawan conversational style, zero bookish Hindi) narrated by **`Finn`** (`hi-IN`, warm & soothing) in **clean single-pass TTS ONLY** (real measured `Finn` pace **`~145 WPM`**: `~138–145` words = **`55–60s` Short, never under `40s`**; `~700–725` words = 5 min @ `~145 WPM`; `~1,400–1,450` words = 10 min @ `~145 WPM`). Never stitch multi-voice chunks; never use `Charon`.
* **Zero Cheap TV-News Melodrama - Multi-POV Substance Lock (HARD RULE):** NEVER write sensational anchor filler (*"Beijing se lekar Washington tak halchal macha di"*, *"duniya hil gayi"*, *"sabke hosh ud gaye"*). Replace hype with **hard verified facts, historical backstories, multiple opposing points of view** (domestic/fiscal/taxpayer, security, adversary, US/ally, and India), and **concrete real-world impacts**.
* **Pro-India Editorial Framing:** Where contextually relevant and natural, highlight and praise India, Indian Armed Forces' bravery, readiness, and capability, and call out adversary propaganda or fake hype.
* **Story-First / Anti-News-Bulletin Lock (`voice_style.md`):** Write backwards from the payoff; never invent a fake contradiction. Pick **1 best-fit narrative engine** per video (*Crime-Scene Rewind*, *Domino*, *Receipt Audit*, *Geography Trap*, or *Two-Bad-Options Dilemma*), scale angle count to runtime (Short: 1 core + 1 counter-view + 1 impact), rotate `engine_used` via `covered_topics.md`, and write connected single-flow narration (no choppy staccato breaks). Hard-ban greetings, `"Imagine..."`, bio clutter, meta-signposting (*"asli twist yeh hai"*), and filler.
* **Audio-First Delivery:** Present generated audio narration directly without dumping full script text in chat unless explicitly asked.

---

## 3. Active Stage Skills & QA Agents

* `.agents/skills/geo-video-producer/SKILL.md` — End-to-end streamlined producer.
* `.agents/skills/geo-topic-radar/SKILL.md` — 80/20 Wire-First Blue-Ocean radar + competitor saturation gate (`channels_radar.json`, `competitor_radar.py`, `tools/news_radar.py`).
* `.agents/skills/geo-script-writer/SKILL.md` — Deep-research 2-pass Hinglish storytelling (`voice_style.md`) + `tools/strip_for_flow.py`.
* `.agents/skills/geo-animator/SKILL.md` — Local timeline assembly, watermark cleanup, animated maps, HyperFrames inserts, Playwright articles, and render rules.
* `.agents/skills/geo-audio-designer/SKILL.md` — Mastering (`mix_audio.py`: `-14.0 ± 0.5 LUFS`, `<= -1.0 dBTP`, `-20 dB` BGM bed, 1–2 hard `silence_drops`).
* `.agents/plugins/geo-qa/agents/` — `fact-script-director.md`, `asset-qc-director.md`, `visual-qa-director.md`.

---

## 4. Phase 1 Workflow (Topic Radar → Deep Research → Dual Script — Stops Strictly at `SCRIPT_GATE`)

1. **Topic Discovery & `TOPIC_GATE` (HARD STOP — STRICT TODAY/YESTERDAY FRESHNESS RULE):**
   * **HARD FRESHNESS RULE (Today or Yesterday ONLY):** Every pitched topic MUST be breaking **today** or **at most yesterday** (strictly `<= 1 day old` / within the last 24–36 hours). **HARD REJECT** any topic from 2+ days ago unless the user explicitly asks for an older story.
   * Skip duplicates in `covered_topics.md`.
   * Run 80/20 Wire-First radar (`tools/news_radar.py --max-age-h 18` first + `competitor_radar.py --max-age-h 36 --mode short|long` as Saturation Gate; auto-skip `RED_OCEAN` unless a post-upload trigger exists). Never fall back to evergreen memory topics.
   * Apply 5-Lens Angle Collision across 3–5+ sources, enforce 2-Source Accuracy Gate, pass `fact-script-director.md` (`VERDICT: APPROVED`), and **HARD STOP at `TOPIC_GATE`**.

2. **Mandatory Deep Web Research Pass (BEFORE Writing):**
   - Search across primary, economic, and defence sources (PIB, ministry docs, think tanks, financial press, trade/budget reports) to lock:
     - **Hard facts & historical backstory** (named companies, units, programs, budget lines, past treaties).
     - **Multiple opposing points of view** (domestic/fiscal/taxpayer pushback, security rationale, adversary official response, US/ally pressure, India impact).
     - **At least 1 hidden structural mechanism or constraint** (fiscal/debt trap, treaty loophole, demographic math, supply-chain choke).

3. **2-Pass Write-First-Then-Tag Script, Lint, Flow-Strip & `SCRIPT_GATE` (HARD STOP):**
   * **Pass 1 (Pure Story):** Draft the complete spoken Hinglish script with **zero visual tags** so the flow never gets chopped.
   * **Pass 2 (Tag, Lint & Strip):** Insert `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` tags strictly obeying the **Runtime-Scaled Special-Visual Caps** in Section 1, write `sources.md` and `pinned_comment.txt`, and run:
     * `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required)
     * `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`
     * `python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt --manifest projects/<slug>/special_visuals_map.json`
   * Pass `fact-script-director.md` (**including Gate 6 multi-POV substance + zero-melodrama check** -> `VERDICT: APPROVED`).
   * **HARD STOP (`SCRIPT_GATE`):** Present the clean full spoken script (`script_tts.txt`), stripped `script_for_flow.txt` (for Google Flow), reserved `[MAP:]`/`[HYPERFRAME:]`/`[ARTICLE:]` breakdown verifying runtime-scaled caps, word count, runtime range (verifying `55–60s` for Shorts at real `~145 WPM` `Finn` pace), **explicit Whisper timestamp schedule (`Phase 1.5`, immediately after `Finn` narration)**, `sources.md`, and `pinned_comment.txt`, then **STOP**.

---

## 4.5. Phase 1.5 Workflow (`Finn` Narration → Drive Upload → Whisper Timestamps — End of Gemini Web)

1. Once `SCRIPT_GATE` is approved, send the Phase 1.5 prompt in the exact same Task Mode chat to synthesize clean single-pass **`Finn` (`hi-IN`)** narration (`voiceover.wav`) from `script_tts.txt`.
2. Run Whisper word-timestamp extraction & alignment right after narration (`python tools/run_whisper.py projects/<slug>/voiceover.wav --model small --glossary-file projects/<slug>/script.txt --out projects/<slug>/words_raw.json` → `python engine/animlib.py align-words projects/<slug>/words_raw.json projects/<slug>/script_tts.txt --out projects/<slug>/words.json`), or upload `voiceover.wav` for immediate local Whisper alignment upon pull.
3. Upload `voiceover.wav` (plus `words.json` / `words_raw.json`, `script.txt`, `script_tts.txt`, `script_for_flow.txt`, `special_visuals_map.json`, `sources.md`, `pinned_comment.txt`) to Google Drive at **`Channel2_Pipeline/projects/<slug>/`** and stop. **Do NOT run Phase 2 in Gemini web.**

---

## 5. Local Clean, Render & Master Workflow (After Downloading Flow Images & Pulling Drive `voiceover.wav`)

1. Pull `voiceover.wav` (and `words.json` if already generated in Phase 1.5; otherwise run `tools/run_whisper.py` → `engine/animlib.py align-words` locally) from `Channel2_Pipeline/projects/<slug>/`.
2. Remove corner watermarks from downloaded Flow images using `python tools/watermark_remover.py projects/<slug>/plates --in-place`.
3. Build `qc_plates.png` via `engine/asset_qc.py` and pass `asset-qc-director.md` (`ASSET_QC_VERDICT: APPROVED`).
4. Anchor cues & build subtitles (`tools/anchor_words.py --strict` → `engine/build_subtitles.py`).
5. Capture real Playwright articles (`engine/article_clip.py --portrait` on 9:16; obey runtime-scaled cap), render HyperFrames inserts (`engine/render_continuous.py`), and verify animated India map sovereignty (`engine/india_map.py verify`).
6. Validate (`engine/render_geo.py --validate-only`), render `silent.mp4`, master audio via `mix_audio.py` using `audio_library/manifest.json` (`-14.0 ± 0.5 LUFS`, `<= -1.0 dBTP`), pass `visual-qa-director.md`, update `covered_topics.md`, and run an Unlisted Copyright Check before publishing.

---

## 6. Hard Bans

* Separate Drive workspace (`Channel2_Pipeline/` only; never `Video_Pipeline/`).
* India Map Sovereignty (Aksai Chin, Shaksgam Valley, PoK, Siachen strictly inside `IND`).
* **Strict Topic Freshness:** Zero topics older than yesterday (`> 1 day old` / `> 36h`) unless explicitly requested.
* **Zero Cheap TV-News Melodrama:** No *"Beijing se Washington tak halchal"*, *"duniya hil gayi"*, or empty hype — facts, backstories, opposing POVs, and impacts only.
* Zero `[CLIP:]`, real-world leader footage, lower-third source credit bars, or deepfake AI leader speech.
* Zero 3-second `ai_loop` videos anywhere in the pipeline.
* Zero image-generation prompt pipelines, cast/character cutout pipelines, or separate legacy style switches.
* Never exceed the runtime-scaled caps for HyperFrames, Animated Maps, or Playwright Articles.
* Never skip `TOPIC_GATE`, deep web research, `SCRIPT_GATE`, plate watermark QC, or final `visual-qa-director`.
