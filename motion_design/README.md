# Channel 2 Motion Design (`motion_design/`)

Runtime assets for `engine/render_continuous.py` (HyperFrames/GSAP/SVG inserts).

## Active Runtime Assets
- `tokens.css` — Shared CSS design tokens.
- `assets/grain_tile.png` — Pre-baked film grain overlay (never live SVG `<feTurbulence>`).
- `assets/gsap-3.14.2.min.js` — Offline GSAP 3.14.2 runtime.
- `skills/hyperframes/assets/frame-presets/code-editorial/fonts/` — Offline `.woff2` fonts (`Inter`, `EB Garamond`, `JetBrains Mono`).
- `presets/themes/` — Unique CSS theme tokens (`bold.css`, `editorial.css`, `neutral.css`, `CONTRACT.md`); 24 byte-identical duplicate preset files were removed.

## Hard Channel 2 Rules
1. **India Map Sovereignty:** Never use non-India-POV world maps — always use `data/world_countries_ind_10m.geojson` via `engine/india_map.py`.
2. **Zero Lower-Third Credits / Leader Clips:** Never use `lt-*` credit bars or official leader clips.
3. **Single Source of Truth:** All motion, tone, and visual rules defer exclusively to root `GEMINI.md`, `visual_style.md`, and `voice_style.md` (upstream third-party `SKILL.md` files have been removed so they cannot override Channel 2 rules).
