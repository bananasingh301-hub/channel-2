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
     - **Explicit Four-Angle Signpost Before Angles:** Before breaking down the angles, explicitly scale angle count to runtime (`~60s` Short: 1 core + 1 counter-view + 1 impact; `5-min`: 2-3 woven; `10-min`: 3-4 distinct — number them only when the story splits into separate camps) (*"Pehla angle..."*, *"Dusra angle..."*, *"Teesra angle..."*, *"Chautha angle..."*) — still keeping transitions clause-welded and grounded rather than mechanical listicle filler.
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
4. **Locked Narrative Styles (Apply to BOTH Format A Shorts AND Format C Long-Form):**
   - **Style 1 — Breathless Domino Flow:** Zero choppy full-stop resets. Every clause welds straight into the next using forward connectors (`kyunki`, `jahan`, `par`, `jiska matlab hai`, `isliye`) so the viewer never hits an exit point.
   - **Style 5 — Crime-Scene Rewind (Consequence First):** Skip the politics/headline opener completely. Open on a **concrete, verifiable real-world fact or consequence happening right now**, then rewind into the backstory, competing POVs, and impacts.
   - **Recommended Format C Long-Form Formula:** Open with **Style 5 (Crime-Scene Rewind)** on hard ground-level facts → unpack **historical backstory** → state that there are **four angles** and walk through **Angle 1, Angle 2, Angle 3, and Angle 4** using **Style 1 (Breathless Domino Flow)** → close with a **Plant & Payoff** callback.
   - **HARD BAN:** Flat wire-headline openers, cheap melodramatic anchor lines (*"Beijing se Washington tak halchal"*), Wikipedia bio labels (*"Former diplomat X bole..."*), greetings, `"Imagine..."`, leading calendar dates, and lazy meta-signposting (*"Lekin asli twist yeh hai..."*, *"asli shock yeh hai..."*). Never invent a fake contradiction.
5. **Anti-Fact-Dump Rule ("Voice Tells the Story, Screen Shows the Spreadsheet"):**
   - **Max 1 number (or date) per spoken sentence** (`tools/lint_script.py`). Exact breakdowns and secondary stats go on `[ARTICLE:]` and visual cards. Every sentence must pass the **One-Listen Test**.

---

## 3. Trust, Tone Gears & Red Lines

- **4-Gear Tone Dial:** Gear 1 (Dry Roast) · Gear 2 (Receipt & Irony — default) · Gear 3 (Strategic Chess) · Gear 4 (Respectful Sharp — wars/casualties, zero jokes).
- **Receipts Over Rants:** Let verified receipts, steel-manned opposing motives, and *Known vs. Claimed vs. Unknown* clarity build trust. 2-Source rule applies to history and fiscal figures too.
- **Hard Red Lines:** Zero `[CLIP:]`, zero real-world leader clips, zero lower-third source credit bars, zero deepfake leader speech, zero copied competitor transcripts, zero cheap melodramatic filler.
- **Delivery:** Present a clean spoken-only read-through (zero `[TAG:]` brackets) at `SCRIPT_GATE`, and deliver generated audio directly when audio-first narration is requested.
