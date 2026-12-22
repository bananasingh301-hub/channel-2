#!/usr/bin/env python3
"""
render_geo.py - Pure Photorealistic DSLR Motion Renderer for Channel 2 (Geopolitics).

Combines Pure Photorealistic DSLR Documentary craft with kinetic camera/transition/FX motion:
  - Pure Photorealistic DSLR style ("dslr" default; legacy "ink"/"style1"/"style3" backward-compatible)
  - Auto shallow-DoF blur (plate_blur: "auto" -> 0px sharp when actors: [], sigma=4.8px with foreground subject)
  - Permanent recurring Narrator (cast/narrator/, legacy ink only, <= 20% cap) + per-video dynamic cast
  - Strict body-locked, naturally spaced acting life: Whisper-synced / speaking_windows lip-sync
    with breathing gaps (lip_open_s=0.22, lip_gap_s=0.28) and pose-change settle gap
    (pose_settle_gap_s=0.25) so explaining_talk never flaps machine-gun fast or jumps hands!
  - Mandatory 2.0s standard cuts / up to 4.0s active-motion holds / <= 6.0s map & article holds
  - Hard <= 20.0s total combined Playwright article cap across the entire video
  - Mandatory 3s 360p 1-take Omni 1.2 Flash ai_loop clips (>= 2 in Shorts <= 65s, >= max(2, runtime_s // 60) in long-form > 65s)
  - Hard anti-repetition plate caps (incl. split panels) + max 1 blank-grid cutout per episode
  - Virtual camera choreography (camera.keys[] with zoom 1.0-3.2x, pan, focus_target, handheld sway)
  - Screen-space stat_card rendering (AFTER camera crop so zooms NEVER slice off right-edge text!)
  - Smooth scene transitions (cut, crossfade, blur_cut, whip_pan, whip_blur, zoom_in, zoom_out, flash_cut, paper_rip, smoke_wipe)
  - Grounded life (eval_grounded_breathing, composite_directional_shadow, apply_subject_dof_blur, living_plate warp)
  - Diegetic explainer FX with real actor-position tracking (pointer_label, spinning_clock, target_reticle, fire_aura, smoke_plume, recoil_blast, sweat_drops)
  - Offline India-accurate animated maps (straight routes by default, sovereign-safe, Aksai Chin & PoK inside IND)
  - REAL Playwright-captured article screenshots ONLY (fake rectangular article boxes are hard-banned!)
  - Built-in validation (with disk file-existence check on CLI) + stale-output cleanup + FFmpeg stream-integrity check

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

import animlib  # noqa: E402
import article_clip  # noqa: E402
import cast_manager  # noqa: E402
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

VALID_STYLES = ("dslr", "ink", "style1", "style3")
VALID_CAMERA_ANGLES = (
    "eye_level",
    "TOP_DOWN",
    "OTS",
    "OTS_BACK_OF_HEAD",
    "CUTAWAY",
    "CUTAWAY_CROSS_SECTION",
    "low_angle",
    "high_angle",
    "side_profile",
    "split_screen",
)
VALID_TRANSITIONS = {
    "cut",
    "crossfade",
    "blur_cut",
    "whip_pan",
    "whip_blur",
    "zoom_in",
    "zoom_out",
    "flash_cut",
    "paper_rip",
    "smoke_wipe",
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
    ft0 = keys[0].get("focus_target")
    for k in keys[1:]:
        if abs(float(k.get("zoom", 1.0)) - z0) >= 0.04:
            return True
        pk = k.get("pan") or [0.5, 0.5]
        if abs(float(pk[0]) - float(p0[0])) >= 0.02 or abs(float(pk[1]) - float(p0[1])) >= 0.02:
            return True
        if k.get("focus_target") != ft0 and (k.get("focus_target") or ft0):
            return True
    return False


def _validate_actors_style(sid: str, actors: list, style: str, errs: list[str]) -> bool:
    """Validate actor style lock and return True if any actor has pose swap / pose_cycle / lip-sync / path motion."""
    has_motion = False
    for a in actors:
        if not isinstance(a, dict):
            continue
        ast = a.get("style")
        if ast and ast not in VALID_STYLES:
            errs.append(f"[{sid}] Invalid actor style '{ast}' (must be one of {VALID_STYLES}).")
        elif ast and {ast, style} == {"style1", "style3"}:
            errs.append(
                f"[{sid}] Style mismatch: scene is '{style}' but actor '{a.get('leader')}' is '{ast}'. "
                "Never mix style1 & style3 in the same frame."
            )
        if (
            len(a.get("poses") or []) >= 2
            or len(((a.get("pose_cycle") or {}).get("poses") or [])) >= 2
            or isinstance(a.get("path_move"), dict)
            or bool(a.get("speaking_windows"))
            or bool(a.get("lip_sync"))
        ):
            has_motion = True
    return has_motion


def validate_blueprint(bp: dict, check_files: bool = False) -> list[str]:
    """Return list of blocking ERROR strings (empty list == PASS).

    Set check_files=True (CLI default) to verify every referenced plate, screenshot_path, and clip_path exists on disk.
    """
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
    narrator_scenes = 0
    actor_scenes = 0
    blank_grid_cutouts = 0
    total_article_s = 0.0
    ai_loop_count = 0

    for s_idx, s in enumerate(scenes):
        sid = s.get("id", "?")
        t0, t1 = float(s.get("start", 0)), float(s.get("end", 0))
        dur = t1 - t0
        if dur <= 0:
            errs.append(f"[{sid}] Non-positive duration ({dur:.2f}s).")
        stype = s.get("type", "cutout")
        style = s.get("style", "dslr")
        if style not in VALID_STYLES:
            errs.append(f"[{sid}] Invalid style '{style}' (must be dslr, ink, style1, or style3).")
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
                            errs.append(
                                f"[{sid}] cards[{ci}] invalid kind/type '{ckind}' "
                                f"(valid: {sorted(valid_kinds)})."
                            )

        tr_out = s.get("transition_out")
        if isinstance(tr_out, dict):
            ttype = str(tr_out.get("type") or "cut").lower()
            if ttype not in VALID_TRANSITIONS:
                errs.append(f"[{sid}] Invalid transition_out.type '{ttype}'. Valid: {sorted(VALID_TRANSITIONS)}")

        has_narrator = any(
            isinstance(a, dict) and str(a.get("leader") or "").strip().lower() == "narrator"
            for a in (s.get("actors") or [])
        )
        if not has_narrator and stype == "split":
            for side_k in ("left", "right"):
                panel = s.get(side_k) or {}
                if any(
                    isinstance(a, dict) and str(a.get("leader") or "").strip().lower() == "narrator"
                    for a in (panel.get("actors") or [])
                ):
                    has_narrator = True
                    break
        if has_narrator:
            narrator_scenes += 1
        has_any_actor = any(isinstance(a, dict) for a in (s.get("actors") or []))
        if not has_any_actor and stype == "split":
            has_any_actor = any(
                any(isinstance(a, dict) for a in ((s.get(sk) or {}).get("actors") or []))
                for sk in ("left", "right")
            )
        if has_any_actor:
            actor_scenes += 1
        sz_meta = meta.get("size")
        is_portrait_meta = isinstance(sz_meta, (list, tuple)) and len(sz_meta) == 2 and sz_meta[1] > sz_meta[0]
        if (
            runtime_s <= 65.0
            and t0 < 2.5
            and has_narrator
            and not meta.get("allow_narrator_opener")
            and (runtime_s >= 5.0 or s_idx == 0 or is_portrait_meta)
        ):
            errs.append(
                f"[{sid}] Boring Short opener blocked: do not place permanent narrator in the opening 0-3s hook. "
                "Open frame 0.00s on a concrete unified visual gag/object plate or 3s hero clip."
            )
        if (runtime_s <= 65.0 or is_portrait_meta) and t0 < 0.25 and stype == "cutout" and not meta.get("allow_static_opener") and (runtime_s >= 5.0 or is_portrait_meta):
            if not (_has_camera_motion(s) or s.get("fx") or s.get("cards") or s.get("stat_card")):
                errs.append(
                    f"[{sid}] Kinetic cold open required: Frame 0 (0-3s) must start mid-action "
                    "(3s ai_loop hero clip, active camera punch/focus_target, diegetic card, or FX)."
                )

        plate_ref = str(s.get("plate") or "").strip()
        cam_angle = str(s.get("camera_angle") or "eye_level").strip().lower()
        if plate_ref:
            if check_files and not Path(plate_ref).is_file():
                errs.append(f"[{sid}] Missing plate file on disk: '{plate_ref}'.")
            plate_key = Path(plate_ref).name.lower()
            plate_counts[plate_key] = plate_counts.get(plate_key, 0) + 1
            if not s.get("allow_plate_reuse") and plate_counts[plate_key] > plate_cap:
                errs.append(
                    f"[{sid}] Anti-repetition cap exceeded: plate '{plate_key}' used {plate_counts[plate_key]} times "
                    f"(max {plate_cap} per video). Generate a fresh story-specific plate."
                )
            cur_sig = (plate_key, cam_angle)
            if not s.get("allow_plate_reuse") and prev_plate_sig is not None and cur_sig == prev_plate_sig:
                errs.append(
                    f"[{sid}] Back-to-back duplicate shot: repeats plate '{plate_key}' with same camera_angle '{cam_angle}'."
                )
            prev_plate_sig = cur_sig
        elif stype == "split":
            for side_k in ("left", "right"):
                panel = s.get(side_k) or {}
                p_ref = str(panel.get("plate") or "").strip()
                if p_ref:
                    if check_files and not Path(p_ref).is_file():
                        errs.append(f"[{sid}.{side_k}] Missing split panel plate file on disk: '{p_ref}'.")
                    p_key = Path(p_ref).name.lower()
                    plate_counts[p_key] = plate_counts.get(p_key, 0) + 1
                    if not s.get("allow_plate_reuse") and plate_counts[p_key] > plate_cap:
                        errs.append(
                            f"[{sid}.{side_k}] Anti-repetition cap exceeded: plate '{p_key}' used {plate_counts[p_key]} times "
                            f"(max {plate_cap} per video, including split panels). Generate a fresh story-specific plate."
                        )
            prev_plate_sig = None
        else:
            prev_plate_sig = None

        has_cam = _has_camera_motion(s)
        has_fx = bool(s.get("fx")) or bool(s.get("cards"))

        if stype == "cutout":
            if not plate_ref:
                blank_grid_cutouts += 1
            actors = s.get("actors") or []
            has_actor_motion = _validate_actors_style(sid, actors, style, errs)
            has_active_motion = has_actor_motion or has_cam or has_fx or bool(s.get("stat_card")) or bool(s.get("living_plate"))
            if dur > 2.0 and not has_active_motion:
                errs.append(
                    f"[{sid}] Static cutout hold ({dur:.2f}s > 2.0s mandatory cut limit) without camera.keys, pose_cycle/poses, speaking_windows, path_move, fx, or stat_card."
                )
            if dur > 4.0 and not s.get("allow_long_hold"):
                errs.append(
                    f"[{sid}] Cutout scene ({dur:.2f}s > 4.0s max active-hold ceiling) — split into a new camera angle or cut."
                )
            _validate_stat_card(sid, s.get("stat_card"), errs)
        elif stype == "split":
            has_actor_motion = False
            for side_k in ("left", "right"):
                panel = s.get(side_k) or {}
                if _validate_actors_style(f"{sid}.{side_k}", panel.get("actors") or [], style, errs):
                    has_actor_motion = True
            has_active_motion = has_actor_motion or has_cam or has_fx
            if dur > 2.0 and not has_active_motion:
                errs.append(
                    f"[{sid}] Static split hold ({dur:.2f}s > 2.0s mandatory cut limit) without camera.keys, pose_cycle/poses, speaking_windows, or fx."
                )
            if dur > 4.0 and not s.get("allow_long_hold"):
                errs.append(f"[{sid}] Split scene ({dur:.2f}s > 4.0s max active-hold ceiling).")
        elif stype == "map":
            if dur > 6.0 and not s.get("allow_long_hold"):
                errs.append(f"[{sid}] Map scene ({dur:.2f}s > 6.0s max hold) — split into a tighter zoom beat or cut.")
            _validate_stat_card(sid, s.get("stat_card"), errs)
        elif stype == "ai_loop":
            ai_loop_count += 1
            cpath = str(s.get("clip_path") or "").strip()
            if not cpath:
                errs.append(f"[{sid}] 'ai_loop' scene requires 'clip_path' pointing to the 3s 360p loop MP4.")
            elif check_files and not Path(cpath).is_file():
                errs.append(f"[{sid}] Missing ai_loop clip_path on disk: '{cpath}'.")
            _validate_actors_style(sid, s.get("actors") or [], style, errs)
            _validate_stat_card(sid, s.get("stat_card"), errs)
        elif stype == "article":
            total_article_s += max(0.0, dur)
            if dur > 6.0 and not s.get("allow_long_hold"):
                errs.append(f"[{sid}] Article scene ({dur:.2f}s > 6.0s max hold) — trim or cut after highlighter sweep.")
            if not str(s.get("source") or "").strip():
                errs.append(f"[{sid}] Article scene missing required 'source' attribution.")
            spath = str(s.get("screenshot_path") or "").strip()
            if not spath:
                errs.append(
                    f"[{sid}] Article scene requires real Playwright 'screenshot_path' "
                    "(fake rectangular text-only article boxes are banned — run engine/article_clip.py capture-url)."
                )
            elif check_files and not Path(spath).is_file():
                errs.append(f"[{sid}] Missing real article screenshot_path on disk: '{spath}'.")
        elif stype == "continuous":
            cpath = str(s.get("clip_path") or "").strip()
            has_clip = bool(cpath)
            has_spec = isinstance(s.get("continuous_spec"), dict)
            if not has_clip and not has_spec:
                errs.append(f"[{sid}] 'continuous' scene requires either 'clip_path' (pre-rendered insert MP4) or 'continuous_spec' (dict).")
            elif has_clip and check_files and not Path(cpath).is_file():
                errs.append(f"[{sid}] Missing continuous clip_path on disk: '{cpath}'.")
            elif has_spec:
                import render_continuous
                for ce in render_continuous.validate_spec(s["continuous_spec"]):
                    errs.append(f"[{sid}] continuous_spec: {ce}")
        elif stype == "clip":
            errs.append(f"[{sid}] 'clip' scene type is disabled — Channel 2 forbids official leader clips, lower-third source credit bars, and deepfake AI speech.")

    if total_article_s > MAX_TOTAL_ARTICLE_S + 1e-6:
        errs.append(
            f"Article screen-time cap exceeded: total type='article' duration is {total_article_s:.2f}s "
            f"(> {MAX_TOTAL_ARTICLE_S:.1f}s max across the entire video). Trim or replace excess article scenes."
        )

    if runtime_s >= 30.0 and not meta.get("allow_no_ai_loop"):
        min_ai_loops = 2 if runtime_s <= 65.0 else max(2, int(runtime_s // 60))
        if ai_loop_count < min_ai_loops:
            errs.append(
                f"Mandatory ai_loop floor not met: found {ai_loop_count} 'ai_loop' scene(s) "
                f"(need >= {min_ai_loops} mandatory 3s 360p 1-take Omni 1.2 Flash clip(s) for a {runtime_s:.0f}s episode)."
            )

    if len(scenes) >= 4 and blank_grid_cutouts > 1:
        errs.append(
            f"Blank-grid cap exceeded: {blank_grid_cutouts} cutout scenes have no 'plate' (max 1 per episode). "
            "Generate literal story-matched DSLR plates (or legacy ink plates) via Google Flow."
        )

    if len(scenes) >= 5:
        narr_share = narrator_scenes / float(len(scenes))
        max_narr = int(math.floor(len(scenes) * 0.20))
        if narrator_scenes > max_narr:
            errs.append(
                f"Narrator screen-time cap exceeded: narrator appears in {narrator_scenes}/{len(scenes)} scenes "
                f"({narr_share * 100.0:.1f}% > compulsory 20.0% max, allow <= {max_narr} scenes). "
                "Replace excess narrator beats with episode characters, fresh story plates, maps, article clippings, or props."
            )
    if len(scenes) >= 6 and not meta.get("allow_high_cutout_ratio"):
        actor_share = actor_scenes / float(len(scenes))
        max_actor = int(math.floor(len(scenes) * 0.40))
        if actor_scenes > max_actor:
            errs.append(
                f"Unified visual-gag ratio not met: pasted cutout actors appear in {actor_scenes}/{len(scenes)} scenes "
                f"({actor_share * 100.0:.1f}% > 40.0% max, allow <= {max_actor} scenes). "
                "Keep 60-65%+ of scenes as unified full-frame story-object plates, maps, zoomed articles, or ai_loops (actors: [])."
            )
    return errs


def _make_bg(
    W: int,
    H: int,
    style: str,
    headline: str = "",
    plate_path: str | None = None,
    plate_cache: dict[str, Image.Image] | None = None,
) -> Image.Image:
    if plate_path:
        p = Path(plate_path)
        if p.is_file():
            key = f"{p.resolve()}:{W}x{H}"
            if plate_cache is not None and key in plate_cache:
                img = plate_cache[key].copy()
            else:
                src = Image.open(p).convert("RGB")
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
        if style == "style3":
            top = np.array([34, 24, 30], dtype=np.float32)
            bot = np.array([18, 18, 26], dtype=np.float32)
        elif style == "dslr":
            top = np.array([24, 30, 38], dtype=np.float32)
            bot = np.array([12, 16, 22], dtype=np.float32)
        elif style == "ink":
            top = np.array([253, 250, 231], dtype=np.float32)
            bot = np.array([242, 236, 214], dtype=np.float32)
        else:
            top = np.array([34, 48, 70], dtype=np.float32)
            bot = np.array([18, 25, 38], dtype=np.float32)
        yy = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None, None]
        arr = np.broadcast_to(top * (1.0 - yy) + bot * yy, (H, W, 3)).astype(np.uint8)
        img = Image.fromarray(arr.copy())
        draw = ImageDraw.Draw(img, "RGBA")
        step = max(60, W // 18)
        if style == "ink":
            line_col = (26, 26, 26, 18)
        elif style in ("style1", "dslr"):
            line_col = (255, 255, 255, 14)
        else:
            line_col = (239, 68, 68, 20)
        for x in range(0, W, step):
            draw.line([(x, 0), (x, H)], fill=line_col, width=1)
        for y in range(0, H, step):
            draw.line([(0, y), (W, y)], fill=line_col, width=1)

    if headline:
        draw = ImageDraw.Draw(img, "RGBA")
        hfont = _load_font(max(26, int(H * 0.042)))
        bb = draw.textbbox((0, 0), headline.upper(), font=hfont)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        bx = int(W * 0.04)
        by = int(H * 0.045)
        if style == "ink":
            bar_col = (17, 17, 17, 245)
            txt_col = (255, 230, 25, 255)
        elif style == "dslr":
            bar_col = (15, 23, 42, 235)
            txt_col = (255, 209, 102, 255)
        elif style == "style1":
            bar_col = (59, 130, 246, 255)
            txt_col = (255, 255, 255, 255)
        else:
            bar_col = (220, 38, 38, 255)
            txt_col = (255, 255, 255, 255)
        draw.rounded_rectangle([bx, by, bx + tw + 44, by + th + 24], radius=8, fill=bar_col)
        draw.text((bx + 22, by + 10), headline.upper(), font=hfont, fill=txt_col)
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


def _is_actor_speaking(
    actor: dict,
    local_t: float,
    global_t: float,
    subs: list[dict] | None = None,
    pose_tau: float = 999.0,
) -> tuple[bool, bool, float]:
    """Return (is_speaking, mouth_open, beat_tau_s) with natural spacing & pose-change settle gap."""
    open_s = max(0.08, float(actor.get("lip_open_s", 0.22)))
    gap_s = max(0.08, float(actor.get("lip_gap_s", 0.28)))
    cycle_s = open_s + gap_s
    settle_s = max(0.0, float(actor.get("pose_settle_gap_s", 0.25)))
    settling = (local_t >= 0.05 and pose_tau < settle_s)

    wins = actor.get("speaking_windows")
    if isinstance(wins, list) and wins:
        for w in wins:
            if isinstance(w, (list, tuple)) and len(w) >= 2:
                w0, w1 = float(w[0]), float(w[1])
                if w0 <= local_t <= w1:
                    elapsed = local_t - w0
                    phase = elapsed % cycle_s
                    mouth_open = (not settling) and (phase < open_s)
                    return True, mouth_open, phase
        return False, False, 999.0

    leader = str(actor.get("leader") or "").lower()
    want_sync = actor.get("lip_sync")
    if want_sync is False:
        return False, False, 999.0
    if want_sync is None and not actor.get("talk_pose") and leader != "narrator":
        return False, False, 999.0

    if not subs:
        return False, False, 999.0
    actor_spk = str(actor.get("speaker") or ("host" if leader == "narrator" else leader)).lower()
    for cue in subs:
        if not (float(cue.get("start", 0.0)) <= global_t <= float(cue.get("end", 0.0))):
            continue
        words = cue.get("words") or []
        for wd in words:
            ws, we = float(wd.get("start", 0.0)), float(wd.get("end", 0.0))
            if ws <= global_t <= we:
                w_spk = str(wd.get("speaker") or cue.get("speaker") or "host").lower()
                if w_spk == actor_spk:
                    phase = local_t % cycle_s
                    mouth_open = (not settling) and (phase < open_s)
                    return True, mouth_open, (global_t - ws)
                return False, False, 999.0
    return False, False, 999.0


def _is_blinking(actor: dict, local_t: float) -> bool:
    blink_dur = max(0.06, float(actor.get("blink_dur", 0.12)))
    btimes = actor.get("blink_times")
    if isinstance(btimes, list) and btimes:
        for bt in btimes:
            dt = local_t - float(bt)
            if 0.0 <= dt <= blink_dur:
                return True
        return False

    interval = actor.get("blink_interval_s")
    if interval is None and actor.get("blink_pose"):
        interval = 3.2
    if interval is not None:
        iv = max(1.2, float(interval))
        if local_t >= 1.3:
            phase = (local_t - 1.3) % iv
            return phase <= blink_dur
    return False


def _resolve_acting_pose_path(
    actor: dict,
    base_pose: str,
    scene_style: str,
    cast_dir: Path | None,
    mouth_open: bool,
    blinking: bool,
) -> Path | None:
    """Resolve STRICT SAME-STANCE blink/talk PNG variants ONLY (zero cross-stance hand jumps)."""
    leader = actor.get("leader", "")
    pose_paths = actor.get("pose_paths") or {}

    def _try_exact(pose_name: str | None) -> Path | None:
        if not pose_name:
            return None
        if pose_name in pose_paths:
            p = Path(pose_paths[pose_name])
            return p if p.is_file() else None
        if leader:
            return cast_manager.resolve_pose_path(leader, scene_style, pose_name, cast_dir=cast_dir, allow_fallback=False)
        return None

    if blinking:
        for cand in (actor.get("blink_pose"), f"{base_pose}_blink"):
            hit = _try_exact(cand)
            if hit is not None:
                return hit

    if mouth_open:
        for cand in (actor.get("talk_pose"), f"{base_pose}_talk"):
            hit = _try_exact(cand)
            if hit is not None:
                return hit

    if base_pose in pose_paths:
        return Path(pose_paths[base_pose])
    if actor.get("image_path"):
        return Path(actor["image_path"])
    return cast_manager.resolve_pose_path(leader, scene_style, base_pose, cast_dir=cast_dir, allow_fallback=True)


def _eval_camera(scene: dict, local_t: float, dur: float, actors_pos: dict[str, tuple[float, float, float]]) -> tuple[float, float, float]:
    cam = scene.get("camera")
    if not isinstance(cam, dict):
        return (1.0, 0.5, 0.5)
    keys = sorted(cam.get("keys") or [], key=lambda k: float(k.get("t", 0.0)))

    def _resolve_key(k: dict) -> tuple[float, float, float]:
        z = max(1.0, min(3.2, float(k.get("zoom", 1.0))))
        ft = k.get("focus_target")
        if ft and isinstance(ft, str):
            aid, _, part = ft.partition(":")
            if aid in actors_pos:
                ax, ay_bot, ah = actors_pos[aid]
                part_low = part.lower()
                if part_low in ("head", "eyes", "mouth"):
                    return (z, ax, max(0.12, ay_bot - ah * 0.80))
                if part_low == "center":
                    return (z, ax, max(0.15, ay_bot - ah * 0.50))
                return (z, ax, max(0.15, ay_bot - ah * 0.55))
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
            t0 = float(keys[i].get("t", 0.0))
            t1 = float(keys[i + 1].get("t", dur))
            if t0 <= local_t <= t1:
                u = (local_t - t0) / max(1e-4, t1 - t0)
                ease = str(keys[i + 1].get("ease", "ease_in_out_cubic")).lower()
                if ease == "ease_out_cubic":
                    eu = _ease_out_cubic(u)
                elif ease == "linear":
                    eu = u
                else:
                    eu = _ease_in_out_cubic(u)
                z0, x0, y0 = _resolve_key(keys[i])
                z1, x1, y1 = _resolve_key(keys[i + 1])
                z = z0 + (z1 - z0) * eu
                px = x0 + (x1 - x0) * eu
                py = y0 + (y1 - y0) * eu
                break

    if cam.get("handheld"):
        hcfg = cam["handheld"] if isinstance(cam["handheld"], dict) else {}
        dx, dy, dz = procedural_fx.handheld_camera_offset(local_t, hcfg)
        px += dx
        py += dy
        z = max(1.0, min(3.2, z + dz))
    return (z, px, py)


def _apply_camera_crop(rgb: np.ndarray, zoom: float, pan_x: float, pan_y: float) -> np.ndarray:
    if zoom <= 1.001 and abs(pan_x - 0.5) < 1e-3 and abs(pan_y - 0.5) < 1e-3:
        return rgb
    H, W = rgb.shape[:2]
    cw = max(16.0, W / zoom)
    ch = max(16.0, H / zoom)
    cx = max(cw * 0.5, min(W - cw * 0.5, pan_x * W))
    cy = max(ch * 0.5, min(H - ch * 0.5, pan_y * H))
    x0 = cx - cw * 0.5
    y0 = cy - ch * 0.5
    M = np.array([[W / cw, 0.0, -x0 * (W / cw)], [0.0, H / ch, -y0 * (H / ch)]], dtype=np.float32)
    return cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _world_to_cropped_norm(wx: float, wy: float, zoom: float, pan_x: float, pan_y: float) -> tuple[float, float]:
    """Map normalized world coordinate (wx, wy) through _apply_camera_crop into normalized screen space."""
    if zoom <= 1.001 and abs(pan_x - 0.5) < 1e-3 and abs(pan_y - 0.5) < 1e-3:
        return (wx, wy)
    cw = 1.0 / zoom
    ch = 1.0 / zoom
    cx = max(cw * 0.5, min(1.0 - cw * 0.5, pan_x))
    cy = max(ch * 0.5, min(1.0 - ch * 0.5, pan_y))
    x0 = cx - cw * 0.5
    y0 = cy - ch * 0.5
    return ((wx - x0) / cw, (wy - y0) / ch)


def _paste_actor(
    img: Image.Image,
    actor: dict,
    scene_style: str,
    local_t: float,
    global_t: float,
    dur: float,
    cache: dict[str, Image.Image],
    cast_dir: Path | None = None,
    actors_pos: dict[str, tuple[float, float, float]] | None = None,
    subs: list[dict] | None = None,
) -> None:
    W, H = img.size
    leader = actor.get("leader", "")
    aid = str(actor.get("id") or leader or "actor")
    cur_pose, pose_tau = _resolve_actor_pose(actor, local_t)
    is_speaking, mouth_open, speak_tau = _is_actor_speaking(actor, local_t, global_t, subs, pose_tau=pose_tau)
    blinking = _is_blinking(actor, local_t)

    path = _resolve_acting_pose_path(actor, cur_pose, scene_style, cast_dir, mouth_open=mouth_open, blinking=blinking)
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

    ax_norm = float(actor.get("x", 0.5))
    ay_norm = float(actor.get("y", 0.96))
    h_frac = float(actor.get("height_frac", 0.78))
    pm = actor.get("path_move")
    if isinstance(pm, dict):
        pm_u = _ease_in_out_cubic(min(1.0, max(0.0, local_t / max(0.05, float(pm.get("dur", dur))))))
        p0 = pm.get("p0") or [ax_norm, ay_norm]
        p1 = pm.get("p1") or [ax_norm, ay_norm]
        s0 = float(pm.get("s0", 1.0))
        s1 = float(pm.get("s1", s0))
        ax_norm = float(p0[0]) + (float(p1[0]) - float(p0[0])) * pm_u
        ay_norm = float(p0[1]) + (float(p1[1]) - float(p0[1])) * pm_u
        scale_mult *= s0 + (s1 - s0) * pm_u

    sx_b, sy_b = 1.0, 1.0
    if actor.get("breathing", True) and not isinstance(pm, dict):
        _, sx_b, sy_b = procedural_fx.eval_grounded_breathing(local_t)

    sx_emp, sy_emp = 1.0, 1.0
    if actor.get("torso_emphasis", True) and is_speaking and not isinstance(pm, dict) and 0.0 <= speak_tau <= 0.14:
        e_pulse = math.sin(math.pi * (speak_tau / 0.14))
        sy_emp = 1.0 + 0.015 * e_pulse
        sx_emp = 1.0 - 0.006 * e_pulse

    sx_pop, sy_pop = 1.0, 1.0
    if actor.get("squash_pop", True) and 0.0 <= pose_tau <= 0.10 and local_t >= 0.01:
        s_pop = math.sin(math.pi * (pose_tau / 0.10))
        sx_pop = 1.0 + 0.05 * s_pop
        sy_pop = 1.0 - 0.04 * s_pop

    base_h = H * h_frac * scale_mult
    target_h = max(32, int(round(base_h * sy_b * sy_emp * sy_pop)))
    target_w = max(32, int(round(spr.width * (base_h / max(1, spr.height)) * sx_b * sx_emp * sx_pop)))
    resized = spr.resize((target_w, target_h), Image.Resampling.LANCZOS)

    cx = ax_norm * W + x_off
    by = ay_norm * H
    if actors_pos is not None:
        actors_pos[aid] = (cx / max(1.0, float(W)), by / max(1.0, float(H)), target_h / max(1.0, float(H)))

    if actor.get("shadow", False):
        arr_bg = np.asarray(img, dtype=np.uint8).copy()
        procedural_fx.composite_directional_shadow(arr_bg, np.asarray(resized, dtype=np.uint8), int(round(cx)), int(round(by)))
        img.paste(Image.fromarray(arr_bg))

    px = int(round(cx - target_w * 0.5))
    py = int(round(by - target_h))
    img.paste(resized, (px, py), resized)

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


def _dispatch_fx(
    rgb: np.ndarray,
    fx_list: list,
    local_t: float,
    font_path: str,
    W: int,
    H: int,
    stype: str = "cutout",
    actors_pos: dict[str, tuple[float, float, float]] | None = None,
    cam: tuple[float, float, float] = (1.0, 0.5, 0.5),
) -> None:
    """Apply diegetic cinematic_fx & procedural_fx overlays to an RGB frame in-place with real actor tracking."""
    zoom, pan_x, pan_y = cam
    apos = actors_pos or {}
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
            spec = dict(fx)
            aid = (
                spec.get("actor_id")
                or spec.get("target")
                or (spec.get("attach_to", {}).get("id") if isinstance(spec.get("attach_to"), dict) else None)
            )
            if aid and aid in apos and "pos" not in spec:
                ax, ay_bot, ah = apos[aid]
                sx, sy = _world_to_cropped_norm(ax, max(0.08, ay_bot - ah * 0.55), zoom, pan_x, pan_y)
                spec["pos"] = [sx, sy]
            cinematic_fx.draw_target_reticle(rgb, spec, local_t, {}, {}, (1.0, 0.5, 0.5), W, H)
        elif kind == "fire_aura":
            cinematic_fx.draw_fire_aura(rgb, fx, local_t, W, H)
        elif kind == "smoke_plume":
            procedural_fx.draw_procedural_smoke_plume(rgb, fx, local_t, W, H)
        elif kind == "recoil_blast":
            procedural_fx.draw_recoil_blast(rgb, fx, local_t, W, H)
        elif kind == "sweat_drops":
            spec = dict(fx)
            att = spec.get("attach_to") or ({"id": spec["target"]} if spec.get("target") else None)
            aid = att.get("id") if isinstance(att, dict) else spec.get("actor_id")
            if aid and aid in apos and "wx" not in spec:
                ax, ay_bot, ah = apos[aid]
                sx, sy = _world_to_cropped_norm(ax + ah * 0.10, max(0.08, ay_bot - ah * 0.84), zoom, pan_x, pan_y)
                spec["wx"], spec["wy"] = sx, sy
                spec.pop("attach_to", None)
                spec.pop("target", None)
            procedural_fx.draw_compact_sweat_drops(rgb, spec, local_t, {}, {}, (1.0, 0.5, 0.5), W, H)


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
        default_x, default_y = 0.79, 0.22
    elif anchor == "bottom-right":
        default_x, default_y = 0.79, 0.58
    else:
        default_x, default_y = 0.79, 0.22
    cx = int(float(card.get("x", default_x)) * W)
    cy = int(float(card.get("y", default_y)) * H)

    margin_x = max(20, int(W * 0.025))
    margin_top = max(20, int(H * 0.04))
    sub_safe_bot = int(H * (0.66 if H > W else 0.79))
    cx = max(margin_x + cw // 2, min(W - margin_x - cw // 2, cx))
    cy = max(margin_top + ch // 2, min(sub_safe_bot - ch // 2, cy))

    box = [cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2]
    accent = (255, 209, 102, 255)
    draw.rounded_rectangle(box, radius=14, fill=(12, 18, 28, 240), outline=accent, width=4)

    val = str(card.get("value", ""))
    sub = str(card.get("label", "")).upper()
    pad_w = max(16, int(cw * 0.10))
    max_tw = max(24, cw - pad_w)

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


def _render_scene_rgb(
    scene: dict,
    gt: float,
    W: int,
    H: int,
    fps: int,
    font_path: str,
    sprite_cache: dict[str, Image.Image],
    plate_cache: dict[str, Image.Image],
    continuous_cache: dict[str, list[np.ndarray]],
    cast_dir: Path | None,
    subs: list[dict] | None = None,
) -> np.ndarray:
    s0, s1 = float(scene["start"]), float(scene["end"])
    lt = max(0.0, gt - s0)
    dur = max(0.01, s1 - s0)
    u = min(1.0, lt / dur)
    style = scene.get("style", "dslr")
    stype = scene.get("type", "cutout")
    actors_pos: dict[str, tuple[float, float, float]] = {}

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
    elif stype == "split":
        img = Image.new("RGB", (W, H), (14, 18, 26))
        half = W // 2
        for side_idx, key in enumerate(("left", "right")):
            panel = scene.get(key) or {}
            pimg = _make_bg(half, H, style, panel.get("headline", ""), plate_path=panel.get("plate"), plate_cache=plate_cache)
            if panel.get("plate"):
                arr_sp = np.asarray(pimg, dtype=np.uint8)
                blur_src = panel if "plate_blur" in panel else scene
                arr_sp = procedural_fx.apply_subject_dof_blur(arr_sp, blur_src, panel.get("actors") or [])
                pimg = Image.fromarray(arr_sp)
            for actor in panel.get("actors") or []:
                _paste_actor(pimg, actor, style, lt, gt, dur, sprite_cache, cast_dir=cast_dir, subs=subs)
            img.paste(pimg, (side_idx * half, 0))
        ImageDraw.Draw(img).line([(half, 0), (half, H)], fill=(17, 17, 17) if style == "ink" else (255, 209, 102), width=6)
        rgb = np.asarray(img, dtype=np.uint8).copy()
    elif stype == "ai_loop":
        sid_key = f"loop_{scene.get('id', id(scene))}"
        if sid_key not in continuous_cache:
            cpath = Path(scene["clip_path"])
            if not cpath.is_file():
                raise FileNotFoundError(f"[{scene.get('id', '?')}] ai_loop clip_path not found: {cpath}")
            continuous_cache[sid_key] = _open_clip_frames(cpath, W, H)
        lframes = continuous_cache[sid_key]
        img = Image.fromarray(lframes[int(round(lt * fps)) % len(lframes)]) if lframes else _make_bg(W, H, style, scene.get("headline", ""))
        for actor in scene.get("actors") or []:
            _paste_actor(img, actor, style, lt, gt, dur, sprite_cache, cast_dir=cast_dir, actors_pos=actors_pos, subs=subs)
        rgb = np.asarray(img, dtype=np.uint8).copy()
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
                cmeta.setdefault("style", "style3" if style == "style3" else "style1")
                cspec["meta"] = cmeta
                with tempfile.TemporaryDirectory() as _td:
                    c_out = Path(_td) / f"cont_{sid_key}.mp4"
                    render_continuous.render_spec(cspec, c_out, width=W, height=H, fps=fps, use_cache=True)
                    continuous_cache[sid_key] = _open_clip_frames(c_out, W, H)
        cframes = continuous_cache[sid_key]
        if cframes:
            cidx = min(len(cframes) - 1, max(0, int(round(lt * fps))))
            rgb = cframes[cidx].copy()
        else:
            rgb = np.asarray(_make_bg(W, H, style, scene.get("headline", "")), dtype=np.uint8).copy()
    else:
        img = _make_bg(W, H, style, scene.get("headline", ""), plate_path=scene.get("plate"), plate_cache=plate_cache)
        if scene.get("plate"):
            arr_p = np.asarray(img, dtype=np.uint8)
            if scene.get("living_plate"):
                arr_p = procedural_fx.apply_living_mesh_warp(arr_p, lt, scene["living_plate"])
            arr_p = procedural_fx.apply_subject_dof_blur(arr_p, scene, scene.get("actors") or [])
            img = Image.fromarray(arr_p)
        for actor in scene.get("actors") or []:
            _paste_actor(img, actor, style, lt, gt, dur, sprite_cache, cast_dir=cast_dir, actors_pos=actors_pos, subs=subs)
        rgb = np.asarray(img, dtype=np.uint8).copy()

    zoom, pan_x, pan_y = _eval_camera(scene, lt, dur, actors_pos)
    rgb = _apply_camera_crop(rgb, zoom, pan_x, pan_y)

    if scene.get("stat_card") and stype in ("cutout", "ai_loop", "map"):
        s_img = Image.fromarray(rgb)
        _draw_stat_card(s_img, scene["stat_card"], lt)
        rgb = np.asarray(s_img, dtype=np.uint8).copy()

    if scene.get("cards"):
        if motion_cards is None:
            raise RuntimeError(
                f"[{scene.get('id', '?')}] Cannot render scene 'cards': engine/motion_cards.py unavailable"
                + (f" ({_MOTION_CARDS_IMPORT_ERR})" if _MOTION_CARDS_IMPORT_ERR else "")
            )
        for _card in scene["cards"]:
            if isinstance(_card, dict):
                _c = dict(_card)
                if "kind" not in _c and "type" in _c:
                    _c["kind"] = _c["type"]
                motion_cards.draw_motion_card(
                    rgb, _c, lt, font_path, {}, {}, {}, (zoom, pan_x, pan_y), W, H
                )

    if scene.get("fx"):
        _dispatch_fx(rgb, scene["fx"], lt, font_path, W, H, stype=stype, actors_pos=actors_pos, cam=(zoom, pan_x, pan_y))

    return rgb


def _apply_transition(img_a: np.ndarray, img_b: np.ndarray, ttype: str, u: float) -> np.ndarray:
    if ttype == "smoke_wipe":
        return cinematic_fx.tr_smoke_wipe(img_a, img_b, u)
    fn = animlib.TRANSITIONS.get(ttype)
    if fn is not None:
        return fn(img_a, img_b, u)
    return img_b if u >= 0.5 else img_a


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

    sprite_cache: dict[str, Image.Image] = {}
    plate_cache: dict[str, Image.Image] = {}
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
            s_idx = next((i for i, s in enumerate(scenes) if float(s["start"]) <= gt < float(s["end"])), len(scenes) - 1)
            scene = scenes[s_idx]
            rgb = _render_scene_rgb(scene, gt, W, H, fps, font_path, sprite_cache, plate_cache, continuous_cache, cast_dir, subs=subs)

            tr_out = scene.get("transition_out")
            if isinstance(tr_out, dict) and s_idx + 1 < len(scenes):
                ttype = str(tr_out.get("type") or "cut").lower()
                tdur = float(tr_out.get("dur", 0.0) or 0.0)
                if ttype != "cut" and tdur > 0.01:
                    s_end = float(scene["end"])
                    if gt >= s_end - tdur:
                        u_tr = max(0.0, min(1.0, (gt - (s_end - tdur)) / tdur))
                        next_rgb = _render_scene_rgb(scenes[s_idx + 1], float(scenes[s_idx + 1]["start"]), W, H, fps, font_path, sprite_cache, plate_cache, continuous_cache, cast_dir, subs=subs)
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
        stderr = ""
        if proc.stderr:
            stderr = proc.stderr.read().decode("utf-8", errors="ignore")
            proc.stderr.close()
        rc = proc.wait()
        if render_completed and rc != 0:
            raise RuntimeError(f"FFmpeg encode failed (exit {rc}): {stderr}")

    chk = subprocess.run(["ffmpeg", "-v", "error", "-i", str(out_path), "-f", "null", "-"], capture_output=True, text=True)
    if chk.returncode != 0 or (chk.stderr or "").strip():
        raise RuntimeError(f"Stream integrity check failed: {chk.stderr}")
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Pure Photorealistic DSLR Motion Renderer")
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
