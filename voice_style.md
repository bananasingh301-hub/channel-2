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
2. **Natural, Fact-Grounded Hook (NEVER Invent a Fake Contradiction):**
   - Pick the hook type that **genuinely exists in the verified facts** — never force or fabricate a contradiction if the story doesn't have one:
     - **Mid-Action Scene / Shock:** Drop straight into a concrete high-stakes moment happening right now.
     - **Curiosity Gap / Hidden Trigger:** Open on an unexpected move or hidden detail that makes the viewer ask *"Wait — why?"*
     - **Real Contradiction (ONLY when genuinely present in the facts):** Put two clashing, verified realities side-by-side.
   - **HARD BAN:** Flat wire-headline openers (*"X ne Y se deal sign ki..."*), greetings, `"Imagine..."`, leading calendar dates, and lazy meta-signposting (*"Lekin asli twist yeh hai..."*, *"asli shock yeh hai..."*).
   - **3-Hook Internal Draft:** Draft 3 hook angles internally and pick the sharpest natural tension before locking `script.txt`.
3. **3-Beat Shorts Micro-Story Budget (`45–58s`, `~90–110` words):**
   - **One story, max 3 beats** — never cram 5–7 disconnected stats into a Short:
     - **Beat 1 (0–8s) — Hook & Stake:** Concrete scene, hidden trigger, or real clash that earns instant curiosity.
     - **Beat 2 (8–32s) — The Real WHY:** The actual strategic/human driver behind the move (zero obvious common-sense filler like *"China flies Chinese jets"*).
     - **Beat 3 (32–55s) — Concrete Payoff Close:** Land the sharpest verified receipt or consequence (abrupt chilling close or circular replay loop — zero generic essay clichés).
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

## 4. Hinglish Short Benchmark (`Finn`, `hi-IN`, ~96 words, ~48–53s @ 108–120 WPM)
> *"Ek haath se IMF ke darwaze par 4.5 billion dollar ka emergency loan maangna… aur doosre haath se China se bees fighter jets ki deal sign kar aana. Sunne mein ajeeb lagta hai, par Bangladesh ne abhi bilkul yahi kiya hai. Unke purane F-7 jets retire ho rahe hain, isliye nayi sarkar ne das saal se atki air-force modernisation fast-track kar di — modern radar aur Beijing ki taraf seedha pivot. Fair enough. Lekin estimated 2.3 billion dollar ka yeh package agle das saal tak kishton mein chukana hai — woh bhi tab, jab unke apne power board par kareeb 440 billion taka ke unpaid bijli bills pade hain. Matlab ghar ki light ka bill baaki hai… aur runway par Chinese fighter jets book ho gaye."*
