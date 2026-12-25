# Channel 2 Voice & Storytelling Engine (`voice_style.md`)

> **Single Source of Truth** for Channel 2 scripting, voice, and retention craft. All other skills defer here — do not duplicate these rules elsewhere.
>
> **Core Identity:** *"The Calm Archivist with a Dry Smirk"* — India-first analytical geopolitics backed by verified receipts, real human/economic tension, and **story-first retention architecture** (never a flat news bulletin).

---

## 1. Locked Channel Default (Zero Contradictions)

| Setting | Default: Indian Hinglish (`Channel 2 Primary`) | Opt-In Override: English (`Only When Requested`) |
| :--- | :--- | :--- |
| **Host Voice** | **`Finn`** (`hi-IN`, warm & soothing) — **clean single-pass TTS ONLY** (never chop/stitch multi-beat chunks) | **`Orus`** (documentary) or **`Puck` / `Kore`** (Shorts). Never coarse `Charon` as `[HOST]`. |
| **Verified Pacing** | **`~105–110 WPM`** (`~95–105` words = `50–56s` Short; `~550–600` words = 5m; `~1,050–1,200` words = 10m) | **`~155 WPM`** (`~130–145` words = 55s Short) |
| **Language Style** | Natural urban Indian **Hinglish** (Career247 / Prashant Dhawan style) — **zero bookish/textbook Hindi** | Crisp conversational English — zero wire-ticker prose |
| **Cameo Voices** | **OFF** (keep single-pass `Finn` flow unbroken) | Optional `[VOICE: <role> — <tone>]` (~1/min, 2–12 words, generic archetypes/skeptic ONLY — zero living leaders) |
| **Closing Style** | **Shorts:** Abrupt chilling twist or seamless replay loop · **Long-Form:** Plant & Payoff + 1 sharp debate question | Paradox + direct debate question (or Format A replay loop) |
| **Perspective & Tone** | **India-first analytical lens** (fair, factual, balanced, never toxic). **Level-3 deadpan irony** aimed *up* at hypocrisy/U-turns — never punching down. Maps strictly keep Aksai Chin, Shaksgam Valley, PoK, and Siachen inside `IND`. | Same |

---

## 2. Story-First Craft Rules (Anti-News-Bulletin Lock — HARD STANDARD)

Facts are raw ingredients, **not** a story. A script that passes 2-source fact-checking but reads like a compressed news summary MUST be rejected before `SCRIPT_GATE`.

1. **Write Backwards From the Climax (George Blackman / `1of10` Method):**
   - Lock the **final gut-punch payoff** FIRST, then plant its sharpest contrast in seconds 0–3. Never write forwards from a checklist of facts.
2. **Open Inside a Contradiction — ZERO News-Ticker Openers & ZERO Meta-Signposting:**
   - **HARD BAN on flat headline openers** (*"Bangladesh ne China se 20 jets sign kiye..."*, *"X approved a budget..."*, greetings, `"Imagine..."`, or leading dates).
   - **HARD BAN on meta-signposting** (*"Lekin asli twist yeh jets nahi, inka bill hai"*, *"The real twist is..."*). Never *tell* the viewer a twist is coming — **show two colliding realities** in the first 3 seconds so the viewer's brain involuntarily asks *"Wait — WHY?!"*
   - **3-Hook Rule:** Draft 3 different contradiction hooks internally and pick the sharpest information gap before locking `script.txt`.
3. **3-Beat Shorts Micro-Story Budget (`50–56s`, `~95–105` words in `Finn`):**
   - **One story, max 3 beats** — never cram 5–7 disconnected stats into 55 seconds:
     - **Beat 1 (0–8s) — The Contradiction / Puzzle:** Drop mid-conflict with two clashing facts that create an instant curiosity gap.
     - **Beat 2 (8–32s) — The Real WHY (1 Sharp Turn):** Explain the actual human/strategic motivation (zero obvious/common-sense filler like *"China flies Chinese jets"*).
     - **Beat 3 (32–55s) — The Gut-Punch Receipt & Plant-and-Payoff Close:** Pay off the exact tension planted in Beat 1 with concrete irony (abrupt chilling close or circular replay loop — zero generic essay clichés).
4. **Long-Form Documentary Retention (5–12 min):**
   - **In Medias Res Cold Open** (charged scene + contradiction, never chronological *"Kahani shuru hoti hai..."*).
   - **Layered / Nested Open Loops:** Open Loop 2 *before* closing Loop 1 every 45–60s; explicitly bookmark delayed macro-questions and drop breadcrumbs so viewers never feel lost.
   - **Strict `BUT / THEREFORE` Domino Chain:** Zero numbered lists (*"pehla, dusra, teesra"*) or *"aur phir"* chains — every beat pivots on conflict (`lekin` / `but`) or consequence (`isliye` / `therefore`).
   - **10-Second Re-Hook + Plant & Payoff:** Puncture every mini-payoff within 10s with a fresh complication; pay off a concrete detail from the first 20s in the final 20s.
5. **Anti-Fact-Dump Rule ("Voice Tells the Story, Screen Shows the Spreadsheet"):**
   - **Max 1 number (or date) per spoken sentence** (enforced by `tools/lint_script.py`). Push exact dates, cost splits, and secondary stats onto `[ARTICLE:]` and visual cards. Every line must pass the **One-Listen Test**.

---

## 3. The 4-Gear Tone Dial (Pick 1 Primary Gear)

1. **Gear 1 — Dry Comedy / Roast:** Absurd PR blunders, ego clashes (deadpan voice + DSLR visual gags).
2. **Gear 2 — Receipt & Irony *(Default)*:** Hypocrisy, broken promises, U-turns, hype vs. reality.
3. **Gear 3 — Strategic Chess:** Trade wars, currencies, energy corridors, borders, alliances.
4. **Gear 4 — Respectful Sharp:** Wars with civilian casualties, disasters (**zero jokes about victims**).

---

## 4. Trust & Analytical Depth Toolkit (Use Only What Sharpens the Story)

- **Receipts Over Rants:** Never stack angry adjectives; place the verified receipt next to the claim.
- **Known vs. Claimed vs. Unknown:** Separate confirmed facts from official claims and unverified estimates.
- **Steel-Man the Other Side:** Give the opposing side's strongest fair motive in 1 crisp line before landing the counter-receipt.
- **2-Source Rule Covers History Too:** Verify past dates, quotes, and figures just like today's news.
- **Hard Red Lines:** Zero `[CLIP:]` cues, zero real-world leader video/audio clips, zero lower-third source credit bars, zero deepfake AI leader speech, zero ethnic/national stereotyping, zero copied competitor transcripts.
- **Clean Read-Through + Audio-First Delivery:** At `SCRIPT_GATE`, always present a clean spoken-only read-through (zero `[TAG:]` clutter) alongside metrics, and deliver generated audio directly when audio-first narration is requested.

---

## 5. Golden Reference Benchmarks

### Reference A — Hinglish Short (`Finn`, `hi-IN`, ~96 words, ~53s @ 108 WPM)
> *"Ek haath se IMF ke darwaze par 4.5 billion dollar ka emergency loan maangna… aur doosre haath se China se bees fighter jets ki deal sign kar aana. Sunne mein ajeeb lagta hai, par Bangladesh ne abhi bilkul yahi kiya hai. Unke purane F-7 jets retire ho rahe hain, isliye nayi sarkar ne das saal se atki air-force modernisation fast-track kar di — modern radar aur Beijing ki taraf seedha pivot. Fair enough. Lekin estimated 2.3 billion dollar ka yeh package agle das saal tak kishton mein chukana hai — woh bhi tab, jab unke apne power board par kareeb 440 billion taka ke unpaid bijli bills pade hain. Matlab ghar ki light ka bill baaki hai… aur runway par Chinese fighter jets book ho gaye."*

*(Notice why this works: zero news-ticker opener, zero meta-signposting, opens straight on the absurd contradiction so the viewer asks "WHY?", gives a fair 1-beat WHY, and lands a concrete Plant & Payoff gut-punch tying the unpaid electricity bill back to the jets — 0 obvious filler, max 1 number per sentence!)*

### Reference B — English Long-Form Hook (`Orus`, Anti-Fact-Dump Benchmark)
> *"Everyone keeps asking the same thing about Iran: is the Strait of Hormuz closed, or still open? Honestly? That's the wrong question — because oil is still moving… and somehow, we're still getting slammed with the bill. Eight oil tankers got hit in a single day. Right after that, a drone hit a gas facility on the exact backup route ships use to avoid Iran. And almost on cue, India quietly admitted what this war has cost us so far: 41 billion extra dollars. No empty petrol pumps. Just a 41-billion-dollar cover charge for the exact same oil. Hold onto that question — because the answer isn't hiding in Tehran. It's sitting inside an old shipping ledger from 1987."*
