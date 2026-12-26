---
name: geo-script-writer
description: Writes deeply researched, story-first Indian Hinglish geopolitics scripts (Finn voice, hi-IN, single-pass, 108-120 WPM; both Format A 45-58s Shorts and Format C 5-12 min Long-Form locked to Style 1 Breathless Domino Flow and Style 5 Crime-Scene Rewind) using a strict 2-pass write-first-then-tag workflow, runtime-scaled [MAP:], [HYPERFRAME:], and [ARTICLE:] cues, verified sources.md, TTS-scrubbed script_tts.txt, and a stripped visuals-only script_for_flow.txt for Google Flow.
---
# Geo Script Writer (Channel 2)

**Single Source of Truth:** Follow `voice_style.md` for all voice, pacing (`108–120 WPM`), research depth, and storytelling rules, and `GEMINI.md` for production constraints.

## Locked Narrative Style Rule (Format A Shorts AND Format C Long-Form)
For **both** 45–58s Shorts and 5–12 min Long-Form explainers, write strictly in **Style 1 (Breathless Domino Flow)** and **Style 5 (Crime-Scene Rewind — Consequence First)** per `voice_style.md` Section 2 & 4 (on Long-Form: Style 5 cold open on a named casualty → Style 1 domino body → hidden mechanism/loophole reveal → Plant & Payoff callback). Never write flat textbook summaries or Wikipedia-bio openers.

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

## Mandatory 3-Step Research → Pure Story → Tagging Workflow
1. **Deep Web Research Pass (BEFORE Writing a Single Line):**
   - Never rely only on a competitor YouTube video's summary. Research primary, economic, and defence sources (`PIB`, think tanks, financial press, trade/ministry docs) to lock:
     - **Named real-world casualties/entities** (specific companies, contracts, ports, trade councils).
     - **At least 1 hidden structural mechanism or loophole** (treaty clause, tariff asymmetry, legal backdoor) that delivers a genuine *"Wait — I didn't know THAT!"* reveal.
     - **A multi-step domino chain** (*Action A → Retaliation B → Escalation C → Backfire D*).
2. **Pass 1 — Write Pure Story First (ZERO Visual Tags):**
   - Lock the ending Plant & Payoff first, then draft the **entire spoken Hinglish script with zero `[MAP:]`/`[HYPERFRAME:]`/`[ARTICLE:]` tags** so the Style 5 + Style 1 rhythm stays completely unbroken.
   - Enforce Anti-News-Bulletin Lock (`voice_style.md` Section 2): zero wire-headline openers, zero bio clutter, zero meta-signposting (*"asli twist yeh hai"*), zero obvious filler, max 1 number/date per spoken sentence.
3. **Pass 2 — Insert Runtime-Scaled Tags, Lint & Strip for Flow:**
   - Only after the spoken story is locked, place `[MAP: ...]`, `[HYPERFRAME: ...]`, or `[ARTICLE: ...]` on its own line immediately above the exact short spoken lines they cover, strictly inside the runtime-scaled caps above.
   - Run:
     - `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required)
     - `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`
     - `python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt --manifest projects/<slug>/special_visuals_map.json`
4. **Present at `SCRIPT_GATE` (END OF PHASE 1):** Show the clean full spoken read-through (`script_tts.txt`), the stripped `script_for_flow.txt` (ready to paste into Google Flow), the reserved `[MAP:]` / `[HYPERFRAME:]` / `[ARTICLE:]` breakdown verifying it stays inside the runtime-scaled caps, word count, `108–120 WPM` runtime range, verified `sources.md`, and `pinned_comment.txt` — then **STOP**.
