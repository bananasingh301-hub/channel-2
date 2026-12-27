---
name: geo-topic-radar
description: Speed-first 80/20 Blue-Ocean geopolitics topic discovery using news_radar.py (<= 18h breaking primary wires first) + competitor_radar.py as a SATURATION GATE (auto-skipping stories already covered by Hindi competitors unless a post-upload trigger exists), 4-Point TOPIC_GATE Scorecard, and 5-Lens Multi-Source Angle Collision. Hard-bans silent fallback to evergreen memory topics.
---
# Geo Topic Radar (Channel 2 — 80/20 Blue-Ocean Speed First)

Defer technical and voice rules to `GEMINI.md` and `voice_style.md`.

## Step 1 — Run the 80/20 Wire-First + Saturation Gate Radar
1. Check `covered_topics.md` first (`YYYY-MM-DD | STATUS | Slug | engine_used | primary_angle | ocean_status | Topic`) to skip duplicates and avoid repeating the previous video's narrative engine.
2. **Primary Wire / Breaking Radar FIRST (80% — Topic Generator):**
   `python tools/news_radar.py --max-age-h 18 --out <out_dir>/news_today.json`
   - Default window is **`<= 18h`** for breaking Shorts speed (use `--max-age-h 36` only when scouting `ANGLE_GAP_ONLY` follow-ups).
   - Require `2+` independent credible publishers (`aggregator:gnews` counts as `1` group) or `1` primary official gov/UN doc.
3. **Competitor Saturation Gate (20% — Filter, NOT Topic Picker):**
   - Poll `channels_radar.json` via built-in YouTube search & video-details (**NO** YouTube Data API key, `.env`, or `yt-dlp`), save to `<out_dir>/yt_raw.json`, and run:
     `python .agents/skills/geo-topic-radar/scripts/competitor_radar.py --input <out_dir>/yt_raw.json --max-age-h 36 --mode short|long --out <out_dir>/radar_today.json`
   - Use `--mode short` when scouting Companion Shorts so `< 180s` videos do **not** get a `0.7×` penalty.
   - Any story hitting `velocity_ratio >= 1.6×`, `>= 10,000 vph`, OR `>= 50,000 views` is flagged **`is_saturated: true` (`RED_OCEAN`)**.
   - **HARD STOP ON RADAR FAILURE:** If YouTube returns `0` videos or `competitor_radar.py` exits non-zero, STOP and tell the user. Never silently fall back to evergreen memory topics.

## Step 2 — Ocean Status Classification (Mandatory Before Pitching)
- **`BLUE_OCEAN` (Green Light):** `2+` credible sources, **`<= 18h` old**, **`0` uploads** across Hindi watchlist (`@adda247-skills`, `@WorldAffairsUnacademy`, `@StudyIQEducationLtd`).
- **`ANGLE_GAP_ONLY` (Amber Light):** `<= 36h` old AND already covered by a competitor — allowed **ONLY** if a brand-new trigger occurred *after* their upload (official rebuttal, leaked clause, market/shipping fallout).
- **`RED_OCEAN` / `SATURATED` (Auto-Skip):** Already uploaded by 1+ big Hindi channel with no new post-upload trigger. **Drop it immediately.**

## Step 3 — 5-Lens Multi-Source Angle Collision
Read **3–5+ independent reports** and pick only the **1–2 strongest lenses** that fit:
1. **Contradiction / Memory**
2. **Follow the Money / Quiet Winner**
3. **India Wallet / Security Hit**
4. **Historical Mirror / Rulebook**
5. **Headline vs. Receipt**

## Step 4 — 4-Point `TOPIC_GATE` Scorecard + Live Telemetry
At `TOPIC_GATE`, display `backend`, `total_scanned`, `outlier_count`, `saturated_count`, and `news_radar` `verified_2source_clusters`. Every pitched topic MUST pass:
1. **Ocean Status:** `BLUE_OCEAN` (`<= 18h`, `0` Hindi uploads) or verified `ANGLE_GAP_ONLY` (with exact post-upload trigger timestamp).
2. **Shelf Life:** Viewers will still care in **48–72h+**.
3. **Unfair Edge:** Best-fit narrative engine + angle hook (not repeating previous `engine_used`).
4. **2-Source Proof:** Verified URLs & publish dates from `2+` independent sources.
