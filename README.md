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
- `photos/`: each photo at full size (`NN-large.jpg`) and 1600 px (`NN-1600.jpg`)
- `models/`: furniture and floor (glTF), each with its `license.txt`
- `textures/wall/`: wall material maps
- `vendor/`: three.js and addons

## Deploy

Served as static files by nginx on AWS Lightsail:

```bash
rsync -avz --delete --exclude .git --exclude README.md ./ ubuntu@SERVER_IP:/var/www/rohitainapure.com/
```

## Credits

3D models, all CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/):

- "Wooden Floor" by Blaine Frazier: https://sketchfab.com/3d-models/wooden-floor-1296c1bfec1242f79e8fec4dccf8b3cd
- "Monstera Deliciosa Potted Mid-Century plant" by Giora: https://sketchfab.com/3d-models/monstera-deliciosa-potted-mid-century-plant-1ab9bf841df04c07b1819be596327629
- "Lowpoly bench" by octane2: https://sketchfab.com/3d-models/lowpoly-bench-a52f6f0bef614db48e13566128ae75ca
- "Meuble TV" by Cedrazar: https://sketchfab.com/3d-models/meuble-tv-92d20cfc780c47c6bb2c59d1f21beb7b

three.js is MIT licensed.

## Photographs

© Rohit Ainapure. All rights reserved. The photographs are not covered by any license in this repository.
