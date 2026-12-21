#!/usr/bin/env python3
"""
india_map.py - Offline India-POV SVG Map Bundle Generator for HyperFrames & continuous scenes.

Strictly reuses data/world_countries_ind_10m.geojson via map_engine.load_countries(high_res=True)
so Aksai Chin, Shaksgam Valley, PoK (Azad Kashmir & Gilgit-Baltistan), and Siachen Glacier
always stay strictly inside India (IND). Never fetches online map tiles or HyperFrames' built-in world-map.

Supports "ink" (Colored 2D Ink Explainer default), "style1", and "style3" themes, plus
intelligent straight-by-default & IND-sovereign route geometry (domestic IND->IND routes never
bulge across Pakistan).

CLI:
  python engine/india_map.py verify
  python engine/india_map.py project --bbox 32,2,96,38 --lon 78.96 --lat 20.59
  python engine/india_map.py render-svg --bbox 32,2,96,38 --highlight IND:#F59E0B,IRN:#EF4444 --style ink --out map.svg
"""
from __future__ import annotations

import argparse
import html
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "engine") not in sys.path:
    sys.path.insert(0, str(ROOT / "engine"))

import map_engine  # noqa: E402

MUST_BE_INDIA: dict[str, tuple[float, float]] = {
    "AksaiChin": (79.0, 35.0),
    "Shaksgam": (76.2, 36.2),
    "Gilgit": (74.3, 35.9),
    "Skardu": (75.6, 35.3),
    "Muzaffarabad": (73.47, 34.37),
    "Mirpur": (73.75, 33.15),
    "Siachen": (77.1, 35.5),
    "Srinagar": (74.8, 34.1),
    "Leh": (77.6, 34.15),
}

SVG_THEMES: dict[str, dict[str, str]] = {
    "ink": {
        "ocean_a": "#e2f0fa",
        "ocean_b": "#cde2f2",
        "grid": "rgba(30, 58, 95, 0.14)",
        "land": "#f4eeda",
        "border": "#1a1a1a",
        "india_default": "#f59e0b",
        "india_stroke": "#111111",
        "highlight_stroke": "#111111",
        "label": "#111111",
        "label_stroke": "#ffffff",
    },
    "style1": {
        "ocean_a": "#1e3048",
        "ocean_b": "#0d1624",
        "grid": "rgba(148, 163, 184, 0.14)",
        "land": "#26364d",
        "border": "#48607e",
        "india_default": "#f59e0b",
        "india_stroke": "#fef3c7",
        "highlight_stroke": "#f8fafc",
        "label": "#f8fafc",
        "label_stroke": "#0b1220",
    },
    "style3": {
        "ocean_a": "#152339",
        "ocean_b": "#070c16",
        "grid": "rgba(148, 163, 184, 0.10)",
        "land": "#172030",
        "border": "#2c3a4f",
        "india_default": "#f59e0b",
        "india_stroke": "#fef3c7",
        "highlight_stroke": "#f8fafc",
        "label": "#fff0d2",
        "label_stroke": "#070a12",
    },
}


def _point_in_ring(lon: float, lat: float, ring: np.ndarray) -> bool:
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = float(ring[i, 0]), float(ring[i, 1])
        xj, yj = float(ring[j, 0]), float(ring[j, 1])
        if ((yi > lat) != (yj > lat)) and (lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def verify_india_sovereignty() -> dict[str, Any]:
    """Verify canonical sovereign points strictly lie inside IND in world_countries_ind_10m.geojson."""
    countries = map_engine.load_countries(high_res=True)
    ind = next((c for c in countries if "IND" in c["names"]), None)
    if ind is None:
        return {"ok": False, "dataset": str(map_engine.DATA_IND_10M), "missing": list(MUST_BE_INDIA.keys()), "checked": len(MUST_BE_INDIA)}
    missing = []
    for place, (lon, lat) in MUST_BE_INDIA.items():
        if not any(_point_in_ring(lon, lat, ring) for ring in ind["polys"]):
            missing.append(place)
    return {
        "ok": len(missing) == 0,
        "dataset": str(map_engine.DATA_IND_10M),
        "checked": len(MUST_BE_INDIA),
        "missing": missing,
    }


def validate_bbox(bbox: list[float] | tuple[float, float, float, float]) -> tuple[float, float, float, float]:
    if not bbox or len(bbox) != 4:
        raise ValueError(f"bbox must have 4 numbers [lon0, lat0, lon1, lat1], got: {bbox!r}")
    lon0, lat0, lon1, lat1 = (float(x) for x in bbox)
    if not all(math.isfinite(x) for x in (lon0, lat0, lon1, lat1)):
        raise ValueError(f"bbox values must be finite numbers, got: {bbox!r}")
    if lon1 <= lon0 or lat1 <= lat0:
        raise ValueError(f"bbox requires lon1 > lon0 and lat1 > lat0, got: {bbox!r}")
    if lon0 < -180.0 or lon1 > 180.0 or lat0 < -90.0 or lat1 > 90.0:
        raise ValueError(f"bbox out of geographic bounds [-180..180, -90..90], got: {bbox!r}")
    return (lon0, lat0, lon1, lat1)


def fit_bbox(bbox: list[float] | tuple[float, float, float, float], width: int, height: int) -> tuple[float, float, float, float]:
    validate_bbox(bbox)
    return map_engine._fit_bbox(list(bbox), int(width), int(height))


def project_point(
    lon: float,
    lat: float,
    bbox_fit: tuple[float, float, float, float],
    width: int,
    height: int,
) -> tuple[float, float]:
    lon0, lat0, lon1, lat1 = bbox_fit
    x = (float(lon) - lon0) / (lon1 - lon0) * float(width)
    y = (lat1 - float(lat)) / (lat1 - lat0) * float(height)
    return (x, y)


def _thin_ring_px(xs: np.ndarray, ys: np.ndarray, tol_px: float) -> tuple[np.ndarray, np.ndarray]:
    n = len(xs)
    if tol_px <= 0.0 or n <= 8:
        return xs, ys
    tol_sq = tol_px * tol_px
    keep_x = [float(xs[0])]
    keep_y = [float(ys[0])]
    lx, ly = float(xs[0]), float(ys[0])
    for i in range(1, n - 1):
        cx, cy = float(xs[i]), float(ys[i])
        dx, dy = cx - lx, cy - ly
        if dx * dx + dy * dy >= tol_sq:
            keep_x.append(cx)
            keep_y.append(cy)
            lx, ly = cx, cy
    keep_x.append(float(xs[-1]))
    keep_y.append(float(ys[-1]))
    if len(keep_x) < 4:
        return xs, ys
    return np.array(keep_x, dtype=np.float32), np.array(keep_y, dtype=np.float32)


def _ring_to_d(xs: np.ndarray, ys: np.ndarray) -> str:
    if len(xs) < 3:
        return ""
    parts = [f"M{xs[0]:.1f},{ys[0]:.1f}"]
    parts.extend(f"L{xs[i]:.1f},{ys[i]:.1f}" for i in range(1, len(xs)))
    parts.append("Z")
    return "".join(parts)


def _normalize_hex_highlights(highlights: dict[str, str] | None) -> dict[str, str]:
    out: dict[str, str] = {}
    for k, v in (highlights or {}).items():
        if not k or not v:
            continue
        col = str(v).strip()
        if not col.startswith("#"):
            col = "#" + col
        out[str(k).strip().upper()] = col
    return out


def _sanitize_svg_id(raw: Any, fallback: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9_-]", "_", str(raw or "").strip())
    s = re.sub(r"_+", "_", s).strip("_-")
    if not s:
        return fallback
    if not s[0].isalpha() and s[0] != "_":
        s = f"id_{s}"
    return s


def _estimate_centroid_xy(rings_xy: list[tuple[np.ndarray, np.ndarray]]) -> tuple[float, float] | None:
    best_ring = None
    best_area = -1.0
    best_signed = 0.0
    for xs, ys in rings_xy:
        if len(xs) < 3:
            continue
        x64 = xs.astype(np.float64)
        y64 = ys.astype(np.float64)
        cross = x64[:-1] * y64[1:] - x64[1:] * y64[:-1]
        signed = 0.5 * float(cross.sum())
        area = abs(signed)
        if area > best_area:
            best_area = area
            best_signed = signed
            best_ring = (x64, y64, cross)
    if best_ring is None:
        return None
    x64, y64, cross = best_ring
    if abs(best_signed) < 1e-6:
        return (float(np.mean(x64)), float(np.mean(y64)))
    cx = float(((x64[:-1] + x64[1:]) * cross).sum() / (6.0 * best_signed))
    cy = float(((y64[:-1] + y64[1:]) * cross).sum() / (6.0 * best_signed))
    if not (math.isfinite(cx) and math.isfinite(cy)):
        return (float(np.mean(x64)), float(np.mean(y64)))
    return (cx, cy)


def _check_lonlat(pair: Any, label: str) -> tuple[float, float]:
    if not isinstance(pair, (list, tuple)) or len(pair) < 2:
        raise ValueError(f"{label} must be [lon, lat], got: {pair!r}")
    lon, lat = float(pair[0]), float(pair[1])
    if not (math.isfinite(lon) and math.isfinite(lat)):
        raise ValueError(f"{label} coordinates must be finite numbers, got: {pair!r}")
    return (lon, lat)


def _build_arc_spec(
    rt: dict[str, Any],
    idx: int,
    bbox_fit: tuple[float, float, float, float],
    width: int,
    height: int,
    countries: list[dict] | None = None,
) -> dict[str, Any] | None:
    """Build sovereign-safe SVG path (straight by default; curved only on curve='arc', explicit arc_height, or waypoints[])."""
    if rt.get("waypoints"):
        for wi, wp in enumerate(rt["waypoints"]):
            _check_lonlat(wp, f"route[{idx}].waypoints[{wi}]")
        pts = map_engine._sample_route_points(rt, bbox_fit, width, height, countries=countries, n_samples=48)
        if len(pts) < 2:
            return None
        d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}" + "".join(f" L{p[0]:.1f},{p[1]:.1f}" for p in pts[1:])
        x0, y0 = pts[0]
        x1, y1 = pts[-1]
        cx, cy = pts[len(pts) // 2]
    else:
        src = rt.get("from")
        dst = rt.get("to")
        if src is None or dst is None:
            return None
        _check_lonlat(src, f"route[{idx}].from")
        _check_lonlat(dst, f"route[{idx}].to")
        if "arc_height" in rt and rt["arc_height"] is not None:
            if not math.isfinite(float(rt["arc_height"])):
                raise ValueError(f"route[{idx}].arc_height must be finite")
        pts = map_engine._sample_route_points(rt, bbox_fit, width, height, countries=countries, n_samples=32)
        if len(pts) < 2:
            return None
        x0, y0 = pts[0]
        x1, y1 = pts[-1]
        cx, cy = pts[len(pts) // 2]
        d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}" + "".join(f" L{p[0]:.1f},{p[1]:.1f}" for p in pts[1:])

    color = str(rt.get("color") or "#ef4444").strip()
    rid = _sanitize_svg_id(rt.get("id"), f"arc-{idx}")
    scale_ref = min(height, width * 1.15)
    stroke_w = float(rt.get("width", max(3.0, scale_ref * 0.0046)))
    dashed = bool(rt.get("dashed", False))
    dash = str(rt.get("dasharray") or "12 9")
    return {
        "id": rid,
        "d": d,
        "from_xy": (round(x0, 1), round(y0, 1)),
        "to_xy": (round(x1, 1), round(y1, 1)),
        "ctrl_xy": (round(cx, 1), round(cy, 1)),
        "color": color,
        "width": stroke_w,
        "dashed": dashed,
        "dasharray": dash,
        "label": str(rt.get("label") or "").strip(),
        "at": rt.get("at"),
        "dur": float(rt.get("dur", 1.25)),
        "opacity": float(rt.get("opacity", 0.96)),
    }


def build_map_svg_bundle(
    bbox: list[float] | tuple[float, float, float, float],
    width: int = 1920,
    height: int = 1080,
    highlights: dict[str, str] | None = None,
    routes: list[dict[str, Any]] | None = None,
    pins: list[dict[str, Any]] | None = None,
    style: str = "ink",
    simplify_px: float = 2.0,
    india_simplify_px: float = 0.35,
    margin_frac: float = 0.35,
    show_graticule: bool = True,
    show_sovereignty_note: bool = True,
    svg_id: str = "ch2-india-map",
    camera_group_id: str = "map-cam",
    default_highlight_ind: bool = True,
) -> dict[str, Any]:
    """Build an offline India-POV SVG map bundle ready to drop into HyperFrames/GSAP HTML."""
    if style not in SVG_THEMES:
        raise ValueError(f"Unsupported map style '{style}' (expected 'ink', 'style1', or 'style3').")
    width = int(width)
    height = int(height)
    if width <= 0 or height <= 0:
        raise ValueError(f"width and height must be positive, got {width}x{height}")

    theme = SVG_THEMES[style]
    bbox_fit = fit_bbox(bbox, width, height)
    lon0, lat0, lon1, lat1 = bbox_fit
    lon_pad = (lon1 - lon0) * max(0.05, float(margin_frac))
    lat_pad = (lat1 - lat0) * max(0.05, float(margin_frac))

    hl = _normalize_hex_highlights(highlights)
    svg_id = _sanitize_svg_id(svg_id, "ch2-india-map")
    camera_group_id = _sanitize_svg_id(camera_group_id, "map-cam")

    countries = map_engine.load_countries(high_res=True)
    base_paths: list[str] = []
    hl_paths: list[str] = []
    ind_paths: list[str] = []
    ind_rings_xy: list[tuple[np.ndarray, np.ndarray]] = []
    vertex_count = 0
    country_count = 0

    for c in countries:
        is_ind = "IND" in c["names"]
        matched_col = None
        for nm in c["names"]:
            if nm in hl:
                matched_col = hl[nm]
                break
        if matched_col is None and is_ind and default_highlight_ind and not hl:
            matched_col = theme["india_default"]

        tol = india_simplify_px if is_ind else simplify_px
        ds: list[str] = []
        for ring in c["polys"]:
            if ring[:, 0].max() < lon0 - lon_pad or ring[:, 0].min() > lon1 + lon_pad:
                continue
            if ring[:, 1].max() < lat0 - lat_pad or ring[:, 1].min() > lat1 + lat_pad:
                continue
            xs = (ring[:, 0] - lon0) / (lon1 - lon0) * width
            ys = (lat1 - ring[:, 1]) / (lat1 - lat0) * height
            if not is_ind and (float(xs.max() - xs.min()) < 1.5 and float(ys.max() - ys.min()) < 1.5):
                continue
            xs, ys = _thin_ring_px(xs, ys, tol)
            d = _ring_to_d(xs, ys)
            if d:
                ds.append(d)
                vertex_count += len(xs)
                if is_ind:
                    ind_rings_xy.append((xs, ys))
        if not ds:
            continue
        country_count += 1
        d_all = " ".join(ds)
        if is_ind:
            fill = matched_col or theme["land"]
            stroke = theme["india_stroke"] if matched_col else theme["border"]
            sw = 2.4 if matched_col else 1.2
            op = "0.92" if matched_col else "1"
            ind_paths.append(
                f'<path class="map-country map-ind" data-iso="IND" d="{d_all}" '
                f'fill="{html.escape(fill)}" fill-opacity="{op}" stroke="{stroke}" '
                f'stroke-width="{sw}" stroke-linejoin="round"/>'
            )
        elif matched_col is not None:
            hl_paths.append(
                f'<path class="map-country map-hl" d="{d_all}" '
                f'fill="{html.escape(matched_col)}" fill-opacity="0.78" stroke="{theme["highlight_stroke"]}" '
                f'stroke-width="1.6" stroke-linejoin="round"/>'
            )
        else:
            base_paths.append(
                f'<path class="map-country" d="{d_all}" '
                f'fill="{theme["land"]}" stroke="{theme["border"]}" '
                f'stroke-width="{"1.2" if style == "ink" else "0.9"}" stroke-linejoin="round"/>'
            )

    grat_lines: list[str] = []
    if show_graticule:
        span = max(lon1 - lon0, lat1 - lat0)
        if span <= 8:
            step = 1
        elif span <= 18:
            step = 2
        elif span <= 42:
            step = 5
        elif span <= 95:
            step = 10
        else:
            step = 20
        for lon in range(int(math.floor((lon0 - lon_pad) / step) * step), int(math.ceil((lon1 + lon_pad) / step) * step) + 1, step):
            x, _ = project_point(lon, 0.0, bbox_fit, width, height)
            grat_lines.append(f'<line x1="{x:.1f}" y1="{-height * 0.4:.1f}" x2="{x:.1f}" y2="{height * 1.4:.1f}" stroke="{theme["grid"]}" stroke-width="1"/>')
        for lat in range(int(math.floor((lat0 - lat_pad) / step) * step), int(math.ceil((lat1 + lat_pad) / step) * step) + 1, step):
            _, y = project_point(0.0, lat, bbox_fit, width, height)
            grat_lines.append(f'<line x1="{-width * 0.4:.1f}" y1="{y:.1f}" x2="{width * 1.4:.1f}" y2="{y:.1f}" stroke="{theme["grid"]}" stroke-width="1"/>')

    routes_xy: list[dict[str, Any]] = []
    route_els: list[str] = []
    for idx, rt in enumerate(routes or []):
        spec = _build_arc_spec(rt, idx, bbox_fit, width, height, countries=countries)
        if not spec:
            continue
        routes_xy.append(spec)
        rid = html.escape(spec["id"])
        col = html.escape(spec["color"])
        sw = spec["width"]
        if spec["dashed"]:
            route_els.append(
                f'<path id="{rid}" class="map-route map-route-dashed" d="{spec["d"]}" '
                f'fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-dasharray="{html.escape(spec["dasharray"])}" '
                f'stroke-linecap="round" opacity="{spec["opacity"]:.2f}"/>'
            )
        else:
            route_els.append(
                f'<path id="{rid}-glow" class="map-route-glow" d="{spec["d"]}" '
                f'fill="none" stroke="{col}" stroke-width="{sw * 3.1:.1f}" stroke-linecap="round" opacity="0.28"/>'
                f'<path id="{rid}" class="map-route" d="{spec["d"]}" '
                f'fill="none" stroke="{col}" stroke-width="{sw:.1f}" stroke-linecap="round" opacity="{spec["opacity"]:.2f}"/>'
            )

    pins_xy: list[dict[str, Any]] = []
    pin_els: list[str] = []
    scale_ref = min(height, width * 1.15)
    font_size = max(13, int(round(scale_ref * 0.0205)))
    label_stroke_w = max(3.0, round(font_size * 0.22, 1))
    r_dot = max(4.5, scale_ref * 0.0065)
    dx_pad = max(11.0, font_size * 0.72)
    for idx, p in enumerate(pins or []):
        if "lon" not in p or "lat" not in p:
            continue
        plon, plat = _check_lonlat([p["lon"], p["lat"]], f"pin[{idx}]")
        px, py = project_point(plon, plat, bbox_fit, width, height)
        col = html.escape(str(p.get("color") or ("#ef4444" if style == "ink" else "#ffe619")))
        lbl = str(p.get("label") or "").strip().upper()
        anchor = str(p.get("label_anchor") or ("end" if px > width * 0.62 else "start"))
        dx = float(p.get("label_dx", -dx_pad if anchor == "end" else dx_pad))
        dy = float(p.get("label_dy", font_size * 0.34))
        safe_pid = _sanitize_svg_id(p.get("id"), f"pin-{idx}")
        pid = html.escape(safe_pid)
        pulse = bool(p.get("pulse", True))
        ring_el = (
            f'<circle class="m-ring" r="{r_dot * 1.55:.1f}" fill="none" stroke="{col}" stroke-width="{max(1.8, r_dot * 0.36):.1f}"/>'
            if pulse
            else ""
        )
        text_el = (
            f'<text x="{dx:.1f}" y="{dy:.1f}" text-anchor="{html.escape(anchor)}" '
            f'fill="{theme["label"]}" font-family="Space Grotesk, Inter, system-ui, sans-serif" '
            f'font-size="{font_size}" font-weight="700" letter-spacing="0.04em" '
            f'stroke="{theme["label_stroke"]}" stroke-width="{label_stroke_w}" paint-order="stroke">{html.escape(lbl)}</text>'
            if lbl
            else ""
        )
        pin_els.append(
            f'<g id="{pid}" class="m-pin" transform="translate({px:.1f},{py:.1f})">'
            f'{ring_el}<circle r="{r_dot:.1f}" fill="{col}" stroke="{theme["label_stroke"]}" stroke-width="2"/>'
            f'{text_el}</g>'
        )
        pins_xy.append({
            "id": safe_pid,
            "label": lbl,
            "lon": plon,
            "lat": plat,
            "x": round(px, 1),
            "y": round(py, 1),
            "color": str(p.get("color") or "#ffe619"),
            "at": p.get("at"),
        })

    ind_xy = _estimate_centroid_xy(ind_rings_xy)
    if ind_xy is None:
        ind_xy = project_point(78.96, 20.59, bbox_fit, width, height)
    ind_xy = (round(ind_xy[0], 1), round(ind_xy[1], 1))

    paths_html = "\n".join(base_paths + hl_paths + ind_paths)
    grad_id = f"{html.escape(svg_id)}-ocean"
    svg = (
        f'<svg id="{html.escape(svg_id)}" class="ch2-map-svg" xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}">'
        f'<defs><radialGradient id="{grad_id}" cx="48%" cy="46%" r="68%">'
        f'<stop offset="0%" stop-color="{theme["ocean_a"]}"/>'
        f'<stop offset="100%" stop-color="{theme["ocean_b"]}"/>'
        f'</radialGradient></defs>'
        f'<rect width="{width}" height="{height}" fill="url(#{grad_id})"/>'
        f'<g id="{html.escape(camera_group_id)}">'
        f'<g class="map-graticule">{"".join(grat_lines)}</g>'
        f'<g class="map-countries">{paths_html}</g>'
        f'<g class="map-routes">{"".join(route_els)}</g>'
        f'<g class="map-pins">{"".join(pin_els)}</g>'
        f'</g></svg>'
    )

    sov_note = "✓ Natural Earth 10m India-POV (IND)" if show_sovereignty_note else ""
    return {
        "svg": svg,
        "paths_html": paths_html,
        "routes_html": "".join(route_els),
        "pins_html": "".join(pin_els),
        "routes_xy": routes_xy,
        "pins_xy": pins_xy,
        "ind_xy": ind_xy,
        "bbox_fit": bbox_fit,
        "width": width,
        "height": height,
        "sovereignty_note": sov_note,
        "stats": {
            "countries": country_count,
            "vertices": vertex_count,
            "routes": len(routes_xy),
            "pins": len(pins_xy),
            "svg_bytes": len(svg.encode("utf-8")),
            "dataset": map_engine.DATA_IND_10M.name,
        },
    }


def _parse_size(raw: str) -> tuple[int, int]:
    parts = str(raw).lower().split("x")
    if len(parts) != 2:
        raise ValueError(f"Invalid --size '{raw}' (expected WxH).")
    w, h = int(parts[0]), int(parts[1])
    if w <= 0 or h <= 0:
        raise ValueError(f"--size dimensions must be positive, got {w}x{h}")
    return w, h


def _parse_highlights(raw: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for pair in (raw or "").split(","):
        if ":" in pair:
            k, v = pair.split(":", 1)
            if k.strip() and v.strip():
                out[k.strip().upper()] = v.strip()
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Offline India-POV SVG Map Bundle Generator")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("verify", help="Verify Aksai Chin, Shaksgam, PoK, and Siachen are strictly inside IND")

    p_proj = sub.add_parser("project", help="Project lon,lat to viewport pixel coordinates")
    p_proj.add_argument("--bbox", required=True, help="lon0,lat0,lon1,lat1")
    p_proj.add_argument("--size", default="1920x1080")
    p_proj.add_argument("--lon", type=float, required=True)
    p_proj.add_argument("--lat", type=float, required=True)

    p_svg = sub.add_parser("render-svg", help="Render standalone offline India-POV SVG map file")
    p_svg.add_argument("--bbox", default="34,2,96,39", help="lon0,lat0,lon1,lat1")
    p_svg.add_argument("--size", default="1920x1080")
    p_svg.add_argument("--highlight", default="IND:#F59E0B", help="IND:#F59E0B,IRN:#EF4444")
    p_svg.add_argument("--style", default="ink", choices=["ink", "style1", "style3"])
    p_svg.add_argument("--simplify-px", type=float, default=2.0)
    p_svg.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "verify":
        res = verify_india_sovereignty()
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1
    if args.cmd == "project":
        W, H = _parse_size(args.size)
        bbox = [float(x) for x in args.bbox.split(",")]
        fit = fit_bbox(bbox, W, H)
        x, y = project_point(args.lon, args.lat, fit, W, H)
        print(json.dumps({"x": round(x, 2), "y": round(y, 2), "bbox_fit": [round(v, 4) for v in fit]}))
        return 0
    if args.cmd == "render-svg":
        W, H = _parse_size(args.size)
        bbox = [float(x) for x in args.bbox.split(",")]
        bundle = build_map_svg_bundle(
            bbox,
            width=W,
            height=H,
            highlights=_parse_highlights(args.highlight),
            style=args.style,
            simplify_px=args.simplify_px,
        )
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(bundle["svg"], encoding="utf-8")
        print(json.dumps({"out": str(out_p), **bundle["stats"]}, indent=2))
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
