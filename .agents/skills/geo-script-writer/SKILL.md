---
name: geo-script-writer
description: Writes story-first, high-retention Indian Hinglish geopolitics scripts (Finn voice, hi-IN, single-pass, 108-120 WPM; 45-58s 9:16 Shorts locked to Style 1 Breathless Domino Flow or Style 5 Crime-Scene Rewind, or 5-12 min 16:9) with runtime-scaled [MAP:], [HYPERFRAME:], and [ARTICLE:] cues, verified sources.md, TTS-scrubbed script_tts.txt, and a stripped visuals-only script_for_flow.txt for Google Flow.
---
# Geo Script Writer (Channel 2)

**Single Source of Truth:** Follow `voice_style.md` for all voice, pacing (`108–120 WPM`), and storytelling rules, and `GEMINI.md` for production constraints.

## Locked Shorts Style Rule (Format A)
For every 45–58s Short, write strictly in **Style 1 (Breathless Domino Flow)** or **Style 5 (Crime-Scene Rewind — Consequence First)** (or a blend of both), per `voice_style.md` Section 2 & 4. Never write flat textbook summaries or Wikipedia-bio openers.

## Runtime-Scaled Special-Visual Caps (HARD RULE)
Keep **~85–90%+** of spoken words for Google Flow visuals. Scale `[HYPERFRAME:]`, `[MAP:]`, and `[ARTICLE:]` strictly to video length:
- **10-Min Video (`~1,080–1,200` words):** HyperFrames **`<= 30s`** · Animated Maps **`<= 20s`** · Playwright Articles **`<= 20s`**
- **5-Min Video (`~500–600` words):** HyperFrames **`<= 15s`** (~28 words max) · Animated Maps **`<= 10s`** (~19 words max) · Playwright Articles **`<= 10s`** (~19 words max)
- **45–58s Short (`~90–110` words):** HyperFrames **`<= 5s`** (max 1 beat) · Animated Maps **`<= 5s`** (max 1 beat) · Playwright Articles **`<= 5s`** (max 1 beat)

## Output Files
- `projects/<slug>/script.txt` — Master story-first Hinglish script (`[HOST]` single-pass `Finn`, `hi-IN`) containing 100% of spoken narration, with explicit cues placed directly above every line covered by a non-Flow visual:
  - `[MAP: bbox=... | highlight=IND:#F59E0B,... | pin=...]` *(animated India-sovereign maps for routes/locations only)*
  - `[HYPERFRAME: <template/card> | <details>]` *(HyperFrames continuous connectors & `motion_cards.py` motion graphics)*
  - `[ARTICLE: Source | Date | Headline | Highlight]` *(real Playwright article screenshots)*
- `projects/<slug>/script_tts.txt` — Generated via `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt` (keeps 100% of spoken lines for `Finn` voiceover).
- `projects/<slug>/script_for_flow.txt` — Generated via `python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt --manifest projects/<slug>/special_visuals_map.json`. **Removes all `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` lines** so only the lines that need Google Flow to generate still visuals remain.
- `projects/<slug>/sources.md` — `>= 2` independent credible HTTPS URLs (or 1 primary official gov/UN doc) per factual claim.
- `projects/<slug>/pinned_comment.txt` — 1 sharp, balanced Hinglish debate question.

## Mandatory Pre-Draft & Lint Workflow
1. **Write Backwards From the Payoff:** Lock the sharpest ending consequence first, then open with either **Style 5 (Consequence-First Rewind)** or **Style 1 (Breathless Domino Flow)**.
2. **Enforce Anti-News-Bulletin Lock (`voice_style.md` Section 2):** Zero wire-headline openers, zero bio clutter, zero meta-signposting (*"asli twist yeh hai"*), zero obvious filler, max 3 beats on `<60s` Shorts (`~90–110` words), max 1 number/date per spoken sentence.
3. **Tag Special Visual Lines Within Scaled Caps:** Put `[MAP: ...]`, `[HYPERFRAME: ...]`, or `[ARTICLE: ...]` on its own line immediately above the exact short spoken line it covers, strictly inside the runtime-scaled caps above.
4. **Run Linter, TTS Scrub & Flow Stripper:**
   - `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required)
   - `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`
   - `python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt --manifest projects/<slug>/special_visuals_map.json`
5. **Present at `SCRIPT_GATE` (END OF PHASE 1):** Show the clean full spoken read-through (for `Finn` narration), the stripped `script_for_flow.txt` (ready to paste into Google Flow), the reserved `[MAP:]` / `[HYPERFRAME:]` / `[ARTICLE:]` breakdown verifying it stays inside the runtime-scaled caps, word count, `108–120 WPM` runtime range, and `pinned_comment.txt` — then **STOP**.
