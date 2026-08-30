# Third-party notices

This repository contains third-party software and 3D assets. Each item remains
under its own license; publication of this repository does not relicense it.

## Xiaomi SU7 3D model

- Files: `public/models/Xiaomi-SU7.glb`, `Xiaomi-SU7.usdz`,
  `Xiaomi-SU7-Doors.glb`, and `Xiaomi-SU7-Doors.usdz`
- Creator: Mona x Supercars (`@Car2022`)
- Original listing: https://sketchfab.com/3d-models/xiaomi-su7-ca2cda599f5341068c992c9f44551bf9
- License: Creative Commons Attribution 4.0 International
- License text: https://creativecommons.org/licenses/by/4.0/

The GLB was extracted from the user-selected DownloadFree3D mirror and is
redistributed without geometry or material edits. The USDZ is a Blender 5.1.2
conversion for Apple AR Quick Look; the container/scene representation changed
and embedded textures may be downscaled to a maximum of 2048 px. The animated
derivatives additionally introduce four hinge nodes and a `DoorsOpen` transform
animation without remodeling the source geometry or materials. See
`public/models/Xiaomi-SU7-README.md` for hashes and full provenance.

This is not an official Xiaomi project or an endorsement by Xiaomi. Names and
trademarks remain the property of their respective owners.

## Khronos Toy Car

- Files: `public/models/ToyCar.glb` and `ToyCar.usdz`
- Source: https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/ToyCar
- Initial model: Guido Odendahl
- Materials and scene composition: Eric Chadwick
- License: CC0 1.0 Universal

The GLB is redistributed unchanged. The USDZ is a Blender conversion retained
as a rollback asset. See `public/models/README.md` for hashes and provenance.

## Google model-viewer 4.2.0

- File: `public/vendor/model-viewer.min.js`
- Project: https://github.com/google/model-viewer
- Main license: Apache License 2.0
- License copy: `public/vendor/licenses/Apache-2.0-model-viewer.txt`

The vendored browser bundle is redistributed unchanged from Google Hosted
Libraries. Its preserved headers also identify bundled components, including
Lit under BSD-3-Clause and three.js r182 under MIT. Copies of those license
texts are stored beside the Apache license in `public/vendor/licenses/`.
