---
name: geo-script-writer
description: Writes story-first, high-retention Indian Hinglish geopolitics scripts (Finn voice, hi-IN, single-pass, 108-120 WPM; 45-58s 9:16 Shorts or 5-12 min 16:9) with inline [STYLE:], [MAP:], [ARTICLE:], [VISUAL GAG:] cues, verified sources.md, and TTS-scrubbed script_tts.txt.
---
# Geo Script Writer (Channel 2)

**Single Source of Truth:** Follow `voice_style.md` for all voice, pacing (`108–120 WPM`), and storytelling rules, and `GEMINI.md` for production constraints.

## Output Files
- `projects/<slug>/script.txt` — Story-first Hinglish script (`[HOST]` single-pass `Finn`, `hi-IN`) with inline cues: `[STYLE: dslr]`, `[MAP: ...]`, `[ARTICLE: Source | Date | Headline | Highlight]`, `[VISUAL GAG: ...]`.
- `projects/<slug>/script_tts.txt` — Generated via `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`.
- `projects/<slug>/sources.md` — `>= 2` independent credible HTTPS URLs (or 1 primary official gov/UN doc) per factual claim.
- `projects/<slug>/pinned_comment.txt` — 1 sharp, balanced Hinglish debate question.

## Mandatory Pre-Draft & Lint Workflow
1. **Write Backwards From the Payoff:** Draft 3 fact-grounded hooks internally (mid-action shock, curiosity gap, or real contradiction — never invent a fake contradiction) and pick the sharpest.
2. **Enforce Anti-News-Bulletin Lock (`voice_style.md` Section 2):** Zero wire-headline openers, zero meta-signposting (*"asli twist yeh hai"*), zero obvious filler, max 3 beats on `<60s` Shorts (`~90–110` words), max 1 number/date per spoken sentence.
3. **Run Linter & TTS Scrub:** `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md` (`0 error(s)` required) + `tools/tts_scrub.py`.
4. **Present Clean Read-Through at `SCRIPT_GATE`:** Show clean spoken-only copy (zero `[TAG:]` brackets), word count, `108–120 WPM` runtime range, plate budget, and `pinned_comment.txt`.
