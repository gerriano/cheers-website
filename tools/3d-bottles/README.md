# 3D bottle generator

See `design/3d/README.md` for the outputs and the steps to rebuild them.

- `analyze.py`: traces the silhouette of each legacy render (`src/assets/legacy/products`) and writes `prof/profiles.json`.
- `spec.py`: scales each profile using the label circumference and the fill volume, places the label, and writes `www/spec.json`.
- `glass.py`: traces the glass bottle from `glass_outline.png` (the carton artwork) and adds it to the spec.
- `www/index.html`: the three.js builder. It handles the lathe geometry, the procedural mould detail, label UVs, GLB export and the render passes.
- `run.cjs`: runs `jobs.json` in headless Chromium.
- `matte.py`: recovers alpha from the black and white renders.

Label textures are downscaled to 2048 px. The print-resolution files stay with the design team, not in this repo.
