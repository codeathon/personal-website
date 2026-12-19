# Gallery A: a white-cube room under a diffusing skylight, Rohit's photos as frameless prints.
# Run:  python gallery_a.py VIEW RES SAMPLES OUT.png
import bpy, bmesh, math, sys
from mathutils import Vector

VIEW = sys.argv[1] if len(sys.argv) > 1 else 'entry'
RES = int(sys.argv[2]) if len(sys.argv) > 2 else 960
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 64
OUT = sys.argv[4] if len(sys.argv) > 4 else f'render-{VIEW}.png'
import os
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
PH = os.path.join(REPO, 'photos') + '/'                       # NN-large.jpg (not in git: copy them here first)
WT = os.path.join(REPO, 'textures', 'wall') + '/'

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
W, D, H = 10.0, 8.0, 4.6           # room: x -5..5, y -4..4, z 0..H
X0, X1, Y0, Y1 = -W/2, W/2, -D/2, D/2
T = .25                            # wall thickness

def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']

def box(name, x0, x1, y0, y1, z0, z1, m=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    from mathutils import Matrix
    me.transform(Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob)
    ob.location = ((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)
    if m: ob.data.materials.append(m)
    return ob

# ---------- materials ----------
# plaster walls: the Beige Wall surface in off-white, 3 m tiles, box-projected in world space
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
bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .06; bump.inputs['Distance'].default_value = .002
l.new(col.outputs['Color'], bump.inputs['Height']); l.new(bump.outputs['Normal'], p.inputs['Normal'])

ceil_m, n2, l2, p2 = mat('ceiling'); p2.inputs['Base Color'].default_value = (.82, .81, .79, 1); p2.inputs['Roughness'].default_value = .95

# polished concrete floor: cloudy grey with fine aggregate, a soft sheen that blurs reflections, saw-cut joints
conc, n, l, p = mat('concrete')
tc = n.new('ShaderNodeTexCoord')
def noise(scale, detail=6, rough=.6):
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail
    t.inputs['Roughness'].default_value = rough; l.new(tc.outputs['Object'], t.inputs['Vector']); return t
cloud = noise(.35, 8, .55); grain = noise(60, 4, .7); spot = noise(9, 3, .5)
ramp = n.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
e[0].position, e[0].color = .3, (.095, .093, .09, 1); e[1].position, e[1].color = .72, (.2, .196, .19, 1)
mix = n.new('ShaderNodeMath'); mix.operation = 'MULTIPLY_ADD'; mix.inputs[1].default_value = .25
l.new(grain.outputs['Fac'], mix.inputs[0]); l.new(cloud.outputs['Fac'], mix.inputs[2])
l.new(mix.outputs['Value'], ramp.inputs['Fac'])
# joints every 2.5 m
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
bumpf = n.new('ShaderNodeBump'); bumpf.inputs['Strength'].default_value = .04; bumpf.inputs['Distance'].default_value = .001
l.new(grain.outputs['Fac'], bumpf.inputs['Height']); l.new(bumpf.outputs['Normal'], p.inputs['Normal'])

black, _, _, pb = mat('black_metal'); pb.inputs['Base Color'].default_value = (.02, .02, .02, 1); pb.inputs['Metallic'].default_value = .6; pb.inputs['Roughness'].default_value = .45
alu, _, _, pa = mat('alu'); pa.inputs['Base Color'].default_value = (.55, .55, .56, 1); pa.inputs['Metallic'].default_value = 1; pa.inputs['Roughness'].default_value = .4
gap, _, _, pg = mat('gap'); pg.inputs['Base Color'].default_value = (.03, .03, .03, 1); pg.inputs['Roughness'].default_value = .8

# ---------- the room ----------
box('floor', X0 - T, X1 + T, Y0 - T, Y1 + T, -.2, 0, conc)
SX, SY = 3.4, 2.4                                           # skylight opening half-sizes
WELL = .9                                                   # depth of the light well
for (a, b, c, d) in [(X0, X1, Y0, -SY), (X0, X1, SY, Y1), (X0, -SX, -SY, SY), (SX, X1, -SY, SY)]:
    box('ceiling', a, b, c, d, H, H + WELL, ceil_m)   # the slab is as deep as the light well, so its edges are the well's sides
# walls (a doorway in the back wall to a second room), with a 1 cm shadow gap at the floor instead of a skirting board
DW, DH, DX = 2.2, 3.2, 2.6
box('wall_front', X0 - T, X1 + T, Y1, Y1 + T, .012, H + .3, plaster)
box('wall_left', X0 - T, X0, Y0, Y1, .012, H + .3, plaster)
box('wall_right', X1, X1 + T, Y0, Y1, .012, H + .3, plaster)
box('wall_back_a', X0 - T, DX - DW/2, Y0 - T, Y0, .012, H + .3, plaster)
box('wall_back_b', DX + DW/2, X1 + T, Y0 - T, Y0, .012, H + .3, plaster)
box('wall_back_top', DX - DW/2, DX + DW/2, Y0 - T, Y0, DH, H + .3, plaster)
for (a, b, c, d) in [(X0 - .01, X1 + .01, Y1 - .006, Y1), (X0, X0 + .006, Y0, Y1), (X1 - .006, X1, Y0, Y1)]:
    box('gap', a, b, c, d, 0, .012, gap)
# the next room, seen through the doorway
box('room2_floor', DX - 3, DX + 3, Y0 - 6, Y0 - T, -.2, 0, conc)
box('room2_back', DX - 3, DX + 3, Y0 - 6.2, Y0 - 6, 0, H, plaster)
box('room2_l', DX - 3.2, DX - 3, Y0 - 6, Y0 - T, 0, H, plaster)
box('room2_r', DX + 3, DX + 3.2, Y0 - 6, Y0 - T, 0, H, plaster)
box('room2_ceil', DX - 3.2, DX + 3.2, Y0 - 6.2, Y0 - T, H, H + .2, ceil_m)

# ---------- daylight: a laylight (fabric diffuser) at the top of the well, lit by the sky ----------
lay, n, l, p = mat('laylight')
em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, .985, .96, 1); em.inputs['Strength'].default_value = 2.6
out = n['Material Output']; l.new(em.outputs['Emission'], out.inputs['Surface'])
lp = box('laylight', -SX, SX, -SY, SY, H + WELL - .02, H + WELL, lay)
# fine diffuser seams across the laylight
for i in range(1, 6):
    x = -SX + i * (2 * SX / 6); box('seam', x - .012, x + .012, -SY, SY, H + WELL - .05, H + WELL - .02, alu)
for j in range(1, 3):
    y = -SY + j * (2 * SY / 3); box('seam', -SX, SX, y - .012, y + .012, H + WELL - .05, H + WELL - .02, alu)
# area light just under it so the room is lit efficiently (the panel itself is what you see)
bpy.ops.object.light_add(type='AREA', location=(0, 0, H + WELL - .06))
al = bpy.context.object; al.data.shape = 'RECTANGLE'; al.data.size = 2 * SX; al.data.size_y = 2 * SY
al.data.energy = 600; al.data.color = (1, .975, .94); al.visible_camera = False
# daylight in the second room
bpy.ops.object.light_add(type='AREA', location=(DX, Y0 - 3.2, H - .05)); a2 = bpy.context.object
a2.data.size = 4; a2.data.size_y = 4; a2.data.energy = 260; a2.data.color = (1, .97, .93)
# soft sky for reflections
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.6, .62, .65, 1); world.node_tree.nodes['Background'].inputs['Strength'].default_value = .15

# ---------- prints: frameless, face-mounted on a 3 cm aluminium subframe, held 2 cm off the wall ----------
def print_on(wall, u, zc, width, file, aspect):
    h = width / aspect; m, n, l, p = mat('photo_' + file)
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(PH + file); l.new(t.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .72; p.inputs['Specular IOR Level'].default_value = .22
    # textured fine-art paper (cotton rag): a soft pebbled tooth about 1 mm across, with finer fibres in it
    geo = n.new('ShaderNodeNewGeometry')
    tooth = n.new('ShaderNodeTexVoronoi'); tooth.inputs['Scale'].default_value = 900; tooth.feature = 'SMOOTH_F1'
    l.new(geo.outputs['Position'], tooth.inputs['Vector'])
    fib = n.new('ShaderNodeTexNoise'); fib.inputs['Scale'].default_value = 2600; fib.inputs['Detail'].default_value = 3
    l.new(geo.outputs['Position'], fib.inputs['Vector'])
    hm = n.new('ShaderNodeMath'); hm.operation = 'MULTIPLY_ADD'; hm.inputs[1].default_value = .45
    l.new(fib.outputs['Fac'], hm.inputs[0]); l.new(tooth.outputs['Distance'], hm.inputs[2])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .0004
    l.new(hm.outputs['Value'], bp.inputs['Height']); l.new(bp.outputs['Normal'], p.inputs['Normal'])
    me = bpy.data.meshes.new('photo'); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=.5); bm.to_mesh(me); bm.free()
    uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (v.x + .5, v.y + .5)
    ph = bpy.data.objects.new('photo', me); scn.collection.objects.link(ph); ph.data.materials.append(m)
    ph.scale = (width, h, 1)
    depth = .045
    if wall == 'front':   ph.location = (u, Y1 - depth, zc); ph.rotation_euler = (math.radians(90), 0, math.radians(180)); sub = box('sub', u - width/2 + .02, u + width/2 - .02, Y1 - depth, Y1, zc - h/2 + .02, zc + h/2 - .02, alu)
    elif wall == 'left':  ph.location = (X0 + depth, u, zc); ph.rotation_euler = (math.radians(90), 0, math.radians(-90)); sub = box('sub', X0, X0 + depth, u - width/2 + .02, u + width/2 - .02, zc - h/2 + .02, zc + h/2 - .02, alu)
    elif wall == 'right': ph.location = (X1 - depth, u, zc); ph.rotation_euler = (math.radians(90), 0, math.radians(90)); sub = box('sub', X1 - depth, X1, u - width/2 + .02, u + width/2 - .02, zc - h/2 + .02, zc + h/2 - .02, alu)
    # print edge (the photo is mounted on 3 mm dibond)
    if wall == 'front': box('edge', u - width/2, u + width/2, Y1 - depth - .003 + .0005, Y1 - depth + .0005, zc - h/2, zc + h/2, black)
    elif wall == 'left': box('edge', X0 + depth - .0005, X0 + depth + .003 - .0005, u - width/2, u + width/2, zc - h/2, zc + h/2, black)
    else: box('edge', X1 - depth - .003 + .0005, X1 - depth + .0005, u - width/2, u + width/2, zc - h/2, zc + h/2, black)
    ph.location += {'front': Vector((0, -.0031, 0)), 'left': Vector((.0031, 0, 0)), 'right': Vector((-.0031, 0, 0))}[wall]
    return h

C = 1.55   # centre line of the prints
prints = [('front', 0, 4.0, '11-large.jpg', 2754/1070),
          ('left', 1.9, 1.35, '01-large.jpg', 1.5), ('left', -.2, 1.35, '10-large.jpg', 1.5), ('left', -2.3, 1.35, '02-large.jpg', 1.5),
          ('right', 2.3, 1.35, '2479-large.jpg', 1.5), ('right', .2, 1.35, '03-large.jpg', 1616/1080), ('right', -1.9, 1.35, '04-large.jpg', 1.5)]
for w, u, wd, f, ar in prints: print_on(w, u, C, wd, f, ar)

# ---------- track lighting: two black rails, one spot per print ----------
for x in (-3.6, 3.6):
    box('track', x - .02, x + .02, -3.6, 3.6, H - .035, H, black)
box('track', -3.3, 3.3, 2.9 - .02, 2.9 + .02, H - .035, H, black)
def spot(pos, aim, size, power=240):
    bpy.ops.object.light_add(type='SPOT', location=pos); s = bpy.context.object
    s.data.energy = power; s.data.spot_size = math.radians(size); s.data.spot_blend = .45; s.data.shadow_soft_size = .03
    s.data.color = (1, .93, .84)
    dvec = Vector(aim) - Vector(pos); s.rotation_euler = dvec.to_track_quat('-Z', 'Y').to_euler()
    # the fixture: a short black can on a stem
    cyl = bpy.data.meshes.new('can'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=.045, radius2=.045, depth=.16)
    bm.to_mesh(cyl); bm.free(); c = bpy.data.objects.new('can', cyl); scn.collection.objects.link(c); c.data.materials.append(black)
    c.location = Vector(pos) + dvec.normalized() * -.06; c.rotation_euler = s.rotation_euler
    box('stem', pos[0] - .008, pos[0] + .008, pos[1] - .008, pos[1] + .008, pos[2] + .02, H - .03, black)
for w, u, wd, f, ar in prints:
    if w == 'front':
        for du in (-1.2, 0, 1.2): spot((u + du, 2.9, H - .25), (u + du * .85, Y1, C), 34, 190)
    elif w == 'left':  spot((-3.6, u, H - .25), (X0, u, C), 36)
    else:              spot((3.6, u, H - .25), (X1, u, C), 36)

# ---------- bench ----------
bpy.ops.import_scene.gltf(filepath=os.path.join(REPO, 'models', 'bench', 'scene.gltf'))
objs = [o for o in bpy.context.selected_objects]
root = [o for o in objs if o.parent is None][0]
bpy.context.view_layer.update()
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for o in objs:
    if o.type == 'MESH':
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
s = .45 / (mx.z - mn.z); root.scale = root.scale * s
bpy.context.view_layer.update()
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for o in objs:
    if o.type == 'MESH':
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
if (mx.y - mn.y) > (mx.x - mn.x): root.rotation_euler.z += math.radians(90); bpy.context.view_layer.update()
mn = Vector((1e9,) * 3); mx = Vector((-1e9,) * 3)
for o in objs:
    if o.type == 'MESH':
        for v in o.bound_box:
            w = o.matrix_world @ Vector(v); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
root.location += Vector((-(mn.x + mx.x)/2, .6 - (mn.y + mx.y)/2, -mn.z))

# ---------- camera ----------
VIEWS = {
    'entry': ((0.3, -3.5, 1.6), (0, 4, 1.6), 18),
    'corner': ((3.4, -2.9, 1.62), (-2.2, 3.0, 1.55), 26),
    'left': ((1.8, 1.0, 1.6), (-5, -.3, 1.55), 30),
    'close': ((-2.6, 1.3, 1.55), (.6, 4, 1.5), 32),
    'back': ((-1.5, 3.2, 1.62), (2.2, -4.5, 1.6), 24),
    'detail': ((-4.05, .35, 1.62), (-5, -.45, 1.5), 50),
}
pos, look, lens = VIEWS[VIEW]
bpy.ops.object.camera_add(location=pos); cam = bpy.context.object; scn.camera = cam
d = Vector(look) - Vector(pos); d.z = 0 if VIEW not in ('close', 'detail') else d.z   # level camera: vertical lines stay vertical
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; cam.data.sensor_width = 36
cam.data.shift_y = {'entry': .07, 'corner': .06, 'back': .06}.get(VIEW, 0)

# ---------- render ----------
scn.render.engine = 'CYCLES'; c = scn.cycles
c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 8; c.diffuse_bounces = 5; c.glossy_bounces = 3; c.transmission_bounces = 2; c.caustics_reflective = False; c.caustics_refractive = False
c.light_sampling_threshold = .01
scn.render.resolution_x = RES; scn.render.resolution_y = int(RES * .625); scn.render.resolution_percentage = 100
scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Punchy'; scn.view_settings.exposure = float(sys.argv[5]) if len(sys.argv) > 5 else 0
scn.render.filepath = OUT; scn.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('done', OUT)
