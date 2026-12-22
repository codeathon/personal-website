# The baithak for /music: a warm, intimate music room seen from a seat on the floor. Rendered once in Cycles from a
# fixed seat: base.jpg (the room, screen dark) and spill.jpg (only the light the screen throws into the room). The page
# puts the video on the screen and tints spill.jpg by the video's colour, so the room glows with the performance.
# Run:  python baithak.py OUTDIR [WIDTH] [SAMPLES]
import bpy, bmesh, math, sys, os, json, time
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from room_defs import L, mat, wall_material, floor_material

OUT = sys.argv[1]; WIDTH = int(sys.argv[2]) if len(sys.argv) > 2 else 1920; SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 256
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); scn = bpy.context.scene
W, D, H = 7.2, 6.6, 3.4; X0, X1, Y0, Y1 = -W/2, W/2, -D/2, D/2

def box(name, x0, x1, y0, y1, z0, z1, m):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); ob.location = ((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)
    ob.data.materials.append(m); return ob
def soft_box(name, x0, x1, y0, y1, z0, z1, m, r=.04):
    ob = box(name, x0, x1, y0, y1, z0, z1, m)
    bv = ob.modifiers.new('bevel', 'BEVEL'); bv.width = r; bv.segments = 4
    ob.modifiers.new('ss', 'SUBSURF').levels = 1
    for p in ob.data.polygons: p.use_smooth = True
    return ob
def bolster(name, x0, x1, y, z, r, m):
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=x1 - x0, location=((x0 + x1)/2, y, z), rotation=(0, math.radians(90), 0))
    ob = bpy.context.object; ob.name = name; ob.data.materials.append(m)
    bv = ob.modifiers.new('bevel', 'BEVEL'); bv.width = r * .45; bv.segments = 6
    bpy.ops.object.shade_smooth(); return ob

# ---------- materials ----------
wallm = wall_material(os.environ.get('WALL', 'adobe'), '#A47C5B')                 # warm ochre mud plaster, hand-packed like an old haveli
floorm = floor_material('timber', '#3B2416')                 # dark worn teak
def plain(name, hexc, rough=.8, metal=0, sheen=0):
    m, n, l, p = mat(name); p.inputs['Base Color'].default_value = L(hexc); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if sheen: p.inputs['Sheen Weight'].default_value = sheen
    return m
teak = plain('teak', '#2A170D', .55); brass = plain('brass', '#B8893A', .3, 1)
cloth = plain('white cloth', '#EEE8DC', .9, sheen=.4); maroon = plain('maroon cloth', '#5E1219', .85, sheen=.5)
ceilm = plain('ceiling', '#3A2518', .8)
# the rug: madder-red field with an indigo border and a faint lattice
def rug_material():
    m, n, l, p = mat('rug'); tc = n.new('ShaderNodeTexCoord'); uv = tc.outputs['UV']
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(uv, sep.inputs['Vector'])
    def edge(axis, w):     # 1 inside the border band along one axis
        a = n.new('ShaderNodeMath'); a.operation = 'PINGPONG'; a.inputs[1].default_value = .5; l.new(sep.outputs[axis], a.inputs[0])
        b = n.new('ShaderNodeMath'); b.operation = 'LESS_THAN'; b.inputs[1].default_value = w; l.new(a.outputs[0], b.inputs[0]); return b
    bx, by = edge('X', .07), edge('Y', .09)
    border = n.new('ShaderNodeMath'); border.operation = 'MAXIMUM'; l.new(bx.outputs[0], border.inputs[0]); l.new(by.outputs[0], border.inputs[1])
    mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(45)); mp.inputs['Scale'].default_value = (30, 30, 1)
    l.new(uv, mp.inputs['Vector'])
    chk = n.new('ShaderNodeTexChecker'); chk.inputs['Scale'].default_value = 1
    chk.inputs['Color1'].default_value = L('#7A1E1C'); chk.inputs['Color2'].default_value = L('#701A19'); l.new(mp.outputs['Vector'], chk.inputs['Vector'])
    mix = n.new('ShaderNodeMixRGB'); l.new(border.outputs[0], mix.inputs['Fac']); l.new(chk.outputs['Color'], mix.inputs['Color1'])
    mix.inputs['Color2'].default_value = L('#1F2A4E')
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 400; l.new(tc.outputs['Object'], nz.inputs['Vector'])
    pile = n.new('ShaderNodeMixRGB'); pile.blend_type = 'MULTIPLY'; pile.inputs['Fac'].default_value = .25
    l.new(mix.outputs['Color'], pile.inputs['Color1']); l.new(nz.outputs['Color'], pile.inputs['Color2']); l.new(pile.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .95; p.inputs['Sheen Weight'].default_value = .6
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .25; l.new(nz.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m
rugm = rug_material()
screenm, n, l, _ = mat('screen'); em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (.02, .02, .02, 1); em.inputs['Strength'].default_value = 1
l.new(em.outputs['Emission'], n['Material Output'].inputs['Surface'])

# ---------- room ----------
box('floor', X0 - .3, X1 + .3, Y0 - .3, Y1 + .3, -.2, 0, floorm)
box('ceiling', X0 - .3, X1 + .3, Y0 - .3, Y1 + .3, H, H + .2, ceilm)
for i in range(7): box('beam', X0, X1, Y0 + .5 + i * D / 7, Y0 + .66 + i * D / 7, H - .2, H, teak)        # dark wooden beams
box('wall_back', X0 - .3, X1 + .3, Y0 - .3, Y0, 0, H, wallm)
# the front wall, with a recess left of the screen for a portrait (PORTRAIT=path to the painting; no recess without it)
PORTRAIT = os.environ.get('PORTRAIT', '')
PX0, PX1, PZ0, PZ1 = -3.36, -2.36, .95, 2.32           # the recess opening
if PORTRAIT:
    box('wall_front', X0 - .3, PX0, Y1, Y1 + .3, 0, H, wallm); box('wall_front', PX1, X1 + .3, Y1, Y1 + .3, 0, H, wallm)
    box('wall_front', PX0, PX1, Y1, Y1 + .3, 0, PZ0, wallm); box('wall_front', PX0, PX1, Y1, Y1 + .3, PZ1, H, wallm)
    box('recess_back', PX0, PX1, Y1 + .26, Y1 + .3, PZ0, PZ1, wallm)
else:
    box('wall_front', X0 - .3, X1 + .3, Y1, Y1 + .3, 0, H, wallm)
# side walls with two deep niches each, a diya burning in every niche
NICHES = [-1.2, 1.4]
for side, x in (('left', X0), ('right', X1)):
    sgn = -1 if side == 'left' else 1
    a, b = (x - .3, x) if side == 'left' else (x, x + .3)
    ys = [Y0] + sum([[y - .45, y + .45] for y in NICHES], []) + [Y1]
    for k in range(0, len(ys), 2): box(f'{side}_wall', a, b, ys[k], ys[k + 1], 0, H, wallm)
    for y in NICHES:
        box(f'{side}_below', a, b, y - .45, y + .45, 0, 1.05, wallm); box(f'{side}_above', a, b, y - .45, y + .45, 2.15, H, wallm)
        box(f'{side}_back', (x + sgn * .26) - .04, (x + sgn * .26) + .04, y - .45, y + .45, 1.05, 2.15, wallm)
        box(f'{side}_sill', min(x, x - sgn * .06), max(x, x - sgn * .06) + (.26 if side == 'right' else 0) - (0 if side == 'right' else 0), y - .5, y + .5, 1.0, 1.05, teak)
        # diya: a small clay lamp with a flame
        dx = x + sgn * .14
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, location=(dx, y, 1.08)); d = bpy.context.object; d.scale.z = .45
        d.data.materials.append(plain('clay', '#7A3E1E', .9))
        fl, fn, flk, _ = mat('flame'); fe = fn.new('ShaderNodeEmission'); fe.inputs['Color'].default_value = (1, .62, .25, 1); fe.inputs['Strength'].default_value = 40
        flk.new(fe.outputs['Emission'], fn['Material Output'].inputs['Surface'])
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.012, location=(dx, y, 1.125)); f = bpy.context.object; f.name = 'flame'; f.scale.z = 2.2; f.data.materials.append(fl)
        bpy.ops.object.light_add(type='POINT', location=(dx - sgn * .03, y, 1.16)); pl = bpy.context.object
        pl.data.energy = 9; pl.data.color = (1, .62, .3); pl.data.shadow_soft_size = .02; pl['room'] = True

if PORTRAIT:
    PXC, PW, PH = (PX0 + PX1) / 2, .66, .88                # the canvas, 3:4
    pz0 = PZ0 + .17; py = Y1 + .2                           # hung on the back of the recess, above the diya
    box('recess_sill', PX0 - .05, PX1 + .05, Y1 - .05, Y1 + .26, PZ0 - .05, PZ0, teak)
    gilt = plain('gilt frame', '#8A6328', .4, .55)
    FW = .045
    for (x0, x1, z0, z1) in ((PXC - PW/2 - FW, PXC + PW/2 + FW, pz0 - FW, pz0), (PXC - PW/2 - FW, PXC + PW/2 + FW, pz0 + PH, pz0 + PH + FW),
                             (PXC - PW/2 - FW, PXC - PW/2, pz0, pz0 + PH), (PXC + PW/2, PXC + PW/2 + FW, pz0, pz0 + PH)):
        box('portrait_frame', x0, x1, py - .03, py + .03, z0, z1, gilt)
    pm, pn, pl_, pp = mat('portrait'); tex = pn.new('ShaderNodeTexImage'); tex.image = bpy.data.images.load(PORTRAIT)
    pl_.new(tex.outputs['Color'], pp.inputs['Base Color']); pp.inputs['Roughness'].default_value = .55   # a little varnish sheen
    bpy.ops.mesh.primitive_plane_add(size=1, location=(PXC, py - .01, pz0 + PH / 2), rotation=(math.radians(90), 0, 0))
    pic = bpy.context.object; pic.name = 'portrait'; pic.scale = (PW, PH, 1); pic.data.materials.append(pm)
    # the diya on the sill, in front of the portrait
    dx, dy = PXC, Y1 + .06
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, location=(dx, dy, PZ0 + .03)); d = bpy.context.object; d.scale.z = .45
    d.data.materials.append(plain('clay', '#7A3E1E', .9))
    fl, fn, flk, _ = mat('flame'); fe = fn.new('ShaderNodeEmission'); fe.inputs['Color'].default_value = (1, .62, .25, 1); fe.inputs['Strength'].default_value = 40
    flk.new(fe.outputs['Emission'], fn['Material Output'].inputs['Surface'])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.012, location=(dx, dy, PZ0 + .075)); f = bpy.context.object; f.name = 'flame'; f.scale.z = 2.2; f.data.materials.append(fl)
    bpy.ops.object.light_add(type='POINT', location=(dx, dy - .04, PZ0 + .11)); pl = bpy.context.object
    pl.data.energy = 12; pl.data.color = (1, .62, .3); pl.data.shadow_soft_size = .02; pl['room'] = True

# the stage: a low teak takht with a white gaddi and bolsters, against the front wall under the screen
TY0, TY1 = Y1 - 1.9, Y1 - .05
TH = float(os.environ.get('STAGE_H', .14))     # the takht's height (m); the mattress and bolsters sit on it
box('takht', -1.9, 1.9, TY0, TY1, 0, TH, teak)
soft_box('gaddi', -1.82, 1.82, TY0 + .06, TY1 - .02, TH, TH + .09, cloth, .05)
bolster('bolster_back', -1.6, 1.6, TY1 - .2, TH + .21, .13, maroon)
bolster('bolster_l', -1.75, -1.25, TY0 + .45, TH + .19, .1, maroon); bolster('bolster_r', 1.25, 1.75, TY0 + .45, TH + .19, .1, maroon)
# the screen: 16:9, in a dark teak frame on the front wall
SW = float(os.environ.get('SCREEN_W', 4.0)); SH, SZ = SW * 9 / 16, float(os.environ.get('SCREEN_Z', .74))   # screen width (m) and the height of its bottom edge
FR = float(os.environ.get('FRAME', .07))      # frame border width (m)
framem = teak if FR >= .1 else plain('sheesham', '#5A3820', .5)   # a thin frame in a mid-brown wood, so it doesn't merge with the dark beams
box('frame', -SW/2 - FR, SW/2 + FR, Y1 - .06, Y1, SZ - FR, SZ + SH + FR, framem)
scr = box('screen', -SW/2, SW/2, Y1 - .07, Y1 - .06, SZ, SZ + SH, screenm)
# audience: the rug, and white floor mattresses along the sides
rug = bpy.data.meshes.new('rug'); rug.from_pydata([(-2.6, -2.9, .012), (2.6, -2.9, .012), (2.6, TY0 - .25, .012), (-2.6, TY0 - .25, .012)], [], [(0, 1, 2, 3)])
uvl = rug.uv_layers.new()
for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uvl.data[i].uv = c
ob = bpy.data.objects.new('rug', rug); scn.collection.objects.link(ob); ob.data.materials.append(rugm)
for sx in (-1, 1):
    soft_box('mattress', sx * 2.75 - .4, sx * 2.75 + .4, -2.7, 1.1, .012, .1, cloth, .03)
    bolster('bolster_side', sx * 3.25 - .05, sx * 3.25 + .05, 0, .2, .1, maroon).scale = (1, 1, 1)
for k, x in enumerate((-.9, .9)):                                 # two floor cushions in front of us
    soft_box('cushion', x - .32, x + .32, -1.3, -.75, .012, .13, maroon, .05)
# a brass hanging lamp over the middle of the room
bpy.ops.mesh.primitive_uv_sphere_add(radius=.16, location=(0, -.4, 2.55)); lamp = bpy.context.object; lamp.scale.z = .7; lamp.data.materials.append(brass)
box('chain', -.005, .005, -.405, -.395, 2.65, H - .2, brass)

# ---------- light ----------
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True; world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0
def light(kind, loc, energy, color, size=.2, rot=None, room=True):
    bpy.ops.object.light_add(type=kind, location=loc); o = bpy.context.object; o.data.energy = energy; o.data.color = color
    if kind == 'AREA': o.data.size = size
    else: o.data.shadow_soft_size = size
    if rot: o.rotation_euler = rot
    o['room'] = room; return o
light('POINT', (0, -.4, 2.35), 90, (1, .78, .55), .12)                       # the hanging lamp, glowing down
light('AREA', (0, -.2, H - .25), 220, (1, .86, .7), 4.0)                    # warm bounce from the ceiling
light('SPOT', (0, Y1 - 2.6, H - .3), 160, (1, .8, .6), .1, (math.radians(-35), 0, 0))   # soft light on the takht
for o in [ob for ob in scn.objects if ob.type == 'LIGHT' and ob.data.type == 'SPOT']: o.data.spot_size = math.radians(60); o.data.spot_blend = .8
# the screen's own light into the room (used only for the spill pass)
sl = light('AREA', (0, Y1 - .09, SZ + SH / 2), 260, (1, 1, 1), 1, (math.radians(-90), 0, 0), room=False)   # facing into the room
sl.data.shape = 'RECTANGLE'; sl.data.size = SW; sl.data.size_y = SH

# ---------- camera: sitting on the floor near the back of the room ----------
bpy.ops.object.camera_add(location=(.3, -3.05, 1.1)); cam = bpy.context.object; scn.camera = cam
target = Vector((0, Y1, SZ + SH * .30)); cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 17; cam.data.sensor_width = 36
scn.render.resolution_x = WIDTH; scn.render.resolution_y = WIDTH * 9 // 16
r = scn.render; r.engine = 'CYCLES'; c = scn.cycles; c.samples = SAMPLES; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 8; c.diffuse_bounces = 5; c.caustics_reflective = c.caustics_refractive = False
scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Punchy'
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90

# where the screen lands in the picture (the page fits the video to these corners)
from bpy_extras.object_utils import world_to_camera_view
bpy.context.view_layer.update()
corners = [Vector((-SW/2, Y1 - .07, SZ)), Vector((SW/2, Y1 - .07, SZ)), Vector((SW/2, Y1 - .07, SZ + SH)), Vector((-SW/2, Y1 - .07, SZ + SH))]
px = [[round(v.x, 5), round(1 - v.y, 5)] for v in (world_to_camera_view(scn, cam, p) for p in corners)]   # 0..1, from the top left
extra = {}
if PORTRAIT:
    pc = [Vector((PXC - PW/2, py, pz0)), Vector((PXC + PW/2, py, pz0)), Vector((PXC + PW/2, py, pz0 + PH)), Vector((PXC - PW/2, py, pz0 + PH)), Vector((PXC, Y1 - .05, PZ0 - .05))]
    extra['portrait'] = [[round(v.x, 5), round(1 - v.y, 5)] for v in (world_to_camera_view(scn, cam, p) for p in pc)]   # 4 corners, then the sill's front edge
json.dump(dict(width=WIDTH, height=WIDTH * 9 // 16, screen=px, version=int(time.time()), **extra, note='screen corners: bottom-left, bottom-right, top-right, top-left'),
          open(f'{OUT}/baithak.json', 'w'), indent=1)

# pass 1: the room with the screen dark
scn.view_settings.exposure = .3
for o in scn.objects:
    if o.type == 'LIGHT' and not o.get('room', True): o.hide_render = True
r.filepath = f'{OUT}/base.jpg'; bpy.ops.render.render(write_still=True)
# pass 2: only the screen's light (filmic off, linear, so the page can add it in)
for o in scn.objects:
    if o.type == 'LIGHT': o.hide_render = o.get('room', True)
for o in scn.objects:
    if o.name.startswith(('flame', 'screen')): o.hide_render = True
scn.view_settings.view_transform = 'Standard'; scn.view_settings.look = 'None'; scn.view_settings.exposure = 0
r.filepath = f'{OUT}/spill.jpg'; bpy.ops.render.render(write_still=True)
print('done', px)
