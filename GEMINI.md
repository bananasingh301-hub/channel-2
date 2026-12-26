# Channel 2 — Geopolitics Explainer Pipeline (`bananasingh301-hub/channel-2`)

> **Backup Notice:** The previous v1 pipeline (with 3-second `ai_loop` clips, `geo-designer`, `geo-shot-list-gatekeeper`, and Google Flow `prompts.json` generation) is preserved untouched on branch `v1-previous-version`.

## 1. Core Pipeline Architecture (v2 — Script-First, Zero `ai_loop`, Zero Cutout Narrator)

Channel 2 produces **Main 16:9** (5–12 min) and **Companion Short 9:16** (45–58s) geopolitics explainers in urban Indian **Hinglish** (`hi-IN`) using Google Drive workspace `Channel2_Pipeline/`.

* **Phase 1 stops strictly after `SCRIPT_GATE`.** Do **NOT** generate `prompts.json`, run scene staging, call `geo-designer`, call `geo-shot-list-gatekeeper`, or plan 3-second `ai_loop` videos.
* **Zero On-Screen Narrator Cutouts:** The narrator character does **not** appear in any scene (`0` narrator scenes). All story visuals come from Google Flow still images, animated maps, HyperFrames motion graphics, and real Playwright articles.
* **Preserved Core Visual Systems (NEVER Removed):**
  * **Animated India-Sovereign Maps** (`engine/india_map.py`, `engine/map_engine.py`, `data/world_countries_ind_10m.geojson`) — Aksai Chin, Shaksgam Valley, PoK, and Siachen strictly inside `IND`.
  * **HyperFrames & Motion Graphics** (`motion_design/`, `engine/render_continuous.py`, `engine/motion_cards.py`, `engine/card_3d.py`, `engine/cinematic_fx.py`, `engine/procedural_fx.py`).
  * **Real Playwright Article Screenshots** (`engine/article_clip.py`).
* **STRICT Runtime-Scaled Special-Visual Caps (HARD RULE — Google Flow Carries ~85–90%+):**
  * **10-Min Video (`~1,080–1,200` words):** HyperFrames **`<= 30s`** total · Animated Maps **`<= 20s`** total · Playwright Articles **`<= 20s`** total.
  * **5-Min Video (`~500–600` words):** HyperFrames **`<= 15s`** total (~28 words max) · Animated Maps **`<= 10s`** total (~19 words max) · Playwright Articles **`<= 10s`** total (~19 words max).
  * **45–58s Short (`~90–110` words):** HyperFrames **`<= 5s`** (max 1 beat) · Animated Maps **`<= 5s`** (max 1 beat) · Playwright Articles **`<= 5s`** (max 1 beat).
  * Never blow a 10-minute special-visual budget inside a 5-minute video.
* **Dual Script Output for Google Flow (`tools/strip_for_flow.py`):**
  * `script.txt` / `script_tts.txt` keeps **100% of spoken lines** for `Finn` TTS narration, with `[MAP: ...]`, `[HYPERFRAME: ...]`, and `[ARTICLE: ...]` tags marking the exact lines covered by maps, motion graphics, and articles.
  * **`script_for_flow.txt`** removes those `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` lines so the user can paste **only the lines that need Google Flow still visuals** directly into their Google Flow tool.
* **Zero 3-second `ai_loop` videos** anywhere in Phase 1 or Phase 2.

---

## 2. Locked Defaults

* **Language & Host Voice:** 100% urban Indian **Hinglish** (Career247 / Prashant Dhawan conversational style, zero bookish Hindi) narrated by **`Finn`** (`hi-IN`, warm & soothing) in **clean single-pass TTS ONLY** (`108–120 WPM`: `~90–110` words = `45–58s` Short; `~500–600` words = 5 min; `~1,080–1,200` words = 10 min). Never stitch multi-voice chunks; never use `Charon`.
* **Pro-India Editorial Framing:** Where contextually relevant and natural, highlight and praise India, Indian Armed Forces' bravery, readiness, and capability, and call out adversary propaganda or fake hype.
* **Story-First / Anti-News-Bulletin Lock (`voice_style.md`):** Write backwards from the payoff; never invent a fake contradiction. **Both** Format A Shorts and Format C Long-Form are locked to **Style 1 (Breathless Domino Flow)** and **Style 5 (Crime-Scene Rewind — Consequence First)** with a **Plant & Payoff** close. Hard-ban greetings, `"Imagine..."`, bio clutter, meta-signposting (*"asli twist yeh hai"*), and filler.
* **Audio-First Delivery:** Present generated audio narration directly without dumping full script text in chat unless explicitly asked.

---

## 3. Active Stage Skills & QA Agents

* `.agents/skills/geo-video-producer/SKILL.md` — End-to-end orchestrator (Phase 1 deep-research + script-only + Phase 2 Drive render/master).
* `.agents/skills/geo-topic-radar/SKILL.md` — 70/30 hybrid competitor + news radar (`channels_radar.json`, `competitor_radar.py`, `tools/news_radar.py`).
* `.agents/skills/geo-script-writer/SKILL.md` — Deep-research 2-pass Hinglish storytelling (`voice_style.md`) + `tools/strip_for_flow.py`.
* `.agents/skills/geo-animator/SKILL.md` — Phase 2 timeline, animated maps, HyperFrames motion graphics, Playwright articles, and render rules.
* `.agents/skills/geo-audio-designer/SKILL.md` — Phase 2 mastering (`mix_audio.py`: `-14.0 ± 0.5 LUFS`, `<= -1.0 dBTP`, `-20 dB` BGM bed, 1–2 hard `silence_drops`).
* `.agents/plugins/geo-qa/agents/` — `fact-script-director.md`, `asset-qc-director.md`, `visual-qa-director.md`.

*(Removed in v2: `geo-designer`, `geo-shot-list-gatekeeper`, `tools/flow_scraper.py`, on-screen narrator cutouts, and all 3-second `ai_loop` video rules.)*

---

## 4. Phase 1 Workflow (Topic Radar → Deep Research → Dual Script — Stops Strictly at `SCRIPT_GATE`)

1. **Topic Discovery & `TOPIC_GATE` (HARD STOP — STRICT TODAY/YESTERDAY FRESHNESS RULE):**
   * **HARD FRESHNESS RULE (Today or Yesterday ONLY):** Every pitched topic MUST be breaking **today** or **at most yesterday** (strictly `<= 1 day old` / within the last 24–36 hours). **HARD REJECT** any topic from 2+ days ago unless the user explicitly asks for an older story.
   * Skip duplicates in `covered_topics.md`.
   * Run 70/30 hybrid radar (`channels_radar.json` + `competitor_radar.py --max-age-h 36` `>= 1.6x` outliers + `tools/news_radar.py` filtered strictly to today/yesterday). Never fall back to evergreen memory topics.
   * Apply 5-Lens Angle Collision across 3–5+ sources, enforce 2-Source Accuracy Gate, pass `fact-script-director.md` (`VERDICT: APPROVED`), and **HARD STOP at `TOPIC_GATE`**.

2. **Mandatory Deep Web Research Pass (BEFORE Writing):**
   * Never draft solely from a competitor YouTube video's surface talking points. Research primary, economic, and defence sources (`PIB`, ministry docs, think tanks, financial press, trade councils) to lock:
     * **Named real-world casualties / entities** (specific companies, contracts, ports, trade councils).
     * **At least 1 hidden structural mechanism or loophole** (treaty clause, tariff asymmetry, legal backdoor).
     * **A multi-step domino chain** (*Action A → Retaliation B → Escalation C → Backfire D*).

3. **2-Pass Write-First-Then-Tag Script, Lint, Flow-Strip & `SCRIPT_GATE` (HARD STOP — END OF PHASE 1):**
   * **Pass 1 (Pure Story):** Draft the complete spoken Hinglish script in **Style 5 + Style 1** with **zero visual tags** so the flow never gets chopped.
   * **Pass 2 (Tag, Lint & Strip):** Insert `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` tags strictly obeying the **Runtime-Scaled Special-Visual Caps** in Section 1, write `sources.md` and `pinned_comment.txt`, and run:
     * `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required)
     * `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`
     * `python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt --manifest projects/<slug>/special_visuals_map.json`
   * Pass `fact-script-director.md` (including Gate 6 positive depth checks + anti-news-bulletin lock → `VERDICT: APPROVED`).
   * **HARD STOP (`SCRIPT_GATE`):** Present the clean full spoken script (`script_tts.txt`), the stripped `script_for_flow.txt` (for Google Flow), the reserved `[MAP:]` / `[HYPERFRAME:]` / `[ARTICLE:]` breakdown verifying it stays inside the runtime-scaled caps, word count, `108–120 WPM` runtime range, `sources.md`, and `pinned_comment.txt`, then **STOP**.

---

## 5. Phase 2 Workflow (Drive Assets + Maps + HyperFrames + Articles → Render → Master → Deliver)

1. Pull `Channel2_Pipeline/projects/<slug>/raw_assets/` (images from the user's Google Flow tool only — **no 3-second `ai_loop` videos, no on-screen narrator cutouts**) and `Channel2_Pipeline/audio_library/` from Drive.
2. Synthesize clean single-pass `Finn` (`hi-IN`) `voiceover.wav` if not already present, align via `tools/run_whisper.py` + `engine/animlib.py align-words` → `words.json`, and snap all visual beats (Flow images + animated maps + HyperFrames + articles) to real spoken timestamps with `tools/anchor_words.py --strict`.
3. Clean watermarks, capture real Playwright articles (`--portrait` on 9:16; obey runtime-scaled cap), render HyperFrames motion graphics/connectors (`motion_design/`, `render_continuous.py`, `motion_cards.py`), verify animated India map sovereignty (`engine/india_map.py verify`), and pass Stage 4.5 `asset-qc-director.md`.
4. Run `engine/build_subtitles.py`, `engine/render_geo.py --validate-only`, render `silent.mp4`, and master via `mix_audio.py`.
5. Pass `visual-qa-director.md`, upload `final_<slug>.mp4` + `thumbnail_<slug>.png` to `Channel2_Pipeline/outbox/`, update `covered_topics.md`, and share Drive links + `pinned_comment.txt` + Unlisted Copyright Check reminder.

---

## 6. Hard Bans

* Separate Drive workspace (`Channel2_Pipeline/` only; never `Video_Pipeline/`).
* India Map Sovereignty (Aksai Chin, Shaksgam Valley, PoK, Siachen strictly inside `IND`).
* **Strict Topic Freshness:** Zero topics older than yesterday (`> 1 day old` / `> 36h`) unless explicitly requested.
* Zero `[CLIP:]`, real-world leader footage, lower-third source credit bars, or deepfake AI leader speech.
* **Zero on-screen narrator cutouts** (`0` narrator scenes).
* **Zero 3-second `ai_loop` videos** anywhere in the pipeline.
* **Zero prompt generation (`prompts.json`), scene designer, or shot-list gatekeeper in Phase 1.**
* Never exceed the runtime-scaled caps for HyperFrames, Animated Maps, or Playwright Articles.
* Never skip `TOPIC_GATE`, deep web research, `SCRIPT_GATE`, Stage 4.5 `asset-qc-director`, or final `visual-qa-director`.
