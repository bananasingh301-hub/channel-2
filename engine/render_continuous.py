#!/usr/bin/env python3
"""
render_continuous.py - Modular HyperFrames/GSAP/SVG Continuous Scene Renderer for Channel 2.

IMPORTANT: This engine is built for SPECIFIC high-craft insert clips (NOT necessarily whole videos).
Main episodes are animated picture/cutout explainers (render_geo.py / editor); drop rendered clips
from here straight into specific blueprint slots ("type": "continuous") or composite them cleanly.

Supported templates (5 continuous connectors + 2 editorial templates):
  1. red_bar_slit       - Red slash slices old phrase, widens full-screen, slits open next world.
  2. orb_color_flood    - Pulsing pin/yellow orb expands to iris-reveal warm #fdfae7 editorial card.
  3. portal_rewind      - Dark red-ring portal opens onto speeding year tape (e.g. 2026 -> 1987).
  4. line_to_route      - Horizon underline stretches seamlessly into an India-accurate map arc.
  5. india_map_camera   - Cosine-corrected SVG/GSAP camera glide over world_countries_ind_10m.geojson.
  6. cameo_bubble       - Clean speech/thought bubble for [VOICE:] cameo lines (generic archetypes only!).
  7. quote_vs_calendar  - Old quote/promise receipt contrasted against today's calendar reality.

Key engineering choices (CPU-only safe):
  - 100% offline: uses local extracted GSAP 3.14.2 + local woff2/system fonts + static grain_tile.png.
  - Zero live SVG <feTurbulence> or heavy <feGaussianBlur> filters.
  - Fast Playwright Chromium capture via JPEG q=92 piped straight to FFmpeg (image2pipe mjpeg -> h264).
  - Content-addressed per-scene/sequence chunk caching (--cache-dir) for fast iterative edits.
  - Built-in validator blocking leader clips, lt-* lower-thirds, missing sources, style1/3 mixing, Gear 4 gags.

CLI:
  python engine/render_continuous.py --list-templates
  python engine/render_continuous.py spec.json --validate-only
  python engine/render_continuous.py spec.json --html-only --out preview.html
  python engine/render_continuous.py spec.json --out insert.mp4
  python engine/render_continuous.py spec.json --out seq.mp4 --chunked --cache-dir .cache_cont
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "engine") not in sys.path:
    sys.path.insert(0, str(ROOT / "engine"))

import india_map  # noqa: E402

ENGINE_VERSION = "1.1.0"
TOKENS_CSS = ROOT / "motion_design" / "tokens.css"
GRAIN_TILE = ROOT / "motion_design" / "assets" / "grain_tile.png"
GSAP_LOCAL = ROOT / "motion_design" / "assets" / "gsap-3.14.2.min.js"
GSAP_VENDOR_JSON = ROOT / "motion_design" / "vendor" / "hyperframes" / "docs" / "public" / "catalog" / "vendor" / "gsap-3.14.2.min.json"
LOCAL_FONTS_DIR = ROOT / "motion_design" / "skills" / "hyperframes" / "assets" / "frame-presets" / "code-editorial" / "fonts"
DEFAULT_CACHE_DIR = ROOT / "motion_design" / ".cache_continuous"

TEMPLATES: dict[str, str] = {
    "red_bar_slit": "Kinetic headline with red slash widening edge-to-edge and clip-path opening into the payoff/next world.",
    "orb_color_flood": "Expanding yellow orb iris-revealing a warm #fdfae7 editorial reveal card.",
    "portal_rewind": "Dark red-ring portal opening onto a speeding horizontal year tape (ARCHIVES rewind).",
    "line_to_route": "Underline/horizon stroke stretching seamlessly into an India-accurate geographic route arc.",
    "india_map_camera": "Smooth cosine-corrected SVG/GSAP camera glide over world_countries_ind_10m.geojson with arcs, pins, and HUD counter.",
    "cameo_bubble": "Clean speech/thought reaction bubble for [VOICE:] cameo lines (generic archetypes/skeptic only; blocked gag mode on Gear 4).",
    "quote_vs_calendar": "Contrasting receipt: old official quote/promise with date stamp vs today's calendar reality.",
}

FORBIDDEN_TEMPLATES_RE = re.compile(r"^(lt([-_/]|$)|lower[-_ /]?third|clip$|leader[-_ /]?(clip|audio|video))", re.IGNORECASE)
FORBIDDEN_LEADER_RE = re.compile(r"(deepfake|real[-_ ]?leader[-_ ]?(clip|audio|video|voice))", re.IGNORECASE)


def _as_strict_int(val: Any) -> int | None:
    if isinstance(val, bool) or val is None:
        return None
    if isinstance(val, int):
        return val
    if isinstance(val, float) and val.is_integer() and math.isfinite(val):
        return int(val)
    if isinstance(val, str):
        try:
            return int(val.strip())
        except ValueError:
            return None
    return None


def _as_finite_float(val: Any) -> float | None:
    if isinstance(val, bool) or val is None:
        return None
    try:
        f = float(val)
    except (TypeError, ValueError):
        return None
    return f if math.isfinite(f) else None


def _speaker_initials(raw: Any) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9\s]", " ", str(raw or "").strip())
    parts = [p for p in cleaned.split() if p]
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    if len(parts) == 1:
        return parts[0][:2].upper()
    return "VS"


def _ffconcat_escape(path: Path) -> str:
    return path.resolve().as_posix().replace("'", "'\\''")


def _file_uri(p: Path) -> str:
    return p.resolve().as_uri()


def _ensure_gsap_local() -> Path:
    if GSAP_LOCAL.is_file() and GSAP_LOCAL.stat().st_size > 10000:
        return GSAP_LOCAL
    if GSAP_VENDOR_JSON.is_file():
        data = json.loads(GSAP_VENDOR_JSON.read_text(encoding="utf-8"))
        GSAP_LOCAL.parent.mkdir(parents=True, exist_ok=True)
        GSAP_LOCAL.write_text(data["text"], encoding="utf-8")
        return GSAP_LOCAL
    raise FileNotFoundError(f"Offline GSAP asset missing at {GSAP_LOCAL} and vendor JSON not found at {GSAP_VENDOR_JSON}")


def _sha256_json(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:20]


def _normalize_beats(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """Accept either multi-beat {'beats': [...]} / {'scenes': [...]} or single-template {'template': ...}."""
    raw_beats = spec.get("beats") or spec.get("scenes")
    if isinstance(raw_beats, list) and raw_beats:
        beats = [dict(b) for b in raw_beats]
    elif spec.get("template"):
        b = dict(spec)
        b.pop("meta", None)
        b.pop("subtitles", None)
        beats = [b]
    else:
        return []

    cursor = 0.0
    out: list[dict[str, Any]] = []
    for i, b in enumerate(beats):
        nb = dict(b)
        nb.setdefault("id", f"b{i + 1:02d}")
        if "start" in nb and "end" in nb:
            t0 = _as_finite_float(nb["start"])
            t1 = _as_finite_float(nb["end"])
            if t0 is None or t1 is None:
                nb["_time_error"] = f"start/end must be finite numbers (got start={nb['start']!r}, end={nb['end']!r})."
                out.append(nb)
                continue
            dur = t1 - t0
        else:
            t0 = _as_finite_float(nb.get("start", cursor))
            dur = _as_finite_float(nb.get("duration_s", 3.5))
            if t0 is None or dur is None:
                nb["_time_error"] = f"start/duration_s must be finite numbers (got start={nb.get('start', cursor)!r}, duration_s={nb.get('duration_s', 3.5)!r})."
                out.append(nb)
                continue
            t1 = t0 + dur
        nb["start"] = round(t0, 3)
        nb["end"] = round(t1, 3)
        nb["duration_s"] = round(dur, 3)
        cursor = max(cursor, t1)
        out.append(nb)
    return out


def validate_spec(spec: dict[str, Any]) -> list[str]:
    """Return blocking error strings (empty list == PASS)."""
    errs: list[str] = []
    if not isinstance(spec, dict):
        return ["Spec must be a JSON object."]

    meta = spec.get("meta") or {}
    size = meta.get("size") if "size" in meta else spec.get("size", [1920, 1080])
    if not isinstance(size, (list, tuple)) or len(size) != 2:
        errs.append(f"Invalid size '{size}' (expected [width, height]).")
    else:
        w = _as_strict_int(size[0])
        h = _as_strict_int(size[1])
        if w is None or h is None:
            errs.append(f"Invalid size dimensions: {size!r}")
        elif w < 160 or h < 120 or w % 2 != 0 or h % 2 != 0:
            errs.append(f"Size {w}x{h} must be even integers >= 160x120 for H.264 yuv420p.")

    fps_raw = meta.get("fps") if "fps" in meta else spec.get("fps", 30)
    fps = _as_strict_int(fps_raw)
    if fps is None or fps <= 0 or fps > 60:
        errs.append(f"Invalid fps '{fps_raw}' (must be integer 1..60).")

    if "runtime_s" in meta and meta["runtime_s"] is not None:
        rt_v = _as_finite_float(meta["runtime_s"])
        if rt_v is None or rt_v <= 0.0:
            errs.append(f"Invalid meta.runtime_s '{meta['runtime_s']}' (must be finite > 0).")

    global_gear_raw = meta.get("gear") if "gear" in meta else spec.get("gear", 2)
    global_gear = _as_strict_int(global_gear_raw)
    if global_gear is None or global_gear not in (1, 2, 3, 4):
        errs.append(f"Invalid gear '{global_gear_raw}' (must be integer 1..4).")
        global_gear = 2

    if "style" in meta and meta["style"] not in ("style1", "style3"):
        errs.append(f"Invalid meta.style '{meta['style']}' (must be 'style1' or 'style3').")
    if "style" in spec and spec["style"] not in ("style1", "style3"):
        errs.append(f"Invalid style '{spec['style']}' (must be 'style1' or 'style3').")

    beats = _normalize_beats(spec)
    if not beats:
        errs.append("No beats/scenes or top-level 'template' found in spec.")
        return errs

    for b in beats:
        bid = str(b.get("id", "?"))
        if "_time_error" in b:
            errs.append(f"[{bid}] {b['_time_error']}")
            continue
        tmpl = str(b.get("template") or b.get("type") or "").strip()
        if not tmpl:
            errs.append(f"[{bid}] Missing 'template'.")
            continue
        if FORBIDDEN_TEMPLATES_RE.search(tmpl):
            errs.append(f"[{bid}] Template '{tmpl}' is disabled — Channel 2 forbids lower-third credit bars and official leader clips.")
            continue
        if tmpl not in TEMPLATES:
            errs.append(f"[{bid}] Unknown template '{tmpl}'. Valid: {', '.join(TEMPLATES.keys())}")
            continue

        t0 = float(b.get("start", 0.0))
        dur = float(b.get("duration_s", 0.0))
        if t0 < 0.0:
            errs.append(f"[{bid}] Negative start time ({t0:.2f}s).")
        if dur <= 0.0:
            errs.append(f"[{bid}] Non-positive duration ({dur:.2f}s).")

        style_raw = b["style"] if "style" in b else (meta.get("style") or spec.get("style") or "style1")
        style = str(style_raw) if style_raw is not None else ""
        if style not in ("style1", "style3"):
            errs.append(f"[{bid}] Invalid style '{style_raw}' (must be 'style1' or 'style3').")

        # Block mixing style1 and style3 inside the same single beat/frame
        for key in ("actor_style", "cutout_style", "overlay_style"):
            if b.get(key) and str(b[key]) != style:
                errs.append(f"[{bid}] Style mismatch: beat is '{style}' but {key} is '{b[key]}'. Never mix style1 and style3 in the same frame.")

        if "transition_origin" in b and b["transition_origin"] is not None:
            orig = b["transition_origin"]
            if not isinstance(orig, (list, tuple)) or len(orig) != 2 or any(_as_finite_float(v) is None for v in orig):
                errs.append(f"[{bid}] transition_origin must be [x, y] finite numbers, got {orig!r}.")

        if "card_anchor" in b and b["card_anchor"] is not None:
            ca = str(b["card_anchor"]).strip().lower()
            if ca not in ("top-right", "bottom-right"):
                errs.append(f"[{bid}] Invalid card_anchor '{b['card_anchor']}' — must be 'top-right' or 'bottom-right' (never center).")

        if tmpl == "quote_vs_calendar":
            if not str(b.get("quote_source") or b.get("source") or "").strip():
                errs.append(f"[{bid}] quote_vs_calendar requires 'quote_source' (or 'source') attribution inside the card.")
            if not str(b.get("quote_text") or "").strip() or not str(b.get("reality_text") or "").strip():
                errs.append(f"[{bid}] quote_vs_calendar requires both 'quote_text' and 'reality_text'.")
        elif tmpl in ("india_map_camera", "line_to_route"):
            bbox = b.get("bbox") or b.get("bbox_start")
            if bbox is not None:
                try:
                    india_map.validate_bbox(bbox)
                except (TypeError, ValueError) as exc:
                    errs.append(f"[{bid}] {exc}")
            for ri, rt in enumerate(b.get("routes") or []):
                if not isinstance(rt, dict):
                    errs.append(f"[{bid}] route[{ri}] must be an object.")
                    continue
                for end_k in ("from", "to"):
                    pt = rt.get(end_k)
                    if pt is not None and (not isinstance(pt, (list, tuple)) or len(pt) < 2 or _as_finite_float(pt[0]) is None or _as_finite_float(pt[1]) is None):
                        errs.append(f"[{bid}] route[{ri}].{end_k} must be [lon, lat] finite numbers.")
            for pi, pin in enumerate(b.get("pins") or []):
                if not isinstance(pin, dict):
                    errs.append(f"[{bid}] pin[{pi}] must be an object.")
                    continue
                if "lon" in pin or "lat" in pin:
                    if _as_finite_float(pin.get("lon")) is None or _as_finite_float(pin.get("lat")) is None:
                        errs.append(f"[{bid}] pin[{pi}] lon/lat must be finite numbers.")
            hud = b.get("hud")
            if isinstance(hud, dict) and "value" in hud and _as_finite_float(hud.get("value")) is None:
                errs.append(f"[{bid}] hud.value must be a finite number, got {hud.get('value')!r}.")
        elif tmpl == "portal_rewind":
            fy = _as_strict_int(b.get("from_year", 2026))
            ty = _as_strict_int(b.get("to_year", 1987))
            if fy is None or ty is None:
                errs.append(f"[{bid}] portal_rewind requires integer from_year and to_year.")
            elif fy == ty:
                errs.append(f"[{bid}] portal_rewind requires from_year != to_year.")
            elif abs(fy - ty) > 120:
                errs.append(f"[{bid}] portal_rewind year span too large ({abs(fy - ty)} > 120).")
        elif tmpl == "cameo_bubble":
            gear_raw = b["gear"] if "gear" in b else global_gear
            gear = _as_strict_int(gear_raw)
            if gear is None or gear not in (1, 2, 3, 4):
                errs.append(f"[{bid}] Invalid gear '{gear_raw}' (must be integer 1..4).")
                gear = global_gear
            variant = str(b.get("variant") or "speech").lower()
            is_gag = bool(b.get("gag", False)) or variant == "thought_gag"
            if gear == 4 and is_gag:
                errs.append(f"[{bid}] Goofy cameo gag/thought bubble is forbidden on Gear 4 serious topics.")
            speaker = str(b.get("speaker") or b.get("role") or "")
            if FORBIDDEN_LEADER_RE.search(speaker):
                errs.append(f"[{bid}] Deepfake/real leader cameo '{speaker}' is forbidden.")
            if not str(b.get("text") or "").strip():
                errs.append(f"[{bid}] cameo_bubble requires non-empty 'text'.")

        trans = str(b.get("transition") or "none").lower()
        if trans not in ("none", "red_bar_slit", "orb_color_flood", "portal_rewind", "fade"):
            errs.append(f"[{bid}] Invalid transition '{trans}'.")

    return errs


def _validate_render_params(width: int, height: int, fps: int | None = None) -> None:
    if isinstance(width, bool) or isinstance(height, bool) or width < 160 or height < 120 or width % 2 != 0 or height % 2 != 0:
        raise ValueError(f"Output size {width}x{height} must be even integers >= 160x120 for H.264 yuv420p.")
    if fps is not None and (isinstance(fps, bool) or fps <= 0 or fps > 60):
        raise ValueError(f"Output fps '{fps}' must be an integer 1..60.")


def _esc(val: Any) -> str:
    return html.escape(str(val if val is not None else ""))


def _local_font_faces() -> str:
    rules: list[str] = []
    mapping = [
        ("Inter", "Inter-400.woff2", 400),
        ("Inter", "Inter-700.woff2", 700),
        ("EB Garamond", "EBGaramond-400.woff2", 400),
        ("EB Garamond", "EBGaramond-700.woff2", 700),
        ("JetBrains Mono", "JetBrainsMono-400.woff2", 400),
        ("JetBrains Mono", "JetBrainsMono-700.woff2", 700),
    ]
    for family, fname, weight in mapping:
        fpath = LOCAL_FONTS_DIR / fname
        if fpath.is_file():
            rules.append(
                f"@font-face{{font-family:'{family}';font-weight:{weight};font-style:normal;"
                f"font-display:block;src:url('{_file_uri(fpath)}') format('woff2');}}"
            )
    return "\n".join(rules)


def _tokens_css_inline() -> str:
    if not TOKENS_CSS.is_file():
        return ""
    css = TOKENS_CSS.read_text(encoding="utf-8")
    if GRAIN_TILE.is_file():
        css = css.replace('url("./assets/grain_tile.png")', f'url("{_file_uri(GRAIN_TILE)}")')
    return css


def _render_highlighted_text(text: str, phrase: str, span_id: str, css_cls: str = "ch2-hl") -> str:
    raw = str(text or "")
    target = str(phrase or "").strip()
    if not target:
        return _esc(raw)
    idx = raw.lower().find(target.lower())
    if idx == -1:
        return _esc(raw)
    before = _esc(raw[:idx])
    mid = _esc(raw[idx: idx + len(target)])
    after = _esc(raw[idx + len(target):])
    return f'{before}<span id="{_esc(span_id)}" class="{css_cls}">{mid}</span>{after}'


def _render_circled_text(text: str, phrase: str, ring_id: str) -> str:
    raw = str(text or "")
    target = str(phrase or "").strip()
    if not target:
        return _esc(raw)
    idx = raw.lower().find(target.lower())
    if idx == -1:
        return _esc(raw)
    before = _esc(raw[:idx])
    mid = _esc(raw[idx: idx + len(target)])
    after = _esc(raw[idx + len(target):])
    svg = (
        f'<svg class="ink-ring-svg" viewBox="0 0 240 80" preserveAspectRatio="none">'
        f'<path id="{_esc(ring_id)}" d="M 42 12 C 120 2, 224 10, 232 39 C 240 68, 158 76, 94 72 C 28 68, 6 52, 10 32 C 14 14, 58 8, 138 8" '
        f'fill="none" stroke="#dc2626" stroke-width="5.5" stroke-linecap="round"/></svg>'
    )
    return f'{before}<span class="circ-target">{mid}{svg}</span>{after}'


def _build_beat_markup_and_js(
    b: dict[str, Any],
    idx: int,
    W: int,
    H: int,
    global_style: str,
    prev_anchor_xy: tuple[float, float] | None,
) -> tuple[str, str, str, tuple[float, float] | None]:
    """Return (section_html, beat_css, beat_js, next_anchor_xy)."""
    bid = re.sub(r"[^a-zA-Z0-9_-]", "_", str(b.get("id") or f"b{idx + 1}"))
    tmpl = str(b.get("template") or b.get("type"))
    style = str(b.get("style") or global_style or "style1")
    t0 = float(b["start"])
    dur = max(0.2, float(b["duration_s"]))
    z = 10 + idx * 10
    portrait = H > W
    trans = str(b.get("transition") or "none").lower()

    # Initial clip state for zero-cut carrier reveals
    if idx == 0 or trans == "none":
        init_clip = ""
    elif trans == "red_bar_slit":
        init_clip = "clip-path:inset(50% 50% 50% 50%);"
    elif trans == "orb_color_flood":
        ox, oy = b.get("transition_origin") or prev_anchor_xy or (W * 0.5, H * 0.5)
        init_clip = f"clip-path:circle(0% at {float(ox):.1f}px {float(oy):.1f}px);"
    elif trans == "portal_rewind":
        init_clip = "clip-path:circle(0% at 50% 50%);"
    elif trans == "fade":
        init_clip = "opacity:0;"
    else:
        init_clip = ""

    next_anchor: tuple[float, float] | None = (W * 0.5, H * 0.5)
    js_lines: list[str] = []
    css_extra = ""

    # Transition animation right at beat start (t0)
    if idx > 0 and trans != "none":
        if trans == "red_bar_slit":
            js_lines.append(
                f'tl.set("#carrier-red-bar",{{opacity:1,rotation:0,width:40,height:14,left:"50%",top:"50%"}},{max(0.0, t0 - 0.24):.3f});'
                f'tl.to("#carrier-red-bar",{{width:{int(W * 1.06)},duration:0.32,ease:"power4.inOut"}},{max(0.0, t0 - 0.22):.3f});'
                f'tl.to("#sec-{bid}",{{clipPath:"inset(0% 0% 0% 0%)",duration:0.48,ease:"power4.inOut"}},{max(0.0, t0 - 0.04):.3f});'
                f'tl.to("#carrier-red-bar",{{opacity:0,height:2,duration:0.22}},{t0 + 0.18:.3f});'
            )
        elif trans == "orb_color_flood":
            ox, oy = b.get("transition_origin") or prev_anchor_xy or (W * 0.5, H * 0.5)
            js_lines.append(
                f'tl.set("#carrier-yellow-orb",{{opacity:1,scale:0,left:"{float(ox):.1f}px",top:"{float(oy):.1f}px"}},{max(0.0, t0 - 0.42):.3f});'
                f'tl.to("#carrier-yellow-orb",{{scale:1.5,duration:0.20,ease:"power3.out"}},{max(0.0, t0 - 0.40):.3f});'
                f'tl.to("#carrier-yellow-orb",{{scale:125,duration:0.62,ease:"power4.in"}},{max(0.0, t0 - 0.20):.3f});'
                f'tl.to("#sec-{bid}",{{clipPath:"circle(145% at {float(ox):.1f}px {float(oy):.1f}px)",duration:0.58,ease:"power3.inOut"}},{max(0.0, t0 - 0.02):.3f});'
                f'tl.to("#carrier-yellow-orb",{{opacity:0,duration:0.18}},{t0 + 0.46:.3f});'
            )
        elif trans == "portal_rewind":
            js_lines.append(
                f'tl.set("#carrier-dark-circle",{{opacity:1,scale:0,left:"50%",top:"50%"}},{max(0.0, t0 - 0.36):.3f});'
                f'tl.to("#carrier-dark-circle",{{scale:48,duration:0.54,ease:"power4.in"}},{max(0.0, t0 - 0.34):.3f});'
                f'tl.to("#sec-{bid}",{{clipPath:"circle(140% at 50% 50%)",duration:0.50,ease:"power3.inOut"}},{max(0.0, t0 - 0.14):.3f});'
                f'tl.to("#carrier-dark-circle",{{opacity:0,duration:0.16}},{t0 + 0.34:.3f});'
            )
        elif trans == "fade":
            js_lines.append(f'tl.to("#sec-{bid}",{{opacity:1,duration:0.28,ease:"power2.out"}},{max(0.0, t0 - 0.04):.3f});')

    if tmpl == "red_bar_slit":
        kicker = _esc(b.get("kicker") or "THE WRONG QUESTION")
        hero = _esc(b.get("hero") or b.get("headline") or "HEADLINE")
        strike_text = _esc(b.get("strike_text") or "OLD CLAIM?")
        payoff_text = _esc(b.get("payoff_text") or "REALITY.")
        body_html = (
            f'<div class="rb-kicker" id="{bid}-k">● {kicker}</div>'
            f'<div class="rb-hero" id="{bid}-h">{hero}</div>'
            f'<div class="rb-strike-wrap" id="{bid}-sw">'
            f'  <span class="rb-strike-txt" id="{bid}-st">{strike_text}</span>'
            f'  <span class="rb-slash" id="{bid}-sl"></span>'
            f'</div>'
            f'<div class="rb-payoff" id="{bid}-p">{payoff_text}</div>'
        )
        t_slash = t0 + dur * 0.40
        t_pay = t0 + dur * 0.58
        js_lines.append(
            f'gsap.set("#{bid}-p",{{opacity:0,scale:1.25}});'
            f'tl.from("#{bid}-k",{{opacity:0,y:-16,duration:0.28,ease:"power4.out"}},{t0 + 0.04:.3f});'
            f'tl.from("#{bid}-h",{{opacity:0,y:38,duration:0.38,ease:"power4.out"}},{t0 + 0.10:.3f});'
            f'tl.from("#{bid}-st",{{opacity:0,y:32,duration:0.34,ease:"power4.out"}},{t0 + 0.34:.3f});'
            f'tl.to("#{bid}-sl",{{scaleX:1,duration:0.30,ease:"power3.inOut"}},{t_slash:.3f});'
            f'tl.to("#{bid}-sw",{{opacity:0,y:-24,duration:0.22,ease:"power3.in"}},{t_pay - 0.12:.3f});'
            f'tl.to("#{bid}-p",{{opacity:1,scale:1,duration:0.34,ease:"power4.out"}},{t_pay:.3f});'
        )
        bg_cls = "sec-dark" if style == "style3" else "sec-slate"
        sec_html = f'<section id="sec-{bid}" class="ch2-sec {bg_cls} tmpl-red-bar" data-ch2-style="{style}" style="z-index:{z};{init_clip}">{body_html}</section>'

    elif tmpl == "orb_color_flood":
        kicker = _esc(b.get("kicker") or "DISCLOSED RECEIPT")
        headline = str(b.get("headline") or "The real number nobody read.")
        hl_phrase = str(b.get("highlight") or "")
        sub_note = _esc(b.get("sub_note") or "")
        hl_html = _render_highlighted_text(headline, hl_phrase, f"{bid}-hl", "ch2-hl")
        note_html = f'<span class="ocf-note" id="{bid}-nt">{sub_note}</span>' if sub_note else ""
        detail_html = f'<p class="ocf-detail" id="{bid}-dt">{_esc(b.get("body") or "")}</p>' if b.get("body") else ""
        body_html = (
            f'<div class="paper-top-rule"></div>'
            f'<div class="ocf-wrap" id="{bid}-w">'
            f'  <div class="ocf-kicker">● {kicker}</div>'
            f'  <h1 class="ocf-headline">{hl_html}</h1>'
            f'  {detail_html}'
            f'  <div class="ocf-row">{note_html}</div>'
            f'</div>'
        )
        js_lines.append(f'tl.from("#{bid}-w",{{y:42,opacity:0,duration:0.42,ease:"power4.out"}},{t0 + 0.14:.3f});')
        if hl_phrase and hl_phrase.lower() in headline.lower():
            js_lines.append(f'tl.to("#{bid}-hl",{{backgroundSize:"100% 100%",duration:0.44,ease:"steps(8)"}},{t0 + min(0.85, dur * 0.30):.3f});')
        if sub_note:
            js_lines.append(f'tl.from("#{bid}-nt",{{opacity:0,x:-20,duration:0.30,ease:"power4.out"}},{t0 + min(1.7, dur * 0.66):.3f});')
        sec_html = f'<section id="sec-{bid}" class="ch2-sec sec-paper tmpl-orb-flood" data-ch2-style="{style}" style="z-index:{z};{init_clip}">{body_html}</section>'

    elif tmpl == "portal_rewind":
        eyebrow = _esc(b.get("eyebrow") or "ARCHIVES")
        fy = int(b.get("from_year", 2026))
        ty = int(b.get("to_year", 1987))
        step = -1 if ty < fy else 1
        years = list(range(fy, ty + step, step))
        # Ensure tape stays fast/readable even for large spans (cap ticks nicely while preserving start & target)
        if len(years) > 45:
            stride = max(2, math.ceil(len(years) / 40))
            sampled = years[::stride]
            if sampled[-1] != ty:
                sampled.append(ty)
            years = sampled
        s_scale = min(W / 1920.0, H / 1080.0) if not portrait else min(W / 1080.0, H / 1920.0)
        yr_font = max(44, int(128 * s_scale))
        tick_w = max(int(round(yr_font * 2.95)), int(round((260 if portrait else 340) * s_scale)))
        gap = max(int(round(yr_font * 0.72)), int(round((76 if portrait else 96) * s_scale)))
        pitch = tick_w + gap
        pad_l = int(W * 0.5 - tick_w * 0.5)
        target_shift = -((len(years) - 1) * pitch)
        ticks_html = "".join(
            f'<span class="yr-tick{" yr-target" if y == ty else ""}" style="width:{tick_w}px">{y}</span>'
            for y in years
        )
        payoff = _esc(b.get("payoff") or "")
        meta_txt = _esc(b.get("meta_line") or b.get("source") or "")
        body_html = (
            f'<div class="rw-eye" id="{bid}-eye">● {eyebrow}</div>'
            f'<div class="yr-rule top" id="{bid}-rt"></div>'
            f'<div class="yr-window"><div class="yr-tape" id="{bid}-tape" style="gap:{gap}px;padding-left:{pad_l}px">{ticks_html}</div></div>'
            f'<div class="yr-rule bot" id="{bid}-rb"></div>'
            + (f'<div class="rw-payoff" id="{bid}-pay">{payoff}</div>' if payoff else "")
            + (f'<div class="rw-meta" id="{bid}-meta">{meta_txt}</div>' if meta_txt else "")
        )
        tape_dur = min(1.85, max(0.85, dur * 0.56))
        js_lines.append(
            f'tl.from("#{bid}-eye",{{opacity:0,y:-16,duration:0.30,ease:"power4.out"}},{t0 + 0.08:.3f});'
            f'tl.to("#{bid}-tape",{{x:{target_shift},duration:{tape_dur:.3f},ease:"expo.out"}},{t0 + 0.12:.3f});'
            f'tl.to("#{bid}-rt, #{bid}-rb",{{scaleX:1,duration:0.38,ease:"power4.out"}},{t0 + tape_dur - 0.12:.3f});'
        )
        if payoff:
            js_lines.append(f'tl.from("#{bid}-pay",{{opacity:0,y:20,duration:0.38,ease:"power4.out"}},{t0 + tape_dur + 0.08:.3f});')
        if meta_txt:
            js_lines.append(f'tl.from("#{bid}-meta",{{opacity:0,duration:0.34,ease:"power2.out"}},{t0 + tape_dur + 0.28:.3f});')
        sec_html = f'<section id="sec-{bid}" class="ch2-sec sec-dark tmpl-rewind" data-ch2-style="{style}" style="z-index:{z};{init_clip}">{body_html}</section>'

    elif tmpl in ("india_map_camera", "line_to_route"):
        bbox = b.get("bbox_start") or b.get("bbox") or [30, 0, 98, 40]
        highlights = b.get("highlights")
        if highlights is None:
            highlights = {"IND": "#f59e0b"}
        routes = b.get("routes") or []
        pins = b.get("pins") or []
        bundle = india_map.build_map_svg_bundle(
            bbox,
            width=W,
            height=H,
            highlights=highlights,
            routes=routes,
            pins=pins,
            style=style,
            svg_id=f"{bid}-svg",
            camera_group_id=f"{bid}-cam",
            show_sovereignty_note=bool(b.get("show_sovereignty_note", True)),
        )
        next_anchor = bundle["ind_xy"]
        if b.get("flood_pin") and bundle["pins_xy"]:
            match = next((p for p in bundle["pins_xy"] if p["label"] == str(b["flood_pin"]).upper()), bundle["pins_xy"][0])
            next_anchor = (match["x"], match["y"])

        badge = _esc(b.get("badge") or b.get("headline") or "")
        badge_pos = "map-badge-bot" if str(b.get("card_anchor") or "top-right").lower() == "bottom-right" else "map-badge-top"
        badge_html = f'<div class="map-badge {badge_pos}" id="{bid}-bdg">{badge}</div>' if badge else ""
        sov_html = f'<div class="sov-note">{_esc(bundle["sovereignty_note"])}</div>' if bundle["sovereignty_note"] else ""

        hud_html = ""
        hud = b.get("hud")
        if isinstance(hud, dict):
            raw_prefix = str(hud.get("prefix", ""))
            raw_suffix = str(hud.get("suffix", ""))
            prefix = _esc(raw_prefix)
            suffix = _esc(raw_suffix)
            target_val = float(hud.get("value", 0))
            decimals = int(hud.get("decimals", 0))
            lbl = _esc(hud.get("label", ""))
            hud_html = (
                f'<div class="map-bill" id="{bid}-hud">'
                f'  <span class="map-val" id="{bid}-val">{prefix}0{suffix}</span>'
                f'  <span class="map-val-lbl">{lbl}</span>'
                f'</div>'
            )
            js_lines.append(
                f'tl.from("#{bid}-hud",{{y:28,opacity:0,duration:0.36,ease:"power4.out"}},{t0 + min(0.8, dur * 0.25):.3f});'
                f'(function(){{const c={{v:0}},el=document.getElementById("{bid}-val");'
                f'tl.to(c,{{v:{target_val},duration:{min(1.3, dur * 0.42):.3f},ease:"power2.out",'
                f'onUpdate:()=>{{el.textContent={json.dumps(raw_prefix)}+c.v.toFixed({decimals})+{json.dumps(raw_suffix)};}}}},{t0 + min(0.9, dur * 0.28):.3f});}})();'
            )

        lead_line_html = ""
        if tmpl == "line_to_route":
            # A crisp horizontal rule stretches across and hands attention straight into the route arc!
            lead_line_html = f'<div class="ltr-rule" id="{bid}-rule"></div>'
            js_lines.append(
                f'tl.fromTo("#{bid}-rule",{{scaleX:0,opacity:1}},{{scaleX:1,duration:0.42,ease:"power3.inOut"}},{t0 + 0.04:.3f});'
                f'tl.to("#{bid}-rule",{{opacity:0,duration:0.28,ease:"power2.out"}},{t0 + 0.52:.3f});'
            )

        zoom_from = float(b.get("zoom_from", 0.98))
        zoom_to = float(b.get("zoom_to", 1.14))
        ox, oy = b.get("camera_origin_xy") or next_anchor
        if b.get("camera_origin_lonlat"):
            clon, clat = b["camera_origin_lonlat"]
            ox, oy = india_map.project_point(float(clon), float(clat), bundle["bbox_fit"], W, H)

        js_lines.append(
            f'tl.fromTo("#{bid}-cam",{{scale:{zoom_from:.3f},svgOrigin:"{ox:.1f} {oy:.1f}"}},'
            f'{{scale:{zoom_to:.3f},svgOrigin:"{ox:.1f} {oy:.1f}",duration:{max(0.4, dur):.3f},ease:"power2.inOut"}},{t0:.3f});'
        )
        js_lines.append(f'tl.from("#{bid}-bdg",{{x:-34,opacity:0,duration:0.34,ease:"power4.out"}},{t0 + 0.14:.3f});') if badge else None
        n_pins = max(1, len(bundle["pins_xy"]))
        pin_dur = min(0.30, max(0.14, dur * 0.25))
        pin_stagger = min(0.10, max(0.02, (dur * 0.45) / n_pins))
        ring_ref = min(H, W * 1.15)
        ring_r0 = max(6.0, round(ring_ref * 0.0085, 1))
        ring_r1 = max(18.0, round(ring_ref * 0.031, 1))
        js_lines.append(f'tl.from("#sec-{bid} .m-pin",{{scale:0,opacity:0,transformOrigin:"0px 0px",duration:{pin_dur:.3f},stagger:{pin_stagger:.3f},ease:"power4.out"}},{t0 + min(0.22, dur * 0.12):.3f});')
        js_lines.append(
            f'tl.fromTo("#sec-{bid} .m-ring",{{attr:{{r:{ring_r0}}},opacity:0.95}},'
            f'{{attr:{{r:{ring_r1}}},opacity:0,duration:1.05,repeat:{max(0, int(dur // 1.05))},ease:"power1.out"}},{t0 + min(0.30, dur * 0.16):.3f});'
        )

        # Animate each solid route arc drawing on cleanly (dashed routes fade in)
        for rspec in bundle["routes_xy"]:
            rid = india_map._sanitize_svg_id(rspec["id"], "arc")
            rid_js = json.dumps(rid)
            rat = float(rspec["at"]) if rspec.get("at") is not None else t0 + (0.42 if tmpl == "line_to_route" else 0.38)
            rdur = min(float(rspec.get("dur", 1.2)), max(0.35, dur * 0.55))
            if rspec["dashed"]:
                js_lines.append(f'gsap.set("#{rid}",{{opacity:0}});tl.to("#{rid}",{{opacity:{rspec["opacity"]:.2f},duration:0.45}},{rat + 0.20:.3f});')
            else:
                js_lines.append(
                    f'(function(){{const p=document.getElementById({rid_js}),g=document.getElementById({json.dumps(rid + "-glow")});'
                    f'if(p){{const L=p.getTotalLength();gsap.set([p,g],{{strokeDasharray:L,strokeDashoffset:L}});'
                    f'tl.to([p,g],{{strokeDashoffset:0,duration:{rdur:.3f},ease:"power2.inOut"}},{rat:.3f});}}}})();'
                )

        body_html = f'{bundle["svg"]}{lead_line_html}{badge_html}{hud_html}{sov_html}'
        bg_cls = "sec-dark" if style == "style3" else "sec-slate"
        sec_html = f'<section id="sec-{bid}" class="ch2-sec {bg_cls} tmpl-map" data-ch2-style="{style}" style="z-index:{z};{init_clip}">{body_html}</section>'

    elif tmpl == "cameo_bubble":
        speaker = _esc(str(b.get("speaker") or "VIEWER SKEPTIC").replace("_", " "))
        tone = _esc(b.get("tone") or "")
        text = _esc(b.get("text") or "")
        variant = str(b.get("variant") or "speech").lower()
        side = str(b.get("side") or "center").lower()
        accent_kind = str(b.get("accent") or "cameo").lower()
        accent_hex = "#ffd166" if accent_kind == "host" else "#7dd3fc"
        initials = _esc(_speaker_initials(b.get("speaker") or "VS"))
        tone_html = f'<span class="cb-tone">· {tone}</span>' if tone else ""
        tail_cls = "cb-tail-thought" if "thought" in variant else "cb-tail-speech"
        align_cls = f"cb-pos-{side}" if side in ("left", "right", "center") else "cb-pos-center"
        bg_cls = "sec-dark" if style == "style3" else "sec-slate"
        kicker_lbl = "CAMEO REACTION" if accent_kind != "host" else "HOST ASIDE"
        body_html = (
            f'<div class="cb-stage {align_cls}">'
            f'  <div class="cb-kicker" style="color:{accent_hex}">● {kicker_lbl}</div>'
            f'  <div class="cb-bubble" id="{bid}-bub" style="border-color:{accent_hex}">'
            f'    <div class="cb-head">'
            f'      <span class="cb-avatar" style="background:{accent_hex}">{initials}</span>'
            f'      <span class="cb-speaker">{speaker}</span>{tone_html}'
            f'    </div>'
            f'    <div class="cb-text">“{text}”</div>'
            f'    <div class="{tail_cls}" style="border-color:{accent_hex}"></div>'
            f'  </div>'
            f'</div>'
        )
        js_lines.append(
            f'tl.from("#{bid}-bub",{{y:28,scale:0.92,opacity:0,duration:0.34,ease:"power4.out"}},{t0 + 0.08:.3f});'
        )
        if dur >= 1.2:
            js_lines.append(f'tl.to("#{bid}-bub",{{y:-4,duration:{max(0.4, dur - 0.55):.3f},ease:"power1.inOut"}},{t0 + 0.42:.3f});')
        sec_html = f'<section id="sec-{bid}" class="ch2-sec {bg_cls} tmpl-cameo" data-ch2-style="{style}" style="z-index:{z};{init_clip}">{body_html}</section>'

    elif tmpl == "quote_vs_calendar":
        source = _esc(b.get("quote_source") or b.get("source") or "OFFICIAL RECORD")
        q_date = _esc(b.get("quote_date") or "THEN")
        q_text = _esc(b.get("quote_text") or "")
        q_tag = _esc(b.get("quote_tag") or "OFFICIAL CLAIM")
        r_date = _esc(b.get("reality_date") or "TODAY")
        r_text = str(b.get("reality_text") or "")
        r_hl = str(b.get("highlight") or "")
        r_stat = _esc(b.get("reality_stat") or "")
        r_tag = _esc(b.get("reality_tag") or "RECEIPT")
        verdict = _esc(b.get("verdict") or "")
        r_html = _render_highlighted_text(r_text, r_hl, f"{bid}-hl", "ch2-hl")
        stat_html = f'<div class="qvc-stat">{r_stat}</div>' if r_stat else ""
        verdict_html = f'<div class="qvc-verdict" id="{bid}-vd">{verdict}</div>' if verdict else ""
        bg_cls = "sec-dark" if style == "style3" else "sec-slate"
        body_html = (
            f'<div class="qvc-wrap">'
            f'  <div class="qvc-card qvc-left" id="{bid}-l">'
            f'    <div class="qvc-cal qvc-cal-old">{q_date}</div>'
            f'    <div class="qvc-tag">{q_tag}</div>'
            f'    <div class="qvc-quote-wrap"><blockquote class="qvc-quote">“{q_text}”</blockquote><div class="qvc-strike" id="{bid}-str"></div></div>'
            f'    <div class="qvc-src">{source}</div>'
            f'  </div>'
            f'  <div class="qvc-vs" id="{bid}-vs">VS</div>'
            f'  <div class="qvc-card qvc-right" id="{bid}-r">'
            f'    <div class="qvc-cal qvc-cal-now">{r_date}</div>'
            f'    <div class="qvc-tag qvc-tag-now">{r_tag}</div>'
            f'    {stat_html}'
            f'    <div class="qvc-real">{r_html}</div>'
            f'    {verdict_html}'
            f'  </div>'
            f'</div>'
        )
        js_lines.append(
            f'tl.from("#{bid}-l",{{x:-46,opacity:0,duration:0.38,ease:"power4.out"}},{t0 + 0.06:.3f});'
            f'tl.from("#{bid}-vs",{{scale:0,opacity:0,duration:0.26,ease:"power4.out"}},{t0 + 0.34:.3f});'
            f'tl.from("#{bid}-r",{{x:46,opacity:0,duration:0.40,ease:"power4.out"}},{t0 + 0.44:.3f});'
            f'tl.to("#{bid}-str",{{scaleX:1,duration:0.32,ease:"power3.inOut"}},{t0 + min(1.05, dur * 0.42):.3f});'
        )
        if r_hl and r_hl.lower() in r_text.lower():
            js_lines.append(f'tl.to("#{bid}-hl",{{backgroundSize:"100% 100%",duration:0.40,ease:"steps(8)"}},{t0 + min(1.30, dur * 0.52):.3f});')
        if verdict:
            js_lines.append(f'tl.from("#{bid}-vd",{{opacity:0,scale:1.45,duration:0.22,ease:"power4.out"}},{t0 + min(1.45, dur * 0.56):.3f});')
        sec_html = f'<section id="sec-{bid}" class="ch2-sec {bg_cls} tmpl-qvc" data-ch2-style="{style}" style="z-index:{z};{init_clip}">{body_html}</section>'
    else:
        raise ValueError(f"Unhandled template: {tmpl}")

    return sec_html, css_extra, "\n".join(js_lines), next_anchor


def _build_base_css(W: int, H: int) -> str:
    portrait = H > W
    s = min(W / 1920.0, H / 1080.0) if not portrait else min(W / 1080.0, H / 1920.0)
    sub_bottom = int(H * (0.20 if portrait else 0.052))
    sub_font = max(20, int(round((40 if not portrait else 44) * s)))
    # Safe zone keeps map HUDs/badges cleanly above subtitles
    hud_bottom = int(H * (0.28 if portrait else 0.165))
    return f"""
{_local_font_faces()}
{_tokens_css_inline()}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: {W}px; height: {H}px; overflow: hidden;
  background: var(--bg-deep, #07090f); color: var(--fg, #f8fafc);
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif;
}}
#world {{
  position: relative; width: {W}px; height: {H}px; overflow: hidden;
  background: #0b0f17;
}}
.ch2-sec {{
  position: absolute; inset: 0; overflow: hidden;
  display: flex; align-items: center; justify-content: center;
}}
.sec-dark {{
  background: radial-gradient(ellipse at 50% 46%, #1c2233 0%, #0b0f17 72%);
  color: #f0ece5;
}}
.sec-slate {{
  background: linear-gradient(145deg, #213048 0%, #121c2c 100%);
  color: #f8fafc;
}}
.sec-paper {{
  background: #fdfae7; color: #1a1a1a;
}}

/* Persistent transition carriers */
#carrier-red-bar {{
  position: absolute; left: 50%; top: 50%; width: 0; height: 16px;
  background: #ef4444; border-radius: 99px;
  transform: translate(-50%, -50%); z-index: 82; opacity: 0; pointer-events: none;
  box-shadow: 0 0 24px rgba(239, 68, 68, 0.55);
}}
#carrier-yellow-orb {{
  position: absolute; left: 50%; top: 50%; width: 32px; height: 32px; border-radius: 50%;
  background: #ffe619; transform: translate(-50%, -50%) scale(0);
  z-index: 82; opacity: 0; pointer-events: none;
  box-shadow: 0 0 36px rgba(255, 230, 25, 0.72);
}}
#carrier-dark-circle {{
  position: absolute; left: 50%; top: 50%; width: 58px; height: 58px; border-radius: 50%;
  background: #0b0f17; border: 8px solid #ef4444;
  transform: translate(-50%, -50%) scale(0);
  z-index: 82; opacity: 0; pointer-events: none;
}}

/* 1. red_bar_slit */
.tmpl-red-bar {{ flex-direction: column; gap: {int(22 * s)}px; text-align: center; padding: {int(60 * s)}px {int(60 * s)}px {int(150 * s)}px; }}
.rb-kicker {{
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(14, int(22 * s))}px;
  letter-spacing: 0.22em; color: #ef4444; font-weight: 700;
}}
.rb-hero {{
  font-family: 'Arial Black', Impact, 'Inter', sans-serif;
  font-size: {max(36, int((112 if not portrait else 88) * s))}px;
  letter-spacing: -0.025em; line-height: 0.96; color: #f0ece5; max-width: 88%;
}}
.rb-strike-wrap {{ position: relative; display: inline-block; }}
.rb-strike-txt {{
  font-family: 'Arial Black', Impact, 'Inter', sans-serif;
  font-size: {max(40, int((128 if not portrait else 92) * s))}px; color: #94a3b8;
}}
.rb-slash {{
  position: absolute; left: -6%; right: -6%; top: 48%; height: {max(6, int(18 * s))}px;
  background: #ef4444; border-radius: 99px; transform: rotate(-3.5deg) scaleX(0);
  transform-origin: left center; box-shadow: 0 0 24px rgba(239,68,68,0.55);
}}
.rb-payoff {{
  position: absolute; top: 61%; left: 50%; transform: translate(-50%, -50%) rotate(-1.5deg);
  background: #ffe619; color: #111111; padding: {int(10 * s)}px {int(42 * s)}px {int(14 * s)}px;
  font-family: 'Arial Black', Impact, 'Inter', sans-serif;
  font-size: {max(34, int((112 if not portrait else 82) * s))}px;
  box-shadow: {int(10 * s)}px {int(12 * s)}px 0 rgba(0,0,0,0.55); white-space: nowrap;
}}

/* 2. orb_color_flood */
.paper-top-rule {{ position: absolute; top: 0; left: 0; right: 0; height: {max(6, int(14 * s))}px; background: #1a1a1a; }}
.ocf-wrap {{ width: {'86%' if not portrait else '88%'}; max-width: {int(1440 * s)}px; }}
.ocf-kicker {{
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(13, int(22 * s))}px;
  font-weight: 700; letter-spacing: 0.18em; color: #1e2bfa; margin-bottom: {int(22 * s)}px;
}}
.ocf-headline {{
  font-family: 'EB Garamond', Georgia, serif; font-weight: 700;
  font-size: {max(28, int((74 if not portrait else 62) * s))}px; line-height: 1.15; color: #111111;
  margin-bottom: {int(26 * s)}px;
}}
.ocf-detail {{
  font-family: 'EB Garamond', Georgia, serif;
  font-size: {max(18, int((36 if not portrait else 34) * s))}px; line-height: 1.5; color: #262626;
  margin-bottom: {int(30 * s)}px;
}}
.ocf-row {{ display: flex; align-items: center; flex-wrap: wrap; gap: {int(24 * s)}px; }}
.ocf-note {{
  display: inline-block; padding: {int(10 * s)}px {int(20 * s)}px; background: #111111; color: #ffe619;
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(13, int(22 * s))}px; font-weight: 700;
}}

/* 3. portal_rewind */
.tmpl-rewind {{ flex-direction: column; }}
.rw-eye {{
  position: absolute; top: {int(H * 0.21)}px; left: 0; right: 0; text-align: center;
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(13, int(23 * s))}px;
  letter-spacing: 0.26em; color: #ffe619; font-weight: 700;
}}
.yr-window {{
  position: relative; width: 100%; height: {int(220 * s)}px;
  display: flex; align-items: center; overflow: hidden;
  -webkit-mask-image: linear-gradient(90deg, transparent 0%, #000 22%, #000 78%, transparent 100%);
}}
.yr-tape {{ display: flex; align-items: center; white-space: nowrap; will-change: transform; }}
.yr-tick {{
  font-family: 'Arial Black', Impact, sans-serif; font-size: {max(44, int(128 * s))}px;
  color: rgba(240,236,229,0.24); display: inline-block; text-align: center; flex-shrink: 0;
}}
.yr-tick.yr-target {{ color: #ffe619; }}
.yr-rule {{
  width: {int((380 if not portrait else 280) * s)}px; height: {max(4, int(6 * s))}px;
  background: #ffe619; transform: scaleX(0); margin: {int(10 * s)}px 0;
}}
.rw-payoff {{
  position: absolute; top: {int(H * 0.63)}px; left: 6%; right: 6%; text-align: center;
  font-family: 'Inter', system-ui, sans-serif; font-size: {max(20, int(44 * s))}px; font-weight: 700; color: #f0ece5;
}}
.rw-meta {{
  position: absolute; top: {int(H * 0.71)}px; left: 6%; right: 6%; text-align: center;
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(12, int(20 * s))}px;
  letter-spacing: 0.14em; color: #94a3b8;
}}

/* 4 & 6. india_map_camera / line_to_route */
.ch2-map-svg {{ position: absolute; inset: 0; width: {W}px; height: {H}px; }}
.ltr-rule {{
  position: absolute; left: 8%; right: 8%; top: 50%; height: {max(3, int(6 * s))}px;
  background: linear-gradient(90deg, #ffe619, #ef4444); transform-origin: left center;
  transform: scaleX(0); z-index: 8; border-radius: 99px;
}}
.map-badge {{
  position: absolute; right: {int(W * 0.032)}px; z-index: 12;
  padding: {int(10 * s)}px {int(22 * s)}px; border-right: {max(3, int(5 * s))}px solid #ef4444;
  background: rgba(8,12,20,0.88); font-family: 'JetBrains Mono', Consolas, monospace;
  font-size: {max(12, int(20 * s))}px; font-weight: 700; letter-spacing: 0.12em; color: #f8fafc;
  text-align: right;
}}
.map-badge-top {{ top: {int(H * 0.045)}px; }}
.map-badge-bot {{ bottom: {hud_bottom}px; }}
.map-bill {{
  position: absolute; right: {int(W * 0.032)}px; bottom: {hud_bottom}px; z-index: 12;
  display: flex; align-items: baseline; gap: {int(18 * s)}px;
  padding: {int(14 * s)}px {int(24 * s)}px; border-radius: {int(10 * s)}px;
  background: rgba(8,12,20,0.88); border: 1.5px solid rgba(255,230,25,0.55);
}}
.map-val {{
  font-family: 'Arial Black', Impact, sans-serif; font-size: {max(24, int(54 * s))}px;
  color: #ffe619; font-variant-numeric: tabular-nums;
}}
.map-val-lbl {{
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(11, int(16 * s))}px;
  color: #cbd5e1; letter-spacing: 0.08em; max-width: {int(260 * s)}px;
}}
.sov-note {{
  position: absolute; left: {int(W * 0.032)}px; bottom: {hud_bottom}px; z-index: 12;
  padding: {int(6 * s)}px {int(14 * s)}px; border-radius: 5px;
  background: rgba(8,12,20,0.82); border: 1px solid rgba(245,158,11,0.45);
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(10, int(14 * s))}px; color: #fcd34d;
}}

/* 6. cameo_bubble */
.cb-stage {{ width: 84%; max-width: {int(1160 * s)}px; display: flex; flex-direction: column; gap: {int(18 * s)}px; margin-bottom: {int(H * 0.08)}px; }}
.cb-pos-left {{ align-items: flex-start; }}
.cb-pos-right {{ align-items: flex-end; }}
.cb-pos-center {{ align-items: center; }}
.cb-kicker {{
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(12, int(19 * s))}px;
  letter-spacing: 0.20em; font-weight: 700;
}}
.cb-bubble {{
  position: relative; width: {'100%' if portrait else '86%'};
  background: rgba(14, 20, 32, 0.94); border: {max(3, int(4 * s))}px solid #7dd3fc;
  border-radius: {int(26 * s)}px; padding: {int(36 * s)}px {int(44 * s)}px;
  box-shadow: 0 28px 66px rgba(0,0,0,0.52);
}}
.cb-head {{ display: flex; align-items: center; gap: {int(14 * s)}px; margin-bottom: {int(18 * s)}px; }}
.cb-avatar {{
  display: inline-flex; align-items: center; justify-content: center;
  width: {int(48 * s)}px; height: {int(48 * s)}px; border-radius: 50%;
  color: #0b0f17; font-family: 'Arial Black', Impact, sans-serif; font-size: {max(13, int(20 * s))}px;
}}
.cb-speaker {{
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(13, int(22 * s))}px;
  font-weight: 700; letter-spacing: 0.08em; color: #f8fafc; text-transform: uppercase;
}}
.cb-tone {{
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(11, int(18 * s))}px; color: #94a3b8;
}}
.cb-text {{
  font-family: 'Inter', system-ui, sans-serif; font-weight: 700;
  font-size: {max(20, int((46 if not portrait else 40) * s))}px; line-height: 1.28; color: #ffffff;
}}
.cb-tail-speech {{
  position: absolute; bottom: {int(-18 * s)}px; left: {int(68 * s)}px;
  width: {int(30 * s)}px; height: {int(30 * s)}px; background: rgba(14, 20, 32, 0.94);
  border-right: {max(3, int(4 * s))}px solid #7dd3fc; border-bottom: {max(3, int(4 * s))}px solid #7dd3fc;
  transform: rotate(45deg);
}}
.cb-tail-thought {{
  position: absolute; bottom: {int(-28 * s)}px; left: {int(72 * s)}px;
  width: {int(22 * s)}px; height: {int(22 * s)}px; border-radius: 50%;
  background: rgba(14, 20, 32, 0.94); border: {max(2, int(3 * s))}px solid #7dd3fc;
}}

/* 8. quote_vs_calendar */
.qvc-wrap {{
  width: 88%; max-width: {int(1640 * s)}px; margin-bottom: {int(H * 0.08)}px;
  display: flex; flex-direction: {'column' if portrait else 'row'};
  align-items: stretch; justify-content: center; gap: {int(28 * s)}px;
}}
.qvc-card {{
  position: relative; flex: 1; background: #fdfae7; color: #1a1a1a;
  border-radius: 8px; padding: {int(36 * s)}px {int(38 * s)}px;
  box-shadow: 0 28px 64px rgba(0,0,0,0.48); overflow: hidden;
}}
.qvc-left {{ border-top: {max(6, int(10 * s))}px solid #64748b; transform: rotate(-1.1deg); }}
.qvc-right {{ border-top: {max(6, int(10 * s))}px solid #dc2626; transform: rotate(1.1deg); }}
.qvc-cal {{
  display: inline-block; padding: {int(7 * s)}px {int(18 * s)}px; border-radius: 5px;
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(12, int(20 * s))}px;
  font-weight: 700; letter-spacing: 0.12em; margin-bottom: {int(14 * s)}px;
}}
.qvc-cal-old {{ background: #334155; color: #f8fafc; }}
.qvc-cal-now {{ background: #dc2626; color: #ffffff; }}
.qvc-tag {{
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(11, int(16 * s))}px;
  color: #525252; letter-spacing: 0.16em; margin-bottom: {int(18 * s)}px; font-weight: 700;
}}
.qvc-tag-now {{ color: #991b1b; }}
.qvc-quote-wrap {{ position: relative; display: inline-block; max-width: 100%; margin-bottom: {int(22 * s)}px; }}
.qvc-quote {{
  display: inline-block;
  font-family: 'EB Garamond', Georgia, serif; font-weight: 700; font-style: italic;
  font-size: {max(18, int((34 if not portrait else 30) * s))}px; line-height: 1.42; color: #1e293b;
}}
.qvc-src {{
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(11, int(16 * s))}px;
  color: #475569; border-top: 1px solid rgba(26,26,26,0.16); padding-top: {int(12 * s)}px;
}}
.qvc-strike {{
  position: absolute; left: -2%; right: -2%; top: 50%; height: {max(4, int(7 * s))}px;
  background: rgba(220,38,38,0.85); transform: rotate(-3deg) scaleX(0); transform-origin: left center;
  border-radius: 99px;
}}
.qvc-stat {{
  font-family: 'Arial Black', Impact, sans-serif; font-size: {max(28, int((58 if not portrait else 48) * s))}px;
  color: #dc2626; line-height: 1.05; margin-bottom: {int(14 * s)}px;
}}
.qvc-real {{
  font-family: 'EB Garamond', Georgia, serif;
  font-size: {max(17, int((32 if not portrait else 28) * s))}px; line-height: 1.46; color: #111111;
}}
.qvc-verdict {{
  display: inline-block; margin-top: {int(20 * s)}px; padding: {int(6 * s)}px {int(14 * s)}px;
  background: #111111; color: #ffe619; border-radius: 4px;
  font-family: 'JetBrains Mono', Consolas, monospace; font-size: {max(12, int(18 * s))}px;
  font-weight: 700; letter-spacing: 0.08em;
}}
.qvc-vs {{
  align-self: center; flex-shrink: 0; width: {int(68 * s)}px; height: {int(68 * s)}px;
  border-radius: 50%; background: #ffe619; color: #111111;
  display: flex; align-items: center; justify-content: center;
  font-family: 'Arial Black', Impact, sans-serif; font-size: {max(16, int(26 * s))}px;
  box-shadow: 0 10px 26px rgba(0,0,0,0.45);
}}

/* Soften vignette on paper so cream #fdfae7 corners stay crisp editorial */
.ch2-vignette {{
  background: radial-gradient(ellipse at 50% 48%, transparent 62%, rgba(4, 6, 12, 0.38) 100%);
}}

/* Global subtitle pill */
#sub-wrap {{
  position: absolute; left: {int(W * 0.04)}px; right: {int(W * 0.04)}px; bottom: {sub_bottom}px;
  z-index: 94; text-align: center; pointer-events: none;
}}
#sub-pill {{
  display: inline-block; padding: {int(8 * s)}px {int(24 * s)}px; border-radius: {int(10 * s)}px;
  background: rgba(10, 14, 22, 0.90); box-shadow: 0 10px 28px rgba(0,0,0,0.42);
  font-family: 'Inter', system-ui, sans-serif; font-size: {sub_font}px; font-weight: 900;
  opacity: 0;
}}
#sub-pill .w {{ display: inline-block; margin: 0 {max(4, int(6 * s))}px; color: #ffffff; }}
#sub-pill .w.active-host {{ color: #ffd166; }}
#sub-pill .w.active-cameo {{ color: #7dd3fc; }}
"""


def _normalize_subs_js(subs: list[dict[str, Any]] | None) -> list[list[Any]]:
    out: list[list[Any]] = []
    for c in subs or []:
        t0 = float(c.get("start", 0.0))
        t1 = float(c.get("end", 0.0))
        words_raw = c.get("words") or [{"word": w, "start": t0, "end": t1, "speaker": c.get("speaker", "host")} for w in str(c.get("text", "")).split()]
        words = [
            [
                str(w.get("word", "")),
                float(w.get("start", t0)),
                float(w.get("end", t1)),
                str(w.get("speaker", c.get("speaker", "host")) or "host").lower(),
            ]
            for w in words_raw
        ]
        if words:
            out.append([t0, t1, words])
    return out


def build_html(spec: dict[str, Any], width: int | None = None, height: int | None = None) -> tuple[str, float]:
    """Compile a validated spec into a 100% offline HTML/GSAP/SVG composition. Returns (html_str, runtime_s)."""
    errs = validate_spec(spec)
    if errs:
        raise ValueError("Continuous spec validation failed:\n" + "\n".join(f" - {e}" for e in errs))

    meta = spec.get("meta") or {}
    sz = meta.get("size") or spec.get("size") or [1920, 1080]
    W = int(width if width is not None else sz[0])
    H = int(height if height is not None else sz[1])
    _validate_render_params(W, H)
    global_style = str(meta.get("style") or spec.get("style") or "style1")
    beats = _normalize_beats(spec)
    runtime_s = float(meta.get("runtime_s") or max(float(b["end"]) for b in beats))
    gsap_path = _ensure_gsap_local()

    sec_html_parts: list[str] = []
    js_parts: list[str] = []
    extra_css_parts: list[str] = []
    anchor_xy: tuple[float, float] | None = None
    for idx, b in enumerate(beats):
        sh, ec, bj, anchor_xy = _build_beat_markup_and_js(b, idx, W, H, global_style, anchor_xy)
        sec_html_parts.append(sh)
        if ec:
            extra_css_parts.append(ec)
        if bj:
            js_parts.append(bj)

    subs_js = json.dumps(_normalize_subs_js(spec.get("subtitles")), ensure_ascii=False)
    vars_js = json.dumps(meta.get("variables") or {}, ensure_ascii=False)
    show_prog = bool(meta.get("progress_bar", True))
    prog_html = '<div class="ch2-progress" id="prog-line"></div>' if show_prog else ""
    prog_js = f'tl.to("#prog-line",{{width:"100%",duration:{runtime_s:.3f},ease:"none"}},0);' if show_prog else ""

    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width={W}, height={H}" />
<title>Channel 2 Continuous Insert</title>
<script src="{_file_uri(gsap_path)}"></script>
<style>
{_build_base_css(W, H)}
{"".join(extra_css_parts)}
</style>
</head>
<body>
<div id="world" data-ch2-style="{_esc(global_style)}">
  {prog_html}
  {"".join(sec_html_parts)}
  <div id="carrier-red-bar"></div>
  <div id="carrier-yellow-orb"></div>
  <div id="carrier-dark-circle"></div>
  <div class="ch2-grain"></div>
  <div class="ch2-vignette"></div>
  <div id="sub-wrap"><div id="sub-pill"></div></div>
</div>
<script>
  const CH2_VARS = {vars_js};
  const SUBS = {subs_js};
  const subPill = document.getElementById("sub-pill");
  function escHtml(s) {{
    return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
  }}
  function renderSubsAt(t) {{
    const cue = SUBS.find(c => t >= c[0] && t <= c[1]);
    if (!cue) {{ subPill.style.opacity = "0"; return; }}
    subPill.style.opacity = "1";
    subPill.innerHTML = cue[2].map(w => {{
      const act = (t >= w[1] && t <= w[2]);
      const cls = act ? (w[3] === "host" ? "w active-host" : "w active-cameo") : "w";
      return `<span class="${{cls}}">${{escHtml(w[0])}}</span>`;
    }}).join("");
  }}
  const tl = gsap.timeline({{ paused: true }});
  {prog_js}
  {chr(10).join(js_parts)}
  window.__seekFrame = (t) => {{
    tl.time(Math.max(0, Math.min({runtime_s:.3f}, t)), false);
    renderSubsAt(t);
  }};
  window.__hyperframes = {{
    getVariables: () => CH2_VARS,
    seekFrame: window.__seekFrame,
    duration: {runtime_s:.3f}
  }};
  window.__seekFrame(0);
</script>
</body>
</html>
"""
    return doc, runtime_s


def _is_valid_mp4(mp4_path: Path) -> bool:
    if not mp4_path.is_file() or mp4_path.stat().st_size < 1000:
        return False
    chk = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4_path), "-f", "null", "-"], capture_output=True, text=True)
    return chk.returncode == 0 and not (chk.stderr or "").strip()


def _verify_mp4_integrity(mp4_path: Path) -> None:
    chk = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4_path), "-f", "null", "-"], capture_output=True, text=True)
    if chk.returncode != 0 or (chk.stderr or "").strip():
        raise RuntimeError(f"FFmpeg stream integrity check failed for {mp4_path}: {chk.stderr}")


def _atomic_copy_to_cache(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp_dst = dst.with_name(f".{dst.name}.{time.time_ns()}.tmp")
    try:
        tmp_dst.write_bytes(src.read_bytes())
        tmp_dst.replace(dst)
    finally:
        if tmp_dst.exists():
            tmp_dst.unlink()


def _capture_html_to_mp4(
    html_path: Path,
    out_path: Path,
    width: int,
    height: int,
    fps: int,
    runtime_s: float,
    jpeg_quality: int = 92,
    crf: int = 20,
    preset: str = "veryfast",
) -> dict[str, Any]:
    from playwright.sync_api import sync_playwright

    total_frames = max(1, int(round(runtime_s * fps)))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()

    t_wall0 = time.perf_counter()
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "image2pipe", "-vcodec", "mjpeg", "-framerate", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", preset, "-crf", str(crf),
        "-movflags", "+faststart",
        str(out_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    try:
        with sync_playwright() as p:
            exe = next(
                (x for x in ("/usr/bin/chromium", "/usr/bin/google-chrome", "/usr/bin/chromium-browser") if Path(x).exists()),
                None,
            )
            try:
                browser = p.chromium.launch(headless=True)
            except Exception as primary_exc:
                launch_kw: dict = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
                if exe:
                    launch_kw["executable_path"] = exe
                try:
                    browser = p.chromium.launch(**launch_kw)
                except Exception as fallback_exc:
                    raise fallback_exc from primary_exc
            try:
                page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
                page.goto(_file_uri(html_path), wait_until="load")
                page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
                for fi in range(total_frames):
                    t = fi / float(fps)
                    page.evaluate(f"window.__seekFrame({t:.5f})")
                    jpg = page.screenshot(type="jpeg", quality=jpeg_quality)
                    proc.stdin.write(jpg)
            finally:
                browser.close()
    finally:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()
        stderr = ""
        if proc.stderr:
            stderr = proc.stderr.read().decode("utf-8", errors="ignore")
            proc.stderr.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg encode failed (exit {rc}): {stderr}")

    _verify_mp4_integrity(out_path)
    elapsed = time.perf_counter() - t_wall0
    return {
        "frames": total_frames,
        "duration_s": round(runtime_s, 3),
        "fps": fps,
        "width": width,
        "height": height,
        "render_s": round(elapsed, 3),
        "avg_fps": round(total_frames / max(0.001, elapsed), 2),
        "sec_per_video_sec": round(elapsed / max(0.001, runtime_s), 2),
        "out_size_bytes": out_path.stat().st_size,
    }


def _cache_key(payload: dict[str, Any]) -> str:
    def _mt(p: Path) -> float:
        return round(p.stat().st_mtime, 2) if p.is_file() else 0.0

    map_geo = ROOT / "data" / "world_countries_ind_10m.geojson"
    imap_py = ROOT / "engine" / "india_map.py"
    return _sha256_json({
        "v": ENGINE_VERSION,
        "tokens_m": _mt(TOKENS_CSS),
        "grain_m": _mt(GRAIN_TILE),
        "imap_m": _mt(imap_py),
        "geo_m": _mt(map_geo),
        **payload,
    })


def render_spec(
    spec: dict[str, Any],
    out_path: Path | str,
    width: int | None = None,
    height: int | None = None,
    fps: int | None = None,
    cache_dir: Path | str | None = DEFAULT_CACHE_DIR,
    use_cache: bool = True,
    chunked: bool = False,
    jpeg_quality: int = 92,
) -> dict[str, Any]:
    """Render a continuous spec to MP4 with optional chunk caching. Returns telemetry dict."""
    errs = validate_spec(spec)
    if errs:
        raise ValueError("Continuous spec validation failed:\n" + "\n".join(f" - {e}" for e in errs))

    out_p = Path(out_path)
    meta = spec.get("meta") or {}
    sz = meta.get("size") or spec.get("size") or [1920, 1080]
    W = int(width if width is not None else sz[0])
    H = int(height if height is not None else sz[1])
    FPS = int(fps if fps is not None else meta.get("fps", spec.get("fps", 30)))
    _validate_render_params(W, H, FPS)
    cdir = Path(cache_dir) if (use_cache and cache_dir is not None) else None
    if cdir is not None:
        cdir.mkdir(parents=True, exist_ok=True)

    if chunked:
        beats = _normalize_beats(spec)
        for i in range(1, len(beats)):
            prev_end = float(beats[i - 1]["end"])
            cur_start = float(beats[i]["start"])
            if abs(cur_start - prev_end) > 0.05:
                raise ValueError(
                    f"chunked mode requires contiguous beats (gap/overlap between "
                    f"'{beats[i - 1]['id']}' end={prev_end:.3f}s and '{beats[i]['id']}' start={cur_start:.3f}s)."
                )
        subs_all = spec.get("subtitles") or []
        chunk_paths: list[Path] = []
        hits = 0
        misses = 0
        total_render_s = 0.0
        total_frames = 0
        for i, b in enumerate(beats):
            t0, t1 = float(b["start"]), float(b["end"])
            dur = max(0.2, t1 - t0)
            b_local = dict(b)
            b_local["start"] = 0.0
            b_local["end"] = dur
            b_local["duration_s"] = dur
            b_local["transition"] = "none"
            # Slice overlapping subtitles into local beat clock
            sub_slice = []
            for s in subs_all:
                st0, st1 = float(s.get("start", 0.0)), float(s.get("end", 0.0))
                if st1 <= t0 or st0 >= t1:
                    continue
                ws = [
                    {
                        **w,
                        "start": round(max(0.0, float(w.get("start", st0)) - t0), 3),
                        "end": round(min(dur, float(w.get("end", st1)) - t0), 3),
                    }
                    for w in (s.get("words") or [])
                ]
                sub_slice.append({**s, "start": round(max(0.0, st0 - t0), 3), "end": round(min(dur, st1 - t0), 3), "words": ws})
            sub_spec = {
                "meta": {"size": [W, H], "fps": FPS, "style": b.get("style") or meta.get("style") or "style1", "progress_bar": False},
                "beats": [b_local],
                "subtitles": sub_slice,
            }
            ck = _cache_key({"spec": sub_spec, "w": W, "h": H, "fps": FPS, "q": jpeg_quality})
            cpath = (cdir / f"{ck}.mp4") if cdir is not None else (out_p.parent / f".tmp_chunk_{i}_{ck}.mp4")
            if cdir is not None and _is_valid_mp4(cpath):
                hits += 1
            else:
                if cdir is not None and cpath.exists():
                    cpath.unlink()
                misses += 1
                html_str, rt = build_html(sub_spec, width=W, height=H)
                with tempfile.TemporaryDirectory() as td:
                    hp = Path(td) / f"beat_{i}.html"
                    hp.write_text(html_str, encoding="utf-8")
                    tmp_chunk = Path(td) / f"beat_{i}.mp4"
                    stats = _capture_html_to_mp4(hp, tmp_chunk, W, H, FPS, rt, jpeg_quality=jpeg_quality)
                    _atomic_copy_to_cache(tmp_chunk, cpath)
                total_render_s += stats["render_s"]
                total_frames += stats["frames"]
            chunk_paths.append(cpath)

        out_p.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory() as td:
            lst = Path(td) / "concat.txt"
            lst.write_text("\n".join(f"file '{_ffconcat_escape(p)}'" for p in chunk_paths) + "\n", encoding="utf-8")
            r = subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", "-movflags", "+faststart", str(out_p)],
                capture_output=True, text=True,
            )
            if r.returncode != 0:
                raise RuntimeError(f"FFmpeg concat failed: {r.stderr}")
        if cdir is None:
            for cp in chunk_paths:
                if cp.exists():
                    cp.unlink()
        _verify_mp4_integrity(out_p)
        total_dur = round(sum(float(b["duration_s"]) for b in beats), 3)
        return {
            "out": str(out_p),
            "mode": "chunked",
            "chunks": len(chunk_paths),
            "cache_hits": hits,
            "cache_misses": misses,
            "frames": total_frames,
            "duration_s": total_dur,
            "width": W,
            "height": H,
            "fps": FPS,
            "render_s": round(total_render_s, 3),
            "avg_fps": round(total_frames / max(0.001, total_render_s), 2) if total_frames else 0.0,
            "sec_per_video_sec": round(total_render_s / max(0.001, total_dur), 2) if total_frames else 0.0,
            "out_size_bytes": out_p.stat().st_size,
        }

    # Continuous single-timeline render (preserves overlapping carrier morphs!)
    ck = _cache_key({"spec": spec, "w": W, "h": H, "fps": FPS, "q": jpeg_quality})
    if cdir is not None:
        cached = cdir / f"seq_{ck}.mp4"
        if _is_valid_mp4(cached):
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_bytes(cached.read_bytes())
            return {
                "out": str(out_p),
                "mode": "continuous",
                "cache_hits": 1,
                "cache_misses": 0,
                "width": W,
                "height": H,
                "fps": FPS,
                "render_s": 0.0,
                "out_size_bytes": out_p.stat().st_size,
            }
        elif cached.exists():
            cached.unlink()
    else:
        cached = None

    html_str, rt = build_html(spec, width=W, height=H)
    with tempfile.TemporaryDirectory() as td:
        hp = Path(td) / "comp.html"
        hp.write_text(html_str, encoding="utf-8")
        stats = _capture_html_to_mp4(hp, out_p, W, H, FPS, rt, jpeg_quality=jpeg_quality)

    if cached is not None:
        _atomic_copy_to_cache(out_p, cached)
    return {
        "out": str(out_p),
        "mode": "continuous",
        "cache_hits": 0,
        "cache_misses": 1,
        **stats,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Modular Continuous HyperFrames/GSAP/SVG Scene Renderer")
    ap.add_argument("spec", nargs="?", help="Path to continuous scene JSON spec")
    ap.add_argument("--out", default="continuous_insert.mp4")
    ap.add_argument("--size", default=None, help="Override size WxH (e.g. 1280x720 or 1920x1080)")
    ap.add_argument("--fps", type=int, default=None)
    ap.add_argument("--jpeg-quality", type=int, default=92)
    ap.add_argument("--cache-dir", default=str(DEFAULT_CACHE_DIR))
    ap.add_argument("--no-cache", action="store_true")
    ap.add_argument("--chunked", action="store_true", help="Render each beat as an independent cached MP4 chunk and concat")
    ap.add_argument("--html-only", action="store_true", help="Write compiled offline HTML without rendering video")
    ap.add_argument("--validate-only", action="store_true")
    ap.add_argument("--list-templates", action="store_true")
    args = ap.parse_args()

    if args.list_templates:
        print(json.dumps(TEMPLATES, indent=2))
        return 0
    if not args.spec:
        ap.error("spec JSON path is required (unless --list-templates is passed)")

    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    errs = validate_spec(spec)
    if errs:
        print("VALIDATION FAILED:")
        for e in errs:
            print(" -", e)
        return 1
    if args.validate_only:
        print("VALIDATION PASSED: 0 error(s).")
        return 0

    W = H = None
    if args.size:
        W, H = (int(x) for x in args.size.lower().split("x"))

    if args.html_only:
        html_str, rt = build_html(spec, width=W, height=H)
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(html_str, encoding="utf-8")
        print(json.dumps({"out": str(out_p), "duration_s": round(rt, 3), "bytes": len(html_str.encode("utf-8"))}, indent=2))
        return 0

    stats = render_spec(
        spec,
        args.out,
        width=W,
        height=H,
        fps=args.fps,
        cache_dir=None if args.no_cache else args.cache_dir,
        use_cache=not args.no_cache,
        chunked=args.chunked,
        jpeg_quality=args.jpeg_quality,
    )
    print(json.dumps(stats, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
