#!/usr/bin/env python3
"""
asset_qc.py - Channel 2 Stage 4.5 Pre-Render 2-Sheet Asset QC Generator.

Ported from change- v3.0 baked-head 2-sheet QC (qc_plates.png + qc_cutouts.png) and adapted
for Channel 2's per-video dynamic dual-style cast (projects/<slug>/cast/).

Builds 2 crisp verification sheets before rendering:
  1. qc_plates.png  - Background plates + 4x zoomed bottom-right watermark audit
  2. qc_cutouts.png - All keyed character cutouts, props, and W2H hands on dark checkerboard
                      with [CROP_BOT] flags and magenta-fringe / hole visibility

CLI:
  python engine/asset_qc.py build-sheets projects/<slug>/geo_blueprint.json \
      --assets-dir projects/<slug> --out-dir projects/<slug>/qc_sheets
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if _SCRIPT_DIR not in sys.path:
    sys.path.insert(0, _SCRIPT_DIR)


def _load_font(px: int = 18):
    for cand in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ):
        if os.path.isfile(cand):
            try:
                return ImageFont.truetype(cand, px)
            except OSError:
                pass
    try:
        return ImageFont.load_default(size=max(8, int(px)))
    except TypeError:
        return ImageFont.load_default()


def despill_magenta_rgba(bgr: np.ndarray, key_thresh: float = 42.0) -> np.ndarray:
    """Unified #FF00FF magenta chroma-keyer with border-connected flood-fill & clean edge despill."""
    b = bgr[:, :, 0].astype(np.float32)
    g = bgr[:, :, 1].astype(np.float32)
    r = bgr[:, :, 2].astype(np.float32)

    magenta_score = np.minimum(r, b) - g
    bg_cand = ((magenta_score > 20.0) & (r > 160.0) & (b > 160.0) & (g < 195.0)).astype(np.uint8)
    _, labels = cv2.connectedComponents(bg_cand, connectivity=4)
    border_lbls = np.unique(np.concatenate([labels[0, :], labels[-1, :], labels[:, 0], labels[:, -1]]))
    border_lbls = border_lbls[border_lbls > 0]
    bg_mask = np.isin(labels, border_lbls)
    edge_mask = cv2.dilate(bg_mask.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0

    alpha = np.ones_like(magenta_score, dtype=np.float32)
    alpha[bg_mask] = 0.0
    feather_zone = edge_mask & ~bg_mask
    if feather_zone.any():
        alpha[feather_zone] = np.clip(1.0 - (magenta_score[feather_zone] - key_thresh) / 55.0, 0.0, 1.0)

    alpha_u8 = (alpha * 255.0).astype(np.uint8)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    alpha_u8 = cv2.morphologyEx(alpha_u8, cv2.MORPH_OPEN, kernel)
    alpha_u8 = cv2.GaussianBlur(alpha_u8, (3, 3), 0.6)
    alpha_u8[~(bg_mask | edge_mask)] = 255

    avg_rb = 0.5 * (r + b)
    spill = np.maximum(0.0, avg_rb - g)
    fringe = ((alpha_u8 < 245) & edge_mask).astype(np.float32)
    r_clean = np.clip(r - spill * 0.88 * fringe, 0, 255)
    b_clean = np.clip(b - spill * 0.94 * fringe, 0, 255)

    return np.dstack([
        b_clean.astype(np.uint8),
        g.astype(np.uint8),
        r_clean.astype(np.uint8),
        alpha_u8,
    ])


def keep_main_subject(bgra: np.ndarray, min_area_ratio: float = 0.015) -> np.ndarray:
    """Keep largest connected subject; auto-strip corner sparkles / Flow UI bars."""
    mask = (bgra[:, :, 3] > 25).astype(np.uint8)
    num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if num_labels <= 1:
        return bgra

    areas = stats[1:, cv2.CC_STAT_AREA]
    main_idx = int(np.argmax(areas)) + 1
    main_area = int(areas[main_idx - 1])
    h, w = mask.shape

    keep = np.zeros_like(mask)
    for idx in range(1, num_labels):
        area = int(stats[idx, cv2.CC_STAT_AREA])
        x, y, bw, bh, _ = stats[idx]
        in_bottom_right_ui = (x > w * 0.66 and y > h * 0.80)
        if idx == main_idx or (area >= main_area * min_area_ratio and not in_bottom_right_ui):
            keep[labels == idx] = 1

    keep_dil = cv2.dilate(keep, np.ones((5, 5), np.uint8), iterations=1)
    out = bgra.copy()
    out[:, :, 3] = (out[:, :, 3].astype(np.uint16) * keep_dil).astype(np.uint8)
    return out


def _as_rgba_array(rgba_or_path) -> np.ndarray:
    if isinstance(rgba_or_path, np.ndarray):
        return rgba_or_path
    if isinstance(rgba_or_path, Image.Image):
        return np.array(rgba_or_path.convert("RGBA"))
    return np.array(Image.open(rgba_or_path).convert("RGBA"))


def detect_cropped_bottom(rgba_or_path) -> dict:
    """Detect if a cutout is horizontally chopped at waist/thighs rather than showing full feet/shoes."""
    arr = _as_rgba_array(rgba_or_path)
    alpha = arr[..., 3] > 40
    ys, xs = np.where(alpha)
    if len(ys) < 20:
        return {"is_cropped_bottom": False, "bottom_span_frac": 0.0, "max_bottom_run_frac": 0.0}

    top_y, bot_y = int(ys.min()), int(ys.max())
    body_h = max(1, bot_y - top_y)
    body_w = max(1.0, float(np.percentile(xs, 98) - np.percentile(xs, 2)))

    band_y0 = max(top_y, bot_y - max(2, int(round(body_h * 0.025))))
    band = alpha[band_y0 : bot_y + 1, :]
    row_any = band.any(axis=0)
    b_xs = np.where(row_any)[0]
    if len(b_xs) == 0:
        return {"is_cropped_bottom": False, "bottom_span_frac": 0.0, "max_bottom_run_frac": 0.0}

    padded = np.concatenate([[0], row_any.astype(np.uint8), [0]])
    diffs = np.diff(padded)
    starts = np.where(diffs == 1)[0]
    ends = np.where(diffs == -1)[0]
    max_run = int((ends - starts).max()) if len(starts) else 0
    total_opaque_w = int(row_any.sum())

    max_run_frac = max_run / body_w
    bottom_span_frac = total_opaque_w / body_w
    is_cropped = (max_run_frac > 0.25) and (bottom_span_frac > 0.25)
    return {
        "is_cropped_bottom": bool(is_cropped),
        "bottom_span_frac": round(float(bottom_span_frac), 4),
        "max_bottom_run_frac": round(float(max_run_frac), 4),
    }


def detect_phone_screen_box(rgba_or_path) -> list[float] | None:
    """Detect the blank-white smartphone screen rectangle inside a W2H hand-holding-phone cutout."""
    arr = _as_rgba_array(rgba_or_path)
    h, w = arr.shape[:2]
    if h < 32 or w < 32:
        return None
    r = arr[..., 0].astype(np.int16)
    g = arr[..., 1].astype(np.int16)
    b = arr[..., 2].astype(np.int16)
    a = arr[..., 3]
    sat = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    white_mask = ((a > 200) & (r > 205) & (g > 205) & (b > 205) & (sat < 36)).astype(np.uint8)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    white_mask = cv2.morphologyEx(white_mask, cv2.MORPH_OPEN, kernel)

    num_labels, _, stats, _ = cv2.connectedComponentsWithStats(white_mask, connectivity=8)
    if num_labels <= 1:
        return None
    best = None
    best_area = 0
    total_area = float(h * w)
    for idx in range(1, num_labels):
        x, y, bw, bh, area = stats[idx]
        if area < total_area * 0.04:
            continue
        fill_ratio = area / max(1.0, float(bw * bh))
        aspect = bh / max(1.0, float(bw))
        if fill_ratio >= 0.72 and 1.15 <= aspect <= 2.65 and area > best_area:
            best_area = area
            best = (x, y, bw, bh)
    if best is None:
        return None
    x, y, bw, bh = best
    pad_x = max(2, int(round(bw * 0.025)))
    pad_y = max(2, int(round(bh * 0.020)))
    u0 = max(0.0, (x + pad_x) / float(w))
    v0 = max(0.0, (y + pad_y) / float(h))
    u1 = min(1.0, (x + bw - pad_x) / float(w))
    v1 = min(1.0, (y + bh - pad_y) / float(h))
    if u1 <= u0 + 0.05 or v1 <= v0 + 0.05:
        return None
    return [round(u0, 4), round(v0, 4), round(u1, 4), round(v1, 4)]


def _corner_watermark_suspicion(rgb: np.ndarray) -> tuple[bool, float]:
    h, w = rgb.shape[:2]
    roi = rgb[int(h * 0.90):h, int(w * 0.88):w]
    if roi.size == 0:
        return False, 0.0
    gray = roi.mean(axis=2).astype(np.float32)
    med = cv2.medianBlur(np.clip(gray, 0, 255).astype(np.uint8), 15).astype(np.float32)
    peak = float(np.percentile(np.abs(gray - med), 99.5))
    return peak > 28.0, round(peak, 1)


def _paste_fit(canvas: Image.Image, img: Image.Image, box: tuple[int, int, int, int]):
    x0, y0, x1, y1 = box
    bw, bh = max(1, x1 - x0), max(1, y1 - y0)
    scale = min(bw / max(img.width, 1), bh / max(img.height, 1))
    nw, nh = max(1, int(img.width * scale)), max(1, int(img.height * scale))
    res = img.resize((nw, nh), Image.LANCZOS)
    px = x0 + (bw - nw) // 2
    py = y0 + (bh - nh) // 2
    if res.mode == "RGBA":
        canvas.alpha_composite(res, (px, py))
    else:
        canvas.paste(res, (px, py))
    return (px, py, nw, nh)


def _collect_cutout_entries(bp: dict, assets_dir: str, blueprint_path: str | None = None) -> list[tuple[str, str]]:
    """Collect all keyed character/prop cutouts from blueprint sprites, project cast/, and keyed/."""
    entries: list[tuple[str, str]] = []
    seen: set[str] = set()

    def _add(label: str, path_str: str) -> None:
        if not path_str or not os.path.isfile(path_str):
            return
        ap = os.path.abspath(path_str)
        if ap not in seen:
            seen.add(ap)
            entries.append((label, path_str))

    bp_dir = os.path.dirname(os.path.abspath(blueprint_path)) if blueprint_path else assets_dir

    # 1. Explicit assets.sprites from blueprint
    for sid, sp in ((bp.get("assets") or {}).get("sprites") or {}).items():
        if not isinstance(sp, dict) or not sp.get("path"):
            continue
        rel = str(sp["path"])
        for cand in (rel, os.path.join(assets_dir, rel), os.path.join(bp_dir, rel)):
            if os.path.isfile(cand):
                _add(sid, cand)
                break

    # 2. Explicit actor image_path / pose_paths in scenes
    for sc in bp.get("scenes") or []:
        panels = [sc]
        if sc.get("type") == "split":
            panels = [sc.get("left") or {}, sc.get("right") or {}]
        for panel in panels:
            for a in panel.get("actors") or []:
                if not isinstance(a, dict):
                    continue
                lid = str(a.get("leader") or a.get("id") or "actor")
                if a.get("image_path"):
                    _add(lid, str(a["image_path"]))
                for pname, ppath in (a.get("pose_paths") or {}).items():
                    _add(f"{lid}:{pname}", str(ppath))

    # 3. Per-video dynamic cast directory (projects/<slug>/cast/<leader>/<style>/<pose>.png)
    cast_dirs = []
    meta_cast = (bp.get("meta") or {}).get("cast_dir")
    if meta_cast:
        cast_dirs.append(Path(meta_cast))
    cast_dirs.extend([Path(assets_dir) / "cast", Path(bp_dir) / "cast"])
    for cdir in cast_dirs:
        if cdir.is_dir():
            for png in sorted(cdir.rglob("*.png")):
                rel_lbl = str(png.relative_to(cdir).with_suffix("")).replace("\\", "/")
                _add(rel_lbl, str(png))

    # 4. Keyed directory fallback
    keyed_dir = Path(assets_dir) / "keyed"
    if keyed_dir.is_dir():
        for png in sorted(keyed_dir.glob("*.png")):
            _add(png.stem, str(png))

    return entries


def build_qc_sheets(blueprint_path: str | None, assets_dir: str, out_dir: str) -> dict:
    """Build Channel 2's 2 clean pre-render QC sheets: qc_plates.png and qc_cutouts.png."""
    os.makedirs(out_dir, exist_ok=True)
    bp = {}
    if blueprint_path and os.path.isfile(blueprint_path):
        with open(blueprint_path, "r", encoding="utf-8") as f:
            bp = json.load(f)

    font = _load_font(18)
    font_sm = _load_font(14)

    # 1. qc_plates.png — background plates + 4x bottom-right corner watermark check
    plates_dir = os.path.join(assets_dir, "plates")
    plate_files = sorted(
        p for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp")
        for p in glob.glob(os.path.join(plates_dir, ext))
    )
    flagged_plates = []
    p_plates = None
    if plate_files:
        cols_p = min(3, max(1, len(plate_files)))
        rows_p = max(1, (len(plate_files) + cols_p - 1) // cols_p)
        pw_c, ph_c = 420, 260
        im_plates = Image.new("RGBA", (cols_p * pw_c + 20, rows_p * (ph_c + 34) + 52), (30, 32, 38, 255))
        dp = ImageDraw.Draw(im_plates)
        dp.text((14, 12), "QC 1: BACKGROUND PLATES & 4X WATERMARK AUDIT", font=font, fill=(255, 160, 140, 255))
        for i, pp in enumerate(plate_files):
            r, c = divmod(i, cols_p)
            x0, y0 = 10 + c * pw_c, 48 + r * (ph_c + 34)
            try:
                pi = Image.open(pp).convert("RGB")
                susp, score = _corner_watermark_suspicion(np.array(pi))
                if susp:
                    flagged_plates.append({"plate": os.path.basename(pp), "corner_peak": score})
                _paste_fit(im_plates, pi.convert("RGBA"), (x0 + 6, y0 + 6, x0 + 230, y0 + ph_c - 6))
                cw_crop, ch_crop = max(40, int(pi.width * 0.14)), max(40, int(pi.height * 0.12))
                corner = pi.crop((pi.width - cw_crop, pi.height - ch_crop, pi.width, pi.height))
                _paste_fit(im_plates, corner.convert("RGBA"), (x0 + 236, y0 + 6, x0 + pw_c - 6, y0 + ph_c - 6))
                outline = (255, 70, 70, 255) if susp else (90, 200, 120, 255)
                dp.rectangle([x0 + 236, y0 + 6, x0 + pw_c - 6, y0 + ph_c - 6], outline=outline, width=3)
                dp.text((x0 + 8, y0 + ph_c + 2), f"{os.path.basename(pp)[:22]} [{'CHECK ' + str(score) if susp else 'OK'}]", font=font_sm, fill=outline)
            except Exception:
                pass
        p_plates = os.path.join(out_dir, "qc_plates.png")
        im_plates.convert("RGB").save(p_plates)

    # 2. qc_cutouts.png — all keyed characters, props, and W2H hands on dark checkerboard
    cutout_entries = _collect_cutout_entries(bp, assets_dir, blueprint_path=blueprint_path)
    p_cutouts = None
    cropped_cutouts = []
    if cutout_entries:
        cols_k = min(4, len(cutout_entries))
        rows_k = int(math.ceil(len(cutout_entries) / float(cols_k)))
        cw_k, ch_k = 360, 380
        im_k = Image.new("RGBA", (cols_k * cw_k, rows_k * ch_k + 46), (32, 34, 38, 255))
        dk = ImageDraw.Draw(im_k)
        dk.text((14, 12), "QC 2: KEYED CUTOUTS, DUAL-STYLE CONSISTENCY & [CROP_BOT] CHECK", font=font, fill=(130, 230, 170, 255))
        fk = _load_font(15)
        sq = 24
        for yy in range(46, rows_k * ch_k + 46, sq):
            for xx in range(0, cols_k * cw_k, sq):
                if ((xx // sq) + ((yy - 46) // sq)) % 2 == 0:
                    dk.rectangle([xx, yy, xx + sq - 1, yy + sq - 1], fill=(46, 48, 54, 255))
        for idx_k, (sid, fp) in enumerate(cutout_entries):
            rk, ck = divmod(idx_k, cols_k)
            x0, y0 = ck * cw_k, 46 + rk * ch_k
            dk.rectangle([x0, y0, x0 + cw_k - 1, y0 + ch_k - 1], outline=(100, 105, 115, 255), width=2)
            tag = sid
            try:
                cb = detect_cropped_bottom(fp)
                if cb.get("is_cropped_bottom"):
                    tag += " [CROP_BOT]"
                    cropped_cutouts.append(sid)
                _paste_fit(im_k, Image.open(fp).convert("RGBA"), (x0 + 10, y0 + 30, x0 + cw_k - 10, y0 + ch_k - 10))
            except Exception:
                pass
            dk.rectangle([x0 + 2, y0 + 2, x0 + cw_k - 3, y0 + 26], fill=(18, 20, 24, 230))
            dk.text((x0 + 8, y0 + 6), tag[:38], fill=(255, 200, 110, 255) if "[CROP_BOT]" in tag else (240, 240, 245, 255), font=fk)
        p_cutouts = os.path.join(out_dir, "qc_cutouts.png")
        im_k.convert("RGB").save(p_cutouts)

    report = {
        "qc_plates": p_plates,
        "qc_cutouts": p_cutouts,
        "plates_count": len(plate_files),
        "cutouts_count": len(cutout_entries),
        "watermark_flagged_plates": flagged_plates,
        "cropped_bottom_cutouts": cropped_cutouts,
    }
    with open(os.path.join(out_dir, "qc_report.json"), "w", encoding="utf-8") as rf:
        json.dump(report, rf, indent=2)
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Pre-Render 2-Sheet Asset QC Generator (qc_plates.png + qc_cutouts.png).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    bs = sub.add_parser("build-sheets", help="Build qc_plates.png and qc_cutouts.png for pre-render Asset QC.")
    bs.add_argument("blueprint", nargs="?", default=None, help="Optional geo_blueprint.json path")
    bs.add_argument("--assets-dir", required=True, help="Project directory or assets/ directory containing cast/, plates/, keyed/")
    bs.add_argument("--out-dir", required=True, help="Output directory for qc_plates.png, qc_cutouts.png, and qc_report.json")

    args = ap.parse_args()
    if args.cmd == "build-sheets":
        rep = build_qc_sheets(args.blueprint, args.assets_dir, args.out_dir)
        print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
