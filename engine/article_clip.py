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
        browser = p.chromium.launch(headless=True)
        try:
            ctx = browser.new_context(
                viewport={"width": viewport_w, "height": viewport_h},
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

    Fake text-only rectangular boxes are disabled; screenshot_path must point to a real image file.
    """
    if not screenshot_path or not Path(screenshot_path).is_file():
        raise FileNotFoundError(
            f"Real article screenshot required (fake generated article boxes are banned). "
            f"Capture one first via: python engine/article_clip.py capture-url <URL> --out <path>. "
            f"Got screenshot_path={screenshot_path!r}"
        )

    bg_col = (242, 236, 214) if style == "ink" else ((14, 16, 22) if style == "style3" else (22, 32, 46))
    accent = (37, 99, 235) if style != "style3" else (220, 38, 38)
    hl_col = (255, 230, 25, 165)

    img = Image.new("RGB", (W, H), bg_col)
    draw = ImageDraw.Draw(img, "RGBA")

    # Subtle editorial grid backdrop
    step = max(48, W // 20)
    grid_col = (26, 26, 26, 16) if style == "ink" else (255, 255, 255, 12)
    for gx in range(0, W, step):
        draw.line([(gx, 0), (gx, H)], fill=grid_col, width=1)
    for gy in range(0, H, step):
        draw.line([(0, gy), (W, gy)], fill=grid_col, width=1)

    # Load real webpage screenshot and scale cleanly inside safe margins above subtitles
    shot = Image.open(screenshot_path).convert("RGB")
    max_w = int(W * 0.82)
    max_h = int(H * (0.60 if H > W else 0.70))
    scale = min(max_w / max(1, shot.width), max_h / max(1, shot.height))
    nw, nh = max(32, int(round(shot.width * scale))), max(32, int(round(shot.height * scale)))
    shot_r = shot.resize((nw, nh), Image.Resampling.LANCZOS)

    sx = (W - nw) // 2
    sy = max(int(H * 0.06), int(H * 0.43) - nh // 2)
    if sy + nh > int(H * 0.80):
        sy = max(int(H * 0.04), int(H * 0.80) - nh)

    # Crisp ink browser-clipping frame + offset shadow
    pad = 8
    draw.rounded_rectangle([sx - pad + 12, sy - pad + 14, sx + nw + pad + 12, sy + nh + pad + 14], radius=12, fill=(10, 14, 22, 145))
    draw.rounded_rectangle([sx - pad, sy - pad, sx + nw + pad, sy + nh + pad], radius=12, fill=(255, 255, 255, 255), outline=(17, 17, 17, 255), width=4)
    img.paste(shot_r, (sx, sy))

    # Animated yellow highlighter sweep over real DOM highlight_box (if provided or saved in sidecar .json)
    hbox = highlight_box
    if hbox is None:
        sidecar = Path(screenshot_path).with_suffix(".json")
        if sidecar.is_file():
            try:
                hbox = json.loads(sidecar.read_text(encoding="utf-8")).get("highlight_box")
            except Exception:
                hbox = None
    if hbox and len(hbox) == 4:
        u = max(0.0, min(1.0, (progress - 0.12) / 0.52))
        hx0 = sx + float(hbox[0]) * nw - 4
        hy0 = sy + float(hbox[1]) * nh - 2
        hx1 = hx0 + (float(hbox[2]) - float(hbox[0])) * nw * u + 8
        hy1 = sy + float(hbox[3]) * nh + 2
        if hx1 > hx0 and hy1 > hy0:
            draw.rectangle([hx0, hy0, hx1, hy1], fill=hl_col)

    # Compact source pill tucked cleanly on top-left corner of the real screenshot
    if source:
        sfont = _load_font(max(16, int(H * 0.022)), bold=True)
        lbl = source.upper() + (f" · {date_str.upper()}" if date_str else "")
        bb = draw.textbbox((0, 0), lbl, font=sfont)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        px, py = sx + 10, max(10, sy - th - 22)
        draw.rounded_rectangle([px, py, px + tw + 24, py + th + 12], radius=6, fill=(*accent, 255), outline=(17, 17, 17, 255), width=2)
        draw.text((px + 12, py + 5), lbl, font=sfont, fill=(255, 255, 255, 255))

    return np.asarray(img, dtype=np.uint8)


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Real Playwright Article Screenshot Capture & Renderer")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_cap = sub.add_parser("capture-url", help="Capture a real webpage screenshot via Playwright Chromium")
    p_cap.add_argument("url", help="Verified article or official gov/UN URL")
    p_cap.add_argument("--highlight", default="", help="Exact phrase to locate and record highlight_box in DOM")
    p_cap.add_argument("--out", required=True, help="Output PNG path")
    p_cap.add_argument("--viewport", default="1280x800", help="Browser viewport WxH (default 1280x800)")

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
        vw, vh = (int(x) for x in args.viewport.lower().split("x"))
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
