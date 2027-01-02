# rohitainapure.com

Rohit Ainapure's site: photographs in a 3D gallery, and a performance in a music room. The home page is an adobe courtyard with a doorway into each.

## Run locally

```bash
python3 -m http.server 8001
# open http://localhost:8001
```

No build step. The gallery loads three.js and its addons from `vendor/`.

## Layout

- `index.html`: the home page, a courtyard with a doorway into each part of the site. `home/` holds the picture in two shapes (`courtyard-wide.jpg`, and `courtyard-tall.jpg` for phones), each with a `.json` saying where its doors and flames are. To open a new doorway, give its page a `url` in `PLACES`
- `nav.js`: the bar on every page; add pages to `PAGES`
- `favicon.ico`, `icons/`, `site.webmanifest`: the alpaca, used for the tab, phone home screens and link previews
- `gallery/`, `music/`: see below
- `journal/`: the Adventure Journal, a "Coming soon" page for now: one photograph, `/photos/coming-soon/ride-1616.jpg`, on the server like the others.
- `photos/`: **not in git.** Each photo at full size (`NN-large.jpg`) and 1600 px (`NN-1600.jpg`). On the server they live in `/var/www/media/photos/` and nginx serves them at `/photos/`. Locally, keep them in `photos/` next to `index.html` (ignored by git).
- `models/bench/`, `textures/wall/`: sources for baking gallery room 1 (the pages don't load them)
- `vendor/`: three.js and addons

## Deploy

Served as static files by nginx on AWS Lightsail. Code deploys automatically: a systemd timer on the server pulls `main` every minute.

Photos are copied separately from the Mac:

```bash
rsync -avh --progress photos/ ubuntu@SERVER_IP:/var/www/media/photos/
```

To render the courtyard again (Blender 5.3 as a Python module; about 15 minutes a picture on 2 CPU cores):

```bash
# the music room as seen through its doorway (needs the textures, see music_room.py)
ONLY=door SCREEN=frame.jpg python tools/blender/music_room.py /tmp/door 1050 128 && python tools/blender/music_room_mix.py /tmp/door
PHOTO=photos/11-1600.jpg ROOM=/tmp/door/door.jpg JOURNAL=ride.jpg python tools/blender/courtyard.py home wide    # then the same with: tall
```

### Protecting the media

- The copyright line in the corner of every page comes from `nav.js`.
- `python3 tools/tag_copyright.py photos` writes the name and copyright into the photo files. Run it on new photos before copying them to the server.
- `tools/server/only-my-site.sh`, run once on the server, stops other sites from showing the photos and streams straight from it.
- `robots.txt` asks AI training crawlers to stay away.

## Gallery (baked)

`gallery/` is a white-cube gallery under a skylight, with its light computed in Blender (Cycles) and baked into textures, so it looks like the renders while running in any browser.

- `gallery/labels.js`: where and when each photo was taken; the page letters it on the wall under the photo's right corner, and shows it when the photo is opened. A photo with no line gets no label.
- `gallery/room.json`: every surface of the room with its baked texture (`gallery/lm/`), the print slots with their baked light maps, the light fittings, and the bench (`gallery/bench.glb`, its lighting baked in).
- Each print slot has a light map with no photo in it. The page multiplies the photo in (photo × light), so any set of photos can hang in this layout without baking again. Sets are listed in `SETS` in `gallery/index.html`; `?set=name` picks one.
- Photos load from `/photos/` (`NN-1600.jpg` in the room, `NN-large.jpg` full size).

To rebake (Blender 5.3 as a Python module, `pip install bpy opencv-python-headless`):

```bash
python tools/blender/bake_a.py 128        # room 1, about 15 minutes on 2 CPU cores; rewrites gallery/room.json, gallery/lm/ and gallery/bench.glb
python tools/blender/gallery_a.py entry 1280 64 render.png   # a still render of the same room (needs photos/ locally)
```

## Five rooms (`gallery/rooms/`)

The gallery is five rooms in a ring (1 ↔ 2 ↔ 3 ↔ 4 ↔ 5 ↔ 1). Each room has two doorways at the ends of its back wall, with the next room's name above each. Through a doorway you see into the room beyond (the page draws the neighbouring rooms only inside their doorway, a stencil "portal", so the ring needn't fit together in real space); clicking a doorway walks you through without reloading. `gallery/?room=N` opens room N directly.

| Room | Theme | Look | Folder |
|---|---|---|---|
| 1 | Small in a big place | white cube under a skylight | `gallery/` |
| 2 | Pacific edge | beach house: limewash, bleached oak, high windows | `gallery/rooms/beach/` |
| 3 | Water and forest | moss-green limewash, slate floor, dim and warm | `gallery/rooms/moss/` |
| 4 | City lines | graphite walls, polished concrete, tall, narrow spots | `gallery/rooms/graphite/` |
| 5 | Out there | sandstone clay plaster, timber floor, low sun through a window | `gallery/rooms/trailhead/` |

Rooms 2–5 are described in `tools/blender/room_defs.py` (shape, wall and floor finishes, light, which photo hangs where) and baked like room 1:

```bash
python tools/blender/bake_room.py beach 128      # 6 to 17 minutes per room on 2 CPU cores; writes gallery/rooms/beach/
python tools/blender/rooms.py beach entry 1400 96 beach.png   # a still render of the room (photos from $PHOTOS)
```

Their photos are named after the camera file (`DSC02268-1600.jpg`, `DSC02268-large.jpg`, `IMG_8292-1600.jpg`, ...) and go in the same `photos/` folder as room 1's.

## Music (`/music/`)

A dark room rendered in Blender, with a deep blue curtain, a carpet, an alcove with Rohit's swarmandal and one
with his tanpura, and the performance playing on the screen at the front. The view arrives from high up at the left, in the manner of the gallery, and comes down into the seat (`arrive.js`). Around it,
drawn from the video's own clock so they stay in step: the pitch of the voice against the notes of the raga (live
sargam), meends written over it as labelled pen strokes as they are sung (`music/meends.json`, made by `tools/music/meends.py` from the pitch; press `m` to jump to the next one), and the last phrase written out in sargam, with the western notes under it. The audio mix can be switched while it plays.

- `music/index.html`: the page; `music/arrive.js`: the way down into the seat, in plain WebGL (skipped on phones held upright and for visitors who prefer less motion)
- `music/alcove.js`: the instruments' names and stories, each on the wall of its alcove (point, then click). On phones the same words are in `index.html`, under two buttons: change both
- `music/room/`: the room, made by `tools/blender/tanpura_inlay.py`, `swarmandal_top.py`, `rug.py`, `music_room.py` and `music_room_mix.py`: base.jpg (as you find it), unlit.jpg (the same before the lamps in the alcoves come on, for the arrival), dim.jpg (while the music plays), spill.jpg (the screen's light), floor.jpg and curtain.jpg (for arrive.js), room.json (where everything is), alcove.webp and tanpura.webp (the tanpura close up: `ONLY=alcove … music_room.py DIR 7680 96`), and alcove-left.webp and swarmandal.webp (the same with `SIDE=left`)
- `tools/blender/tanpura.py`: Rohit's own tanpura, traced from a photo of it
- `tools/blender/swarmandal.py`, `swarmandal_plan.py`, `swarmandal_top.py`: his swarmandal, measured from photos of it
- the video, audio and analysis are not in git: they live on the server in `/var/www/media/music/yaman-dhrupad/`
  (`master.m3u8`, `v1080/ v720/ v480/` video, one folder per audio mix, `analysis/`), served at `/media/`
- `tools/music/`: `align.py` (how far each mix is offset from the video), `grade.py` (the colour grade, as `grade.cube`),
  `encode.sh` (HLS video sizes and audio mixes), `analyse.py` (pitch, tonic, notes, meends, loudness, spectrum)

For a local preview, link the media folder into the clone: `mkdir -p media/music && ln -s /path/to/hls media/music/yaman-dhrupad`.

## Adventure Journal (`/journal/`)

Not open yet: `journal/index.html` says “Coming soon”, and nothing links to the rest. To open it, put `journal/sky/index.html` in its place, point “Pick another adventure” (`ride.js`, `cheesman/index.html`) at `/journal/`, and take out the `noindex` lines.

`journal/sky/index.html` is the night sky where each constellation is a real ride or run. The list is `journal/rides.json`: name, place, miles and feet climbed, date, the shape of the route (0 to 1 in a box) and its stars. A ride with a `url` opens its story.

`journal/cheesman/` (83 laps of one park) is only a title and the outline of the park, which is in its `index.html`; its words go in `story.txt`.

`journal/everything-hurts/` also has its own page, `land.js`: the real land round the run as stacked contour lines. `land.json` is made by `tools/journal/land.py` from `ride.json` and pictures of the elevation from the US Geological Survey (3DEP, public domain); `sky.webp`, its picture in the night sky, is the page's canvas at `?still`. Its `story.txt` puts words and photos beside a time of day.

`journal/did-not-suck/` has its own page too: photos and short films up the river, with the river itself beside them. Its `story.txt` gives each time of day its photo or film, and the words beside it.

`journal/thousand-island-lake/` works the same way, with a small map whose lakes fill as the walk reaches them. Its photos and film are in `/photos/journal/thousand-island-lake/`. The map and `lakes.webp` (the lakes in the sky) come from `tools/journal/lakes/` (`page.py` makes the paths in the page's map, `signs.py` and `walk.py` for the sky, with PCT and JMT lettered along the trail, and `peaks.py` for the mountains inside the loop, cut from his photos 0268, 0304 and 0305 and placed freely; `nhd1.jpg` and `nhd2.jpg` are the lake shapes from the US Geological Survey; `water.png`, a crop of one of the photos, `w/0298.png`, his photo of the trail sign, and the Strava recording are not in git).

`did-not-suck/sky.webp`, the river in the night sky, is made in a copy of `tools/journal/river/`: `gcc -O3 -march=native -ffast-math -fopenmp r.c -o r -lm`, then `prep.py`, `geo.py` and `edge.py` (which adds the cliff, the banks and the boulders to the river of `sky.py`; `8378-1600.jpg` is his photo of the rock; `z.jpg` is the elevation from the US Geological Survey; `water.png`, a crop of one of the photos, is not in git; `mock.py` draws the canyon from the water too).

In `rides.json`, `say` is the one line for an adventure (not shown in the sky for now), `place` where it was, shown above the date, and `pic` a picture to show in place of the bare route, with `route` the same route as a line on it, for the dot (the ultra's is `P` put through `camera` at `?still`, the river's is `q` in `edge.py`; redo it if the picture changes). `walk` is a route on a picture: at rest the sky shows only its `rest` part, and the whole of it, with the dot walking, when pointed at. `day` (Unbound XL) is `sky/day.js`: pointed at, the sun and the moon of his two nights and a day cross the route and light it while the dot rides; the rest is the light on the bike (`day.json`: his recording, and the sun and moon over Emporia that weekend). `laps` makes the dot ride that many rounds when the shape is pointed at.

Every other adventure has a folder with the same three files, and `journal/ride.js` turns them into its page:

- `ride.json`: the recording. The page shows the route and its hills, tied together: point at either one, or drag along it, and the rider moves on both, with the sky as it was at that hour. Fields: `mile`, `ft` (elevation), `min` (minutes after midnight on the day it began), `up` (feet climbed so far), `lat`, `lon`, and `temp` if it was recorded, all the same length; `legs` (where each day or part begins), `sun` (its sunrise and sunset), `parts` (their names), `places` (names on the map). The first and last miles near home are left out.
- `story.txt`: the words, empty until they are written.
- `index.html`: the title and description for the browser tab and link previews.

The name, place, miles, climbing and date at the top of the page come from `rides.json`.

### Writing a story

Open the adventure's `story.txt` and write under the first lines:

```
// Lines that start with // don't show on the page.

A paragraph. Leave an empty line between paragraphs.

# A heading, if you want one

[photo 6152: The caption]

[photo 6152]
```

Photos come from `/photos/journal/FOLDER/` as `NAME-1600.jpg`. They are not in this repo.

The night trail behind the front page (Blender as a Python module):

```bash
python tools/blender/trail_night.py journal/night-wide.jpg 1920 1080 64
python tools/blender/trail_night.py journal/night-tall.jpg 1080 1920 64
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
