# The music room: a dark room with a carpet, a deep blue curtain behind the screen, and an alcove in each side wall, one with
# Rohit's swarmandal and one with his tanpura. Rendered in Cycles in linear light, one file per group of lights:
#   room     the alcoves' hidden lights and the soft light on the carpet
#   unlit    the same without the lamps in the alcoves, for the arrival
#   back     the blue light on the curtain
#   video    the light a white screen would throw into the room
#   floor, curtain     the floor from straight above and the curtain from straight in front (for the flight down into the seat)
#   door     only with ONLY=door SCREEN=frame.jpg: the room as seen through its doorway in the courtyard (door.jpg, for courtyard.py)
#   with, alpha   only with ONLY=alcove and WIDTH 7680: an alcove in close-up, and its instrument's outline (alcove.webp, tanpura.webp; with SIDE=left alcove-left.webp, swarmandal.webp)
#   room.json     where the screen, the walls and the seat are, in metres
# Run:  python tanpura_inlay.py;  python rug.py;  python swarmandal_top.py;  python music_room.py OUTDIR [WIDTH] [SAMPLES];  python music_room_mix.py OUTDIR
import bpy, bmesh, math, sys, os, json, time, random
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from room_defs import L, mat, floor_material
TEX = os.environ.get('TEX', '/tmp/baithak-textures')

OUT = sys.argv[1]; WIDTH = int(sys.argv[2]) if len(sys.argv) > 2 else 1920; SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 256
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); scn = bpy.context.scene
ONLY = os.environ.get('ONLY', 'room,unlit,back,floor,curtain,video').split(','); RISE = 10 if 'door' in ONLY else 5.6      # how high the walls and the curtain go: a doorway shows more of them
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



# ---------- the room ----------
import tanpura
SW, SZ = 4.5, .55; SH = SW * 9 / 16; YS = Y1 - .32          # the screen: width, bottom edge, front face
CORNER, LEN, ALONG = 3.2, 2.9, .85                          # side walls: where they start, their length, the alcove's place along them
HW, SPRING, DEEP = .54, 2.66, .40                           # alcove: half width, where the arch begins, depth (from the screen's bottom edge to its top)
def link(name, data, m=None, smooth=False):
    if m: data.materials.append(m)
    if smooth: [setattr(p, 'use_smooth', True) for p in data.polygons]
    o = bpy.data.objects.new(name, data); scn.collection.objects.link(o); return o
def plaster(m, scale, dist, strength):                      # a little unevenness
    n, l = m.node_tree.nodes, m.node_tree.links; p = [k for k in n if k.type == 'BSDF_PRINCIPLED'][0]; tc = n.new('ShaderNodeTexCoord'); z = n.new('ShaderNodeTexNoise')
    z.inputs['Scale'].default_value = scale; z.inputs['Detail'].default_value = 6; b = n.new('ShaderNodeBump'); b.inputs['Distance'].default_value = dist; b.inputs['Strength'].default_value = strength
    l.new(tc.outputs['Object'], z.inputs['Vector']); l.new(z.outputs['Fac'], b.inputs['Height']); l.new(b.outputs[0], p.inputs['Normal']); return p
box('floor', -9, 9, -9, Y1 + .3, -.2, 0, floorm)
box('screen', -SW/2, SW/2, YS, YS + .05, SZ, SZ + SH, screenm)
carpet('rug.png', 6.6, 5.9, Y1 - .5 - 2.95, 0, .0115, .0011, .46)
clothm = plain('cloth', '#707070', .95); clothp = plaster(clothm, 60, .001, .2); clothp.inputs['Specular IOR Level'].default_value = 0
def drape():                                                # soft uneven folds, only between the side walls
    n, w = 1500, 6.42; v, f = [], []
    for i in range(n + 1):
        x = -w/2 + w * i / n; y = Y1 - .02 - .075 * (math.sin(x*17 + 1.5*math.sin(x*1.9))*.5 + .5) - .022*math.sin(x*41 + 2*math.sin(x*2.7))
        v += [(x, y + .02, 0), (x + .012*math.sin(x*9), y, RISE)]
        if i: a = 2*i; f.append((a - 2, a, a + 1, a - 1))
    me = bpy.data.meshes.new('drape'); me.from_pydata(v, [], f); link('drape', me, clothm, True)
drape()

# ---------- the alcoves ----------
def arch(hw, z0, spring, top, n=7, k=.30, m=14):            # a cusped arch, as a list of points
    P = []
    for t in np.linspace(0, 1, n + 1): a = math.pi * (1 - t); u = math.cos(a); v = math.sin(a) ** .85; P.append((hw * u, spring + (top - spring) * (v * .80 + .20 * max(0, 1 - abs(u) * 2.2))))
    o = [(-hw, z0), (-hw, spring)]
    for p, q in zip(P, P[1:]):
        d = (q[0] - p[0], q[1] - p[1]); L = math.hypot(*d); nx, nz, g = -d[1]/L, d[0]/L, L * k
        a, b = (p[0] + nx*g + d[0]*.08, p[1] + nz*g + d[1]*.08), (q[0] + nx*g - d[0]*.08, q[1] + nz*g - d[1]*.08)
        for t in np.linspace(0, 1, m + 1)[1:]: o.append(tuple((1-t)**3*p[i] + 3*(1-t)**2*t*a[i] + 3*(1-t)*t*t*b[i] + t**3*q[i] for i in (0, 1)))
    return o + [(hw, z0)]
def curve(name, polys, M, m, tube=0):                       # flat shapes (later ones are holes), or outlines with a round section
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D' if tube else '2D'; cu.bevel_depth = tube; cu.bevel_resolution = 3
    if not tube: cu.fill_mode = 'FRONT'
    for P in polys:
        s = cu.splines.new('POLY'); s.points.add(len(P) - 1); s.use_cyclic_u = True
        for q, p in zip(s.points, P): q.co = (p[0], p[1], 0, 1)
    link(name, cu, m).matrix_world = M
wallm = plain('wall', '#59564F', .95); plaster(wallm, 9, .004, .35).inputs['Base Color'].default_value = (.10, .095, .10, 1)
inside = plain('alcove', '#8F7358', .92); plaster(inside, 11, .006, .4)
TOP = SZ + SH; A = arch(HW, SZ, SPRING, TOP); IN = {}; r2 = math.sqrt(.5); WALLS = {}
def on(M, name, x0, x1, z0, z1, d0, d1, m): o = box(name, x0, x1, z0, z1, d0, d1, m); o.matrix_world = M @ o.matrix_basis; return o
for sx in (-1, 1):
    u = Vector((sx*r2, -r2, 0)); w = Vector((sx*r2, r2, 0)); o = Vector((sx*CORNER, Y1, 0)) + u * ALONG
    M = IN[sx] = Matrix(((u.x*sx, 0, -w.x, o.x), (u.y*sx, 0, -w.y, o.y), (0, 1, 0, 0), (0, 0, 0, 1)))       # x along the wall, y up, z out into the room
    a, b = (-ALONG, LEN - ALONG) if sx > 0 else (ALONG - LEN, ALONG)
    WALLS[sx] = [tuple(M @ Vector(p)) for p in ((a, 0, 0), (b, 0, 0), (b, RISE, 0), (a, RISE, 0))]
    curve('wall', [[(a, 0), (b, 0), (b, RISE), (a, RISE)], A], M, wallm)
    n = len(A); me = bpy.data.meshes.new('jamb'); me.from_pydata([tuple(M @ Vector((*p, d))) for d in (0, -DEEP) for p in A], [], [(i, (i+1) % n, (i+1) % n + n, i + n) for i in range(n)]); link('jamb', me, inside)
    curve('alcove_back', [A], M @ Matrix.Translation((0, 0, -DEEP)), inside)
    curve('moulding', [arch(HW + g, SZ - g, SPRING, TOP + g*1.05) for g in (0, .055)], M, wallm, .013)
    on(M, 'ledge', -HW - .07, HW + .07, SZ - .07, SZ, -.02, .17, inside)
def matt(parts, values):                                    # a quieter finish, so nothing glints
    for nt in {s.material.node_tree for o in parts for s in o.material_slots if s.material and s.material.use_nodes}:
        for p in [p for p in nt.nodes if p.type == 'BSDF_PRINCIPLED']:
            for name, v in values:
                for q in list(p.inputs[name].links): nt.links.remove(q)
                p.inputs[name].default_value = v
lowest = lambda parts: min((o.matrix_world @ Vector(c)).z for o in parts if o.type == 'MESH' for c in o.bound_box)
# the swarmandal, on the left, leaning against the back wall
import swarmandal
POSE = dict(upright=(.505, 8, 0, 0), tilted=(.54, 9, 13, 0), stand=(.50, 8, 0, .15))[os.environ.get('POSE', 'upright')]      # height in screens, lean back, tilt to the side, height of the stand
before = set(scn.objects); k = SH * POSE[0] / (900 * swarmandal.U); at = IN[-1] @ Vector((.10 if POSE[2] else .03, 0, -.13))
root = swarmandal.add(scn, at, yaw=math.radians(45), lean=POSE[1], roll=-POSE[2], scale=k); bpy.context.view_layer.update(); harp = set(scn.objects) - before
root.location.z += SZ + POSE[3] + .004 - lowest(harp); matt(harp, (('Coat Weight', 0), ('Specular IOR Level', .25)))
if POSE[3]: teak = plain('stand', '#2C160C', .6); b = on(IN[-1], 'stand', -.34, .34, SZ, SZ + POSE[3] - .012, -DEEP + .04, -.03, teak).modifiers.new('b', 'BEVEL'); b.width = .012; b.segments = 3; on(IN[-1], 'lip', -.36, .36, SZ + POSE[3] - .014, SZ + POSE[3], -DEEP + .03, -.02, teak)
# the tanpura, on the right, with a matt finish so nothing glints
before = set(scn.objects); root = tanpura.add(scn, (0, 0, 0), platform=False); bpy.context.view_layer.update(); parts = set(scn.objects) - before
z = [(o.matrix_world @ Vector(c)).z for o in parts if o.type == 'MESH' for c in o.bound_box]; k = SH * .70 / (max(z) - min(z)); at = IN[1] @ Vector((0, SZ, -DEEP * .52))
root.scale = (root.scale[0] * k,) * 3; root.rotation_euler.z += math.radians(-45); root.location = (at.x, at.y, SZ - min(z) * k + .004)
matt(parts, (('Roughness', .75), ('Coat Weight', 0), ('Specular IOR Level', .18), ('Metallic', 0)))

# ---------- light ----------
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True; world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
def light(group, kind, at, to, energy, color, size, size_y=None, angle=180):
    d = bpy.data.lights.new('light', kind); o = link('light', d); d.energy = energy; d.color = L(color)[:3]
    if kind == 'AREA': d.shape = 'RECTANGLE'; d.size = size; d.size_y = size_y; d.spread = math.radians(angle)
    else: d.shadow_soft_size = size; d.spot_size = math.radians(angle); d.spot_blend = 1
    o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; o['group'] = group
light('room', 'SPOT', (0, .55, 4.3), (0, .5, 0), 234, '#FFD9B0', .06, angle=58)
light('room', 'SPOT', (0, -1.4, 3.4), (0, -.3, 0), 40, '#FFD9B0', .06, angle=110)
for sx in (-1, 1): light('lamp', 'AREA', IN[sx] @ Vector((0, TOP - .13, -.06)), IN[sx] @ Vector((0, SZ, -.22)), 18.7, '#FFC78E', .42, .10, 150)        # hidden behind the top of the arch
light('lamp', 'AREA', IN[1] @ Vector((0, SZ + 1.0, .75)), IN[1] @ Vector((0, SZ + .25, -.2)), .30, '#FFC78E', .3, .3, 55)                             # a trace on the tanpura's inlay
light('lamp', 'AREA', IN[-1] @ Vector((.1, SZ + 1.5, .8)), IN[-1] @ Vector((0, SZ + .45, -.2)), .55, '#FFC78E', .3, .3, 60)                          # and on the swarmandal's lower half
BLUE, e, yb, cz = '#3C58E8', .16, YS + .10, SZ + SH/2
for z in (SZ + SH - e, SZ + e): light('back', 'AREA', (0, yb, z), (0, Y1, z), 7.8, BLUE, SW - .5, .05)
for x in (-SW/2 + e, SW/2 - e): light('back', 'AREA', (x, yb, cz), (x, Y1, cz), 4.42, BLUE, .05, SH - .4)
light('back', 'AREA', (0, Y1 - .36, .03), (0, Y1 - .05, 1.5), 3.2, BLUE, 6, .05, 140); light('back', 'AREA', (0, Y1 - .42, 5.3), (0, Y1 - .05, 2.4), 14, BLUE, 6, .05, 140)

# ---------- render ----------
r = scn.render; r.engine = 'CYCLES'; c = scn.cycles; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.diffuse_bounces = 4; c.caustics_reflective = c.caustics_refractive = False
c.use_adaptive_sampling = True; c.adaptive_threshold = .03; r.use_persistent_data = True; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'
def shoot(name, w, h, samples):
    r.resolution_x, r.resolution_y = w, h; c.samples = samples; r.filepath = f'{OUT}/{name}.exr'; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(r.filepath); i.colorspace_settings.name = 'Non-Color'; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); bpy.data.images.remove(i); os.remove(r.filepath)
    np.save(f'{OUT}/{name}.npy', a.reshape(h, w, 4)[::-1, :, 2::-1].copy())                 # blue, green, red
def lit(*groups):
    for o in scn.objects:
        if o.type == 'LIGHT': o.hide_render = o['group'] not in groups
    em.inputs['Color'].default_value = (1, 1, 1, 1) if 'video' in groups else (0, 0, 0, 1)
    clothp.inputs['Base Color'].default_value = (.16, .16, .16, 1) if 'back' in groups else (.0015, .0015, .0015, 1)       # only the blue light shows on the curtain
def show(*names):
    for o in scn.objects:
        if o.type != 'LIGHT': o.visible_camera = not names or o.name.startswith(names)
def camera(at, to, lens=None, ortho=None):
    d = bpy.data.cameras.new('cam'); o = link('cam', d); o.location = at; scn.camera = o; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    if ortho: d.type = 'ORTHO'; d.ortho_scale = ortho
    else: d.lens = lens; d.sensor_width = 36
    return o
SEAT, LOOK, LENS = (0, -3.05, 1.34), (0, Y1, 1.34), 17      # on the carpet, straight in front of the screen and looking level, so the screen is a true rectangle
FLOOR, CURTAIN = (-5.5, 5.5, -5.2, 3.3), (-3.2, 3.2, 0, 5.4)
from bpy_extras.object_utils import world_to_camera_view
HEIGHT = WIDTH * 9 // 16; r.resolution_x, r.resolution_y = WIDTH, HEIGHT; seat = camera(SEAT, LOOK, LENS); bpy.context.view_layer.update()
uv = lambda p: (lambda v: [round(v.x, 5), round(1 - v.y, 5)])(world_to_camera_view(scn, seat, Vector(p)))     # 0..1 from the top left
quad = [(-SW/2, YS, SZ), (SW/2, YS, SZ), (SW/2, YS, SZ + SH), (-SW/2, YS, SZ + SH)]
sides = [uv(IN[-1] @ Vector((-HW - .1, SZ, 0)))[0], uv(IN[1] @ Vector((HW + .1, SZ, 0)))[0]]
if not {'door', 'alcove'} & set(ONLY): json.dump(dict(width=WIDTH, height=HEIGHT, screen=[uv(p) for p in quad], sides=sides, version=int(time.time()), note='screen corners: bottom-left, bottom-right, top-right, top-left; sides: the outer edges of the alcoves',
               room=dict(seat=SEAT, look=LOOK, lens=LENS / 36, quad=quad, frame=.015, floor=FLOOR, curtain=[*CURTAIN, Y1 - .07], walls=[WALLS[-1], WALLS[1]])), open(f'{OUT}/room.json', 'w'), indent=1)
for g, *on in (('room', 'room', 'lamp'), ('unlit', 'room'), ('back', 'back')):      # unlit: the lamps in the alcoves still off
    if g in ONLY: lit(*on); show(); scn.camera = seat; shoot(g, WIDTH, HEIGHT, SAMPLES)
if 'floor' in ONLY: lit('room', 'lamp', 'back'); show('floor', 'carpet', 'fringe'); camera((0, (FLOOR[2] + FLOOR[3])/2, 20), (0, (FLOOR[2] + FLOOR[3])/2, 0), ortho=11); shoot('floor', 2200, 1700, max(32, SAMPLES // 2))
if 'curtain' in ONLY: lit('back'); show('drape'); camera((0, -20, 2.7), (0, 0, 2.7), ortho=6.4); shoot('curtain', 1280, 1080, max(32, SAMPLES // 2))
if 'video' in ONLY: lit('video'); show(); scn.camera = seat; shoot('video', WIDTH // 2, HEIGHT // 2, SAMPLES)
if 'door' in ONLY:                                           # from the seat, level with the courtyard's eye: 2.1 x 3 m of doorway, the horizon 1.6 m up it
    w, h = WIDTH, WIDTH * 10 // 7; im = bpy.data.images.load(os.environ['SCREEN']); me = bpy.data.meshes.new('picture'); me.from_pydata([(x, YS - .004, z) for x, _, z in quad], [], [(0, 1, 2, 3)])
    uvl = me.uv_layers.new(); [setattr(uvl.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    pm, n, l, _ = mat('performance'); t = n.new('ShaderNodeTexImage'); t.image = im; e = n.new('ShaderNodeEmission'); l.new(t.outputs[0], e.inputs[0]); e.inputs[1].default_value = .42; l.new(e.outputs[0], n['Material Output'].inputs['Surface']); link('picture', me, pm)
    bpy.data.objects['picture'].visible_diffuse = False                                                     # the curtain keeps to its own light
    high = [o for o in scn.objects if o.type == 'LIGHT' and o.location.z > 5.2]; [bpy.data.objects.remove(o) for o in high]       # no hard edge half way up:
    light('back', 'AREA', (0, Y1 - 1.5, 6.2), (0, Y1, 6.2), 44, BLUE, 5.4, 4.6)                              # a wide soft glow, rising into the arch
    lit('room', 'lamp', 'back'); show(); cam = camera(SEAT, LOOK, LENS / .79); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.shift_y = -.0476; shoot('door', w, h, SAMPLES)
if 'alcove' in ONLY:                                         # part of the seat's view, three times finer; the numbers are CROP and SIZE in music/alcove.js
    left = os.environ.get('SIDE') == 'left'; parts = harp if left else parts; left and open(f'{OUT}/left', 'w').close(); e0, e1 = (.11, .255) if left else (.745, .89)
    r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = e0, e1, 1 - .66, 1 - .215; r.resolution_x, r.resolution_y = WIDTH, HEIGHT
    r.image_settings.color_mode = 'RGBA'; scn.camera = seat
    def part(name, samples, k):
        c.samples = samples; r.filepath = f'{OUT}/{name}.exr'; bpy.ops.render.render(write_still=True); i = bpy.data.images.load(r.filepath); i.colorspace_settings.name = 'Non-Color'
        w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); os.remove(r.filepath); np.save(f'{OUT}/{name}.npy', a.reshape(h, w, 4)[::-1][..., k].copy())
    lit('room', 'lamp', 'back'); show(); part('with', SAMPLES, slice(2, None, -1))
    for o in scn.objects:
        if o.type != 'LIGHT': o.visible_camera = o in parts
    r.film_transparent = True; part('alpha', 32, 3)
