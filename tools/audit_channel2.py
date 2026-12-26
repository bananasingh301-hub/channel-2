#!/usr/bin/env python3
"""
audit_channel2.py - Automated repository self-audit for Channel 2 (Colored 2D Ink Explainer).

Verifies:
  1. All required docs, permanent narrator cast manifest, schemas, QA plugin/agents, data, and engine files exist.
  2. Critical JSON configs parse cleanly.
  3. Zero Channel 1 leaks, retired sprite-sheet rules, or hardcoded E:\\channel 2 paths in active docs/skills.
  4. Canonical doc & code invariants (Colored 2D Ink, permanent narrator, 2s/4s pacing, India sovereignty, Gear 4 audio guard) never regress.
  5. India map sovereignty verified mathematically via india_map.verify_india_sovereignty().
  6. Syntax-checks all Channel 2 *.py files and runs --help smoke checks on every CLI tool.
"""
from __future__ import annotations

import json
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
    "docs/SCHEMAS.md",
    "cast/narrator/cast_manifest.json",
    "motion_design/tokens.css",
    "motion_design/assets/grain_tile.png",
    "channels_radar.json",
    "covered_topics.md",
    "data/world_countries_ind_10m.geojson",
    "audio_library/manifest.json",
    "engine/render_geo.py",
    "engine/map_engine.py",
    "engine/india_map.py",
    "engine/render_continuous.py",
    "engine/cast_manager.py",
    "engine/article_clip.py",
    "engine/asset_qc.py",
    "tools/news_radar.py",
    "tools/lint_script.py",
    "tools/tts_scrub.py",
    "tools/strip_for_flow.py",
    "tools/anchor_words.py",
    ".agents/skills/geo-topic-radar/scripts/competitor_radar.py",
    ".agents/skills/geo-video-producer/SKILL.md",
    ".agents/plugins/geo-qa/plugin.json",
    ".agents/plugins/geo-qa/agents/fact-script-director.md",
    ".agents/plugins/geo-qa/agents/asset-qc-director.md",
    ".agents/plugins/geo-qa/agents/visual-qa-director.md",
]
for rel in REQUIRED_FILES:
    if not (ROOT / rel).is_file():
        FAILS.append(f"[MISSING] {rel}")

for rel_json in (
    "channels_radar.json",
    "audio_library/manifest.json",
    "cast/narrator/cast_manifest.json",
    ".agents/plugins/geo-qa/plugin.json",
):
    p = ROOT / rel_json
    if p.is_file():
        try:
            json.loads(p.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            FAILS.append(f"[INVALID JSON] {rel_json}: {exc}")

FORBIDDEN_IN_CH2_DOCS = [
    r"4x4 head sheets",
    r"neck_uv collar",
    r"curiousmotions",
    r"Barbarik",
    r"honeybee_drone_eviction",
    r"SPRITE_SHEET",
    r"E:\\channel 2",
    r"reference/change-/",
    r"scraper/scraper_agent\.py",
]
doc_files = [
    ROOT / "GEMINI.md",
    ROOT / "README.md",
    ROOT / "voice_style.md",
    ROOT / "visual_style.md",
    ROOT / "docs" / "SCHEMAS.md",
    ROOT / "covered_topics.md",
    ROOT / "motion_design" / "README.md",
    *list((ROOT / ".agents").rglob("*.md")),
    *list((ROOT / ".agents").rglob("*.json")),
]
for f in doc_files:
    if not f.is_file():
        continue
    txt = f.read_text(encoding="utf-8", errors="ignore")
    for pat in FORBIDDEN_IN_CH2_DOCS:
        if re.search(pat, txt, re.IGNORECASE):
            FAILS.append(f"[DOC LEAK] {f.relative_to(ROOT)} matched '{pat}'")

REQUIRED_DOCS_SYMBOLS = {
    "GEMINI.md": ["world_countries_ind_10m.geojson", "strip_for_flow.py", "audio_library/", "asset-qc-director", "lint_script.py", "motion_cards.py", "render_continuous.py"],
    "visual_style.md": ["Colored 2D Ink", "2.0s", "4.0s", "focus_target", "red_bar_slit", "top-right", "grain_tile.png", "HARD BAN"],
    ".agents/plugins/geo-qa/agents/fact-script-director.md": ["TWO_SOURCE_ACCURACY", "ZERO_CLIP_ZERO_DEEPFAKE", "VERDICT: APPROVED"],
    ".agents/plugins/geo-qa/agents/asset-qc-director.md": ["qc_plates.png", "qc_cutouts.png", "ASSET_QC_VERDICT: APPROVED"],
    ".agents/plugins/geo-qa/agents/visual-qa-director.md": ["VISUAL_CONSISTENCY_AND_CLEAN_PLATES", "MANDATORY_2S_4S_PACING_AND_MOTION_GRAPHICS", "NO_LEADER_CLIPS_NO_AI_LOOP_AND_ARTICLE_CAP", "INDIA_MAP_SOVEREIGNTY_AND_QUALITY", "SUBTITLES_AND_AUDIO", "VERDICT: APPROVED"],
}
for rel, syms in REQUIRED_DOCS_SYMBOLS.items():
    p = ROOT / rel
    if p.is_file():
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for sym in syms:
            if sym not in txt:
                FAILS.append(f"[DOC REGRESSION] {rel} missing required symbol '{sym}'")

REQUIRED_CODE_SYMBOLS = {
    "engine/asset_qc.py": ["import math", "qc_plates.png", "qc_cutouts.png", "detect_cropped_bottom"],
    "engine/cast_manager.py": ["NARRATOR_CAST_DIR", "Colored 2D ink explainer", "resolve_pose_path", "lock_acting_variant"],
    "engine/render_geo.py": ["validate_blueprint", "_eval_camera", "_apply_transition", "_dispatch_fx", "pose_cycle", "render_completed", "blank_grid_cutouts", "disabled in v2"],
    "tools/strip_for_flow.py": ["strip_script_for_flow", "HYPERFRAME", "ARTICLE", "MAP"],
    "engine/india_map.py": ["verify_india_sovereignty", "build_map_svg_bundle", "MUST_BE_INDIA", '"ink"'],
    ".agents/skills/geo-audio-designer/scripts/mix_audio.py": ["validate_gear4_sfx", "TARGET_TP = -1.5"],
}
for rel, syms in REQUIRED_CODE_SYMBOLS.items():
    p = ROOT / rel
    if p.is_file():
        txt = p.read_text(encoding="utf-8", errors="ignore")
        for sym in syms:
            if sym not in txt:
                FAILS.append(f"[CODE REGRESSION] {rel} missing required symbol '{sym}'")

sys.path.insert(0, str(ROOT / "engine"))
try:
    import india_map  # noqa: E402
    sov = india_map.verify_india_sovereignty()
    if not sov.get("ok"):
        FAILS.append(f"[SOVEREIGNTY FAIL] india_map.verify_india_sovereignty() missing: {sov.get('missing')}")
except Exception as exc:
    FAILS.append(f"[SOVEREIGNTY ERROR] {exc}")

for pyf in sorted(ROOT.rglob("*.py")):
    if "reference" in pyf.parts:
        continue
    try:
        py_compile.compile(str(pyf), doraise=True)
    except py_compile.PyCompileError as exc:
        FAILS.append(f"[SYNTAX ERROR] {pyf.relative_to(ROOT)}: {exc}")

SMOKE_CLIS = [
    ".agents/skills/geo-topic-radar/scripts/competitor_radar.py",
    "tools/news_radar.py",
    "tools/lint_script.py",
    "tools/tts_scrub.py",
    "tools/strip_for_flow.py",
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

print(f"CHANNEL 2 AUDIT PASSED: 0 missing files, 0 leaks, 0 regressions, India map sovereignty verified, 0 syntax errors, all {len(SMOKE_CLIS)} CLI tools OK.")
