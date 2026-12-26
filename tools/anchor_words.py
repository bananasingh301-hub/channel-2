#!/usr/bin/env python3
"""
anchor_words.py - Word-anchored timing resolver for Channel 2 blueprints & SFX cues.

Reads an aligned `words.json` (from `engine/animlib.py align-words`) and resolves
declarative word triggers anywhere inside a JSON blueprint (`scenes`, `highlights`,
`pins`, `routes`, `morphs`, `sfx_cues`, etc.):

  - `"at_word": "1987"`            -> sets `"at"` (or `"start"` if object has no `"at"` and is a scene)
  - `"at_phrase": "eight tankers"` -> sets `"at"` to first word's `start`
  - `"end_word": "bill"`           -> sets `"end"` to matched word's `end`
  - `"offset_s": -0.08`            -> optional fine timing offset in seconds (e.g. anticipate cut by 80ms)
  - `"after_s": 1.2`               -> optional minimum timestamp floor

Pass `--strict` to exit non-zero if any anchor fails to match (recommended in production).

Usage:
  python tools/anchor_words.py projects/<slug>/geo_blueprint.json projects/<slug>/words.json \
      --out projects/<slug>/geo_blueprint_timed.json --strict
"""
from __future__ import annotations

import argparse
import copy
import json
import re
import sys
from pathlib import Path
from typing import Any

_NORM_RE = re.compile(r"[^a-z0-9\u0900-\u0963\u0966-\u097f₹$%]+")


def _norm(s: str) -> str:
    return _NORM_RE.sub("", str(s or "").strip().lower())


def load_words(path: Path | str) -> list[dict[str, Any]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    raw = data.get("words", data) if isinstance(data, dict) else data
    out = []
    for w in raw:
        tok = str(w.get("word") or w.get("text") or "").strip()
        if not tok:
            continue
        out.append({
            "word": tok,
            "norm": _norm(tok),
            "start": float(w.get("start", w.get("t0", 0.0))),
            "end": float(w.get("end", w.get("t1", 0.0))),
            "speaker": w.get("speaker", "host"),
        })
    return out


def find_phrase(
    words: list[dict[str, Any]],
    phrase: str,
    start_idx: int = 0,
    after_s: float | None = None,
) -> tuple[int, int] | None:
    """Return (first_idx, last_idx) matching phrase sequentially from start_idx."""
    target = [_norm(t) for t in re.split(r"\s+", phrase.strip()) if _norm(t)]
    if not target or not words:
        return None
    n = len(target)
    for i in range(max(0, start_idx), len(words) - n + 1):
        if after_s is not None and words[i]["start"] < after_s - 1e-4:
            continue
        if all((words[i + k].get("norm") or _norm(words[i + k].get("word", ""))) == target[k] for k in range(n)):
            return (i, i + n - 1)
    for i in range(0, min(max(0, start_idx), len(words) - n + 1)):
        if after_s is not None and words[i]["start"] < after_s - 1e-4:
            continue
        if all((words[i + k].get("norm") or _norm(words[i + k].get("word", ""))) == target[k] for k in range(n)):
            return (i, i + n - 1)
    return None


def resolve_anchors(bp: dict[str, Any], words: list[dict[str, Any]]) -> tuple[dict[str, Any], list[str]]:
    """Resolve at_word / at_phrase / end_word anchors throughout bp. Returns (resolved_bp, warnings)."""
    out = copy.deepcopy(bp)
    warnings: list[str] = []
    state = {"cursor": 0}

    def _walk(node: Any, is_scene: bool = False) -> None:
        if isinstance(node, list):
            for item in node:
                _walk(item, is_scene=False)
            return
        if not isinstance(node, dict):
            return

        offset = float(node.get("offset_s", 0.0) or 0.0)
        after_s = float(node["after_s"]) if node.get("after_s") is not None else None
        phrase = node.get("at_phrase") or node.get("at_word")
        if phrase:
            hit = find_phrase(words, str(phrase), start_idx=state["cursor"], after_s=after_s)
            if hit:
                t_start = max(0.0, round(words[hit[0]]["start"] + offset, 3))
                target_key = "start" if (is_scene or "start" in node) else "at"
                node[target_key] = t_start
                node["_resolved_word"] = words[hit[0]]["word"]
                state["cursor"] = hit[0]
            else:
                warnings.append(f"Unmatched anchor '{phrase}' (id={node.get('id', '?')})")

        end_phrase = node.get("end_phrase") or node.get("end_word")
        if end_phrase:
            hit_e = find_phrase(words, str(end_phrase), start_idx=state["cursor"], after_s=after_s)
            if hit_e:
                node["end"] = max(0.0, round(words[hit_e[1]]["end"] + offset, 3))
                state["cursor"] = max(state["cursor"], hit_e[1])
            else:
                warnings.append(f"Unmatched end_word '{end_phrase}' (id={node.get('id', '?')})")

        for k, v in list(node.items()):
            if k == "scenes" and isinstance(v, list):
                for sc in v:
                    _walk(sc, is_scene=True)
            elif isinstance(v, (dict, list)):
                _walk(v, is_scene=False)

    _walk(out, is_scene=False)
    return out, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description="Resolve at_word / at_phrase / end_word anchors using aligned words.json.")
    ap.add_argument("blueprint", help="Input geo_blueprint.json")
    ap.add_argument("words_json", help="Aligned words.json")
    ap.add_argument("--out", required=True, help="Output timed blueprint JSON")
    ap.add_argument("--strict", action="store_true", help="Exit non-zero if any anchor fails to match")
    args = ap.parse_args()

    bp = json.loads(Path(args.blueprint).read_text(encoding="utf-8"))
    words = load_words(args.words_json)
    resolved, warnings = resolve_anchors(bp, words)

    out_p = Path(args.out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(resolved, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Resolved word anchors ({len(words)} words, {len(warnings)} warning(s)) -> {out_p}")
    for w in warnings:
        print(f"  WARN: {w}", file=sys.stderr if args.strict else sys.stdout)
    if args.strict and warnings:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
