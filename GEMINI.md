# Channel 2 — English Geopolitics Motion Explainer (`GEMINI.md` Single Source of Truth)

All skills, QA agents, and scripts in `E:\channel 2\` defer exclusively to this file. Channel 1 reference files live untouched under `E:\channel 2\reference\`.

---

## 1. Mission & Formats
Fast, credible, conversational **English geopolitics explainers** combining **offline animated maps (with India-accurate borders)**, **clean highlighted article cards**, **per-video dual-style character cutouts with rapid in-place `POSE_SEQUENCE` voice-switch cycling**, and **targeted 3s `360p` `Omni 1.2 Flash` AI video clip loops** (`1 take` only, no limb rigging, zero official leader clips / zero deepfake speech).

- **Main Format (`16:9`, `1920x1080`, 30 fps):** **6–10 minutes**. Tight chapters — zero course-promo bloat.
- **Companion Shorts (`9:16`, `1080x1920`, 30 fps):** **45–58 seconds** (strictly `< 60s`).

## 2. India Map Sovereignty Rule (HARD BLOCKER)
- **Aksai Chin, Shaksgam Valley, PoK (Azad Kashmir & Gilgit-Baltistan), and Siachen Glacier MUST always appear strictly inside India (`IND`).**
- Offline maps use `data/world_countries_ind_10m.geojson` (Natural Earth India Point-of-View) as the primary dataset and India-corrected fallbacks. Never render maps showing Aksai Chin or PoK as part of China or Pakistan.

## 3. Topic Radar (70/30 Hybrid) & Factual Accuracy
- **70% Competitor Velocity Outlier Radar (`competitor_radar.py`):** Poll `channels_radar.json` (`@adda247-skills`, `@WorldAffairsUnacademy`, `@StudyIQEducationLtd`, `@IndiaGlobalReview`, `@CaspianReport`, `@GeopoliticalEconomyReport`). Prioritize stories with **velocity ratio `>= 1.6×`** vs. the channel's recent median views/hour (or spiking across 2+ channels). Never blindly copy `1.0×` daily uploads.
  - **STRICT NO-COPY RULE:** Outlier videos and transcripts are **signal briefs ONLY** (topic, hook question, cited reports). **Never** translate or paraphrase another creator's script line-by-line. Always verify independently and write from scratch.
- **30% Tier-1 Breaking News Radar (`news_radar.py`):** Trigger first-mover coverage ONLY on undeniable global shocks (military strikes, wars, nuclear threats, major tariffs/sanctions, coups, major disasters with geopolitical fallout).
- **5-Lens Angle Collision & 4-Point `TOPIC_GATE` Scorecard:** Follow `.agents/skills/geo-topic-radar/SKILL.md` — collide multiple independent sources through the 5 lenses (*Contradiction/Memory, Quiet Winner, India Wallet/Security, Historical Mirror/Rulebook, Headline vs. Receipt*) and score *Proven Demand, Shelf Life (48–72h+), Unfair Edge, and 2-Source Proof* before pitching.
- **2-Source Accuracy Gate (HARD BLOCKER):** Every factual claim MUST be backed by **at least 2 independent credible sources** (or 1 primary official government/UN/agency document). Never report early unverified rumors as fact.
- **Deduplication:** Check and update `covered_topics.md` on every produced or skipped story.

## 4. Script, Conversational Voice & Zero-Clip Policy
- **Voice System:** Follow [`voice_style.md`](voice_style.md) — *"The Calm Archivist with a Dry Smirk"*: India-first analytical lens (fair, factual, never toxic), Level-3 deadpan sarcasm aimed up at official boasts/U-turns/hypocrisy, mixed dry-editorial + anime reaction gags, flexible (non-mandatory) use of historical precedents/parallels, named geopolitical/economic frameworks (*Triffin Dilemma*, *Cobra Effect*, *Thucydides Trap*, etc.), *Known vs. Claimed vs. Unknown* checks, India wallet impact, *"Who Quietly Wins?"* angle, and viral myth checks.
- **Retention & Flow Architecture (HARD STANDARD — see Section 2 & Golden Reference Script in `voice_style.md`):**
  - Use the **3-Pass Backward Writing workflow** (Architect payoffs/loops first → `BUT / THEREFORE` flow → Retention pass).
  - **Nested Loops / Delayed Payoff:** Open the main question early, **explicitly bookmark it** (never answer straight away AND never ignore it sideways), drop breadcrumbs every 60–90s, pay off mini-loops with a **10-second re-hook**, and pay off the main loop near the end.
  - **Zero `"and then"` lists** — connect beats with conflict (`BUT`) or consequence (`THEREFORE`).
  - **Anti-Fact-Dump Rule (HARD STANDARD):** **Max 1 number (or date) per spoken sentence** — the spoken voice carries the headline number + plain human meaning; exact dates & detailed breakdowns live on `[ARTICLE:]` / stat cards. Must pass the **One-Listen Test**.
  - **Clean Read-Through Required at `SCRIPT_GATE`:** Always show a clean spoken-only script (no inline tags cluttering reading) alongside tagged `script.txt`.
- **Tone & Trust:**
  - Start directly in the story (no greetings, no early promos, no `"Imagine..."` clichés).
  - Use plain English, vivid analogies for big numbers/jargon, and natural conversational pivots.
  - Stay fair and balanced: steel-man the other side's argument and disclose pending caveats.
  - **2-Source rule applies to history & frameworks too** (verify past dates, quotes, and numbers).
  - **HARD BAN:** ethnic/national stereotyping, gloating/schadenfreude, unverified `"false flag"` leaps, partisan adjective stacking, punching down on ordinary people or victims.
- **Closing Style:** Combine **1 crisp paradox statement + 1 direct fair debate question**.
- **Structure (Main `16:9`):**
  1. **Cold Open Hook** (what just happened + immediate stakes)
  2. **The Key Facts / Article Cards** (clean highlighted reporting)
  3. **The Map & Context** (why this spot/deal/weapon matters)
  4. **The Bigger Game** (what key countries gain or lose)
  5. **What Happens Next** (grounded scenarios + sharp closing thought/question)
- **Dual-Script Rule:** Keep **exact dates, numbers, symbols (`$50B`, `14%`, `F-35`, `UN`, `NATO`)** inside `script.txt` for fact-checking & on-screen cards. Run `tools/tts_scrub.py` to generate `script_tts.txt` for voice synthesis.
- **Host Voice + Optional Cameo Voices — NO Leader Clips / NO Lower-Third Credits / ZERO Deepfake Speech:**
  - **1 conversational, authoritative English `[HOST]` voice** carries all facts, storytelling, and analysis.
  - Optional short **cameo `[VOICE: <role> — <tone>]` lines** (`~1 every 45–60s`, `8–10` per 10-min video, `1–2` per Short; 2–12 words, reaction/thought-bubble only — *generic archetypes or viewer skeptic, NEVER living leaders*, stitched via `tools/merge_vo.py` at `-15.0 LUFS`/chunk with Cross-Interrupt Continuity). Skip goofy cameos on Gear 4 wars/tragedies.
  - **DO NOT use official leader video/audio clips.**
  - **DO NOT use lower-third source credit bars.**
  - **ZERO fake/deepfake AI leader speech.**

## 5. Continuous Visual Engine, Dual-Style System & Per-Video Dynamic Cast
- **Canonical Visual Bible:** Follow [`visual_style.md`](visual_style.md) — *"Continuous Editorial Cinema"* using **HyperFrames (`E:\channel 2\motion_design\`, 461 local Apache 2.0 items + `tokens.css` + static `grain_tile.png`)**, **Eli Guillou / Pearson *One* continuous zero-cut morph connectors** (`red_bar_slit`, `orb_color_flood`, `portal_rewind`, `line_to_route`, `india_map_camera`), **Vector Law easing**, and **word-locked timing via `tools/anchor_words.py`**.
- **Style 1 (`style1` — Editorial Warm Paper `#fdfae7` / Slate) = Default (~75% of video):** Normal narration, receipts, diplomacy, trade/economy, map overviews, comparisons.
- **Style 3 (`style3` — Obsidian War-Room `#0b0f17`) = High-Stakes Impact (~25% of video):** Thumbnails, cold-open hero frames, wars/crises/nuclear threats, sharp verdict beats.
- **Camera-Angle Variety, Zero Ping-Pong & Card Anchor Rule:** Mix **`TOP_DOWN`, `OTS`, `CUTAWAY`, `low_angle`, `side_profile`, and `split_screen`**, choreograph camera focus with **`focus_target`**, never repeat the exact same `(pose, plate, camera_framing)` back-to-back, **never center text boxes/badges/stat cards** (anchor strictly **`top-right` or `bottom-right`** above subtitles), and **skip cheap repeated rubber stamps**.
- **NO RANDOM MIXING:** Never place a `style1` cutout and a `style3` cutout in the same frame.
- **Dynamic Per-Video Cast (NO Hardcoded Cast Library):**
  - Do **NOT** maintain a fixed global cast list.
  - Create characters/cutouts **per video according to who that video actually needs**, inside `projects/<slug>/cast/` (using `cast_manager.py --project projects/<slug>`).
  - Lock outfit, hair, glasses, and palette consistently across `style1` and `style3` within that video.
- **Anti-Slideshow Rhythm & Voice-Switch Pose Cycling (Monetization Safety):**
  - Visual beat change (continuous morph, pose swap, camera glide, map route draw, article highlight sweep, data counter) every **2.0–2.5s** (hard block: dead static cutout holds **`> 5.0s`** without a pose swap or visual change).
  - **Voice-Switch / Reaction `POSE_SEQUENCE` Cycling (`I9O5UBbLcjU` `0:18–0:21` pattern):** Whenever `[VOICE: <role>]` cameo narration changes, a skeptic/viewer question appears, or a reaction lands, cycle **2–4 Pose-0-locked poses** of that same character **in-place over the same background** (`pose_cycle` at `~0.35–0.55s`/pose or timed `poses[]` swaps) with a crisp **`0.10s` `±5%` squash-pop** on each swap (`render_geo.py`).
  - **Targeted 3s AI Video Clip Loops (`ai_loop` — `360p`, `1 take` only, `Omni 1.2 Flash`):** Allowed strictly for complex hero actions, physical contact, or stylized ambient loops that cutouts cannot animate cleanly. **Never** use `ai_loop` for living-leader deepfake speech or official leader footage (`clip` scene type remains hard-banned).
  - **No Sprite Sheets in Reference:** `reference/change-/` explicitly retired/banned `SPRITE_SHEET` scripts — use Pose-0-locked `POSE_SEQUENCE` PNG swaps (`pose_cycle` / `poses[]`) instead.
- **Subtitles:** Clean bold white text with dark backing/stroke + **`#FFD166` active spoken word** (`[HOST]`) / optional **`#7DD3FC` soft cyan** (`[VOICE:]` cameo) (`y = 0.88` landscape, `y = 0.76` portrait). All HUDs/cards stay cleanly above the subtitle safe zone.

## 6. Timestamp-Locked Pipeline, Audio Mastering & Pre-Publish Hygiene
- **Voiceover → Whisper → Align → Anchor → Subtitles:**
  1. `tools/merge_vo.py` (`-15.0 LUFS`/chunk, 48 kHz mono PCM) → `voiceover.wav`
  2. `tools/run_whisper.py --model small.en --glossary-file script.txt` (VAD ON) → `words_raw.json`
  3. `engine/animlib.py align-words` (restores `$41B`/`56.7%`/`NATO`/`₹`/`crore` + `speaker` tags) → `words.json`
  4. `tools/anchor_words.py` (resolves `"at_word"` / `"at_phrase"` cues on morphs, highlights, pins & SFX) → `geo_blueprint_timed.json`
  5. `engine/build_subtitles.py` (scene-window locked, zero bleed across cuts) → `subtitles_seed.json`
- **Master Mix (`mix_audio.py`):** **`-14.0 ± 0.5 LUFS`**, true peak **`<= -1.0 dBTP`** (render with `TP=-1.5` ceiling), BGM ducked under host VO (`-11.5 dB` bed, `-2.8 dB` dip at `2200 Hz`, brief `0.4s` drops before receipts/stamps). Use `sound_design/` first (skip Channel 1 comedy SFX on serious topics); fetch royalty-free BGM from the web **on the go** only when a fitting track is not present locally.
- **Pre-Publish:** Include verified source URLs in video description, upload **Unlisted** first for Copyright/Content-ID check, update `covered_topics.md`, and pin 1 sharp analytical question in `pinned_comment.txt`.
