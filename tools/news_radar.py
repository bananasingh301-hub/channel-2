#!/usr/bin/env python3
"""
news_radar.py - Tier-1 Breaking Geopolitics News Radar (RSS/Atom + Cross-Source Verification).

Polls official/credible international news feeds, scores stories by geopolitical shock
severity, and clusters matching headlines across 2+ independent sources to help satisfy
Channel 2's 2-Source Accuracy Rule before pitching any breaking story.

CLI:
  python tools/news_radar.py --out projects/news_today.json
  python tools/news_radar.py --verify "India USA trade deal" --out projects/verify.json
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import email.utils
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

DEFAULT_FEEDS = [
    # Global / Western
    {"name": "BBC World",          "url": "https://feeds.bbci.co.uk/news/world/rss.xml",                                   "source_type": "news",       "tier": 1},
    {"name": "The Guardian World", "url": "https://www.theguardian.com/world/rss",                                         "source_type": "news",       "tier": 1},
    {"name": "NPR World",          "url": "https://feeds.npr.org/1004/rss.xml",                                            "source_type": "news",       "tier": 1},
    {"name": "DW World",           "url": "https://rss.dw.com/rdf/rss-en-world",                                           "source_type": "news",       "tier": 1},
    {"name": "France 24",          "url": "https://www.france24.com/en/rss",                                               "source_type": "news",       "tier": 1},
    # Middle East / South Asia / East Asia
    {"name": "Al Jazeera",         "url": "https://www.aljazeera.com/xml/rss/all.xml",                                     "source_type": "news",       "tier": 1},
    {"name": "The Hindu World",    "url": "https://www.thehindu.com/news/international/feeder/default.rss",                "source_type": "news",       "tier": 1},
    {"name": "Indian Express",     "url": "https://indianexpress.com/section/world/feed/",                                 "source_type": "news",       "tier": 1},
    {"name": "SCMP Asia",          "url": "https://www.scmp.com/rss/91/feed",                                              "source_type": "news",       "tier": 1},
    {"name": "Japan Times",        "url": "https://www.japantimes.co.jp/feed/",                                            "source_type": "news",       "tier": 1},
    # Defense & Strategy
    {"name": "Defense News",       "url": "https://www.defensenews.com/arc/outboundfeeds/rss/?outputType=xml",             "source_type": "defense",    "tier": 1},
    {"name": "Breaking Defense",   "url": "https://breakingdefense.com/feed/",                                             "source_type": "defense",    "tier": 1},
    {"name": "The War Zone",       "url": "https://www.twz.com/feed",                                                      "source_type": "defense",    "tier": 1},
    # Wire / Global Aggregators (count as max 1 combined source in verification)
    {"name": "GNews World US",     "url": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=en-US&gl=US&ceid=US:en", "source_type": "aggregator", "tier": 2},
    {"name": "GNews World IN",     "url": "https://news.google.com/rss/headlines/section/topic/WORLD?hl=en-IN&gl=IN&ceid=IN:en", "source_type": "aggregator", "tier": 2},
    # Disasters / Official Seismic
    {"name": "GDACS Disasters",    "url": "https://www.gdacs.org/xml/rss.xml",                                             "source_type": "disaster",   "tier": 1},
    {"name": "USGS M4.5+ Quakes",  "url": "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/4.5_day.atom",        "source_type": "disaster",   "tier": 1},
]

HIGH_IMPACT_KEYWORDS = {
    "nuclear": 5, "missile": 4, "airstrike": 5, "strike": 3, "war": 4, "invasion": 5,
    "tariff": 4, "sanction": 4, "embargo": 4, "blockade": 5, "hormuz": 5, "taiwan": 4,
    "ceasefire": 4, "treaty": 3, "coup": 5, "assassination": 5, "fighter": 3, "navy": 3,
    "submarine": 3, "nato": 3, "brics": 3, "g20": 3, "imf": 3, "dollar": 3, "rupee": 3,
    "trade deal": 4, "india": 2, "china": 2, "usa": 2, "trump": 2, "modi": 2, "putin": 2,
    "russia": 2, "iran": 3, "israel": 3, "pakistan": 3, "bangladesh": 3, "nepal": 2,
    "earthquake": 4, "cyclone": 4, "tsunami": 5, "eruption": 4, "border": 3, "drone": 3,
}

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "about", "into", "over",
    "when", "what", "how", "why", "who", "says", "said", "after", "amid", "new",
    "more", "will", "has", "have", "are", "was", "were", "out", "off", "his", "her",
}


GEO_SHORT_TOKENS = {"us", "uk", "un", "eu", "pm", "g7", "g20"}
TOKEN_SYNONYMS = {
    "pak": "pakistan",
    "usa": "us",
    "tariffs": "tariff",
    "sanctions": "sanction",
    "bans": "ban",
    "banned": "ban",
    "strikes": "strike",
    "attacks": "attack",
}


def _tokens(text: str) -> set[str]:
    norm = (text or "").lower()
    norm = re.sub(r"\bu\.s\.a?\.?", "us", norm)
    norm = re.sub(r"\bu\.k\.?", "uk", norm)
    norm = re.sub(r"\bu\.n\.?", "un", norm)
    out = set()
    for w in re.findall(r"[a-z0-9]+", norm):
        if w in TOKEN_SYNONYMS:
            out.add(TOKEN_SYNONYMS[w])
        elif w in GEO_SHORT_TOKENS or (len(w) >= 3 and w not in STOPWORDS):
            out.add(w)
    return out


def _strip_ns(tag: str) -> str:
    return tag.split("}", 1)[-1] if "}" in tag else tag


def parse_published_utc(pub: str) -> dt.datetime | None:
    raw = str(pub or "").strip()
    if not raw:
        return None
    try:
        pub_dt = email.utils.parsedate_to_datetime(raw)
        if pub_dt.tzinfo is None:
            pub_dt = pub_dt.replace(tzinfo=dt.timezone.utc)
        return pub_dt.astimezone(dt.timezone.utc)
    except Exception:
        pass
    try:
        pub_dt = dt.datetime.fromisoformat(raw.replace("Z", "+00:00"))
        if pub_dt.tzinfo is None:
            pub_dt = pub_dt.replace(tzinfo=dt.timezone.utc)
        return pub_dt.astimezone(dt.timezone.utc)
    except Exception:
        return None


def filter_items_by_age(
    items: list[dict],
    max_age_hours: float | None,
    now: dt.datetime | None = None,
) -> tuple[list[dict], int]:
    """Keep only items published within max_age_hours (reject undated/unparseable items when enabled)."""
    if max_age_hours is None or max_age_hours <= 0:
        return list(items), 0
    ref_now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    kept: list[dict] = []
    dropped = 0
    for it in items:
        pub_dt = parse_published_utc(it.get("published_utc", ""))
        if pub_dt is None:
            dropped += 1
            continue
        age_h = (ref_now - pub_dt).total_seconds() / 3600.0
        if -2.0 <= age_h <= max_age_hours:
            kept.append(it)
        else:
            dropped += 1
    return kept, dropped


def parse_feed_xml(xml_bytes: bytes, source_name: str, tier: int = 1, source_type: str = "news") -> list[dict]:
    root = ET.fromstring(xml_bytes)
    items: list[dict] = []
    for elem in root.iter():
        tag = _strip_ns(elem.tag).lower()
        if tag not in ("item", "entry"):
            continue
        title = link = pub = desc = ""
        for child in elem:
            ct = _strip_ns(child.tag).lower()
            txt = (child.text or "").strip()
            if ct == "title" and not title:
                title = txt
            elif ct == "link" and not link:
                link = txt or child.attrib.get("href", "")
            elif ct in ("pubdate", "published", "updated", "date") and not pub:
                pub = txt
            elif ct in ("description", "summary") and not desc:
                desc = re.sub(r"<[^>]+>", " ", txt).strip()[:300]
        if not title:
            continue
        pub_dt = parse_published_utc(pub) if pub else None
        items.append({
            "source": source_name,
            "source_type": source_type,
            "tier": tier,
            "title": title,
            "url": link,
            "summary": desc,
            "published_utc": pub_dt.isoformat() if pub_dt else pub,
        })
    return items


_KW_PATTERNS = [
    (re.compile(r"\b" + re.escape(kw.lower()) + r"\b"), wt)
    for kw, wt in HIGH_IMPACT_KEYWORDS.items()
]


def score_story(item: dict) -> int:
    blob = f"{item.get('title', '')} {item.get('summary', '')}".lower()
    score = 0
    for pat, wt in _KW_PATTERNS:
        if pat.search(blob):
            score += wt
    return score


def _verification_group(it: dict) -> str:
    """Prevent two Google News regional mirrors from counting as 2 independent publishers."""
    if it.get("source_type") == "aggregator":
        return "aggregator:gnews"
    return str(it.get("source") or "")


def cluster_and_verify(items: list[dict], min_overlap: int = 3) -> list[dict]:
    clusters: list[dict] = []
    for it in items:
        toks = _tokens(it["title"])
        sc = score_story(it)
        placed = False
        for cl in clusters:
            if len(toks & cl["_lead_tokens"]) >= min_overlap:
                cl["sources"].add(it["source"])
                if it.get("source_type") != "aggregator":
                    cl["ver_groups"].add(_verification_group(it))
                cl["types"].add(it.get("source_type", "news"))
                cl["articles"].append(it)
                cl["severity_score"] = max(cl["severity_score"], sc)
                placed = True
                break
        if not placed and toks:
            clusters.append({
                "headline": it["title"],
                "sources": {it["source"]},
                "ver_groups": ({_verification_group(it)} if it.get("source_type") != "aggregator" else set()),
                "types": {it.get("source_type", "news")},
                "articles": [it],
                "severity_score": sc,
                "_lead_tokens": frozenset(toks),
            })
    out = []
    for cl in clusters:
        src_count = len(cl["sources"])
        indep_count = len(cl["ver_groups"])
        out.append({
            "headline": cl["headline"],
            "source_count": src_count,
            "independent_source_count": indep_count,
            "verified_2_sources": indep_count >= 2,
            "sources": sorted(cl["sources"]),
            "source_types": sorted(cl["types"]),
            "severity_score": cl["severity_score"],
            "articles": cl["articles"][:6],
        })
    out.sort(key=lambda c: (c["verified_2_sources"], c["independent_source_count"], c["severity_score"]), reverse=True)
    return out


def fetch_url(url: str, timeout: int = 20) -> bytes:
    resp = requests.get(url, timeout=timeout, headers={"User-Agent": "Channel2GeoRadar/1.0"})
    resp.raise_for_status()
    return resp.content


def main() -> int:
    ap = argparse.ArgumentParser(description="Tier-1 Breaking Geopolitics News Radar")
    ap.add_argument("--verify", default=None, help="Filter stories matching a specific query")
    ap.add_argument("--out", default=None, help="Output JSON path")
    ap.add_argument("--limit", type=int, default=20, help="Top clusters to return")
    ap.add_argument("--max-age-h", type=float, default=18.0, help="Max article age in hours (default: 18; pass 0 to disable)")
    args = ap.parse_args()

    all_items: list[dict] = []
    errors: list[dict] = []

    def _fetch_one(feed: dict) -> tuple[dict, list[dict]]:
        raw = fetch_url(feed["url"])
        return feed, parse_feed_xml(raw, feed["name"], tier=feed["tier"], source_type=feed.get("source_type", "news"))

    with ThreadPoolExecutor(max_workers=8) as pool:
        futs = {pool.submit(_fetch_one, feed): feed for feed in DEFAULT_FEEDS}
        for fut in as_completed(futs):
            feed = futs[fut]
            try:
                _, parsed = fut.result()
                all_items.extend(parsed)
                print(f"[OK] {feed['name']:20s}: {len(parsed)} items", file=sys.stderr)
            except Exception as exc:
                errors.append({"source": feed["name"], "error": str(exc)})
                print(f"[WARN] {feed['name']:20s}: {exc}", file=sys.stderr)

    if args.max_age_h < 0:
        ap.error("--max-age-h must be >= 0 (pass 0 to disable)")
    max_age_h = args.max_age_h if args.max_age_h > 0 else None
    all_items, dropped_stale = filter_items_by_age(all_items, max_age_h)

    if args.verify:
        q = _tokens(args.verify)
        all_items = [it for it in all_items if len(q & _tokens(it["title"] + " " + it["summary"])) >= max(1, min(2, len(q)))]

    all_items.sort(
        key=lambda it: (
            int(it.get("tier", 9)),
            1 if it.get("source_type") == "aggregator" else 0,
            it.get("published_utc") or "",
            it.get("source") or "",
            it.get("title") or "",
        ),
        reverse=False,
    )
    clusters = cluster_and_verify(all_items)
    report = {
        "generated_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "query": args.verify,
        "max_age_hours": max_age_h,
        "dropped_stale_or_undated": dropped_stale,
        "total_articles": len(all_items),
        "verified_2source_clusters": sum(1 for c in clusters if c["verified_2_sources"]),
        "errors": errors,
        "top_stories": clusters[: args.limit],
    }
    payload = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        outp = Path(args.out)
        outp.parent.mkdir(parents=True, exist_ok=True)
        outp.write_text(payload, encoding="utf-8")
        print(f"Wrote news report -> {outp} ({report['verified_2source_clusters']} verified 2-source stories)")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
