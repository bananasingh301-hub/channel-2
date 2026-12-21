# Channel 2 Motion Design (`E:\channel 2\motion_design\`)

All **HyperFrames** repos, skills, presets, and visual demos live cleanly inside this folder — zero clutter in the main workspace root.

## Folder Map
- `vendor/hyperframes/` — Shallow clone of `heygen-com/hyperframes` (Apache 2.0, LFS skipped). Contains **461 local registry items** (`213 blocks`, `239 components`, `9 examples`) under `registry/`.
- `vendor/hyperframes-community-skills/` — Shallow clone of `heygen-com/hyperframes-community-skills` (Apache 2.0).
- `skills/` — Curated skills copied for Channel 2:
  - `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `style-sampling`
  - `vox-explainer`, `p5-paint-animation`
- `presets/` — 8 `FRAME.md` design presets (`blue-professional`, `cartesian`, `cobalt-grid`, `biennale-yellow`, `broadside`, `bold-poster`, `editorial-forest`, `blockframe`) + `themes/`.
- `demos/` — Captured PNGs & 3 contact sheets (`hf_showcase_1.png`, `hf_showcase_2.png`, `hf_showcase_3.png`) showcasing top blocks and components.

## Hard Channel 2 Rules Before Using Any Block
1. **India Map Sovereignty:** `registry/blocks/world-map/world-map.html` uses a non-India-POV world map by default. **NEVER** render it as-is — always swap its GeoJSON to `E:\channel 2\data\world_countries_ind_10m.geojson` so Aksai Chin, Shaksgam Valley, PoK, and Siachen stay strictly inside `IND`.
2. **Zero Lower-Third Credits / Leader Clips:** Ignore `lt-*` source credit bar blocks (`lt-accent-underline`, `lt-clean-bar`, `lt-stack-bars`). Keep source receipts inside editorial article cards.
3. **Dynamic Channel Brand Skin:** Every mounted HyperFrames component reads CSS tokens (`--bg`, `--fg`, `--brand`, `--accent`, `--accent-2`, `--font-display`, `--font-mono`) + `window.__hyperframes.getVariables()` so every episode stays visually unified (`style1` slate editorial vs `style3` dark war-room) while changing data, text, and layouts freely.
4. **PowerShell 5.1:** Use `npx.cmd` / `npm.cmd` (not `npx`/`npm`).
