# Channel 2 — Geopolitics Explainer Pipeline (`bananasingh301-hub/channel-2`)

> **Backup Notice:** The previous v1 pipeline is preserved untouched on branch `v1-previous-version`.

## 1. Core Pipeline Architecture (Phase 1 Script → Phase 1.5 Narration/Drive/Whisper → Local Render — Zero Gemini Phase 2)

Channel 2 produces **Main 16:9** (5–12 min) and **Companion Short 9:16** (~60s / 55–60s) geopolitics explainers in urban Indian **Hinglish** (`hi-IN`).

* **Streamlined End-to-End Flow:**
  1. **Phase 1 — Research & Dual Script (`SCRIPT_GATE`):** Wire-first topic radar (`BLUE_OCEAN <= 18h`, `ANGLE_GAP_ONLY <= 36h`), deep web research, pre-writing story brief, 2-pass Hinglish script (**Pass 1: write the story first using ONLY Story & Voice rules; Pass 2: add visual tags, lint, scrub, and generate files afterwards**), lint (`tools/lint_script.py` — weapon designations like `S-400`/`F-35`/`Kh-101`/`J-10CE` and fiscal years like `2024-25` are exempted from Anti-Fact-Dump number counting), scrub for TTS (`tools/tts_scrub.py`), and strip `[MAP:]`/`[HYPERFRAME:]`/`[ARTICLE:]` lines (`tools/strip_for_flow.py` → `script_for_flow.txt`). **Phase 1 explicitly notes when Whisper timestamps run: immediately after `Elio` narration is generated in Phase 1.5** (never in a removed Gemini Phase 2).
  2. **Phase 1.5 — `Elio` Narration, Drive Upload & Whisper Timestamps (Gemini Task Mode):** After `SCRIPT_GATE` approval, run Task Mode in the same chat to synthesize single-pass **`Elio` (`hi-IN`)** narration (`voiceover.wav`) from `script_tts.txt`, run Whisper word alignment (`tools/run_whisper.py` → `engine/animlib.py align-words` → `words.json`, or pass `voiceover.wav` to local runner to generate `words.json` immediately after pull), and upload `voiceover.wav` (+ `words.json` & script artifacts) to Google Drive **`Channel2_Pipeline/projects/<slug>/`**. Gemini web stops after Phase 1.5 — **no Gemini-web Phase 2**.
  3. **Google Flow Images:** Paste `script_for_flow.txt` into Google Flow and download the generated images locally (zero `prompts.json`, zero `geo-designer`, zero `geo-shot-list-gatekeeper`, zero image-gen style switching).
  4. **Local Clean, Render & Master:** Pull `voiceover.wav` (and `words.json`) from Drive, remove corner watermarks via **`tools/watermark_remover.py`**, verify plates via `engine/asset_qc.py` (`qc_plates.png`), run/verify Whisper alignment (`tools/run_whisper.py` → `engine/animlib.py align-words` → `words.json`) + `tools/anchor_words.py --strict` → `engine/build_subtitles.py`, and render/mix locally (`engine/render_geo.py`, `engine/render_continuous.py`, `engine/india_map.py`, `engine/map_engine.py`, `engine/article_clip.py`, `mix_audio.py`).
* **Preserved Core Visual Systems:**
  * **Downloaded Google Flow Images** (`type: "image"`, placed sequentially in order with virtual camera moves, transitions, and diegetic FX).
  * **Animated India-Sovereign Maps** (`engine/india_map.py`, `engine/map_engine.py`, `data/world_countries_ind_10m.geojson`) — Aksai Chin, Shaksgam Valley, PoK, and Siachen strictly inside `IND`.
  * **HyperFrames & Motion Graphics** (`motion_design/`, `engine/render_continuous.py`, `engine/motion_cards.py`, `engine/card_3d.py`, `engine/cinematic_fx.py`, `engine/procedural_fx.py`). **Visual gags must use the existing `[HYPERFRAME:]` cue and stay within its cap.**
  * **Real Playwright Article Screenshots** (`engine/article_clip.py`).
  * **Watermark Removal** (`tools/watermark_remover.py` — required to strip Gemini stars / Flow badges before rendering).
* **STRICT Runtime-Scaled Special-Visual Caps (HARD RULE — Google Flow Images Carry ~85–90%+):**
  * **10-Min Video (`~1,750–1,900` words):** HyperFrames **`<= 30s`** total · Animated Maps **`<= 20s`** total · Playwright Articles **`<= 20s`** total.
  * **5-Min Video (`~850–950` words — never pad if the story is complete):** HyperFrames **`<= 15s`** total (~36 words max) · Animated Maps **`<= 10s`** total (~24 words max) · Playwright Articles **`<= 10s`** total (~24 words max).
  * **~60s Short (`55–60s`, `~170–195` words @ `Elio` `~175–205 WPM`):** Use **at most TWO** of `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` (never all three). Each used cue: **`<= 5s`** (max 1 beat, `<= 12` words).
  * Never blow a 10-minute special-visual budget inside a 5-minute video.
* **Dual Script Output for Google Flow (`tools/strip_for_flow.py`):**
  * `script.txt` / `script_tts.txt` keeps **100% of spoken lines** for `Elio` TTS narration, with `[MAP: ...]`, `[HYPERFRAME: ...]`, and `[ARTICLE: ...]` tags marking the exact lines covered by maps, motion graphics, and articles.
  * **`script_for_flow.txt`** removes those `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` lines so the user can paste **only the lines that need Google Flow images** directly into Google Flow.

---

## 2. Locked Defaults (Story, Voice & Pacing)

* **Language & Host Voice:** Everyday spoken urban Indian **Hinglish** in flowing sentences — **never** news-bulletin Hindi (*"darr"* not *"suraksha ki chinta"*, *"aam log"* not *"naagrik"*; keep common English words) — narrated by **`Elio`** (`hi-IN`, **natural conversational** — **not** warm & soothing; dynamic pacing that speeds up on brisk explanations, slows down with pauses on key questions/verdicts, and returns to baseline, matching reference `poland_russian_drone_elio_narration.wav`) in **clean single-pass TTS ONLY** (measured **`~189 WPM` average, `175–205 WPM` dynamic range** — `874` words = `4m 38s`):
  * **Companion Short (`55–60s`, never under `40s`):** `~170–195` spoken words (within `<= 200`-word Short cue-cap tier)
  * **5-Min Explainer:** **`~850–950` spoken words** (word count must **not** force padding — if the story is complete, don't add lines)
  * **10-Min Explainer:** `~1,750–1,900` spoken words (never pad if complete)
  * Never stitch multi-voice chunks; never use coarse `Charon`.
* **Story Rules (`voice_style.md`):**
  1. Before writing, note: what happened, the viewer's question, what led here, what each side says/wants/fears, and one angle most people miss.
  2. Open with an everyday situation anyone can picture. `"Sochiye..."` is one option (not compulsory) and is allowed **only** for a comparison—never for an invented scene presented as news. Do **not** repeat the same opener style or comparison as the last 3 videos (check `covered_topics.md`).
  3. Ask the main question early and answer it near the end.
  4. Each event leads to the next, like dominoes. No `"pehla, doosra, teesra"` listicle numbering.
  5. Details and experts support the main question. If the story works without a line, cut it.
  6. Near the end, join the key points, then give a clear verdict of your own.
  7. Look for a real India link first, but bring in India **only** where it genuinely matters — never force one.
* **Voice & Trust Rules (`voice_style.md`):**
  8. Everyday spoken Hinglish in flowing sentences, not news-bulletin Hindi.
  9. Explain hard terms, places, and big amounts simply.
  10. Never invent facts or quotes. Keep facts, claims, and predictions separate, but **never announce `"confirmed fact"` or `"claim"`** — just say who thinks what.
  11. Zero TV-anchor or detective drama (*"suraag jodte hain"*, *"Beijing se Washington tak halchal"*, *"duniya hil gayi"*, *"sabke hosh ud gaye"*), zero greetings, zero `"Imagine..."`, zero bio clutter, zero meta-signposting (*"asli twist yeh hai"*).
  12. Humour only if it comes naturally, at most 2–3 times, never about people getting hurt. **In stories with deaths or injuries, use zero jokes.**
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
   * Skip duplicates in `covered_topics.md` and note the opener styles used in the last 3 videos so they are not repeated.
   * Run 80/20 Wire-First radar (`tools/news_radar.py --max-age-h 18` first + `competitor_radar.py --max-age-h 36 --mode short|long` as Saturation Gate; auto-skip `RED_OCEAN` unless a post-upload trigger exists). Never fall back to evergreen memory topics.
   * Enforce 2-Source Accuracy Gate, pass `fact-script-director.md` (`VERDICT: APPROVED`), and **HARD STOP at `TOPIC_GATE`**.

2. **Mandatory Deep Web Research Pass (BEFORE Writing):**
   * Search across primary, economic, and defence sources (PIB, ministry docs, think tanks, financial press, trade/budget reports) and note:
     * What exactly happened & verified dates.
     * The main question the viewer will click for.
     * What earlier events led here.
     * What each side says, wants, and fears.
     * One angle most people miss.
     * Whether a genuine India link exists (only include if real).

3. **2-Pass Story-First Script, Tagging, Lint & `SCRIPT_GATE` (HARD STOP):**
   * **Pass 1 (Story & Voice Rules ONLY):** Draft the complete spoken Hinglish script using **only Story and Voice rules** (zero visual tags, zero linter/file mechanics yet) so the domino flow stays natural and unbroken. Cut any line the story works without; do not pad to hit a word ceiling.
   * **Pass 2 (Tags, Linting & Files):** Insert `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` tags strictly obeying the **Runtime-Scaled Special-Visual Caps** in Section 1 (visual gags via `[HYPERFRAME:]`; at most 2 of the 3 cue types in 60s Shorts), write `sources.md` and `pinned_comment.txt`, and run:
     * `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required)
     * `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`
     * `python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt --manifest projects/<slug>/special_visuals_map.json`
   * Pass `fact-script-director.md` (`VERDICT: APPROVED`).
   * **HARD STOP (`SCRIPT_GATE`):** Present the clean full spoken script (`script_tts.txt`), stripped `script_for_flow.txt` (for Google Flow), reserved `[MAP:]`/`[HYPERFRAME:]`/`[ARTICLE:]` breakdown verifying runtime-scaled caps (and max-2 types on Shorts), word count, runtime range, **explicit Whisper timestamp schedule (`Phase 1.5`, immediately after `Elio` narration)**, `sources.md`, and `pinned_comment.txt`, then **STOP**.

---

## 4.5. Phase 1.5 Workflow (`Elio` Narration → Drive Upload → Whisper Timestamps — End of Gemini Web)

1. Once `SCRIPT_GATE` is approved, send the Phase 1.5 prompt in the exact same Task Mode chat to synthesize clean single-pass **`Elio` (`hi-IN`, natural conversational dynamic pacing — matching reference `poland_russian_drone_elio_narration.wav`)** narration (`voiceover.wav`) from `script_tts.txt`.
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
* **Zero Anchor or Detective Drama:** No *"Beijing se Washington tak halchal"*, *"duniya hil gayi"*, *"suraag jodte hain"*, or empty hype.
* Zero `[CLIP:]`, real-world leader footage, lower-third source credit bars, or deepfake AI leader speech.
* Zero 3-second `ai_loop` videos anywhere in the pipeline.
* Zero image-generation prompt pipelines, cast/character cutout pipelines, or separate legacy style switches.
* Never exceed the runtime-scaled caps for HyperFrames, Animated Maps, or Playwright Articles (and max 2 of the 3 cue types in 60s Shorts).
* Never skip `TOPIC_GATE`, deep web research, `SCRIPT_GATE`, plate watermark QC, or final `visual-qa-director`.
