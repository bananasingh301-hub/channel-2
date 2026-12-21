#!/usr/bin/env python3
"""
cast_manager.py - Per-Video Dynamic Dual-Style Cast Manager for Channel 2.

There is NO fixed global cast library. Each video defines and stores its own
character cutouts inside projects/<slug>/cast/<leader>/<style>/<pose>.png
(and projects/<slug>/cast/cast_manifest.json) according to who that video needs.

CLI:
  python engine/cast_manager.py --project projects/<slug> register --leader <id> --name "Name" --outfit "..." --appearance "..."
  python engine/cast_manager.py --project projects/<slug> list
  python engine/cast_manager.py --project projects/<slug> missing --leaders <id>
  python engine/cast_manager.py --project projects/<slug> prompts --leader <id> --style style1 --poses neutral pointing
  python engine/cast_manager.py --project projects/<slug> import-cutout raw.png --leader <id> --style style1 --pose neutral --bg white
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CAST_DIR = ROOT / "cast"
DEFAULT_POSES = ("neutral", "stern", "pointing", "shocked", "smug")

sys.path.insert(0, str(ROOT / "engine"))
import chroma  # noqa: E402

STYLE_PREFIXES = {
    "style1": (
        "Modern clean 2D TV anime cel-shaded style, crisp uniform dark ink outlines, "
        "vibrant flat-plus-one-shadow coloring, expressive clear eyes, clean professional proportions"
    ),
    "style3": (
        "Sharp serious seinen anime editorial illustration style, angular confident linework, "
        "high-contrast cel shading, dramatic subtle rim light, sleek realistic-leaning proportions"
    ),
}


def resolve_cast_dir(cast_dir: Path | str | None = None, project_dir: Path | str | None = None) -> Path:
    if cast_dir:
        return Path(cast_dir)
    if project_dir:
        return Path(project_dir) / "cast"
    return DEFAULT_CAST_DIR


def load_manifest(cast_dir: Path | str | None = None) -> dict:
    cdir = resolve_cast_dir(cast_dir)
    mpath = cdir / "cast_manifest.json"
    if not mpath.is_file():
        return {"leaders": {}}
    return json.loads(mpath.read_text(encoding="utf-8"))


def save_manifest(data: dict, cast_dir: Path | str | None = None) -> Path:
    cdir = resolve_cast_dir(cast_dir)
    mpath = cdir / "cast_manifest.json"
    mpath.parent.mkdir(parents=True, exist_ok=True)
    mpath.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return mpath


def register_leader(
    leader_id: str,
    display_name: str,
    outfit_lock: str,
    appearance_lock: str,
    cast_dir: Path | str | None = None,
) -> Path:
    cdir = resolve_cast_dir(cast_dir)
    manifest = load_manifest(cdir)
    manifest.setdefault("leaders", {})[leader_id.lower()] = {
        "display_name": display_name,
        "outfit_lock": outfit_lock,
        "appearance_lock": appearance_lock,
    }
    return save_manifest(manifest, cdir)


def resolve_pose_path(leader: str, style: str, pose: str, cast_dir: Path | str | None = None) -> Path | None:
    cdir = resolve_cast_dir(cast_dir)
    p = cdir / leader.lower() / style.lower() / f"{pose.lower()}.png"
    if p.is_file():
        return p
    # Fallback to neutral in the SAME style only (never cross Style 1 <-> Style 3 silently!)
    fb = cdir / leader.lower() / style.lower() / "neutral.png"
    return fb if fb.is_file() else None


def build_flow_prompt(leader_id: str, leader_cfg: dict, style: str, pose: str, bg: str = "white") -> str:
    style_desc = STYLE_PREFIXES.get(style, STYLE_PREFIXES["style1"])
    bg_desc = (
        "solid flat pure white (#FFFFFF) background edge to edge, zero scenery, zero shadows, zero text"
        if bg == "white"
        else "solid flat uniform neon magenta (#FF00FF) background edge to edge, zero gradients, zero floor shadows, zero text"
    )
    return (
        f"Full-body head-to-toe character cutout of {leader_cfg['display_name']}, "
        f"wearing {leader_cfg['outfit_lock']}. Appearance lock: {leader_cfg['appearance_lock']}. "
        f"Pose and expression: {pose.replace('_', ' ')} pose. "
        f"{style_desc}. Centered with generous margin all around (zero cropping of head, hands, or feet), "
        f"{bg_desc}."
    )


def import_cutout(src: Path, leader: str, style: str, pose: str, bg: str = "white", cast_dir: Path | str | None = None) -> Path:
    cdir = resolve_cast_dir(cast_dir)
    im = Image.open(src).convert("RGB")
    rgb = np.asarray(im, dtype=np.uint8)
    if bg == "magenta":
        rgba = chroma.key_magenta(rgb, crop=True, pad=4)
    elif bg == "white":
        rgba = chroma.key_paper(rgb, lo=22.0, hi=55.0, crop=True, pad=4, clean_floor_shadow=True)
    else:
        rgba = np.dstack([rgb, np.full(rgb.shape[:2], 255, dtype=np.uint8)])

    out_path = cdir / leader.lower() / style.lower() / f"{pose.lower()}.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, mode="RGBA").save(out_path)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Per-Video Dynamic Cast Manager")
    ap.add_argument("--project", default=None, help="Project folder (stores cast under <project>/cast/)")
    ap.add_argument("--cast-dir", default=None, help="Explicit cast directory override")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_reg = sub.add_parser("register", help="Register a character for this video's cast")
    p_reg.add_argument("--leader", required=True)
    p_reg.add_argument("--name", required=True)
    p_reg.add_argument("--outfit", required=True)
    p_reg.add_argument("--appearance", required=True)

    sub.add_parser("list", help="List characters and cutouts in this cast directory")

    p_miss = sub.add_parser("missing", help="Show missing poses for requested characters")
    p_miss.add_argument("--leaders", nargs="*", default=None)
    p_miss.add_argument("--styles", nargs="*", default=["style1", "style3"])
    p_miss.add_argument("--poses", nargs="*", default=list(DEFAULT_POSES))

    p_pr = sub.add_parser("prompts", help="Generate locked Flow prompts for a character")
    p_pr.add_argument("--leader", required=True)
    p_pr.add_argument("--style", default="style1", choices=["style1", "style3"])
    p_pr.add_argument("--poses", nargs="*", default=list(DEFAULT_POSES))
    p_pr.add_argument("--bg", default="white", choices=["white", "magenta"])

    p_imp = sub.add_parser("import-cutout", help="Key and import a Flow PNG into this video's cast")
    p_imp.add_argument("src")
    p_imp.add_argument("--leader", required=True)
    p_imp.add_argument("--style", required=True, choices=["style1", "style3"])
    p_imp.add_argument("--pose", required=True)
    p_imp.add_argument("--bg", default="white", choices=["white", "magenta", "none"])

    args = ap.parse_args()
    cdir = resolve_cast_dir(args.cast_dir, args.project)
    manifest = load_manifest(cdir)
    leaders = manifest.get("leaders", {})

    if args.cmd == "register":
        mpath = register_leader(args.leader, args.name, args.outfit, args.appearance, cast_dir=cdir)
        print(f"Registered '{args.leader.lower()}' in {mpath}")
    elif args.cmd == "list":
        if not leaders:
            print(f"(no characters registered yet in {cdir})")
            return 0
        for lid, cfg in leaders.items():
            s1 = sorted(p.stem for p in (cdir / lid / "style1").glob("*.png")) if (cdir / lid / "style1").is_dir() else []
            s3 = sorted(p.stem for p in (cdir / lid / "style3").glob("*.png")) if (cdir / lid / "style3").is_dir() else []
            print(f"{lid:12s} ({cfg.get('display_name', '')}) | style1: {s1} | style3: {s3}")
    elif args.cmd == "missing":
        targets = args.leaders or list(leaders.keys())
        missing = []
        for lid in targets:
            for st in args.styles:
                for pose in args.poses:
                    if not (cdir / lid / st / f"{pose}.png").is_file():
                        missing.append({"leader": lid, "style": st, "pose": pose})
        print(json.dumps(missing, indent=2))
    elif args.cmd == "prompts":
        cfg = leaders.get(args.leader.lower())
        if not cfg:
            print(f"Character '{args.leader}' not found in {cdir / 'cast_manifest.json'}", file=sys.stderr)
            return 1
        out = [
            {"leader": args.leader, "style": args.style, "pose": pose, "prompt": build_flow_prompt(args.leader, cfg, args.style, pose, args.bg)}
            for pose in args.poses
        ]
        print(json.dumps(out, indent=2))
    elif args.cmd == "import-cutout":
        out = import_cutout(Path(args.src), args.leader, args.style, args.pose, args.bg, cast_dir=cdir)
        print(f"Imported keyed cutout -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
