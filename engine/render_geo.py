#!/usr/bin/env python3
"""
render_geo.py - Lightweight Simple Motion Explainer Renderer for Channel 2 (Geopolitics).

Designed specifically for fast daily English geopolitics videos:
  - Dual-Style Mode Lock (style1 default clean anime vs style3 high-stakes impact)
  - Per-video dynamic character cutout pop/slide/pose swaps (NO limb rigging, NO hardcoded cast)
  - Real-time offline India-accurate animated maps via map_engine.py (Aksai Chin & PoK inside IND)
  - Highlighted editorial article cards via article_clip.py
  - Clean 2-way split panels (country vs country / figure vs figure)
  - Burned-in bold subtitles with #FFD166 active spoken word (NO leader clips, NO lower-third credits)
  - Built-in validation + stale-output cleanup + FFmpeg stream-integrity check

CLI:
  python engine/render_geo.py projects/<slug>/geo_blueprint.json --out projects/<slug>/silent.mp4
  python engine/render_geo.py projects/<slug>/geo_blueprint.json --validate-only
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import article_clip  # noqa: E402
import cast_manager  # noqa: E402
import map_engine  # noqa: E402


def _ease_out_back(u: float) -> float:
    u = max(0.0, min(1.0, u))
    c1, c3 = 1.70158, 2.70158
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def _ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for c in (
        ROOT / "Inter-ExtraBold.ttf",
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("C:/Windows/Fonts/segoeuib.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        Path("/Library/Fonts/Arial Bold.ttf"),
    ):
        if c.is_file():
            try:
                return ImageFont.truetype(str(c), size)
            except OSError:
                continue
    return ImageFont.load_default()


def _validate_stat_card(sid: str, sc: dict | None, errs: list[str]) -> None:
    if not isinstance(sc, dict):
        return
    anchor = str(sc.get("anchor") or "").strip().lower()
    if anchor and anchor not in ("top-right", "bottom-right"):
        errs.append(f"[{sid}] stat_card anchor '{anchor}' must be 'top-right' or 'bottom-right' (never center).")
    if not anchor and "x" in sc and "y" in sc:
        cx, cy = float(sc["x"]), float(sc["y"])
        if 0.38 <= cx <= 0.62 and 0.35 <= cy <= 0.65:
            errs.append(f"[{sid}] stat_card placed in center ({cx:.2f}, {cy:.2f}) — anchor to top-right or bottom-right only.")


def _validate_actors_style(sid: str, actors: list, style: str, errs: list[str]) -> bool:
    """Validate actor style lock and return True if any actor has pose swap / pose_cycle motion."""
    has_pose_motion = False
    for a in actors:
        if not isinstance(a, dict):
            continue
        if a.get("style") and a["style"] != style:
            errs.append(
                f"[{sid}] Style mismatch: scene is '{style}' but actor '{a.get('leader')}' is '{a['style']}'. "
                "Never mix Style 1 & Style 3 in the same frame."
            )
        if len(a.get("poses") or []) >= 2 or len(((a.get("pose_cycle") or {}).get("poses") or [])) >= 2:
            has_pose_motion = True
    return has_pose_motion


def validate_blueprint(bp: dict) -> list[str]:
    """Return list of blocking ERROR strings (empty list == PASS)."""
    errs: list[str] = []
    meta = bp.get("meta") or {}
    if "size" in meta and meta["size"] is not None:
        sz = meta["size"]
        if not isinstance(sz, (list, tuple)) or len(sz) != 2:
            errs.append(f"Invalid meta.size '{sz}' (expected [width, height]).")
        else:
            try:
                w, h = int(sz[0]), int(sz[1])
                if w < 160 or h < 120 or w % 2 != 0 or h % 2 != 0:
                    errs.append(f"meta.size {w}x{h} must be even integers >= 160x120 for H.264 yuv420p.")
            except (TypeError, ValueError):
                errs.append(f"Invalid meta.size dimensions: {sz!r}")
    if "fps" in meta and meta["fps"] is not None:
        fps_v = meta["fps"]
        if isinstance(fps_v, bool) or not isinstance(fps_v, (int, float)) or int(fps_v) <= 0 or int(fps_v) > 60:
            errs.append(f"Invalid meta.fps '{fps_v}' (must be integer 1..60).")

    scenes = bp.get("scenes") or []
    if not scenes:
        return errs + ["No scenes found in blueprint."]

    for s in scenes:
        sid = s.get("id", "?")
        t0, t1 = float(s.get("start", 0)), float(s.get("end", 0))
        dur = t1 - t0
        if dur <= 0:
            errs.append(f"[{sid}] Non-positive duration ({dur:.2f}s).")
        stype = s.get("type", "cutout")
        style = s.get("style", "style1")
        if style not in ("style1", "style3"):
            errs.append(f"[{sid}] Invalid style '{style}' (must be style1 or style3).")

        # Anti-slideshow rhythm check: static cutout scenes > 5.0s require pose swaps, pose_cycle, or stat_card
        if stype == "cutout":
            actors = s.get("actors") or []
            has_pose_motion = _validate_actors_style(sid, actors, style, errs)
            if dur > 5.0 and not has_pose_motion and not s.get("stat_card"):
                errs.append(f"[{sid}] Dead static cutout hold ({dur:.1f}s > 5.0s) without pose swap, pose_cycle, or stat_card.")
            _validate_stat_card(sid, s.get("stat_card"), errs)
        elif stype == "split":
            has_pose_motion = False
            for side_k in ("left", "right"):
                panel = s.get(side_k) or {}
                if _validate_actors_style(f"{sid}.{side_k}", panel.get("actors") or [], style, errs):
                    has_pose_motion = True
            if dur > 5.0 and not has_pose_motion:
                errs.append(f"[{sid}] Dead static split hold ({dur:.1f}s > 5.0s) without pose swap or pose_cycle.")
        elif stype == "ai_loop":
            # Allowed strictly for 3s 360p 1-take Omni 1.2 Flash stylized action/ambient loops (ZERO official leader clips / deepfakes)
            if not s.get("clip_path"):
                errs.append(f"[{sid}] 'ai_loop' scene requires 'clip_path' pointing to the 3s 360p loop MP4.")
            _validate_actors_style(sid, s.get("actors") or [], style, errs)
            _validate_stat_card(sid, s.get("stat_card"), errs)
        elif stype == "article":
            if not str(s.get("source") or "").strip():
                errs.append(f"[{sid}] Article scene missing required 'source' attribution.")
        elif stype == "continuous":
            has_clip = bool(s.get("clip_path"))
            has_spec = isinstance(s.get("continuous_spec"), dict)
            if not has_clip and not has_spec:
                errs.append(f"[{sid}] 'continuous' scene requires either 'clip_path' (pre-rendered insert MP4) or 'continuous_spec' (dict).")
            elif has_spec:
                import render_continuous  # local import avoids hard startup cost when unused
                for ce in render_continuous.validate_spec(s["continuous_spec"]):
                    errs.append(f"[{sid}] continuous_spec: {ce}")
        elif stype == "clip":
            errs.append(f"[{sid}] 'clip' scene type is disabled — Channel 2 forbids official leader clips, lower-third source credit bars, and deepfake AI speech.")
    return errs


def _make_bg(W: int, H: int, style: str, headline: str = "") -> Image.Image:
    if style == "style3":
        # Dramatic dark crimson-slate gradient
        top = np.array([28, 16, 20], dtype=np.float32)
        bot = np.array([10, 12, 18], dtype=np.float32)
    else:
        # Clean crisp slate-blue studio backdrop
        top = np.array([34, 48, 70], dtype=np.float32)
        bot = np.array([18, 25, 38], dtype=np.float32)
    yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
    arr = np.broadcast_to(top * (1.0 - yy) + bot * yy, (H, W, 3)).astype(np.uint8)
    img = Image.fromarray(arr.copy())
    draw = ImageDraw.Draw(img, "RGBA")
    # Subtle grid accents
    step = max(60, W // 18)
    line_col = (255, 255, 255, 14) if style == "style1" else (239, 68, 68, 20)
    for x in range(0, W, step):
        draw.line([(x, 0), (x, H)], fill=line_col, width=1)
    for y in range(0, H, step):
        draw.line([(0, y), (W, y)], fill=line_col, width=1)

    if headline:
        hfont = _load_font(max(26, int(H * 0.042)))
        bb = draw.textbbox((0, 0), headline.upper(), font=hfont)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        bx = int(W * 0.04)
        by = int(H * 0.045)
        bar_col = (59, 130, 246, 255) if style == "style1" else (220, 38, 38, 255)
        draw.rounded_rectangle([bx, by, bx + tw + 44, by + th + 24], radius=8, fill=bar_col)
        draw.text((bx + 22, by + 10), headline.upper(), font=hfont, fill=(255, 255, 255, 255))
    return img


def _load_rgba_cached(path: Path, cache: dict[str, Image.Image]) -> Image.Image | None:
    key = str(path)
    if key in cache:
        return cache[key]
    if not path.is_file():
        return None
    im = Image.open(path).convert("RGBA")
    cache[key] = im
    return im


def _resolve_actor_pose(actor: dict, local_t: float) -> tuple[str, float]:
    """Return (pose_name, seconds_since_last_swap) supporting both poses[] and rapid pose_cycle."""
    cycle = actor.get("pose_cycle")
    if isinstance(cycle, dict) and (cycle.get("poses") or []):
        cposes = [str(p) for p in cycle["poses"] if p]
        interval = max(0.10, float(cycle.get("interval_s", 0.45)))
        c_start = float(cycle.get("start", 0.0))
        c_end = cycle.get("end")
        if cposes and local_t >= c_start and (c_end is None or local_t <= float(c_end)):
            elapsed = max(0.0, local_t - c_start)
            step = int(elapsed / interval)
            idx = step % len(cposes)
            tau = elapsed - step * interval
            return cposes[idx], tau
        if cposes:
            return (cposes[0] if local_t < c_start else cposes[-1]), 999.0

    poses = sorted((actor.get("poses") or [{"at": 0.0, "pose": actor.get("pose", "neutral")}]), key=lambda p: float(p.get("at", 0.0)))
    cur_pose = str(poses[0].get("pose", "neutral"))
    swap_at = float(poses[0].get("at", 0.0))
    for p in poses:
        pat = float(p.get("at", 0.0))
        if local_t >= pat:
            cur_pose = str(p.get("pose", cur_pose))
            swap_at = pat
    return cur_pose, max(0.0, local_t - swap_at)


def _paste_actor(
    img: Image.Image,
    actor: dict,
    scene_style: str,
    local_t: float,
    cache: dict[str, Image.Image],
    cast_dir: Path | None = None,
) -> None:
    W, H = img.size
    leader = actor.get("leader", "")
    cur_pose, pose_tau = _resolve_actor_pose(actor, local_t)

    pose_paths = actor.get("pose_paths") or {}
    if cur_pose in pose_paths:
        path = Path(pose_paths[cur_pose])
    elif actor.get("image_path"):
        path = Path(actor["image_path"])
    else:
        path = cast_manager.resolve_pose_path(leader, scene_style, cur_pose, cast_dir=cast_dir)
    if not path:
        return
    spr = _load_rgba_cached(path, cache)
    if spr is None:
        return

    enter_dur = float(actor.get("enter_dur", 0.28))
    enter = actor.get("enter", "pop")
    u = min(1.0, max(0.0, local_t / max(0.05, enter_dur)))
    scale_mult = _ease_out_back(u) if enter == "pop" else 1.0
    x_off = 0.0
    if enter == "slide_left":
        x_off = -W * 0.28 * (1.0 - _ease_out_cubic(u))
    elif enter == "slide_right":
        x_off = W * 0.28 * (1.0 - _ease_out_cubic(u))

    # Crisp 0.10s +-5% squash-pop on every pose swap
    sx_pop, sy_pop = 1.0, 1.0
    if actor.get("squash_pop", True) and 0.0 <= pose_tau <= 0.10 and local_t >= 0.01:
        s_pop = math.sin(math.pi * (pose_tau / 0.10))
        sx_pop = 1.0 + 0.05 * s_pop
        sy_pop = 1.0 - 0.04 * s_pop

    base_h = H * float(actor.get("height_frac", 0.78)) * scale_mult
    target_h = max(32, int(round(base_h * sy_pop)))
    target_w = max(32, int(round(spr.width * (base_h / max(1, spr.height)) * sx_pop)))
    resized = spr.resize((target_w, target_h), Image.Resampling.LANCZOS)

    cx = float(actor.get("x", 0.5)) * W + x_off
    by = float(actor.get("y", 0.96)) * H
    px = int(round(cx - target_w * 0.5))
    py = int(round(by - target_h))
    img.paste(resized, (px, py), resized)

    # Optional crisp name label badge
    label = actor.get("label")
    if label:
        draw = ImageDraw.Draw(img, "RGBA")
        lf = _load_font(max(18, int(H * 0.025)))
        bb = draw.textbbox((0, 0), label.upper(), font=lf)
        lw, lh = bb[2] - bb[0], bb[3] - bb[1]
        lx = int(cx - (lw + 24) * 0.5)
        ly = min(H - lh - 24, int(by - lh - 30))
        draw.rounded_rectangle([lx, ly, lx + lw + 24, ly + lh + 12], radius=6, fill=(10, 14, 22, 225))
        draw.text((lx + 12, ly + 5), label.upper(), font=lf, fill=(255, 209, 102, 255))


def _draw_stat_card(img: Image.Image, card: dict, local_t: float) -> None:
    W, H = img.size
    draw = ImageDraw.Draw(img, "RGBA")
    u = _ease_out_back(min(1.0, local_t / 0.28))
    cw = int(W * float(card.get("width_frac", 0.34)) * u)
    ch = int(H * float(card.get("height_frac", 0.24)) * u)
    if cw < 20 or ch < 20:
        return
    anchor = str(card.get("anchor") or "").strip().lower()
    if anchor == "top-right":
        default_x, default_y = 0.80, 0.22
    elif anchor == "bottom-right":
        default_x, default_y = 0.80, 0.60
    else:
        default_x, default_y = 0.80, 0.24
    cx = int(float(card.get("x", default_x)) * W)
    cy = int(float(card.get("y", default_y)) * H)
    box = [cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2]
    accent = (255, 209, 102, 255)
    draw.rounded_rectangle(box, radius=14, fill=(12, 18, 28, 238), outline=accent, width=4)
    val = str(card.get("value", ""))
    sub = str(card.get("label", "")).upper()
    vfont = _load_font(max(24, int(ch * 0.36)))
    sfont = _load_font(max(16, int(ch * 0.14)))
    vbb = draw.textbbox((0, 0), val, font=vfont)
    sbb = draw.textbbox((0, 0), sub, font=sfont)
    draw.text((cx - (vbb[2] - vbb[0]) // 2, cy - (vbb[3] - vbb[1]) // 2 - int(ch * 0.10)), val, font=vfont, fill=(255, 255, 255, 255))
    draw.text((cx - (sbb[2] - sbb[0]) // 2, cy + int(ch * 0.16)), sub, font=sfont, fill=(255, 209, 102, 255))


def _draw_subtitle(img: Image.Image, subs: list[dict], global_t: float, portrait: bool) -> None:
    cue = next((c for c in subs if float(c["start"]) <= global_t <= float(c["end"])), None)
    if not cue:
        return
    W, H = img.size
    draw = ImageDraw.Draw(img, "RGBA")
    y_frac = float(cue.get("y", 0.76 if portrait else 0.88))
    fsize = max(28, int(H * float(cue.get("size_frac", 0.048))))
    font = _load_font(fsize)
    words = cue.get("words") or [{"word": w, "start": cue["start"], "end": cue["end"]} for w in str(cue.get("text", "")).split()]
    if not words:
        return
    space_w = draw.textlength(" ", font=font)
    total_w = sum(draw.textlength(w["word"].upper(), font=font) for w in words) + space_w * (len(words) - 1)
    x = (W - total_w) * 0.5
    y = y_frac * H
    for w in words:
        txt = w["word"].upper()
        active = float(w["start"]) <= global_t <= float(w["end"])
        spk = str(w.get("speaker") or cue.get("speaker") or "host").lower()
        active_col = (255, 209, 102, 255) if spk == "host" else (125, 211, 252, 255)
        fill = active_col if active else (255, 255, 255, 255)
        draw.text((x, y), txt, font=font, fill=fill, stroke_width=max(4, fsize // 10), stroke_fill=(10, 12, 16, 255))
        x += draw.textlength(txt, font=font) + space_w


def _open_clip_frames(clip_path: Path, W: int, H: int) -> list[np.ndarray]:
    cap = cv2.VideoCapture(str(clip_path))
    frames = []
    try:
        while True:
            ok, fr = cap.read()
            if not ok:
                break
            if fr.shape[1] != W or fr.shape[0] != H:
                fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_AREA)
            frames.append(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
    finally:
        cap.release()
    return frames


def render_video(bp: dict, out_path: Path) -> Path:
    errs = validate_blueprint(bp)
    if errs:
        raise ValueError("Blueprint validation failed:\n" + "\n".join(f" - {e}" for e in errs))

    meta = bp.get("meta") or {}
    W, H = [int(x) for x in meta.get("size", [1920, 1080])]
    fps = int(meta.get("fps", 30))
    portrait = H > W
    scenes = bp["scenes"]
    subs = bp.get("subtitles") or []
    runtime_s = float(meta.get("runtime_s") or max(float(s["end"]) for s in scenes))
    total_frames = max(1, int(round(runtime_s * fps)))

    sprite_cache: dict[str, Image.Image] = {}
    continuous_cache: dict[str, list[np.ndarray]] = {}
    cast_dir_raw = meta.get("cast_dir")
    cast_dir = Path(cast_dir_raw) if cast_dir_raw else None
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(fps), "-i", "-",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20",
        "-movflags", "+faststart",
        str(out_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    render_completed = False
    try:
        for fi in range(total_frames):
            gt = fi / float(fps)
            scene = next((s for s in scenes if float(s["start"]) <= gt < float(s["end"])), scenes[-1])
            s0, s1 = float(scene["start"]), float(scene["end"])
            lt = max(0.0, gt - s0)
            dur = max(0.01, s1 - s0)
            u = min(1.0, lt / dur)
            style = scene.get("style", "style1")
            stype = scene.get("type", "cutout")

            if stype == "map":
                b0 = scene.get("bbox_start") or scene.get("bbox") or [-20, -10, 140, 60]
                b1 = scene.get("bbox_end") or b0
                eu = u * u * (3.0 - 2.0 * u)
                bbox = [float(b0[k]) + (float(b1[k]) - float(b0[k])) * eu for k in range(4)]
                rgb = map_engine.render_map_frame(
                    W, H, bbox,
                    highlights=scene.get("highlights"),
                    routes=scene.get("routes"),
                    pins=scene.get("pins"),
                    style=style,
                    progress=u,
                    title=scene.get("headline", ""),
                )
                img = Image.fromarray(rgb)
            elif stype == "article":
                rgb = article_clip.render_article_card(
                    W, H,
                    source=scene.get("source", "OFFICIAL SOURCE"),
                    headline=scene.get("headline", ""),
                    body=scene.get("body", ""),
                    date_str=scene.get("date", ""),
                    highlight_phrase=scene.get("highlight", ""),
                    progress=u,
                    style=style,
                    screenshot_path=scene.get("screenshot_path"),
                    highlight_box=scene.get("highlight_box"),
                )
                img = Image.fromarray(rgb)
            elif stype == "split":
                img = Image.new("RGB", (W, H), (14, 18, 26))
                half = W // 2
                for side_idx, key in enumerate(("left", "right")):
                    panel = scene.get(key) or {}
                    pimg = _make_bg(half, H, style, panel.get("headline", ""))
                    for actor in panel.get("actors") or []:
                        _paste_actor(pimg, actor, style, lt, sprite_cache, cast_dir=cast_dir)
                    img.paste(pimg, (side_idx * half, 0))
                ImageDraw.Draw(img).line([(half, 0), (half, H)], fill=(255, 209, 102), width=6)
            elif stype == "ai_loop":
                sid_key = f"loop_{scene.get('id', id(scene))}"
                if sid_key not in continuous_cache:
                    cpath = Path(scene["clip_path"])
                    if not cpath.is_file():
                        raise FileNotFoundError(f"[{scene.get('id', '?')}] ai_loop clip_path not found: {cpath}")
                    continuous_cache[sid_key] = _open_clip_frames(cpath, W, H)
                lframes = continuous_cache[sid_key]
                if lframes:
                    lidx = int(round(lt * fps)) % len(lframes)
                    img = Image.fromarray(lframes[lidx])
                else:
                    img = _make_bg(W, H, style, scene.get("headline", ""))
                for actor in scene.get("actors") or []:
                    _paste_actor(img, actor, style, lt, sprite_cache, cast_dir=cast_dir)
                if scene.get("stat_card"):
                    _draw_stat_card(img, scene["stat_card"], lt)
            elif stype == "continuous":
                sid_key = str(scene.get("id", id(scene)))
                if sid_key not in continuous_cache:
                    if scene.get("clip_path"):
                        cpath = Path(scene["clip_path"])
                        if not cpath.is_file():
                            raise FileNotFoundError(f"[{sid_key}] continuous clip_path not found: {cpath}")
                        continuous_cache[sid_key] = _open_clip_frames(cpath, W, H)
                    else:
                        import tempfile
                        import render_continuous
                        cspec = dict(scene["continuous_spec"])
                        cmeta = dict(cspec.get("meta") or {})
                        cmeta.setdefault("size", [W, H])
                        cmeta.setdefault("fps", fps)
                        cmeta.setdefault("style", style)
                        cspec["meta"] = cmeta
                        with tempfile.TemporaryDirectory() as _td:
                            c_out = Path(_td) / f"cont_{sid_key}.mp4"
                            render_continuous.render_spec(cspec, c_out, width=W, height=H, fps=fps, use_cache=True)
                            continuous_cache[sid_key] = _open_clip_frames(c_out, W, H)
                cframes = continuous_cache[sid_key]
                if cframes:
                    cidx = min(len(cframes) - 1, max(0, int(round(lt * fps))))
                    img = Image.fromarray(cframes[cidx])
                else:
                    img = _make_bg(W, H, style, scene.get("headline", ""))
            else:
                img = _make_bg(W, H, style, scene.get("headline", ""))
                for actor in scene.get("actors") or []:
                    _paste_actor(img, actor, style, lt, sprite_cache, cast_dir=cast_dir)
                if scene.get("stat_card"):
                    _draw_stat_card(img, scene["stat_card"], lt)

            if subs and not (stype == "continuous" and bool(scene.get("burn_subtitles", False))):
                _draw_subtitle(img, subs, gt, portrait)

            proc.stdin.write(np.asarray(img, dtype=np.uint8).tobytes())
        render_completed = True
    finally:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()
        stderr = ""
        if proc.stderr:
            stderr = proc.stderr.read().decode("utf-8", errors="ignore")
            proc.stderr.close()
        rc = proc.wait()
        if render_completed and rc != 0:
            raise RuntimeError(f"FFmpeg encode failed (exit {rc}): {stderr}")

    # Stream integrity verification (imported best practice from Channel 1)
    chk = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out_path), "-f", "null", "-"], capture_output=True, text=True)
    if chk.returncode != 0 or (chk.stderr or "").strip():
        raise RuntimeError(f"Stream integrity check failed: {chk.stderr}")
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Simple Motion Explainer Renderer")
    ap.add_argument("blueprint", help="Path to geo_blueprint.json")
    ap.add_argument("--out", default="silent.mp4")
    ap.add_argument("--validate-only", action="store_true")
    args = ap.parse_args()

    bp = json.loads(Path(args.blueprint).read_text(encoding="utf-8"))
    errs = validate_blueprint(bp)
    if errs:
        print("VALIDATION FAILED:")
        for e in errs:
            print(" -", e)
        return 1
    if args.validate_only:
        print("VALIDATION PASSED: 0 error(s).")
        return 0
    out = render_video(bp, Path(args.out))
    print(f"Rendered verified video -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
