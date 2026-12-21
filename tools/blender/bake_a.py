# Bake gallery A (layout 1) for the web.
# Room surfaces are single planes. For each: an irradiance bake (direct + indirect light, many samples, low resolution,
# denoised) times an albedo bake (surface colour only, one sample, high resolution) gives the final lit texture.
# Each print gets an irradiance-only light map, so any photo can be multiplied in live.
# Output: gallery/ in this repository (room.json, lm/*.jpg, bench.glb); set BAKE_OUT to write elsewhere.
import bpy, bmesh, math, sys, json, os
import numpy as np
from mathutils import Vector, Matrix

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))   # the repository root
OUT = os.environ.get('BAKE_OUT', os.path.join(REPO, 'gallery')); os.makedirs(OUT + '/lm', exist_ok=True)
SAMPLES = int(sys.argv[1]) if len(sys.argv) > 1 else 128
IRR_PM, COL_PM, PRINT_PM = 60, 160, 110          # texels per metre
QUICK = len(sys.argv) > 2 and sys.argv[2] == 'quick'
if QUICK: IRR_PM, COL_PM, PRINT_PM = 20, 40, 30

WT = os.path.join(REPO, 'textures', 'wall') + '/'
bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
W, D, H = 10.0, 8.0, 4.6
X0, X1, Y0, Y1 = -W/2, W/2, -D/2, D/2
SX, SY, WELL = 3.4, 2.4, .9
DW, DH, DOORS = 1.6, 2.7, [X0 + 1.25, X1 - 1.25]   # two doorways in the back wall: to the room before (-x) and after (+x)

def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']

# ---------- materials (as in the renders) ----------
plaster, n, l, p = mat('plaster')
tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1/3, 1/3, 1/3)
l.new(tc.outputs['Object'], mp.inputs['Vector'])
def img(path, cs='sRGB'):
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); t.image.colorspace_settings.name = cs
    t.projection = 'BOX'; t.projection_blend = .3; l.new(mp.outputs['Vector'], t.inputs['Vector']); return t
col = img(WT + 'offwhite_color.jpg'); rough = img(WT + 'offwhite_rough.jpg', 'Non-Color')
bright = n.new('ShaderNodeBrightContrast'); bright.inputs['Bright'].default_value = .02
l.new(col.outputs['Color'], bright.inputs['Color']); l.new(bright.outputs['Color'], p.inputs['Base Color'])
rr = n.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .82; rr.inputs['To Max'].default_value = .95
l.new(rough.outputs['Color'], rr.inputs['Value']); l.new(rr.outputs['Result'], p.inputs['Roughness'])

ceil_m, _, _, p2 = mat('ceiling'); p2.inputs['Base Color'].default_value = (.82, .81, .79, 1); p2.inputs['Roughness'].default_value = .95

conc, n, l, p = mat('concrete')
tc = n.new('ShaderNodeTexCoord')
def noise(scale, detail=6, rough=.6):
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail
    t.inputs['Roughness'].default_value = rough; l.new(tc.outputs['Object'], t.inputs['Vector']); return t
cloud = noise(.35, 8, .55); grain = noise(60, 4, .7); spot = noise(9, 3, .5)
ramp = n.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
e[0].position, e[0].color = .3, (.095, .093, .09, 1); e[1].position, e[1].color = .72, (.2, .196, .19, 1)
mix = n.new('ShaderNodeMath'); mix.operation = 'MULTIPLY_ADD'; mix.inputs[1].default_value = .25
l.new(grain.outputs['Fac'], mix.inputs[0]); l.new(cloud.outputs['Fac'], mix.inputs[2]); l.new(mix.outputs['Value'], ramp.inputs['Fac'])
brick = n.new('ShaderNodeTexBrick'); brick.offset = 0; brick.squash = 1
brick.inputs['Scale'].default_value = 1; brick.inputs['Mortar Size'].default_value = .0018; brick.inputs['Mortar Smooth'].default_value = .3
brick.inputs['Brick Width'].default_value = 2.5; brick.inputs['Row Height'].default_value = 2.5
brick.inputs['Color1'].default_value = brick.inputs['Color2'].default_value = (1, 1, 1, 1); brick.inputs['Mortar'].default_value = (.35, .35, .35, 1)
mp2 = n.new('ShaderNodeMapping'); mp2.inputs['Location'].default_value = (1.25, 1.25, 0)
l.new(tc.outputs['Object'], mp2.inputs['Vector']); l.new(mp2.outputs['Vector'], brick.inputs['Vector'])
mul = n.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs['Fac'].default_value = 1
l.new(ramp.outputs['Color'], mul.inputs['Color1']); l.new(brick.outputs['Color'], mul.inputs['Color2']); l.new(mul.outputs['Color'], p.inputs['Base Color'])
rmap = n.new('ShaderNodeMapRange'); rmap.inputs['To Min'].default_value = .07; rmap.inputs['To Max'].default_value = .22
l.new(spot.outputs['Fac'], rmap.inputs['Value']); l.new(rmap.outputs['Result'], p.inputs['Roughness'])

black, _, _, pb = mat('black_metal'); pb.inputs['Base Color'].default_value = (.02, .02, .02, 1); pb.inputs['Metallic'].default_value = .6; pb.inputs['Roughness'].default_value = .45
alu, _, _, pa = mat('alu'); pa.inputs['Base Color'].default_value = (.55, .55, .56, 1); pa.inputs['Metallic'].default_value = 1; pa.inputs['Roughness'].default_value = .4
gap, _, _, pg = mat('gap'); pg.inputs['Base Color'].default_value = (.03, .03, .03, 1); pg.inputs['Roughness'].default_value = .8
printm, _, _, pp = mat('print'); pp.inputs['Base Color'].default_value = (.3, .28, .24, 1); pp.inputs['Roughness'].default_value = .72

# ---------- geometry ----------
PLANES, BOXES, CANS, PRINTS = [], [], [], []
def T(v): return [round(v[0], 5), round(v[2], 5), round(-v[1], 5)]   # Blender (z up) -> three.js (y up)

def plane(name, p0, p1, p3, normal, m, pm=None, kind='surface'):
    p0, p1, p3 = Vector(p0), Vector(p1), Vector(p3)
    if (p1 - p0).cross(p3 - p0).dot(Vector(normal)) < 0: p1, p3 = p3, p1
    p2 = p1 + p3 - p0
    me = bpy.data.meshes.new(name); me.from_pydata([p0, p1, p2, p3], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); ob.data.materials.append(m)
    w, h = (p1 - p0).length, (p3 - p0).length
    rec = dict(name=name, corners=[T(p0), T(p1), T(p2), T(p3)], w=w, h=h, ob=ob, kind=kind, pm=pm)
    PLANES.append(rec); return rec

def box(name, x0, x1, y0, y1, z0, z1, m, keep=True):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); ob.location = ((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)
    ob.data.materials.append(m)
    if keep: BOXES.append(dict(name=name, min=T((x0, y1, z0)), max=T((x1, y0, z1)), color=m.name))
    return ob

# floor and ceiling
plane('floor', (X0, Y0, 0), (X1, Y0, 0), (X0, Y1, 0), (0, 0, 1), conc)
for nm, a, b, c, d in [('ceil_s', X0, X1, Y0, -SY), ('ceil_n', X0, X1, SY, Y1), ('ceil_w', X0, -SX, -SY, SY), ('ceil_e', SX, X1, -SY, SY)]:
    plane(nm, (a, c, H), (b, c, H), (a, d, H), (0, 0, -1), ceil_m)
# light well sides
plane('well_s', (-SX, -SY, H), (SX, -SY, H), (-SX, -SY, H + WELL), (0, 1, 0), ceil_m)
plane('well_n', (-SX, SY, H), (SX, SY, H), (-SX, SY, H + WELL), (0, -1, 0), ceil_m)
plane('well_w', (-SX, -SY, H), (-SX, SY, H), (-SX, -SY, H + WELL), (1, 0, 0), ceil_m)
plane('well_e', (SX, -SY, H), (SX, SY, H), (SX, -SY, H + WELL), (-1, 0, 0), ceil_m)
# walls (start 12 mm above the floor: a shadow gap instead of a skirting board)
G = .012
plane('wall_front', (X0, Y1, G), (X1, Y1, G), (X0, Y1, H), (0, -1, 0), plaster)
plane('wall_left', (X0, Y0, G), (X0, Y1, G), (X0, Y0, H), (1, 0, 0), plaster)
plane('wall_right', (X1, Y0, G), (X1, Y1, G), (X1, Y0, H), (-1, 0, 0), plaster)
DA, DB = DOORS
plane('wall_back_a', (X0, Y0, G), (DA - DW/2, Y0, G), (X0, Y0, H), (0, 1, 0), plaster)
plane('wall_back_m', (DA + DW/2, Y0, G), (DB - DW/2, Y0, G), (DA + DW/2, Y0, H), (0, 1, 0), plaster)
plane('wall_back_b', (DB + DW/2, Y0, G), (X1, Y0, G), (DB + DW/2, Y0, H), (0, 1, 0), plaster)
# doorway reveals (the wall is 25 cm thick); while baking, the far side of each doorway is a dim glowing panel
T_ = .25
plug, n, l, _ = mat('plug'); em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, .97, .92, 1); em.inputs['Strength'].default_value = .35
l.new(em.outputs['Emission'], n['Material Output'].inputs['Surface'])
for k, DX in enumerate(DOORS):
    plane(f'wall_back_top{k}', (DX - DW/2, Y0, DH), (DX + DW/2, Y0, DH), (DX - DW/2, Y0, H), (0, 1, 0), plaster)
    plane(f'door{k}_l', (DX - DW/2, Y0 - T_, 0), (DX - DW/2, Y0, 0), (DX - DW/2, Y0 - T_, DH), (1, 0, 0), plaster)
    plane(f'door{k}_r', (DX + DW/2, Y0 - T_, 0), (DX + DW/2, Y0, 0), (DX + DW/2, Y0 - T_, DH), (-1, 0, 0), plaster)
    plane(f'door{k}_top', (DX - DW/2, Y0 - T_, DH), (DX + DW/2, Y0 - T_, DH), (DX - DW/2, Y0, DH), (0, 0, -1), plaster)
    plane(f'door{k}_floor', (DX - DW/2, Y0 - T_, 0), (DX + DW/2, Y0 - T_, 0), (DX - DW/2, Y0, 0), (0, 0, 1), conc)
    plane(f'door{k}_plug', (DX - DW/2, Y0 - T_ - .01, 0), (DX + DW/2, Y0 - T_ - .01, 0), (DX - DW/2, Y0 - T_ - .01, DH), (0, 1, 0), plug, kind='hidden')
# shadow-gap strips at the foot of the walls
for nm, a, b, c, d in [('gap_f', X0, X1, Y1 - .006, Y1), ('gap_l', X0, X0 + .006, Y0, Y1), ('gap_r', X1 - .006, X1, Y0, Y1),
                       ('gap_ba', X0, DA - DW/2, Y0, Y0 + .006), ('gap_bm', DA + DW/2, DB - DW/2, Y0, Y0 + .006), ('gap_bb', DB + DW/2, X1, Y0, Y0 + .006)]:
    box(nm, a, b, c, d, 0, G, gap)

# ---------- daylight ----------
lay, n, l, p = mat('laylight')
em = n.new('ShaderNodeEmission'); LAY = (1, .985, .96); LAYS = 2.6
em.inputs['Color'].default_value = (*LAY, 1); em.inputs['Strength'].default_value = LAYS
l.new(em.outputs['Emission'], n['Material Output'].inputs['Surface'])
plane('laylight', (-SX, -SY, H + WELL), (SX, -SY, H + WELL), (-SX, SY, H + WELL), (0, 0, -1), lay, kind='emit')
for i in range(1, 6):
    x = -SX + i * (2 * SX / 6); box('seam', x - .012, x + .012, -SY, SY, H + WELL - .05, H + WELL - .02, alu)
for j in range(1, 3):
    y = -SY + j * (2 * SY / 3); box('seam', -SX, SX, y - .012, y + .012, H + WELL - .05, H + WELL - .02, alu)
bpy.ops.object.light_add(type='AREA', location=(0, 0, H + WELL - .06))
al = bpy.context.object; al.data.shape = 'RECTANGLE'; al.data.size = 2 * SX; al.data.size_y = 2 * SY
al.data.energy = 600; al.data.color = (1, .975, .94); al.visible_camera = False
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.6, .62, .65, 1); world.node_tree.nodes['Background'].inputs['Strength'].default_value = .15

# ---------- prints: a 3 cm aluminium subframe, a 3 mm print face 4.5 cm off the wall ----------
# (the print plane sits 2 mm in front of its dark edge box, so the two never share a surface)
C = 1.55
LAYOUT = [('front', 0, 4.0, 2754/1070), ('left', 1.9, 1.35, 1.5), ('left', -.2, 1.35, 1.5), ('left', -2.3, 1.35, 1.5),
          ('right', 2.3, 1.35, 1.5), ('right', .2, 1.35, 1.5), ('right', -1.9, 1.35, 1.5),
          ('back', -1.85, 1.25, 1.5), ('back', 0, 1.25, 1.5), ('back', 1.85, 1.25, 1.5)]   # between the two doorways
DEPTH = .048
for k, (wall, u, wd, ar) in enumerate(LAYOUT):
    h = wd / ar; z0, z1 = C - h/2, C + h/2
    if wall == 'front':
        rec = plane(f'print{k}', (u - wd/2, Y1 - DEPTH - .002, z0), (u + wd/2, Y1 - DEPTH - .002, z0), (u - wd/2, Y1 - DEPTH - .002, z1), (0, -1, 0), printm, kind='print')
        box('sub', u - wd/2 + .02, u + wd/2 - .02, Y1 - DEPTH + .003, Y1, z0 + .02, z1 - .02, alu)
        box('edge', u - wd/2, u + wd/2, Y1 - DEPTH, Y1 - DEPTH + .003, z0, z1, black)
    elif wall == 'left':
        rec = plane(f'print{k}', (X0 + DEPTH + .002, u - wd/2, z0), (X0 + DEPTH + .002, u + wd/2, z0), (X0 + DEPTH + .002, u - wd/2, z1), (1, 0, 0), printm, kind='print')
        box('sub', X0, X0 + DEPTH - .003, u - wd/2 + .02, u + wd/2 - .02, z0 + .02, z1 - .02, alu)
        box('edge', X0 + DEPTH - .003, X0 + DEPTH, u - wd/2, u + wd/2, z0, z1, black)
    elif wall == 'back':   # a visitor faces -y here, so left to right runs towards -x
        rec = plane(f'print{k}', (u + wd/2, Y0 + DEPTH + .002, z0), (u - wd/2, Y0 + DEPTH + .002, z0), (u + wd/2, Y0 + DEPTH + .002, z1), (0, 1, 0), printm, kind='print')
        box('sub', u - wd/2 + .02, u + wd/2 - .02, Y0, Y0 + DEPTH - .003, z0 + .02, z1 - .02, alu)
        box('edge', u - wd/2, u + wd/2, Y0 + DEPTH - .003, Y0 + DEPTH, z0, z1, black)
    else:
        rec = plane(f'print{k}', (X1 - DEPTH - .002, u + wd/2, z0), (X1 - DEPTH - .002, u - wd/2, z0), (X1 - DEPTH - .002, u + wd/2, z1), (-1, 0, 0), printm, kind='print')
        box('sub', X1 - DEPTH + .003, X1, u - wd/2 + .02, u + wd/2 - .02, z0 + .02, z1 - .02, alu)
        box('edge', X1 - DEPTH, X1 - DEPTH + .003, u - wd/2, u + wd/2, z0, z1, black)
    rec['aspect'] = ar; PRINTS.append(rec)

# ---------- track lighting ----------
for x in (-3.6, 3.6): box('track', x - .02, x + .02, -3.6, 3.6, H - .035, H, black)
box('track', -3.3, 3.3, 2.9 - .02, 2.9 + .02, H - .035, H, black)
box('track', -2.6, 2.6, -2.9 - .02, -2.9 + .02, H - .035, H, black)      # for the back wall
def spot(pos, aim, size, power):
    bpy.ops.object.light_add(type='SPOT', location=pos); s = bpy.context.object
    s.data.energy = power; s.data.spot_size = math.radians(size); s.data.spot_blend = .45; s.data.shadow_soft_size = .03; s.data.color = (1, .93, .84)
    dvec = (Vector(aim) - Vector(pos)).normalized(); s.rotation_euler = dvec.to_track_quat('-Z', 'Y').to_euler()
    c0 = Vector(pos) - dvec * .14; c1 = Vector(pos) + dvec * .02
    cyl = bpy.data.meshes.new('can'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=.045, radius2=.045, depth=.16)
    bm.to_mesh(cyl); bm.free(); c = bpy.data.objects.new('can', cyl); scn.collection.objects.link(c); c.data.materials.append(black)
    c.location = (c0 + c1) / 2; c.rotation_euler = s.rotation_euler
    CANS.append(dict(a=T(c0), b=T(c1), r=.045))
    box('stem', pos[0] - .008, pos[0] + .008, pos[1] - .008, pos[1] + .008, pos[2] + .02, H - .03, black)
for wall, u, wd, ar in LAYOUT:
    if wall == 'front':
        for du in (-1.2, 0, 1.2): spot((u + du, 2.9, H - .25), (u + du * .85, Y1, C), 34, 190)
    elif wall == 'left': spot((-3.6, u, H - .25), (X0, u, C), 36, 240)
    elif wall == 'back': spot((u, -2.9, H - .25), (u, Y0, C), 36, 240)
    else: spot((3.6, u, H - .25), (X1, u, C), 36, 240)

# ---------- bench ----------
bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, 'models', 'bench', 'scene.gltf'))
bench_objs = list(bpy.context.selected_objects); root = [o for o in bench_objs if o.parent is None][0]
def bbox():
    bpy.context.view_layer.update(); mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
    for o in bench_objs:
        if o.type == 'MESH':
            for v in o.bound_box:
                w_ = o.matrix_world @ Vector(v); mn = Vector(map(min, mn, w_)); mx = Vector(map(max, mx, w_))
    return mn, mx
mn, mx = bbox(); root.scale = root.scale * (.45 / (mx.z - mn.z)); mn, mx = bbox()
if (mx.y - mn.y) > (mx.x - mn.x): root.rotation_euler.z += math.radians(90); mn, mx = bbox()
root.location += Vector((-(mn.x + mx.x)/2, .6 - (mn.y + mx.y)/2, -mn.z)); bpy.context.view_layer.update()
bench_meshes = [o for o in bench_objs if o.type == 'MESH']

# ---------- bake ----------
scn.render.engine = 'CYCLES'; c = scn.cycles; c.device = 'CPU'
c.max_bounces = 8; c.diffuse_bounces = 5; c.glossy_bounces = 3; c.caustics_reflective = c.caustics_refractive = False
bk = scn.render.bake; bk.margin = 6; bk.use_clear = True

def bake_to(ob, w, h, passes, samples, name):
    c.samples = samples
    im = bpy.data.images.new(name, w, h, float_buffer=True)
    for slot in ob.material_slots:            # each object gets its own copy of its material, with the bake image active
        m = slot.material.copy(); slot.material = m
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.nodes.active = t
    bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bk.use_pass_direct = 'DIRECT' in passes; bk.use_pass_indirect = 'INDIRECT' in passes; bk.use_pass_color = 'COLOR' in passes
    bpy.ops.object.bake(type='DIFFUSE')
    a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4)[..., :3]
    for slot in ob.material_slots:            # put the original material back for later bakes
        nm = slot.material.name.rsplit('.', 1)[0]; slot.material = bpy.data.materials.get(nm, slot.material)
    return np.flipud(a)                        # image rows top-down, so v = 1 is the top row

import cv2
def denoise(a, px):
    # lighting is smooth: an edge-aware smoothing removes the bake noise without blurring spot edges much
    out = cv2.bilateralFilter(a.astype(np.float32), d=0, sigmaColor=float(np.percentile(a, 90)) * .25 + 1e-4, sigmaSpace=max(1.5, px))
    return cv2.GaussianBlur(out, (0, 0), max(.8, px * .5))

def encode(a, path):
    s = float(np.percentile(a, 99.95)) * 1.02 + 1e-6
    v = np.clip(a / s, 0, 1) ** (1 / 2.2)
    cv2.imwrite(path, (v[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    return round(s, 5)

def size(rec, pm): return max(8, int(round(rec['w'] * pm))), max(8, int(round(rec['h'] * pm)))

import time; t0 = time.time()
for rec in PLANES:
    if rec['kind'] in ('emit', 'hidden'): continue
    ob = rec['ob']
    if rec['kind'] == 'print':
        w, h = size(rec, PRINT_PM)
        irr = denoise(bake_to(ob, w, h, {'DIRECT', 'INDIRECT'}, SAMPLES, rec['name'] + '_irr'), 1.5)
        rec['lm'] = f"lm/{rec['name']}.jpg"; rec['scale'] = encode(irr, f"{OUT}/{rec['lm']}")
    else:
        wi, hi = size(rec, IRR_PM); wc, hc = size(rec, COL_PM)
        irr = denoise(bake_to(ob, wi, hi, {'DIRECT', 'INDIRECT'}, SAMPLES, rec['name'] + '_irr'), 1.2)
        colr = bake_to(ob, wc, hc, {'COLOR'}, 1, rec['name'] + '_col')
        lit = colr * cv2.resize(irr, (wc, hc), interpolation=cv2.INTER_CUBIC).clip(0)
        rec['map'] = f"lm/{rec['name']}.jpg"; rec['scale'] = encode(lit, f"{OUT}/{rec['map']}")
    print(rec['name'], 'baked', round(time.time() - t0), 's', flush=True)

# bench: a fresh non-overlapping UV, one combined bake (colour x light), then export with only that UV
for o in bench_meshes:
    o.data.uv_layers.new(name='lm'); o.data.uv_layers.active = o.data.uv_layers['lm']
bpy.ops.object.select_all(action='DESELECT')
for o in bench_meshes: o.select_set(True)
bpy.context.view_layer.objects.active = bench_meshes[0]
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.01); bpy.ops.object.mode_set(mode='OBJECT')
bsz = 256 if QUICK else 512
bimg = bpy.data.images.new('bench_bake', bsz, bsz, float_buffer=True)
for o in bench_meshes:
    for slot in o.material_slots:
        m = slot.material
        t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bimg; m.node_tree.nodes.active = t
        uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'lm'; m.node_tree.links.new(uvn.outputs['UV'], t.inputs['Vector'])
bk.use_clear = True; bk.use_pass_direct = bk.use_pass_indirect = bk.use_pass_color = True; c.samples = SAMPLES
bpy.ops.object.bake(type='DIFFUSE')
ba = np.flipud(np.array(bimg.pixels[:], dtype=np.float32).reshape(bsz, bsz, 4)[..., :3])
ba = cv2.GaussianBlur(ba, (0, 0), .8)
bench_scale = encode(ba, f'{OUT}/lm/bench.jpg')
# export: keep only the lm UV, a plain material with the baked texture
for o in bench_meshes:
    for u in [u for u in o.data.uv_layers if u.name != 'lm']: o.data.uv_layers.remove(u)
    bm_ = bpy.data.materials.new('bench_baked'); bm_.use_nodes = True
    o.data.materials.clear(); o.data.materials.append(bm_)
bpy.ops.object.select_all(action='DESELECT')
for o in bench_objs: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=f'{OUT}/bench.glb', use_selection=True, export_format='GLB', export_materials='PLACEHOLDER', export_texcoords=True, export_normals=False)
print('bench baked', round(time.time() - t0), 's')

COLORS = {'black_metal': [.018, .018, .018], 'alu': [.30, .30, .31], 'gap': [.008, .008, .008]}
room = dict(
    title='Small in a big place', size=[W, H, D], exposure=.9, background='#E9E6E0',
    doors=[dict(to=('prev', 'next')[k], center=T((DX, Y0 - T_, 0)), normal=T((0, -1, 0)), width=DW, height=DH) for k, DX in enumerate(DOORS)],
    surfaces=[dict(name=r['name'], corners=r['corners'], map=r['map'], scale=r['scale']) for r in PLANES if r['kind'] == 'surface'],
    emit=[dict(name=r['name'], corners=r['corners'], color=[LAY[0] * LAYS, LAY[1] * LAYS, LAY[2] * LAYS]) for r in PLANES if r['kind'] == 'emit'],
    prints=[dict(slot=k, wall=LAYOUT[k][0], corners=r['corners'], lm=r['lm'], scale=r['scale'], aspect=r['aspect'], width=r['w']) for k, r in enumerate(PRINTS)],
    boxes=[dict(min=b['min'], max=b['max'], color=COLORS.get(b['color'], [.05, .05, .05])) for b in BOXES],
    cans=CANS, bench=dict(file='bench.glb', map='lm/bench.jpg', scale=bench_scale),
)
json.dump(room, open(f'{OUT}/room.json', 'w'), indent=1)
print('ALLDONE', round(time.time() - t0), 's')
