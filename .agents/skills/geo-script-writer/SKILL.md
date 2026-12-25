---
name: geo-script-writer
description: Writes story-first, high-retention geopolitics scripts (Indian Hinglish default in Finn voice ~105-110 WPM, or English opt-in; 45-58s 9:16 Shorts or 5-12 min 16:9) with inline [STYLE:], [MAP:], [ARTICLE:], [VISUAL GAG:] cues, verified sources.md, and TTS-scrubbed script_tts.txt.
---
# Geo Script Writer (Channel 2)

**Single Source of Truth:** Defer all voice, pacing, and story-craft rules strictly to `voice_style.md` and production constraints to `GEMINI.md` (do not duplicate rules).

## Output Files
- `projects/<slug>/script.txt` — Story-first master script with inline visual cues:
  - `[STYLE: dslr]` (default Pure Photorealistic DSLR — zero 2D cartoon cutouts on DSLR plates).
  - `[MAP: bbox=... | highlight=IND:#F59E0B,... | pin=...]` *(strictly for routes/geography, India-POV sovereign borders)*.
  - `[ARTICLE: Source | Date | Headline | Highlight phrase]` *(total combined Playwright article time `<= 20.0s`)*.
  - `[VISUAL GAG: ...]` *(concrete physical DSLR visual metaphor)*.
  - `[HOST]` — Single-pass **`Finn`** (`hi-IN`, ~105–110 WPM) for Hinglish default. *(Optional `[VOICE: <role> — <tone>]` cameos apply ONLY to English opt-in episodes; never living leaders.)*
- `projects/<slug>/script_tts.txt` — Generated via `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`.
- `projects/<slug>/sources.md` — Minimum 2 independent credible HTTPS URLs (or 1 primary official gov/UN doc) per factual claim.
- `projects/<slug>/pinned_comment.txt` — 1 sharp, balanced analytical debate question.

## Mandatory Pre-Draft & Lint Workflow
1. **Write Backwards (Climax-First):** Lock the gut-punch payoff first, draft 3 contradiction hooks internally, and pick the sharpest information gap.
2. **Enforce Anti-News-Bulletin Lock (`voice_style.md` Section 2):**
   - **Zero** flat news-ticker openers, **zero** meta-signposting (*"asli twist yeh hai"*), **zero** obvious common-sense filler, **zero** `[CLIP:]` / leader deepfakes / lower-third credit bars.
   - **Shorts (`<60s`, ~95–105 words in `Finn`):** Strictly **3 beats** (0–8s Contradiction Hook → 8–32s Real WHY → 32–55s Plant & Payoff Receipt). Never cram 5–7 disconnected stats.
   - **Anti-Fact-Dump:** Max 1 number/date per spoken sentence; push breakdowns onto `[ARTICLE:]` / visual cards.
3. **Run Programmatic Linter + TTS Scrub:**
   - `python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md --lang hinglish` (or `--lang english`) — must pass `0 error(s)`.
   - `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`.
4. **Present Clean Read-Through at `SCRIPT_GATE`:** Always show a clean spoken-only copy (zero `[TAG:]` brackets) plus word count, WPM runtime, plate budget, and `pinned_comment.txt` for human approval.
