# The home page: an adobe courtyard at dusk with a lit doorway for each part of the site. Rendered once in Cycles.
# Run:  PHOTO=bison.jpg ROOM=door.jpg JOURNAL=ride.jpg python courtyard.py OUTDIR wide|tall [WIDTH] [SAMPLES]
#   wide (16:9) for computers; tall (9:16) for phones, with a longer lens and no signs (the page writes the names there).
#   PHOTO hangs in the gallery doorway, ROOM is the music room seen through its door:
#   ONLY=door SCREEN=frame.jpg PORTRAIT=painting.jpg python music_room.py DIR 1050;  python music_room_mix.py DIR   (writes DIR/door.jpg)
#   None of them is kept in git.
# Writes OUTDIR/courtyard-SHAPE.jpg and .json (where the doors and the flames land in the picture).
import bpy, bmesh, math, sys, os, json
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_defs import L, mat, wall_material
OUT, SHAPE = sys.argv[1], sys.argv[2]; TALL = SHAPE == 'tall'
WIDTH = int(sys.argv[3]) if len(sys.argv) > 3 else (1080 if TALL else 1920); SAMPLES = int(sys.argv[4]) if len(sys.argv) > 4 else 64
PHOTO, ROOM = os.environ['PHOTO'], os.environ['ROOM']; os.makedirs(OUT, exist_ok=True); FLAMES = []
bpy.ops.wm.read_factory_settings(use_empty=True); scn = bpy.context.scene
YB, T, HW, WX = 5.0, .55, 4.1, 6.6                      # back wall's face, wall thickness, wall height, half width
DOORS = [(-3.75, 'Gallery'), (0, 'Music'), (3.75, 'Adventure Journal')]; AW, AH = 1.95, 2.85
def link(name, me, m):
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); ob.data.materials.append(m); return ob
def box(name, x0, x1, y0, y1, z0, z1, m, r=0):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Diagonal((x1-x0, y1-y0, z1-z0, 1))); ob = link(name, me, m); ob.location = ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)
    if r:
        b = ob.modifiers.new('b', 'BEVEL'); b.width = r; b.segments = 5
        for p in ob.data.polygons: p.use_smooth = True
    return ob
def plain(name, hexc, rough=.8, metal=0, sheen=0):
    m, n, l, p = mat(name); p.inputs['Base Color'].default_value = L(hexc); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if sheen: p.inputs['Sheen Weight'].default_value = sheen
    return m
def emit(name, col, s):
    m, n, l, _ = mat(name); e = n.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = s
    l.new(e.outputs[0], n['Material Output'].inputs['Surface']); return m
def picture(name, path, s):
    m, n, l, _ = mat(name); t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); e = n.new('ShaderNodeEmission'); e.inputs['Strength'].default_value = s
    l.new(t.outputs['Color'], e.inputs['Color']); l.new(e.outputs[0], n['Material Output'].inputs['Surface']); return m
def plane(name, x, y, z, w, h, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.name = name; o.scale = (w, h, 1); o.data.materials.append(m); return o
def lamp(kind, loc, e, col, size=.1, rot=None, sy=None):
    bpy.ops.object.light_add(type=kind, location=loc); o = bpy.context.object; o.data.energy = e; o.data.color = col
    if kind == 'AREA':
        o.data.size = size
        if sy: o.data.shape = 'RECTANGLE'; o.data.size_y = sy
    else: o.data.shadow_soft_size = size
    if rot: o.rotation_euler = rot
    return o
adobe = wall_material('adobe', '#A8744E'); adobe_in = wall_material('adobe', '#A47C5B'); white = plain('gallery white', '#E9E6E0', .9)
teak = plain('teak', '#2E1A0F', .6); brass = plain('brass', '#B8893A', .3, 1); cloth = plain('cloth', '#EEE8DC', .9, sheen=.4); maroon = plain('maroon', '#5E1219', .85, sheen=.5)
clay = plain('clay', '#7A3E1E', .9); flame = emit('flame', (1, .62, .25), 40)
# paving: big worn sandstone slabs
stone, n, l, p = mat('paving'); tc = n.new('ShaderNodeTexCoord'); br = n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1
br.inputs['Brick Width'].default_value = 1.1; br.inputs['Row Height'].default_value = .7; br.inputs['Mortar Size'].default_value = .012; br.inputs['Mortar Smooth'].default_value = .4
br.inputs['Color1'].default_value = L('#7E624B'); br.inputs['Color2'].default_value = L('#6A513E'); br.inputs['Mortar'].default_value = L('#2C2019')
nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 10
for t in (br, nz): l.new(tc.outputs['Object'], t.inputs['Vector'])
mx = n.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs['Fac'].default_value = .55; l.new(br.outputs['Color'], mx.inputs['Color1']); l.new(nz.outputs['Fac'], mx.inputs['Color2'])
l.new(mx.outputs[0], p.inputs['Base Color']); rr = n.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .32; rr.inputs['To Max'].default_value = .75; l.new(nz.outputs['Fac'], rr.inputs['Value']); l.new(rr.outputs[0], p.inputs['Roughness'])
b1 = n.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = .25; b1.inputs['Distance'].default_value = .01; l.new(nz.outputs['Fac'], b1.inputs['Height'])
b2 = n.new('ShaderNodeBump'); b2.invert = True; b2.inputs['Strength'].default_value = .6; b2.inputs['Distance'].default_value = .012; l.new(br.outputs['Fac'], b2.inputs['Height']); l.new(b1.outputs[0], b2.inputs['Normal']); l.new(b2.outputs[0], p.inputs['Normal'])
# ---------- the back wall, one sheet with three arches and two niches cut out, edges rounded by hand ----------
def arch(cx, z0, w, h):                                  # outline, anticlockwise: straight sides, a round head
    r = w/2; pts = [(cx - r, z0), (cx + r, z0)]
    return pts + [(cx + r*math.cos(a), z0 + h - r + r*math.sin(a)) for a in [math.pi*k/28 for k in range(29)]]
cu = bpy.data.curves.new('wall', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = T/2 - .05; cu.bevel_depth = .05; cu.bevel_resolution = 4
NICHES = [-1.875, 1.875]
top = [(x, HW + .05*math.sin(x*1.3) + .03*math.sin(x*3.1 + 1)) for x in [WX + .6 - k*(2*WX + 1.2)/60 for k in range(61)]]
for pts in [[(-WX - .6, -.2), (WX + .6, -.2)] + top] + [arch(x, -.1, AW, AH + .1) for x, _ in DOORS] + [arch(x, 1.25, .5, .8) for x in NICHES]:
    s = cu.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True
    for q, (x, z) in zip(s.points, pts): q.co = (x, z, 0, 1)
ob = bpy.data.objects.new('wall', cu); scn.collection.objects.link(ob); ob.rotation_euler = (math.radians(90), 0, 0); ob.location = (0, YB + T/2, 0)
bpy.context.view_layer.objects.active = ob; ob.select_set(True); bpy.ops.object.convert(target='MESH'); ob = bpy.context.object; ob.data.materials.clear(); ob.data.materials.append(adobe); ob.select_set(False)
for x in NICHES: box('niche_back', x - .35, x + .35, YB + .32, YB + .5, 1.1, 2.2, adobe)
for s in (-1, 1):                                        # side walls, and a low adobe bench along each
    box('side', *sorted((s*WX, s*(WX + .6))), -9, YB + .3, -.2, HW, adobe, .12)
    box('bench', *sorted((s*(WX - .55), s*(WX + .1))), -4, YB - .6, -.1, .42, adobe, .1)
for k in range(13):                                      # the roof beams' ends, through the wall
    x = -5.7 + k*.95; bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=.085, depth=.9, location=(x, YB - .1, 3.72), rotation=(math.radians(90), 0, 0)); o = bpy.context.object; o.data.materials.append(teak); bpy.ops.object.shade_smooth()
# ---------- floor with a sunken pool ----------
PX, P0, P1 = 1.9, -.6, 2.5
for a in ((-WX - .6, -PX, -12, YB + .6), (PX, WX + .6, -12, YB + .6), (-PX, PX, -12, P0), (-PX, PX, P1, YB + .6)): 
    me = bpy.data.meshes.new('floor'); me.from_pydata([(a[0], a[2], 0), (a[1], a[2], 0), (a[1], a[3], 0), (a[0], a[3], 0)], [], [(0, 1, 2, 3)]); link('floor', me, stone)
rim = plain('rim', '#8C7057', .6)
for a in ((-PX - .16, PX + .16, P0 - .16, P0), (-PX - .16, PX + .16, P1, P1 + .16), (-PX - .16, -PX, P0, P1), (PX, PX + .16, P0, P1)): box('rim', *a, -.5, .07, rim, .02)
water, n, l, p = mat('water'); p.inputs['Base Color'].default_value = (.004, .007, .01, 1); p.inputs['Roughness'].default_value = .02; p.inputs['IOR'].default_value = 1.33; p.inputs['Specular IOR Level'].default_value = 1
w = n.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 3.5; b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .05; b.inputs['Distance'].default_value = .02; l.new(w.outputs['Fac'], b.inputs['Height']); l.new(b.outputs[0], p.inputs['Normal'])
me = bpy.data.meshes.new('water'); me.from_pydata([(-PX, P0, -.02), (PX, P0, -.02), (PX, P1, -.02), (-PX, P1, -.02)], [], [(0, 1, 2, 3)]); link('water', me, water)
def diya(x, y, z, e=5):
    FLAMES.append((x, y, z + .08))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.06, location=(x, y, z + .025)); d = bpy.context.object; d.scale.z = .45; d.data.materials.append(clay)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.014, location=(x, y, z + .08)); f = bpy.context.object; f.scale.z = 2.3; f.data.materials.append(flame)
    lamp('POINT', (x, y - .02, z + .13), e, (1, .6, .28), .02)
for x in NICHES: diya(x, YB + .16, 1.26, 9)
for x in (-1.98, 1.98):
    for y in (-.3, .65, 1.6, 2.4): diya(x, y, .07, 3.5)
# ---------- through the doors ----------
YR = YB + T
x = -5.35                                                # the gallery, set to the left so that it is seen square through its door: white, bright, one print on the far wall
box('g_floor', x - 1.8, x + 3.0, YR - .1, YR + 4.5, -.1, .001, plain('g floor', '#8D8780', .35)); box('g_back', x - 1.8, x + 3.0, YR + 4.5, YR + 4.6, 0, 3.6, white)
box('g_l', x - 1.9, x - 1.8, YR, YR + 4.6, 0, 3.6, white); box('g_r', x + 3.0, x + 3.1, YR, YR + 4.6, 0, 3.6, white); box('g_c', x - 1.9, x + 3.1, YR, YR + 4.6, 3.6, 3.7, white)
ph = bpy.data.images.load(PHOTO); a = ph.size[0]/ph.size[1]; pw = 2.1
box('print_back', x - pw/2 + .03, x + pw/2 - .03, YR + 4.44, YR + 4.5, 1.55 - pw/a/2 + .03, 1.55 + pw/a/2 - .03, teak); plane('print', x, YR + 4.43, 1.55, pw, pw/a, picture('photo', PHOTO, 1.5))
lamp('AREA', (x, YR + 2.2, 3.5), 95, (1, .97, .92), 2.6)
# the music room (music_room.py): its picture just behind the doorway, 2.1 x 3 m, which also lights the threshold and shows in the pool
plane('music', 0, YR + .01, 1.45, 2.1, 3.0, picture('music room', ROOM, float(os.environ.get('GLOW', 1.4))))
lamp('AREA', (0, YB + T/2, AH - .3), 9, (1, .74, .5), .7, None, .3).visible_camera = False      # a little warmth on the threshold
# the adventure journal: two riders on a gravel road (JOURNAL, a photograph cropped 2 x 3) just behind the doorway
plane('journal', 3.86, YR + .01, 1.5, 2.12, 3.18, picture('ride', os.environ['JOURNAL'], .85))
# ---------- signs ----------
font = bpy.data.fonts.load('/usr/share/fonts/truetype/google-fonts/ofl/gelasio/Gelasio-Italic[wght].ttf'); ink = emit('sign', (1, .86, .66), 1.5)
for x, t in ([] if TALL else DOORS):
    c = bpy.data.curves.new(t, 'FONT'); c.body = t; c.font = font; c.size = .36; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .012
    o = bpy.data.objects.new(t, c); scn.collection.objects.link(o); o.location = (x, YB - .03, 3.2); o.rotation_euler = (math.radians(90), 0, 0); c.materials.append(ink)
# ---------- dusk ----------
wd = bpy.data.worlds.new('w'); scn.world = wd; wd.use_nodes = True; n, l = wd.node_tree.nodes, wd.node_tree.links
tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); rp = n.new('ShaderNodeValToRGB'); l.new(tc.outputs['Generated'], sp.inputs[0]); l.new(sp.outputs['Z'], rp.inputs[0])
e = rp.color_ramp.elements; e[0].position = 0; e[0].color = L('#F0A06A'); e[1].position = .75; e[1].color = L('#1C3060')
for q, c in ((.07, '#E08A72'), (.2, '#93688A'), (.38, '#40528A')): k = e.new(q); k.color = L(c)
l.new(rp.outputs[0], n['Background'].inputs[0]); n['Background'].inputs['Strength'].default_value = 1.15
lamp('AREA', (0, -6, 6), 230, (.55, .65, 1), 8, (math.radians(35), 0, 0))
# ---------- camera ----------
bpy.ops.object.camera_add(location=(0, -5.6, 1.55)); cam = bpy.context.object; scn.camera = cam; cam.rotation_euler = (math.radians(91.5), 0, 0); cam.data.lens = 28 if TALL else 24; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'
r = scn.render; r.resolution_x = WIDTH; r.resolution_y = WIDTH*16//9 if TALL else WIDTH*9//16; r.engine = 'CYCLES'; c = scn.cycles; c.samples = SAMPLES; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 7; c.diffuse_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 6
scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Punchy'; scn.view_settings.exposure = float(os.environ.get('EXP', .5))
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; r.filepath = f'{OUT}/courtyard-{SHAPE}.jpg'
from bpy_extras.object_utils import world_to_camera_view
bpy.context.view_layer.update()
def px(*p): v = world_to_camera_view(scn, cam, Vector(p)); return [round(v.x, 4), round(1 - v.y, 4)]
import time
json.dump(dict(width=r.resolution_x, height=r.resolution_y, version=int(time.time()),
    doors=[dict(name=t, tl=px(x - AW/2, YB, AH), br=px(x + AW/2, YB, 0)) for x, t in DOORS],       # each doorway's box, 0..1 from the top left
    flames=[px(*f) + [round(1/(f[1] + 5.6), 3)] for f in FLAMES if f[1] < YB + .3]), open(f'{OUT}/courtyard-{SHAPE}.json', 'w'), indent=1)
bpy.ops.render.render(write_still=True); print('done')
