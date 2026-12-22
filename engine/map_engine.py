#!/usr/bin/env python3
"""
map_engine.py - Fast offline geopolitics map renderer for Channel 2.

Uses Natural Earth 10m India Point-of-View GeoJSON (data/world_countries_ind_10m.geojson)
so Aksai Chin, Shaksgam Valley, PoK (Azad Kashmir & Gilgit-Baltistan), and Siachen Glacier
are always rendered strictly inside India (IND), with zero internet access.

Supports:
  - Colored 2D Ink Explainer map theme ("ink" default) + "style1" / "style3" editorial themes
  - Smooth zoom & pan camera between bounding boxes [lon_min, lat_min, lon_max, lat_max]
  - Country highlighting by ISO_A3, ADM0_A3, or country name (custom colors per country)
  - Intelligent route geometry:
      * Clean STRAIGHT routes by default for overland/point-to-point links (no forced oval arcs!)
      * Curved arcs ONLY when `curve: "arc"` / explicit `arc_height != 0` or `waypoints[]` is given
      * Automatic domestic sovereignty & avoidance guard: if both endpoints lie inside IND
        (e.g., New Delhi -> Kargil) or `avoid_countries` is set, routes NEVER bulge into Pakistan
        or other foreign territory — automatically straightening or bending inside sovereign territory
      * Elevated drop shadows, tapered ink strokes, animated marching flow chevrons, tangent-aligned
        directional arrowheads, origin anchors, and arrival ripples
  - Pulsing city/chokepoint pins with subtitle-safe, edge-clamped labels

CLI:
  python engine/map_engine.py render-frame --highlight IND:#F59E0B,USA:#3B82F6 --bbox 55,0,115,40 --out test_map.png
  python engine/map_engine.py render-clip spec.json --out map_scene.mp4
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
DATA_IND_10M = ROOT / "data" / "world_countries_ind_10m.geojson"

THEMES = {
    "dslr": {
        "ocean": (20, 32, 48),
        "grid": (38, 54, 74),
        "land": (46, 56, 68),
        "border": (110, 128, 148),
        "coast": (150, 172, 196),
        "label": (245, 248, 252),
        "label_stroke": (10, 14, 20),
    },
    "ink": {
        "ocean": (219, 234, 246),
        "grid": (190, 212, 228),
        "land": (244, 238, 218),
        "border": (26, 26, 26),
        "coast": (17, 17, 17),
        "label": (17, 17, 17),
        "label_stroke": (255, 255, 255),
    },
    "style1": {
        "ocean": (28, 42, 62),
        "grid": (46, 65, 92),
        "land": (58, 70, 84),
        "border": (115, 134, 156),
        "coast": (150, 175, 200),
        "label": (245, 248, 252),
        "label_stroke": (10, 12, 18),
    },
    "style3": {
        "ocean": (18, 22, 32),
        "grid": (38, 44, 58),
        "land": (42, 46, 54),
        "border": (95, 102, 118),
        "coast": (140, 150, 170),
        "label": (255, 240, 210),
        "label_stroke": (10, 12, 18),
    },
}

_GEO_CACHE: dict[str, list[dict]] = {}


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for cand in (
        ROOT / "Inter-ExtraBold.ttf",
        Path("C:/Windows/Fonts/arialbd.ttf"),
        Path("C:/Windows/Fonts/segoeuib.ttf"),
        Path("C:/Windows/Fonts/calibrib.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        Path("/Library/Fonts/Arial Bold.ttf"),
    ):
        if cand.is_file():
            try:
                return ImageFont.truetype(str(cand), size)
            except OSError:
                continue
    return ImageFont.load_default()


def load_countries(high_res: bool = True) -> list[dict]:
    path = DATA_IND_10M
    key = str(path)
    if key in _GEO_CACHE:
        return _GEO_CACHE[key]
    if not path.is_file():
        raise FileNotFoundError(f"Missing GeoJSON map file: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    features = []
    for f in data.get("features", []):
        props = f.get("properties") or {}
        geom = f.get("geometry") or {}
        gtype = geom.get("type")
        coords = geom.get("coordinates") or []
        polys = []
        if gtype == "Polygon":
            polys = [coords[0]] if coords else []
        elif gtype == "MultiPolygon":
            polys = [p[0] for p in coords if p]
        if not polys:
            continue
        names = {
            str(props.get("ISO_A3") or "").upper(),
            str(props.get("ADM0_A3") or "").upper(),
            str(props.get("ISO_A2") or "").upper(),
            str(props.get("NAME") or "").upper(),
            str(props.get("ADMIN") or "").upper(),
            str(props.get("NAME_LONG") or "").upper(),
            str(props.get("SOVEREIGNT") or "").upper(),
        }
        names.discard("")
        names.discard("-99")
        features.append({
            "names": names,
            "label": str(props.get("NAME") or props.get("ADMIN") or ""),
            "polys": [np.array(ring, dtype=np.float32) for ring in polys if len(ring) >= 3],
        })
    _GEO_CACHE[key] = features
    return features


def _point_in_country(lon: float, lat: float, iso_code: str, countries: list[dict]) -> bool:
    iso = iso_code.strip().upper()
    target = next((c for c in countries if iso in c["names"]), None)
    if target is None:
        return False
    for ring in target["polys"]:
        if lon < float(ring[:, 0].min()) or lon > float(ring[:, 0].max()):
            continue
        if lat < float(ring[:, 1].min()) or lat > float(ring[:, 1].max()):
            continue
        inside = False
        n = len(ring)
        j = n - 1
        for i in range(n):
            xi, yi = float(ring[i, 0]), float(ring[i, 1])
            xj, yj = float(ring[j, 0]), float(ring[j, 1])
            if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-12) + xi):
                inside = not inside
            j = i
        if inside:
            return True
    return False


def _ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def _ease_in_out_cubic(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return 4.0 * u * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) / 2.0


def _fit_bbox(bbox: list[float], W: int, H: int) -> tuple[float, float, float, float]:
    lon0, lat0, lon1, lat1 = map(float, bbox)
    cx = 0.5 * (lon0 + lon1)
    cy = 0.5 * (lat0 + lat1)
    bw = max(1.0, lon1 - lon0)
    bh = max(1.0, lat1 - lat0)
    cos_lat = max(0.35, math.cos(math.radians(cy)))
    target_ar = W / float(H)
    cur_ar = (bw * cos_lat) / bh
    if cur_ar < target_ar:
        bw = (bh * target_ar) / cos_lat
    else:
        bh = (bw * cos_lat) / target_ar
    return (cx - 0.5 * bw, cy - 0.5 * bh, cx + 0.5 * bw, cy + 0.5 * bh)


def _proj(lon: float, lat: float, bbox: tuple[float, float, float, float], W: int, H: int) -> tuple[float, float]:
    lon0, lat0, lon1, lat1 = bbox
    x = (lon - lon0) / (lon1 - lon0) * W
    y = (lat1 - lat) / (lat1 - lat0) * H
    return (x, y)


def _proj_ring(ring: np.ndarray, bbox: tuple[float, float, float, float], W: int, H: int) -> np.ndarray:
    lon0, lat0, lon1, lat1 = bbox
    xs = (ring[:, 0] - lon0) / (lon1 - lon0) * W
    ys = (lat1 - ring[:, 1]) / (lat1 - lat0) * H
    return np.column_stack([xs, ys]).astype(np.int32)


def _normalize_highlights(highlights: dict[str, str] | None) -> dict[str, tuple[int, int, int]]:
    out = {}
    for k, v in (highlights or {}).items():
        if not k or not v:
            continue
        rgb = hex_to_rgb(v) if isinstance(v, str) else tuple(int(c) for c in v[:3])
        out[str(k).strip().upper()] = rgb
    return out


def _sample_geo_quad(p0: tuple[float, float], ctrl: tuple[float, float], p1: tuple[float, float], n_samples: int) -> list[tuple[float, float]]:
    return [
        (
            (1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * ctrl[0] + s ** 2 * p1[0],
            (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * ctrl[1] + s ** 2 * p1[1],
        )
        for s in (i / float(n_samples) for i in range(n_samples + 1))
    ]


def _sample_route_points(
    rt: dict,
    fit: tuple[float, float, float, float],
    W: int,
    H: int,
    countries: list[dict] | None = None,
    n_samples: int = 96,
) -> list[tuple[float, float]]:
    """Sample route points intelligently: straight by default unless curved/waypoints requested,
    and automatically avoids foreign/hostile territory for domestic routes."""
    wps = rt.get("waypoints")
    if isinstance(wps, list) and len(wps) >= 2:
        ctrl_pts = [_proj(float(p[0]), float(p[1]), fit, W, H) for p in wps]
        if len(ctrl_pts) == 2:
            p0, p1 = ctrl_pts[0], ctrl_pts[1]
            return [(p0[0] + (p1[0] - p0[0]) * (i / float(n_samples)), p0[1] + (p1[1] - p0[1]) * (i / float(n_samples))) for i in range(n_samples + 1)]
        ext = [ctrl_pts[0]] + ctrl_pts + [ctrl_pts[-1]]
        segs = len(ctrl_pts) - 1
        per_seg = max(8, n_samples // segs)
        pts: list[tuple[float, float]] = []
        for i in range(segs):
            p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
            for j in range(per_seg):
                t = j / float(per_seg)
                t2, t3 = t * t, t * t * t
                x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2 + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
                y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2 + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
                pts.append((x, y))
        pts.append(ctrl_pts[-1])
        return pts

    src = rt.get("from")
    dst = rt.get("to")
    if not src or not dst:
        return []
    slon, slat = float(src[0]), float(src[1])
    dlon, dlat = float(dst[0]), float(dst[1])

    curve_mode = str(rt.get("curve") or "").strip().lower()
    explicit_arc = "arc_height" in rt and rt["arc_height"] is not None
    # Default: clean STRAIGHT line (no forced oval arcs!). Use curved arc ONLY when explicitly requested.
    if curve_mode == "straight":
        arc_h = 0.0
    elif curve_mode == "arc":
        arc_h = float(rt.get("arc_height", 0.18))
    elif explicit_arc:
        arc_h = float(rt["arc_height"])
    else:
        arc_h = 0.0

    # Geographic intelligence: domestic IND->IND routes (or explicit stay_inside / avoid_countries)
    # must NEVER bulge outside India or across Pakistan!
    stay_inside = str(rt.get("stay_inside") or "").strip().upper()
    avoid_list = [str(c).strip().upper() for c in (rt.get("avoid_countries") or [])]
    if countries:
        both_in_ind = _point_in_country(slon, slat, "IND", countries) and _point_in_country(dlon, dlat, "IND", countries)
        if both_in_ind and not stay_inside:
            stay_inside = "IND"

    def _geo_path_for(h_val: float) -> list[tuple[float, float]]:
        mlon, mlat = 0.5 * (slon + dlon), 0.5 * (slat + dlat)
        if abs(h_val) < 1e-4:
            return [(slon + (dlon - slon) * (i / float(n_samples)), slat + (dlat - slat) * (i / float(n_samples))) for i in range(n_samples + 1)]
        dx_g, dy_g = dlon - slon, dlat - slat
        # Perpendicular bend in geographic space
        clon = mlon - dy_g * h_val
        clat = mlat + dx_g * h_val
        return _sample_geo_quad((slon, slat), (clon, clat), (dlon, dlat), n_samples)

    def _violates(gpts: list[tuple[float, float]]) -> int:
        if not countries:
            return 0
        # Sample 11 interior checkpoints along the route
        bad = 0
        for k in range(1, 12):
            idx = int(round(k * (len(gpts) - 1) / 12.0))
            glon, glat = gpts[idx]
            if stay_inside and not _point_in_country(glon, glat, stay_inside, countries):
                bad += 1
            for av in avoid_list:
                if _point_in_country(glon, glat, av, countries):
                    bad += 2
        return bad

    geo_pts = _geo_path_for(arc_h)
    if countries and (stay_inside or avoid_list) and _violates(geo_pts) > 0:
        # Try straight line, opposite bend, and gentle inward bends to pick the cleanest sovereign path
        candidates = [0.0, -arc_h, 0.14, -0.14, 0.24, -0.24, 0.34, -0.34]
        best_pts = geo_pts
        best_bad = _violates(geo_pts)
        for cand_h in candidates:
            cpts = _geo_path_for(cand_h)
            cbad = _violates(cpts)
            if cbad < best_bad:
                best_bad = cbad
                best_pts = cpts
                if best_bad == 0:
                    break
        geo_pts = best_pts

    return [_proj(glon, glat, fit, W, H) for glon, glat in geo_pts]


def _draw_animated_route(
    img: Image.Image,
    rt: dict,
    fit: tuple[float, float, float, float],
    W: int,
    H: int,
    progress: float,
    is_ink: bool,
    countries: list[dict] | None = None,
) -> None:
    """Render a motion-graphics quality animated map route with shadow, tapered stroke, flow chevrons, and arrowhead."""
    pts_full = _sample_route_points(rt, fit, W, H, countries=countries, n_samples=96)
    if len(pts_full) < 2:
        return

    t0 = float(rt.get("start_u", 0.0))
    t1 = float(rt.get("end_u", 0.85))
    raw_u = max(0.0, min(1.0, (progress - t0) / max(0.01, t1 - t0)))
    if raw_u <= 0.005:
        return
    u = _ease_in_out_cubic(raw_u)

    cum = [0.0]
    for i in range(1, len(pts_full)):
        cum.append(cum[-1] + math.hypot(pts_full[i][0] - pts_full[i - 1][0], pts_full[i][1] - pts_full[i - 1][1]))
    total_len = cum[-1]
    if total_len < 4.0:
        return

    target_len = total_len * u
    pts: list[tuple[float, float]] = [pts_full[0]]
    pts_cum: list[float] = [0.0]
    for i in range(1, len(pts_full)):
        if cum[i] <= target_len:
            pts.append(pts_full[i])
            pts_cum.append(cum[i])
        else:
            seg_d = max(1e-6, cum[i] - cum[i - 1])
            frac = (target_len - cum[i - 1]) / seg_d
            px = pts_full[i - 1][0] + (pts_full[i][0] - pts_full[i - 1][0]) * frac
            py = pts_full[i - 1][1] + (pts_full[i][1] - pts_full[i - 1][1]) * frac
            pts.append((px, py))
            pts_cum.append(target_len)
            break
    if len(pts) < 2:
        return

    col_rgb = hex_to_rgb(rt.get("color", "#EF4444"))
    thick = max(4, int(round(H * float(rt.get("width_frac", 0.0062)))))
    dashed = bool(rt.get("dashed", False))
    shadow_off = max(4, int(round(H * 0.008)))

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay, "RGBA")

    # 1. Soft elevated drop shadow
    sh_pts = [(p[0] + shadow_off * 0.45, p[1] + shadow_off) for p in pts]
    od.line(sh_pts, fill=(10, 14, 22, 65 if is_ink else 105), width=thick + 4, joint="curve")

    # 2. Main route body
    if dashed:
        dash_len = max(14.0, H * 0.022)
        gap_len = max(9.0, H * 0.013)
        period = dash_len + gap_len
        phase = (progress * total_len * 0.65) % period
        d_start = -phase
        while d_start < target_len:
            a0 = max(0.0, d_start)
            a1 = min(target_len, d_start + dash_len)
            if a1 - a0 >= 3.0:
                seg = [p for p, c in zip(pts, pts_cum) if a0 <= c <= a1]
                if len(seg) >= 2:
                    if is_ink:
                        od.line(seg, fill=(17, 17, 17, 255), width=thick + 5, joint="curve")
                    od.line(seg, fill=(*col_rgb, 245), width=thick, joint="curve")
            d_start += period
    else:
        n_segs = len(pts) - 1
        for i in range(n_segs):
            frac = i / max(1.0, float(n_segs))
            w_seg = max(2, int(round(thick * (0.65 + 0.50 * frac))))
            if is_ink:
                od.line([pts[i], pts[i + 1]], fill=(17, 17, 17, 255), width=w_seg + 5)
            else:
                od.line([pts[i], pts[i + 1]], fill=(*col_rgb, 75), width=w_seg * 2 + 4)
        for i in range(n_segs):
            frac = i / max(1.0, float(n_segs))
            w_seg = max(2, int(round(thick * (0.65 + 0.50 * frac))))
            od.line([pts[i], pts[i + 1]], fill=(*col_rgb, 255), width=w_seg)

        chev_spacing = max(36.0, H * 0.058)
        chev_phase = (progress * 3.0 * chev_spacing) % chev_spacing
        d_c = chev_phase + 18.0
        chev_sz = max(5.0, thick * 0.82)
        while d_c < target_len - max(22.0, thick * 3.0):
            idx = next((k for k in range(1, len(pts_cum)) if pts_cum[k] >= d_c), len(pts_cum) - 1)
            p_prev, p_cur = pts[idx - 1], pts[idx]
            ang = math.atan2(p_cur[1] - p_prev[1], p_cur[0] - p_prev[0])
            cx, cy = p_cur
            w1 = (cx - chev_sz * math.cos(ang - 0.65), cy - chev_sz * math.sin(ang - 0.65))
            w2 = (cx - chev_sz * math.cos(ang + 0.65), cy - chev_sz * math.sin(ang + 0.65))
            od.line([w1, (cx, cy), w2], fill=(255, 255, 255, 215), width=max(2, thick // 3))
            d_c += chev_spacing

    # 3. Crisp origin anchor dot
    ox, oy = pts[0]
    r_orig = max(4, int(round(thick * 0.85)))
    od.ellipse([ox - r_orig - 2, oy - r_orig - 2, ox + r_orig + 2, oy + r_orig + 2], fill=(17, 17, 17, 255))
    od.ellipse([ox - r_orig, oy - r_orig, ox + r_orig, oy + r_orig], fill=(255, 255, 255, 255))

    # 4. Tangent-aligned crisp directional arrowhead
    tip = pts[-1]
    prev_i = max(0, len(pts) - 4)
    ang_tip = math.atan2(tip[1] - pts[prev_i][1], tip[0] - pts[prev_i][0])
    head_len = max(14.0, thick * 3.1)
    head_w = max(9.0, thick * 1.9)
    tip_front = (tip[0] + math.cos(ang_tip) * (head_len * 0.35), tip[1] + math.sin(ang_tip) * (head_len * 0.35))
    base_c = (tip_front[0] - math.cos(ang_tip) * head_len, tip_front[1] - math.sin(ang_tip) * head_len)
    perp_x, perp_y = -math.sin(ang_tip), math.cos(ang_tip)
    left_w = (base_c[0] + perp_x * head_w, base_c[1] + perp_y * head_w)
    right_w = (base_c[0] - perp_x * head_w, base_c[1] - perp_y * head_w)
    notch = (tip_front[0] - math.cos(ang_tip) * (head_len * 0.72), tip_front[1] - math.sin(ang_tip) * (head_len * 0.72))
    arrow_poly = [tip_front, left_w, notch, right_w]
    od.polygon(arrow_poly, fill=(*col_rgb, 255), outline=(17, 17, 17, 255) if is_ink else (255, 255, 255, 255))
    od.line(arrow_poly + [arrow_poly[0]], fill=(17, 17, 17, 255) if is_ink else (255, 255, 255, 255), width=2)

    # 5. Arrival ripple pulse
    if raw_u >= 0.92:
        rip_u = ((progress - t1) * 2.2) % 1.0 if progress >= t1 else (raw_u - 0.92) / 0.08
        rip_r = int(round(head_len * (0.5 + 1.4 * rip_u)))
        rip_a = int(round(210 * (1.0 - rip_u)))
        if rip_a > 10:
            od.ellipse([tip[0] - rip_r, tip[1] - rip_r, tip[0] + rip_r, tip[1] + rip_r], outline=(*col_rgb, rip_a), width=3)

    # 6. Optional route label pill at midpoint once > 55% drawn
    r_lbl = str(rt.get("label") or "").strip().upper()
    if r_lbl and raw_u >= 0.55:
        mid_pt = pts[len(pts) // 2]
        lfont = _load_font(max(14, int(H * 0.020)))
        bb = od.textbbox((0, 0), r_lbl, font=lfont)
        lw, lh = bb[2] - bb[0], bb[3] - bb[1]
        lx = max(12, min(W - lw - 28, int(mid_pt[0] - lw * 0.5 - 10)))
        ly = max(12, min(int(H * 0.76) - lh - 16, int(mid_pt[1] - lh - 18)))
        od.rounded_rectangle([lx, ly, lx + lw + 20, ly + lh + 10], radius=6, fill=(17, 17, 17, 230), outline=(*col_rgb, 255), width=2)
        od.text((lx + 10, ly + 4), r_lbl, font=lfont, fill=(255, 255, 255, 255))

    img.paste(overlay, (0, 0), overlay)


def render_map_frame(
    W: int,
    H: int,
    bbox: list[float],
    highlights: dict[str, str] | None = None,
    routes: list[dict] | None = None,
    pins: list[dict] | None = None,
    style: str = "ink",
    progress: float = 1.0,
    title: str = "",
    high_res: bool = True,
) -> np.ndarray:
    """Return an RGB uint8 HxWx3 numpy frame of the map."""
    theme = THEMES.get(style, THEMES["ink"])
    fit = _fit_bbox(bbox, W, H)
    lon0, lat0, lon1, lat1 = fit
    hl = _normalize_highlights(highlights)
    countries = load_countries(high_res=high_res)

    ocean_bgr = theme["ocean"][::-1]
    canvas = np.full((H, W, 3), ocean_bgr, dtype=np.uint8)

    grid_bgr = theme["grid"][::-1]
    span = max(lon1 - lon0, lat1 - lat0)
    step = 2 if span <= 15 else (5 if span <= 40 else (10 if span <= 90 else 20))
    for lon in range(int(math.floor(lon0 / step) * step), int(math.ceil(lon1 / step) * step) + 1, step):
        x = int(round(_proj(lon, 0, fit, W, H)[0]))
        if 0 <= x < W:
            cv2.line(canvas, (x, 0), (x, H), grid_bgr, 1, cv2.LINE_AA)
    for lat in range(int(math.floor(lat0 / step) * step), int(math.ceil(lat1 / step) * step) + 1, step):
        y = int(round(_proj(0, lat, fit, W, H)[1]))
        if 0 <= y < H:
            cv2.line(canvas, (0, y), (W, y), grid_bgr, 1, cv2.LINE_AA)

    land_bgr = theme["land"][::-1]
    border_bgr = theme["border"][::-1]
    is_ink = (style == "ink")
    pulse = 0.88 + 0.12 * math.sin(progress * math.pi * 4.0) if is_ink else (0.78 + 0.22 * math.sin(progress * math.pi * 4.0))

    # Render IND last so India's sovereign border always sits cleanly on top
    ordered = sorted(countries, key=lambda c: 1 if "IND" in c["names"] else 0)
    for c in ordered:
        pts_list = []
        for ring in c["polys"]:
            if ring[:, 0].max() < lon0 - 5 or ring[:, 0].min() > lon1 + 5:
                continue
            if ring[:, 1].max() < lat0 - 5 or ring[:, 1].min() > lat1 + 5:
                continue
            pts_list.append(_proj_ring(ring, fit, W, H))
        if not pts_list:
            continue
        matched_rgb = None
        for nm in c["names"]:
            if nm in hl:
                matched_rgb = hl[nm]
                break
        if matched_rgb is not None:
            fill_rgb = tuple(int(min(255, ch * pulse + (1.0 - pulse) * theme["land"][i])) for i, ch in enumerate(matched_rgb))
            cv2.fillPoly(canvas, pts_list, fill_rgb[::-1], lineType=cv2.LINE_AA)
            hl_border = (17, 17, 17) if is_ink else (255, 255, 255)
            cv2.polylines(canvas, pts_list, True, hl_border, 2, cv2.LINE_AA)
        else:
            cv2.fillPoly(canvas, pts_list, land_bgr, lineType=cv2.LINE_AA)
            cv2.polylines(canvas, pts_list, True, border_bgr, 2 if is_ink else 1, cv2.LINE_AA)

    if style == "style3":
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - 0.5 * W) / (0.5 * W)
        ny = (yy - 0.5 * H) / (0.5 * H)
        rad = np.clip(np.sqrt(nx * nx + ny * ny), 0.0, 1.5)
        vig = np.clip(1.0 - 0.42 * np.maximum(0.0, rad - 0.55) ** 1.5, 0.45, 1.0)[..., None]
        canvas = (canvas.astype(np.float32) * vig).astype(np.uint8)

    rgb = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(rgb)

    # Pass 2: intelligent motion-graphics routes (straight by default, sovereign-safe)
    for rt in (routes or []):
        _draw_animated_route(img, rt, fit, W, H, progress, is_ink, countries=countries)

    # Pass 3: crisp anti-aliased pins & edge/subtitle-safe labels
    draw = ImageDraw.Draw(img, "RGBA")
    lbl_font = _load_font(max(18, int(H * 0.028)))
    sub_safe_y = int(H * (0.64 if H > W else 0.77))
    for pin in (pins or []):
        lon, lat = float(pin["lon"]), float(pin["lat"])
        px, py = _proj(lon, lat, fit, W, H)
        if not (-50 <= px <= W + 50 and -50 <= py <= H + 50):
            continue
        col_rgb = hex_to_rgb(pin.get("color", "#EF4444" if is_ink else "#FFD166"))
        ring_r = int((12 + 14 * ((progress * 2.5) % 1.0)) * (H / 1080.0))
        dot_r = max(6, int(8 * (H / 1080.0)))
        draw.ellipse([px - ring_r, py - ring_r, px + ring_r, py + ring_r], outline=(*col_rgb, 180), width=3)
        draw.ellipse([px - dot_r, py - dot_r, px + dot_r, py + dot_r], fill=(*col_rgb, 255), outline=(17, 17, 17, 255), width=2)
        text = str(pin.get("label") or "").strip().upper()
        if text:
            bb = draw.textbbox((0, 0), text, font=lbl_font)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            tx = px - dot_r - tw - 12 if px + dot_r + tw + 20 > W else px + dot_r + 10
            tx = max(16.0, min(float(W - tw - 16), tx))
            ty = max(16.0, min(float(sub_safe_y - th), py - dot_r - 12))
            draw.text((tx, ty), text, font=lbl_font, fill=(*theme["label"], 255), stroke_width=4, stroke_fill=(*theme["label_stroke"], 255))

    if title:
        tfont = _load_font(max(24, int(H * 0.036)))
        pad_x, pad_y = int(W * 0.03), int(H * 0.035)
        bb = draw.textbbox((0, 0), title.upper(), font=tfont)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        bg_pill = (17, 17, 17, 240) if is_ink else (10, 14, 22, 215)
        out_pill = (255, 230, 25, 255) if is_ink else (255, 209, 102, 230)
        draw.rounded_rectangle([pad_x, pad_y, pad_x + tw + 36, pad_y + th + 20], radius=8, fill=bg_pill, outline=out_pill, width=2)
        draw.text((pad_x + 18, pad_y + 8), title.upper(), font=tfont, fill=(255, 255, 255, 255))

    return np.asarray(img, dtype=np.uint8)


def render_map_clip(spec: dict, out_path: Path) -> Path:
    W = int(spec.get("width", 1920))
    H = int(spec.get("height", 1080))
    fps = int(spec.get("fps", 30))
    dur = float(spec.get("duration_s", 4.0))
    n_frames = max(1, int(round(dur * fps)))
    b0 = spec.get("bbox_start") or spec.get("bbox") or [-20, -10, 140, 60]
    b1 = spec.get("bbox_end") or b0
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
        for i in range(n_frames):
            u = i / max(1, n_frames - 1)
            eu = _ease_in_out(u)
            bbox = [float(b0[k]) + (float(b1[k]) - float(b0[k])) * eu for k in range(4)]
            frame = render_map_frame(
                W, H, bbox,
                highlights=spec.get("highlights"),
                routes=spec.get("routes"),
                pins=spec.get("pins"),
                style=spec.get("style", "ink"),
                progress=u,
                title=spec.get("title", ""),
                high_res=bool(spec.get("high_res", True)),
            )
            proc.stdin.write(frame.tobytes())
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
            raise RuntimeError(f"FFmpeg map encode failed with exit code {rc}: {stderr}")
    return out_path


def _parse_highlight_arg(arg: str) -> dict[str, str]:
    out = {}
    for pair in (arg or "").split(","):
        if ":" in pair:
            k, v = pair.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Offline Geopolitics Map Engine")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_fr = sub.add_parser("render-frame", help="Render a single PNG map frame")
    p_fr.add_argument("--bbox", default="45,-5,120,45", help="lon0,lat0,lon1,lat1")
    p_fr.add_argument("--highlight", default="", help="IND:#F59E0B,CHN:#EF4444")
    p_fr.add_argument("--style", default="ink", choices=["ink", "style1", "style3"])
    p_fr.add_argument("--title", default="")
    p_fr.add_argument("--size", default="1920x1080")
    p_fr.add_argument("--out", required=True)

    p_cl = sub.add_parser("render-clip", help="Render an animated MP4 map scene from JSON spec")
    p_cl.add_argument("spec", help="Path to map scene JSON spec")
    p_cl.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "render-frame":
        W, H = (int(x) for x in args.size.lower().split("x"))
        bbox = [float(x) for x in args.bbox.split(",")]
        frame = render_map_frame(W, H, bbox, highlights=_parse_highlight_arg(args.highlight), style=args.style, title=args.title)
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(frame).save(args.out)
        print(f"Wrote map frame -> {args.out}")
    elif args.cmd == "render-clip":
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        out = render_map_clip(spec, Path(args.out))
        print(f"Wrote map clip -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
