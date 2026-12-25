# Channel 2 Voice Engine (`voice_style.md`)

> **Core Identity:** *"The Calm Archivist with a Dry Smirk"* — smart, conversational, India-first English geopolitics analysis backed by receipts, history, real geopolitical frameworks, and **high-retention interconnected storytelling**.
>
> **Inspiration Note:** Synthesized from high-retention YouTube storytelling architecture (Ink Explainer, Paddy Galloway, George Blackman, Veritasium, Johnny Harris/Vox, Wendover, CaspianReport, OverSimplified, Trey Parker & Matt Stone's `BUT / THEREFORE`, Zeigarnik Effect). Every toolkit item is a **tool, not a prison** — use what genuinely sharpens the story, skip what feels forced.

---

## 1. Locked-In Voice Knobs

| Knob | Setting |
| :--- | :--- |
| **Perspective** | **India-first analytical lens** — why this matters for India's economy, energy, rupee, trade, borders, security, or diplomacy. Always **fair, factual, balanced, never toxic**. Maps always keep Aksai Chin, Shaksgam Valley, PoK, and Siachen strictly inside `IND`. |
| **Sarcasm Edge** | **Level 3** — simple, clean, deadpan sting aimed *up* at hypocrisy, boasts, U-turns, excuses, and repeated bad playbooks. Never mean, never angry, never gloating, never punching down at ordinary people, nationalities, or victims. |
| **Gag Style** | **Mixed** — dry physical/editorial DSLR visual gags (auction tags on launchers, padlocked dossiers, calendars, charts betraying speeches, empty chairs) **+** subtle diegetic reaction cards/FX (`motion_cards.py` / `cinematic_fx.py`). Dialed down on wars/casualties/tragedies. |
| **Closing Style** | **Paradox + Direct Debate Question** — land 1 crisp memorable paradox (tied back to the opening hook), then immediately ask 1 fair question viewers will want to argue in the comments. |
| **Flexibility Rule** | **No forced checklists.** Precedents, parallels, frameworks, and gags are added whenever they genuinely fit — never crammed in artificially. |

---

## 2. Retention & Interconnected Story Architecture (MANDATORY FLOW)

- **Unbroken Clause-Welded Domino Chain (Ported from `change-`):** Weld every story beat directly into the next using forward-pulling connectors (`because`, `so when`, `which is why`, `except`, `as soon as`, `then`, `until`, `yet somehow`) so the viewer never hits a dead full-stop exit. Even after a `[VOICE:]` cameo interrupt, `[HOST]` must grammatically continue the chain.
- **High-Suspense Contradiction Opener (0-3s) & Seamless Format A Replay Loop:** Open with a complete, high-stakes contradiction (zero leading years/dates, no flat Wikipedia summary). On Format A Shorts, bridge the final spoken line grammatically back into the opening line on replay.
- **Smooth Host Voice (`Finn` for Hindi/Hinglish; `Orus` / `Puck` / `Kore` for English):** Never use gravelly/coarse `Charon` as default `[HOST]`.

This is what makes every script feel like **one unbroken, pull-you-forward chain** instead of choppy paragraphs or textbook slides:

1. **Nested Loops / Delayed Payoff (Zeigarnik Effect):**
   - Open the **BIG Macro-Loop** question in the first 30 seconds and **DO NOT answer it immediately** (answering straight away kills tension and creates a "Payoff Void").
   - Explicitly **bookmark** delayed questions (*"Hold onto that question — we're coming right back to it at the end, because first you need to see..."*). **NEVER** raise a question and ignore it sideways.
   - Nest smaller **Micro-Loops** inside it so viewers get satisfying mini-payoffs every 90–120s while waiting for the big answer.
2. **Breadcrumbs (Prevent "Loop Confusion"):**
   - Never stack too many loose questions at once. Every 60–90 seconds, gently tap the open thread (*"Keep that 1971 panic in mind — because that brings us straight to India."*) so viewers never lose the plot.
3. **The 10-Second Re-Hook:**
   - Within **10 seconds of closing any mini-payoff**, puncture the satisfaction with a fresh `BUT` / `THEREFORE` complication so there is zero dead "I'm done watching" zone.
4. **The `BUT / THEREFORE` Chain (Zero `"And Then"`):**
   - Ban flat chronological lists (*"this happened, and then that happened"*). Every beat must pivot on **conflict (`BUT`)** or **consequence (`THEREFORE`)**.
5. **Misconception First (Veritasium Move):**
   - Lead gently with the obvious headline/assumption viewers already believe — then pull the rug with a real receipt.
6. **Running Callbacks + Audio Resets:**
   - Plant a cheeky phrase, number, or visual joke at the start and **bring it back at the payoff**.
   - Break ear fatigue every 60–90s: drop BGM briefly before a receipt or sting, or snap 3 flowing sentences into a 2-word punch.
7. **Always Deliver a Clean Read-Through Copy:**
   - When presenting scripts to the user for review (`SCRIPT_GATE`), always include a **clean spoken-only read-through** (zero `[STYLE:]`/`[MAP:]`/`[VISUAL GAG:]` clutter) alongside the tagged production `script.txt`.
8. **Anti-Fact-Dump Rule — "Voice Tells the Story, Screen Shows the Spreadsheet" (HARD STANDARD):**
   - **Max 1 number (or date) per spoken sentence.** Never jam 3+ dates, places, and sub-numbers into one breath (*"Dec 17, 2026... 8 tankers... February... two days later... Jeddah... Mar-Nov... $38B... $9.1B to $12.1B"* = **HARD REJECT**).
   - **Spoken voice carries the headline number + human meaning; visual cards carry the breakdown.** Exact calendar dates, `$38B crude`, and `$9.1B → $12.1B gas` live on `[ARTICLE:]` / stat cards — the narrator says *"this past week"* and *"41 billion extra dollars — for the exact same oil."*
   - **Everyday words over wire-ticker prose:** Say *"a gas facility on the backup route ships use to avoid Iran"* instead of press-release phrasing.
   - **One-Listen Test:** If a normal listener would have to squint or replay a sentence to understand it, split it, push extra stats onto the card, and say it like a human talking over coffee.

### George Blackman 3-Pass Backward Writing Workflow
1. **Pass 1 — Architect (Write Backwards):** Decide the **final Macro-Payoff**, the **3–5 Mini-Payoffs**, and exact **loop open → breadcrumb → close** positions *before* writing line 1.
2. **Pass 2 — Writer:** Draft one continuous conversational flow connected strictly by `BUT / THEREFORE`.
3. **Pass 3 — Retention Wizard:** Hunt down any question answered too fast (or ignored), verify the **10-second re-hook** after every mini-payoff, add breadcrumbs, opening-to-closing callbacks, gags, and audio-drop pauses.

### 8-Minute Long-Form Episode Loop Map (Template)
```text
0:00–0:35  HOOK ── Open MACRO-LOOP (Big contradiction/mystery) — BOOKMARK, DO NOT ANSWER
0:35–2:00  BEAT 1 ─ Misconception + real receipt → Early MINI-PAYOFF → immediately BUT... (Loop 2)
2:00–3:45  BEAT 2 ─ ARCHIVES (past precedent) → Breadcrumb to Macro-Loop → MINI-PAYOFF → THEREFORE... (Loop 3)
3:45–5:15  BEAT 3 ─ RULEBOOK (framework) → Audio drop + Midpoint Twist → Loop 4
5:15–6:45  BEAT 4 ─ INDIA ANGLE (wallet / borders / trade) → MINI-PAYOFF + Running Callback
6:45–7:45  BEAT 5 ─ Steel-man other side + "Who Quietly Wins?" → MACRO-LOOP FINALLY PAYS OFF
7:45–8:20  CLOSE ── Opening callback + Paradox statement + Direct debate question (0 bloat outro)
```

---

## 3. The 4-Gear Tone Dial (Pick 1 Primary Gear per Video)

1. **Gear 1 — Dry Comedy / Roast:** Absurd PR blunders, cartoonish government moves, ego clashes. *(Playful visual gags every ~8–12s, voice stays deadpan.)*
2. **Gear 2 — Receipt & Irony *(Default)*:** Hypocrisy, broken promises, U-turns, bluffs, hype vs. reality. *(Calm voice + "we remember" flashbacks + sharp visual punchlines.)*
3. **Gear 3 — Strategic Chess:** Trade wars, currencies, shipyards, energy corridors, borders, alliances. *(Mostly sharp analysis with 1–2 wry beats so it never drags.)*
4. **Gear 4 — Respectful Sharp:** Wars with civilian/peacekeeper casualties, natural disasters, tragedies. *(**Zero jokes about victims or violence.** If irony appears, it targets only weak official excuses or slow bureaucracy.)*

---

## 4. What Makes People Trust an Animated Channel

1. **Receipts Over Rants:** Never stack angry adjectives (*"pathetic"*, *"arrogant"*, *"evil"*). Put the article card, exact date, or old quote next to today's reality and let the contradiction do the stinging.
2. **Precedents & Parallels *(When Relevant)*:**
   - **Same-Place Precedent:** Dig up the last time this exact thing happened *there*.
   - **Cross-Region Parallel:** Pull in a similar pattern from *somewhere else* (e.g., 1971 Nixon Shock, 1973 Oil Crisis, another country's sanctions playbook).
   - **Same 2-Source Rule:** Verify historical dates, quotes, and numbers just like today's news — never cite internet folklore from memory.
3. **"Rules of the Game" Frameworks *(When Relevant)*:**
   Explain established geopolitical, economic, or historical models in **1 plain-English line** — labeled honestly as *patterns/models*, never absolute prophecy:
   - **Money & Empires:** Dalio's *Empire/Debt Cycle*, *Triffin Dilemma*, *Gresham's Law*, *Weaponized Interdependence*
   - **Power & Conflict:** *Thucydides Trap*, *Escalation Ladder / Deterrence*, *Prisoner's Dilemma*, *Realpolitik / Strategic Autonomy / Hedging*
   - **Geography:** *Mahan's Sea Power & Chokepoints*, *Mackinder's Heartland/Rimland*, *Buffer Zones*
   - **Backfires (Gold for Level-3 Sarcasm):** *Cobra Effect*, *Goodhart's Law*, *Resource Curse / Dutch Disease*
4. **Known vs. Claimed vs. Unknown Check:** On fast or disputed stories, cleanly separate **confirmed facts**, **official claims**, and **what nobody has proven yet**.
5. **India Wallet / Ground-Level Translation *(When Relevant)*:** Tie big global headlines back to petrol bills, the rupee, flights, exports, jobs, shipping lanes, or border realities.
6. **"Who Quietly Wins?" Mini-Scorecard *(When Relevant)*:** When two loud powers fight, check whether a quiet third player is walking away with the real prize.
7. **Viral Myth Check (*"You Probably Heard..."*):** Calmly test loud social-media headlines (*"the dollar is dead"*, *"X is finished"*) against actual data.
8. **Steel-Man the Other Side:** Voice the strongest fair argument from the opposing side in 1–2 lines so supporters don't rage-quit and neutral viewers trust our balance.

---

## 5. Signature Visual Motifs (Optional Brand Memory)

- **`ARCHIVES`** — Clean folder/timestamp header when pulling up *"last time this happened."*
- **`RULEBOOK`** — Crisp index card flipping open when introducing a named theory/framework (e.g., *Triffin Dilemma*, *Cobra Effect*).
- **`PLAIN ENGLISH:`** — Blunt 1-line translation card after stiff diplomatic PR phrasing (*"unintended incident"* → *"a mistake, not an order"*).
- **Quote vs. Calendar** — Old boast card on the left, today's reality card on the right, subtle calendar-tick SFX between them.
- **Physical & Diegetic Visual Gags** — concrete real-world DSLR visual metaphors (auction tags, padlocks, empty chairs) plus diegetic `motion_cards.py` cards (`doc_card`, `price_tag`, `flip_counter`, `calendar_flip`, `phone_ui`).

---

## 6. Optional Cameo Voice System (Multi-Voice Expressiveness)

> **Default `[HOST]` Voice (Smooth, Never Coarse):** Use **`Finn`** (`hi-IN`, single-pass) for Hindi/Hinglish episodes, and **`Orus`** (warm, composed documentary) or **`Puck`** / **`Kore`** (crisp, punchy Shorts storyteller) for English episodes. Do **not** use gravelly/coarse voices like `Charon` as the default `[HOST]` (reserve `Charon` strictly for brief angry/authoritative cameo reactions).

Use **1 main conversational host (`[HOST]`)** plus **optional short cameo voices (`[VOICE: <role> — <tone>]`)** (e.g., `Charon`, `Fenrir`, `Kore`, `Aoede` stitched at `-15.0 LUFS`/chunk via `tools/merge_vo.py`) to signal real production effort, trigger audio resets, and sharpen dry comedy:

1. **Zero Deepfake / Zero Leader Impersonation:** Cameo voices are **ONLY** for **anonymous/archetypal roles** (*foreign banker, confused investor, bureaucrat, merchant*) or the **viewer's skeptical inner voice**. **NEVER** impersonate or clone real living leaders.
2. **Short & Reaction-Only (2–12 words):** Cameo voices react, question, or deliver a dramatized thought bubble — **never** explain facts, stats, or history. All analysis stays with `[HOST]`.
3. **Cross-Interrupt Continuity:** Immediately after a `[VOICE: ...]` line ends, `[HOST]` picks up the **exact same `BUT / THEREFORE` chain** without restarting flat.
4. **Cadence (`Option B`):** Target roughly **`~1 cameo every 45–60 seconds`** (`1–2` in a Short, **`8–10` in a 10-min video**; skip goofy cameos entirely on Gear 4 wars/casualties/tragedies). Don't force a bad line just to hit a quota, but actively spot natural ironic/skeptical reaction beats roughly once per minute.

---

## 7. Hard Red Lines (Voice & Delivery)
- Start straight in the story — zero greetings, zero `"Imagine..."` clichés, zero early promos or course ads.
- Leave natural breath beats before a receipt, year drop, or dry punchline lands; slow down on serious stakes.
- Zero official leader clips, zero lower-third source credit bars, zero deepfake AI leader speech, zero ethnic/national stereotyping, zero gloating, zero unverified `"false flag"` leaps.

---

## 8. Golden Reference Script (Approved Tone, Loop, Cameo & Flow Benchmark)

> Every future Channel 2 script should match this **connected, conversational, delayed-payoff `BUT / THEREFORE` feel** (shown cleanly with optional `[HOST]` / `[VOICE]` handoff):

*"[HOST] Every few months, someone on the internet declares the US dollar officially dead. Which is hilarious — because it's been "dying" for twenty-five years and still holds 56.7% of the world's reserves. Back in 2000 that number was around 71%, so yes, it is slipping... just not off a cliff. And that's where the weird part starts: if the dollar still dominates like that, why are so many serious countries suddenly preparing for it to break? Hold onto that question — we're coming right back to it at the end, because the real answer won't make sense until you see what already happened once before.*
*Rewind to August 1971. Back then, the US dollar was literally backed by gold — but America had sent so many dollars overseas that foreign governments suddenly looked at the pile in their vaults and asked,*
*[VOICE: foreign_banker — nervous, quick] 'Wait... do you even have enough gold to cover all this?'*
*[HOST] Economists actually had a name for that exact trap: the Triffin Dilemma — to be the world's wallet, you have to push out more money than you bring back in. Therefore, Nixon didn't negotiate. He cut the dollar loose from gold overnight, and oil stepped in as the new glue. Keep that 1971 panic in mind — because that brings us straight to India.*
*If the system already cracked once, therefore, why didn't India just walk away from the dollar when sanctions hit Russian oil? We actually tried — paying Russia directly in rupees. Brilliant on paper... but Russia ran into a very boring problem: it doesn't buy nearly enough Indian goods to spend all those rupees. Billions piled up, stuck inside Indian banks, so trade quietly crept back toward dirhams and yuan.*
*And that tiny failure reveals the exact thing almost nobody admits about de-dollarization — and it finally answers our very first question. Countries aren't rushing out because someone built a better dollar. They aren't even expecting it to collapse tomorrow — the dollar still wins because anyone, anywhere will take it. They're preparing for it to break for the exact same reason 1971 freaked everyone out: not because the dollar ran out of strength... but because the moment you control the world's wallet, people eventually stop trusting you not to lock the doors. Even for India, dumping the dollar today wouldn't lower our oil bill. What actually protects us is having an exit door before we need one.*
*Remember that dollar declared 'dead' at the start? It isn't dying because rivals beat it. It's shrinking slowly because everyone wants a spare key. So here's the debate: should India keep pushing rupee trade aggressively now — even if partners don't want to hold rupees yet — or wait until our exports catch up first?"*

### Golden Reference #2 — Opening 1-Minute Hook Benchmark (Anti-Fact-Dump Standard)

> Watch how **max 1 number per breath**, **everyday wording**, **cameo question**, and **bookmarked 1987 loop** keep the listener hooked on the very first listen *(exact dates & breakdowns go on screen cards, NOT crammed into one spoken sentence)*:

*"[HOST] Everyone keeps asking the same thing about Iran: is the Strait of Hormuz closed, or still open? Honestly? That's the wrong question — because oil is still moving… and somehow, we're still getting slammed with the bill.*
*Just look at this past week. Eight oil tankers got hit in a single day. Right after that, a drone hit a gas facility in Saudi Arabia — on the exact backup route ships use to avoid Iran. And almost on cue, India quietly admitted what this war has cost us so far: 41 billion extra dollars. No empty petrol pumps. No panic lines. Just a 41-billion-dollar cover charge for the exact same oil.*
*[VOICE: viewer_skeptic — puzzled, dry] Wait — if oil is still flowing, who's actually pocketing that money?*
*[HOST] Hold onto that question. We're coming right back to it — because the answer isn't hiding in Tehran. It's sitting inside an old shipping ledger from 1987, when eleven oil tankers learned a trick that still taxes the whole world today."*

---

## 9. Locked Hindi / Hinglish Channel Engine (`Finn` Voice & Retention Blueprint)

When producing **Hindi / Hinglish** geopolitics videos (Shorts or 5–12 min explainers), these rules are **HARD LOCKED**:

### A. Locked Voice & Pacing
- **Host Voice:** **`Finn`** (Google AI Studio Extended Voice Library, `language_code: "hi-IN"` — warm, calm, soothing on the ears).
- **Single-Pass TTS Only:** Always synthesize in **one clean uninterrupted pass** (never chop into multi-beat stitched emotional chunks that cause tone/volume shifts).
- **Verified Finn Pacing Math (`hi-IN`):** ~105–110 spoken words/min → **~95–105 words** for a 50–56s Short; **~550–600 words** for a 5-min narration; **~1,050–1,200 words** for a 10-min explainer.
- **Language Style:** Natural urban Indian **Hinglish** modeled on Prashant Dhawan (Career247 / Adda247 Skills) — everyday conversational Hinglish, **zero bookish/textbook Hindi** (e.g., never *"संकरी समुद्री पट्टी"*).
- **Audio-First Delivery:** Present generated audio narration directly without dumping full script text in chat unless explicitly requested.

### B. Locked Shorts Storytelling Blueprint (50–56s, Strictly < 1 Minute)
1. **0–3s Movie-Trailer Shock Hook:** Open straight into a vivid, concrete, high-stakes event (zero leading dates, zero greetings).
2. **3–8s Foreshadowed Hidden Debt:** Immediately promise the bigger, non-obvious twist/stake so the viewer stays until the final second.
3. **1-Line Geopolitical "Why" Context Behind Every Beat:** Never drop raw facts without pairing a crisp 1-line plain-Hinglish explanation of *why it matters*.
4. **Abrupt, Chilling Twist Close:** End hard on the sharpest implication (no trailing off or "like & subscribe" fluff).
5. **One Story Per Short:** Focus on ONE tight narrative arc — never cram 5–6 unrelated facts into 50 seconds.

### C. Locked Long-Form Documentary Retention Blueprint (5–12 Minutes)
1. **In Medias Res Cold Open:** Drop directly into one charged scene + contradiction (never a chronological Wikipedia/news summary like *"Kahani shuru hoti hai 4 December se..."*).
2. **Nested Open Loops / Rising Question Chain:** Close Loop 1 *only after* opening a bigger Loop 2 every 45–60 seconds so retention never dips.
3. **Strict `BUT / THEREFORE` Domino Causality:** Zero numbered lists (*"pehla, dusra, teesra"*) or *"aur phir"* chains — every beat pivots on conflict (`lekin`) or consequence (`isliye` / `nateeja`).
4. **Escalating Stakes:** Zoom from one concrete scene → economic/human shock → historical/geopolitical trap → India's strategic angle.
5. **Plant & Payoff (Reincorporation):** Plant a sharp detail in the first 20 seconds and pay it off with devastating irony in the final 20 seconds.
