# 3D bottle generator

See `design/3d/README.md` for the outputs and the steps to rebuild them.

- `trace_td.py`: traces the bottle silhouettes from rasterised technical drawings (not in this repo) and writes `trace/td_trace.json`.
  Each view has a crop box, an orientation, and the dimensioned total height.
- `build_spec.py`:
  - Combines the traced views, cleans them, and adds the neck and support ring from the drawing dimensions.
  - Checks each profile's volume against the brimful capacity on its drawing.
  - Fits each label to its label band and writes `www/spec.json`.
  - Derives alkaline-330 from alkaline-500, because there is no drawing for it yet.
- `www/index.html`: the three.js builder. It handles the lathe geometry, the procedural mould detail from `spec.mould`, the frosted panels, label UVs, GLB export and the render passes.
- `www/spec_v1.json`: the v1 spec (traced from renders). It is still used for label texture names and cap colours.
- `run.cjs`: runs `jobs.json` in headless Chromium.
- `matte.py`: recovers alpha from the black and white renders.
- `legacy/`: the v1 scripts that traced the agency renders. They are kept for reference only.

Label textures are downscaled to 2048 px. The print-resolution files stay with the design team, not in this repo.
