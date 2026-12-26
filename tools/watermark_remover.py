#!/usr/bin/env python3
"""
watermark_remover.py - Remove Gemini star watermarks and Flow 'AI' corner badges from plates and #FF00FF sprites.

Fixes:
  - Restricts detection to the bottom-right corner zone and adapts to medium-tone textured
    backgrounds (wood grain, colored pencil washes) so faint 4-pointed stars are reliably caught.
  - Uses calibrated reverse-alpha unblending (sub-pixel center/shape refinement + per-image alpha
    estimation + 1px AA rim-only heal) so sharp lines underneath the Gemini star stay crisp
    without a soft diamond blur, with automatic Telea inpainting fallback if residual star NCC
    remains high.
  - Orientation-aware bottom-right 'AI' badge detector (merges 'A'+'I' glyphs via morphological close
    and scales size bounds to image resolution so grey/white corner badges are reliably inpainted).
  - Reliably overwrites corner watermarks on #FF00FF sprites with solid flat (255, 0, 255)
    without brittle score cutoffs.
"""

import argparse
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

SUPERELLIPSE_P = 0.615
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def make_superstar_mask(
    shape: tuple[int, int],
    cx: float,
    cy: float,
    radius: float,
    p: float = SUPERELLIPSE_P,
    ss: int = 8,
) -> np.ndarray:
    h, w = shape
    ys = (np.arange(h * ss) + 0.5) / ss - 0.5
    xs = (np.arange(w * ss) + 0.5) / ss - 0.5
    dx = np.abs(xs[None, :] - cx) / radius
    dy = np.abs(ys[:, None] - cy) / radius
    inside = (dx ** p + dy ** p) <= 1.0
    return inside.reshape(h, ss, w, ss).mean(axis=(1, 3)).astype(np.float32)


def is_magenta_background(roi_rgb: np.ndarray) -> bool:
    border = np.concatenate(
        [roi_rgb[-16:, :].reshape(-1, 3), roi_rgb[:, -16:].reshape(-1, 3)], axis=0
    ).astype(np.int16)
    score = np.minimum(border[:, 0], border[:, 2]) - border[:, 1]
    return float(np.median(score)) > 140.0


def _detect_watermark_internal(
    roi_rgb: np.ndarray,
    radii: np.ndarray | None = None,
    prior_center: tuple[float, float] | None = None,
    prior_sigma: float | None = None,
) -> tuple[float, float, float, float, float]:
    """Locate (cx, cy, radius, raw_score, ncc_score) of the bright star in the bottom-right corner ROI."""
    gray = roi_rgb.mean(axis=2).astype(np.float32)
    rh, rw = roi_rgb.shape[:2]

    # Local median background suppresses dark ink lines AND adapts to textured wood, cream paper, and dark washes
    k_bg = min(95, max(15, (min(rh, rw) // 2) | 1))
    pad = k_bg // 2
    g_u8 = np.clip(gray, 0, 255).astype(np.uint8)
    g_pad = cv2.copyMakeBorder(g_u8, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    med = cv2.medianBlur(g_pad, k_bg)[pad:-pad, pad:-pad].astype(np.float32)
    bright_hp = np.maximum(0.0, gray - med)

    gx = cv2.Sobel(bright_hp, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(bright_hp, cv2.CV_32F, 0, 1, ksize=3)

    if radii is None:
        max_r = min(84, int(min(rh, rw) * 0.28))
        min_r = max(10, int(min(rh, rw) * 0.08))
        radii = np.linspace(min_r, max(min_r + 4, max_r), 16)

    px0, py0 = prior_center if prior_center is not None else (rw * 0.42, rh * 0.42)
    sigma = float(prior_sigma) if prior_sigma is not None else max(32.0, 0.26 * min(rh, rw))
    bright_bg = float(np.median(gray)) >= 180.0
    raw_thresh = 6.5 if bright_bg else 14.0
    ncc_thresh = 0.16 if bright_bg else 0.18

    best: tuple[float, float, float, float, float, float] | None = None
    best_raw: tuple[float, float, float, float] | None = None
    for r in radii:
        tmpl_size = int(np.ceil(r * 2.5))
        if tmpl_size % 2 == 1:
            tmpl_size += 1
        if tmpl_size >= min(rh, rw):
            continue
        half = tmpl_size / 2.0
        tmpl = make_superstar_mask((tmpl_size, tmpl_size), half, half, float(r), ss=4)
        tgx = cv2.Sobel(tmpl, cv2.CV_32F, 1, 0, ksize=3)
        tgy = cv2.Sobel(tmpl, cv2.CV_32F, 0, 1, ksize=3)
        norm = float(np.sqrt((tgx ** 2 + tgy ** 2).sum()))
        if norm == 0:
            continue
        raw_map = (
            cv2.matchTemplate(gx, tgx, cv2.TM_CCORR)
            + cv2.matchTemplate(gy, tgy, cv2.TM_CCORR)
        ) / norm
        ncc_map = 0.5 * (
            cv2.matchTemplate(gx, tgx, cv2.TM_CCOEFF_NORMED)
            + cv2.matchTemplate(gy, tgy, cv2.TM_CCOEFF_NORMED)
        )
        mh, mw = ncc_map.shape
        yy, xx = np.mgrid[0:mh, 0:mw]
        prior = np.exp(-(((xx + half - px0) ** 2 + (yy + half - py0) ** 2) / (2.0 * sigma * sigma))).astype(np.float32)
        weighted_ncc = ncc_map * (0.20 + 0.80 * prior)
        _, max_wncc, _, ncc_loc = cv2.minMaxLoc(weighted_ncc)
        raw_at_ncc = float(raw_map[ncc_loc[1], ncc_loc[0]])
        ncc_at_loc = float(ncc_map[ncc_loc[1], ncc_loc[0]])
        if raw_at_ncc > raw_thresh and ncc_at_loc >= ncc_thresh:
            if best is None or max_wncc > best[0]:
                best = (float(max_wncc), raw_at_ncc, ncc_at_loc, ncc_loc[0] + half, ncc_loc[1] + half, float(r))
        _, max_raw, _, raw_loc = cv2.minMaxLoc(raw_map)
        if best_raw is None or max_raw > best_raw[0]:
            best_raw = (float(max_raw), raw_loc[0] + half, raw_loc[1] + half, float(r))

    if best is not None:
        return best[3], best[4], best[5], best[1], best[2]
    if best_raw is not None:
        return best_raw[1], best_raw[2], best_raw[3], min(best_raw[0], raw_thresh), 0.0
    return rw * 0.42, rh * 0.42, min(rh, rw) * 0.16, 0.0, 0.0


def detect_watermark(
    roi_rgb: np.ndarray,
    radii: np.ndarray | None = None,
    prior_center: tuple[float, float] | None = None,
) -> tuple[float, float, float, float]:
    """Locate (cx, cy, radius, score) of the bright star in the bottom-right corner ROI."""
    cx, cy, r, raw_score, _ = _detect_watermark_internal(roi_rgb, radii=radii, prior_center=prior_center)
    return cx, cy, r, raw_score


def clean_magenta_corner(roi_rgb: np.ndarray, force: bool = False) -> tuple[np.ndarray, str]:
    """Detect any isolated non-magenta watermark blob in the bottom-right corner and fill #FF00FF."""
    roi_u8 = roi_rgb.astype(np.uint8).copy()
    rh, rw = roi_u8.shape[:2]
    r, g, b = roi_u8[..., 0].astype(np.int16), roi_u8[..., 1].astype(np.int16), roi_u8[..., 2].astype(np.int16)
    mag_score = np.minimum(r, b) - g
    bg_mag = float(np.median(mag_score))
    # Adaptive cutoff catches translucent white stars and grey 'AI' badges on compressed Flow magenta
    non_mag = (mag_score < min(230.0, bg_mag - 12.0)).astype(np.uint8)

    # Only clear components that do NOT touch the top or left edges of the corner ROI (so main sprite is safe)
    n_lbl, labels, stats, _ = cv2.connectedComponentsWithStats(non_mag, connectivity=8)
    cleared = 0
    for i in range(1, n_lbl):
        x, y, bw, bh, area = stats[i]
        touches_subject_edge = (x == 0) or (y == 0)
        if touches_subject_edge:
            continue
        # Ignore 1-2px edge JPEG compression slivers hugging the outer frame edge
        if (x + bw >= rw - 1 and bw <= 2) or (y + bh >= rh - 1 and bh <= 2):
            continue
        if area >= 12:
            x0, y0 = max(0, x - 4), max(0, y - 4)
            x1, y1 = min(rw, x + bw + 4), min(rh, y + bh + 4)
            roi_u8[y0:y1, x0:x1] = (255, 0, 255)
            cleared += 1

    if cleared > 0:
        return roi_u8, f"chroma-magenta cleared {cleared} corner blob(s)"

    # Even if a dense 3x3/4x4 sheet cell touches the ROI border (so connected-component clearing skipped it),
    # always run targeted star detection in the bottom-right corner so Gemini watermarks never leak onto sheet frames.
    if True:
        cx, cy, radius, score = detect_watermark(roi_rgb)
        star_thresh = 14.0 if not force else 12.0
        if score > star_thresh:
            star_m = make_superstar_mask((rh, rw), cx, cy, radius * 1.15, ss=4)
            mask = cv2.dilate((star_m > 0.05).astype(np.uint8) * 255, np.ones((5, 5), np.uint8), iterations=1)
            mag_bg = (mask > 0) & (mag_score >= 120)
            fg_hit = (mask > 0) & (mag_score < 120)
            if fg_hit.any():
                roi_u8 = cv2.inpaint(roi_u8, (fg_hit.astype(np.uint8) * 255), 4, cv2.INPAINT_TELEA)
            if mag_bg.any():
                roi_u8[mag_bg] = (255, 0, 255)
            return roi_u8, f"chroma-magenta targeted cleanup (score={score:.1f})"

    return roi_u8, "chroma-magenta already clean"


def _estimate_star_alpha(crop_f: np.ndarray, sm: np.ndarray) -> tuple[float | None, float]:
    """Estimate white-overlay blend alpha from inside-vs-outside star boundary pairs.

    Returns (alpha_or_None, median_white_headroom).
    """
    inner = cv2.erode((sm > 0.99).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    edge_in = (sm > 0.92) & (~inner)
    dil1 = cv2.dilate((sm > 0.05).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    dil2 = cv2.dilate((sm > 0.05).astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
    edge_out = dil2 & (~dil1)
    out_f = edge_out.astype(np.float32)
    out_sum = cv2.boxFilter(crop_f * out_f[..., None], -1, (15, 15), normalize=False)
    out_cnt = cv2.boxFilter(out_f, -1, (15, 15), normalize=False)
    valid = edge_in & (out_cnt > 2.0)
    if int(valid.sum()) < 15:
        return None, 0.0
    bg_est = out_sum[valid] / out_cnt[valid, None]
    fg = crop_f[valid]
    headroom = float(np.median(255.0 - bg_est))
    if headroom < 12.0:
        return None, headroom
    a_est = (fg - bg_est) / np.maximum(255.0 - bg_est, 15.0)
    med_a = float(np.median(a_est))
    if not np.isfinite(med_a):
        return None, headroom
    return float(np.clip(med_a, 0.12, 0.65)), headroom


def _reverse_alpha_unblend_star(
    roi_rgb: np.ndarray,
    cx: float,
    cy: float,
    r_init: float,
    r_locked: bool = False,
) -> tuple[np.ndarray, str, bool]:
    """Invert white semi-transparent Gemini star blend while preserving underlying crisp detail.

    Returns (cleaned_roi_u8, info_tag, applied_unblend).
    """
    rh, rw = roi_rgb.shape[:2]
    roi_f = roi_rgb.astype(np.float32)
    span = int(np.ceil(r_init * 2.1))
    x0, y0 = max(0, int(round(cx)) - span), max(0, int(round(cy)) - span)
    x1, y1 = min(rw, int(round(cx)) + span), min(rh, int(round(cy)) + span)
    crop = roi_f[y0:y1, x0:x1]
    ch, cw = crop.shape[:2]
    lcx, lcy = cx - x0, cy - y0

    sm0 = make_superstar_mask((ch, cw), lcx, lcy, r_init, p=SUPERELLIPSE_P, ss=4)
    alpha0, headroom = _estimate_star_alpha(crop, sm0)
    if alpha0 is None:
        return roi_rgb.astype(np.uint8).copy(), f"unblend skipped (headroom={headroom:.1f})", False

    # Refine sub-pixel center, radius, and superellipse exponent by minimizing rim Laplacian spike
    r_cands = (r_init,) if r_locked else tuple(r_init * m for m in (0.94, 0.97, 1.00, 1.03))
    p_cands = (SUPERELLIPSE_P, 0.64, 0.66)
    d_cands = (-0.5, 0.0, 0.5, 1.0)
    best: tuple[float, float, float, float, float] | None = None
    for p_exp in p_cands:
        for r_val in r_cands:
            for dx in d_cands:
                for dy in d_cands:
                    sm_t = make_superstar_mask((ch, cw), lcx + dx, lcy + dy, r_val, p=p_exp, ss=4)
                    am_t = np.clip(alpha0 * sm_t[..., None], 0.0, 0.85)
                    rec_g = np.clip((crop - 255.0 * am_t) / (1.0 - am_t), 0.0, 255.0).mean(axis=2)
                    lap = np.abs(cv2.Laplacian(rec_g, cv2.CV_32F, ksize=3))
                    band = cv2.dilate(((sm_t > 0.01) & (sm_t < 0.99)).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
                    if int(band.sum()) < 10:
                        continue
                    spike = float(lap[band].mean())
                    if best is None or spike < best[0]:
                        best = (spike, dx, dy, r_val, p_exp)

    if best is not None:
        _, dx_opt, dy_opt, r_opt, p_opt = best
    else:
        dx_opt, dy_opt, r_opt, p_opt = 0.0, 0.0, r_init, SUPERELLIPSE_P

    # Re-build supersampled mask with slight AA softness and re-estimate final alpha
    sm_hi = make_superstar_mask((ch, cw), lcx + dx_opt, lcy + dy_opt, r_opt, p=p_opt, ss=8)
    sm_hi = cv2.GaussianBlur(sm_hi, (0, 0), sigmaX=0.55)
    alpha_final, _ = _estimate_star_alpha(crop, sm_hi)
    alpha_use = alpha_final if alpha_final is not None else alpha0

    am = np.clip(alpha_use * sm_hi[..., None], 0.0, 0.85)
    rec = np.clip((crop - 255.0 * am) / (1.0 - am), 0.0, 255.0).astype(np.uint8)
    # Thin 1px rim-only AA heal removes WebP/PNG edge hairlines while keeping interior texture razor sharp
    rim_mask = ((sm_hi > 0.04) & (sm_hi < 0.96)).astype(np.uint8) * 255
    if rim_mask.any():
        rec = cv2.inpaint(rec, rim_mask, 2, cv2.INPAINT_TELEA)

    out_roi = roi_rgb.astype(np.uint8).copy()
    out_roi[y0:y1, x0:x1] = rec
    return out_roi, f"reverse-alpha a={alpha_use:.2f} p={p_opt:.3f} r={r_opt:.1f}", True


def detect_ai_badge(corner_rgb: np.ndarray, full_min_dim: int = 1080) -> np.ndarray:
    """Detect isolated low-saturation grey/white 'AI' corner badge across portrait/landscape resolutions."""
    ch, cw = corner_rgb.shape[:2]
    rgb_f = corner_rgb.astype(np.float32)
    gray = rgb_f.mean(axis=2)
    chroma = rgb_f.max(axis=2) - rgb_f.min(axis=2)

    # Estimate background at 0.5x scale with a large median kernel so 'AI' badges never dominate the window
    small_h, small_w = max(8, ch // 2), max(8, cw // 2)
    g_small = cv2.resize(np.clip(gray, 0, 255).astype(np.uint8), (small_w, small_h), interpolation=cv2.INTER_AREA)
    k_bg = 65 if min(small_h, small_w) >= 48 else max(15, (min(small_h, small_w) | 1))
    pad = k_bg // 2
    g_pad = cv2.copyMakeBorder(g_small, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
    med_small = cv2.medianBlur(g_pad, k_bg)[pad:-pad, pad:-pad]
    med = cv2.resize(med_small, (cw, ch), interpolation=cv2.INTER_LINEAR).astype(np.float32)

    # Translucent grey/white 'AI' pill or letter glyphs differ from local background while remaining low-saturation
    cand = ((np.abs(gray - med) >= 5.0) & (chroma <= 48.0)).astype(np.uint8) * 255
    cand = cv2.morphologyEx(cand, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))

    scale = max(0.7, full_min_dim / 1080.0)
    min_bw, max_bw = int(round(14 * scale)), int(round(145 * scale))
    min_bh, max_bh = int(round(10 * scale)), int(round(88 * scale))

    n_lbl, labels, stats, _ = cv2.connectedComponentsWithStats(cand, connectivity=8)
    badge_mask = np.zeros((ch, cw), dtype=np.uint8)
    for i in range(1, n_lbl):
        x, y, bw, bh, area = stats[i]
        # Skip large background art touching the inner (top/left) border of the corner ROI
        if x <= 0 or y <= 0:
            continue
        aspect = bw / max(bh, 1)
        if min_bw <= bw <= max_bw and min_bh <= bh <= max_bh and 0.8 <= aspect <= 3.2:
            if area >= 0.20 * bw * bh:
                badge_mask[labels == i] = 255
    return badge_mask


def clean_image(
    image_path: Path,
    out_path: Path,
    chroma_magenta: bool | None = None,
    radius_override: float | None = None,
    aggressive_corner: bool = False,
) -> None:
    im = Image.open(image_path)
    if im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA" if "A" in im.getbands() else "RGB")
    arr = np.array(im)
    rgb = arr[:, :, :3].astype(np.float32)
    h, w, _ = rgb.shape

    # Unified Flow/Gemini bottom-right star geometry (verified on 1600x900, 1376x768, and 1530x2720)
    is_portrait = h > w
    min_dim = min(w, h)
    exp_cx = w - 0.1675 * min_dim
    exp_cy = h - 0.1675 * min_dim
    exp_r = 0.038 * min_dim
    roi_span = int(np.ceil(0.1675 * min_dim + exp_r * 3.0))
    roi_w = min(w, max(200, roi_span))
    roi_h = min(h, max(200, roi_span))
    x0, y0 = w - roi_w, h - roi_h
    roi = rgb[y0:h, x0:w]

    use_magenta = (
        chroma_magenta
        if chroma_magenta is not None
        else (
            "sprites" in [p.lower() for p in image_path.parts]
            or is_magenta_background(roi)
        )
    )

    out_arr = arr.copy()
    if use_magenta:
        roi_clean, mode_tag = clean_magenta_corner(roi, force=bool(chroma_magenta))
        out_arr[y0:h, x0:w, :3] = roi_clean
        cx, cy, radius = roi_w * 0.75, roi_h * 0.75, 24.0
    else:
        if radius_override is not None:
            radii = np.array([radius_override])
        else:
            min_r = max(10.0, 0.025 * min_dim)
            max_r = max(min_r + 8.0, 0.055 * min_dim)
            radii = np.linspace(min_r, max_r, 20)
        prior_center = (exp_cx - x0, exp_cy - y0)
        prior_sigma = max(24.0, 0.065 * min_dim)
        cx, cy, radius, score, ncc = _detect_watermark_internal(
            roi, radii=radii, prior_center=prior_center, prior_sigma=prior_sigma
        )
        roi_luma = float(np.median(roi.mean(axis=2)))
        score_thresh = 7.5 if roi_luma >= 180.0 else 16.0
        tags = []
        star_inpainted = False
        if (score > score_thresh and ncc >= 0.16) or radius_override is not None:
            roi_u8 = roi.astype(np.uint8)
            final_roi, unb_tag, applied = _reverse_alpha_unblend_star(
                roi, cx, cy, radius, r_locked=(radius_override is not None)
            )
            # Post-clean verification checks NCC (star shape), NOT raw Sobel magnitude,
            # so neighboring crisp edges (glasses, runway stripes) are never smudged.
            cx2, cy2, r2, score2, ncc2 = _detect_watermark_internal(
                final_roi.astype(np.float32), radii=radii, prior_center=prior_center, prior_sigma=prior_sigma
            )
            if (not applied and ncc >= 0.25) or (score2 > score_thresh and ncc2 >= 0.32):
                fb_cx, fb_cy, fb_r = (cx2, cy2, r2) if applied else (cx, cy, radius)
                star_m_fb = make_superstar_mask((roi_h, roi_w), fb_cx, fb_cy, fb_r * 1.22, ss=4)
                mask_fb = cv2.dilate((star_m_fb > 0.05).astype(np.uint8) * 255, np.ones((7, 7), np.uint8), iterations=1)
                final_roi = cv2.inpaint(roi_u8, mask_fb, 5, cv2.INPAINT_TELEA)
                tags.append(f"star telea-fallback ({unb_tag}, ncc={ncc:.2f}->{ncc2:.2f})")
            else:
                tags.append(f"star {unb_tag} (ncc={ncc:.2f}->{ncc2:.2f}, score={score:.1f})")
            out_arr[y0:h, x0:w, :3] = final_roi
            star_inpainted = True
        else:
            tags.append(f"no star (ncc={ncc:.2f}, score={score:.1f})")

        # Second pass: outermost bottom-right corner 'AI' badge detector
        bw_box = max(48, int(round(w * (0.16 if is_portrait else 0.12))))
        bh_box = max(48, int(round(h * (0.12 if is_portrait else 0.16))))
        bx0, by0 = max(0, w - bw_box), max(0, h - bh_box)
        corner_u8 = out_arr[by0:h, bx0:w, :3].astype(np.uint8)
        badge_mask = detect_ai_badge(corner_u8, full_min_dim=min_dim)
        if badge_mask.any():
            badge_mask = cv2.dilate(badge_mask, np.ones((7, 7), np.uint8), iterations=1)
            out_arr[by0:h, bx0:w, :3] = cv2.inpaint(corner_u8, badge_mask, 5, cv2.INPAINT_TELEA)
            tags.append("AI badge inpainted")

        if aggressive_corner:
            if not star_inpainted:
                fb_r = max(radius, 0.032 * min_dim)
                star_m = make_superstar_mask((roi_h, roi_w), cx, cy, fb_r * 1.20, ss=4)
                fb_mask = cv2.dilate((star_m > 0.05).astype(np.uint8) * 255, np.ones((9, 9), np.uint8), iterations=1)
                out_arr[y0:h, x0:w, :3] = cv2.inpaint(out_arr[y0:h, x0:w, :3].astype(np.uint8), fb_mask, 5, cv2.INPAINT_TELEA)
            c_u8 = out_arr[by0:h, bx0:w, :3].astype(np.uint8)
            c_gray = c_u8.mean(axis=2).astype(np.float32)
            c_med = cv2.medianBlur(np.clip(c_gray, 0, 255).astype(np.uint8), 15).astype(np.float32)
            agg_mask = (np.abs(c_gray - c_med) > 12.0).astype(np.uint8) * 255
            if not agg_mask.any():
                pad_px = max(24, int(round(0.035 * min_dim)))
                agg_mask[max(0, agg_mask.shape[0] - pad_px):, max(0, agg_mask.shape[1] - pad_px):] = 255
            agg_mask = cv2.dilate(agg_mask, np.ones((9, 9), np.uint8), iterations=1)
            out_arr[by0:h, bx0:w, :3] = cv2.inpaint(c_u8, agg_mask, 5, cv2.INPAINT_TELEA)
            tags.append("aggressive-corner telea")
        mode_tag = "plate " + ", ".join(tags)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out_arr).save(out_path)
    print(f"Cleaned {image_path.name} -> {out_path} [{mode_tag}, cx={x0+cx:.1f}, cy={y0+cy:.1f}, R={radius:.1f}]")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Remove Gemini watermark and Flow AI badge from plates and #FF00FF chroma-key sprites."
    )
    parser.add_argument("target", type=Path, help="Input image file or directory")
    parser.add_argument("--out", type=Path, default=None, help="Output file or directory")
    parser.add_argument("--in-place", action="store_true", help="Overwrite input files")
    parser.add_argument("--chroma-magenta", action="store_true", help="Force solid flat #FF00FF corner fill")
    parser.add_argument("--radius", type=float, default=None, help="Override star radius")
    parser.add_argument("--aggressive-corner", action="store_true", help="Fallback bottom-right corner Telea inpaint pass for flagged plates")
    args = parser.parse_args()

    target: Path = args.target
    chroma_flag: bool | None = True if args.chroma_magenta else None

    if target.is_file():
        if args.in_place:
            out_path = target
        elif args.out is not None:
            out_path = args.out / target.name if args.out.is_dir() else args.out
        else:
            out_path = target.with_name(f"{target.stem}_clean{target.suffix}")
        clean_image(
            target,
            out_path,
            chroma_magenta=chroma_flag,
            radius_override=args.radius,
            aggressive_corner=args.aggressive_corner,
        )
    elif target.is_dir():
        files = sorted(
            f for f in target.rglob("*")
            if f.is_file() and f.suffix.lower() in IMAGE_EXTS and not f.stem.endswith("_clean")
        )
        for f in files:
            rel = f.relative_to(target)
            if args.in_place:
                out_path = f
            elif args.out is not None:
                out_path = args.out / rel
            else:
                out_path = f.with_name(f"{f.stem}_clean{f.suffix}")
            clean_image(
                f,
                out_path,
                chroma_magenta=chroma_flag,
                radius_override=args.radius,
                aggressive_corner=args.aggressive_corner,
            )
    else:
        raise FileNotFoundError(f"Target not found: {target}")


if __name__ == "__main__":
    main()
