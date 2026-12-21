#!/usr/bin/env python3
"""
audit_channel2.py - Automated repository self-audit for Channel 2 (E:\\channel 2).

Verifies:
  1. Zero Python syntax errors across all Channel 2 *.py files (excludes reference/).
  2. All CLI tools respond cleanly to --help.
  3. Zero leaked Channel 1 DSLR/sprite/headless-body rules inside Channel 2 docs/skills.
  4. Required GeoJSON map data, cast manifest, and core skills exist.
"""
from __future__ import annotations

import py_compile
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAILS: list[str] = []

REQUIRED_FILES = [
    "GEMINI.md",
    "README.md",
    "voice_style.md",
    "visual_style.md",
    "motion_design/tokens.css",
    "motion_design/assets/grain_tile.png",
    "channels_radar.json",
    "covered_topics.md",
    "data/world_countries_ind_10m.geojson",
    "engine/render_geo.py",
    "engine/map_engine.py",
    "engine/india_map.py",
    "engine/render_continuous.py",
    "engine/cast_manager.py",
    "engine/article_clip.py",
    "tools/news_radar.py",
    "tools/tts_scrub.py",
    "tools/anchor_words.py",
    ".agents/skills/geo-topic-radar/scripts/competitor_radar.py",
    ".agents/skills/geo-video-producer/SKILL.md",
    ".agents/skills/geo-shot-list-gatekeeper/SKILL.md",
    ".agents/plugins/geo-qa/agents/fact-script-director.md",
    ".agents/plugins/geo-qa/agents/visual-qa-director.md",
]
for rel in REQUIRED_FILES:
    if not (ROOT / rel).is_file():
        FAILS.append(f"[MISSING] {rel}")

# Ensure Channel 1 bloat rules do NOT leak into Channel 2 active docs/skills
FORBIDDEN_IN_CH2_DOCS = [
    r"Photorealistic DSLR wide-angle photograph",
    r"4x4 head sheets",
    r"neck_uv collar",
    r"curiousmotions",
    r"Barbarik",
    r"honeybee_drone_eviction",
]
doc_files = [
    ROOT / "GEMINI.md",
    ROOT / "README.md",
    ROOT / "voice_style.md",
    ROOT / "visual_style.md",
    ROOT / "covered_topics.md",
    *list((ROOT / ".agents").rglob("*.md")),
]
for f in doc_files:
    if not f.is_file():
        continue
    txt = f.read_text(encoding="utf-8", errors="ignore")
    for pat in FORBIDDEN_IN_CH2_DOCS:
        if re.search(pat, txt, re.IGNORECASE):
            FAILS.append(f"[CH1 LEAK] {f.relative_to(ROOT)} matched '{pat}'")

# Syntax check every Channel 2 Python file (skip reference/)
for pyf in sorted(ROOT.rglob("*.py")):
    if "reference" in pyf.parts:
        continue
    try:
        py_compile.compile(str(pyf), doraise=True)
    except py_compile.PyCompileError as exc:
        FAILS.append(f"[SYNTAX ERROR] {pyf.relative_to(ROOT)}: {exc}")

# CLI --help smoke checks
SMOKE_CLIS = [
    ".agents/skills/geo-topic-radar/scripts/competitor_radar.py",
    "tools/news_radar.py",
    "tools/tts_scrub.py",
    "tools/merge_vo.py",
    "tools/run_whisper.py",
    "tools/anchor_words.py",
    "tools/watermark_remover.py",
    "engine/map_engine.py",
    "engine/india_map.py",
    "engine/render_continuous.py",
    "engine/cast_manager.py",
    "engine/article_clip.py",
    "engine/render_geo.py",
    "engine/build_subtitles.py",
    "engine/chroma.py",
    "engine/qa_sheets.py",
    "engine/asset_qc.py",
    "engine/spatial_engine.py",
    ".agents/skills/geo-audio-designer/scripts/mix_audio.py",
    ".agents/skills/geo-audio-designer/scripts/index_library.py",
]
for rel in SMOKE_CLIS:
    p = ROOT / rel
    if not p.is_file():
        FAILS.append(f"[MISSING CLI] {rel}")
        continue
    res = subprocess.run([sys.executable, str(p), "--help"], capture_output=True, text=True)
    if res.returncode != 0:
        lines = (res.stderr or res.stdout).strip().splitlines()
        FAILS.append(f"[CLI FAIL] {rel}: {lines[-1] if lines else f'exit {res.returncode}'}")

if FAILS:
    print("CHANNEL 2 AUDIT FAILED:")
    for item in FAILS:
        print(" -", item)
    sys.exit(1)

print(f"CHANNEL 2 AUDIT PASSED: 0 missing files, 0 Channel 1 rule leaks, 0 syntax errors, all {len(SMOKE_CLIS)} CLI tools OK.")
