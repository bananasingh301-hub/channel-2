#!/usr/bin/env python3
"""
article_clip.py - Compact, high-craft editorial article receipt cards for Channel 2.

Renders crisp paper-style news clippings tightly fitted to their content (zero wasted empty
whitespace) with animated yellow highlighter sweeps and bold ink framing.
NOTE: Official leader video/audio clips, lower-third source credit bars, and
deepfake AI leader speech are intentionally disabled per Channel 2 policy.

CLI:
  python engine/article_clip.py article-card --source "Reuters" --date "Dec 20, 2026" \
      --headline "..." --body "..." --highlight "key phrase" --out card.png
"""
from __future__ import annotations

import argparse
import re
import textwrap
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
            Path("C:/Windows/Fonts/georgia.ttf"),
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


def render_article_card(
    W: int,
    H: int,
    source: str,
    headline: str,
    body: str,
    date_str: str = "",
    highlight_phrase: str = "",
    progress: float = 1.0,
    style: str = "style1",
    screenshot_path: str | None = None,
    highlight_box: list[float] | None = None,
) -> np.ndarray:
    """Render an RGB HxWx3 compact editorial news-clipping frame with animated highlight sweep."""
    bg_col = (22, 32, 46) if style != "style3" else (14, 16, 22)
    accent = (37, 99, 235) if style != "style3" else (220, 38, 38)
    hl_col = (255, 230, 25, 190) if style != "style3" else (255, 196, 61, 200)

    img = Image.new("RGB", (W, H), bg_col)
    draw = ImageDraw.Draw(img, "RGBA")

    # Subtle editorial desk grid backdrop
    step = max(48, W // 20)
    grid_col = (255, 255, 255, 12) if style != "style3" else (239, 68, 68, 16)
    for gx in range(0, W, step):
        draw.line([(gx, 0), (gx, H)], fill=grid_col, width=1)
    for gy in range(0, H, step):
        draw.line([(0, gy), (W, gy)], fill=grid_col, width=1)

    mx = int(W * 0.11)
    card_w = W - 2 * mx
    pad_in_x = int(W * 0.045)
    max_w = card_w - 2 * pad_in_x

    src_font = _load_font(max(20, int(H * 0.026)), bold=True)
    dfont = _load_font(max(18, int(H * 0.022)), bold=False)
    hfont = _load_font(max(30, int(H * 0.046)), bold=True)
    bfont = _load_font(max(24, int(H * 0.034)), bold=False)
    ffont = _load_font(max(15, int(H * 0.019)), bold=True)

    src_label = source.upper()
    sbb = draw.textbbox((0, 0), src_label, font=src_font)
    sw, sh = sbb[2] - sbb[0], sbb[3] - sbb[1]

    h_chars = max(18, int(max_w / (H * 0.0245)))
    h_lines = textwrap.wrap(headline, width=h_chars)[:3]
    h_line_h = int(H * 0.060)

    b_chars = max(24, int(max_w / (H * 0.0175)))
    b_lines = textwrap.wrap(body, width=b_chars)[:7]
    b_line_h = int(H * 0.056)

    has_shot = bool(screenshot_path and Path(screenshot_path).is_file())
    content_h = (
        14                                      # top accent bar
        + int(H * 0.040)                        # top padding
        + sh + 16                               # source pill
        + int(H * 0.036)                        # gap
        + len(h_lines) * h_line_h               # headline lines
        + int(H * 0.024)                        # divider gap
        + (int(H * 0.34) if has_shot else max(b_line_h, len(b_lines) * b_line_h))
        + int(H * 0.040)                        # bottom gap
        + int(H * 0.042)                        # footer attribution bar
    )
    # Keep card cleanly above the bottom subtitle safe zone
    max_card_h = int(H * 0.72)
    card_h = max(int(H * 0.38), min(max_card_h, content_h))
    center_y = int(H * 0.44)
    y0 = max(int(H * 0.06), center_y - card_h // 2)
    y1 = min(int(H * 0.80), y0 + card_h)
    card_box = [mx, y0, W - mx, y1]

    # Crisp offset ink shadow + warm paper clipping with bold ink border
    draw.rounded_rectangle([card_box[0] + 12, card_box[1] + 16, card_box[2] + 12, card_box[3] + 16], radius=14, fill=(6, 8, 12, 165))
    draw.rounded_rectangle(card_box, radius=14, fill=(253, 250, 231, 255), outline=(17, 17, 17, 255), width=4)
    draw.rectangle([card_box[0] + 2, card_box[1] + 2, card_box[2] - 2, card_box[1] + 14], fill=(*accent, 255))

    pad_x = card_box[0] + pad_in_x
    cur_y = card_box[1] + 14 + int(H * 0.034)

    # Source pill + date inside the card
    draw.rounded_rectangle([pad_x, cur_y, pad_x + sw + 28, cur_y + sh + 14], radius=6, fill=(*accent, 255))
    draw.text((pad_x + 14, cur_y + 5), src_label, font=src_font, fill=(255, 255, 255, 255))
    if date_str:
        draw.text((pad_x + sw + 44, cur_y + 7), date_str, font=dfont, fill=(75, 82, 94, 255))
    cur_y += sh + int(H * 0.040)

    # Headline
    for line in h_lines:
        draw.text((pad_x, cur_y), line, font=hfont, fill=(17, 17, 17, 255))
        cur_y += h_line_h

    cur_y += int(H * 0.008)
    draw.line([(pad_x, cur_y), (card_box[2] - pad_in_x, cur_y)], fill=(195, 190, 172, 255), width=2)
    cur_y += int(H * 0.026)

    footer_y = card_box[3] - int(H * 0.044)
    if has_shot:
        shot = Image.open(screenshot_path).convert("RGB")
        avail_h = max(40, (footer_y - cur_y) - int(H * 0.02))
        scale = min(max_w / shot.width, avail_h / shot.height)
        nw, nh = max(1, int(shot.width * scale)), max(1, int(shot.height * scale))
        shot = shot.resize((nw, nh), Image.Resampling.LANCZOS)
        sx = pad_x + (max_w - nw) // 2
        img.paste(shot, (sx, cur_y))
        if highlight_box and len(highlight_box) == 4:
            u = max(0.0, min(1.0, (progress - 0.15) / 0.55))
            hx0 = sx + highlight_box[0] * nw
            hy0 = cur_y + highlight_box[1] * nh
            hx1 = hx0 + (highlight_box[2] - highlight_box[0]) * nw * u
            hy1 = cur_y + highlight_box[3] * nh
            draw.rectangle([hx0, hy0, hx1, hy1], fill=hl_col)
    else:
        # Subtle editorial left quote bar beside body lines
        if b_lines:
            bar_bot = min(footer_y - 10, cur_y + len(b_lines) * b_line_h - 6)
            draw.rectangle([pad_x, cur_y + 2, pad_x + 5, bar_bot], fill=(*accent, 220))
        bx = pad_x + 18
        hl_low = highlight_phrase.strip().lower()
        u = max(0.0, min(1.0, (progress - 0.12) / 0.55))
        for line in b_lines:
            if cur_y + b_line_h > footer_y - 4:
                break
            if hl_low and any(tok in line.lower() for tok in re.split(r"\s+", hl_low) if len(tok) >= 4):
                m_idx = line.lower().find(hl_low)
                if m_idx >= 0:
                    pre = line[:m_idx]
                    mid = line[m_idx:m_idx + len(hl_low)]
                    x_pre = draw.textlength(pre, font=bfont)
                    x_mid = draw.textlength(mid, font=bfont)
                    draw.rectangle([bx + x_pre - 4, cur_y - 2, bx + x_pre + x_mid * u + 4, cur_y + int(H * 0.044)], fill=hl_col)
                else:
                    lw = draw.textlength(line, font=bfont)
                    draw.rectangle([bx - 4, cur_y - 2, bx + lw * u + 4, cur_y + int(H * 0.044)], fill=hl_col)
            draw.text((bx, cur_y), line, font=bfont, fill=(28, 32, 40, 255))
            cur_y += b_line_h

    # Clean bottom source footer bar inside clipping
    draw.line([(pad_x, footer_y - 6), (card_box[2] - pad_in_x, footer_y - 6)], fill=(215, 210, 194, 255), width=1)
    footer_txt = f"VERIFIED SOURCE: {src_label}" + (f"  •  {date_str.upper()}" if date_str else "")
    draw.text((pad_x, footer_y + 2), footer_txt, font=ffont, fill=(100, 106, 118, 255))

    return np.asarray(img, dtype=np.uint8)


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Highlighted Article Card Helper")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_art = sub.add_parser("article-card", help="Render highlighted article card PNG")
    p_art.add_argument("--source", required=True)
    p_art.add_argument("--headline", required=True)
    p_art.add_argument("--body", default="")
    p_art.add_argument("--date", default="")
    p_art.add_argument("--highlight", default="")
    p_art.add_argument("--style", default="style1", choices=["ink", "style1", "style3"])
    p_art.add_argument("--size", default="1920x1080")
    p_art.add_argument("--out", required=True)

    args = ap.parse_args()
    W, H = (int(x) for x in args.size.lower().split("x"))
    if args.cmd == "article-card":
        arr = render_article_card(W, H, args.source, args.headline, args.body, args.date, args.highlight, style=args.style)
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(arr).save(args.out)
        print(f"Wrote article card -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
