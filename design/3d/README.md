# Cheers — 3D bottle assets

Nine bottles, built to real-world scale (1 unit = 1 m, base at y = 0, logo facing +Z).

| id | family | size | height | Ø body |
|---|---|---|---|---|
| alkaline-230 | Alkaline | 230 ml | 159 mm | 53 mm |
| alkaline-330 | Alkaline | 330 ml | 193 mm | 56 mm |
| alkaline-500 | Alkaline | 500 ml | 218 mm | 63 mm |
| alkaline-1200 | Alkaline | 1200 ml | 296 mm | 84 mm |
| natural-220 | Natural | 220 ml | 146 mm | 51 mm |
| natural-330 | Natural | 330 ml | 181 mm | 58 mm |
| natural-600 | Natural | 600 ml | 226 mm | 68 mm |
| natural-1500 | Natural | 1500 ml | 303 mm | 92 mm |
| glass-350 | Natural (glass) | 350 ml | 236 mm | 66 mm |

Dimensions are **estimates (about ±5 %)**: they come from tracing the agency renders and are scaled using the label length and the fill volume. They are not taken from the mould CAD.

## Files

| Path | What | Use |
|---|---|---|
| `public/3d/models/*.glb` | glTF 2.0 with Draco geometry and WebP textures, 190–600 KB each | Real-time 3D on the site (three.js / `<model-viewer>`) |
| `public/3d/renders/*.webp` | Transparent renders (front, ~18° angle, and lineups) | Images on the site |
| `public/3d/viewer.html` | Preview page (`/3d/viewer.html`) | Checking the models in a browser |
| `design/3d/renders/png/*.png` | Lossless transparent masters, 1200×1800 (lineups 2400/3200 wide) | Design work and print |
| `design/3d/renders/studio/*.jpg` | The same renders on a light studio background with a soft shadow | Quick previews and slides |
| `tools/3d-bottles/` | The generator (profiles, procedural mould detail, labels, render and matting) | Rebuilding after a label or shape change |

Each GLB contains these meshes: `bottle` (thin PET or glass shell, alpha blend), `water` (transmission + IOR 1.33),
`cap`, `label` (or `emblem` on the glass bottle), and `neck_ring`.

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

- **The mould details are procedural approximations**: the alkaline ribs, flutes and grip panels, and the natural chevron facets. They look right but are not identical to the mould.
  For exact geometry, ask the agency or the bottle supplier for the source 3D/CAD file (STEP/OBJ/FBX/BLEND).
- **The natural-220 label is not the real artwork.** No 220 ml print file was found, so the 330 ml artwork was used with the "isi bersih 330ml" text removed.
  Swap in the real file once you have it (`tools/3d-bottles/www/label_nat220.png`).
- **The glass bottle shape was traced from the line drawing on the 350 ml carton artwork.** The embossed/printed body logo is an assumption (white print),
  and the cap top uses the aluminium cap proof (Ø28 × 14 mm).
- The natural-600 label source is a 150 ppi raster, so it is softer than the others when viewed up close.

## Rebuilding

```bash
cd tools/3d-bottles
python3 analyze.py && python3 spec.py && python3 glass.py   # profiles -> www/spec.json
(cd www && python3 -m http.server 8765 &)                    # builder page (three.js from CDN)
node run.cjs x jobs.json                                     # needs Playwright; writes out/glb_raw + out/raw
npx @gltf-transform/cli optimize out/glb_raw/X.glb X.glb --compress draco --texture-compress webp \
    --texture-size 2048 --simplify-error 0.0002 --join false --flatten false --instance false --palette false
python3 matte.py out/raw out/renders                         # black/white difference matting -> PNG/WebP/JPG
```
