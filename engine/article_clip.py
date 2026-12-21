#!/usr/bin/env python3
"""
article_clip.py - Highlighted editorial article receipt cards for Channel 2.

Renders crisp paper-style news cards with animated yellow highlighter sweeps.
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
    """Render an RGB HxWx3 editorial news-card frame with animated highlight sweep."""
    bg_col = (24, 34, 48) if style == "style1" else (14, 16, 22)
    accent = (59, 130, 246) if style == "style1" else (239, 68, 68)
    hl_col = (255, 224, 82, 165) if style == "style1" else (255, 196, 61, 185)

    img = Image.new("RGB", (W, H), bg_col)
    draw = ImageDraw.Draw(img, "RGBA")

    mx, my = int(W * 0.08), int(H * 0.11)
    card_box = [mx, my, W - mx, H - my]
    draw.rounded_rectangle([card_box[0] + 10, card_box[1] + 14, card_box[2] + 10, card_box[3] + 14], radius=16, fill=(0, 0, 0, 110))
    draw.rounded_rectangle(card_box, radius=16, fill=(248, 247, 242, 255), outline=(210, 214, 220, 255), width=3)
    draw.rectangle([card_box[0], card_box[1], card_box[2], card_box[1] + 12], fill=(*accent, 255))

    pad_x = card_box[0] + int(W * 0.04)
    cur_y = card_box[1] + int(H * 0.045)
    max_w = (card_box[2] - card_box[0]) - int(W * 0.08)

    # Source pill + date inside the card
    src_font = _load_font(max(20, int(H * 0.025)), bold=True)
    src_label = source.upper()
    sbb = draw.textbbox((0, 0), src_label, font=src_font)
    sw, sh = sbb[2] - sbb[0], sbb[3] - sbb[1]
    draw.rounded_rectangle([pad_x, cur_y, pad_x + sw + 28, cur_y + sh + 16], radius=6, fill=(*accent, 255))
    draw.text((pad_x + 14, cur_y + 6), src_label, font=src_font, fill=(255, 255, 255, 255))
    if date_str:
        dfont = _load_font(max(18, int(H * 0.022)), bold=False)
        draw.text((pad_x + sw + 46, cur_y + 8), date_str, font=dfont, fill=(90, 96, 108, 255))
    cur_y += sh + int(H * 0.045)

    # Headline
    hfont = _load_font(max(28, int(H * 0.042)), bold=True)
    h_chars = max(20, int(max_w / (H * 0.022)))
    for line in textwrap.wrap(headline, width=h_chars)[:3]:
        draw.text((pad_x, cur_y), line, font=hfont, fill=(18, 22, 30, 255))
        cur_y += int(H * 0.056)

    cur_y += int(H * 0.012)
    draw.line([(pad_x, cur_y), (card_box[2] - int(W * 0.04), cur_y)], fill=(200, 206, 214, 255), width=2)
    cur_y += int(H * 0.03)

    if screenshot_path and Path(screenshot_path).is_file():
        shot = Image.open(screenshot_path).convert("RGB")
        avail_h = (card_box[3] - cur_y) - int(H * 0.05)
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
        bfont = _load_font(max(22, int(H * 0.030)), bold=False)
        b_chars = max(28, int(max_w / (H * 0.0155)))
        hl_low = highlight_phrase.strip().lower()
        u = max(0.0, min(1.0, (progress - 0.12) / 0.58))
        for line in textwrap.wrap(body, width=b_chars)[:7]:
            if hl_low and any(tok in line.lower() for tok in re.split(r"\s+", hl_low) if len(tok) >= 4):
                m_idx = line.lower().find(hl_low)
                if m_idx >= 0:
                    pre = line[:m_idx]
                    mid = line[m_idx:m_idx + len(hl_low)]
                    x_pre = draw.textlength(pre, font=bfont)
                    x_mid = draw.textlength(mid, font=bfont)
                    draw.rectangle([pad_x + x_pre - 4, cur_y - 2, pad_x + x_pre + x_mid * u + 4, cur_y + int(H * 0.042)], fill=hl_col)
                else:
                    lw = draw.textlength(line, font=bfont)
                    draw.rectangle([pad_x - 4, cur_y - 2, pad_x + lw * u + 4, cur_y + int(H * 0.042)], fill=hl_col)
            draw.text((pad_x, cur_y), line, font=bfont, fill=(36, 42, 52, 255))
            cur_y += int(H * 0.052)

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
    p_art.add_argument("--style", default="style1", choices=["style1", "style3"])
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
