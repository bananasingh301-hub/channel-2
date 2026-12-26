#!/usr/bin/env python3
"""
render_geo.py - Streamlined Geopolitics Motion Renderer for Channel 2.

Places downloaded Google Flow images in order alongside:
  - Offline India-sovereign animated maps (Aksai Chin, Shaksgam Valley, PoK, Siachen inside IND)
  - Real Playwright-captured article screenshots (<= 20.0s combined cap)
  - HyperFrames / GSAP continuous inserts (type: "continuous")
  - Split-screen comparisons (type: "split")
  - Virtual camera choreography (camera.keys[] zoom 1.0-3.2x, pan, optional handheld sway)
  - Screen-space stat_card & optional motion_cards.py UI (top-right / bottom-right anchored)
  - Smooth scene transitions (cut, crossfade, blur_cut, whip_pan, whip_blur, zoom_in, zoom_out, flash_cut, paper_rip, smoke_wipe)
  - Diegetic FX (pointer_label, spinning_clock, target_reticle, fire_aura, smoke_plume, recoil_blast)
  - Single-host Finn subtitles (#FFD166 active spoken word)
  - Mandatory 2.0s static / 4.0s active-hold / 6.0s map & article caps + plate anti-repetition
  - Zero cutouts, zero sprites/actors/cast, zero cameos, zero ai_loop, zero leader clips

CLI:
  python engine/render_geo.py projects/<slug>/geo_blueprint.json --out projects/<slug>/silent.mp4
  python engine/render_geo.py projects/<slug>/geo_blueprint.json --validate-only
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import animlib  # noqa: E402
import article_clip  # noqa: E402
import cinematic_fx  # noqa: E402
import map_engine  # noqa: E402
import procedural_fx  # noqa: E402

_MOTION_CARDS_IMPORT_ERR: str | None = None
try:
    import motion_cards  # noqa: E402
    import card_3d  # noqa: E402
    card_3d.install_3d_cards(motion_cards)
except Exception as _mc_exc:
    motion_cards = None
    _MOTION_CARDS_IMPORT_ERR = f"{type(_mc_exc).__name__}: {_mc_exc}"
    print(f"[WARN] motion_cards/card_3d failed to import: {_MOTION_CARDS_IMPORT_ERR}", file=sys.stderr)

VALID_STYLES = ("default", "ink")
VALID_SCENE_TYPES = ("image", "map", "article", "split", "continuous")
VALID_CAMERA_ANGLES = (
    "eye_level", "TOP_DOWN", "OTS", "OTS_BACK_OF_HEAD",
    "CUTAWAY", "CUTAWAY_CROSS_SECTION", "low_angle",
    "high_angle", "side_profile", "split_screen",
)
VALID_TRANSITIONS = {
    "cut", "crossfade", "blur_cut", "whip_pan", "whip_blur",
    "zoom_in", "zoom_out", "flash_cut", "paper_rip", "smoke_wipe",
}
VALID_FX_KINDS = {
    "pointer_label", "spinning_clock", "target_reticle",
    "fire_aura", "smoke_plume", "recoil_blast",
}
MAX_TOTAL_ARTICLE_S = 20.0


def _ease_out_back(u: float) -> float:
    u = max(0.0, min(1.0, u))
    c1, c3 = 1.70158, 2.70158
    return 1.0 + c3 * ((u - 1.0) ** 3) + c1 * ((u - 1.0) ** 2)


def _ease_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 1.0 - (1.0 - u) ** 3


def _ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 4.0 * u * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) / 2.0


def _find_font_path() -> str:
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
            return str(c)
    return ""


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fp = _find_font_path()
    if fp:
        try:
            return ImageFont.truetype(fp, size)
        except OSError:
            pass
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


def _has_camera_motion(scene: dict) -> bool:
    cam = scene.get("camera")
    if not isinstance(cam, dict):
        return False
    keys = [k for k in (cam.get("keys") or []) if isinstance(k, dict)]
    if len(keys) < 2:
        return bool(cam.get("handheld"))
    z0 = float(keys[0].get("zoom", 1.0))
    p0 = keys[0].get("pan") or [0.5, 0.5]
    for k in keys[1:]:
        if abs(float(k.get("zoom", 1.0)) - z0) >= 0.04:
            return True
        pk = k.get("pan") or [0.5, 0.5]
        if abs(float(pk[0]) - float(p0[0])) >= 0.02 or abs(float(pk[1]) - float(p0[1])) >= 0.02:
            return True
    return False


def validate_blueprint(bp: dict, check_files: bool = False) -> list[str]:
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

    runtime_s = float(meta.get("runtime_s") or max((float(s.get("end", 0)) for s in scenes), default=0.0))
    plate_cap = 2 if runtime_s <= 65.0 else 3
    plate_counts: dict[str, int] = {}
    prev_plate_sig: tuple[str, str] | None = None
    blank_grid_images = 0
    total_article_s = 0.0

    for s in scenes:
        sid = s.get("id", "?")
        t0, t1 = float(s.get("start", 0)), float(s.get("end", 0))
        dur = t1 - t0
        if dur <= 0:
            errs.append(f"[{sid}] Non-positive duration ({dur:.2f}s).")
        stype = str(s.get("type", "image")).strip().lower()
        style = s.get("style", "default")
        if style not in VALID_STYLES:
            errs.append(f"[{sid}] Invalid style '{style}' (must be 'default' or 'ink'; legacy dslr/style1/style2/style3 are removed).")
        if s.get("cards"):
            if motion_cards is None:
                errs.append(
                    f"[{sid}] Scene defines 'cards' but engine/motion_cards.py failed to import"
                    + (f": {_MOTION_CARDS_IMPORT_ERR}" if _MOTION_CARDS_IMPORT_ERR else ".")
                )
            else:
                valid_kinds = getattr(motion_cards, "CARD_KINDS", ())
                for ci, c_item in enumerate(s["cards"]):
                    if isinstance(c_item, dict):
                        ckind = c_item.get("kind") or c_item.get("type")
                        if valid_kinds and ckind not in valid_kinds:
                            errs.append(f"[{sid}] cards[{ci}] invalid kind/type '{ckind}' (valid: {sorted(valid_kinds)}).")

        tr_out = s.get("transition_out")
        if isinstance(tr_out, dict):
            ttype = str(tr_out.get("type") or "cut").lower()
            if ttype not in VALID_TRANSITIONS:
                errs.append(f"[{sid}] Invalid transition_out.type '{ttype}'. Valid: {sorted(VALID_TRANSITIONS)}")

        sz_meta = meta.get("size")
        is_portrait_meta = isinstance(sz_meta, (list, tuple)) and len(sz_meta) == 2 and sz_meta[1] > sz_meta[0]
        if (runtime_s <= 65.0 or is_portrait_meta) and t0 < 0.25 and stype == "image" and not meta.get("allow_static_opener") and (runtime_s >= 5.0 or is_portrait_meta):
            if not (_has_camera_motion(s) or s.get("fx") or s.get("cards") or s.get("stat_card")):
                errs.append(f"[{sid}] Kinetic cold open required: Frame 0 (0-3s) must start mid-action (active camera punch, motion card, HyperFrame, or FX).")

        plate_ref = str(s.get("plate") or "").strip()
        cam_angle = str(s.get("camera_angle") or "eye_level").strip().lower()
        if plate_ref:
            if check_files and not Path(plate_ref).is_file():
                errs.append(f"[{sid}] Missing plate file on disk: '{plate_ref}'.")
            plate_key = Path(plate_ref).name.lower()
            plate_counts[plate_key] = plate_counts.get(plate_key, 0) + 1
            if not s.get("allow_plate_reuse") and plate_counts[plate_key] > plate_cap:
                errs.append(f"[{sid}] Anti-repetition cap exceeded: plate '{plate_key}' used {plate_counts[plate_key]} times (max {plate_cap} per video). Use a fresh downloaded image.")
            cur_sig = (plate_key, cam_angle)
            if not s.get("allow_plate_reuse") and prev_plate_sig is not None and cur_sig == prev_plate_sig:
                errs.append(f"[{sid}] Back-to-back duplicate shot: repeats plate '{plate_key}' with same camera_angle '{cam_angle}'.")
            prev_plate_sig = cur_sig
        elif stype == "split":
            for side_k in ("left", "right"):
                panel = s.get(side_k) or {}
                p_style = panel.get("style", "default")
                if p_style not in VALID_STYLES:
                    errs.append(f"[{sid}.{side_k}] Invalid split panel style '{p_style}' (must be 'default' or 'ink'; legacy dslr/style1/style2/style3 are removed).")
                p_ref = str(panel.get("plate") or "").strip()
                if p_ref:
                    if check_files and not Path(p_ref).is_file():
                        errs.append(f"[{sid}.{side_k}] Missing split panel plate file on disk: '{p_ref}'.")
                    p_key = Path(p_ref).name.lower()
                    plate_counts[p_key] = plate_counts.get(p_key, 0) + 1
                    if not s.get("allow_plate_reuse") and plate_counts[p_key] > plate_cap:
                        errs.append(f"[{sid}.{side_k}] Anti-repetition cap exceeded: plate '{p_key}' used {plate_counts[p_key]} times (max {plate_cap} per video, including split panels). Use a fresh downloaded image.")
            prev_plate_sig = None
        else:
            prev_plate_sig = None

        valid_fx_count = 0
        for fi, fx_item in enumerate(s.get("fx") or []):
            if not isinstance(fx_item, dict):
                continue
            fkind = str(fx_item.get("kind") or "").strip().lower()
            if fkind not in VALID_FX_KINDS:
                errs.append(f"[{sid}] fx[{fi}] unknown or removed kind '{fkind}' (valid: {sorted(VALID_FX_KINDS)}).")
            else:
                valid_fx_count += 1

        has_cam = _has_camera_motion(s)
        has_fx = (valid_fx_count > 0) or bool(s.get("cards"))

        if stype == "cutout":
            errs.append(f"[{sid}] 'cutout' scene type is removed — use type='image' with downloaded Google Flow plates.")
        elif stype == "image":
            if not plate_ref:
                blank_grid_images += 1
            if dur > 2.0 and not (has_cam or has_fx or bool(s.get("stat_card")) or bool(s.get("living_plate"))):
                errs.append(f"[{sid}] Static image hold ({dur:.2f}s > 2.0s mandatory cut limit) without camera.keys, fx, cards, stat_card, or living_plate.")
            if dur > 4.0 and not s.get("allow_long_hold"):
                errs.append(f"[{sid}] Image scene ({dur:.2f}s > 4.0s max active-hold ceiling) — split into a new camera angle or cut.")
            _validate_stat_card(sid, s.get("stat_card"), errs)
        elif stype == "split":
            if dur > 2.0 and not (has_cam or has_fx):
                errs.append(f"[{sid}] Static split hold ({dur:.2f}s > 2.0s mandatory cut limit) without camera.keys, fx, or cards.")
            if dur > 4.0 and not s.get("allow_long_hold"):
                errs.append(f"[{sid}] Split scene ({dur:.2f}s > 4.0s max active-hold ceiling).")
        elif stype == "map":
            if dur > 6.0 and not s.get("allow_long_hold"):
                errs.append(f"[{sid}] Map scene ({dur:.2f}s > 6.0s max hold) — split into a tighter zoom beat or cut.")
            _validate_stat_card(sid, s.get("stat_card"), errs)
        elif stype == "ai_loop":
            errs.append(f"[{sid}] 'ai_loop' scene type is disabled in v2 — Channel 2 forbids 3-second ai_loop videos.")
        elif stype == "article":
            total_article_s += max(0.0, dur)
            if dur > 6.0 and not s.get("allow_long_hold"):
                errs.append(f"[{sid}] Article scene ({dur:.2f}s > 6.0s max hold) — trim or cut after highlighter sweep.")
            if not str(s.get("source") or "").strip():
                errs.append(f"[{sid}] Article scene missing required 'source' attribution.")
            spath = str(s.get("screenshot_path") or "").strip()
            if not spath:
                errs.append(f"[{sid}] Article scene requires real Playwright 'screenshot_path' (fake rectangular text-only article boxes are banned — run engine/article_clip.py capture-url).")
            elif check_files and not Path(spath).is_file():
                errs.append(f"[{sid}] Missing real article screenshot_path on disk: '{spath}'.")
        elif stype == "continuous":
            cpath = str(s.get("clip_path") or "").strip()
            has_spec = isinstance(s.get("continuous_spec"), dict)
            if not cpath and not has_spec:
                errs.append(f"[{sid}] 'continuous' scene requires either 'clip_path' (pre-rendered insert MP4) or 'continuous_spec' (dict).")
            elif cpath and check_files and not Path(cpath).is_file():
                errs.append(f"[{sid}] Missing continuous clip_path on disk: '{cpath}'.")
            elif has_spec:
                import render_continuous
                for ce in render_continuous.validate_spec(s["continuous_spec"]):
                    errs.append(f"[{sid}] continuous_spec: {ce}")
        elif stype == "clip":
            errs.append(f"[{sid}] 'clip' scene type is disabled — Channel 2 forbids official leader clips, lower-third source credit bars, and deepfake AI speech.")
        else:
            errs.append(f"[{sid}] Unknown scene type '{stype}'. Valid: {VALID_SCENE_TYPES}.")

    if total_article_s > MAX_TOTAL_ARTICLE_S + 1e-6:
        errs.append(f"Article screen-time cap exceeded: total type='article' duration is {total_article_s:.2f}s (> {MAX_TOTAL_ARTICLE_S:.1f}s max across the entire video). Trim or replace excess article scenes.")
    if len(scenes) >= 4 and blank_grid_images > 1:
        errs.append(f"Blank-grid cap exceeded: {blank_grid_images} image scenes have no 'plate' (max 1 per episode). Supply downloaded Google Flow images for every visual beat.")

    # Timeline-gap check: prevent gaps from silently falling back to rendering scenes[-1].
    gap_tol_s = 0.05
    first_start = float(scenes[0].get("start", 0))
    if first_start > gap_tol_s:
        errs.append(f"Timeline gap before first scene '{scenes[0].get('id', '?')}' (starts at {first_start:.2f}s > 0.00s) — would silently render the last scene.")
    for prev_s, cur_s in zip(scenes, scenes[1:]):
        prev_end = float(prev_s.get("end", 0))
        cur_start = float(cur_s.get("start", 0))
        gap_s = cur_start - prev_end
        if gap_s > gap_tol_s:
            errs.append(
                f"Timeline gap between '{prev_s.get('id', '?')}' (end={prev_end:.2f}s) and "
                f"'{cur_s.get('id', '?')}' (start={cur_start:.2f}s): {gap_s:.2f}s gap would silently render the last scene."
            )
    return errs


def _make_bg(
    W: int,
    H: int,
    headline: str = "",
    plate_path: str | None = None,
    plate_cache: dict[str, Image.Image] | None = None,
) -> Image.Image:
    if plate_path:
        pp = Path(plate_path)
        if pp.is_file():
            key = f"{pp.resolve()}:{W}x{H}"
            if plate_cache is not None and key in plate_cache:
                img = plate_cache[key].copy()
            else:
                src = Image.open(pp).convert("RGB")
                scale = max(W / max(1, src.width), H / max(1, src.height))
                nw, nh = max(W, int(round(src.width * scale))), max(H, int(round(src.height * scale)))
                res = src.resize((nw, nh), Image.Resampling.LANCZOS)
                x0, y0 = (nw - W) // 2, (nh - H) // 2
                img = res.crop((x0, y0, x0 + W, y0 + H))
                if plate_cache is not None:
                    plate_cache[key] = img.copy()
        else:
            img = None
    else:
        img = None

    if img is None:
        top = np.array([24, 32, 46], dtype=np.float32)
        bot = np.array([12, 17, 26], dtype=np.float32)
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
        arr = np.broadcast_to(top * (1.0 - yy) + bot * yy, (H, W, 3)).astype(np.uint8)
        img = Image.fromarray(arr.copy())
        draw = ImageDraw.Draw(img, "RGBA")
        step = max(60, W // 18)
        line_col = (255, 255, 255, 14)
        for x in range(0, W, step):
            draw.line([(x, 0), (x, H)], fill=line_col, width=1)
        for y in range(0, H, step):
            draw.line([(0, y), (W, y)], fill=line_col, width=1)

    if headline:
        draw = ImageDraw.Draw(img, "RGBA")
        hfont = _load_font(max(26, int(H * 0.042)))
        bb = draw.textbbox((0, 0), headline.upper(), font=hfont)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        bx, by = int(W * 0.04), int(H * 0.045)
        draw.rounded_rectangle([bx, by, bx + tw + 44, by + th + 24], radius=8, fill=(15, 23, 42, 235))
        draw.text((bx + 22, by + 10), headline.upper(), font=hfont, fill=(255, 209, 102, 255))
    return img


def _eval_camera(scene: dict, local_t: float, dur: float) -> tuple[float, float, float]:
    cam = scene.get("camera")
    if not isinstance(cam, dict):
        return (1.0, 0.5, 0.5)
    keys = sorted(cam.get("keys") or [], key=lambda k: float(k.get("t", 0.0)))

    def _resolve_key(k: dict) -> tuple[float, float, float]:
        z = max(1.0, min(3.2, float(k.get("zoom", 1.0))))
        pan = k.get("pan") or [0.5, 0.5]
        return (z, float(pan[0]), float(pan[1]))

    if not keys:
        z, px, py = (1.0, 0.5, 0.5)
    elif len(keys) == 1 or local_t <= float(keys[0].get("t", 0.0)):
        z, px, py = _resolve_key(keys[0])
    elif local_t >= float(keys[-1].get("t", dur)):
        z, px, py = _resolve_key(keys[-1])
    else:
        z, px, py = _resolve_key(keys[0])
        for i in range(len(keys) - 1):
            t0, t1 = float(keys[i].get("t", 0.0)), float(keys[i + 1].get("t", dur))
            if t0 <= local_t <= t1:
                u = (local_t - t0) / max(1e-4, t1 - t0)
                ease = str(keys[i + 1].get("ease", "ease_in_out_cubic")).lower()
                eu = _ease_out_cubic(u) if ease == "ease_out_cubic" else (u if ease == "linear" else _ease_in_out_cubic(u))
                z0, x0, y0 = _resolve_key(keys[i])
                z1, x1, y1 = _resolve_key(keys[i + 1])
                z, px, py = z0 + (z1 - z0) * eu, x0 + (x1 - x0) * eu, y0 + (y1 - y0) * eu
                break

    if cam.get("handheld"):
        hcfg = cam["handheld"] if isinstance(cam["handheld"], dict) else {}
        dx, dy, dz = procedural_fx.handheld_camera_offset(local_t, hcfg)
        px, py, z = px + dx, py + dy, max(1.0, min(3.2, z + dz))
    return (z, px, py)


def _apply_camera_crop(rgb: np.ndarray, zoom: float, pan_x: float, pan_y: float) -> np.ndarray:
    if zoom <= 1.001 and abs(pan_x - 0.5) < 1e-3 and abs(pan_y - 0.5) < 1e-3:
        return rgb
    H, W = rgb.shape[:2]
    cw, ch = max(16.0, W / zoom), max(16.0, H / zoom)
    cx = max(cw * 0.5, min(W - cw * 0.5, pan_x * W))
    cy = max(ch * 0.5, min(H - ch * 0.5, pan_y * H))
    x0, y0 = cx - cw * 0.5, cy - ch * 0.5
    M = np.array([[W / cw, 0.0, -x0 * (W / cw)], [0.0, H / ch, -y0 * (H / ch)]], dtype=np.float32)
    return cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _dispatch_fx(rgb: np.ndarray, fx_list: list, local_t: float, font_path: str, W: int, H: int, stype: str = "image") -> None:
    """Apply diegetic cinematic_fx & procedural_fx overlays in-place."""
    for fx in fx_list or []:
        if not isinstance(fx, dict):
            continue
        kind = str(fx.get("kind") or "").lower()
        if kind == "pointer_label":
            cinematic_fx.draw_pointer_label(rgb, fx, local_t, font_path, W, H)
        elif kind == "spinning_clock":
            spec = dict(fx)
            if stype == "split" and "pos" not in spec:
                spec["pos"] = [0.88, 0.16]
                spec.setdefault("radius_frac", 0.11)
            cinematic_fx.draw_spinning_clock(rgb, spec, local_t, W, H)
        elif kind == "target_reticle":
            cinematic_fx.draw_target_reticle(rgb, dict(fx), local_t, {}, {}, (1.0, 0.5, 0.5), W, H)
        elif kind == "fire_aura":
            cinematic_fx.draw_fire_aura(rgb, fx, local_t, W, H)
        elif kind == "smoke_plume":
            procedural_fx.draw_procedural_smoke_plume(rgb, fx, local_t, W, H)
        elif kind == "recoil_blast":
            procedural_fx.draw_recoil_blast(rgb, fx, local_t, W, H)


def _draw_stat_card(img: Image.Image, card: dict, local_t: float) -> None:
    W, H = img.size
    draw = ImageDraw.Draw(img, "RGBA")
    u = _ease_out_back(min(1.0, local_t / 0.28))
    cw = int(W * float(card.get("width_frac", 0.34)) * u)
    ch = int(H * float(card.get("height_frac", 0.24)) * u)
    if cw < 20 or ch < 20:
        return
    anchor = str(card.get("anchor") or "").strip().lower()
    default_x, default_y = (0.79, 0.58) if anchor == "bottom-right" else (0.79, 0.22)
    cx = int(float(card.get("x", default_x)) * W)
    cy = int(float(card.get("y", default_y)) * H)
    margin_x, margin_top = max(20, int(W * 0.025)), max(20, int(H * 0.04))
    sub_safe_bot = int(H * (0.66 if H > W else 0.79))
    cx = max(margin_x + cw // 2, min(W - margin_x - cw // 2, cx))
    cy = max(margin_top + ch // 2, min(sub_safe_bot - ch // 2, cy))
    box = [cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2]
    draw.rounded_rectangle(box, radius=14, fill=(12, 18, 28, 240), outline=(255, 209, 102, 255), width=4)

    val, sub = str(card.get("value", "")), str(card.get("label", "")).upper()
    max_tw = max(24, cw - max(16, int(cw * 0.10)))
    v_sz = max(20, int(ch * 0.34))
    vfont = _load_font(v_sz)
    while v_sz > 14 and draw.textlength(val, font=vfont) > max_tw:
        v_sz -= 2
        vfont = _load_font(v_sz)
    s_sz = max(14, int(ch * 0.14))
    sfont = _load_font(s_sz)
    while s_sz > 11 and draw.textlength(sub, font=sfont) > max_tw:
        s_sz -= 1
        sfont = _load_font(s_sz)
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
    x, y = (W - total_w) * 0.5, y_frac * H
    for w in words:
        txt = w["word"].upper()
        active = float(w["start"]) <= global_t <= float(w["end"])
        fill = (255, 209, 102, 255) if active else (255, 255, 255, 255)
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


def _render_scene_rgb(scene: dict, gt: float, W: int, H: int, fps: int, font_path: str, plate_cache: dict[str, Image.Image], continuous_cache: dict[str, list[np.ndarray]]) -> np.ndarray:
    s0, s1 = float(scene["start"]), float(scene["end"])
    lt = max(0.0, gt - s0)
    dur = max(0.01, s1 - s0)
    u = min(1.0, lt / dur)
    stype = str(scene.get("type", "image")).strip().lower()

    if stype == "map":
        b0 = scene.get("bbox_start") or scene.get("bbox") or [-20, -10, 140, 60]
        b1 = scene.get("bbox_end") or b0
        eu = u * u * (3.0 - 2.0 * u)
        bbox = [float(b0[k]) + (float(b1[k]) - float(b0[k])) * eu for k in range(4)]
        rgb = map_engine.render_map_frame(W, H, bbox, highlights=scene.get("highlights"), routes=scene.get("routes"), pins=scene.get("pins"), style="ink", progress=u, title=scene.get("headline", ""))
    elif stype == "article":
        rgb = article_clip.render_article_card(W, H, source=scene.get("source", "OFFICIAL SOURCE"), headline=scene.get("headline", ""), body=scene.get("body", ""), date_str=scene.get("date", ""), highlight_phrase=scene.get("highlight", ""), progress=u, style="ink", screenshot_path=scene.get("screenshot_path"), highlight_box=scene.get("highlight_box"))
    elif stype == "split":
        img = Image.new("RGB", (W, H), (14, 18, 26))
        half = W // 2
        for side_idx, key in enumerate(("left", "right")):
            panel = scene.get(key) or {}
            pimg = _make_bg(half, H, panel.get("headline", ""), plate_path=panel.get("plate"), plate_cache=plate_cache)
            if panel.get("plate"):
                arr_sp = procedural_fx.apply_subject_dof_blur(np.asarray(pimg, dtype=np.uint8), panel if "plate_blur" in panel else scene)
                pimg = Image.fromarray(arr_sp)
            img.paste(pimg, (side_idx * half, 0))
        ImageDraw.Draw(img).line([(half, 0), (half, H)], fill=(255, 209, 102), width=6)
        rgb = np.asarray(img, dtype=np.uint8).copy()
    elif stype == "ai_loop":
        raise ValueError(f"[{scene.get('id', '?')}] 'ai_loop' scene type is disabled in v2 — Channel 2 forbids 3-second ai_loop videos.")
    elif stype == "cutout":
        raise ValueError(f"[{scene.get('id', '?')}] 'cutout' scene type is removed — use type='image' with downloaded Google Flow plates.")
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
                cmeta.setdefault("style", "default")
                cspec["meta"] = cmeta
                with tempfile.TemporaryDirectory() as _td:
                    c_out = Path(_td) / f"cont_{sid_key}.mp4"
                    render_continuous.render_spec(cspec, c_out, width=W, height=H, fps=fps, use_cache=True)
                    continuous_cache[sid_key] = _open_clip_frames(c_out, W, H)
        cframes = continuous_cache[sid_key]
        rgb = cframes[min(len(cframes) - 1, max(0, int(round(lt * fps))))].copy() if cframes else np.asarray(_make_bg(W, H, scene.get("headline", "")), dtype=np.uint8).copy()
    else:
        img = _make_bg(W, H, scene.get("headline", ""), plate_path=scene.get("plate"), plate_cache=plate_cache)
        if scene.get("plate"):
            arr_p = np.asarray(img, dtype=np.uint8)
            if scene.get("living_plate"):
                arr_p = procedural_fx.apply_living_mesh_warp(arr_p, lt, scene["living_plate"])
            arr_p = procedural_fx.apply_subject_dof_blur(arr_p, scene)
            img = Image.fromarray(arr_p)
        rgb = np.asarray(img, dtype=np.uint8).copy()

    zoom, pan_x, pan_y = _eval_camera(scene, lt, dur)
    rgb = _apply_camera_crop(rgb, zoom, pan_x, pan_y)
    if scene.get("stat_card") and stype in ("image", "map"):
        s_img = Image.fromarray(rgb)
        _draw_stat_card(s_img, scene["stat_card"], lt)
        rgb = np.asarray(s_img, dtype=np.uint8).copy()
    if scene.get("cards"):
        if motion_cards is None:
            raise RuntimeError(f"[{scene.get('id', '?')}] Cannot render scene 'cards': engine/motion_cards.py unavailable" + (f" ({_MOTION_CARDS_IMPORT_ERR})" if _MOTION_CARDS_IMPORT_ERR else ""))
        for _card in scene["cards"]:
            if isinstance(_card, dict):
                _c = dict(_card)
                if "kind" not in _c and "type" in _c:
                    _c["kind"] = _c["type"]
                motion_cards.draw_motion_card(rgb, _c, lt, font_path, {}, {}, {}, (zoom, pan_x, pan_y), W, H)
    if scene.get("fx"):
        _dispatch_fx(rgb, scene["fx"], lt, font_path, W, H, stype=stype)
    return rgb


def _apply_transition(img_a: np.ndarray, img_b: np.ndarray, ttype: str, u: float) -> np.ndarray:
    if ttype == "smoke_wipe":
        return cinematic_fx.tr_smoke_wipe(img_a, img_b, u)
    fn = animlib.TRANSITIONS.get(ttype)
    return fn(img_a, img_b, u) if fn is not None else (img_b if u >= 0.5 else img_a)


def render_video(bp: dict, out_path: Path) -> Path:
    errs = validate_blueprint(bp, check_files=False)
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
    font_path = _find_font_path()
    plate_cache: dict[str, Image.Image] = {}
    continuous_cache: dict[str, list[np.ndarray]] = {}
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if out_path.exists():
        out_path.unlink()

    cmd = [
        "ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264",
        "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", "20", "-movflags", "+faststart", str(out_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    assert proc.stdin is not None
    render_completed = False
    try:
        for fi in range(total_frames):
            gt = fi / float(fps)
            s_idx = next((i for i, s in enumerate(scenes) if float(s["start"]) <= gt < float(s["end"])), len(scenes) - 1)
            scene = scenes[s_idx]
            rgb = _render_scene_rgb(scene, gt, W, H, fps, font_path, plate_cache, continuous_cache)
            tr_out = scene.get("transition_out")
            if isinstance(tr_out, dict) and s_idx + 1 < len(scenes):
                ttype, tdur = str(tr_out.get("type") or "cut").lower(), float(tr_out.get("dur", 0.0) or 0.0)
                if ttype != "cut" and tdur > 0.01 and gt >= float(scene["end"]) - tdur:
                    u_tr = max(0.0, min(1.0, (gt - (float(scene["end"]) - tdur)) / tdur))
                    next_rgb = _render_scene_rgb(scenes[s_idx + 1], float(scenes[s_idx + 1]["start"]), W, H, fps, font_path, plate_cache, continuous_cache)
                    rgb = _apply_transition(rgb, next_rgb, ttype, u_tr)
            if subs and not (scene.get("type") == "continuous" and bool(scene.get("burn_subtitles", False))):
                img = Image.fromarray(rgb)
                _draw_subtitle(img, subs, gt, portrait)
                rgb = np.asarray(img, dtype=np.uint8)
            proc.stdin.write(rgb.tobytes())
        render_completed = True
    finally:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()
        stderr = proc.stderr.read().decode("utf-8", errors="ignore") if proc.stderr else ""
        if proc.stderr:
            proc.stderr.close()
        rc = proc.wait()
        if render_completed and rc != 0:
            raise RuntimeError(f"FFmpeg encode failed (exit {rc}): {stderr}")

    chk = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out_path), "-f", "null", "-"], capture_output=True, text=True)
    if chk.returncode != 0 or (chk.stderr or "").strip():
        raise RuntimeError(f"Stream integrity check failed: {chk.stderr}")
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Streamlined Geopolitics Motion Renderer")
    ap.add_argument("blueprint", help="Path to geo_blueprint.json")
    ap.add_argument("--out", default="silent.mp4")
    ap.add_argument("--validate-only", action="store_true")
    ap.add_argument("--no-file-check", action="store_true", help="Skip verifying plate/screenshot_path/clip_path existence on disk")
    args = ap.parse_args()
    bp = json.loads(Path(args.blueprint).read_text(encoding="utf-8"))
    errs = validate_blueprint(bp, check_files=not args.no_file_check)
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
