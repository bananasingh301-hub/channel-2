#!/usr/bin/env python3
"""
competitor_radar.py - Competitor Velocity Outlier Radar Scorer for Channel 2 (Geopolitics).

RULE: Uses live video metadata collected via the built-in YouTube search & video-details
system (NO YouTube Data API key, NO .env file, NO yt-dlp scraping).

Scores recent videos from channels_radar.json, measures real views/hour velocity against
each channel's recent median, deduplicates against covered_topics.md, clusters cross-channel
spikes, and ranks proven high-demand topics. Exits non-zero if 0 videos are scanned so
silent failures never trigger evergreen hallucinated topics.

Usage rule (ethical & monetization safety):
  Use outlier videos ONLY as topic/angle/source-brief signals.
  NEVER paraphrase or clone another creator's script. Always verify independently from
  2+ primary/credible sources and write an original English analysis from scratch.

CLI:
  python .agents/skills/geo-topic-radar/scripts/competitor_radar.py --input projects/yt_raw.json --out projects/radar_today.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_CONFIG = ROOT / "channels_radar.json"
DEFAULT_COVERED = ROOT / "covered_topics.md"

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "about", "into", "over",
    "when", "what", "how", "why", "who", "did", "was", "were", "are", "by", "in",
    "on", "to", "of", "a", "an", "is", "it", "at", "as", "or", "be", "has", "have",
    "will", "can", "his", "her", "their", "our", "prashant", "dhawan", "explained",
    "study", "iq", "ias", "adda247", "world", "affairs", "latest", "news", "video",
}


def _tokens(text: str) -> set[str]:
    return {
        w for w in re.findall(r"[a-z0-9]+", (text or "").lower())
        if len(w) >= 3 and w not in STOPWORDS
    }


def load_covered_topics(covered_path: Path = DEFAULT_COVERED) -> list[dict]:
    if not covered_path.is_file():
        return []
    out = []
    for raw in covered_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("<!--"):
            continue
        if "|" in line:
            parts = [p.strip() for p in line.strip("- `").split("|")]
            status = parts[1].upper() if len(parts) > 1 else ""
            if status in ("PRODUCED", "IN_PROGRESS"):
                out.append({"raw": line, "tokens": _tokens(line)})
    return out


def is_already_covered(title: str, covered: list[dict], min_overlap: int = 3) -> str | None:
    q = _tokens(title)
    if not q:
        return None
    for item in covered:
        overlap = len(q & item["tokens"])
        if overlap >= min_overlap or (len(q) <= 3 and overlap >= 2):
            return item["raw"]
    return None


def _parse_upload_dt(entry: dict) -> dt.datetime | None:
    pub_iso = str(entry.get("published_at") or entry.get("publishTime") or "").strip()
    if pub_iso:
        try:
            pub_dt = dt.datetime.fromisoformat(pub_iso.replace("Z", "+00:00"))
            if pub_dt.tzinfo is None:
                pub_dt = pub_dt.replace(tzinfo=dt.timezone.utc)
            return pub_dt.astimezone(dt.timezone.utc)
        except Exception:
            pass
    ts = entry.get("timestamp") or entry.get("release_timestamp")
    if ts:
        try:
            return dt.datetime.fromtimestamp(float(ts), tz=dt.timezone.utc)
        except Exception:
            pass
    ud = str(entry.get("upload_date") or "").strip()
    if re.fullmatch(r"\d{8}", ud):
        return dt.datetime.strptime(ud, "%Y%m%d").replace(tzinfo=dt.timezone.utc)
    return None


def score_channel_entries(
    channel_cfg: dict,
    entries: list[dict],
    now: dt.datetime,
    covered: list[dict],
    max_age_hours: float = 36.0,
    outlier_mult: float = 1.6,
) -> list[dict]:
    enriched = []
    for e in entries:
        title = str(e.get("title") or "").strip()
        vid_id = str(e.get("id") or e.get("videoId") or "").strip()
        if not title or not vid_id:
            continue
        views = float(e.get("view_count") or e.get("viewCount") or 0)
        pub = _parse_upload_dt(e)
        raw_age_h = (now - pub).total_seconds() / 3600.0 if pub else None
        is_future = raw_age_h is not None and raw_age_h < -2.0
        age_h = (max(0.5, raw_age_h) if not is_future else raw_age_h) if raw_age_h is not None else None
        vph = (views / age_h) if (age_h is not None and not is_future) else 0.0
        dur_s = float(e.get("duration") or 0)
        if not dur_s and e.get("durationMs"):
            dur_s = float(e["durationMs"]) / 1000.0
        enriched.append({
            "video_id": vid_id,
            "url": f"https://www.youtube.com/watch?v={vid_id}",
            "title": title,
            "channel": channel_cfg.get("name") or channel_cfg.get("handle"),
            "handle": channel_cfg.get("handle"),
            "source_lang": channel_cfg.get("language", "unknown"),
            "views": int(views),
            "duration_s": int(dur_s),
            "published_utc": pub.isoformat() if pub else None,
            "age_hours": round(age_h, 2) if age_h is not None else None,
            "views_per_hour": round(vph, 1),
            "weight": float(channel_cfg.get("weight", 1.0)),
            "description_head": str(e.get("description") or "")[:400],
        })

    vphs = [x["views_per_hour"] for x in enriched if x["views_per_hour"] > 0]
    median_vph = statistics.median(vphs) if vphs else 0.0

    results = []
    for x in enriched:
        x["channel_median_vph"] = round(median_vph, 1)
        x["velocity_ratio"] = round(x["views_per_hour"] / median_vph, 2) if median_vph > 0 else 0.0
        x["weighted_score"] = round(x["velocity_ratio"] * x["weight"] * (1.0 if x["duration_s"] >= 180 else 0.7), 2)
        covered_hit = is_already_covered(x["title"], covered)
        x["covered_match"] = covered_hit
        in_window = (x["age_hours"] is not None) and (-2.0 <= x["age_hours"] <= max_age_hours)
        x["is_outlier"] = bool(in_window and not covered_hit and x["velocity_ratio"] >= outlier_mult)
        results.append(x)
    return results


def cluster_cross_channel_topics(items: list[dict], min_overlap: int = 3) -> list[dict]:
    """Group similar videos across multiple channels against fixed lead_title tokens (no chaining)."""
    clusters: list[dict] = []
    for item in sorted(items, key=lambda x: x["weighted_score"], reverse=True):
        toks = _tokens(item["title"])
        placed = False
        for cl in clusters:
            if len(toks & cl["_lead_tokens"]) >= min_overlap:
                cl["videos"].append(item["video_id"])
                cl["channels"].add(item["handle"] or item["channel"])
                cl["max_vph"] = max(cl["max_vph"], item["views_per_hour"])
                cl["max_ratio"] = max(cl["max_ratio"], item["velocity_ratio"])
                placed = True
                break
        if not placed and toks:
            clusters.append({
                "lead_title": item["title"],
                "channels": {item["handle"] or item["channel"]},
                "videos": [item["video_id"]],
                "max_vph": item["views_per_hour"],
                "max_ratio": item["velocity_ratio"],
                "_lead_tokens": frozenset(toks),
            })
    out = []
    for cl in clusters:
        if len(cl["channels"]) >= 2 or cl["max_ratio"] >= 1.5:
            out.append({
                "topic_headline": cl["lead_title"],
                "channel_count": len(cl["channels"]),
                "channels": sorted(cl["channels"]),
                "video_ids": cl["videos"],
                "max_vph": cl["max_vph"],
                "max_velocity_ratio": cl["max_ratio"],
            })
    out.sort(key=lambda c: (c["channel_count"], c["max_velocity_ratio"], c["max_vph"]), reverse=True)
    return out


def score_builtin_youtube_payload(
    raw_data: dict | list,
    cfg: dict,
    covered: list[dict],
    now: dt.datetime | None = None,
    max_age_hours: float | None = None,
) -> dict:
    """Score video entries gathered from built-in YouTube search & video-details tools."""
    now = now or dt.datetime.now(dt.timezone.utc)
    max_age_h = float(max_age_hours if max_age_hours is not None else cfg.get("max_age_hours", 36))
    outlier_mult = float(cfg.get("outlier_vph_multiplier", 1.6))

    ch_map = {c.get("handle", "").lower(): c for c in cfg.get("channels", [])}
    grouped: dict[str, list[dict]] = {}
    if isinstance(raw_data, dict) and "channels" in raw_data and isinstance(raw_data["channels"], dict):
        for h, vids in raw_data["channels"].items():
            grouped[h.lower()] = list(vids or [])
    else:
        rows = raw_data if isinstance(raw_data, list) else raw_data.get("videos", [])
        for row in rows:
            h = str(row.get("handle") or row.get("channel") or "@unknown").lower()
            grouped.setdefault(h, []).append(row)

    all_items: list[dict] = []
    for h_key, entries in grouped.items():
        ch_cfg = ch_map.get(h_key) or {"name": h_key, "handle": h_key, "language": "en", "weight": 1.0}
        scored = score_channel_entries(ch_cfg, entries, now, covered, max_age_hours=max_age_h, outlier_mult=outlier_mult)
        all_items.extend(scored)

    all_items.sort(key=lambda x: (x["is_outlier"], x["weighted_score"], x["views_per_hour"]), reverse=True)
    outliers = [x for x in all_items if x["is_outlier"]]
    clusters = cluster_cross_channel_topics(all_items)

    return {
        "generated_utc": now.isoformat(),
        "backend": "builtin_youtube",
        "max_age_hours": max_age_h,
        "outlier_vph_multiplier": outlier_mult,
        "total_scanned": len(all_items),
        "outlier_count": len(outliers),
        "errors": [],
        "top_clusters": clusters[:10],
        "outliers": outliers[:15],
        "all_videos": all_items,
    }


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Channel 2 Geopolitics Competitor Velocity Outlier Radar (built-in YouTube search input)"
    )
    ap.add_argument("--input", required=True, help="JSON file of recent videos collected via built-in YouTube search & video-details")
    ap.add_argument("--config", default=str(DEFAULT_CONFIG), help="Path to channels_radar.json")
    ap.add_argument("--covered", default=str(DEFAULT_COVERED), help="Path to covered_topics.md")
    ap.add_argument("--max-age-h", type=float, default=None, help="Override max age window in hours")
    ap.add_argument("--out", default=None, help="Output JSON report path")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    covered = load_covered_topics(Path(args.covered))
    raw_data = json.loads(Path(args.input).read_text(encoding="utf-8"))
    report = score_builtin_youtube_payload(raw_data, cfg, covered, max_age_hours=args.max_age_h)

    payload = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        outp = Path(args.out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(payload, encoding="utf-8")
        print(
            f"Wrote radar report -> {outp} "
            f"({report['total_scanned']} scanned, {report['outlier_count']} outliers, "
            f"{len(report['top_clusters'])} hot clusters, backend=builtin_youtube)"
        )
    else:
        print(payload)

    if report["total_scanned"] == 0:
        print(
            "ERROR: Competitor radar scanned 0 videos across all channels. Poll channels via built-in YouTube search before TOPIC_GATE — do NOT fall back to evergreen memory topics.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
