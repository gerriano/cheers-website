# 3D bottle generator

See `design/3d/README.md` for the outputs and the steps to rebuild them.

- `trace_td.py`: traces the bottle silhouettes from rasterised technical drawings (not in this repo) and writes `trace/td_trace.json`.
  Each view has a crop box, an orientation, and the dimensioned total height.
- `build_spec.py`:
  - Combines the traced views, cleans them, and adds the neck and support ring from the drawing dimensions.
  - Checks each profile's volume against the brimful capacity on its drawing.
  - Places each label at its true print size (the extra length is the glue overlap at the back), unifies the finish and cap per family (alkaline-500 and natural-600 are the masters), and writes `www/spec.json`.
- `www/index.html`: the three.js builder. It handles the lathe geometry, the procedural mould detail from `spec.mould`, the modelled bottom (`baseHeightFn`: spokes, teardrops, push-up, rim arches), the frosted panels, label UVs, GLB export and the render passes.
  Renders use the clear-wall look (`clearLook`: no white veil from the wall, weak water reflections) and a far-wall layer drawn only into the
  refraction buffer (`backWall`), so the back of the bottle is seen through the water. The GLB keeps the plain wall; `public/3d/viewer.html` applies the same look at load time.
- `www/spec_v1.json`: the v1 spec (traced from renders). It is still used for label texture names and cap colours.
- `emb_height.py`: builds the glass logo depth map `www/emblem_glass_height.png`. It takes the leaf shape from the glass line-logo
  and the depth from the tones of the cheers logogram: dark green is deep, light green is shallow, and the wordmark stays flush.
  Run it as `python3 -I emb_height.py <line-logo.png> <logogram.png> www/emblem_glass_height.png preview.png`.
  The two logo files come from the brand logo folder and are not in this repo.
- `glass_tex.py`: builds the three glass textures from the glass artwork sheet (240 mm tall unwrap, 4 views of 65 mm; not in this repo):
  - `www/print_glass.png`: the white ACL back print, cut from the back view and turned into white ink with alpha. It prints the size and position to use in `build_spec.py`.
  - `www/emblem_glass_tint.png`: the K10 overlay for the debossed logo, opacity 5–10 % by depth (from `www/emblem_glass_height.png`).
  - `www/base_glass_normal.png`: the normal map of the bottom marks (stipple ring, mould code, maker's mark).
  Run it as `python3 -I glass_tex.py <artwork.jpg> www/emblem_glass_height.png www`.
- `cup_spec.py`: writes `www/cup_spec.json`, the cup profiles from the measured sizes, with the mould detail and the lid outline.
  It prints each cup's brimful volume and the water level that gives the nominal volume. Run it as `python3 cup_spec.py www/cup_spec.json`.
- `lid_tex.py`: builds `www/lid_<ml>.png` from the designer's vector PDFs (`lid<ml>.pdf`) and the approved Supernova sheets (`sheet<ml>.jpg`); neither is in this repo.
  It extracts the exact alpha, registers and recolours the art to the approved sheet, updates the 150 to the approved SNI code, and centres the composition on the cup.
  Run it as `python3 -I lid_tex.py <source folder> www` (needs pymupdf, opencv, numpy; about a minute).
- In `www/index.html`, `buildCup` builds the cups:
  - the revolved wall with flutes, panels or helical ribs (`cupMould`), the flange and the domed bottom;
  - the water;
  - a polar lid mesh that ends on the die-cut outline (`lidSD`); the film beyond the lip folds down around it (`fold`).
- `run.cjs`: runs `jobs.json` in headless Chromium. `opts.ss: 2` renders at twice the size and averages down (used for the cups' small print).
- `matte.py`: recovers alpha from the black and white renders.
- `legacy/`: the v1 scripts that traced the agency renders. They are kept for reference only.

Label textures are downscaled to 2048 px. The print-resolution files stay with the design team, not in this repo.
