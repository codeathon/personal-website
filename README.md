# rohitainapure.com

Personal photography site: a 3D living room (three.js) where each photograph hangs in a framed, spotlit spot on the walls. The first room holds the "small in a big place" set.

## Run locally

```bash
python3 -m http.server 8001
# open http://localhost:8001
```

No build step: `index.html` loads three.js and its addons from `vendor/`.

## Layout

- `index.html`: the room, lighting, frames and navigation
- `photos/`: **not in git.** Each photo at full size (`NN-large.jpg`) and 1600 px (`NN-1600.jpg`). On the server they live in `/var/www/media/photos/` and nginx serves them at `/photos/`. Locally, keep them in `photos/` next to `index.html` (ignored by git).
- `models/`: furniture and floor (glTF), each with its `license.txt`
- `textures/wall/`: wall material maps
- `vendor/`: three.js and addons

## Deploy

Served as static files by nginx on AWS Lightsail. Code deploys automatically: a systemd timer on the server pulls `main` every minute.

Photos are copied separately from the Mac:

```bash
rsync -avh --progress photos/ ubuntu@SERVER_IP:/var/www/media/photos/
```

## Gallery (baked, on the `baked-gallery` branch)

`gallery/` is a second room: a white-cube gallery under a skylight, with its light computed in Blender (Cycles) and baked into textures, so it looks like the renders while running in any browser.

- `gallery/room.json`: every surface of the room with its baked texture (`gallery/lm/`), the print slots with their baked light maps, the light fittings, and the bench (`gallery/bench.glb`, its lighting baked in).
- Each print slot has a light map with no photo in it. The page multiplies the photo in (photo × light), so any set of photos can hang in this layout without baking again. Sets are listed in `SETS` in `gallery/index.html`; `?set=name` picks one.
- Photos load from `/photos/` like the living room (`NN-1600.jpg` in the room, `NN-large.jpg` full size).

To rebake (Blender 5.3 as a Python module, `pip install bpy opencv-python-headless`):

```bash
python tools/blender/bake_a.py 128        # about 15 minutes on 2 CPU cores; rewrites gallery/room.json, gallery/lm/ and gallery/bench.glb
python tools/blender/gallery_a.py entry 1280 64 render.png   # a still render of the same room (needs photos/ locally)
```

## Credits

3D models, all CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/):

- "Wooden Floor" by Blaine Frazier (planks recoloured): https://sketchfab.com/3d-models/wooden-floor-1296c1bfec1242f79e8fec4dccf8b3cd
- "Monstera Deliciosa Potted Mid-Century plant" by Giora: https://sketchfab.com/3d-models/monstera-deliciosa-potted-mid-century-plant-1ab9bf841df04c07b1819be596327629
- "Lowpoly bench" by octane2: https://sketchfab.com/3d-models/lowpoly-bench-a52f6f0bef614db48e13566128ae75ca
- "Meuble TV" by Cedrazar (re-textured with the bench's wood): https://sketchfab.com/3d-models/meuble-tv-92d20cfc780c47c6bb2c59d1f21beb7b

three.js is MIT licensed.

## Photographs

© Rohit Ainapure. All rights reserved. The photographs are not covered by any license in this repository.
