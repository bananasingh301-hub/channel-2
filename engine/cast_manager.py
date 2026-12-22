#!/usr/bin/env python3
"""
cast_manager.py - Permanent Recurring Narrator + Per-Video Dynamic Cast Manager for Channel 2.

Architecture:
  - Permanent Recurring Narrator: stored globally in `cast/narrator/` (same host in EVERY video),
    including strictly body-locked lip-sync (`<pose>_talk`) and drawn-blink (`<pose>_blink`) variants.
  - Per-Video Dynamic Cast: episode-specific leaders, diplomats, analysts, and archetypes live
    inside `projects/<slug>/cast/<leader>/<style>/<pose>.png` (NO bloated global cast list).
  - Pixel-Locked Acting Variants (`lock_acting_variant`): when importing any `_talk` or `_blink`
    cutout with `--base-pose <base.png>`, auto-detects the head column and neck pinch below the
    widest head row so 100% of body, arms, raised hands, and side props stay pixel-frozen during
    lip-sync or blinking (even on scarfed characters or raised-arm poses).

CLI:
  python engine/cast_manager.py --project projects/<slug> register --leader <id> --name "Name" --outfit "..." --appearance "..."
  python engine/cast_manager.py --project projects/<slug> list
  python engine/cast_manager.py --project projects/<slug> missing --leaders narrator <id>
  python engine/cast_manager.py prompts --leader narrator --style ink
  python engine/cast_manager.py import-cutout raw_talk.png --leader narrator --style ink --pose explaining_talk --base-pose cast/narrator/ink/explaining.png --bg white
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
NARRATOR_CAST_DIR = ROOT / "cast" / "narrator"
DEFAULT_POSES = ("neutral", "explaining", "pointing", "smirk", "skeptical", "shocked")
NARRATOR_BASE_POSES = (
    "neutral",
    "explaining",
    "pointing",
    "pointing_left",
    "smirk",
    "skeptical",
    "shocked",
    "thinking",
    "shrug",
    "facepalm",
    "holding_folder",
    "holding_receipt",
    "magnifying_glass",
    "counting_fingers",
    "warning_stop",
    "serious_stern",
    "leaning_in",
    "arms_wide",
    "side_glance",
    "nodding_agree",
)
NARRATOR_POSE_DESCRIPTIONS = {
    "neutral": "calm relaxed standing pose, slight closed-mouth smile, hands resting comfortably at sides/waist",
    "explaining": "conversational explaining pose, both open palms raised gently near mid-chest, attentive eyebrows, friendly slight smile",
    "pointing": "right arm lifted cleanly pointing upward-right toward a chart or map, confident focused smile, left hand relaxed at waist",
    "pointing_left": "left arm lifted cleanly pointing upward-left toward a chart or map, confident focused smile, right hand relaxed at waist",
    "smirk": "dry witty knowing smirk with one eyebrow subtly arched, arms casually crossed across chest",
    "skeptical": "head slightly tilted, squinting dot eyes with one eyebrow raised high, right hand rubbing chin in dry disbelief",
    "shocked": "eyes wide, eyebrows raised high, startled small open-O mouth, both hands lifted near shoulders in sudden surprise",
    "thinking": "head angled slightly upward thoughtfully, right index finger resting lightly on chin, left arm supporting elbow",
    "shrug": "both palms open facing upward with shoulders slightly raised in a dry matter-of-fact 'well, what did you expect' shrug",
    "facepalm": "dry exasperated sigh pose, right palm resting gently against forehead while eyes peek calmly sideways",
    "holding_folder": "calm archivist pose holding a neat warm cream manila archive folder tucked across left forearm, right hand resting on edge",
    "holding_receipt": "holding up a clean long blank cream paper receipt strip in right hand, slight wry raised eyebrow glancing toward it",
    "magnifying_glass": "peering curiously forward while holding a simple brass magnifying glass near eye level in right hand",
    "counting_fingers": "right hand lifted neatly holding up one index finger to make a sharp point, focused calm expression",
    "warning_stop": "right palm raised forward firmly in a polite 'hold on, wait a second' stop gesture, serious steady eyes",
    "serious_stern": "respectful grave posture for crisis reporting, hands clasped neatly in front, calm neutral expression with zero smile",
    "leaning_in": "leaning slightly forward attentively with hands resting near waist, inquisitive eyebrows as if sharing a hidden catch",
    "arms_wide": "both arms stretched comfortably outward framing a big-picture geopolitical overview, calm assured smile",
    "side_glance": "body facing forward while head stays still and eyes glance sharply sideways with a dry flat unimpressed mouth",
    "nodding_agree": "open welcoming right hand gesturing fair acknowledgement, calm balanced expression for steel-manning opposing views",
}
NARRATOR_ACTING_POSES = tuple(
    p
    for base in NARRATOR_BASE_POSES
    for p in (base, f"{base}_talk", f"{base}_blink")
)

sys.path.insert(0, str(ROOT / "engine"))
import chroma  # noqa: E402

STYLE_PREFIXES = {
    "ink": (
        "Colored 2D ink explainer illustration style, bold crisp uniform black ink outlines, "
        "vibrant rich flat-plus-one-shadow color fills, clean stylized cartoon proportions, "
        "expressive simple dot eyes and clear readable mouth, warm editorial palette"
    ),
    "style1": (
        "Colored 2D ink explainer illustration style, bold crisp uniform black ink outlines, "
        "vibrant rich flat-plus-one-shadow color fills, clean stylized cartoon proportions, "
        "expressive simple dot eyes and clear readable mouth, warm editorial daylight palette"
    ),
    "style3": (
        "High-contrast dramatic colored 2D ink explainer illustration style, bold crisp black ink outlines, "
        "rich saturated flat-plus-deep-shadow coloring with sharp rim highlight, intense serious expression, "
        "clean stylized cartoon proportions matching the exact same 2D ink world"
    ),
}


def resolve_cast_dir(cast_dir: Path | str | None = None, project_dir: Path | str | None = None) -> Path:
    if cast_dir:
        return Path(cast_dir)
    if project_dir:
        return Path(project_dir) / "cast"
    return DEFAULT_CAST_DIR


def load_manifest(cast_dir: Path | str | None = None, include_narrator: bool = True) -> dict:
    merged: dict = {"leaders": {}}
    if include_narrator:
        narr_m = NARRATOR_CAST_DIR / "cast_manifest.json"
        if narr_m.is_file():
            narr_data = json.loads(narr_m.read_text(encoding="utf-8"))
            merged["leaders"].update(narr_data.get("leaders") or {})
    cdir = resolve_cast_dir(cast_dir)
    mpath = cdir / "cast_manifest.json"
    if mpath.is_file():
        proj_data = json.loads(mpath.read_text(encoding="utf-8"))
        merged["leaders"].update(proj_data.get("leaders") or {})
    return merged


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
    lid = leader_id.lower()
    target_dir = NARRATOR_CAST_DIR if (lid == "narrator" and cast_dir is None) else resolve_cast_dir(cast_dir)
    manifest = load_manifest(target_dir, include_narrator=False)
    manifest.setdefault("leaders", {})[lid] = {
        "display_name": display_name,
        "outfit_lock": outfit_lock,
        "appearance_lock": appearance_lock,
    }
    return save_manifest(manifest, target_dir)


def resolve_pose_path(
    leader: str,
    style: str,
    pose: str,
    cast_dir: Path | str | None = None,
    allow_fallback: bool = True,
) -> Path | None:
    lid = leader.lower()
    st = (style or "ink").lower()
    ps = (pose or "neutral").lower()
    style_cands = [st] + ([s for s in ("ink", "style1") if s != st] if st in ("ink", "style1") else [])

    search_roots = []
    if cast_dir is not None:
        search_roots.append(resolve_cast_dir(cast_dir) / lid)
    else:
        search_roots.append(DEFAULT_CAST_DIR / lid)
    if lid == "narrator":
        search_roots.append(NARRATOR_CAST_DIR)
        search_roots.append(NARRATOR_CAST_DIR / "narrator")

    for root in search_roots:
        for sc in style_cands:
            p = root / sc / f"{ps}.png"
            if p.is_file():
                return p
            if allow_fallback:
                fb = root / sc / "neutral.png"
                if fb.is_file():
                    return fb
        flat_p = root / f"{ps}.png"
        if flat_p.is_file():
            return flat_p
        if allow_fallback:
            flat_fb = root / "neutral.png"
            if flat_fb.is_file():
                return flat_fb
    return None


def _detect_head_box(base_rgba: np.ndarray) -> tuple[int, int, int, int]:
    """Detect (y0, cut_y, hx0, hx1) anchored to torso center so raised arms & scarves never break lip-sync."""
    bh, bw = base_rgba.shape[:2]
    alpha = base_rgba[..., 3] > 40
    ys, xs = np.where(alpha)
    if len(ys) < 20:
        return 0, max(1, int(round(bh * 0.34))), 0, bw

    top_y, bot_y = int(ys.min()), int(ys.max())
    full_h = max(1, bot_y - top_y)

    # 1. Anchor horizontal torso center from the lower-mid torso band (42%..68%) so raised arms cannot pull center
    mid0 = top_y + int(round(full_h * 0.42))
    mid1 = min(bot_y + 1, max(mid0 + 2, top_y + int(round(full_h * 0.68))))
    _, mid_xs = np.where(alpha[mid0:mid1, :])
    cx_body = float(np.median(mid_xs)) if len(mid_xs) > 0 else float(np.median(xs))

    # 2. Restrict initial head search to a centered vertical corridor around cx_body
    half_corr = max(12.0, bw * 0.32)
    c_x0 = max(0, int(round(cx_body - half_corr)))
    c_x1 = min(bw, int(round(cx_body + half_corr)))
    corr_ys = np.where(alpha[:, c_x0:c_x1].any(axis=1))[0]
    head_top_y = int(corr_ys.min()) if len(corr_ys) > 0 else top_y
    eff_h = max(1, bot_y - head_top_y)

    # 3. Scan upper head band (0%..26% below head_top_y) for the widest continuous run near cx_body
    scan_y1 = min(bot_y, head_top_y + max(4, int(round(eff_h * 0.26))))
    best_row_y = head_top_y + int(round(eff_h * 0.12))
    best_run = (c_x0, c_x1)
    best_w = 0
    for y in range(head_top_y, scan_y1):
        row = alpha[y, :]
        if not row.any():
            continue
        padded = np.concatenate([[0], row.astype(np.uint8), [0]])
        diffs = np.diff(padded)
        starts = np.where(diffs == 1)[0]
        ends = np.where(diffs == -1)[0]
        for s_x, e_x in zip(starts, ends):
            w_run = int(e_x - s_x)
            run_cx = 0.5 * (s_x + e_x)
            # Ignore detached raised-arm tips far from torso center
            if abs(run_cx - cx_body) > max(16.0, bw * 0.28):
                continue
            if w_run > best_w:
                best_w = w_run
                best_row_y = y
                best_run = (int(s_x), int(e_x))

    hx0, hx1 = best_run
    pad_x = max(3, int(round(max(1, hx1 - hx0) * 0.10)))
    hx0 = max(0, hx0 - pad_x)
    hx1 = min(bw, hx1 + pad_x)

    # 4. Find neck pinch STRICTLY BELOW the widest head row (so scarves never clamp cut_y above the mouth)
    min_cut_y = max(
        best_row_y + max(2, int(round(eff_h * 0.09))),
        head_top_y + int(round(eff_h * 0.21)),
    )
    max_cut_y = min(bot_y, head_top_y + int(round(eff_h * 0.35)))
    if max_cut_y <= min_cut_y:
        cut_y = min(bh - 1, max(1, min_cut_y))
    else:
        row_widths = alpha[min_cut_y:max_cut_y, hx0:hx1].sum(axis=1)
        nonzero = np.where(row_widths > 0)[0]
        if len(nonzero) > 0:
            # Prefer narrowest row below jaw; if scarf widens monotonically, argmin lands cleanly right below chin
            neck_rel = int(nonzero[int(np.argmin(row_widths[nonzero]))])
            cut_y = min_cut_y + neck_rel
        else:
            cut_y = min_cut_y

    cut_y = max(1, min(bh - 1, cut_y))
    y0 = max(0, head_top_y - 4)
    return y0, cut_y, hx0, hx1


def lock_acting_variant(
    base_rgba: np.ndarray,
    variant_rgba: np.ndarray,
    face_cutoff_frac: float | None = None,
) -> np.ndarray:
    """Freeze 100% of body, arms, and hands from base_rgba onto a _talk/_blink variant.

    When `face_cutoff_frac` is None (default), auto-detects the character's head column and
    neck pinch below the widest head row so raised hands/props stay pixel-frozen without
    freezing the mouth on scarfed characters. Pass an explicit float `face_cutoff_frac`
    (e.g. 0.36) for a fixed full-width horizontal cutoff.
    """
    bh, bw = base_rgba.shape[:2]
    if variant_rgba.shape[:2] != (bh, bw):
        var_im = Image.fromarray(variant_rgba, mode="RGBA").resize((bw, bh), Image.Resampling.LANCZOS)
        var = np.asarray(var_im, dtype=np.uint8)
    else:
        var = variant_rgba.copy()

    out = base_rgba.copy()
    if face_cutoff_frac is not None:
        cut_y = max(1, min(bh - 1, int(round(bh * float(face_cutoff_frac)))))
        out[:cut_y, :, :] = var[:cut_y, :, :]
        return out

    y0, cut_y, hx0, hx1 = _detect_head_box(base_rgba)
    out[y0:cut_y, hx0:hx1, :] = var[y0:cut_y, hx0:hx1, :]
    return out


def build_flow_prompt(leader_id: str, leader_cfg: dict, style: str, pose: str, bg: str = "white") -> str:
    style_desc = STYLE_PREFIXES.get(style, STYLE_PREFIXES["ink"])
    bg_desc = (
        "solid flat pure white background edge to edge, zero scenery, zero shadows, zero text"
        if bg == "white"
        else "solid flat uniform neon magenta background edge to edge, zero gradients, zero floor shadows, zero text"
    )
    pose_low = pose.lower()
    if pose_low.endswith("_talk") or pose_low == "talk":
        base_pose = pose_low.removesuffix("_talk").replace("_", " ") or "explaining"
        return (
            f"PIXEL-LOCKED LIP-SYNC EDIT of the reference image ({leader_cfg['display_name']}, {base_pose} pose). "
            f"CHANGE ONLY THE MOUTH to cleanly open mid-speech. "
            f"STRICTLY FREEZE EVERYTHING ELSE: ZERO hand movement, ZERO finger changes, ZERO arm movement, "
            f"ZERO shoulder/torso shift, ZERO head tilt, identical outfit ({leader_cfg['outfit_lock']}), "
            f"identical camera framing and margins. {style_desc}. {bg_desc}."
        )
    if pose_low.endswith("_blink") or pose_low == "blink":
        base_pose = pose_low.removesuffix("_blink").replace("_", " ") or "neutral"
        return (
            f"PIXEL-LOCKED EYE-BLINK EDIT of the reference image ({leader_cfg['display_name']}, {base_pose} pose). "
            f"CHANGE ONLY THE EYES to gently closed in a natural blink. "
            f"STRICTLY FREEZE EVERYTHING ELSE: ZERO hand movement, ZERO arm movement, ZERO torso/shoulder shift, "
            f"ZERO head tilt, identical mouth and outfit ({leader_cfg['outfit_lock']}), "
            f"identical camera framing and margins. {style_desc}. {bg_desc}."
        )

    pose_desc = NARRATOR_POSE_DESCRIPTIONS.get(pose_low, f"{pose.replace('_', ' ')} pose")
    return (
        f"Full-body head-to-toe character cutout of {leader_cfg['display_name']}, "
        f"wearing {leader_cfg['outfit_lock']}. Appearance lock: {leader_cfg['appearance_lock']}. "
        f"Pose and expression: {pose_desc}. Keep hands cleanly below chin/face level unless the pose explicitly requires it. "
        f"{style_desc}. Centered with generous margin all around (zero cropping of head, hands, or feet), "
        f"{bg_desc}."
    )


def import_cutout(
    src: Path,
    leader: str,
    style: str,
    pose: str,
    bg: str = "white",
    cast_dir: Path | str | None = None,
    base_pose_path: Path | None = None,
    face_cutoff_frac: float | None = None,
) -> Path:
    lid = leader.lower()
    st = (style or "ink").lower()
    ps = (pose or "neutral").lower()
    im = Image.open(src).convert("RGB")
    rgb = np.asarray(im, dtype=np.uint8)
    if bg == "magenta":
        rgba = chroma.key_magenta(rgb, crop=True, pad=4)
    elif bg == "white":
        rgba = chroma.key_paper(rgb, lo=22.0, hi=55.0, crop=True, pad=4, clean_floor_shadow=True)
    else:
        rgba = np.dstack([rgb, np.full(rgb.shape[:2], 255, dtype=np.uint8)])

    if lid == "narrator" and cast_dir is None:
        out_path = NARRATOR_CAST_DIR / st / f"{ps}.png"
    else:
        out_path = resolve_cast_dir(cast_dir) / lid / st / f"{ps}.png"

    # Auto-lock body/hands for _talk and _blink variants against their matching base pose if available
    if ps.endswith(("_talk", "_blink")):
        bp = base_pose_path
        if bp is None:
            stem_base = ps.removesuffix("_talk").removesuffix("_blink")
            cand_bp = out_path.parent / f"{stem_base}.png"
            if cand_bp.is_file():
                bp = cand_bp
        if bp is not None and bp.is_file():
            base_arr = np.asarray(Image.open(bp).convert("RGBA"), dtype=np.uint8)
            rgba = lock_acting_variant(base_arr, rgba, face_cutoff_frac=face_cutoff_frac)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, mode="RGBA").save(out_path)
    return out_path


def main() -> int:
    ap = argparse.ArgumentParser(description="Channel 2 Permanent Narrator + Per-Video Dynamic Cast Manager")
    ap.add_argument("--project", default=None, help="Project folder (stores episode cast under <project>/cast/)")
    ap.add_argument("--cast-dir", default=None, help="Explicit cast directory override")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_reg = sub.add_parser("register", help="Register a character (or update global narrator if --project is omitted)")
    p_reg.add_argument("--leader", required=True)
    p_reg.add_argument("--name", required=True)
    p_reg.add_argument("--outfit", required=True)
    p_reg.add_argument("--appearance", required=True)

    sub.add_parser("list", help="List permanent narrator and episode characters in this cast directory")

    p_miss = sub.add_parser("missing", help="Show missing poses for requested characters")
    p_miss.add_argument("--leaders", nargs="*", default=None)
    p_miss.add_argument("--styles", nargs="*", default=["ink"])
    p_miss.add_argument("--poses", nargs="*", default=None)

    p_pr = sub.add_parser("prompts", help="Generate locked Colored 2D Ink Flow prompts for a character")
    p_pr.add_argument("--leader", required=True)
    p_pr.add_argument("--style", default="ink", choices=["ink", "style1", "style3"])
    p_pr.add_argument("--poses", nargs="*", default=None)
    p_pr.add_argument("--bg", default="white", choices=["white", "magenta"])

    p_imp = sub.add_parser("import-cutout", help="Key and import a Flow PNG into cast/narrator/ or <project>/cast/")
    p_imp.add_argument("src")
    p_imp.add_argument("--leader", required=True)
    p_imp.add_argument("--style", default="ink", choices=["ink", "style1", "style3"])
    p_imp.add_argument("--pose", required=True)
    p_imp.add_argument("--bg", default="white", choices=["white", "magenta", "none"])
    p_imp.add_argument("--base-pose", default=None, help="Optional base pose PNG to pixel-lock body/hands for _talk/_blink variants")
    p_imp.add_argument("--face-cutoff", type=float, default=None, help="Optional fixed vertical cutoff fraction (default: auto-detect head column + neck pinch)")

    args = ap.parse_args()
    cdir = resolve_cast_dir(args.cast_dir, args.project) if (args.cast_dir or args.project) else None
    manifest = load_manifest(cdir)
    leaders = manifest.get("leaders", {})

    if args.cmd == "register":
        mpath = register_leader(args.leader, args.name, args.outfit, args.appearance, cast_dir=cdir)
        print(f"Registered '{args.leader.lower()}' in {mpath}")
    elif args.cmd == "list":
        if not leaders:
            print("(no characters registered yet)")
            return 0
        for lid, cfg in leaders.items():
            base = NARRATOR_CAST_DIR if (lid == "narrator" and cdir is None) else (resolve_cast_dir(cdir) / lid)
            poses_by_style = {}
            for st in ("ink", "style1", "style3"):
                if (base / st).is_dir():
                    poses_by_style[st] = sorted(p.stem for p in (base / st).glob("*.png"))
            print(f"{lid:12s} ({cfg.get('display_name', '')}) | {poses_by_style}")
    elif args.cmd == "missing":
        targets = args.leaders or list(leaders.keys())
        missing = []
        for lid in targets:
            pose_list = args.poses or (list(NARRATOR_ACTING_POSES) if lid.lower() == "narrator" else list(DEFAULT_POSES))
            for st in args.styles:
                for pose in pose_list:
                    if resolve_pose_path(lid, st, pose, cast_dir=cdir, allow_fallback=False) is None:
                        missing.append({"leader": lid, "style": st, "pose": pose})
        print(json.dumps(missing, indent=2))
    elif args.cmd == "prompts":
        cfg = leaders.get(args.leader.lower())
        if not cfg:
            print(f"Character '{args.leader}' not found in cast_manifest.json", file=sys.stderr)
            return 1
        pose_list = args.poses or (list(NARRATOR_ACTING_POSES) if args.leader.lower() == "narrator" else list(DEFAULT_POSES))
        out = [
            {"leader": args.leader, "style": args.style, "pose": pose, "prompt": build_flow_prompt(args.leader, cfg, args.style, pose, args.bg)}
            for pose in pose_list
        ]
        print(json.dumps(out, indent=2))
    elif args.cmd == "import-cutout":
        bp = Path(args.base_pose) if args.base_pose else None
        out = import_cutout(
            Path(args.src),
            args.leader,
            args.style,
            args.pose,
            args.bg,
            cast_dir=cdir,
            base_pose_path=bp,
            face_cutoff_frac=args.face_cutoff,
        )
        print(f"Imported keyed cutout -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
