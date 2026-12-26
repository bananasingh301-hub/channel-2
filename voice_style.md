# Channel 2 Voice & Storytelling Engine (`voice_style.md`)

> **Single Source of Truth** for Channel 2 scripting, voice, and storytelling craft.
> **Core Identity:** Sharp, conversational urban Indian **Hinglish** geopolitics storytelling (India-first analytical lens — fair, factual, balanced, never toxic).

---

## 1. Locked Voice & Pacing (100% Hinglish — Single-Pass `Finn`)

- **Host Voice:** **`Finn`** (`hi-IN`, warm & soothing) in **clean single-pass TTS ONLY** (never chop/stitch multi-beat emotional chunks; no `[VOICE:]` cameo switching; never use coarse `Charon`).
- **Verified Pacing Range:** **`108–120 WPM`**
  - **Companion Short (`45–58s`, `< 60s`):** `~90–110` spoken words
  - **5-Min Explainer:** `~540–600` spoken words
  - **10-Min Explainer:** `~1,080–1,200` spoken words
- **Language Style:** Everyday urban Indian **Hinglish** (Career247 / Prashant Dhawan conversational flow) — **strictly zero bookish/textbook Hindi**.
- **Tone Edge:** Calm, grounded, Level-3 dry irony aimed *up* at official boasts, bluffs, or U-turns — never gloating, never punching down on ordinary people or victims. Dial irony to zero on Gear 4 wars/casualties.

---

## 2. Story-First Craft Rules (Anti-News-Bulletin Lock — HARD STANDARD)

Facts are ingredients, **not** a story. A factually accurate script that reads like a wire-news summary MUST be rejected before `SCRIPT_GATE`.

1. **Write Backwards From the Payoff:** Lock the sharpest ending reveal/implication FIRST, then build the opening line to set it up. Never write forwards from a checklist of facts.
2. **Locked Format A Shorts Styles (ONLY Use Style 1 or Style 5 — or a Blend of Both):**
   - **Style 1 — Breathless Domino Flow (Curious Motion Style):** Zero choppy full-stop resets. Every clause welds straight into the next using forward connectors (`kyunki`, `jahan`, `par`, `jiska matlab hai`, `isliye`) so the viewer never hits an exit point from second 0 to the final gut-punch.
   - **Style 5 — Crime-Scene Rewind (Consequence First):** Skip the politics/headline opener completely. Open on the **concrete real-world consequence happening right now** (e.g., companies packing up offices, tankers rerouting, factories stalling), then rewind into the political/geopolitical blunder that triggered it and pay off the domino chain.
   - **HARD BAN:** Flat wire-headline openers (*"X ne Y se deal sign ki..."*), Wikipedia bio labels (*"Former diplomat X bole..."*), greetings, `"Imagine..."`, leading calendar dates, and lazy meta-signposting (*"Lekin asli twist yeh hai..."*, *"asli shock yeh hai..."*). Never invent a fake contradiction if the facts don't support one.
3. **3-Beat Shorts Micro-Story Budget (`45–58s`, `~90–110` words):**
   - **One story, one domino chain, max 3 beats** — never switch trade/topic directions mid-Short or cram 5–7 disconnected stats:
     - **Beat 1 (0–8s) — Consequence / Domino Hook:** Drop straight into the real-world shock (Style 5) or breathless domino setup (Style 1).
     - **Beat 2 (8–32s) — The Real WHY:** The actual economic/strategic mechanism behind the move with one anchor stat given quick scale (zero obvious common-sense filler).
     - **Beat 3 (32–55s) — Concrete Payoff Close:** Land the sharpest verified consequence (abrupt chilling close or circular replay loop — zero generic essay clichés).
4. **Long-Form Documentary Retention (5–12 min):**
   - **In Medias Res Cold Open** (never chronological *"Kahani shuru hoti hai..."*).
   - **Layered Open Loops:** Open Loop 2 *before* closing Loop 1 every 45–60s; bookmark delayed questions with breadcrumbs so viewers never feel lost.
   - **Strict `BUT / THEREFORE` Domino Flow:** Zero numbered lists (*"pehla, dusra, teesra"*) or *"aur phir"* chains — pivot every beat on conflict (`lekin`) or consequence (`isliye` / `nateeja`).
   - **Plant & Payoff:** Plant a concrete detail in the first 20s and pay it off with irony in the final 20s.
5. **Anti-Fact-Dump Rule ("Voice Tells the Story, Screen Shows the Spreadsheet"):**
   - **Max 1 number (or date) per spoken sentence** (`tools/lint_script.py`). Exact dates, cost splits, and secondary stats go on `[ARTICLE:]` and visual cards. Every sentence must pass the **One-Listen Test**.

---

## 3. Trust, Tone Gears & Red Lines

- **4-Gear Tone Dial:** Gear 1 (Dry Roast) · Gear 2 (Receipt & Irony — default) · Gear 3 (Strategic Chess) · Gear 4 (Respectful Sharp — wars/casualties, zero jokes).
- **Receipts Over Rants:** Let verified receipts, steel-manned opposing motives, and *Known vs. Claimed vs. Unknown* clarity build trust. 2-Source rule applies to history and fiscal figures too.
- **Hard Red Lines:** Zero `[CLIP:]`, zero real-world leader clips, zero lower-third source credit bars, zero deepfake leader speech, zero copied competitor transcripts.
- **Delivery:** Present a clean spoken-only read-through (zero `[TAG:]` brackets) at `SCRIPT_GATE`, and deliver generated audio directly when audio-first narration is requested.

---

## 4. Hinglish Short Benchmarks (`Finn`, `hi-IN`, ~100 words, ~50–56s @ 108–120 WPM)

### Benchmark A — Style 1 (Breathless Domino Flow)
> *"Turkey ki parliament mein Erdogan ke apne desh ke MPs unse bheekh maang rahe hain ki India se panga band karo, kyunki unhein pata chal chuka hai ki Pakistan ke chakkar mein Turkey apni sabse badi kamai gawa raha hai. Darasal Turkey ka 42 percent export sirf Europe jaata hai, jahan saalon se unka maal bina tax bikta tha jabki saste Indian products par Europe bhaari duty thok deta tha. Par India-EU trade deal ne woh duty khatam kar di, jiska matlab hai ab European buyers mehnga Turkish maal chhod kar seedha India aa rahe hain — aur Erdogan ki Pakistan politics unki apni factories band karwa rahi hai."*

### Benchmark B — Style 5 (Crime-Scene Rewind — Consequence First)
> *"European companies chupchaap apne buying offices Turkey se utha kar India shift kar rahi hain. Yeh koi random move nahi hai — yahi woh darr hai jisne Turkish parliament mein hungama macha diya. Wahan ke MPs Erdogan ko warn kar rahe hain ki Pakistan ke saath khade ho kar India se rishte mat bigado. Peeche ki wajah seedhi hai: Turkey ka 42 percent export Europe jaata hai. Ab tak Europe Indian goods par tariff laga kar Turkey ko bachata raha, par India-EU trade deal ne woh protection hata diya. Ab jab Indian factories bina duty Europe mein utri hain, toh Turkey ke paas mukable ka koi rasta nahi bacha."*
