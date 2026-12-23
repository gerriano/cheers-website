# Cheers — 3D bottle and cup assets

Nine bottles and three cups, built to real-world scale (1 unit = 1 m, base at y = 0, logo facing +Z).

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
  - Glass: contour body (Ø65.6 / waist Ø58.8 / R100 shoulder), and the debossed logo, 25 mm tall, at 95.3–120.3 mm (see *Glass logo* below).
    The neck meets the drawing's Ø27.9 at the fill point and Ø25.4 under the finish, with no step at the water line.
- The bottom of every bottle is modelled from the bottom views on the drawings:
  - Natural (220 / 330 / 600 / 1500): 5 narrow spokes from a centre boss to the rim, central push-up, contact ring.
  - Alkaline (230 / 330 / 500 / 1200): 5 long spokes from a hub ring to the rim, with 5 short teardrops between them (10 grooves), plus two concentric rings.
  - Where each groove reaches the rim, the bottom edge rises into a small arch, as seen along the base in the side views.
  - Glass: Ø45 bearing ring and a domed 4.5 mm push-up with a rounded fillet (separate mesh `bottle_base`).
    The marks on the real bottle's bottom are in its normal map: the ring of 72 crescent stipple marks at Ø51 (indented),
    and the raised mould code "15053", the "A", the maker's mark and the year box. Read from below, they are the right way round.
  - The water surface follows the bottom shape: the PET floors follow their spokes, and the glass floor follows the dome.
- **Caps are one size per family**, as on the real line: every alkaline bottle uses the alkaline-500 finish and cap (10.1 mm tall above the ring),
  and every natural bottle uses the natural-600 finish and cap (9.8 mm). Cap Ø30.8 mm is an assumption (caps are not on the drawings).
  The 330 ml drawings (2018) show a taller old finish; they now carry the master finish, so their neck between shoulder and ring is a little longer.

### Labels

Labels are applied at their **true print size**. A print longer than the bottle's circumference is a glue overlap (used when the label is not a shrink sleeve):
the extra length is hidden at the back seam, half at each end.

| label | overlap at the back | print height vs. drawn band |
|---|---|---|
| alkaline-230 | +17.6 mm | 33 mm vs. 28 mm |
| alkaline-330 | +12.5 mm | 36 vs. 34.9 mm |
| alkaline-500 | +6.1 mm | |
| alkaline-1200 | +9.0 mm | |
| natural-220 | +6.0 mm | |
| natural-330 | +17.8 mm | 35 vs. 33.2 mm |
| natural-600 | +12.1 mm (print 220 × 49 mm) | 49 vs. 50 mm |
| natural-1500 | +11.6 mm | 73 vs. 70 mm |

- natural-600 uses the May 2026 approved proof (2605-187, 300 dpi). The old 150 ppi file was soft.
- natural-1500: the dashed cut guides at the top and bottom edge of the proof are removed.

### Glass logo

The logo is real geometry in the glass, not a print. A dense patch of the glass surface is displaced by a depth map
(`tools/3d-bottles/www/emblem_glass_height.png`, made by `tools/3d-bottles/emb_height.py`):
- The leaf shape is the glass line-logo, which the drawing hatches as *DEBOSSED 0.5*.
- The depth follows the tones of the cheers logogram: dark-green areas are debossed 0.5 mm, light-green areas only about 0.2 mm, with a smooth slope between them.
- The *cheers* wordmark is not debossed. It stays at the bottle surface, so it stands out most against the debossed leaf around it.
- On clear glass a relief like this is subtle by nature. To keep it readable under bright light, the debossed areas carry a
  **grey K10 overlay** (mesh `emblem_tint`, RGB 230) whose opacity follows the depth: 10 % in the 0.5 mm areas, 5 % in the 0.2 mm areas,
  fading to 0 at the flush wordmark (`www/emblem_glass_tint.png`). It shows most on a dark background; on white it is a light definition, not a strong contrast.

### Glass back print

The back carries the white ACL print from the 2026 artwork sheet (logo, *Air Mineral*, producer text, barcode, QR, SNI, Halal, 350 ml, storage text):
- Placed on the back (opposite the logo) at 34.9–91.0 mm from the base, 55.4 mm wide, as on the artwork. It sits 0.08 mm above the glass, so it reads as a slightly raised print.
- Mesh `print`, texture `www/print_glass.png` (made by `tools/3d-bottles/glass_tex.py` from the artwork JPG).
  The artwork is a 6.5 px/mm JPG, so the small text is upscaled and soft close up. **A vector or high-resolution file would make it sharp.**
- The QR code and the BPOM number are the placeholders that are on the artwork, not the real codes.


## Cups (120, 150, 220 ml)

There are no technical drawings for the cups. Each cup is built from four sources:
- **QC standard "Standar Spesifikasi Gelas Cup"** (PT Atlantic Biruraya, rev 0, valid from 4 Apr 2023; mailed on 30 Apr 2024): inner (opening) diameter 64.5–65 mm, outer diameter 73.5 ± 0.5 mm, lip thickness 0.55 mm (0.65 mm on the 220), minimum volume = nominal.
  So the sealing lip is ~4.4 mm wide (Ø64.5–65 → Ø73.5). The "Ø top 73" in the sizes table is this outer diameter.
- **Sizes table (Dec 2026)**: height and bottom diameter. Both are within the QC tolerances for height (45–46, 58 ± 0.8, 95–96 mm).
- **Supernova lid approval sheets**:
  - lid 120: D8285-01, Aug 2025
  - lid 220: D7362-03, Nov 2026
  - lid 150: D8013-02, Dec 2026

  The sheets give the die-cut lid (Ø78.5 mm with a pull tab reaching 49.3 mm from the centre) and the artwork. Lid width is confirmed by the QC "Standar Spesifikasi Lid Cup (8 line)": roll width 720–724 mm, 8 lids across.
- **Reference videos** (Drive folder "referensi kemasan cup"): the wall shape, the mould detail and the bottom.

| id | height | Ø bottom | Ø inside / outside (lip) | brimful (model) | water level | mould detail |
|---|---|---|---|---|---|---|
| cup-120 | 45 mm | 50 mm | 64.5 / 73.5 mm | ~124 ml | 43.2 mm | 18 convex vertical flutes with round tops |
| cup-150 | 58 mm | 52 mm | 64.5 / 73.5 mm | ~156 ml | 55.7 mm | smooth upper wall; 14 round-top panels on the lower third |
| cup-220 | 95 mm | 42 mm | 65.0 / 73.5 mm | ~223 ml | 93.4 mm | 56 fine raised helical ribs (~38°), running down to the right on the near side; a small oval stacking lug on the plain band above the heel |

- **Lid artwork.** Rendered from the designer's vector PDFs (not in this repo), so the small print is as sharp as the print file:
  - 120: "Cuplid_Natural Baru_120ml_2025_Final Cetak"; 150: "Label_Cuplid_Natural Baru_150ml_2024_Final Cetak"; 220: "Cuplid_Natural Baru_220ml_2026_BSP X ABR_Final".
  - Each is registered on its approved Supernova sheet: same physical scale (within 0.1 %), and the ink colours are fitted to the sheet (mean error 1.7 / 255).
  - 150: brought up to the approved Dec 2026 version. The SNI 3553:2023 code is added (taken from the 220 PDF; it decodes to the same link as on the approved sheet) and the "SNI 3553:2015" line is removed.
    The barcode digits, a 1-bit bitmap in that PDF, are set in the digit shapes of the 120.
  - The grey "transparent" fill is rendered once white and once black, which gives the exact alpha: unprinted film is clear.
  - The barcode and every QR code decode from the textures and from the `cup-*_top` renders.
  - The supplier's tiny position code on the pull tab is left out.
  - Texture: 4096 px for 92 mm in the renders, 3072 px in the GLBs. In your own scene, set `texture.anisotropy` to the maximum (as `viewer.html` does), or the print blurs at an angle.
- **Centring (deviation from the print).** On the die layout the composition (top text to bottom text) sits 3.3 mm (120, 150) and 4.7 mm (220) off the lid centre, towards the pull tab.
  The model moves it onto the cup axis, so the design is centred on the cup.
- **Fold.** The lid is flat over the opening and the sealing lip (up to Ø73.5). The rest of the film (the 2.5 mm overhang to Ø78.5, and the pull tab) is folded down around the lip, as on the real cups.
  From above the lid is hardly wider than the cup, and the outer edge of the print wraps over the rim.
- **Bottom.** Taken from the bottom views in the videos:
  - a standing foot ring at the edge;
  - a step up into a raised inner panel, which reads as a recess from below;
  - a concentric groove and a shallow dome in the middle.

  The render `bottom-detail-cups` shows it.
- **Approximate.** Flute, panel and rib depths, the heel radius and the bottom step heights are estimates from the videos.
  The wall is slightly convex. The QC inner diameters with the table's bottom diameters only reach the minimum volume that way.
  The production code ink and the embossed text on the bottom (220) are not modelled.

## Files

| Path | What | Use |
|---|---|---|
| `public/3d/models/*.glb` | glTF 2.0 with Draco geometry and WebP textures, 0.3–1.1 MB each (no mesh simplification, see Rebuilding) | Real-time 3D on the site (three.js / `<model-viewer>`) |
| `public/3d/renders/*.webp` | Transparent renders (front, ~18° angle, the glass back, lineups, and a bottom detail view; cups: front, 32° angle, top view of the lid, lineup, bottom detail) | Images on the site |
| `public/3d/viewer.html` | Preview page (`/3d/viewer.html`) with camera angles and PNG export (see below) | Checking the models in a browser, quick mockup images |
| `design/3d/renders/png/*.png` | Lossless transparent masters, 1200×1800 (lineups 2400/3200 wide) | Design work and print |
| `design/3d/renders/studio/*.jpg` | The same renders on a light studio background with a soft shadow | Quick previews and slides |
| `tools/3d-bottles/` | The generator (drawing traces, procedural mould detail, labels, render and matting) | Rebuilding after a label or shape change |

Each GLB contains these meshes:
- `bottle`: thin PET or glass shell, alpha blend. On the glass bottle the debossed logo is part of this mesh.
- Glass only: `bottle_base` (the domed bottom with the normal-mapped marks), `emblem_tint` (the K10 overlay) and `print` (the ACL back print).
- `water`: transmission with IOR 1.33, filled to the fill level on the drawing.
- `cap`.
- `label` (PET only).
- `neck_ring`.
- `frosted_panel_front` and `frosted_panel_back` (natural only).

Cup GLBs contain `bottle` (the PP cup with its flange), `water`, `lid` (the printed lid, alpha from the artwork) and `lid_film` (the clear film).

## Loading a GLB with three.js

```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/addons/loaders/DRACOLoader.js';
const loader = new GLTFLoader().setDRACOLoader(
  new DRACOLoader().setDecoderPath('https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/libs/draco/gltf/'));
const { scene } = await loader.loadAsync('/3d/models/alkaline-500.glb');
```

Clear water only looks right with an environment map that has contrast, and with something behind it to refract.
On a flat background it looks milky. `public/3d/viewer.html` shows the setup that works. **Copy that setup** (`clearLook`, `backWall` and the flag card):
- A dark studio environment with soft boxes.
- A "black flag" card that is drawn only into the transmission buffer and kept behind the bottle as seen from the camera.
- **Clear-wall look**, applied at load time. In the GLB the wall (`pet` / `glass` material) is a plain white alpha-blend shell at 8 % opacity,
  so that any glTF viewer can show it. Seen through two walls, that white laid a milky veil over the water. The viewer switches it to:
  - no colour of its own, reflections added at full strength, ~3 % absorption (custom blending: one, one-minus-src-alpha);
  - water reflections at 25 %, because water touching the wall reflects very little;
  - labels, panels and prints drawn after the wall.
- **Far wall in the refraction buffer.** three.js only refracts opaque objects, so the transparent wall behind the water was invisible through it,
  and the water looked flat white. A copy of the wall's far side is drawn only into the transmission buffer, as background × transmittance:
  darker where the wall turns away from the camera (ribs, panels, edges). The back of the bottle is then seen through the water.

The renders use the same look (`clearLook` and `backWall` in `tools/3d-bottles/www/index.html`). glTF cannot store this blending,
so a plain glTF viewer (for example `<model-viewer>`) shows the older, milkier look.

## Known limitations

- **Label heights.** Three print files are taller than the label band on the drawing (alkaline-230 by 5 mm, alkaline-330 by 1 mm, natural-1500 by 3 mm),
  so they overlap the grooves above and below the band a little. Either the drawings or the print files are out of date. **Please confirm which one is current.**
  natural-220 has no print file of its own: the 330 artwork is used with the volume text removed.
- **Mould detail is procedural.** Positions and sizes are measured from the drawings, but the facet shapes are not mould-exact. For exact geometry, use the supplier STEP/IGES files.
- The finish threads are not modelled (the cap covers them).
- The bottom detail follows the drawings' bottom views in layout and count, but the depths of the grooves are estimated (the drawings do not dimension them).
  Small marks on the PET bottles (recycling code, cavity number, the lens-shaped dimples at the rim of the natural 2026 base) are not modelled.
  On the glass bottle, the bottom marks are modelled, but the heel dots, the "12" cavity pair and the small ACL registration dimple are not.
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
    --texture-size 2048 --simplify false --join false --flatten false --instance false --palette false
python3 matte.py out/raw out/renders         # black/white difference matting -> PNG/WebP/JPG
```

For the cups use `--texture-size 3072` (small print on the lid).

Do not turn mesh simplification back on in the optimize step: it breaks the thin edge of the water floor into jagged teeth
(seen at the heel of the glass bottle) and flattens the glass logo relief. Without it the GLBs are somewhat larger but still small.

## PNG export in the viewer

`/3d/viewer.html` has an **Ekspor gambar** panel, so the team can make mockup images without 3D software.

- **Sudut**: front, three-quarter, side, back and top camera angles (the logo faces the front). Dragging returns to a free angle.
- **Latar**:
  - *Transparan*: the bottle is rendered on black and on white and the alpha is taken from the difference. This is the same matting as `design/3d/renders/png`. Clear PET, glass and water stay see-through, so a background placed behind the PNG shows through the bottle (on a dark background the bottle looks dark, as in a photo).
  - *Warna latar di atas*: an opaque PNG on the colour picked in the toolbar. Refraction is then computed against that colour, which is the most faithful result when the final background colour is known.
- **Bingkai**:
  - *Rapat ke botol*: cropped to the bottle with a 4% margin. Only that rectangle is rendered at full size (`camera.setViewOffset`).
  - *Seperti di layar*, 1:1, 4:5, 9:16, 16:9: same vertical framing as the screen.
- **Sisi terpanjang**: 1080, 2048 or 4096 px. This is limited by the device's GPU (at most 8192); the panel says when that happens.

Export runs in the browser and nothing is uploaded. The file name records model, angle, size and transparency, e.g. `cheers-alkaline-500-serong-kanan-699x2048-transparan.png`.

