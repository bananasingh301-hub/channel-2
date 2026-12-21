---
name: geo-topic-radar
description: Hybrid 70/30 geopolitics topic discovery using competitor_radar.py (velocity outlier tracking >= 1.6x, never blindly copying every upload), news_radar.py (Tier-1 breaking shocks + 2-source verification), 4-Point TOPIC_GATE Scorecard, and 5-Lens Multi-Source Angle Collision. Never copies competitor transcripts.
---
# Geo Topic Radar (Channel 2)

Defer rules to `E:\channel 2\GEMINI.md` and `E:\channel 2\voice_style.md`.

## Step 1 — Run the Hybrid 70/30 Radar
1. Check `covered_topics.md` first to skip already-covered stories.
2. Run **Competitor Velocity Outlier Radar (70%)**:
   `python .agents/skills/geo-topic-radar/scripts/competitor_radar.py --out <out_dir>/radar_today.json`
   - Focus ONLY on **proven outliers (`velocity_ratio >= 1.6×`)** or stories spiking across **2+ channels**. Never blindly copy normal `1.0×` daily uploads.
3. Run **Tier-1 Breaking News Radar (30%)**:
   `python tools/news_radar.py --out <out_dir>/news_today.json`
   - Reserve for undeniable global shocks (war outbreak, strikes, major tariffs/sanctions, coups, major India trade/defense deals, disasters with geopolitical fallout).
4. Optional signal brief (topic, entities, hook question & cited reports ONLY — **NEVER** copy or paraphrase competitor scripts):
   `python .agents/skills/geo-topic-radar/scripts/competitor_radar.py --brief-transcript "<URL>" --out <out_dir>/signal_notes.txt`

## Step 2 — 5-Lens Multi-Source Angle Collision (NO Generic Summaries!)
Never pitch a bare headline summary from one article. Read **3–5+ independent reports** across different regions/viewpoints plus targeted history search, then test each candidate through these **5 lenses** to surface **genuinely sharp angles** (pick the 1–2 strongest lenses that naturally fit — do not force weak ones):
1. **Contradiction / Memory:** What did they say, promise, or do last time vs. today?
2. **Follow the Money / Quiet Winner:** While headlines stare at A vs. B, who quietly profits or gains leverage?
3. **India Wallet / Security Hit:** Which concrete rupee, oil barrel, tariff %, export sector, trade route, or border equation actually moves?
4. **Historical Mirror / Rulebook:** When did this exact playbook happen before (same place or elsewhere), and which real geopolitical/economic framework explains it (*Triffin Dilemma*, *Cobra Effect*, *Thucydides Trap*, *Deterrence*, etc.)?
5. **Headline vs. Receipt:** What loud viral claim or narrative does the primary document/data contradict or quietly bury?

## Step 3 — 4-Point `TOPIC_GATE` Scorecard
Every topic pitched at `TOPIC_GATE` MUST pass and display:
1. **Proven Demand:** `velocity_ratio >= 1.6×`, 2+ channels, **or** undeniable Tier-1 global shock.
2. **Shelf Life:** Will viewers still care in **48–72 hours+** (not stale 1-day gossip)?
3. **Unfair Edge:** Exact winning lens(es) + angle hook that fast talking-head videos skip.
4. **2-Source Proof:** Verified by **2+ independent credible sources** (or 1 primary official gov/UN doc) — include exact URLs & publish dates.
