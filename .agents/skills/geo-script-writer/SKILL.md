---
name: geo-script-writer
description: Writes deeply researched, domino-flow, everyday Indian Hinglish geopolitics scripts (Elio voice, hi-IN, single-pass, natural conversational dynamic pacing ~175-205 WPM / ~189 WPM avg matching reference WAV; 60s Shorts ~170-195 words, 5-min ~850-950 words, 10-min ~1,750-1,900 words, zero forced padding). Writes Pass 1 using only Story & Voice rules, then adds runtime-scaled [MAP:], [HYPERFRAME:], and [ARTICLE:] tags (max 2 cue types in Shorts; visual gags via HYPERFRAME), linting, and stripped script_for_flow.txt in Pass 2.
---
# Geo Script Writer (Channel 2)

**Single Source of Truth:** Follow `voice_style.md` for all Story & Voice rules, pacing (natural conversational `Elio`, dynamic `175–205 WPM` / `~189 WPM` avg from reference WAV; Shorts `~170–195` words = `55–60s`; 5-min `~850–950` words; never pad if complete), and `GEMINI.md` for production constraints.

## Locked Story & Voice Rules (Pass 1 Uses ONLY These Rules)
- **Pre-Writing Brief:** Before writing, note what happened, the viewer's question, what led here, what each side says/wants/fears, and one angle most people miss.
- **Everyday Visual Opener:** Open with an everyday situation anyone can picture. `"Sochiye..."` is one option (not compulsory) and allowed **only** for a comparison (never for an invented scene presented as news). Do **not** repeat the same opener style or comparison as the last 3 videos (`covered_topics.md`).
- **Question Early → Domino Flow → Verdict Near End:** Ask the main question early, connect events like dominoes (no `"pehla, doosra, teesra"`), keep only details/experts that move the story forward (cut any line the story works without), join key points near the end, and give a clear verdict.
- **Real India Link Only:** Look for a genuine India link first; never force one.
- **Everyday Spoken Hinglish:** Flowing sentences, not news-bulletin Hindi (*"darr"* not *"suraksha ki chinta"*, *"aam log"* not *"naagrik"*; keep common English words). Explain hard terms, places, and big amounts simply (max 1 number/date per sentence).
- **Natural Attribution & Zero Drama:** Never invent facts/quotes; check dates (2-source rule). Never announce `"confirmed fact"` or `"claim"` — just say who thinks what. Zero anchor or detective drama (*"suraag jodte hain"*, *"halchal"*). Humour only if natural, at most 2–3 times, never about people getting hurt, and **zero jokes in stories with deaths or injuries**.

## Runtime-Scaled Special-Visual Caps (HARD RULE)
Keep **~85–90%+** of spoken words for Google Flow visuals. **Visual gags must use `[HYPERFRAME:]`** within its cap:
- **10-Min Video (`~1,750–1,900` words):** HyperFrames **`<= 30s`** · Animated Maps **`<= 20s`** · Playwright Articles **`<= 20s`**
- **5-Min Video (`~850–950` words — never pad if complete):** HyperFrames **`<= 15s`** (~36 words max) · Animated Maps **`<= 10s`** (~24 words max) · Playwright Articles **`<= 10s`** (~24 words max)
- **~60s Short (`55–60s`, `~170–195` words @ `Elio` `~175–205 WPM`):** Use **at most TWO** of `[MAP:]`, `[HYPERFRAME:]`, and `[ARTICLE:]` (never all three). Each used cue: **`<= 5s`** (max 1 beat, `<= 12` words).

## Mandatory 3-Step Research → Story-First Pass 1 → Tags/Lint/Files Pass 2
1. **Deep Web Research Pass (BEFORE Writing):**
   - Research across primary, economic, and defence sources (2-source rule; verified dates) and fill out the pre-writing brief.
2. **Pass 1 — Write the Story First (Story & Voice Rules ONLY):**
   - Draft the complete spoken Hinglish script using **only** Story and Voice rules — zero visual tags, zero linter/file mechanics yet. Cut any line the story works without; never pad to hit a word ceiling.
3. **Pass 2 — Insert Tags, Lint & Build Files:**
   - Place `[MAP: ...]`, `[HYPERFRAME: ...]`, or `[ARTICLE: ...]` on its own line immediately above the exact short spoken lines they cover, strictly inside the caps above (max 2 cue types in Shorts).
   - Write `sources.md` and `pinned_comment.txt`, then run `tools/lint_script.py`, `tools/tts_scrub.py`, and `tools/strip_for_flow.py`.
4. **Present at `SCRIPT_GATE` (END OF PHASE 1):** Show clean spoken narration (`script_tts.txt`), stripped `script_for_flow.txt`, reserved `[MAP:]`/`[HYPERFRAME:]`/`[ARTICLE:]` breakdown verifying caps, word count, `Elio` `175–205 WPM` (`~189 WPM` avg) runtime range, explicit Whisper schedule (`Phase 1.5`), `sources.md`, and `pinned_comment.txt` — then **STOP**.
