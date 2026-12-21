# Channel 2 Motion Design (`motion_design/`)

All **HyperFrames** skills, presets, tokens, and assets live cleanly inside this folder — zero clutter in the main workspace root.

## Folder Map
- `assets/` — Pre-baked `grain_tile.png` and offline `gsap-3.14.2.min.js`.
- `skills/` — Curated motion skills for Channel 2 (`hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `style-sampling`, `vox-explainer`, `p5-paint-animation`).
- `presets/` — 8 `FRAME.md` design presets (`blue-professional`, `cartesian`, `cobalt-grid`, `biennale-yellow`, `broadside`, `bold-poster`, `editorial-forest`, `blockframe`) + `themes/`.
- `tokens.css` — Shared CSS design tokens.

## Hard Channel 2 Rules Before Using Any Block
1. **India Map Sovereignty:** Default `world-map` blocks use a non-India-POV world map. **NEVER** render them as-is — always swap GeoJSON to `data/world_countries_ind_10m.geojson` (via `engine/india_map.py`) so Aksai Chin, Shaksgam Valley, PoK, and Siachen stay strictly inside `IND`.
2. **Zero Lower-Third Credits / Leader Clips:** Ignore `lt-*` source credit bar blocks (`lt-accent-underline`, `lt-clean-bar`, `lt-stack-bars`). Keep source receipts inside editorial article cards.
3. **Colored 2D Ink Brand Skin:** Keep mounted HyperFrames components aligned with Channel 2's Colored 2D Ink palette (`#fdfae7` warm paper, `#111111` ink, `#ffe619` highlighter, `#f59e0b` India accent) via `tokens.css` and `window.__hyperframes.getVariables()`.
4. **PowerShell 5.1:** Use `npx.cmd` / `npm.cmd` (not `npx`/`npm`).
