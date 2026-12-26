#!/usr/bin/env python3
"""
lint_script.py - Programmatic Script & Sources Quality Gate for Channel 2 (Hinglish / Finn).

Enforces Channel 2's hard voice_style.md & GEMINI.md rules before SCRIPT_GATE:
  1. Anti-Fact-Dump Rule: max 1 number/date per spoken sentence (rejects wire-ticker cramming).
     Exempts weapon/platform designations (e.g., S-400, F-35, J-10CE) and consecutive fiscal years (e.g., 2024-25).
  2. Zero-Clip / Zero-Cliche Ban: rejects [CLIP:] cues, "Imagine..." openers, greeting fluff,
     and lazy meta-signposting ("asli twist yeh...", "asli shock yeh...").
  3. 2-Source Accuracy Gate: when --sources is provided, requires >= 2 independent https:// URLs
     (or >= 1 primary official government/UN/agency URL).
  4. Runtime & Plate Budget Estimator: computes spoken word count, estimated runtime range
     at Finn's 108-120 WPM Hinglish pacing, and recommended unique plate count.

CLI:
  python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

WPM_MIN = 108.0
WPM_MAX = 120.0
WPM_MID = 114.0

_MONTH_RE = r"(?:Jan(?:uary|\.)?|Feb(?:ruary|\.)?|Mar(?:ch|\.)?|Apr(?:il|\.)?|May|Jun(?:e|\.)?|Jul(?:y|\.)?|Aug(?:ust|\.)?|Sep(?:t(?:ember|\.)?|\.)?|Oct(?:ober|\.)?|Nov(?:ember|\.)?|Dec(?:ember|\.)?)"
_MONTH_ABBR_DOT_RE = re.compile(
    r"\b(Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.(?=\s+\d{1,2}\b)",
    re.IGNORECASE,
)
_FISCAL_YEAR_RE = re.compile(
    r"\b(?:FY\s*)?((?:19|20)\d{2})\s*[–—-]\s*((?:19|20)\d{2}|\d{2})(?!\s*[–—-]\s*\d)\b"
    r"|\bFY\s*(\d{2})\s*[–—-]\s*(\d{2})(?!\s*[–—-]\s*\d)\b",
    re.IGNORECASE,
)
_NON_WEAPON_PREFIXES = (
    r"Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec"
    r"|TOP|DAY|NO|ACT|PART|STEP|VOL|SEC|ITEM|RULE|PLAN|TEST|PAGE|LINE|WAR|RANK|TIER|FIG|END|NEW|OLD|MAX|MIN|AGE|NUM|WIN|HIT|LOW|HIGH|NEXT|LAST|MID|QTR"
)
_WEAPON_DESIGNATION_RE = re.compile(
    rf"\b(?!(?:{_NON_WEAPON_PREFIXES})\b)"
    r"(?:[A-Z]{1,4}|Su|MiG|Il|Tu|Ka|An|Yak)-(?!(?:1[89]\d{2}|20\d{2})\b)\d{1,4}[A-Za-z0-9]*"
    r"(?:-(?!(?:1[89]\d{2}|20\d{2})\b)\d{1,3}[A-Za-z0-9]*)*\b"
)


def _strip_exempt_number_tokens(sent: str) -> str:
    """Exempt weapon/platform designations (S-400, F-35, J-10CE, C-130J-30) and consecutive fiscal years (2024-25, FY24-25)."""
    def _fiscal_repl(m: re.Match[str]) -> str:
        if m.group(1) is not None:
            y1 = int(m.group(1))
            y2_s = m.group(2)
            if len(y2_s) == 2:
                return " " if int(y2_s) == (y1 + 1) % 100 else m.group(0)
            return " " if int(y2_s) == y1 + 1 else m.group(0)
        y1 = int(m.group(3))
        y2 = int(m.group(4))
        return " " if y2 == (y1 + 1) % 100 else m.group(0)

    cleaned = _FISCAL_YEAR_RE.sub(_fiscal_repl, sent)
    cleaned = _WEAPON_DESIGNATION_RE.sub(" ", cleaned)
    return cleaned
NUM_TOKEN_RE = re.compile(
    rf"(?:\b{_MONTH_RE}\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+(?:1[89]\d{{2}}|20\d{{2}})\b"
    rf"|\b\d{{1,2}}(?:st|nd|rd|th)?\s+{_MONTH_RE},?\s+(?:1[89]\d{{2}}|20\d{{2}})\b"
    r"|\b(?:1[89]\d{2}|20\d{2})-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12]\d|3[01])\b"
    r"|\b(?:(?:0?[1-9]|[12]\d|3[01])/(?:0?[1-9]|1[0-2])|(?:0?[1-9]|1[0-2])/(?:0?[1-9]|[12]\d|3[01]))/(?:1[89]\d{2}|20\d{2})\b"
    r"|[$€£¥₹]\s*\d[\d,.]*\s*[BMKTbmkt]?"
    r"|\b\d[\d,.]*\s*(?:%|percent|billion|million|thousand|trillion|crore|lakh)\b"
    r"|\b(?:1[89]\d{2}|20\d{2})\b"
    r"|\b\d+(?:\.\d+)?\b)",
    re.IGNORECASE,
)
BANNED_OPENER_RE = re.compile(
    r"^\s*(?:hey\s+guys|hello\s+everyone|welcome\s+back|what'?s\s+up|namaskar\s+dosto|dosto\s+aaj|imagine\b)",
    re.IGNORECASE,
)
META_SIGNPOST_RE = re.compile(
    r"\b(?:asli\s+(?:twist|shock|trap|khatra)\s+yeh\b|the\s+real\s+(?:twist|shock|trap)\s+is\b)",
    re.IGNORECASE,
)
OFFICIAL_DOMAIN_RE = re.compile(
    r"https?://[^/\s]*(?:\.gov(?:\.[a-z]{2})?|\.nic\.in|un\.org|imf\.org|worldbank\.org|wto\.org|isro\.gov\.in|pib\.gov\.in)",
    re.IGNORECASE,
)
URL_RE = re.compile(r"""https?://[^\s)\]>"']+""", re.IGNORECASE)


def _strip_balanced_brackets(line: str) -> str:
    out: list[str] = []
    depth = 0
    for ch in line:
        if ch == "[":
            depth += 1
        elif ch == "]":
            if depth > 0:
                depth -= 1
        elif depth == 0:
            out.append(ch)
    return "".join(out)


def estimate_runtime_stats(script_text: str, wpm: float | None = None) -> dict:
    """Estimate spoken word count, runtime range (108-120 WPM Finn Hinglish), and plate budget."""
    words = 0
    for raw in (script_text or "").splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        cleaned = _strip_balanced_brackets(s).strip()
        if cleaned:
            words += len(re.findall(r"\b[\w'-]+\b", cleaned))

    eff_wpm = float(wpm) if wpm is not None else WPM_MID
    est_s = round((words / max(1.0, eff_wpm)) * 60.0, 1)
    est_fast_s = round((words / WPM_MAX) * 60.0, 1)
    est_slow_s = round((words / WPM_MIN) * 60.0, 1)

    if est_s <= 65.0:
        min_plates = max(10, int(round((est_s / 60.0) * 10)))
        target_plates = max(12, int(round((est_s / 60.0) * 12)))
    else:
        non_plate_s = min(est_s * 0.22, 65.0)
        plate_min = max(0.5, (est_s - non_plate_s) / 60.0)
        min_plates = max(12, int(round(plate_min * 8.0)))
        target_plates = max(min_plates + 4, int(round(plate_min * 10.0)))
    return {
        "spoken_words": words,
        "wpm": eff_wpm,
        "estimated_runtime_s": est_s,
        "estimated_runtime_fast_s": est_fast_s,
        "estimated_runtime_slow_s": est_slow_s,
        "suggested_plates_min": min_plates,
        "suggested_plates_target": target_plates,
    }


def lint_script_text(script_text: str, sources_text: str | None = None) -> list[str]:
    """Return list of blocking ERROR strings (empty list == PASS)."""
    errs: list[str] = []
    if not (script_text or "").strip():
        return ["Script is empty."]

    if re.search(r"\[CLIP\s*:", script_text, re.IGNORECASE):
        errs.append("Forbidden [CLIP:] cue found — Channel 2 bans official leader video/audio clips.")

    spoken_lines: list[tuple[int, str]] = []
    for lineno, raw in enumerate(script_text.splitlines(), 1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        cleaned = _strip_balanced_brackets(s).strip()
        if cleaned:
            spoken_lines.append((lineno, cleaned))

    if not spoken_lines:
        return errs + ["No spoken lines found in script."]

    first_ln, first_txt = spoken_lines[0]
    if BANNED_OPENER_RE.search(first_txt):
        errs.append(f"Line {first_ln}: Banned opener ('{first_txt[:40]}...') — start straight in the story (no greetings, no 'Imagine...').")

    for lineno, line in spoken_lines:
        m_meta = META_SIGNPOST_RE.search(line)
        if m_meta:
            errs.append(
                f"Line {lineno}: Meta-signposting cliché ('{m_meta.group(0)}') — show the tension directly instead of announcing a twist."
            )

    for lineno, line in spoken_lines:
        norm_line = _MONTH_ABBR_DOT_RE.sub("\\1\x00", line)
        sentences = [seg.replace("\x00", ".").strip() for seg in re.split(r"(?<=[.!?])\s+", norm_line) if seg.strip()]
        for sent in sentences:
            nums = NUM_TOKEN_RE.findall(_strip_exempt_number_tokens(sent))
            if len(nums) >= 2:
                errs.append(
                    f"Line {lineno}: Anti-Fact-Dump violation ({len(nums)} numbers/dates in one spoken sentence: {nums}). "
                    "Move extra breakdown onto visual cards and keep spoken voice to 1 headline number per breath."
                )

    if sources_text is not None:
        urls = list(dict.fromkeys(URL_RE.findall(sources_text)))
        has_official = any(OFFICIAL_DOMAIN_RE.search(u) for u in urls)
        domains = set()
        for u in urls:
            m = re.match(r"https?://(?:www\.)?([^/]+)", u, re.IGNORECASE)
            if m:
                domains.add(m.group(1).lower())
        if len(domains) < 2 and not has_official:
            errs.append(
                f"2-Source Accuracy Gate failed: found only {len(domains)} independent domain(s) in sources.md "
                "(need >= 2 independent credible sources or 1 primary official gov/UN doc)."
            )

    return errs


def _fmt_mmss(sec: float) -> str:
    m = int(sec // 60)
    s = int(round(sec % 60))
    if s == 60:
        m += 1
        s = 0
    return f"{m}m {s:02d}s"


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Programmatic Script & Sources Linter (Hinglish / Finn)")
    ap.add_argument("script", help="Path to projects/<slug>/script.txt")
    ap.add_argument("--sources", default=None, help="Optional path to projects/<slug>/sources.md for 2-source check")
    ap.add_argument("--wpm", type=float, default=None, help="Optional single WPM override (default reports 108-120 WPM range)")
    args = ap.parse_args()

    script_p = Path(args.script)
    if not script_p.is_file():
        print(f"ERROR: Script not found: {script_p}", file=sys.stderr)
        return 2
    script_txt = script_p.read_text(encoding="utf-8")

    sources_txt = None
    if args.sources:
        sp = Path(args.sources)
        if not sp.is_file():
            print(f"ERROR: Sources file not found: {sp}", file=sys.stderr)
            return 2
        sources_txt = sp.read_text(encoding="utf-8")

    errs = lint_script_text(script_txt, sources_text=sources_txt)
    if errs:
        print("SCRIPT LINT FAILED:")
        for e in errs:
            print(" -", e)
        return 1
    stats = estimate_runtime_stats(script_txt, wpm=args.wpm)
    if args.wpm is not None:
        rt_str = f"~{_fmt_mmss(stats['estimated_runtime_s'])} @ {int(stats['wpm'])} WPM"
    else:
        rt_str = f"~{_fmt_mmss(stats['estimated_runtime_fast_s'])}-{_fmt_mmss(stats['estimated_runtime_slow_s'])} @ 108-120 WPM"
    print(
        f"SCRIPT LINT PASSED: 0 error(s) | {stats['spoken_words']} words ({rt_str}) | "
        f"Suggested unique plates: {stats['suggested_plates_min']}-{stats['suggested_plates_target']}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
