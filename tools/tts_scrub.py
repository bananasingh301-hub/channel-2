#!/usr/bin/env python3
"""
tts_scrub.py - Convert a fact-accurate geopolitics script into TTS-safe spoken text.

Channel 2 keeps exact dates, numbers, symbols ($50B, 14%, F-35, NATO, UN) in script.txt
so on-screen cards/subtitles stay authoritative, while generating script_tts.txt with
spoken expansions for clean voice synthesis.

Strips production cue tags like [ARTICLE: ...], [MAP: ...], [CAST: ...], [STYLE: ...]
(plus defensive stripping of banned [CLIP: ...] cues) so TTS never reads directions aloud.

CLI:
  python tools/tts_scrub.py projects/<slug>/script.txt --out projects/<slug>/script_tts.txt
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

CUE_PREFIX_RE = re.compile(r"\[(?:CLIP|ARTICLE|MAP|HYPERFRAME|MOTION|CAST|STYLE|CARD|SFX|PAUSE|VISUAL\s*GAG|GAG)\s*:", re.IGNORECASE)


def _strip_visual_cues(line: str) -> str:
    """Remove visual cue tags even when they contain nested brackets like bbox=[60,-5,135,45]."""
    out: list[str] = []
    pos = 0
    while pos < len(line):
        m = CUE_PREFIX_RE.search(line, pos)
        if not m:
            out.append(line[pos:])
            break
        out.append(line[pos:m.start()])
        depth = 0
        end = m.start()
        while end < len(line):
            ch = line[end]
            if ch == "[":
                depth += 1
            elif ch == "]":
                depth -= 1
                if depth == 0:
                    end += 1
                    break
            end += 1
        pos = end
    return "".join(out)


SCALE_WORDS = {"B": "billion", "M": "million", "K": "thousand", "T": "trillion"}
ACRONYMS = {
    "NATO": "Nay-toe",
    "BRICS": "bricks",
    "ISRO": "Is-roh",
    "DRDO": "D R D O",
    "FTA": "F T A",
    "IMF": "I M F",
    "GDP": "G D P",
    "RBI": "R B I",
    "MEA": "M E A",
    "LOC": "L O C",
    "LAC": "L A C",
    "G20": "G twenty",
    "UN": "U N",
    "US": "U S",
    "USA": "U S A",
    "UK": "U K",
    "EU": "E U",
    "UAE": "U A E",
    "PoK": "P O K",
    "POK": "P O K",
    "G7": "G 7",
    "IAF": "I A F",
    "CSIS": "C S I S",
    "PIB": "P I B",
}


def scrub_for_tts(text: str) -> str:
    out_lines: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        # Preserve [HOST] / [VOICE: ...] lines as spoken body without visual cue brackets (handles nested [...])
        line = _strip_visual_cues(line).strip()
        if not line:
            continue
        # Keep [HOST] / [VOICE: ...] / [CHARACTER: ...] speaker tags intact, scrub only spoken text
        prefix = ""
        m = re.match(r"^(\[(?:HOST|VOICE|CHARACTER|CHAR)[^\]]*\])(\s*)", line, re.IGNORECASE)
        if m:
            prefix = m.group(1) + (" " if m.group(2) else "")
            line = line[m.end():]

        # Currency + scale: $50B / $50 billion / $1,200M / €500 / £200M / ¥10B / ₹50 crore
        line = re.sub(
            r"\$\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*(billion|million|thousand|trillion|crore|lakh)\b",
            r"\1 \2 dollars",
            line,
            flags=re.IGNORECASE,
        )
        line = re.sub(
            r"\$\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*([BMKT])\b",
            lambda x: f"{x.group(1)} {SCALE_WORDS[x.group(2).upper()]} dollars",
            line,
            flags=re.IGNORECASE,
        )
        line = re.sub(r"\$\s*(\d+(?:,\d{3})*(?:\.\d+)?)", r"\1 dollars", line)
        line = re.sub(
            r"€\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*(billion|million|thousand|trillion|crore|lakh)\b",
            r"\1 \2 euros",
            line,
            flags=re.IGNORECASE,
        )
        line = re.sub(
            r"€\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*([BMKT])\b",
            lambda x: f"{x.group(1)} {SCALE_WORDS[x.group(2).upper()]} euros",
            line,
            flags=re.IGNORECASE,
        )
        line = re.sub(r"€\s*(\d+(?:,\d{3})*(?:\.\d+)?)", r"\1 euros", line)
        line = re.sub(
            r"£\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*([BMKT])\b",
            lambda x: f"{x.group(1)} {SCALE_WORDS[x.group(2).upper()]} pounds",
            line,
            flags=re.IGNORECASE,
        )
        line = re.sub(r"£\s*(\d+(?:,\d{3})*(?:\.\d+)?)", r"\1 pounds", line)
        line = re.sub(
            r"¥\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*([BMKT])\b",
            lambda x: f"{x.group(1)} {SCALE_WORDS[x.group(2).upper()]} yen",
            line,
            flags=re.IGNORECASE,
        )
        line = re.sub(r"¥\s*(\d+(?:,\d{3})*(?:\.\d+)?)", r"\1 yen", line)
        line = re.sub(
            r"₹\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*([BMKT])\b",
            lambda x: f"{x.group(1)} {SCALE_WORDS[x.group(2).upper()]} rupees",
            line,
            flags=re.IGNORECASE,
        )
        line = re.sub(r"₹\s*(\d+(?:,\d{3})*(?:\.\d+)?)\s*(crore|lakh)\b", r"\1 \2 rupees", line, flags=re.IGNORECASE)
        line = re.sub(r"₹\s*(\d+(?:,\d{3})*(?:\.\d+)?)", r"\1 rupees", line)
        line = re.sub(r"(\d+(?:\.\d+)?)\s*%", r"\1 percent", line)

        # Year/number ranges: 1987–2026 -> 1987 to 2026
        line = re.sub(r"(\d{4})\s*[–—-]\s*(\d{4})", r"\1 to \2", line)

        # Em/en dashes -> clean spoken comma pause
        line = line.replace("—", ", ").replace("–", ", ")
        line = line.replace("&", " and ")
        line = re.sub(r"\bkm/h\b", "kilometers per hour", line, flags=re.IGNORECASE)
        line = re.sub(r"\band/or\b", "and or", line, flags=re.IGNORECASE)
        line = re.sub(r"(?<=\w)/(?=\w)", " and ", line)

        # Gentle acronym spacing for better pronunciation
        for acr, spoken in ACRONYMS.items():
            line = re.sub(rf"\b{re.escape(acr)}\b", spoken, line)

        line = re.sub(r"\s{2,}", " ", line).strip()
        if line:
            out_lines.append(f"{prefix}{line}")
    return "\n".join(out_lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Convert Channel 2 script.txt to TTS-safe spoken text")
    ap.add_argument("script_path", help="Path to script.txt")
    ap.add_argument("--out", required=True, help="Output path for script_tts.txt")
    args = ap.parse_args()

    src = Path(args.script_path).read_text(encoding="utf-8")
    scrubbed = scrub_for_tts(src)
    outp = Path(args.out)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(scrubbed, encoding="utf-8")
    print(f"Wrote TTS-safe script -> {outp} ({len(scrubbed.split())} tokens)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
