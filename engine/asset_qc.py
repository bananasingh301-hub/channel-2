#!/usr/bin/env python3
"""
asset_qc.py - Channel 2 Pre-Render Plate Watermark QC Sheet Generator.

Builds qc_plates.png with 4x zoomed bottom-right corner watermark checks across all
downloaded Google Flow images (plates/ or raw_assets/).

CLI:
  python engine/asset_qc.py build-sheets projects/<slug>/geo_blueprint.json \
      --assets-dir projects/<slug> --out-dir projects/<slug>/qc_sheets
"""
from __future__ import annotations

import argparse
import glob
import json
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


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


def _find_plate_files(assets_dir: str) -> list[str]:
    files: list[str] = []
    for sub in ("plates", "raw_assets"):
        d = os.path.join(assets_dir, sub)
        if os.path.isdir(d):
            files.extend(
                p for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp")
                for p in glob.glob(os.path.join(d, ext))
            )
    if not files and os.path.isdir(assets_dir):
        files.extend(
            p for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp")
            for p in glob.glob(os.path.join(assets_dir, ext))
        )
    seen: set[str] = set()
    uniq: list[str] = []
    for p in sorted(files):
        ap = os.path.abspath(p)
        if ap not in seen:
            seen.add(ap)
            uniq.append(p)
    return uniq


def build_qc_sheets(blueprint_path: str | None, assets_dir: str, out_dir: str) -> dict:
    """Build qc_plates.png with 4x zoomed bottom-right corner watermark audit."""
    os.makedirs(out_dir, exist_ok=True)
    font = _load_font(18)
    font_sm = _load_font(14)

    plate_files = _find_plate_files(assets_dir)
    flagged_plates = []
    p_plates = None
    if plate_files:
        cols_p = min(3, max(1, len(plate_files)))
        rows_p = max(1, (len(plate_files) + cols_p - 1) // cols_p)
        pw_c, ph_c = 420, 260
        im_plates = Image.new("RGBA", (cols_p * pw_c + 20, rows_p * (ph_c + 34) + 52), (30, 32, 38, 255))
        dp = ImageDraw.Draw(im_plates)
        dp.text((14, 12), "QC: GOOGLE FLOW PLATES & 4X WATERMARK AUDIT", font=font, fill=(255, 160, 140, 255))
        for i, pp in enumerate(plate_files):
            r, c = divmod(i, cols_p)
            x0, y0 = 10 + c * pw_c, 48 + r * (ph_c + 34)
            try:
                pi = Image.open(pp).convert("RGB")
                susp, score = _corner_watermark_suspicion(np.array(pi))
                if susp:
                    flagged_plates.append({"plate": os.path.basename(pp), "corner_peak": score})
                _paste_fit(im_plates, pi.convert("RGBA"), (x0 + 6, y0 + 6, x0 + 230, y0 + ph_c - 6))
                cw_crop, ch_crop = max(40, int(pi.width * 0.20)), max(40, int(pi.height * 0.22))
                corner = pi.crop((pi.width - cw_crop, pi.height - ch_crop, pi.width, pi.height))
                _paste_fit(im_plates, corner.convert("RGBA"), (x0 + 236, y0 + 6, x0 + pw_c - 6, y0 + ph_c - 6))
                outline = (255, 70, 70, 255) if susp else (90, 200, 120, 255)
                dp.rectangle([x0 + 236, y0 + 6, x0 + pw_c - 6, y0 + ph_c - 6], outline=outline, width=3)
                dp.text((x0 + 8, y0 + ph_c + 2), f"{os.path.basename(pp)[:22]} [{'CHECK ' + str(score) if susp else 'OK'}]", font=font_sm, fill=outline)
            except Exception:
                pass
        p_plates = os.path.join(out_dir, "qc_plates.png")
        im_plates.convert("RGB").save(p_plates)

    report = {
        "qc_plates": p_plates,
        "plates_count": len(plate_files),
        "watermark_flagged_plates": flagged_plates,
    }
    with open(os.path.join(out_dir, "qc_report.json"), "w", encoding="utf-8") as rf:
        json.dump(report, rf, indent=2)
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Pre-Render Plate Watermark QC Generator (qc_plates.png).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    bs = sub.add_parser("build-sheets", help="Build qc_plates.png for pre-render watermark QC.")
    bs.add_argument("blueprint", nargs="?", default=None, help="Optional geo_blueprint.json path")
    bs.add_argument("--assets-dir", required=True, help="Project directory containing plates/ or raw_assets/")
    bs.add_argument("--out-dir", required=True, help="Output directory for qc_plates.png and qc_report.json")

    args = ap.parse_args()
    if args.cmd == "build-sheets":
        rep = build_qc_sheets(args.blueprint, args.assets_dir, args.out_dir)
        print(json.dumps(rep, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
