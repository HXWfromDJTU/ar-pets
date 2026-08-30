# AR Car Lab

A local-first iPhone AR demo. The webpage renders an animated Xiaomi SU7 GLB
with Google `<model-viewer>`, lets visitors open and close all four doors, and
opens a separate animated USDZ file in Apple AR Quick Look.

## Run the demo

The iPhone and Mac must be connected to the same Wi-Fi network. The quickest
path has no package installation step:

```bash
npm run demo
```

Open the Network URL printed by the development server in iPhone Safari. Use
**打开车门** and **关闭车门** in the webpage, then tap **在空间中查看**, scan a
tabletop or floor, and tap to place the model. Stop the server with `Ctrl+C`
when the demo is finished.

For full framework development, install Node.js 22.13 or newer dependencies and
run the Vinext development server:

```bash
npm install
npm run dev
```

The development server binds to `0.0.0.0` so another device on the local
network can reach it. It does not upload camera frames or media.

## Assets

- `public/models/Xiaomi-SU7-Doors.glb`: active animated browser preview, 8.71 MiB.
- `public/models/Xiaomi-SU7-Doors.usdz`: active animated AR Quick Look asset, 12.12 MiB.
- `public/models/Xiaomi-SU7.glb` and `.usdz`: static source/rollback assets.
- `public/models/ToyCar.*`: previous CC0 model retained as a local rollback.
- `public/vendor/model-viewer.min.js`: vendored `<model-viewer>` 4.2.0 runtime.

The matching original Sketchfab listing credits Mona x Supercars (`@Car2022`)
and licenses the model under CC BY 4.0, so creator attribution must be retained.
See
[`public/models/Xiaomi-SU7-README.md`](public/models/Xiaomi-SU7-README.md) for
provenance, dimensions, hashes, and validation evidence.

## Rebuild the animated assets

Blender creates both active assets from the unchanged source GLB:

```bash
blender \
  --background \
  --factory-startup \
  --python scripts/create_su7_door_animation.py -- \
  public/models/Xiaomi-SU7.glb \
  public/models/Xiaomi-SU7-Doors.glb \
  public/models/Xiaomi-SU7-Doors.usdz
```

The GLB contains one two-second `DoorsOpen` animation. The webpage plays it
forward to open the doors and backward to close them. The USDZ carries the same
four-door transform timeline for AR Quick Look.

## Convert another model to USDZ

Blender 5.1.2 is installed locally and can regenerate the iPhone asset:

```bash
blender \
  --background \
  --factory-startup \
  --python scripts/export_model_usdz.py -- \
  input.glb output.usdz
```

Then validate it with Apple's USD tools:

```bash
usdchecker --arkit --strict public/models/Xiaomi-SU7-Doors.usdz
usdcat --loadOnly public/models/Xiaomi-SU7-Doors.usdz
```

The animated USDZ passes both checks. It preserves the source model's
real-world dimensions (approximately 5.24 m long); AR Quick Look allows pinch
scaling. Structural validation does not replace final playback testing on an
iPhone.

## Licensing and trademarks

This repository is public for demonstration and maintenance. No license is
granted for the project-authored code unless a separate root `LICENSE` file is
added later. Third-party software and 3D assets keep their own licenses; see
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

This is an independent technical demo. It is not an official Xiaomi project and
is not endorsed by Xiaomi. Product names and trademarks belong to their
respective owners.
