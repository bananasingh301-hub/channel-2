#!/usr/bin/env python3
"""
lint_script.py - Programmatic Script & Sources Quality Gate for Channel 2 (Hinglish / Elio).

Enforces Channel 2's hard voice_style.md & GEMINI.md rules before SCRIPT_GATE:
  1. Anti-Fact-Dump Rule: max 1 number/date per spoken sentence (rejects wire-ticker cramming).
     Exempts weapon/platform designations (e.g., S-400, F-35, Kh-101, J-10CE) and consecutive fiscal years (e.g., 2024-25).
  2. Zero-Clip / Zero-Cliche Ban: rejects [CLIP:] cues, "Imagine..." openers, greeting fluff,
     lazy meta-signposting ("asli twist yeh..."), TV-anchor/detective drama ("suraag jodte hain"),
     and announcing "confirmed fact" / "unverified claim" labels.
     ("Sochiye..." is allowed for comparisons only — audited by QA.)
  3. Special-Visual Caps: runtime-scaled word caps for [MAP:], [HYPERFRAME:], and [ARTICLE:],
     plus max 2 of the 3 cue types in 60s Shorts (<= 200 spoken words).
  4. Non-Blocking Warnings: warns on sequential "pehla, doosra, teesra" listicle markers without failing.
  5. 2-Source Accuracy Gate: when --sources is provided, requires >= 2 independent https:// URLs
     (or >= 1 primary official government/UN/agency URL).
  6. Runtime & Plate Budget Estimator: computes spoken word count, estimated runtime range
     at Elio's natural conversational 175-205 WPM (~189 WPM measured avg) Hinglish pacing, and recommended unique plate count.

CLI:
  python tools/lint_script.py projects/<slug>/script.txt --sources projects/<slug>/sources.md
"""
from __future__ import annotations

import argparse
import re
from urllib.parse import urlparse
import sys
from pathlib import Path

# Measured from reference recording poland_russian_drone_elio_narration.wav
# (874 words in 278.12s = 188.6 WPM avg; natural dynamic section range 175.7-204.5 WPM).
WPM_MIN = 175.0
WPM_MAX = 205.0
WPM_MID = 189.0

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
    r"(?:[A-Z]{1,4}|Su|MiG|Il|Tu|Ka|An|Yak|[Kk]h)-(?!(?:1[89]\d{2}|20\d{2})\b)\d{1,4}[A-Za-z0-9]*"
    r"(?:-(?!(?:1[89]\d{2}|20\d{2})\b)\d{1,3}[A-Za-z0-9]*)*\b"
)


def _strip_exempt_number_tokens(sent: str) -> str:
    """Exempt weapon/platform designations (S-400, F-35, Kh-101, J-10CE, C-130J-30) and consecutive fiscal years (2024-25, FY24-25)."""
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
    r"|[$€£¥₹]\s*\d[\d,.]*(?:\s*[BMKTbmkt]\b|\s+(?:billion|million|thousand|trillion|crore|lakh)\b)?"
    r"|\b\d[\d,.]*\s*(?:%|percent|billion|million|thousand|trillion|crore|lakh)\b"
    r"|\b(?:1[89]\d{2}|20\d{2})\b"
    r"|\b\d+(?:\.\d+)?\b)",
    re.IGNORECASE,
)
# Note: "Sochiye..." is allowed for comparisons only (not banned here; audited by QA).
BANNED_OPENER_RE = re.compile(
    r"^\s*(?:hey\s+guys|hello\s+everyone|welcome\s+back|what'?s\s+up|namaskar\s+dosto|dosto\s+aaj|imagine\b)",
    re.IGNORECASE,
)

MELODRAMA_RE = re.compile(
    r"\b(?:"
    r"halchal(?:\s+macha)?|duniya\s+hil\s+gayi|sabke\s+hosh\s+ud\s+gaye|hosh\s+ud\s+gaye|"
    r"khalbhali|bhuchal|beijing\s+se\s+(?:lekar\s+)?washington\s+tak|"
    r"suraag\s+jod\w*|kadiyan\s+jod\w*|parda\s+faash|raaz\s+khul\w*"
    r")\b",
    re.IGNORECASE,
)

LABEL_ANNOUNCE_RE = re.compile(
    r"\b(?:confirmed\s+fact|unverified\s+claim|sirf\s+ek\s+claim)\b",
    re.IGNORECASE,
)

LISTICLE_ORDINAL_RE = re.compile(
    r"\b(pehla|doosra|teesra)\b",
    re.IGNORECASE,
)

SPECIAL_TAG_RE = re.compile(r"^\[(MAP|HYPERFRAME|MOTION|ARTICLE)\s*:", re.IGNORECASE)


def _extract_special_cue_kinds(line: str) -> list[str]:
    """Extract normalized special-visual cue kinds from balanced [...] tags anywhere in a line."""
    kinds: list[str] = []
    pos = 0
    n = len(line)
    while pos < n:
        open_idx = line.find("[", pos)
        if open_idx == -1:
            break
        depth = 0
        close_idx = -1
        for j in range(open_idx, n):
            ch = line[j]
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    close_idx = j
                    break
        if close_idx == -1:
            pos = open_idx + 1
            continue
        tag = line[open_idx : close_idx + 1]
        m_sp = SPECIAL_TAG_RE.match(tag)
        if m_sp:
            rk = m_sp.group(1).upper()
            kinds.append("HYPERFRAME" if rk == "MOTION" else rk)
        pos = close_idx + 1
    return kinds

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
    i = 0
    n = len(line)
    while i < n:
        if line[i] != "[":
            out.append(line[i])
            i += 1
            continue
        depth = 0
        end = -1
        for j in range(i, n):
            if line[j] == "[":
                depth += 1
            elif line[j] == "]":
                depth -= 1
                if depth == 0:
                    end = j
                    break
        if end == -1:
            out.append(line[i])
            i += 1
        else:
            i = end + 1
    return "".join(out)


def estimate_runtime_stats(script_text: str, wpm: float | None = None) -> dict:
    """Estimate spoken word count, runtime range (175-205 WPM, Elio ~189 WPM measured avg), and plate budget."""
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


def lint_script_warnings(script_text: str) -> list[str]:
    """Return non-blocking WARNING strings (never fail the build)."""
    warnings: list[str] = []
    if not (script_text or "").strip():
        return warnings

    spoken_chunks: list[str] = []
    for raw in script_text.splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        cleaned = _strip_balanced_brackets(s).strip()
        if cleaned:
            spoken_chunks.append(cleaned)

    full_spoken = " ".join(spoken_chunks)
    found = sorted({m.lower() for m in LISTICLE_ORDINAL_RE.findall(full_spoken)})
    if len(found) >= 2:
        warnings.append(
            f"Listicle numbering warning ({', '.join(found)}): prefer domino cause-effect transitions over 'pehla, doosra, teesra'."
        )
    return warnings


def lint_script_text(script_text: str, sources_text: str | None = None) -> list[str]:
    """Return list of blocking ERROR strings (empty list == PASS)."""
    errs: list[str] = []
    if not (script_text or "").strip():
        return ["Script is empty."]

    if any(
        re.search(r"\[CLIP\s*:", ln, re.IGNORECASE)
        for ln in script_text.splitlines()
        if not ln.lstrip().startswith("#")
    ):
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
        sentences = [seg.replace("\x00", ".").strip() for seg in re.split(r"(?<=[.!?।])\s+", norm_line) if seg.strip()]
        for sent in sentences:
            nums = NUM_TOKEN_RE.findall(_strip_exempt_number_tokens(sent))
            if len(nums) >= 2:
                errs.append(
                    f"Line {lineno}: Anti-Fact-Dump violation ({len(nums)} numbers/dates in one spoken sentence: {nums}). "
                    "Move extra breakdown onto visual cards and keep spoken voice to 1 headline number per breath."
                )

    # 5. Banned TV-news anchor & detective drama phrases
    for lineno, line in spoken_lines:
        m_mel = MELODRAMA_RE.search(line)
        if m_mel:
            errs.append(
                f"Line {lineno}: Banned anchor/detective drama ('{m_mel.group(0)}') — replace drama with plain facts and domino cause-effect."
            )

    # 6. Never announce "confirmed fact" / "unverified claim" labels — just attribute who thinks what
    for lineno, line in spoken_lines:
        m_lbl = LABEL_ANNOUNCE_RE.search(line)
        if m_lbl:
            errs.append(
                f"Line {lineno}: Announced fact/claim label ('{m_lbl.group(0)}') — do not announce 'confirmed fact' or 'claim'; just say who thinks what."
            )

    # 7. Runtime-scaled conservative special-visual word caps + max-2 cue types in 60s Shorts
    #    (kept tight so cues stay <= 5s/10s/15s even during Elio's slower conversational beats)
    total_spoken_words = sum(len(re.findall(r"\b[\w'-]+\b", l)) for _, l in spoken_lines)
    if total_spoken_words <= 200:
        cap_words = {"MAP": 12, "HYPERFRAME": 12, "ARTICLE": 12}
    elif total_spoken_words <= 900:
        cap_words = {"MAP": 24, "HYPERFRAME": 36, "ARTICLE": 24}
    else:
        cap_words = {"MAP": 48, "HYPERFRAME": 72, "ARTICLE": 48}
    used_words = {"MAP": 0, "HYPERFRAME": 0, "ARTICLE": 0}
    used_types: set[str] = set()
    pending_kinds: list[str] = []
    for raw in script_text.splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        line_kinds = _extract_special_cue_kinds(s)
        for kind in line_kinds:
            used_types.add(kind)
        cleaned_sp = _strip_balanced_brackets(s).strip()
        if not cleaned_sp:
            if line_kinds:
                pending_kinds.extend(line_kinds)
            continue
        if pending_kinds or line_kinds:
            w_cnt = len(re.findall(r"\b[\w'-]+\b", cleaned_sp))
            for kind in dict.fromkeys([*pending_kinds, *line_kinds]):
                used_words[kind] += w_cnt
            pending_kinds.clear()

    if total_spoken_words <= 200 and len(used_types) > 2:
        errs.append(
            f"60s Short special-visual cap exceeded: used all 3 cue types ({', '.join(sorted(used_types))}); "
            "at most 2 of MAP, HYPERFRAME, and ARTICLE are allowed in Shorts."
        )

    for k, used in used_words.items():
        if used > cap_words[k]:
            errs.append(
                f"Special-visual cap exceeded for {k}: {used} spoken words > {cap_words[k]}-word cap (runtime tier: {total_spoken_words} words)."
            )

    if sources_text is not None:
        urls = list(dict.fromkeys(URL_RE.findall(sources_text)))
        def _is_official_url(url: str) -> bool:
            host = (urlparse(url).hostname or "").lower().removeprefix("www.")
            if host in ("un.org", "imf.org", "worldbank.org", "wto.org"):
                return True
            if any(host.endswith("." + d) for d in ("un.org", "imf.org", "worldbank.org", "wto.org")):
                return True
            return bool(re.search(r"(?:^|\.)gov(?:\.[a-z]{2})?$", host) or re.search(r"(?:^|\.)nic\.in$", host))

        has_official = any(_is_official_url(u) for u in urls)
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
    ap = argparse.ArgumentParser(description="Channel 2 Programmatic Script & Sources Linter (Hinglish / Elio)")
    ap.add_argument("script", help="Path to projects/<slug>/script.txt")
    ap.add_argument("--sources", default=None, help="Optional path to projects/<slug>/sources.md for 2-source check")
    ap.add_argument("--wpm", type=float, default=None, help="Optional single WPM override (default reports 175-205 WPM (Elio ~189 WPM measured avg) range)")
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
    warnings = lint_script_warnings(script_txt)
    if errs:
        print("SCRIPT LINT FAILED:")
        for e in errs:
            print(" -", e)
        if warnings:
            print("WARNINGS:")
            for w in warnings:
                print(" !", w)
        return 1
    stats = estimate_runtime_stats(script_txt, wpm=args.wpm)
    if args.wpm is not None:
        rt_str = f"~{_fmt_mmss(stats['estimated_runtime_s'])} @ {int(stats['wpm'])} WPM"
    else:
        rt_str = f"~{_fmt_mmss(stats['estimated_runtime_fast_s'])}-{_fmt_mmss(stats['estimated_runtime_slow_s'])} @ 175-205 WPM (Elio ~189 WPM measured avg)"
    print(
        f"SCRIPT LINT PASSED: 0 error(s) | {len(warnings)} warning(s) | {stats['spoken_words']} words ({rt_str}) | "
        f"Suggested unique plates: {stats['suggested_plates_min']}-{stats['suggested_plates_target']}."
    )
    for w in warnings:
        print(" WARNING:", w)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
