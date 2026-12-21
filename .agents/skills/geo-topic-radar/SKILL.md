---
name: geo-topic-radar
description: Hybrid 70/30 geopolitics topic discovery using competitor_radar.py (YouTube Data API v3 via YOUTUBE_API_KEY_shivansh in .env; velocity outlier tracking >= 1.6x), news_radar.py (Tier-1 breaking shocks + 2-source verification), 4-Point TOPIC_GATE Scorecard, and 5-Lens Multi-Source Angle Collision. Hard-bans silent fallback to evergreen memory topics.
---
# Geo Topic Radar (Channel 2)

Defer rules to `GEMINI.md` and `voice_style.md`.

## Step 1 — Run the Hybrid 70/30 Radar (YouTube Data API v3 Primary)
1. Check `covered_topics.md` first to skip already-covered stories.
2. Run **Competitor Velocity Outlier Radar (70%)** — uses **YouTube Data API v3** (`YOUTUBE_API_KEY_shivansh` in local `.env`) automatically instead of slow `yt-dlp` scraping:
   `python .agents/skills/geo-topic-radar/scripts/competitor_radar.py --out <out_dir>/radar_today.json`
   - Focus ONLY on **proven outliers (`velocity_ratio >= 1.6×`)** or stories spiking across **2+ channels**. Never blindly copy normal `1.0×` daily uploads.
   - **HARD STOP ON RADAR FAILURE:** If `competitor_radar.py` exits non-zero or `total_scanned == 0`, STOP and tell the user (`YOUTUBE_API_KEY_shivansh` missing/invalid in `.env` or network issue). **NEVER** silently fall back to famous evergreen topics from memory (like NavIC/Kargil or Malacca) unless the user explicitly asks for an evergreen topic.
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

## Step 3 — 4-Point `TOPIC_GATE` Scorecard + Mandatory Live Telemetry
At `TOPIC_GATE`, **ALWAYS** display the top-line live scan proof (`backend`, `total_scanned`, `outlier_count`, and `news_radar` `verified_2source_clusters`), and every pitched topic MUST pass and display:
1. **Proven Demand:** `velocity_ratio >= 1.6×` (with live `published_utc` date & channel handle), 2+ channels, **or** undeniable Tier-1 global shock.
2. **Shelf Life:** Will viewers still care in **48–72 hours+** (not stale 1-day gossip)?
3. **Unfair Edge:** Exact winning lens(es) + angle hook that fast talking-head videos skip.
4. **2-Source Proof:** Verified by **2+ independent credible sources** (or 1 primary official gov/UN doc) — include exact URLs & publish dates.
