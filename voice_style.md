# Channel 2 Voice & Storytelling Rules (`voice_style.md`)

> **Single Source of Truth** for Channel 2 scripting, voice, and storytelling craft.
> **Core Identity:** Clear, grounded, everyday urban Indian **Hinglish** geopolitics storytelling — fair, factual, and easy to follow in one listen.

---

## 1. Locked Voice & Pacing (100% Hinglish — Single-Pass `Elio`)

- **Host Voice:** **`Elio`** (`hi-IN`, **natural conversational** — **not** warm & soothing) in **clean single-pass TTS ONLY** (never chop/stitch multi-beat emotional chunks; no `[VOICE:]` cameo switching; never use coarse `Charon`). Match the exact dynamic delivery of the reference recording (`poland_russian_drone_elio_narration.wav`): **natural conversational pacing that speeds up on brisk explanations, slows down with pauses on rhetorical questions/verdicts, and returns to its original baseline.**
- **Measured Reference Pacing (Not a Fixed Cap):** From `poland_russian_drone_elio_narration.wav` (`874` words = `278.12s` / `4m 38s`): **`~189 WPM` average** with natural dynamic variation **`175–205 WPM`** (`175.7–204.5 WPM` across sections). Use this only to estimate runtime — match Elio's natural flow rather than forcing a rigid WPM target:
  - **Companion Short (`55–60s`, never under `40s`):** `~170–195` spoken words (keep `<= 200` words for the Short cue-cap tier)
  - **5-Min Explainer:** **`~850–950` spoken words** (reference sample: `874` words = `4m 38s`)
  - **10-Min Explainer:** `~1,750–1,900` spoken words
  - **No Forced Padding:** Word count must **never** force padding. If the story is complete, do not add filler lines.
- **Workflow Separation (HARD RULE):** **Write the story first using ONLY the Story and Voice rules below.** Add visual tags (`[MAP:]`, `[HYPERFRAME:]`, `[ARTICLE:]`), run linting, scrub TTS, and build companion files only afterwards in Pass 2.

---

## 2. Story Rules

1. **Pre-Writing Brief (Mandatory Before Writing):**
   - Research across primary, economic, and defence sources (2-source accuracy gate; check dates; never invent facts or quotes) and note:
     - What exactly happened
     - The main question the viewer will click for
     - What earlier events led here
     - What each side says, wants, and fears
     - One angle most people miss
2. **Everyday Visual Opener:**
   - Open with an everyday situation anyone can picture.
   - `"Sochiye..."` is **one option, not compulsory**, and is allowed **only** for a comparison — never for an invented scene presented as news.
   - **Opener Rotation:** Do **not** repeat the same opener style or comparison as the last 3 videos (check `covered_topics.md`).
   - Hard-ban greetings (*"Hey guys"*, *"Namaskar dosto"*), `"Imagine..."`, flat wire-headline openers, and Wikipedia bio clutter.
3. **Question Early, Answer Near the End:**
   - Ask the main question early in the script and answer it only near the end.
4. **Domino Flow (No Listicle Numbering):**
   - Each event leads naturally to the next, like dominoes, in smooth single-flow narration (no choppy staccato breaks).
   - Do **not** use `"pehla, doosra, teesra"` listicle signposting.
5. **Ruthless Relevance & Line-Cutting:**
   - Details and expert views belong in the script **only** if they support the main question and move the story forward.
   - **Final Check:** If the story works without a line, cut it.
6. **Join Key Points → Clear Verdict:**
   - Near the end, join the key points together, then give a clear verdict of your own.
7. **Real India Link Only:**
   - Look for a genuine India link first, and bring in India **only** where it truly matters — never force one.

---

## 3. Voice, Clarity & Trust Rules

8. **Everyday Spoken Hinglish (Never News-Bulletin Hindi):**
   - Write in natural, flowing conversational Hinglish sentences.
   - Use everyday spoken Hindi, not news-bulletin Hindi: *"darr"* not *"suraksha ki chinta"*, *"aam log"* not *"naagrik"*, *"faisla"* not *"nirnay"*. Keep common English words naturally.
9. **Simple Explanations:**
   - Explain hard terms, unfamiliar places, treaties, military concepts, and big amounts simply (with plain rupee/dollar scale equivalents so any viewer gets it on one listen).
   - **Anti-Fact-Dump Rule ("Voice Tells the Story, Screen Shows the Spreadsheet"):** Max **1 number or date** per spoken sentence (`tools/lint_script.py`). Extra breakdowns go on visual cards.
10. **Separate Facts, Claims & Predictions Naturally:**
    - Never invent facts or quotes, and check all dates (2-source rule).
    - Keep facts, claims, and predictions separate, but **never announce `"confirmed fact"` or `"claim"`** — simply attribute who says or thinks what.
11. **Zero TV-Anchor or Detective Drama:**
    - No TV-anchor hype (*"Beijing se lekar Washington tak halchal macha di"*, *"duniya hil gayi"*, *"sabke hosh ud gaye"*, *"khalbhali"*).
    - No detective drama (*"suraag jodte hain"*, *"kadiyan jodte hain"*) and no lazy meta-signposting (*"asli twist yeh hai"*).
12. **Natural Humour & Red Lines:**
    - Use humour **only** if it comes naturally, at most **2–3 times**, and never about people getting hurt. No joke is better than a forced one.
    - **In stories with deaths or injuries, use zero jokes.**
- **Hard Red Lines:** Zero `[CLIP:]`, zero real-world leader clips, zero lower-third source credit bars, zero deepfake leader speech, zero copied competitor transcripts.
- **Delivery:** Present a clean spoken-only read-through (zero `[TAG:]` brackets) at `SCRIPT_GATE`, and deliver generated audio directly when audio-first narration is requested.
