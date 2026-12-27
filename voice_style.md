# Channel 2 Voice & Storytelling Engine (`voice_style.md`)

> **Single Source of Truth** for Channel 2 scripting, voice, and storytelling craft.
> **Core Identity:** Sharp, conversational urban Indian **Hinglish** geopolitics storytelling (India-first analytical lens — fair, factual, balanced, never toxic).

---

## 1. Locked Voice & Pacing (100% Hinglish — Single-Pass `Finn`)

- **Host Voice:** **`Finn`** (`hi-IN`, warm & soothing) in **clean single-pass TTS ONLY** (never chop/stitch multi-beat emotional chunks; no `[VOICE:]` cameo switching; never use coarse `Charon`).
- **Verified Pacing Range:** Real measured **`Finn` (`hi-IN`) canonical pace = `~145 WPM`** (`91` words = `37.71s`, applied across both Shorts and Long-Form)
  - **Companion Short (`55–60s`, never under `40s`):** `~138–145` spoken words (measured `@ ~145 WPM`)
  - **5-Min Explainer:** `~700–725` spoken words (measured `@ ~145 WPM`)
  - **10-Min Explainer:** `~1,400–1,450` spoken words (measured `@ ~145 WPM`)
- **Language Style:** Everyday urban Indian **Hinglish** (Career247 / Prashant Dhawan conversational flow) — **strictly zero bookish/textbook Hindi**.
- **Tone Edge:** Calm, grounded, analytical — zero sensational TV-news hype, zero gloating, never punching down on ordinary people or victims.

---

## 2. Story-First Craft Rules (Anti-News-Bulletin & Zero-Melodrama Lock — HARD STANDARD)

Facts are ingredients, **not** a story — and cheap TV-news melodrama is NOT storytelling. Any script that reads like a wire-news summary, recycles surface YouTube talking points, or pads sentences with dramatic filler MUST be rejected before `SCRIPT_GATE`.

1. **HARD BAN on Cheap TV-News Melodrama (Substance Over Hype):**
   - **NEVER** write empty dramatic anchor lines like *"aisa faisla liya jisne Beijing se lekar Washington tak halchal macha di"*, *"poori duniya hil gayi"*, *"sabke hosh ud gaye"*, *"abhutpoorva jhatka"*, or *"khalbhali mach gayi"*.
   - Replace every dramatic filler line with **concrete facts, historical backstory, multiple angles, different points of view, and real-world impacts**:
     - **Universal 1–2 Line Plain-Language Unpack Rule (ALWAYS ON):** Whenever ANY foreign currency figure (e.g., `yen`, `trillion yen`, `euro`), technical term, treaty/rule, military concept, geography/route, or strategic move appears that a common viewer might not immediately grasp, **immediately add 1 to 2 short spoken sentences** translating it into plain everyday Hinglish (including a `$` equivalent/scale for foreign currencies and what it actually means on the ground). Never assume prior jargon knowledge.
     - **Runtime-Scaled Angle Framing:** Scale angle count to runtime (`~60s` Short: 1 core + 1 counter-view + 1 impact; `5-min`: 2–3 woven; `10-min`: 3–4 distinct — number them only when the story splits into separate camps) while keeping transitions clause-welded and grounded rather than mechanical listicle filler.
     - **Exact Facts & Backstory:** Specific numbers, dates, treaties, weapon systems, company names, and the historical chain that caused today's move.
     - **Multiple Points of View (POV):** Always show the story from multiple sides — e.g., the country's own security logic, **domestic taxpayers/protesters/fiscal constraints**, the **adversary's official argument**, **US/ally pressure**, and **India's strategic & economic impact**.
     - **Tangible Impacts & Term Explanations:** Explain technical terms and strategic moves in plain common-man language (adding extra explanatory sentences whenever a concept is dense) plus what changes on the ground.
2. **Mandatory Deep-Research Pass Before Writing:**
   - Never draft solely from a competitor YouTube video's title or surface talking points.
   - Before writing a single spoken line, research across primary, economic, and defence sources (PIB, ministry docs, think tanks, financial press, trade/budget reports) to lock:
     - **Named real-world entities & figures** (specific companies, contracts, units, budget lines, domestic debates).
     - **At least 1 hidden structural mechanism or loophole** (treaty clause, tariff asymmetry, demographic/fiscal trap, legal backdoor) that creates a genuine *"Wait — I didn't know THAT!"* reveal.
     - **A concrete multi-step domino chain** (*Backstory A → Trigger B → Multi-POV Friction C → Strategic Impact D*).
3. **Write Backwards From the Payoff (Pure Story First, Tags Second):**
   - Lock the sharpest ending insight/implication FIRST, then write the **complete spoken story with zero `[MAP:]` / `[HYPERFRAME:]` / `[ARTICLE:]` tags** so the rhythm never gets chopped into artificial stubs. Only insert visual tags in Pass 2 after the spoken narrative is locked.
4. **Adaptive 1-Engine Selection (Rotated via `covered_topics.md` — Shorts & Long-Form):**
   - Pick the **single best-fit narrative engine** for the story rather than forcing the same formula on every video, and rotate so consecutive scripts do not repeat the previous run's engine.
   - Keep **smooth single-flow conversational narration** across sentences (linking ideas with natural connectors like `kyunki`, `jahan`, `par`, `jiska matlab hai`, `isliye`) — no choppy staccato resets — isolating only short special-cue lines (`<= 12` words / `<= 5s` on Shorts) for `strip_for_flow.py`.
   - Scale angle count to runtime (`~60s` Short: 1 core + 1 counter-view + 1 impact; `5-min`: 2–3 woven; `10-min`: 3–4 distinct) and close with a concrete payoff/callback grounded in the opening fact.
   - **HARD BAN:** Flat wire-headline openers, cheap melodramatic anchor lines (*"Beijing se Washington tak halchal"*), Wikipedia bio labels (*"Former diplomat X bole..."*), greetings, `"Imagine..."`, leading calendar dates, and lazy meta-signposting (*"Lekin asli twist yeh hai..."*, *"asli shock yeh hai..."*). Never invent a fake contradiction.
5. **Anti-Fact-Dump Rule ("Voice Tells the Story, Screen Shows the Spreadsheet"):**
   - **Max 1 number (or date) per spoken sentence** (`tools/lint_script.py`). Exact breakdowns and secondary stats go on `[ARTICLE:]` and visual cards. Every sentence must pass the **One-Listen Test**.

---

## 3. Trust, Tone Gears & Red Lines

- **4-Gear Tone Dial:** Gear 1 (Dry Roast) · Gear 2 (Receipt & Irony — default) · Gear 3 (Strategic Chess) · Gear 4 (Respectful Sharp — wars/casualties, zero jokes).
- **Receipts Over Rants:** Let verified receipts, steel-manned opposing motives, and *Known vs. Claimed vs. Unknown* clarity build trust. 2-Source rule applies to history and fiscal figures too.
- **Hard Red Lines:** Zero `[CLIP:]`, zero real-world leader clips, zero lower-third source credit bars, zero deepfake leader speech, zero copied competitor transcripts, zero cheap melodramatic filler.
- **Delivery:** Present a clean spoken-only read-through (zero `[TAG:]` brackets) at `SCRIPT_GATE`, and deliver generated audio directly when audio-first narration is requested.
