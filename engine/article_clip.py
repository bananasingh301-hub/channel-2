#!/usr/bin/env python3
"""
article_clip.py - Real Playwright Automated Article Screenshot Capture & Highlighter for Channel 2.

Fake typed-out rectangular article boxes are REMOVED. Every article receipt in Channel 2
must be a REAL webpage screenshot captured automatically via Playwright Chromium from a
verified source URL, with an animated yellow highlighter sweep over the real headline/quote.

CLI:
  python engine/article_clip.py capture-url "https://www.isro.gov.in/..." \
      --highlight "7-satellite regional network" --out projects/<slug>/articles/isro.png
  python engine/article_clip.py article-card --screenshot projects/<slug>/articles/isro.png \
      --source "ISRO" --highlight-box 0.12,0.34,0.78,0.42 --out card.png
"""
from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]


def _load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    cands = (
        [
            ROOT / "Inter-ExtraBold.ttf",
            Path("C:/Windows/Fonts/arialbd.ttf"),
            Path("C:/Windows/Fonts/segoeuib.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"),
            Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
            Path("/Library/Fonts/Arial Bold.ttf"),
        ]
        if bold
        else [
            Path("C:/Windows/Fonts/arial.ttf"),
            Path("C:/Windows/Fonts/segoeui.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"),
            Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
            Path("/Library/Fonts/Arial.ttf"),
        ]
    )
    for c in cands:
        if c.is_file():
            try:
                return ImageFont.truetype(str(c), size)
            except OSError:
                continue
    return ImageFont.load_default()


def capture_article_screenshot(
    url: str,
    out_path: Path | str,
    highlight_phrase: str = "",
    viewport_w: int = 1280,
    viewport_h: int = 800,
    timeout_ms: int = 25000,
) -> dict:
    """Use Playwright Chromium to capture a real webpage screenshot and locate highlight_phrase in the DOM.

    Returns dict: {"screenshot_path", "url", "highlight_phrase", "highlight_box": [u0,v0,u1,v1] | None}.
    """
    from playwright.sync_api import sync_playwright

    out_p = Path(out_path)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    highlight_box: list[float] | None = None

    with sync_playwright() as p:
        _exe = next(
            (x for x in ("/usr/bin/chromium", "/usr/bin/google-chrome", "/usr/bin/chromium-browser") if os.path.exists(x)),
            None,
        )
        try:
            browser = p.chromium.launch(headless=True)
        except Exception as primary_exc:
            launch_kw: dict = {"headless": True, "args": ["--no-sandbox", "--disable-dev-shm-usage"]}
            if _exe:
                launch_kw["executable_path"] = _exe
            try:
                browser = p.chromium.launch(**launch_kw)
            except Exception as fallback_exc:
                raise fallback_exc from primary_exc
        try:
            ctx = browser.new_context(
                viewport={"width": viewport_w, "height": viewport_h},
                device_scale_factor=2 if viewport_w < viewport_h else 1,
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
                ),
            )
            page = ctx.new_page()
            page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
            page.wait_for_timeout(1200)

            # Dismiss common cookie banners / fixed popups cleanly
            page.evaluate(
                """() => {
                    const selectors = [
                        '[id*="cookie" i]', '[class*="cookie" i]', '[id*="consent" i]',
                        '[class*="consent" i]', '[class*="paywall" i]', '[class*="modal-backdrop" i]',
                        '[aria-label*="cookie" i]', '.onetrust-pc-dark-filter', '#onetrust-banner-sdk'
                    ];
                    for (const sel of selectors) {
                        document.querySelectorAll(sel).forEach(el => {
                            const st = window.getComputedStyle(el);
                            if (st.position === 'fixed' || st.position === 'sticky' || parseInt(st.zIndex || '0') > 50) {
                                el.remove();
                            }
                        });
                    }
                }"""
            )

            # Locate highlight_phrase in real DOM text nodes, scroll it cleanly into upper-mid view, and measure box
            if highlight_phrase.strip():
                box = page.evaluate(
                    """(phrase) => {
                        const target = phrase.trim().toLowerCase();
                        if (!target) return null;
                        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
                        let node;
                        while ((node = walker.nextNode())) {
                            const txt = (node.nodeValue || '').toLowerCase();
                            const idx = txt.indexOf(target);
                            if (idx >= 0) {
                                const range = document.createRange();
                                range.setStart(node, idx);
                                range.setEnd(node, idx + target.length);
                                const el = node.parentElement;
                                if (el) el.scrollIntoView({block: 'center', inline: 'nearest'});
                                const rect = range.getBoundingClientRect();
                                if (rect.width > 4 && rect.height > 4) {
                                    return {
                                        x0: rect.left / window.innerWidth,
                                        y0: rect.top / window.innerHeight,
                                        x1: rect.right / window.innerWidth,
                                        y1: rect.bottom / window.innerHeight
                                    };
                                }
                            }
                        }
                        return null;
                    }""",
                    highlight_phrase,
                )
                if isinstance(box, dict):
                    highlight_box = [
                        round(max(0.0, min(1.0, float(box["x0"]))), 4),
                        round(max(0.0, min(1.0, float(box["y0"]))), 4),
                        round(max(0.0, min(1.0, float(box["x1"]))), 4),
                        round(max(0.0, min(1.0, float(box["y1"]))), 4),
                    ]

            page.screenshot(path=str(out_p), full_page=False)
        finally:
            browser.close()

    meta = {
        "screenshot_path": str(out_p),
        "url": url,
        "highlight_phrase": highlight_phrase,
        "highlight_box": highlight_box,
    }
    meta_p = out_p.with_suffix(".json")
    meta_p.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


def render_article_card(
    W: int,
    H: int,
    source: str,
    headline: str = "",
    body: str = "",
    date_str: str = "",
    highlight_phrase: str = "",
    progress: float = 1.0,
    style: str = "ink",
    screenshot_path: str | None = None,
    highlight_box: list[float] | None = None,
) -> np.ndarray:
    """Composite a REAL Playwright-captured article screenshot onto an editorial backdrop with animated highlight sweep.

    In portrait (9:16, H > W), wide desktop screenshots are tightly cropped around the highlight_box
    (or headline zone) so the headline fills ~92% of screen width at crisp mobile-readable size.
    Fake text-only rectangular boxes are disabled; screenshot_path must point to a real image file.
    """
    if not screenshot_path or not Path(screenshot_path).is_file():
        raise FileNotFoundError(
            f"Real article screenshot required (fake generated article boxes are banned). "
            f"Capture one first via: python engine/article_clip.py capture-url <URL> --out <path>. "
            f"Got screenshot_path={screenshot_path!r}"
        )

    is_portrait = H > W
    # Sleek high-contrast editorial desk backdrop (never empty flat beige on mobile)
    bg_col = (18, 24, 36) if (is_portrait or style in ("style3", "dslr")) else (242, 236, 214)
    accent = (37, 99, 235) if style != "style3" else (220, 38, 38)
    hl_col = (255, 224, 40, 175)

    img = Image.new("RGB", (W, H), bg_col)
    draw = ImageDraw.Draw(img, "RGBA")

    # Subtle editorial blueprint grid backdrop
    step = max(48, W // 18)
    grid_col = (255, 255, 255, 14) if (is_portrait or style in ("style3", "dslr")) else (26, 26, 26, 16)
    for gx in range(0, W, step):
        draw.line([(gx, 0), (gx, H)], fill=grid_col, width=1)
    for gy in range(0, H, step):
        draw.line([(0, gy), (W, gy)], fill=grid_col, width=1)

    with Image.open(screenshot_path) as _im:
        shot = _im.convert("RGB")
    sw, sh = shot.width, shot.height

    def _valid_hbox(raw) -> list[float] | None:
        if not raw or len(raw) != 4:
            return None
        try:
            c = [float(v) for v in raw]
        except (TypeError, ValueError):
            return None
        if not all(math.isfinite(v) for v in c):
            return None
        if c[2] <= c[0] or c[3] <= c[1]:
            return None
        # Reject boxes completely outside the normalized screenshot viewport
        if c[2] <= 0.0 or c[0] >= 1.0 or c[3] <= 0.0 or c[1] >= 1.0:
            return None
        return [max(0.0, min(1.0, c[0])), max(0.0, min(1.0, c[1])), max(0.0, min(1.0, c[2])), max(0.0, min(1.0, c[3]))]

    # Resolve highlight_box from arg or sidecar .json
    hbox: list[float] | None = _valid_hbox(highlight_box)
    if hbox is None:
        sidecar = Path(screenshot_path).with_suffix(".json")
        if sidecar.is_file():
            try:
                loaded_hb = json.loads(sidecar.read_text(encoding="utf-8")).get("highlight_box")
                hbox = _valid_hbox(loaded_hb)
            except (OSError, ValueError, TypeError):
                hbox = None

    # Portrait readability upgrade: crop wide desktop screenshots OR overly tall mobile screenshots
    # so the headline/receipt fills ~90% of portrait screen width cleanly above subtitles.
    if is_portrait and sw > sh * 1.05:
        if hbox:
            bw = max(0.36, hbox[2] - hbox[0])
            bh = max(0.14, hbox[3] - hbox[1])
            crop_w = min(1.0, max(bw * 1.75, 0.68))
            crop_h = min(1.0, max(bh * 3.0, crop_w * (sw / max(1, sh)) * 0.74))
            cy = 0.5 * (hbox[1] + hbox[3])
            u0 = max(0.0, min(1.0 - crop_w, hbox[0] - 0.08))
        else:
            cy = 0.34
            crop_w, crop_h = 0.68, 0.62
            u0 = max(0.0, min(1.0 - crop_w, 0.50 - crop_w / 2.0))
        v0 = max(0.0, min(1.0 - crop_h, cy - crop_h * 0.42))
        u1 = min(1.0, u0 + crop_w)
        v1 = min(1.0, v0 + crop_h)
        px0, py0 = int(round(u0 * sw)), int(round(v0 * sh))
        px1, py1 = max(px0 + 64, int(round(u1 * sw))), max(py0 + 64, int(round(v1 * sh)))
        px1, py1 = min(sw, px1), min(sh, py1)
        shot = shot.crop((px0, py0, px1, py1))
        if hbox:
            cu_span = max(1e-6, (px1 - px0) / float(sw))
            cv_span = max(1e-6, (py1 - py0) / float(sh))
            cu0, cv0 = px0 / float(sw), py0 / float(sh)
            nx0 = max(0.0, min(1.0, (hbox[0] - cu0) / cu_span))
            ny0 = max(0.0, min(1.0, (hbox[1] - cv0) / cv_span))
            nx1 = max(0.0, min(1.0, (hbox[2] - cu0) / cu_span))
            ny1 = max(0.0, min(1.0, (hbox[3] - cv0) / cv_span))
            hbox = [nx0, ny0, nx1, ny1] if (nx1 - nx0 > 1e-4 and ny1 - ny0 > 1e-4) else None
    elif is_portrait and sh > sw * 1.15:
        target_aspect = 0.92
        crop_h = min(1.0, (sw / max(1.0, float(sh))) / target_aspect)
        if hbox:
            bh = max(0.05, hbox[3] - hbox[1])
            crop_h = min(1.0, max(crop_h, bh * 2.2))
            cy = 0.5 * (hbox[1] + hbox[3])
            v0 = max(0.0, min(1.0 - crop_h, cy - crop_h * 0.40))
        else:
            v0 = 0.0
        v1 = min(1.0, v0 + crop_h)
        py0 = int(round(v0 * sh))
        py1 = min(sh, max(py0 + 64, int(round(v1 * sh))))
        shot = shot.crop((0, py0, sw, py1))
        if hbox:
            cv_span = max(1e-6, (py1 - py0) / float(sh))
            cv0 = py0 / float(sh)
            ny0 = max(0.0, min(1.0, (hbox[1] - cv0) / cv_span))
            ny1 = max(0.0, min(1.0, (hbox[3] - cv0) / cv_span))
            hbox = [hbox[0], ny0, hbox[2], ny1] if (hbox[2] - hbox[0] > 1e-4 and ny1 - ny0 > 1e-4) else None

    # Gentle kinetic push-in (1.00 -> 1.05x) while keeping border + offset shadow inside frame
    pad = 10
    zoom = 1.0 + 0.05 * max(0.0, min(1.0, float(progress)))
    safe_max_w = max(32, W - 2 * (pad + 16))
    max_w = min(safe_max_w, int(W * (0.90 if is_portrait else 0.84) * zoom))
    max_h = int(H * (0.58 if is_portrait else 0.72) * zoom)
    scale = min(max_w / max(1, shot.width), max_h / max(1, shot.height))
    nw, nh = max(32, int(round(shot.width * scale))), max(32, int(round(shot.height * scale)))
    shot_r = shot.resize((nw, nh), Image.Resampling.LANCZOS)

    sx = (W - nw) // 2
    sy = max(int(H * 0.10), int(H * 0.44) - nh // 2)
    if sy + nh > int(H * 0.74 if is_portrait else H * 0.82):
        sy = max(int(H * 0.08), int(H * (0.74 if is_portrait else 0.82)) - nh)

    # Crisp ink paper-clipping card + bold offset shadow
    draw.rounded_rectangle([sx - pad + 14, sy - pad + 16, sx + nw + pad + 14, sy + nh + pad + 16], radius=14, fill=(4, 6, 12, 185))
    draw.rounded_rectangle([sx - pad, sy - pad, sx + nw + pad, sy + nh + pad], radius=14, fill=(255, 255, 255, 255), outline=(17, 17, 17, 255), width=5)
    img.paste(shot_r, (sx, sy))

    # Animated yellow highlighter sweep over real DOM highlight_box
    if hbox and len(hbox) == 4 and (hbox[2] - hbox[0] > 1e-4) and (hbox[3] - hbox[1] > 1e-4):
        u = max(0.0, min(1.0, (progress - 0.10) / 0.48))
        if u > 0.0:
            hx0 = sx + float(hbox[0]) * nw - 6
            hy0 = sy + float(hbox[1]) * nh - 3
            hx1 = hx0 + (float(hbox[2]) - float(hbox[0])) * nw * u + 12
            hy1 = sy + float(hbox[3]) * nh + 3
            if hx1 > hx0 and hy1 > hy0:
                draw.rectangle([hx0, hy0, hx1, hy1], fill=hl_col)

    # Bold source + date pill cleanly tucked above the top-left of the clipping (clamped within frame)
    if source:
        lbl = source.upper() + (f" · {date_str.upper()}" if date_str else "")
        fsize = max(22, int(H * (0.020 if is_portrait else 0.024)))
        min_fsize = max(14, int(H * 0.013))
        max_pill_w = max(80, W - 48)
        while True:
            sfont = _load_font(fsize, bold=True)
            bb = draw.textbbox((0, 0), lbl, font=sfont)
            tw, th = bb[2] - bb[0], bb[3] - bb[1]
            if tw + 30 <= max_pill_w or fsize <= min_fsize:
                break
            fsize = max(min_fsize, fsize - 2)
        if tw + 30 > max_pill_w:
            while len(lbl) > 4:
                lbl = lbl[:-2].rstrip() + "…"
                bb = draw.textbbox((0, 0), lbl, font=sfont)
                tw, th = bb[2] - bb[0], bb[3] - bb[1]
                if tw + 30 <= max_pill_w:
                    break
        pill_w = tw + 30
        px = max(24, min(sx + 8, W - 24 - pill_w))
        py = max(24, sy - th - 30)
        draw.rounded_rectangle([px, py, px + pill_w, py + th + 16], radius=8, fill=(*accent, 255), outline=(17, 17, 17, 255), width=3)
        draw.text((px + 15, py + 7), lbl, font=sfont, fill=(255, 255, 255, 255))

    return np.asarray(img, dtype=np.uint8)


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Real Playwright Article Screenshot Capture & Renderer")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cap = sub.add_parser("capture-url", help="Capture a real webpage screenshot via Playwright Chromium")
    p_cap.add_argument("url", help="Verified article or official gov/UN URL")
    p_cap.add_argument("--highlight", default="", help="Exact phrase to locate and record highlight_box in DOM")
    p_cap.add_argument("--out", required=True, help="Output PNG path")
    p_cap.add_argument("--viewport", default="1280x800", help="Browser viewport WxH (default 1280x800; use --portrait for 430x932 mobile Shorts)")
    p_cap.add_argument("--portrait", action="store_true", help="Use mobile portrait viewport (430x932) for 9:16 Shorts readability")

    p_art = sub.add_parser("article-card", help="Render real article screenshot frame PNG")
    p_art.add_argument("--screenshot", required=True, help="Path to real Playwright-captured article PNG")
    p_art.add_argument("--source", required=True)
    p_art.add_argument("--date", default="")
    p_art.add_argument("--highlight-box", default=None, help="Optional normalized u0,v0,u1,v1 highlight rect")
    p_art.add_argument("--style", default="ink", choices=["ink", "style1", "style3"])
    p_art.add_argument("--size", default="1920x1080")
    p_art.add_argument("--out", required=True)

    args = ap.parse_args()
    if args.cmd == "capture-url":
        vw, vh = (430, 932) if getattr(args, "portrait", False) else (int(x) for x in args.viewport.lower().split("x"))
        meta = capture_article_screenshot(args.url, args.out, highlight_phrase=args.highlight, viewport_w=vw, viewport_h=vh)
        print(json.dumps(meta, indent=2))
        return 0
    if args.cmd == "article-card":
        W, H = (int(x) for x in args.size.lower().split("x"))
        hbox = [float(x) for x in args.highlight_box.split(",")] if args.highlight_box else None
        arr = render_article_card(W, H, args.source, date_str=args.date, style=args.style, screenshot_path=args.screenshot, highlight_box=hbox)
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(arr).save(args.out)
        print(f"Wrote real article frame -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
