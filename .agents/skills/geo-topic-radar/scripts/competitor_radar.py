#!/usr/bin/env python3
"""
competitor_radar.py - Competitor Velocity Outlier Radar for Channel 2 (Geopolitics).

Uses YouTube Data API v3 (primary, fast ~2s, ~18 quota units for 6 channels) via
YOUTUBE_API_KEY_shivansh / YOUTUBE_API_KEY in environment or local .env file, with
optional yt-dlp fallback ONLY when --backend ytdlp is forced or no API key is set.

Polls top geopolitics YouTube channels from channels_radar.json, measures real views/hour
velocity against each channel's recent median, deduplicates against covered_topics.md,
and ranks proven high-demand topics. Exits non-zero if 0 videos are scanned so silent
failures never trigger evergreen hallucinated topics.

Usage rule (ethical & monetization safety):
  Use outlier videos and optional transcripts ONLY as topic/angle/source-brief signals.
  NEVER paraphrase or clone another creator's script. Always verify independently from
  2+ primary/credible sources and write an original English analysis from scratch.

CLI:
  python .agents/skills/geo-topic-radar/scripts/competitor_radar.py --out projects/radar_today.json
  python .agents/skills/geo-topic-radar/scripts/competitor_radar.py --channels @adda247-skills --limit 8 --max-age-h 48
  python .agents/skills/geo-topic-radar/scripts/competitor_radar.py --brief-transcript <VIDEO_URL> --out projects/<slug>/signal_notes.txt
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[4]
DEFAULT_CONFIG = ROOT / "channels_radar.json"
DEFAULT_COVERED = ROOT / "covered_topics.md"
YT_API_BASE = "https://www.googleapis.com/youtube/v3"

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "about", "into", "over",
    "when", "what", "how", "why", "who", "did", "was", "were", "are", "by", "in",
    "on", "to", "of", "a", "an", "is", "it", "at", "as", "or", "be", "has", "have",
    "will", "can", "his", "her", "their", "our", "prashant", "dhawan", "explained",
    "study", "iq", "ias", "adda247", "world", "affairs", "latest", "news", "video",
}

ENV_KEY_NAMES = ("YOUTUBE_API_KEY_shivansh", "YOUTUBE_API_KEY")


def load_youtube_api_key(cli_key: str | None = None, env_paths: list[Path] | None = None) -> tuple[str | None, str]:
    """Resolve YouTube Data API v3 key from CLI arg, env vars, or local .env files."""
    if cli_key and cli_key.strip():
        return cli_key.strip(), "cli"
    for name in ENV_KEY_NAMES:
        val = os.environ.get(name, "").strip()
        if val and not val.startswith("YOUR_"):
            return val, f"env:{name}"

    search_files = env_paths if env_paths is not None else [
        ROOT / ".env",
        Path.cwd() / ".env",
    ]
    for ep in search_files:
        if not ep.is_file():
            continue
        for raw in ep.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.strip().strip('"').strip("'")
            if k in ENV_KEY_NAMES and v and not v.startswith("YOUR_"):
                return v, f"dotenv:{ep.name}:{k}"
    return None, "none"


def _parse_iso8601_duration(dur_str: str) -> int:
    """Convert YouTube ISO 8601 duration (e.g. PT12M34S, PT1H2M5S) to integer seconds."""
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", str(dur_str or "").strip().upper())
    if not m:
        return 0
    h = int(m.group(1) or 0)
    mins = int(m.group(2) or 0)
    s = int(m.group(3) or 0)
    return h * 3600 + mins * 60 + s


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
    pub_iso = str(entry.get("published_at") or "").strip()
    if pub_iso:
        try:
            return dt.datetime.fromisoformat(pub_iso.replace("Z", "+00:00")).astimezone(dt.timezone.utc)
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


def fetch_channel_entries_yt_api(channel_cfg: dict, api_key: str, limit: int = 12, timeout: int = 20) -> list[dict]:
    """Fetch recent videos for a channel via YouTube Data API v3 (~3 quota units/channel)."""
    handle = str(channel_cfg.get("handle") or "").strip()
    if not handle:
        m = re.search(r"/@([^/]+)", str(channel_cfg.get("url") or ""))
        handle = f"@{m.group(1)}" if m else ""
    if not handle:
        raise ValueError(f"Missing handle for channel config: {channel_cfg}")

    # 1. Resolve handle -> uploads playlist ID (1 quota unit)
    r_ch = requests.get(
        f"{YT_API_BASE}/channels",
        params={"part": "contentDetails,snippet", "forHandle": handle.lstrip("@"), "key": api_key},
        timeout=timeout,
    )
    r_ch.raise_for_status()
    ch_items = r_ch.json().get("items") or []
    if not ch_items:
        raise RuntimeError(f"YouTube API found no channel for handle '{handle}'")
    uploads_pl = ((ch_items[0].get("contentDetails") or {}).get("relatedPlaylists") or {}).get("uploads")
    if not uploads_pl:
        raise RuntimeError(f"No uploads playlist found for '{handle}'")

    # 2. Fetch latest video IDs from uploads playlist (1 quota unit)
    r_pl = requests.get(
        f"{YT_API_BASE}/playlistItems",
        params={"part": "contentDetails", "playlistId": uploads_pl, "maxResults": min(50, max(1, int(limit))), "key": api_key},
        timeout=timeout,
    )
    r_pl.raise_for_status()
    vid_ids = [
        str((it.get("contentDetails") or {}).get("videoId") or "").strip()
        for it in (r_pl.json().get("items") or [])
    ]
    vid_ids = [v for v in vid_ids if v]
    if not vid_ids:
        return []

    # 3. Batch-fetch exact snippet, statistics & duration for all videos (1 quota unit)
    r_v = requests.get(
        f"{YT_API_BASE}/videos",
        params={"part": "snippet,statistics,contentDetails", "id": ",".join(vid_ids), "key": api_key},
        timeout=timeout,
    )
    r_v.raise_for_status()
    entries: list[dict] = []
    for item in r_v.json().get("items") or []:
        sn = item.get("snippet") or {}
        st = item.get("statistics") or {}
        cd = item.get("contentDetails") or {}
        entries.append({
            "id": str(item.get("id") or "").strip(),
            "title": str(sn.get("title") or "").strip(),
            "description": str(sn.get("description") or ""),
            "published_at": str(sn.get("publishedAt") or ""),
            "view_count": int(st.get("viewCount") or 0),
            "duration": _parse_iso8601_duration(cd.get("duration", "")),
        })
    return entries


def fetch_channel_entries_ytdlp(url: str, limit: int = 12) -> list[dict]:
    """Fallback: fetch recent videos metadata via yt-dlp when no YouTube Data API key is configured."""
    cmd = [
        "yt-dlp",
        "--skip-download",
        "--dump-json",
        "--no-warnings",
        "--playlist-items", f"1-{int(limit)}",
        url,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=90)
    entries = []
    for line in (res.stdout or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return entries


def score_channel_entries(
    channel_cfg: dict,
    entries: list[dict],
    now: dt.datetime,
    covered: list[dict],
    max_age_hours: float = 72.0,
    outlier_mult: float = 1.6,
) -> list[dict]:
    enriched = []
    for e in entries:
        title = str(e.get("title") or "").strip()
        vid_id = str(e.get("id") or "").strip()
        if not title or not vid_id:
            continue
        views = float(e.get("view_count") or 0)
        pub = _parse_upload_dt(e)
        age_h = max(0.5, (now - pub).total_seconds() / 3600.0) if pub else None
        vph = (views / age_h) if age_h is not None else 0.0
        dur_s = float(e.get("duration") or 0)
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
        in_window = (x["age_hours"] is None) or (x["age_hours"] <= max_age_hours)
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


def fetch_transcript_signal_notes(video_url: str, out_path: Path) -> str:
    """Download subtitle track via yt-dlp strictly as plain-text topic/source signal notes."""
    with tempfile.TemporaryDirectory() as tmp:
        tpl = str(Path(tmp) / "sub")
        cmd = [
            "yt-dlp",
            "--skip-download",
            "--write-auto-sub",
            "--write-sub",
            "--sub-langs", "en.*,hi.*",
            "--sub-format", "vtt",
            "--no-warnings",
            "-o", tpl,
            video_url,
        ]
        subprocess.run(cmd, capture_output=True, text=True, timeout=90)
        vtts = sorted(Path(tmp).glob("*.vtt"))
        if not vtts:
            raise RuntimeError(f"No subtitles found for {video_url}")
        pick = next((p for p in vtts if ".en" in p.name.lower()), vtts[0])
        raw = pick.read_text(encoding="utf-8", errors="ignore")
        lines = []
        seen = set()
        for ln in raw.splitlines():
            s = ln.strip()
            if not s or s.startswith("WEBVTT") or "-->" in s or s.startswith("NOTE") or s.startswith("Kind:") or s.startswith("Language:"):
                continue
            s = re.sub(r"<[^>]+>", "", s).strip()
            if not s or s in seen:
                continue
            seen.add(s)
            lines.append(s)
        header = (
            f"# SIGNAL BRIEF ONLY (DO NOT PARAPHRASE OR COPY)\n"
            f"# Source URL: {video_url}\n"
            f"# Track: {pick.name}\n"
            f"# Rule: Extract ONLY key topic, entities, hook question & cited reports. Verify independently from 2+ primary sources.\n\n"
        )
        text = header + " ".join(lines)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(text, encoding="utf-8")
        return str(out_path)


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Geopolitics Competitor Velocity Outlier Radar (YouTube Data API v3 primary)")
    ap.add_argument("--config", default=str(DEFAULT_CONFIG), help="Path to channels_radar.json")
    ap.add_argument("--covered", default=str(DEFAULT_COVERED), help="Path to covered_topics.md")
    ap.add_argument("--channels", nargs="*", help="Filter by handle(s), e.g. @adda247-skills")
    ap.add_argument("--limit", type=int, default=10, help="Recent videos to inspect per channel")
    ap.add_argument("--max-age-h", type=float, default=None, help="Override max age window in hours")
    ap.add_argument("--api-key", default=None, help="Explicit YouTube Data API v3 key (otherwise reads YOUTUBE_API_KEY_shivansh / .env)")
    ap.add_argument("--backend", choices=["auto", "youtube_api", "ytdlp"], default="auto", help="Data source backend (default: auto -> youtube_api if key found)")
    ap.add_argument("--out", default=None, help="Output JSON report path")
    ap.add_argument("--brief-transcript", default=None, help="Video URL to extract plain-text signal notes from")
    args = ap.parse_args()

    if args.brief_transcript:
        out = Path(args.out or "signal_notes.txt")
        saved = fetch_transcript_signal_notes(args.brief_transcript, out)
        print(f"Saved signal notes -> {saved}")
        return 0

    api_key, key_source = load_youtube_api_key(args.api_key)
    use_api = (args.backend == "youtube_api") or (args.backend == "auto" and bool(api_key))
    if use_api and not api_key:
        print(
            "ERROR: YouTube Data API key not found. Set YOUTUBE_API_KEY_shivansh in your local .env file or pass --api-key.",
            file=sys.stderr,
        )
        return 2
    backend_used = "youtube_api" if use_api else "ytdlp"

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    max_age_h = float(args.max_age_h if args.max_age_h is not None else cfg.get("max_age_hours", 72))
    outlier_mult = float(cfg.get("outlier_vph_multiplier", 1.6))
    covered = load_covered_topics(Path(args.covered))
    now = dt.datetime.now(dt.timezone.utc)

    channels = cfg.get("channels", [])
    if args.channels:
        want = {c.lower() for c in args.channels}
        channels = [c for c in channels if c.get("handle", "").lower() in want]

    all_items: list[dict] = []
    errors: list[dict] = []
    for ch in channels:
        try:
            if use_api and api_key:
                entries = fetch_channel_entries_yt_api(ch, api_key, limit=args.limit)
            else:
                entries = fetch_channel_entries_ytdlp(ch["url"], limit=args.limit)
            scored = score_channel_entries(ch, entries, now, covered, max_age_hours=max_age_h, outlier_mult=outlier_mult)
            all_items.extend(scored)
            print(f"[OK:{backend_used}] {ch['handle']}: {len(scored)} videos scanned", file=sys.stderr)
        except Exception as exc:
            errors.append({"channel": ch.get("handle"), "error": str(exc)})
            print(f"[WARN:{backend_used}] {ch['handle']}: {exc}", file=sys.stderr)

    all_items.sort(key=lambda x: (x["is_outlier"], x["weighted_score"], x["views_per_hour"]), reverse=True)
    outliers = [x for x in all_items if x["is_outlier"]]
    clusters = cluster_cross_channel_topics(all_items)

    report = {
        "generated_utc": now.isoformat(),
        "backend": backend_used,
        "key_source": key_source if use_api else "none",
        "max_age_hours": max_age_h,
        "outlier_vph_multiplier": outlier_mult,
        "total_scanned": len(all_items),
        "outlier_count": len(outliers),
        "errors": errors,
        "top_clusters": clusters[:10],
        "outliers": outliers[:15],
        "all_videos": all_items,
    }

    payload = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        outp = Path(args.out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(payload, encoding="utf-8")
        print(f"Wrote radar report -> {outp} ({len(all_items)} scanned, {len(outliers)} outliers, {len(clusters)} hot clusters, backend={backend_used})")
    else:
        print(payload)

    if len(all_items) == 0:
        print(
            "ERROR: Competitor radar scanned 0 videos across all channels. Fix API key / network before TOPIC_GATE — do NOT fall back to evergreen memory topics.",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
