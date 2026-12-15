# Cheers — 3D bottle assets

Nine bottles, built to real-world scale (1 unit = 1 m, base at y = 0, logo facing +Z).

## v2 — rebuilt from the technical drawings

All nine bottles are built from the supplier technical drawings (alkaline 230, 330, 500, 1200; natural 220, 330, 600, 1500; glass 350).

| id | size | bottle height (drawing) | height incl. cap | Ø max | source | v1 (height / Ø) |
|---|---|---|---|---|---|---|
| alkaline-230 | 230 ml | 149.2 mm | 150 mm | 51.0 mm | drawing | 159 / 53 mm |
| alkaline-330 | 330 ml | 180.0 mm | 181 mm | 55.8 mm | drawing (2018) | 193 / 56 mm |
| alkaline-500 | 500 ml | 217.0 mm | 218 mm | 63.4 mm | drawing | 218 / 63 mm |
| alkaline-1200 | 1200 ml | 290.0 mm | 291 mm | 83.5 mm | drawing | 296 / 84 mm |
| natural-220 | 220 ml | 145.0 mm | 146 mm | 50.8 mm | drawing | 146 / 51 mm |
| natural-330 | 330 ml | 181.0 mm | 182 mm | 56.3 mm | drawing | 181 / 58 mm |
| natural-600 | 600 ml | 220.2 mm | 221 mm | 66.9 mm | drawing | 226 / 68 mm |
| natural-1500 | 1500 ml | 309.0 mm | 310 mm | 88.2 mm | drawing | 303 / 92 mm |
| glass-350 | 350 ml | 240.0 mm | 241 mm | 65.4 mm | drawing | 236 / 66 mm |

How it was built:
- The silhouette was traced from the drawing views and scaled using the dimensioned total height.
  The traced diameters agree with the printed Ø values to within about 0.5 mm.
- Check: the volume computed from each traced profile is within 2 % of the brimful capacity printed on every drawing.
  For example, natural-330 reaches 330 ml at exactly the 156.3 mm fill line that is dimensioned on its drawing.
- The mould details follow the drawings:
  - Alkaline: 6 teardrop grip panels, horizontal ribs, shoulder flutes, and a grooved label band.
  - Natural (2026 design: 220 / 600 / 1500): chevrons on the shoulder (4 groups of 3); a recessed frosted trapezoid panel on the front and back,
    each with 3 chevrons; bare chevrons on the sides; horizontal grooves; and a 5-foot petaloid base.
  - Natural 330 (2018 design): 3 groups of wide shoulder chevrons, zig-zag grooves across the label band, and the same type of grip panel.
  - Glass: contour body (Ø65.6 / waist Ø58.8 / R100 shoulder), and the debossed logo at 90.8–115.8 mm.
- The bottom of every bottle is modelled from the bottom views on the drawings:
  - Natural (220 / 330 / 600 / 1500): 5 narrow spokes from a centre boss to the rim, central push-up, contact ring.
  - Alkaline (230 / 330 / 500 / 1200): 5 long spokes from a hub ring to the rim, with 5 short teardrops between them (10 grooves), plus two concentric rings.
  - Where each groove reaches the rim, the bottom edge rises into a small arch, as seen along the base in the side views.
  - Glass: Ø45 bearing ring with a 4.5 mm push-up.
  - The water surface follows the bottom shape (PET). In the glass bottle it sits flat on the thick glass base.
- The cap is not on any drawing. Its height follows the finish height on the drawing (the cap sits on the support ring). Ø30.8 mm is an assumption.

## Files

| Path | What | Use |
|---|---|---|
| `public/3d/models/*.glb` | glTF 2.0 with Draco geometry and WebP textures, 120–690 KB each | Real-time 3D on the site (three.js / `<model-viewer>`) |
| `public/3d/renders/*.webp` | Transparent renders (front, ~18° angle, lineups, and a bottom detail view) | Images on the site |
| `public/3d/viewer.html` | Preview page (`/3d/viewer.html`) | Checking the models in a browser |
| `design/3d/renders/png/*.png` | Lossless transparent masters, 1200×1800 (lineups 2400/3200 wide) | Design work and print |
| `design/3d/renders/studio/*.jpg` | The same renders on a light studio background with a soft shadow | Quick previews and slides |
| `tools/3d-bottles/` | The generator (drawing traces, procedural mould detail, labels, render and matting) | Rebuilding after a label or shape change |

Each GLB contains these meshes:
- `bottle`: thin PET or glass shell, alpha blend.
- `water`: transmission with IOR 1.33, filled to the fill level on the drawing.
- `cap`.
- `label`, or `emblem` on the glass bottle.
- `neck_ring`.
- `frosted_panel_front` and `frosted_panel_back` (natural only).

## Loading a GLB with three.js

```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
const loader = new GLTFLoader().setDRACOLoader(
  new DRACOLoader().setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/libs/draco/gltf/'));
const { scene } = await loader.loadAsync('/3d/models/alkaline-500.glb');
```

Clear water only looks right with an environment map that has contrast, and with something behind it to refract.
On a flat background it looks milky. `public/3d/viewer.html` shows the setup that works: a dark studio environment with soft boxes,
plus a "black flag" card that is drawn only into the transmission buffer. Copy that setup.

## Known limitations

- **Labels vs. the new bottles.** The label textures are the existing print files. Each one is scaled uniformly so that it wraps the drawn label band.
  - alkaline-230: the print file is 171.9 mm long, which fits a Ø52.8 mm bottle. The drawn bottle has a Ø49.3 mm band (needs about 161 mm), so the label is shrunk 7 %.
  - natural-330: the print file is 191 mm long (fits about Ø59 mm). The 2018 drawing has a Ø55 mm band, so the label is shrunk 6 %.
    Either the label belongs to a newer 330 bottle, or the drawing is out of date. **Please confirm which one is current.**
  - alkaline-330: the print file is 185 mm long; the 2018 drawing's Ø54.9 mm label band needs about 179 mm, so the label is shrunk 3.5 %.
  - natural-220: no print file exists. The 330 artwork is used with the volume text removed.
- **Mould detail is procedural.** Positions and sizes are measured from the drawings, but the facet shapes are not mould-exact. For exact geometry, use the supplier STEP/IGES files.
- The finish threads are not modelled (the cap covers them).
- The bottom detail follows the drawings' bottom views in layout and count, but the depths of the grooves are estimated (the drawings do not dimension them).
  Small marks (recycling code, cavity number, the lens-shaped dimples at the rim of the natural 2026 base) are not modelled.
- The glass logo deboss is shown as a frosted overlay, not as geometry.
- The natural-600 label source is a 150 ppi raster, so it is softer than the others when viewed up close.
- The technical drawings themselves are **not** committed (this repository is public, and the glass drawing is marked confidential by Muliaglass).
  Only the traced profile numbers (`tools/3d-bottles/trace/td_trace.json`) are in the repo.

## Rebuilding

```bash
cd tools/3d-bottles
# optional, needs the drawing PDFs rasterised (pdftoppm -r 200 / -r 400 for the SolidWorks ones) in <drawings>/:
#   python3 trace_td.py <drawings> trace     -> trace/td_trace.json (+ overlay PNGs for checking)
python3 build_spec.py .                      # trace/td_trace.json -> www/spec.json (prints volume checks)
(cd www && python3 -m http.server 8765 &)    # builder page (three.js from CDN)
node run.cjs x jobs.json                     # needs Playwright; writes out/glb_raw + out/raw
npx @gltf-transform/cli optimize out/glb_raw/X.glb X.glb --compress draco --texture-compress webp \
    --texture-size 2048 --simplify-error 0.0002 --join false --flatten false --instance false --palette false
python3 matte.py out/raw out/renders         # black/white difference matting -> PNG/WebP/JPG
```
