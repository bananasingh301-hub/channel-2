---
name: geo-video-producer
description: Streamlined script-first producer for Channel 2 Geopolitics Explainer videos (Main 16:9 5-min ~850-950 words & Companion 9:16 ~60s Shorts ~170-195 words @ Elio natural conversational dynamic pacing ~175-205 WPM / ~189 WPM avg, zero forced padding) in everyday spoken Indian Hinglish using bananasingh301-hub/channel-2 and Google Drive (Channel2_Pipeline/). Phase 1 enforces strict today-or-yesterday topic freshness (<= 36h), writes the story first using only Story & Voice rules, applies runtime-scaled MAP/HYPERFRAME/ARTICLE caps (visual gags via HYPERFRAME; max 2 cue types in Shorts) in Pass 2, notes Whisper in Phase 1.5, and stops at SCRIPT_GATE. Phase 1.5 generates single-pass Elio narration, Whisper timestamps, and uploads to Drive. Zero Gemini-web Phase 2 rendering.
---
# Geo Video Producer

Streamlined orchestrator for **Channel 2 Geopolitics Explainers** (**Main 16:9**, 5-12 min, and **Companion Short 9:16**, ~60s / 55-60s) using `bananasingh301-hub/channel-2`.

**Single Source of Truth:** Defer all scripting, voice, storytelling, and rendering rules strictly to `GEMINI.md`, `voice_style.md`, `visual_style.md`, and `docs/SCHEMAS.md` in `bananasingh301-hub/channel-2`.

## Locked Channel 2 Defaults

- **Language & Host Voice:** Everyday spoken urban Indian **Hinglish** in flowing sentences — **never** news-bulletin Hindi (*"darr"* not *"suraksha ki chinta"*, *"aam log"* not *"naagrik"*; keep common English words) — narrated by **`Elio`** (`hi-IN`, **natural conversational** — **not** warm & soothing; dynamic pacing that speeds up on brisk explanations, slows down with pauses on key questions/verdicts, and returns to baseline, matching reference `poland_russian_drone_elio_narration.wav`) in **clean single-pass TTS ONLY** (measured **`~189 WPM` average, `175–205 WPM` dynamic range**: `~170-195` words = **`55-60s` Short, never under `40s`**; **`~850-950` words** = 5 min; `~1,750-1,900` words = 10 min; **never pad if the story is complete**). Never stitch multi-voice chunks; never use coarse `Charon`.
- **Strict Topic Freshness Rule (HARD BLOCKER):** Every topic pitched at `TOPIC_GATE` MUST be from **today or at most yesterday** (strictly `<= 1 day old` / within 24–36 hours). **NEVER** pitch stories from 2+ days ago unless explicitly requested by the user.
- **Story & Voice Rules (`voice_style.md`):**
  1. Pre-writing brief: what happened, viewer's question, what led here, what each side says/wants/fears, one angle most people miss.
  2. Everyday visual opener (`"Sochiye..."` optional, for comparisons only — never an invented scene presented as news; do not repeat the same opener style or comparison as the last 3 videos in `covered_topics.md`).
  3. Ask the main question early; answer it near the end by joining key points and giving a clear verdict.
  4. Domino cause-effect flow with no `"pehla, doosra, teesra"`; details/experts only if they support the main question; cut any line the story works without.
  5. Look for a real India link first; never force one.
  6. Explain hard terms/places/big amounts simply; never invent facts/quotes; never announce `"confirmed fact"` or `"claim"` (just say who thinks what).
  7. Zero anchor or detective drama (*"suraag jodte hain"*, *"halchal"*), zero greetings, zero `"Imagine..."`, zero bio clutter, zero meta-signposting (*"asli twist yeh hai"*).
  8. Humour only if natural, at most 2–3 times, never about people getting hurt, and **zero jokes in stories with deaths or injuries**.
- **Audio-First Delivery:** Present generated audio narration directly without dumping full script text in chat unless explicitly asked.
- **Preserved Visual Systems & Runtime-Scaled Caps (HARD RULE — Google Flow Images Carry ~85–90%+):**
  - **Visual gags must use `[HYPERFRAME:]`** within its cap.
  - **10-Min Video (`~1,750–1,900` words):** HyperFrames **`<= 30s`** · Animated Maps **`<= 20s`** · Playwright Articles **`<= 20s`**.
  - **5-Min Video (`~850–950` words):** HyperFrames **`<= 15s`** (~36 words max) · Animated Maps **`<= 10s`** (~24 words max) · Playwright Articles **`<= 10s`** (~24 words max).
  - **~60s Short (`55-60s`, `~170-195` words @ `Elio` `~175-205 WPM`):** Use **at most TWO** of `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` (never all three). Each used cue: **`<= 5s`** (max 1 beat, `<= 12` words).

## Phase 0: Load Live Repo (`bananasingh301-hub/channel-2` - Always First)

Shallow-clone or fetch `main` of `bananasingh301-hub/channel-2` first and read `GEMINI.md`, `voice_style.md`, `covered_topics.md`, plus the active stage skill under `.agents/skills/` and QA rubric under `.agents/plugins/geo-qa/agents/`.

## Phase 1: Topic Radar → Deep Research → Dual Script (Stops Strictly at `SCRIPT_GATE`)

Whisper word-level timestamps are **not** generated in Phase 1 — they run immediately after `Elio` narration is synthesized in **Phase 1.5** (never in a removed Gemini Phase 2).

1. **Topic Discovery & `TOPIC_GATE` (HARD STOP — TODAY OR YESTERDAY ONLY):**
   - **Strict Freshness Gate:** Filter all radar candidates strictly to **today or yesterday** (`<= 1 day old` / `--max-age-h 36`). Reject anything 2+ days old.
   - Skip duplicates in `covered_topics.md` and check the last 3 videos' `opener_style`.
   - Run 80/20 Wire-First radar: run `tools/news_radar.py --max-age-h 18` first, then poll `channels_radar.json` via built-in YouTube search & video-details (**zero** YouTube Data API key, `.env`, or `yt-dlp`) and score with `competitor_radar.py --input <out_dir>/yt_raw.json --max-age-h 36 --mode short|long --out <out_dir>/radar_today.json` as the Saturation Gate. Never fall back to evergreen memory topics.
   - Enforce 2-Source Accuracy Gate, pass `fact-script-director.md` (`VERDICT: APPROVED`), and **HARD STOP at `TOPIC_GATE`**.

2. **Mandatory Deep Web Research Pass (BEFORE Writing):**
   - Search across primary, economic, and defence sources to complete the pre-writing brief: what happened (checked dates), viewer's question, what led here, what each side says/wants/fears, one angle most people miss, and whether a genuine India link exists.

3. **2-Pass Story-First Script, Tagging, Lint & `SCRIPT_GATE` (HARD STOP):**
   - **Pass 1 (Story & Voice Rules ONLY):** Draft the complete spoken Hinglish script using **only Story and Voice rules** — zero visual tags, zero linter/file mechanics yet. Cut any line the story works without; never pad.
   - **Pass 2 (Tags, Linting & Files):** Insert `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` tags strictly inside the caps above (visual gags via `[HYPERFRAME:]`; max 2 cue types in 60s Shorts), write `sources.md` and `pinned_comment.txt`, and run:
     - `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required)
     - `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`
     - `python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt --manifest projects/<slug>/special_visuals_map.json`
   - Pass `fact-script-director.md` (`VERDICT: APPROVED`).
   - **HARD STOP (`SCRIPT_GATE`):** Present the full spoken script (`script_tts.txt`), the stripped `script_for_flow.txt` (ready to paste into Google Flow), the reserved map/hyperframe/article breakdown verifying caps, word count, `Elio` `175-205 WPM` (`~189 WPM` avg) runtime range, **explicit Whisper timestamp schedule (`Phase 1.5`, immediately after `Elio` narration)**, `sources.md`, and `pinned_comment.txt`, then **STOP**.

## Phase 1.5: `Elio` Narration → Drive Upload → Whisper Timestamps (End of Gemini Web)

Once `SCRIPT_GATE` is approved, run Phase 1.5 in **Task Mode** inside the exact same chat:
1. Synthesize clean single-pass **`Elio` (`hi-IN`, natural conversational dynamic pacing — matching reference `poland_russian_drone_elio_narration.wav`, NOT warm & soothing)** narration (`voiceover.wav`) from `script_tts.txt`.
2. Generate word-level Whisper timestamps right after narration (`python tools/run_whisper.py projects/<slug>/voiceover.wav --model small --glossary-file projects/<slug>/script.txt --out projects/<slug>/words_raw.json` → `python engine/animlib.py align-words projects/<slug>/words_raw.json projects/<slug>/script_tts.txt --out projects/<slug>/words.json`), or flag `words.json` for immediate local Whisper extraction upon Drive pull.
3. Upload `voiceover.wav` (plus `words.json`/`words_raw.json`, `script.txt`, `script_tts.txt`, `script_for_flow.txt`, `special_visuals_map.json`, `sources.md`, `pinned_comment.txt`) to Google Drive at **`Channel2_Pipeline/projects/<slug>/`** and **STOP**. Never run Phase 2 rendering inside Gemini web.

## Local Assembly, Render & Audio Master (Runs Locally — Zero Gemini-Web Phase 2)

Once the user pulls `voiceover.wav` (and `words.json`) from Drive and downloads Flow images from `script_for_flow.txt`:
1. Clean corner watermarks via `python tools/watermark_remover.py projects/<slug>/plates --in-place`.
2. Build `qc_plates.png` via `engine/asset_qc.py` and pass `asset-qc-director.md` (`ASSET_QC_VERDICT: APPROVED`).
3. If `words.json` was not already created in Phase 1.5, run `tools/run_whisper.py` → `engine/animlib.py align-words` locally; then run `tools/anchor_words.py --strict` → `engine/build_subtitles.py`.
4. Capture real Playwright articles (`engine/article_clip.py --portrait` on 9:16; obey runtime-scaled cap), render HyperFrames inserts (`engine/render_continuous.py`), and verify India map sovereignty (`engine/india_map.py verify`).
5. Run `engine/render_geo.py --validate-only`, render `silent.mp4`, master audio via `mix_audio.py` (`-14.0 +/- 0.5 LUFS`, `<= -1.0 dBTP`, `-20 dB` BGM bed, 1-2 hard `silence_drops`), pass `visual-qa-director.md`, update `covered_topics.md`, and remind about Unlisted Copyright Check.

## Hard Bans

- Separate Drive workspace (`Channel2_Pipeline/` only; never `Video_Pipeline/`).
- India Map Sovereignty (Aksai Chin, Shaksgam Valley, PoK, Siachen strictly inside `IND`).
- **Strict Topic Freshness:** Zero topics older than yesterday (`> 1 day old` / `> 36h`) unless explicitly requested.
- **Zero Anchor or Detective Drama:** No *"Beijing se Washington tak halchal"*, *"duniya hil gayi"*, *"suraag jodte hain"*, or empty hype.
- **Zero Jokes in Casualty Stories:** Never joke about people getting hurt; in stories with deaths or injuries, use zero jokes.
- Zero `[CLIP:]`, real-world leader footage, lower-third source credit bars, or deepfake AI leader speech.
- Zero 3-second `ai_loop` videos anywhere in the pipeline.
- Zero image-generation prompt pipelines, cast/character cutouts, or separate legacy style switches.
- Never exceed runtime-scaled caps for HyperFrames, Maps, or Playwright Articles (and max 2 of the 3 cue types in 60s Shorts).
- Never skip `TOPIC_GATE`, deep web research, `SCRIPT_GATE`, plate watermark QC, or final `visual-qa-director`.
