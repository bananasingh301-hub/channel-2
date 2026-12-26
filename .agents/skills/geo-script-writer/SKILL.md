---
name: geo-script-writer
description: Writes story-first, high-retention Indian Hinglish geopolitics scripts (Finn voice, hi-IN, single-pass, 108-120 WPM; 45-58s 9:16 Shorts or 5-12 min 16:9) with inline [MAP:], [HYPERFRAME:], and [ARTICLE:] cues, verified sources.md, TTS-scrubbed script_tts.txt, and a stripped visuals-only script_for_flow.txt for Google Flow.
---
# Geo Script Writer (Channel 2)

**Single Source of Truth:** Follow `voice_style.md` for all voice, pacing (`108–120 WPM`), and storytelling rules, and `GEMINI.md` for production constraints.

## Output Files
- `projects/<slug>/script.txt` — Master story-first Hinglish script (`[HOST]` single-pass `Finn`, `hi-IN`) containing 100% of spoken narration, with explicit cues placed directly above every line covered by a non-Flow visual:
  - `[MAP: bbox=... | highlight=IND:#F59E0B,... | pin=...]` *(animated India-sovereign maps for routes/locations only)*
  - `[HYPERFRAME: <template/card> | <details>]` *(HyperFrames continuous connectors & `motion_cards.py` motion graphics)*
  - `[ARTICLE: Source | Date | Headline | Highlight]` *(real Playwright article screenshots, `<= 20.0s` total)*
- `projects/<slug>/script_tts.txt` — Generated via `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt` (keeps 100% of spoken lines for `Finn` voiceover).
- `projects/<slug>/script_for_flow.txt` — Generated via `python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt --manifest projects/<slug>/special_visuals_map.json`. **Removes all `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` lines** so only the lines that need Google Flow to generate still visuals remain.
- `projects/<slug>/sources.md` — `>= 2` independent credible HTTPS URLs (or 1 primary official gov/UN doc) per factual claim.
- `projects/<slug>/pinned_comment.txt` — 1 sharp, balanced Hinglish debate question.

## Mandatory Pre-Draft & Lint Workflow
1. **Write Backwards From the Payoff:** Draft 3 fact-grounded hooks internally (mid-action shock, curiosity gap, or real contradiction — never invent a fake contradiction) and pick the sharpest.
2. **Enforce Anti-News-Bulletin Lock (`voice_style.md` Section 2):** Zero wire-headline openers, zero meta-signposting (*"asli twist yeh hai"*), zero obvious filler, max 3 beats on `<60s` Shorts (`~90–110` words), max 1 number/date per spoken sentence.
3. **Tag Special Visual Lines Explicitly:** Put `[MAP: ...]`, `[HYPERFRAME: ...]`, or `[ARTICLE: ...]` on its own line immediately above the exact spoken line it covers so `tools/strip_for_flow.py` cleanly removes those lines from `script_for_flow.txt`.
4. **Run Linter, TTS Scrub & Flow Stripper:**
   - `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required)
   - `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`
   - `python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt --manifest projects/<slug>/special_visuals_map.json`
5. **Present at `SCRIPT_GATE` (END OF PHASE 1):** Show the clean full spoken read-through (for `Finn` narration), the stripped `script_for_flow.txt` (ready to paste into Google Flow), the list of `[MAP:]` / `[HYPERFRAME:]` / `[ARTICLE:]` lines reserved for Phase 2, word count, `108–120 WPM` runtime range, and `pinned_comment.txt` — then **STOP**.
