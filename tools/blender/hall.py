# The concert hall for /music: a dark hall with a deep blue curtain, columns of amber lanterns, a big Mughal-style carpet
# and the screen. Rendered in Cycles:
#   base.jpg     the room from the seat, screen dark
#   spill.jpg    only the light the screen throws into the room (the page tints it by the video's colour and adds it)
#   floor.jpg, curtain.jpg, lantern.png     the same room in flat pieces (from straight above, from straight in front, and one
#                lantern), which the page uses to fly the view down from above into the seat
#   room.json    where the screen, the lanterns, the pieces and the seat are, in metres
# Run:  python rug.py;  python hall.py OUTDIR [WIDTH] [SAMPLES];  python hall_glow.py OUTDIR
import bpy, bmesh, math, sys, os, json, time, random
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from room_defs import L, mat, floor_material
TEX = os.environ.get('TEX', '/tmp/baithak-textures')

OUT = sys.argv[1]; WIDTH = int(sys.argv[2]) if len(sys.argv) > 2 else 1920; SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 256
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); scn = bpy.context.scene
H, Y1 = 3.4, 3.3        # the height the lights hang from, and the curtain

def box(name, x0, x1, y0, y1, z0, z1, m):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); ob.location = ((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)
    ob.data.materials.append(m); return ob

# ---------- materials ----------
floorm = floor_material('timber', '#0E0B0A')                 # near-black boards
def plain(name, hexc, rough=.8, metal=0, sheen=0):
    m, n, l, p = mat(name); p.inputs['Base Color'].default_value = L(hexc); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if sheen: p.inputs['Sheen Weight'].default_value = sheen
    return m
def carpet(img, w, d, yc, z0, thick, ripple, value):     # a rug from rug.py: pile, thickness, a faint ripple, and a fringe at both ends
    N = 90; random.seed(4)
    zz = lambda x, y: z0 + .001 + thick + ripple * math.sin(x * 3.1 + 1.3 * math.sin(y * 1.7)) * math.cos(y * 2.3 + .6)
    v = [(x, y + yc, zz(x, y)) for y in np.linspace(-d/2, d/2, N) for x in np.linspace(-w/2, w/2, N)]
    f = [(j*N + i, j*N + i + 1, (j+1)*N + i + 1, (j+1)*N + i) for j in range(N - 1) for i in range(N - 1)]
    me = bpy.data.meshes.new('carpet'); me.from_pydata(v, [], f); uv = me.uv_layers.new()
    for lp in me.loops: x, y, _ = v[lp.vertex_index]; uv.data[lp.index].uv = (x / w + .5, (y - yc) / d + .5)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new('carpet', me); scn.collection.objects.link(ob); s = ob.modifiers.new('s', 'SOLIDIFY'); s.thickness = thick; s.offset = -1
    m, n, l, p = mat('carpet wool'); t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(TEX, img)); t.extension = 'EXTEND'
    hs = n.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = value; hs.inputs['Saturation'].default_value = .86; hs.inputs['Hue'].default_value = .492
    l.new(t.outputs[0], hs.inputs['Color']); l.new(hs.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .93; p.inputs['Specular IOR Level'].default_value = .2; p.inputs['Sheen Weight'].default_value = .12; p.inputs['Sheen Roughness'].default_value = .45
    tc = n.new('ShaderNodeTexCoord'); wv = n.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 95; wv.inputs['Distortion'].default_value = .6
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 260; l.new(tc.outputs['Object'], wv.inputs['Vector']); l.new(tc.outputs['Object'], nz.inputs['Vector'])
    ad = n.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .35; l.new(wv.outputs['Fac'], ad.inputs[0]); l.new(nz.outputs['Fac'], ad.inputs[2])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .45; bp.inputs['Distance'].default_value = .0025; l.new(ad.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], p.inputs['Normal'])
    me.materials.append(m)
    cu = bpy.data.curves.new('fringe', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0021; cu.bevel_resolution = 1
    for e in (-1, 1):
        x = -w/2 + .006
        while x < w/2:
            a, q = random.gauss(0, .22), random.uniform(.055, .085); sp = cu.splines.new('POLY'); sp.points.add(4)
            for k, pt in enumerate(sp.points): g = k / 4; pt.co = (x + math.sin(a) * q * g + random.gauss(0, .0012), yc + e * (d/2 + q * g * math.cos(a) - .002), z0 + .0075 * (1 - g) ** 1.5 + .0026, 1)
            x += random.uniform(.0062, .0095)
    cu.materials.append(plain('fringe', '#CDBE9C', .9)); fo = bpy.data.objects.new('fringe', cu); scn.collection.objects.link(fo)
screenm, n, l, _ = mat('screen'); em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (.02, .02, .02, 1); em.inputs['Strength'].default_value = 1
l.new(em.outputs['Emission'], n['Material Output'].inputs['Surface'])


# ---------- the hall ----------
box('floor', -9, 9, -9, Y1 + .3, -.2, 0, floorm)
def drape():                                                # the curtain: soft uneven folds, 9.6 m wide
    n, w = 1400, 9.6; v, f = [], []
    for i in range(n + 1):
        x = -w/2 + w * i / n; y = Y1 - .03 - .055 * (math.sin(x*21 + 1.3*math.sin(x*2.3))*.5 + .5) - .02*math.sin(x*47 + 2*math.sin(x*3.1))
        v += [(x, y + .02, 0), (x, y, H + 2)]
        if i: a = 2*i; f.append((a - 2, a, a + 1, a - 1))
    me = bpy.data.meshes.new('drape'); me.from_pydata(v, [], f)
    for p in me.polygons: p.use_smooth = True
    me.materials.append(plain('drape', '#59627F', .9)); scn.collection.objects.link(bpy.data.objects.new('drape', me))
drape()
SW, SZ, YS, FR = 4.7, .40, Y1 - .20, .07; SH = SW * 9 / 16  # the screen: width, bottom edge, front face, frame
box('frame', -SW/2 - FR, SW/2 + FR, YS + .01, YS + .07, SZ - FR, SZ + SH + FR, plain('frame', '#0B0908', .6))
box('screen', -SW/2, SW/2, YS, YS + .01, SZ, SZ + SH, screenm)
CARPET = (6.6, 5.9, Y1 - .5 - 2.95)                         # width, depth, middle
carpet('rug.png', *CARPET, 0, .0115, .0011, .46)

# the lanterns: three columns each side, a glowing ball in a brass cage
glow, n, l, _ = mat('glow'); e = n.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (1, .27, .045, 1); e.inputs['Strength'].default_value = 1.5
l.new(e.outputs['Emission'], n['Material Output'].inputs['Surface'])
cage = plain('cage', '#6B4A22', .45); LANTERNS = []; LR = .115
def lantern(x, y, z):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=LR * .62, location=(x, y, z), segments=32, ring_count=16); b = bpy.context.object; b.name = 'glow'; b.data.materials.append(glow)
    for p in b.data.polygons: p.use_smooth = True
    bpy.ops.mesh.primitive_uv_sphere_add(radius=LR, location=(x, y, z), segments=8, ring_count=5); k = bpy.context.object; k.name = 'cage'; k.scale.z = 1.12
    k.data.materials.append(cage); w = k.modifiers.new('w', 'WIREFRAME'); w.thickness = LR * .09
for sx in (-1, 1):
    for x, z0, k in ((2.95, .35, 7), (3.62, .55, 6), (4.29, .35, 7)):
        box('rod', sx*x - .008, sx*x + .008, 2.492, 2.508, 0, H + 2, cage)
        for i in range(k): LANTERNS.append((sx * x, 2.5, z0 + i * .42)); lantern(*LANTERNS[-1])

# ---------- light ----------
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True; world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
def light(kind, at, to, energy, color, size, size_y=None, angle=None, room=True):
    d = bpy.data.lights.new('light', kind); o = bpy.data.objects.new('light', d); scn.collection.objects.link(o); d.energy = energy; d.color = color
    if kind == 'AREA': d.shape = 'RECTANGLE'; d.size = size; d.size_y = size_y; d.spread = math.radians(angle or 180)
    else: d.shadow_soft_size = size; d.spot_size = math.radians(angle); d.spot_blend = 1
    o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o['room'] = room; return o
BLUE, WARM = (.10, .22, 1), (1, .84, .66)
for y, z, en, tz in ((Y1 - .8, .1, 11.4, 1.6), (Y1 - 1.0, H + 1.2, 5.7, 1.4), (Y1 - .75, .05, 2.4, .12)):     # a low blue wash on the curtain, down to the floor
    light('AREA', (0, y, z), (0, Y1, tz), en, BLUE, 8.6, .12, 110)
light('SPOT', (0, .55, H + .9), (0, .5, 0), 520, WARM, .06, angle=58)         # a warm pool on the carpet
light('SPOT', (0, -1.4, H), (0, -.3, 0), 200, WARM, .06, angle=110)
light('AREA', (0, YS - .02, SZ + SH/2), (0, 0, SZ + SH/2), 260, (1, 1, 1), SW, SH, room=False)                # the screen's own light (only for the spill)

# ---------- render ----------
r = scn.render; r.engine = 'CYCLES'; c = scn.cycles; c.samples = SAMPLES; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 8; c.diffuse_bounces = 5; c.caustics_reflective = c.caustics_refractive = False
r.image_settings.quality = 95
def shoot(name, w, h, samples=None, filmic=True, fmt='JPEG'):
    r.resolution_x, r.resolution_y = w, h; c.samples = samples or SAMPLES; r.image_settings.file_format = fmt
    scn.view_settings.view_transform = 'AgX' if filmic else 'Standard'; scn.view_settings.look = 'AgX - Punchy' if filmic else 'None'; scn.view_settings.exposure = .25 if filmic else 0
    r.filepath = f'{OUT}/{name}'; bpy.ops.render.render(write_still=True)
def show(*names):                                           # which things the camera sees (they still light and shade the rest)
    for o in scn.objects:
        if o.type != 'LIGHT': o.visible_camera = not names or o.name.startswith(names)
def use(room):
    for o in scn.objects:
        if o.type == 'LIGHT': o.hide_render = bool(o['room']) != room
        elif o.name.startswith(('glow', 'screen', 'cage', 'rod')): o.hide_render = not room        # the lanterns only glow; the screen doesn't pick them out
def camera(at, to, lens=None, ortho=None):
    d = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', d); scn.collection.objects.link(o); o.location = at; scn.camera = o
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    if ortho: d.type = 'ORTHO'; d.ortho_scale = ortho
    else: d.lens = lens; d.sensor_width = 36
    return o
SEAT, LOOK, LENS = (.3, -3.05, 1.1), (0, Y1, 1.34), 17      # sitting on the carpet near the back
FLOOR = (-5.5, 5.5, -5.2, 3.3); CURTAIN = (-4.8, 4.8, 0, 5.4)          # what the flat pieces cover: x0,x1,y0,y1 and x0,x1,z0,z1
from bpy_extras.object_utils import world_to_camera_view
HEIGHT = WIDTH * 9 // 16; r.resolution_x, r.resolution_y = WIDTH, HEIGHT; seat = camera(SEAT, LOOK, LENS); bpy.context.view_layer.update()
uv = lambda p: (lambda v: [round(v.x, 5), round(1 - v.y, 5)])(world_to_camera_view(scn, seat, Vector(p)))     # 0..1 from the top left
quad = [(-SW/2, YS, SZ), (SW/2, YS, SZ), (SW/2, YS, SZ + SH), (-SW/2, YS, SZ + SH)]
json.dump(dict(width=WIDTH, height=HEIGHT, screen=[uv(p) for p in quad], version=int(time.time()), note='screen corners: bottom-left, bottom-right, top-right, top-left',
               room=dict(seat=SEAT, look=LOOK, lens=LENS / 36, quad=quad, frame=FR, floor=FLOOR, curtain=[*CURTAIN, Y1 - .07], lanterns=LANTERNS, lantern=LR)),
          open(f'{OUT}/room.json', 'w'), indent=1)
ONLY = os.environ.get('ONLY', 'pieces,base,spill').split(',')
if 'pieces' in ONLY:
    use(True); q = max(32, SAMPLES // 2)
    show('floor', 'carpet', 'fringe'); camera((0, (FLOOR[2] + FLOOR[3])/2, 20), (0, (FLOOR[2] + FLOOR[3])/2, 0), ortho=11); shoot('floor.jpg', 2200, 1700, q)
    show('drape'); camera((0, -20, 2.7), (0, 0, 2.7), ortho=9.6); shoot('curtain.jpg', 1600, 900, q)
    x, y, z = LANTERNS[3]; show('glow', 'cage'); o = camera((x, y - 1, z), (x, y, z), ortho=.4); shoot('lantern.png', 240, 240, 64, fmt='PNG')
if 'base' in ONLY: use(True); show(); scn.camera = seat; shoot('base.jpg', WIDTH, HEIGHT)
if 'spill' in ONLY: use(False); show(); scn.camera = seat; shoot('spill.jpg', WIDTH // 2, HEIGHT // 2, filmic=False)
