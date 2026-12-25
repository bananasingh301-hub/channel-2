---
name: geo-script-writer
description: Writes sharp, credible, conversational geopolitics scripts (English or Hindi/Hinglish in Finn voice; 5-12 min 16:9 or 45-58s 9:16) with exact dates/numbers, inline [ARTICLE:], [MAP:], [CAST:], [STYLE:] cues (NO leader clips, NO lower-third credits, ZERO deepfake speech), verified sources.md, and TTS-scrubbed script_tts.txt.
---
# Geo Script Writer (Channel 2)

Defer rules to `GEMINI.md` and conversational style to `voice_style.md`.

## Output Files
- `projects/<slug>/script.txt` — Fact-accurate master script with inline visual tags:
  - `[STYLE: dslr]` (default Pure Photorealistic DSLR — zero 2D cartoon cutouts on DSLR plates). Legacy `[STYLE: ink]` / `[STYLE: style3]` remain backward-compatible only when explicitly requested (if used, reset `[STYLE: ink]` before any legacy `[VOICE:]`/`[CAST:]` cue).
  - `[MAP: bbox=... | highlight=IND:#F59E0B,USA:#3B82F6 | pin=New Delhi]` *(use maps strictly for routes or locations/geography — never filler)*
  - `[ARTICLE: Source | Date | Headline | Highlight phrase]` *(keep total combined Playwright article screen time `<= 20.0s` across the whole video)*
  - `[HOST]` — Main conversational narrator (carries all facts & analysis).
  - `[VOICE: <archetype_role> — <tone>]` — Optional short cameo reaction/thought line (`~1 every 45–60s`, `8–10` per 10-min video, `1–2` per Short; 2–12 words, generic role/skeptic ONLY — never real living leaders; `[HOST]` immediately continues the `BUT / THEREFORE` chain; skip goofy cameos on Gear 4 tragedies).
- `projects/<slug>/script_tts.txt` — Produced by `python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt`.
- `projects/<slug>/sources.md` — Minimum 2 independent credible source URLs (or 1 primary official government/UN doc) for the video description.
- `projects/<slug>/pinned_comment.txt` — 1 sharp, neutral analytical question for viewers.

## Writing Rules
- **Match `voice_style.md` & its Golden Reference Script (Section 8) + Hindi/Hinglish Lock (Section 9):** *"The Calm Archivist with a Dry Smirk"* — India-first analytical lens (fair, factual, never toxic), Level-3 deadpan sarcasm aimed up at hypocrisy/boasts/U-turns, dry physical/editorial DSLR visual gags & diegetic cards (use `[VISUAL GAG: ...]` tags).
- **3-Pass Backward Workflow:** (1) *Architect* final Macro-Payoff + mini-payoffs + loop map first → (2) *Writer* continuous `BUT / THEREFORE` flow (zero `"and then"` or `"pehla/dusra/teesra"` lists) → (3) *Retention* pass adding delayed-payoff bookmarks, breadcrumbs every 60–90s, **10-second re-hooks** after mini-payoffs, opening-to-closing callback, and audio-drop pauses.
- **Anti-Fact-Dump Rule ("Voice Tells Story, Screen Shows Spreadsheet"):** **Max 1 number (or date) per spoken sentence.** Keep exact calendar dates, city lists, and multi-stat breakdowns on `[ARTICLE:]` / stat cards — never cram them into one spoken breath. Use everyday words, not wire-ticker phrasing. Every line must pass the **One-Listen Test**.
- **Open-Loop Integrity:** **NEVER** ask a question and ignore it sideways, and avoid answering the main hook question immediately in the next sentence — bookmark it clearly and pay it off after building the proof.
- **Clean Read-Through for User:** At `SCRIPT_GATE`, always provide a clean spoken-only version (zero brackets/tags) so the user can read it straight through alongside tagged `script.txt` (or deliver audio directly when audio-first narration is requested).
- **Depth Toolkit (flexible, NOT forced — use whenever it genuinely fits):** same-place precedent, cross-region parallel, named geopolitical/economic frameworks (*Triffin Dilemma*, *Cobra Effect*, *Thucydides Trap*, etc.), *Known vs. Claimed vs. Unknown* check, India wallet impact, *"Who Quietly Wins?"*, and viral myth check.
- **Closing Style:** Combined **Paradox Statement + Direct Debate Question** (or abrupt chilling twist close on Hindi/Hinglish Shorts).
- **2-Source rule covers history too:** Verify past dates, quotes, and numbers just like today's news.
- Start directly in the story — no greetings, no early promos, no `"Imagine..."` clichés.
- Pair big numbers and acronyms with plain everyday meaning.
- Steel-man the opposing side and disclose pending caveats. No stereotyping, gloating, conspiracy leaps, or partisan adjective stacking.
- Use `[VISUAL GAG: ...]` cues for concrete physical DSLR visual metaphors on default `style="dslr"` episodes. *(Legacy `[CAST: narrator:explaining]` / `[CAST: <id>:pointing]` cues apply only to explicitly `style="ink"` episodes.)*
- **Voiceover + Optional Cameos — HARD BAN:** **NO `[CLIP:]` cues**, **NO real-world news or official leader video/audio clips**, **NO lower-third source credit bars**, **ZERO deepfake AI leader speech** (cameo `[VOICE:]` tags only for generic archetypes/skeptic, 2–12 words, skip goofy cameos on Gear 4 tragedies). *(Stylized 2D ink cutouts apply only to legacy `style="ink"` episodes — never mix them onto default `style="dslr"` plates.)*
- Keep exact dates, dollar/rupee figures, percentages, and acronyms inside `script.txt`.
- Zero sensational rumors, zero copied phrasing from competitor transcripts.

## Locked Hindi / Hinglish Voice & Retention Rules (See `voice_style.md` Section 9)
- **Locked Host Voice:** **`Finn`** (`hi-IN`, warm & soothing) in **clean single-pass TTS delivery** (~105–110 WPM: ~95–105 words for a 50–56s Short; ~550–600 words for 5 min; ~1,050–1,200 words for 10 min). Never stitch choppy multi-beat emotional chunks.
- **Language Style:** Natural urban Indian **Hinglish** (Career247 / Prashant Dhawan style) — strictly zero bookish/textbook Hindi.
- **Shorts (<1 min):** One story per Short -> 0–3s movie-trailer shock hook -> 3–8s foreshadowed hidden stake -> 1-line geopolitical "why" context behind every beat -> abrupt chilling twist close.
- **Long-Form (5–12 min):** In Medias Res cold open (never a chronological timeline) -> nested open loops every 45–60s -> strict `BUT / THEREFORE` causality (zero numbered lists) -> escalating stakes -> plant & payoff ending.

## Ported `change-` Retention Upgrades
- **Clause-Welded Domino Chain:** Weld beats with forward connectors (`because`, `so when`, `except`, `until`, `yet somehow`) — zero choppy standalone periods; continue the exact chain after any `[VOICE:]` cameo.
- **0-3s High-Suspense Contradiction Hook & Shorts Replay Loop:** Never lead with a date/year; on 9:16 Shorts, bridge the closing line straight back into Frame 0 on replay.
- **Smooth `[HOST]` Voice:** Default to `Finn` (`hi-IN`) for Hindi/Hinglish and `Orus` (warm documentary) or `Puck` / `Kore` (crisp Shorts) for English; reserve `Charon` strictly for brief authoritative/angry cameos.
