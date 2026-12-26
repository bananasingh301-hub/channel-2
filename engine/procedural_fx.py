#!/usr/bin/env python3
"""
procedural_fx.py - Real OpenCV + NumPy procedural FX: explicit plate blur, cv2.remap living-
background warps, ambient motes, smoke plumes, recoil blasts, and virtual handheld camera.
"""
import math
import cv2
import numpy as np


def _c01(x: float) -> float:
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def _ease_out_cubic(u: float) -> float:
    u = _c01(u)
    return 1.0 - (1.0 - u) ** 3


def _alpha_blend_rgba(
    canvas_rgb: np.ndarray,
    overlay_rgba: np.ndarray,
    x0: int,
    y0: int,
    alpha_mul: float = 1.0,
    premultiplied: bool = False,
):
    """Composite overlay_rgba (straight or premultiplied) onto canvas_rgb in-place without dark halos."""
    if overlay_rgba is None or overlay_rgba.size == 0 or alpha_mul <= 1e-4:
        return
    ch, cw = canvas_rgb.shape[:2]
    oh, ow = overlay_rgba.shape[:2]
    sx0, sy0 = max(0, -x0), max(0, -y0)
    dx0, dy0 = max(0, x0), max(0, y0)
    sx1, sy1 = min(ow, cw - x0), min(oh, ch - y0)
    if sx1 <= sx0 or sy1 <= sy0:
        return
    patch = overlay_rgba[sy0:sy1, sx0:sx1]
    a = (patch[:, :, 3:4].astype(np.float32) / 255.0) * float(alpha_mul)
    dst = canvas_rgb[dy0:dy0 + (sy1 - sy0), dx0:dx0 + (sx1 - sx0)].astype(np.float32)
    src = patch[:, :, :3].astype(np.float32)
    if dst.shape[2] == 4:
        dst_a = dst[:, :, 3:4] / 255.0
        out_rgb = (src * float(alpha_mul) if premultiplied else src * a) + dst[:, :, :3] * (1.0 - a)
        out_a = (a + dst_a * (1.0 - a)) * 255.0
        out = np.concatenate([out_rgb, out_a], axis=-1)
    elif premultiplied:
        out = src * float(alpha_mul) + dst * (1.0 - a)
    else:
        out = src * a + dst * (1.0 - a)
    canvas_rgb[dy0:dy0 + (sy1 - sy0), dx0:dx0 + (sx1 - sx0)] = np.clip(out, 0, 255).astype(np.uint8)


def _additive_blend_rgb(canvas_rgb: np.ndarray, glow_rgb: np.ndarray, strength: float = 1.0):
    if strength <= 1e-4:
        return
    out = canvas_rgb.astype(np.float32) + glow_rgb.astype(np.float32) * float(strength)
    np.clip(out, 0, 255, out=out)
    canvas_rgb[:] = out.astype(np.uint8)


# =====================================================================
# 0. OPTIONAL PLATE GAUSSIAN BLUR
# =====================================================================
def apply_subject_dof_blur(plate_rgb: np.ndarray, scene: dict, active_actors: list[dict] | None = None) -> np.ndarray:
    """Optional Gaussian background blur controlled by scene["plate_blur"] (default 0 / sharp)."""
    blur_cfg = scene.get("plate_blur", 0)
    if isinstance(blur_cfg, bool):
        sigma = 0.0
    elif isinstance(blur_cfg, str):
        norm = blur_cfg.strip().lower()
        if norm in ("auto", "none", "off", "false", "no", "disabled", ""):
            sigma = 0.0
        else:
            sigma = max(0.0, float(norm))
    elif blur_cfg is None:
        sigma = 0.0
    else:
        sigma = max(0.0, float(blur_cfg))
    if not math.isfinite(sigma) or sigma <= 0.1:
        return plate_rgb
    return cv2.GaussianBlur(plate_rgb, (0, 0), sigmaX=sigma, sigmaY=sigma)


# =====================================================================
# 1. VIRTUAL HANDHELD CAMERA + SHOCKWAVE IMPACT SPIKES
# =====================================================================
def handheld_camera_offset(t: float, cfg: dict | None) -> tuple[float, float, float]:
    if not cfg:
        return 0.0, 0.0, 0.0
    sway = float(cfg.get("sway_norm", float(cfg.get("sway_px", 3.5)) / 1080.0))
    freq = float(cfg.get("freq", 0.9))
    dx = sway * (0.65 * math.sin(2.0 * math.pi * freq * t + 0.4) + 0.35 * math.sin(2.0 * math.pi * (freq * 1.73) * t + 1.9))
    dy = sway * (0.60 * math.cos(2.0 * math.pi * (freq * 0.82) * t + 0.8) + 0.40 * math.sin(2.0 * math.pi * (freq * 1.41) * t))
    dz = 0.0
    imp_amp = float(cfg.get("impact_amp", 0.016))
    for it in (cfg.get("impact_times") or []):
        dt = t - float(it)
        if 0.0 <= dt <= 0.45:
            env = math.exp(-dt * 9.5)
            dx += imp_amp * env * math.sin(2.0 * math.pi * 24.0 * dt)
            dy += imp_amp * 0.85 * env * math.cos(2.0 * math.pi * 21.0 * dt)
            dz += 0.045 * env
    return dx, dy, dz


# =====================================================================
# 2. LIVING BACKGROUND (cv2.remap SINUSOIDAL MESH WARP + MOTES)
# =====================================================================
def apply_living_mesh_warp(img: np.ndarray, t: float, cfg: dict | None) -> np.ndarray:
    """Sinusoidal cv2.remap warp for flags, banners, water ripples, and foliage (never human torsos)."""
    if not cfg:
        return img
    h, w = img.shape[:2]
    amp = float(cfg.get("amp_px", 4.5))
    freq = float(cfg.get("freq_hz", 1.5))
    wl = max(20.0, float(cfg.get("wavelength_px", 160.0)))
    axis = str(cfg.get("axis", "x")).lower()
    reg = cfg.get("region") or [0.0, 0.0, 1.0, 1.0]
    rx0, ry0 = max(0, int(w * float(reg[0]))), max(0, int(h * float(reg[1])))
    rx1, ry1 = min(w, int(w * float(reg[2]))), min(h, int(h * float(reg[3])))
    if rx1 - rx0 < 8 or ry1 - ry0 < 8:
        return img

    out = img.copy()
    sub = out[ry0:ry1, rx0:rx1]
    sh, sw = sub.shape[:2]
    yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
    fy = np.minimum(yy / max(1.0, sh * 0.15), (sh - 1 - yy) / max(1.0, sh * 0.15))
    fx = np.minimum(xx / max(1.0, sw * 0.15), (sw - 1 - xx) / max(1.0, sw * 0.15))
    mask = np.clip(np.minimum(fx, fy), 0.0, 1.0)
    phase = 2.0 * math.pi * freq * t

    if axis == "y":
        dy = amp * mask * np.sin((2.0 * math.pi * xx / wl) - phase)
        dx = (amp * 0.35) * mask * np.cos((2.0 * math.pi * yy / wl) - phase * 0.7)
    else:
        dx = amp * mask * np.sin((2.0 * math.pi * yy / wl) - phase)
        dy = (amp * 0.30) * mask * np.cos((2.0 * math.pi * xx / wl) - phase * 0.8)

    map_x = np.clip(xx + dx, 0, sw - 1)
    map_y = np.clip(yy + dy, 0, sh - 1)
    out[ry0:ry1, rx0:rx1] = cv2.remap(sub, map_x, map_y, interpolation=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT101)
    return out


def draw_ambient_motes(canvas_rgb: np.ndarray, t: float, cfg: dict | None, seed: int = 1):
    if not cfg:
        return
    h, w = canvas_rgb.shape[:2]
    count = int(cfg.get("count", 28))
    color = tuple(int(c) for c in (cfg.get("color") or [245, 236, 210]))
    vx, vy = float(cfg.get("vx", 0.08)), float(cfg.get("vy", -0.02))
    alpha = float(cfg.get("alpha", 0.35))
    rng = np.random.default_rng(seed + 713)
    xs, ys = rng.uniform(0.0, 1.0, count), rng.uniform(0.0, 1.0, count)
    spds, rads, phases = rng.uniform(0.5, 1.6, count), rng.integers(2, 6, count), rng.uniform(0.0, 2.0 * math.pi, count)

    overlay = np.zeros_like(canvas_rgb, dtype=np.float32)
    for i in range(count):
        px = int(((xs[i] + vx * spds[i] * t + 0.015 * math.sin(1.7 * t + phases[i])) % 1.0) * w)
        py = int(((ys[i] + vy * spds[i] * t + 0.012 * math.cos(1.3 * t + phases[i])) % 1.0) * h)
        cv2.circle(overlay, (px, py), int(rads[i]), color, -1, lineType=cv2.LINE_AA)
    _additive_blend_rgb(canvas_rgb, cv2.GaussianBlur(overlay, (5, 5), 0), strength=alpha)


# =====================================================================
# 3. MULTI-OCTAVE PROCEDURAL NOISE SMOKE PLUME
# =====================================================================
def _value_noise_2d(h: int, w: int, scale: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    grid = rng.uniform(0.0, 1.0, (max(2, h // scale + 2), max(2, w // scale + 2))).astype(np.float32)
    return cv2.resize(grid, (w, h), interpolation=cv2.INTER_CUBIC)


def draw_procedural_smoke_plume(
    canvas_rgb: np.ndarray,
    fx: dict,
    local_t: float,
    W: int,
    H: int,
    seed: int = 1,
    screen_origin: tuple[float, float] | None = None,
):
    t0 = float(fx.get("start", 0.0))
    t1 = float(fx.get("end", t0 + 2.0))
    if not (t0 <= local_t <= t1):
        return
    tau = local_t - t0
    if screen_origin is not None:
        ox, oy = float(screen_origin[0]), float(screen_origin[1])
    elif isinstance(fx.get("pos"), (list, tuple)) and len(fx["pos"]) == 2:
        ox, oy = float(fx["pos"][0]) * W, float(fx["pos"][1]) * H
    else:
        ox, oy = float(fx.get("wx", 0.5)) * W, float(fx.get("wy", 0.5)) * H
    wind_x, rise_y = float(fx.get("wind_x", 0.12)) * W, float(fx.get("rise_y", -0.20)) * H
    puffs, life = int(fx.get("puffs", 8)), float(fx.get("puff_life", 1.2))
    raw_col = fx.get("color")
    if isinstance(raw_col, str) and raw_col.startswith("#") and len(raw_col) in (4, 7):
        h_c = raw_col.lstrip("#")
        if len(h_c) == 3:
            h_c = "".join(c * 2 for c in h_c)
        col = np.array([int(h_c[0:2], 16), int(h_c[2:4], 16), int(h_c[4:6], 16)], dtype=np.float32)
    else:
        col = np.array(raw_col or [220, 218, 212], dtype=np.float32)
    base_r = max(18, int(H * float(fx.get("size_frac", 0.045))))
    opacity = float(fx.get("opacity", 0.55))

    sz = 64
    fbm = 0.55 * _value_noise_2d(sz, sz, 16, seed + 11) + 0.30 * _value_noise_2d(sz, sz, 8, seed + 23) + 0.15 * _value_noise_2d(sz, sz, 4, seed + 37)
    yy, xx = np.mgrid[0:sz, 0:sz].astype(np.float32)
    radial = np.clip(1.0 - np.hypot((xx - sz / 2.0) / (sz / 2.0), (yy - sz / 2.0) / (sz / 2.0)) ** 1.6, 0.0, 1.0)
    wispy = np.clip((fbm * 1.35 - 0.15) * radial, 0.0, 1.0)

    for i in range(puffs):
        if tau < (i * 0.06):
            continue
        u = ((tau + i * (life / max(1, puffs))) % life) / max(1e-4, life)
        cx = ox + wind_x * (u ** 1.2) + math.sin(u * 5.0 + i) * 14.0
        cy = oy + rise_y * u
        r = int(base_r * (0.55 + 1.45 * u))
        if r < 4:
            continue
        a_u = opacity * math.sin(math.pi * _c01(u)) * (1.0 - 0.35 * u)
        patch_a = cv2.resize(wispy, (r * 2, r * 2), interpolation=cv2.INTER_LINEAR)
        rgba = np.zeros((r * 2, r * 2, 4), dtype=np.uint8)
        rgba[:, :, 0], rgba[:, :, 1], rgba[:, :, 2] = int(col[0]), int(col[1]), int(col[2])
        rgba[:, :, 3] = np.clip(patch_a * 255.0 * a_u, 0, 255).astype(np.uint8)
        _alpha_blend_rgba(canvas_rgb, rgba, int(cx - r), int(cy - r), 1.0, premultiplied=False)


# =====================================================================
# 4. DAMPED-SPRING RECOIL BLAST + BALLISTIC SPARKS + RIM LIGHT
# =====================================================================
def draw_recoil_blast(canvas_rgb: np.ndarray, fx: dict, local_t: float, W: int, H: int, seed: int = 1):
    t0 = float(fx.get("at", fx.get("start", 0.0)))
    dur = float(fx.get("dur", 0.75))
    dt = local_t - t0
    if not (0.0 <= dt <= dur):
        return
    u = _c01(dt / max(1e-4, dur))
    cx, cy = int(float(fx.get("wx", 0.5)) * W), int(float(fx.get("wy", 0.5)) * H)
    core_col = tuple(int(c) for c in (fx.get("color") or [255, 195, 90]))
    scale = float(fx.get("scale", 1.0))

    if dt < 0.16:
        flash_k = (1.0 - dt / 0.16) ** 2 * float(fx.get("rim_strength", 0.28))
        yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
        d = np.hypot((xx * 4.0 - cx) / max(W, 1), (yy * 4.0 - cy) / max(H, 1))
        rim_full = cv2.resize(np.clip(1.0 - d * 1.4, 0.0, 1.0) * flash_k, (W, H), interpolation=cv2.INTER_LINEAR)[:, :, None]
        canvas_rgb[:] = np.clip(canvas_rgb.astype(np.float32) + np.array([255.0, 165.0, 75.0], dtype=np.float32).reshape(1, 1, 3) * rim_full, 0, 255).astype(np.uint8)

    if dt < 0.24:
        ck = (1.0 - dt / 0.24) ** 1.5
        glow = np.zeros_like(canvas_rgb, dtype=np.float32)
        r_core = int(max(12, 85 * scale * (0.4 + 0.9 * (dt / 0.24))))
        cv2.circle(glow, (cx, cy), r_core, core_col, -1, lineType=cv2.LINE_AA)
        cv2.circle(glow, (cx, cy), int(r_core * 0.55), (255, 252, 240), -1, lineType=cv2.LINE_AA)
        _additive_blend_rgb(canvas_rgb, cv2.GaussianBlur(glow, (31, 31), 0), strength=0.95 * ck)

    ring_r = int(max(10, (40 + 360 * _ease_out_cubic(u)) * scale))
    ring_a = (1.0 - u) ** 1.8 * 0.75
    if ring_a > 0.02:
        rl = np.zeros_like(canvas_rgb, dtype=np.float32)
        cv2.circle(rl, (cx, cy), ring_r, (255, 235, 190), max(2, int(10 * (1.0 - u))), lineType=cv2.LINE_AA)
        _additive_blend_rgb(canvas_rgb, cv2.GaussianBlur(rl, (9, 9), 0), strength=ring_a)

    n_sparks = int(fx.get("sparks", 24))
    rng = np.random.default_rng(seed + int(t0 * 1000))
    angles, speeds = rng.uniform(0.0, 2.0 * math.pi, n_sparks), rng.uniform(220.0, 920.0, n_sparks) * scale
    drag, grav = 2.6, 980.0 * scale
    sl = np.zeros_like(canvas_rgb, dtype=np.float32)
    exp_d = (1.0 - math.exp(-drag * dt)) / drag
    dt_p = max(0.0, dt - 0.025)
    exp_p = (1.0 - math.exp(-drag * dt_p)) / drag
    for i in range(n_sparks):
        vx0, vy0 = math.cos(angles[i]) * speeds[i], math.sin(angles[i]) * speeds[i] - 180.0 * scale
        cv2.line(sl, (int(cx + vx0 * exp_p), int(cy + vy0 * exp_p + 0.5 * grav * dt_p * dt_p)),
                 (int(cx + vx0 * exp_d), int(cy + vy0 * exp_d + 0.5 * grav * dt * dt)), (255, 220, 120), 3, lineType=cv2.LINE_AA)
    _additive_blend_rgb(canvas_rgb, sl, strength=(1.0 - u) ** 1.3)

    draw_procedural_smoke_plume(
        canvas_rgb,
        {"wx": cx / float(W), "wy": cy / float(H), "start": t0, "end": t0 + dur,
         "wind_x": float(fx.get("wind_x", 0.08)), "rise_y": -0.14, "puffs": 5, "puff_life": dur,
         "size_frac": 0.055 * scale, "opacity": 0.45 * (1.0 - u * 0.6)},
        local_t, W, H, seed=seed + 91,
    )
