#!/usr/bin/env python3
"""
flow_scraper.py - Local Playwright Google Flow Project ZIP / Media Downloader for Channel 2.

Reuses a persistent Chromium profile (`tools/chrome_profile/`) so the browser subagent never
wastes quota opening tiles and clicking Download media one-by-one.

CLI:
  1. One-time desktop login:
     python tools/flow_scraper.py --login
  2. Hands-off download of a rendered Google Flow project:
     python tools/flow_scraper.py --url "https://flow.google.com/project/<project-id>" --out projects/<slug>/downloads
"""
from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROFILE = ROOT / "tools" / "chrome_profile"


def _login_flow(profile_dir: Path) -> int:
    from playwright.sync_api import sync_playwright

    profile_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            str(profile_dir),
            headless=False,
            accept_downloads=True,
            viewport={"width": 1440, "height": 900},
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto("https://flow.google.com/", wait_until="domcontentloaded", timeout=60000)
        print("Sign in to Google Flow inside the opened browser window.")
        print("Once your workspace loads cleanly, press ENTER here to save the session...")
        try:
            input()
        except EOFError:
            time.sleep(30)
        ctx.close()
    print(f"Saved Google Flow session profile -> {profile_dir}")
    return 0


def _try_download_project_zip(page, out_dir: Path, timeout_ms: int) -> Path | None:
    """Attempt Flow's project-level More/Export/Download ZIP menu first."""
    menu_patterns = [
        r"download project",
        r"export project",
        r"download all",
        r"download zip",
        r"download media",
        r"more options",
    ]
    for pat in menu_patterns:
        btn = page.get_by_role("button", name=re.compile(pat, re.I)).first
        try:
            if btn.is_visible(timeout=1500):
                try:
                    with page.expect_download(timeout=timeout_ms // 2) as dl_info:
                        btn.click()
                    dl = dl_info.value
                    dest = out_dir / dl.suggested_filename
                    dl.save_as(str(dest))
                    return dest
                except Exception:
                    # Clicking may have opened a dropdown menu — check for a Download ZIP / All item
                    sub = page.get_by_role("menuitem", name=re.compile(r"download|zip|all|original", re.I)).first
                    if sub.is_visible(timeout=2000):
                        with page.expect_download(timeout=timeout_ms) as dl_info:
                            sub.click()
                        dl = dl_info.value
                        dest = out_dir / dl.suggested_filename
                        dl.save_as(str(dest))
                        return dest
                    page.keyboard.press("Escape")
        except Exception:
            continue
    return None


def _download_individual_tiles(page, out_dir: Path, timeout_ms: int) -> list[Path]:
    """Fallback: grab every visible rendered image tile URL/file directly from the authenticated context."""
    saved: list[Path] = []
    # Collect large rendered images inside the Flow project grid
    img_urls: list[str] = page.evaluate(
        """() => {
            const seen = new Set();
            const out = [];
            for (const img of document.querySelectorAll('img')) {
                const src = img.currentSrc || img.src || '';
                if (!src || src.startsWith('data:image/svg') || seen.has(src)) continue;
                const r = img.getBoundingClientRect();
                if ((img.naturalWidth >= 400 || r.width >= 160) && (img.naturalHeight >= 300 || r.height >= 120)) {
                    seen.add(src);
                    out.push(src);
                }
            }
            return out;
        }"""
    )
    for idx, url in enumerate(img_urls, 1):
        try:
            resp = page.context.request.get(url, timeout=timeout_ms)
            if resp.ok:
                ctype = (resp.headers.get("content-type") or "").lower()
                ext = ".png" if "png" in ctype else (".webp" if "webp" in ctype else ".jpg")
                dest = out_dir / f"flow_tile_{idx:03d}{ext}"
                dest.write_bytes(resp.body())
                saved.append(dest)
        except Exception:
            continue
    return saved


def download_flow_project(url: str, out_dir: Path, profile_dir: Path, headless: bool = True, timeout_ms: int = 45000) -> int:
    from playwright.sync_api import sync_playwright

    if not profile_dir.is_dir():
        print(
            f"ERROR: Saved Flow session profile not found at {profile_dir}.\n"
            f"Run once from your desktop terminal: python tools/flow_scraper.py --login",
            file=sys.stderr,
        )
        return 2

    out_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        ctx = p.chromium.launch_persistent_context(
            str(profile_dir),
            headless=headless,
            accept_downloads=True,
            viewport={"width": 1440, "height": 900},
        )
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.goto(url, wait_until="domcontentloaded", timeout=timeout_ms)
        page.wait_for_timeout(3500)

        cur_url = page.url.lower()
        if "accounts.google.com" in cur_url or "signin" in cur_url:
            ctx.close()
            print(
                "ERROR: Flow session is signed out. Re-run: python tools/flow_scraper.py --login",
                file=sys.stderr,
            )
            return 3

        zip_path = _try_download_project_zip(page, out_dir, timeout_ms)
        if zip_path is not None:
            ctx.close()
            print(f"Downloaded Flow archive -> {zip_path} ({zip_path.stat().st_size} bytes)")
            return 0

        files = _download_individual_tiles(page, out_dir, timeout_ms)
        ctx.close()
        if not files:
            print("ERROR: No Flow ZIP or high-res tiles found to download.", file=sys.stderr)
            return 4
        print(f"Downloaded {len(files)} Flow image tile(s) -> {out_dir}")
        for fp in files:
            print(f" - {fp.name} ({fp.stat().st_size} bytes)")
        return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Local Playwright Google Flow ZIP / Asset Scraper")
    ap.add_argument("--login", action="store_true", help="Open headed browser to save Google Flow session profile")
    ap.add_argument("--url", default="", help="Google Flow project URL (https://flow.google.com/project/<id>)")
    ap.add_argument("--out", default="downloads", help="Output directory for downloaded ZIP or assets")
    ap.add_argument("--profile", default=str(DEFAULT_PROFILE), help="Persistent Chromium profile directory")
    ap.add_argument("--headed", action="store_true", help="Show Chromium window while downloading")
    ap.add_argument("--timeout-ms", type=int, default=45000, help="Navigation/download timeout in ms")
    args = ap.parse_args()

    profile_dir = Path(args.profile)
    if args.login:
        return _login_flow(profile_dir)
    if not args.url:
        ap.error("--url is required unless --login is passed.")
    return download_flow_project(args.url, Path(args.out), profile_dir, headless=not args.headed, timeout_ms=args.timeout_ms)


if __name__ == "__main__":
    raise SystemExit(main())
