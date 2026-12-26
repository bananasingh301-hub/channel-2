#!/usr/bin/env python3
"""
strip_for_flow.py - Generate a visuals-only script (script_for_flow.txt) for Google Flow.

Reads a master Channel 2 script.txt (which keeps 100% of spoken narration for Finn TTS)
and removes every spoken line covered by:
  - [MAP: ...]         (animated India-sovereign maps via india_map.py / map_engine.py)
  - [HYPERFRAME: ...]  (HyperFrames motion graphics / motion_cards / render_continuous.py)
  - [MOTION: ...]      (alias for HyperFrames / motion graphics)
  - [ARTICLE: ...]     (real Playwright article screenshots via article_clip.py)

Outputs:
  1. script_for_flow.txt       - Clean spoken lines ONLY for beats that need Google Flow visuals.
  2. special_visuals_map.json  - Optional log of all removed map / hyperframe / article lines for Phase 2.

Usage:
  python tools/strip_for_flow.py projects/<slug>/script.txt --out projects/<slug>/script_for_flow.txt
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SPECIAL_CUE_RE = re.compile(
    r"^\s*\[(MAP|HYPERFRAME|MOTION|ARTICLE)\s*:(.*)\]\s*$",
    re.IGNORECASE,
)
INLINE_SPECIAL_RE = re.compile(
    r"\[(MAP|HYPERFRAME|MOTION|ARTICLE)\s*:[^\]]+\]",
    re.IGNORECASE,
)
ANY_TAG_RE = re.compile(r"\[[^\]]+\]")


def _normalize_kind(raw_kind: str) -> str:
    kind = raw_kind.upper()
    return "HYPERFRAME" if kind == "MOTION" else kind


def strip_script_for_flow(script_text: str) -> tuple[str, list[dict]]:
    """Return (clean_flow_script, special_visual_entries).

    Rules:
      - One or more consecutive standalone [MAP: ...], [HYPERFRAME: ...], [MOTION: ...],
        or [ARTICLE: ...] lines (including cue lines accompanied only by [HOST]/[VOICE:...])
        claim the immediately following spoken line so it is omitted from script_for_flow.txt
        and every cue is logged in special_visual_entries.
      - A spoken line containing one or more inline [MAP: ...], [HYPERFRAME: ...],
        [MOTION: ...], or [ARTICLE: ...] tags is also omitted from script_for_flow.txt and
        every pending/inline cue is logged in order.
      - Any trailing standalone cues at EOF with no following spoken line are preserved in
        special_visual_entries with an empty spoken_line rather than silently dropped.
      - All other spoken lines have [HOST] / bracket tags stripped and are kept in order.
    """
    flow_lines: list[str] = []
    special_entries: list[dict] = []
    pending_cues: list[tuple[str, str, int]] = []

    for lineno, raw in enumerate((script_text or "").splitlines(), start=1):
        s = raw.strip()
        if not s or s.startswith("#"):
            continue

        m_cue = SPECIAL_CUE_RE.match(s)
        if m_cue:
            cue_kind = _normalize_kind(m_cue.group(1))
            cue_detail = m_cue.group(2).strip()
            pending_cues.append((cue_kind, f"[{cue_kind}: {cue_detail}]", lineno))
            continue

        inline_matches = list(INLINE_SPECIAL_RE.finditer(s))
        spoken_clean = re.sub(r"\s+", " ", ANY_TAG_RE.sub("", s)).strip()
        if not spoken_clean:
            for m_inline in inline_matches:
                cue_kind = _normalize_kind(m_inline.group(1))
                pending_cues.append((cue_kind, m_inline.group(0), lineno))
            continue

        if pending_cues or inline_matches:
            for cue_kind, cue_text, cue_lineno in pending_cues:
                special_entries.append({
                    "line": lineno,
                    "cue_line": cue_lineno,
                    "kind": cue_kind,
                    "cue": cue_text,
                    "spoken_line": spoken_clean,
                })
            pending_cues.clear()

            for m_inline in inline_matches:
                cue_kind = _normalize_kind(m_inline.group(1))
                special_entries.append({
                    "line": lineno,
                    "kind": cue_kind,
                    "cue": m_inline.group(0),
                    "spoken_line": spoken_clean,
                })
            continue

        flow_lines.append(spoken_clean)

    for cue_kind, cue_text, cue_lineno in pending_cues:
        special_entries.append({
            "line": None,
            "cue_line": cue_lineno,
            "kind": cue_kind,
            "cue": cue_text,
            "spoken_line": "",
        })

    return "\n".join(flow_lines) + ("\n" if flow_lines else ""), special_entries


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Strip [MAP:], [HYPERFRAME:], and [ARTICLE:] lines from script.txt for Google Flow"
    )
    ap.add_argument("script", help="Path to projects/<slug>/script.txt")
    ap.add_argument("--out", required=True, help="Output path for script_for_flow.txt")
    ap.add_argument(
        "--manifest",
        default=None,
        help="Optional JSON path to save stripped map/hyperframe/article line mapping for Phase 2",
    )
    args = ap.parse_args()

    src = Path(args.script)
    if not src.is_file():
        raise SystemExit(f"Script not found: {src}")

    flow_txt, entries = strip_script_for_flow(src.read_text(encoding="utf-8"))
    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(flow_txt, encoding="utf-8")

    if args.manifest:
        man_p = Path(args.manifest)
        man_p.parent.mkdir(parents=True, exist_ok=True)
        man_p.write_text(json.dumps(entries, indent=2, ensure_ascii=False), encoding="utf-8")

    kept = len([ln for ln in flow_txt.splitlines() if ln.strip()])
    print(
        f"FLOW SCRIPT READY: {kept} visual line(s) kept in {out_p} | "
        f"{len(entries)} special line(s) stripped (MAP/HYPERFRAME/ARTICLE)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
