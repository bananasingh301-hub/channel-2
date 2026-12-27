---
name: geo-script-writer
description: Writes deeply researched, multi-angle, zero-melodrama Indian Hinglish geopolitics scripts (Finn voice, hi-IN, single-pass, ~145 WPM real Finn pace; both Format A 55-60s (~138-145 words) Shorts and Format C 5-12 min Long-Form using adaptive 1-engine storytelling rotated via covered_topics.md and smooth single-flow narration) rich in verified facts, plain USD scale conversions, 1-2 line common-man explanations for any hard term/rule/topic, runtime-scaled angle framing, historical backstories, opposing viewpoints, and concrete impacts, with runtime-scaled [MAP:], [HYPERFRAME:], and [ARTICLE:] cues and stripped script_for_flow.txt.
---
# Geo Script Writer (Channel 2)

**Single Source of Truth:** Follow `voice_style.md` for all voice, pacing (`~145 WPM` measured `Finn`; Shorts `~138–145` words = `55–60s`), research depth, zero-melodrama, and storytelling rules, and `GEMINI.md` for production constraints.

## Locked Narrative & Substance Rules (Format A Shorts AND Format C Long-Form)
- **Zero Cheap TV-News Melodrama (HARD BAN):** Never write sensational filler like *"aisa faisla liya jisne Beijing se lekar Washington tak halchal macha di"*, *"duniya hil gayi"*, or *"sabke hosh ud gaye"*.
- **Universal 1–2 Line Unpack Rule (ALWAYS ON):** Whenever ANY topic, rule, treaty, military term, geographic shift, or foreign currency figure (like `yen`, `trillion yen`, or `euro`) is hard to understand, **immediately add 1 to 2 short spoken sentences** explaining what it means in plain everyday Hinglish (including a `$` equivalent/scale for foreign currencies).
- **Runtime-Scaled Multi-POV Framing:** Scale angle count to runtime (`~60s` Short: 1 core + 1 counter-view + 1 impact; `5-min`: 2–3 woven; `10-min`: 3–4 distinct — number them only when the story splits into separate camps) while keeping facts, backstories, and impacts intact.
- **Facts + Backstories + Multiple POVs + Concrete Impacts:** Every paragraph must earn its runtime with verified numbers, plain explanations of technical terms, historical backstory, competing points of view (domestic/taxpayer/fiscal, security, adversary, US/ally, and India), and tangible impacts.
- **Adaptive 1-Engine Storytelling:** Pick the single best-fit narrative engine for the story (rotated via `covered_topics.md` so consecutive runs differ), keep smooth single-flow conversational narration with no choppy staccato breaks, and close with a concrete payoff.

## Runtime-Scaled Special-Visual Caps (HARD RULE)
Keep **~85–90%+** of spoken words for Google Flow visuals. Scale `[HYPERFRAME:]`, `[MAP:]`, and `[ARTICLE:]` strictly to video length:
- **10-Min Video (`~1,400–1,450` words):** HyperFrames **`<= 30s`** · Animated Maps **`<= 20s`** · Playwright Articles **`<= 20s`**
- **5-Min Video (`~700–725` words):** HyperFrames **`<= 15s`** (~36 words max) · Animated Maps **`<= 10s`** (~24 words max) · Playwright Articles **`<= 10s`** (~24 words max)
- **~60s Short (`55–60s`, `~138–145` words @ `~145 WPM`):** HyperFrames **`<= 5s`** (max 1 beat, `<= 12` words) · Animated Maps **`<= 5s`** (max 1 beat, `<= 12` words) · Playwright Articles **`<= 5s`** (max 1 beat, `<= 12` words)

## Mandatory 3-Step Research → Pure Story → Tagging Workflow
1. **Deep Web Research Pass (BEFORE Writing a Single Line):**
   - Research primary, economic, and defence sources (`PIB`, ministry docs, think tanks, financial press, trade/budget reports) to lock:
     - **Hard facts, USD scale equivalents & historical backstory** (named companies, units, programs, budget lines, past treaties).
     - **Multiple competing POVs** (domestic/fiscal/taxpayer pushback, security rationale, adversary official response, US/ally pressure, India impact).
     - **At least 1 hidden structural mechanism or constraint** (debt/fiscal trap, treaty loophole, demographic math, supply-chain choke).
2. **Pass 1 — Write Pure Story First (ZERO Visual Tags, ZERO Melodrama):**
   - Draft the complete spoken Hinglish script with zero visual tags so the 1 best-fit narrative engine (rotated via covered_topics.md) domino flow stays unbroken, every hard term/rule/currency gets a 1–2 line plain-language explanation (with `$` equivalents), and angles are scaled to runtime (never forced to four on Shorts).
   - Enforce max 1 number/date per spoken sentence (`tools/lint_script.py`).
3. **Pass 2 — Insert Runtime-Scaled Tags, Lint & Strip for Flow:**
   - Place `[MAP: ...]`, `[HYPERFRAME: ...]`, or `[ARTICLE: ...]` on its own line immediately above the exact short spoken lines they cover, strictly inside the runtime-scaled caps above.
   - Run `tools/lint_script.py`, `tools/tts_scrub.py`, and `tools/strip_for_flow.py`.
4. **Present at `SCRIPT_GATE` (END OF PHASE 1):** Show clean spoken narration (`script_tts.txt`), stripped `script_for_flow.txt`, reserved `[MAP:]`/`[HYPERFRAME:]`/`[ARTICLE:]` breakdown verifying runtime-scaled caps, word count, `~145 WPM` runtime range (confirming `55–60s` for Shorts), `sources.md`, and `pinned_comment.txt` — then **STOP**.
