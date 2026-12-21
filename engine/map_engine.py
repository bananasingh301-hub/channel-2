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
  - Animated curved missile/trade/diplomatic route arcs with glowing leading tips
  - Pulsing city/chokepoint pins with crisp outlined labels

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
    "ink": {
        "ocean": (219, 234, 246),     # crisp pastel ocean blue (Colored 2D Ink style)
        "grid": (190, 212, 228),
        "land": (244, 238, 218),      # warm illustrated paper landmass
        "border": (26, 26, 26),       # bold ink outlines
        "coast": (17, 17, 17),
        "label": (17, 17, 17),
        "label_stroke": (255, 255, 255),
    },
    "style1": {
        "ocean": (28, 42, 62),        # deep slate blue (RGB)
        "grid": (46, 65, 92),
        "land": (58, 70, 84),
        "border": (115, 134, 156),
        "coast": (150, 175, 200),
        "label": (245, 248, 252),
        "label_stroke": (10, 12, 18),
    },
    "style3": {
        "ocean": (18, 22, 32),        # high-stakes dark contrast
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
    # Always use official India-POV Natural Earth dataset (Aksai Chin, Shaksgam, PoK, Siachen inside IND).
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


def _ease_in_out(u: float) -> float:
    u = max(0.0, min(1.0, u))
    return u * u * (3.0 - 2.0 * u)


def _fit_bbox(bbox: list[float], W: int, H: int) -> tuple[float, float, float, float]:
    """Adjust [lon0, lat0, lon1, lat1] to match aspect ratio W/H cleanly."""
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

    # Pass 2: animated curved arcs
    for rt in (routes or []):
        src = rt.get("from")
        dst = rt.get("to")
        if not src or not dst:
            continue
        t0 = float(rt.get("start_u", 0.0))
        t1 = float(rt.get("end_u", 1.0))
        u = max(0.0, min(1.0, (progress - t0) / max(0.01, t1 - t0)))
        if u <= 0.01:
            continue
        p0 = _proj(float(src[0]), float(src[1]), fit, W, H)
        p1 = _proj(float(dst[0]), float(dst[1]), fit, W, H)
        mx, my = 0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1])
        dist = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        arc_h = float(rt.get("arc_height", 0.22)) * dist
        ctrl = (mx, my - arc_h)
        steps = max(2, int(48 * u))
        pts = []
        for i in range(steps + 1):
            s = (i / 48.0)
            q = 1.0 - s
            x = q * q * p0[0] + 2.0 * q * s * ctrl[0] + s * s * p1[0]
            y = q * q * p0[1] + 2.0 * q * s * ctrl[1] + s * s * p1[1]
            pts.append([int(round(x)), int(round(y))])
        arr = np.array(pts, dtype=np.int32)
        col_rgb = hex_to_rgb(rt.get("color", "#EF4444"))
        col_bgr = col_rgb[::-1]
        thick = max(3, int(H * 0.0045))
        if is_ink:
            cv2.polylines(canvas, [arr], False, (17, 17, 17), thick + 4, cv2.LINE_AA)
            cv2.polylines(canvas, [arr], False, col_bgr, thick, cv2.LINE_AA)
        else:
            glow = canvas.copy()
            cv2.polylines(glow, [arr], False, col_bgr, thick * 3, cv2.LINE_AA)
            cv2.addWeighted(glow, 0.35, canvas, 0.65, 0.0, dst=canvas)
            cv2.polylines(canvas, [arr], False, col_bgr, thick, cv2.LINE_AA)
        tip = tuple(pts[-1])
        cv2.circle(canvas, tip, thick * 2, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(canvas, tip, thick + 2, (17, 17, 17) if is_ink else col_bgr, 2, cv2.LINE_AA)

    if style == "style3":
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        nx = (xx - 0.5 * W) / (0.5 * W)
        ny = (yy - 0.5 * H) / (0.5 * H)
        rad = np.clip(np.sqrt(nx * nx + ny * ny), 0.0, 1.5)
        vig = np.clip(1.0 - 0.42 * np.maximum(0.0, rad - 0.55) ** 1.5, 0.45, 1.0)[..., None]
        canvas = (canvas.astype(np.float32) * vig).astype(np.uint8)

    rgb = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
    img = Image.fromarray(rgb)
    draw = ImageDraw.Draw(img, "RGBA")
    lbl_font = _load_font(max(18, int(H * 0.028)))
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
            tx, ty = px + dot_r + 10, py - dot_r - 12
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
