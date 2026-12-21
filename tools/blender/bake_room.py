# Bake one of the themed rooms (2-5) for the web, the same way as bake_a.py bakes room 1:
# every room surface is a single plane with its light baked in (irradiance at low resolution, denoised, times the
# surface colour at high resolution); each print gets a light map, and the page multiplies its photo in.
# Run:  python bake_room.py ROOM [SAMPLES] [quick]      ROOM: beach | moss | graphite | trailhead
# Output: gallery/rooms/ROOM/ (room.json, lm/*.jpg); set BAKE_OUT to write elsewhere.
import bpy, bmesh, math, sys, json, os, time
import numpy as np, cv2
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from room_defs import ROOMS, TITLES, ALT, L, mat, wall_material, floor_material

ROOM = sys.argv[1]; R = ROOMS[ROOM]
SAMPLES = int(sys.argv[2]) if len(sys.argv) > 2 else 128
QUICK = len(sys.argv) > 3 and sys.argv[3] == 'quick'
REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.environ.get('BAKE_OUT', os.path.join(REPO, 'gallery', 'rooms', ROOM)); os.makedirs(OUT + '/lm', exist_ok=True)
IRR_PM, COL_PM, PRINT_PM = (20, 40, 30) if QUICK else (60, 160, 110)     # texels per metre

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
W, D, H = R['W'], R['D'], R['H']; X0, X1, Y0, Y1 = -W/2, W/2, -D/2, D/2; T_ = .25
DW, DH = 2.0, min(3.0, H - .5); DX = X1 - 1.9          # the doorway: in the back wall, towards the right as you enter

wallm = wall_material(R['wall'], R['wallc']); floorm = floor_material(R['floor'], R['floorc'])
ceilm, _, _, pc = mat('ceiling'); pc.inputs['Base Color'].default_value = L(R['ceil']); pc.inputs['Roughness'].default_value = .95
black, _, _, pb = mat('black_metal'); pb.inputs['Base Color'].default_value = (.02, .02, .02, 1); pb.inputs['Metallic'].default_value = .6; pb.inputs['Roughness'].default_value = .45
alu, _, _, pa = mat('alu'); pa.inputs['Base Color'].default_value = (.55, .55, .56, 1); pa.inputs['Metallic'].default_value = 1; pa.inputs['Roughness'].default_value = .4
printm, _, _, pp = mat('print'); pp.inputs['Base Color'].default_value = (.3, .28, .24, 1); pp.inputs['Roughness'].default_value = .72

# ---------- geometry ----------
PLANES, BOXES, CANS, PRINTS, EMIT = [], [], [], [], []
def T(v): return [round(v[0], 5), round(v[2], 5), round(-v[1], 5)]   # Blender (z up) -> three.js (y up)

def plane(name, p0, p1, p3, normal, m, kind='surface'):
    p0, p1, p3 = Vector(p0), Vector(p1), Vector(p3)
    if (p1 - p0).cross(p3 - p0).dot(Vector(normal)) < 0: p1, p3 = p3, p1
    p2 = p1 + p3 - p0
    me = bpy.data.meshes.new(name); me.from_pydata([p0, p1, p2, p3], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); ob.data.materials.append(m)
    rec = dict(name=name, corners=[T(p0), T(p1), T(p2), T(p3)], w=(p1 - p0).length, h=(p3 - p0).length, ob=ob, kind=kind)
    PLANES.append(rec); return rec

def box(name, x0, x1, y0, y1, z0, z1, m, keep=True):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); ob.location = ((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)
    ob.data.materials.append(m)
    if keep: BOXES.append(dict(min=T((x0, y1, z0)), max=T((x1, y0, z1)), color=m.name))
    return ob

def solid(name, x0, x1, y0, y1, z0, z1, m):
    """A block (bench seat, leg) made of baked planes: top and four sides."""
    plane(name + '_top', (x0, y0, z1), (x1, y0, z1), (x0, y1, z1), (0, 0, 1), m)
    plane(name + '_s', (x0, y0, z0), (x1, y0, z0), (x0, y0, z1), (0, -1, 0), m)
    plane(name + '_n', (x0, y1, z0), (x1, y1, z0), (x0, y1, z1), (0, 1, 0), m)
    plane(name + '_w', (x0, y0, z0), (x0, y1, z0), (x0, y0, z1), (-1, 0, 0), m)
    plane(name + '_e', (x1, y0, z0), (x1, y1, z0), (x1, y0, z1), (1, 0, 0), m)

def wall_rect(name, wall, u0, u1, z0, z1):
    """Part of a wall: u runs along x (front, back) or y (left, right)."""
    if wall == 'front': plane(name, (u0, Y1, z0), (u1, Y1, z0), (u0, Y1, z1), (0, -1, 0), wallm)
    elif wall == 'back': plane(name, (u0, Y0, z0), (u1, Y0, z0), (u0, Y0, z1), (0, 1, 0), wallm)
    elif wall == 'left': plane(name, (X0, u0, z0), (X0, u1, z0), (X0, u0, z1), (1, 0, 0), wallm)
    else: plane(name, (X1, u0, z0), (X1, u1, z0), (X1, u0, z1), (-1, 0, 0), wallm)

# floor and ceiling
plane('floor', (X0, Y0, 0), (X1, Y0, 0), (X0, Y1, 0), (0, 0, 1), floorm)
LAY = (1, .985, .96)
if 'skylight' in R:
    sx, sy, well = R['skylight']
    for nm, a, b, c, d in [('ceil_s', X0, X1, Y0, -sy), ('ceil_n', X0, X1, sy, Y1), ('ceil_w', X0, -sx, -sy, sy), ('ceil_e', sx, X1, -sy, sy)]:
        plane(nm, (a, c, H), (b, c, H), (a, d, H), (0, 0, -1), ceilm)
    plane('well_s', (-sx, -sy, H), (sx, -sy, H), (-sx, -sy, H + well), (0, 1, 0), ceilm)
    plane('well_n', (-sx, sy, H), (sx, sy, H), (-sx, sy, H + well), (0, -1, 0), ceilm)
    plane('well_w', (-sx, -sy, H), (-sx, sy, H), (-sx, -sy, H + well), (1, 0, 0), ceilm)
    plane('well_e', (sx, -sy, H), (sx, sy, H), (sx, -sy, H + well), (-1, 0, 0), ceilm)
    lay, n, l, _ = mat('laylight'); em = n.new('ShaderNodeEmission'); LAYS = 1.5 * R['sky']
    em.inputs['Color'].default_value = (*LAY, 1); em.inputs['Strength'].default_value = LAYS
    l.new(em.outputs['Emission'], n['Material Output'].inputs['Surface'])
    rec = plane('laylight', (-sx, -sy, H + well), (sx, -sy, H + well), (-sx, sy, H + well), (0, 0, -1), lay, kind='emit')
    EMIT.append(dict(name='laylight', corners=rec['corners'], color=[c * LAYS for c in LAY]))
    bpy.ops.object.light_add(type='AREA', location=(0, 0, H + well - .06)); al = bpy.context.object
    al.data.shape = 'RECTANGLE'; al.data.size = 2 * sx; al.data.size_y = 2 * sy; al.data.color = (1, .975, .94)
    al.data.energy = 600 * R['sky'] * (sx * sy) / 8.2 * R.get('fill', 1)
else:
    plane('ceiling', (X0, Y0, H), (X1, Y0, H), (X0, Y1, H), (0, 0, -1), ceilm)

# walls: front and left whole; back with the doorway; right with any windows
wall_rect('wall_front', 'front', X0, X1, 0, H)
wall_rect('wall_left', 'left', Y0, Y1, 0, H)
wall_rect('wall_back_a', 'back', X0, DX - DW/2, 0, H); wall_rect('wall_back_b', 'back', DX + DW/2, X1, 0, H)
wall_rect('wall_back_top', 'back', DX - DW/2, DX + DW/2, DH, H)
plane('door_l', (DX - DW/2, Y0 - T_, 0), (DX - DW/2, Y0, 0), (DX - DW/2, Y0 - T_, DH), (1, 0, 0), wallm)
plane('door_r', (DX + DW/2, Y0 - T_, 0), (DX + DW/2, Y0, 0), (DX + DW/2, Y0 - T_, DH), (-1, 0, 0), wallm)
plane('door_top', (DX - DW/2, Y0 - T_, DH), (DX + DW/2, Y0 - T_, DH), (DX - DW/2, Y0, DH), (0, 0, -1), wallm)
plane('door_floor', (DX - DW/2, Y0 - T_, 0), (DX + DW/2, Y0 - T_, 0), (DX - DW/2, Y0, 0), (0, 0, 1), floorm)
# beyond the doorway: a small, dimly lit lobby in the same finish
A0, A1, AY = DX - 2.2, DX + 2.2, Y0 - T_ - 3.4
plane('lobby_floor', (A0, AY, 0), (A1, AY, 0), (A0, Y0 - T_, 0), (0, 0, 1), floorm)
plane('lobby_ceil', (A0, AY, H), (A1, AY, H), (A0, Y0 - T_, H), (0, 0, -1), ceilm)
plane('lobby_back', (A0, AY, 0), (A1, AY, 0), (A0, AY, H), (0, 1, 0), wallm)
plane('lobby_l', (A0, AY, 0), (A0, Y0 - T_, 0), (A0, AY, H), (1, 0, 0), wallm)
plane('lobby_r', (A1, AY, 0), (A1, Y0 - T_, 0), (A1, AY, H), (-1, 0, 0), wallm)
plane('lobby_front_a', (A0, Y0 - T_, 0), (DX - DW/2, Y0 - T_, 0), (A0, Y0 - T_, H), (0, -1, 0), wallm)
plane('lobby_front_b', (DX + DW/2, Y0 - T_, 0), (A1, Y0 - T_, 0), (DX + DW/2, Y0 - T_, H), (0, -1, 0), wallm)
plane('lobby_front_top', (DX - DW/2, Y0 - T_, DH), (DX + DW/2, Y0 - T_, DH), (DX - DW/2, Y0 - T_, H), (0, -1, 0), wallm)
bpy.ops.object.light_add(type='AREA', location=(DX, (AY + Y0) / 2, H - .05)); a2 = bpy.context.object
a2.data.size = 3; a2.data.size_y = 2.5; a2.data.energy = 120; a2.data.color = (1, .96, .9)

def window_reveals(name, ya, yb, za, zb):
    plane(name + '_sill', (X1, ya, za), (X1 + T_, ya, za), (X1, yb, za), (0, 0, 1), wallm)
    plane(name + '_head', (X1, ya, zb), (X1 + T_, ya, zb), (X1, yb, zb), (0, 0, -1), wallm)
    plane(name + '_a', (X1, ya, za), (X1 + T_, ya, za), (X1, ya, zb), (0, 1, 0), wallm)
    plane(name + '_b', (X1, yb, za), (X1 + T_, yb, za), (X1, yb, zb), (0, -1, 0), wallm)
    EMIT.append(dict(name=name + '_glass', corners=[T((X1 + T_, ya, za)), T((X1 + T_, yb, za)), T((X1 + T_, yb, zb)), T((X1 + T_, ya, zb))],
                     color=R.get('glass', [1.5, 1.7, 2.0])))
if R.get('clerestory'):      # a band of high windows along the right wall, steel mullions every 1.5 m
    z0, z1 = H - 1.05, H - .2
    wall_rect('wall_right_lo', 'right', Y0, Y1, 0, z0); wall_rect('wall_right_hi', 'right', Y0, Y1, z1, H)
    window_reveals('clerestory', Y0, Y1, z0, z1)
    y = Y0 + 1.5
    while y < Y1 - .1:
        box('mullion', X1 + .1, X1 + .16, y - .03, y + .03, z0, z1, black); y += 1.5
elif 'window' in R:
    ya, yb, za, zb = R['window']
    wall_rect('wall_right_a', 'right', Y0, ya, 0, H); wall_rect('wall_right_b', 'right', yb, Y1, 0, H)
    wall_rect('wall_right_lo', 'right', ya, yb, 0, za); wall_rect('wall_right_hi', 'right', ya, yb, zb, H)
    window_reveals('window', ya, yb, za, zb)
    for yy in ((ya + yb) / 2,): box('mullion', X1 + .1, X1 + .16, yy - .035, yy + .035, za, zb, black)
else:
    wall_rect('wall_right', 'right', Y0, Y1, 0, H)

# daylight
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']
if 'sun' in R:
    bg.inputs['Color'].default_value = (.55, .68, .9, 1); bg.inputs['Strength'].default_value = .5 * R['sky']
    bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object
    sun.rotation_euler = tuple(math.radians(a) for a in R['sun'])
    sun.data.energy = R['sunpow']; sun.data.angle = math.radians(1.2); sun.data.color = R.get('sunc', (1, .95, .88))
else:
    bg.inputs['Color'].default_value = (.6, .62, .65, 1); bg.inputs['Strength'].default_value = .1
if R.get('clerestory'):
    bpy.ops.object.light_add(type='AREA', location=(X1 - .02, 0, H - .62)); a = bpy.context.object
    a.data.shape = 'RECTANGLE'; a.data.size = .8; a.data.size_y = D; a.data.energy = 900; a.data.color = (.95, .97, 1)
    a.rotation_euler = (0, math.radians(90), 0)
elif 'window' in R:
    ya, yb, za, zb = R['window']
    bpy.ops.object.light_add(type='AREA', location=(X1 - .02, (ya + yb) / 2, (za + zb) / 2)); a = bpy.context.object
    a.data.shape = 'RECTANGLE'; a.data.size = zb - za; a.data.size_y = yb - ya; a.data.energy = 260; a.data.color = (1, .9, .78)
    a.rotation_euler = (0, math.radians(90), 0)

# ---------- prints, spots and tracks ----------
WALLS = {   # inward normal, the visitor's right when facing the wall, a point on the wall
    'front': (Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, Y1, 0))),
    'back':  (Vector((0, 1, 0)), Vector((-1, 0, 0)), Vector((0, Y0, 0))),
    'left':  (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((X0, 0, 0))),
    'right': (Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((X1, 0, 0))),
}
DEPTH = .048
def hang(wall, u, zc, w, h, file):
    nrm, rt, o = WALLS[wall]; up = Vector((0, 0, 1)); c = o + rt * u + up * zc
    face = c + nrm * (DEPTH + .002)
    rec = plane(f'print{len(PRINTS)}', face - rt * w/2 - up * h/2, face + rt * w/2 - up * h/2, face - rt * w/2 + up * h/2, tuple(nrm), printm, kind='print')
    rec.update(wall=wall, photo=file, aspect=w / h, width=w)
    def wbox(name, a, b, d0, d1, z0, z1, m):
        p0 = o + rt * a + nrm * d0; p1 = o + rt * b + nrm * d1
        box(name, min(p0.x, p1.x), max(p0.x, p1.x), min(p0.y, p1.y), max(p0.y, p1.y), z0, z1, m)
    wbox('edge', u - w/2, u + w/2, DEPTH - .003, DEPTH, zc - h/2, zc + h/2, black)
    wbox('sub', u - w/2 + .03, u + w/2 - .03, 0, DEPTH - .003, zc - h/2 + .03, zc + h/2 - .03, alu)
    PRINTS.append(rec); return c

def spot(pos, aim, size, power):
    bpy.ops.object.light_add(type='SPOT', location=pos); s = bpy.context.object
    s.data.energy = power; s.data.spot_size = math.radians(size); s.data.spot_blend = .6; s.data.shadow_soft_size = .03; s.data.color = R['spotc']
    dv = (Vector(aim) - Vector(pos)).normalized(); s.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
    c0 = Vector(pos) - dv * .18; c1 = Vector(pos) - dv * .02           # the can, just behind the lamp
    CANS.append(dict(a=T(c0), b=T(c1), r=.045))
    box('stem', pos[0] - .008, pos[0] + .008, pos[1] - .008, pos[1] + .008, pos[2] + .02, H - .03, black)

C = R['C']; reach = min(1.6, .32 * H + .3)
for wall, items in R['prints'].items():
    nrm, rt, o = WALLS[wall]; length = W if wall in ('front', 'back') else D
    a, b = R.get('margin', {}).get(wall, (.8, .8))
    sizes = [(s, s / ar) if ar >= 1 else (s * ar, s) for _, ar, s in items]
    total = sum(w for w, _ in sizes); gap = (length - a - b - total) / (len(items) + 1)
    u = -length / 2 + a + gap
    for (file, ar, s), (w, h) in zip(items, sizes):
        c = hang(wall, u + w/2, C, w, h, file)
        lamp = c + nrm * reach; lamp.z = H - .25
        spot(tuple(lamp), tuple(c), R.get('spotsize', 34) + (6 if w > 2 else 0), R['spotpow'] * (1.5 if w > 2 else 1))
        u += w + gap
    p0 = o + nrm * reach + rt * (-length/2 + a); p1 = o + nrm * reach + rt * (length/2 - b)
    box('track', min(p0.x, p1.x) - .02, max(p0.x, p1.x) + .02, min(p0.y, p1.y) - .02, max(p0.y, p1.y) + .02, H - .035, H, black)

# ---------- a bench to suit the room ----------
kind, (bx, by) = R['bench']
if kind == 'driftwood':
    dw, n, l, p = mat('driftwood'); p.inputs['Base Color'].default_value = L('#A39784'); p.inputs['Roughness'].default_value = .85
    solid('bench', bx - .22, bx + .22, by - 1.1, by + 1.1, .38, .46, dw)
    solid('leg1', bx - .2, bx + .2, by - .9, by - .78, 0, .38, dw); solid('leg2', bx - .2, bx + .2, by + .78, by + .9, 0, .38, dw)
elif kind == 'stone':
    st, n, l, p = mat('stone'); p.inputs['Base Color'].default_value = L('#4A4C48'); p.inputs['Roughness'].default_value = .7
    solid('bench', bx - 1.0, bx + 1.0, by - .24, by + .24, 0, .44, st)
elif kind == 'steel':
    oak, n, l, p = mat('oakseat'); p.inputs['Base Color'].default_value = L('#3B2A1E'); p.inputs['Roughness'].default_value = .45
    solid('bench', bx - 1.2, bx + 1.2, by - .22, by + .22, .40, .45, oak)
    for x in (bx - 1.05, bx + 1.05): box('leg', x - .02, x + .02, by - .2, by + .2, 0, .40, black)
else:
    tb, n, l, p = mat('timberbench'); p.inputs['Base Color'].default_value = L('#5B3E27'); p.inputs['Roughness'].default_value = .6
    solid('bench', bx - 1.0, bx + 1.0, by - .25, by + .25, .36, .46, tb)
    solid('leg1', bx - .91, bx - .79, by - .22, by + .22, 0, .36, tb); solid('leg2', bx + .79, bx + .91, by - .22, by + .22, 0, .36, tb)

# ---------- bake ----------
scn.render.engine = 'CYCLES'; c = scn.cycles; c.device = 'CPU'
c.max_bounces = 8; c.diffuse_bounces = 5; c.glossy_bounces = 3; c.caustics_reflective = c.caustics_refractive = False
bk = scn.render.bake; bk.margin = 6; bk.use_clear = True

def bake_to(ob, w, h, passes, samples, name):
    c.samples = samples
    im = bpy.data.images.new(name, w, h, float_buffer=True)
    for slot in ob.material_slots:
        m = slot.material.copy(); slot.material = m
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bk.use_pass_direct = 'DIRECT' in passes; bk.use_pass_indirect = 'INDIRECT' in passes; bk.use_pass_color = 'COLOR' in passes
    bpy.ops.object.bake(type='DIFFUSE')
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[..., :3]
    for slot in ob.material_slots:
        nm = slot.material.name.rsplit('.', 1)[0]; slot.material = bpy.data.materials.get(nm, slot.material)
    bpy.data.images.remove(im)
    return np.flipud(a)

def denoise(a, px):
    out = cv2.bilateralFilter(a.astype(np.float32), d=0, sigmaColor=float(np.percentile(a, 90)) * .25 + 1e-4, sigmaSpace=max(1.5, px))
    return cv2.GaussianBlur(out, (0, 0), max(.8, px * .5))

def encode(a, path):
    s = float(np.percentile(a, 99.95)) * 1.02 + 1e-6
    v = np.clip(a / s, 0, 1) ** (1 / 2.2)
    cv2.imwrite(path, (v[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
    return round(s, 5)

def size(rec, pm): return max(8, int(round(rec['w'] * pm))), max(8, int(round(rec['h'] * pm)))

t0 = time.time()
for rec in PLANES:
    if rec['kind'] == 'emit': continue
    ob = rec['ob']
    if rec['kind'] == 'print':
        w, h = size(rec, PRINT_PM)
        irr = denoise(bake_to(ob, w, h, {'DIRECT', 'INDIRECT'}, SAMPLES, rec['name'] + '_irr'), 1.5)
        rec['lm'] = f"lm/{rec['name']}.jpg"; rec['scale'] = encode(irr, f"{OUT}/{rec['lm']}")
    else:
        wi, hi = size(rec, IRR_PM); wc, hc = size(rec, COL_PM)
        small = rec['w'] * rec['h'] < .5               # bench faces and reveals: fewer texels are plenty
        if small: wi, hi, wc, hc = max(8, wi), max(8, hi), max(8, wc // 2), max(8, hc // 2)
        irr = denoise(bake_to(ob, wi, hi, {'DIRECT', 'INDIRECT'}, SAMPLES, rec['name'] + '_irr'), 1.2)
        colr = bake_to(ob, wc, hc, {'COLOR'}, 1, rec['name'] + '_col')
        lit = colr * cv2.resize(irr, (wc, hc), interpolation=cv2.INTER_CUBIC).clip(0)
        rec['map'] = f"lm/{rec['name']}.jpg"; rec['scale'] = encode(lit, f"{OUT}/{rec['map']}")
    print(rec['name'], 'baked', round(time.time() - t0), 's', flush=True)

COLORS = {'black_metal': [.018, .018, .018], 'alu': [.30, .30, .31]}
door = Vector((DX, Y0, 0))
room = dict(
    title=TITLES[ROOM], size=[W, H, D], exposure=round(.9 * 2 ** R['expo'], 3), background=R['wallc'],
    door=dict(center=T(door), width=DW, height=DH),
    surfaces=[dict(name=r['name'], corners=r['corners'], map=r['map'], scale=r['scale']) for r in PLANES if r['kind'] == 'surface'],
    emit=EMIT,
    prints=[dict(slot=k, wall=r['wall'], photo=r['photo'], alt=ALT.get(r['photo'], ''), corners=r['corners'], lm=r['lm'], scale=r['scale'],
                 aspect=round(r['aspect'], 4), width=round(r['width'], 4)) for k, r in enumerate(PRINTS)],
    boxes=[dict(min=b['min'], max=b['max'], color=COLORS.get(b['color'], [.05, .05, .05])) for b in BOXES],
    cans=CANS,
)
json.dump(room, open(f'{OUT}/room.json', 'w'), indent=1)
print('ALLDONE', round(time.time() - t0), 's')
