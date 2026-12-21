# Rooms 2-5 of the gallery: one script, a description per room (shape, walls, floor, light, prints).
# Run:  python rooms.py ROOM VIEW RES SAMPLES OUT.png [EXPOSURE]
#   ROOM: beach | moss | graphite | trailhead
import bpy, bmesh, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector, Matrix

ROOM = sys.argv[1]; VIEW = sys.argv[2] if len(sys.argv) > 2 else 'entry'
RES = int(sys.argv[3]) if len(sys.argv) > 3 else 960
SAMPLES = int(sys.argv[4]) if len(sys.argv) > 4 else 64
OUT = sys.argv[5] if len(sys.argv) > 5 else f'{ROOM}-{VIEW}.png'
EXPO = float(sys.argv[6]) if len(sys.argv) > 6 else None
PH = os.environ.get('PHOTOS', '/home/claude/roomphotos') + '/'

from room_defs import ROOMS, L, mat, wall_material, floor_material
R = ROOMS[ROOM]
W, D, H = R['W'], R['D'], R['H']; X0, X1, Y0, Y1 = -W/2, W/2, -D/2, D/2; T = .25

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene

def box(name, x0, x1, y0, y1, z0, z1, m=None):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bm.to_mesh(me); bm.free()
    me.transform(Matrix.Diagonal((x1 - x0, y1 - y0, z1 - z0, 1)))
    ob = bpy.data.objects.new(name, me); scn.collection.objects.link(ob); ob.location = ((x0 + x1)/2, (y0 + y1)/2, (z0 + z1)/2)
    if m: ob.data.materials.append(m)
    return ob

wallm = wall_material(R['wall'], R['wallc']); floorm = floor_material(R['floor'], R['floorc'])
ceilm, _, _, pc = mat('ceiling'); pc.inputs['Base Color'].default_value = L(R['ceil']); pc.inputs['Roughness'].default_value = .95
black, _, _, pb = mat('black'); pb.inputs['Base Color'].default_value = (.02, .02, .02, 1); pb.inputs['Metallic'].default_value = .6; pb.inputs['Roughness'].default_value = .45
alu, _, _, pa = mat('alu'); pa.inputs['Base Color'].default_value = (.55, .55, .56, 1); pa.inputs['Metallic'].default_value = 1; pa.inputs['Roughness'].default_value = .4
glass, _, _, pg = mat('glass'); pg.inputs['Transmission Weight'].default_value = 1; pg.inputs['Roughness'].default_value = 0; pg.inputs['IOR'].default_value = 1.0

# ---------- shell ----------
box('floor', X0 - T, X1 + T, Y0 - T, Y1 + T, -.2, 0, floorm)
if 'skylight' in R:
    sx, sy, well = R['skylight']
    for (a, b, c, d) in [(X0 - T, X1 + T, Y0 - T, -sy), (X0 - T, X1 + T, sy, Y1 + T), (X0 - T, -sx, -sy, sy), (sx, X1 + T, -sy, sy)]:
        box('ceiling', a, b, c, d, H, H + well, ceilm)
    lay, n, l, _ = mat('laylight'); em = n.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1, .985, .96, 1)
    em.inputs['Strength'].default_value = 1.5 * R['sky']; l.new(em.outputs['Emission'], n['Material Output'].inputs['Surface'])
    box('laylight', -sx, sx, -sy, sy, H + well - .02, H + well, lay)
    bpy.ops.object.light_add(type='AREA', location=(0, 0, H + well - .06)); al = bpy.context.object
    al.data.shape = 'RECTANGLE'; al.data.size = 2 * sx; al.data.size_y = 2 * sy; al.data.energy = 600 * R['sky'] * (sx * sy) / 8.2 * R.get('fill', 1)   # fill: more daylight than the panel's size suggests; al.data.color = (1, .975, .94); al.visible_camera = False
else:
    box('ceiling', X0 - T, X1 + T, Y0 - T, Y1 + T, H, H + .3, ceilm)

box('wall_front', X0 - T, X1 + T, Y1, Y1 + T, 0, H + .3, wallm)
box('wall_back', X0 - T, X1 + T, Y0 - T, Y0, 0, H + .3, wallm)
box('wall_left', X0 - T, X0, Y0, Y1, 0, H + .3, wallm)
if R.get('clerestory'):      # a band of high windows along the right wall, steel mullions every 1.5 m
    z0, z1 = H - 1.05, H - .2
    box('wall_right_lo', X1, X1 + T, Y0, Y1, 0, z0, wallm); box('wall_right_hi', X1, X1 + T, Y0, Y1, z1, H + .3, wallm)
    box('sill', X1 - .05, X1 + T, Y0, Y1, z0 - .03, z0, wallm)
    y = Y0
    while y <= Y1 + .01:
        box('mullion', X1 + .1, X1 + .16, y - .03, y + .03, z0, z1, black); y += 1.5
elif 'window' in R:         # one big window in the right wall
    ya, yb, za, zb = R['window']
    box('wall_right_a', X1, X1 + T, Y0, ya, 0, H + .3, wallm); box('wall_right_b', X1, X1 + T, yb, Y1, 0, H + .3, wallm)
    box('wall_right_lo', X1, X1 + T, ya, yb, 0, za, wallm); box('wall_right_hi', X1, X1 + T, ya, yb, zb, H + .3, wallm)
    box('sill', X1 - .06, X1 + T, ya, yb, za - .04, za, floorm)
    for yy in (ya, (ya + yb) / 2, yb): box('frame', X1 + .08, X1 + .14, yy - .035, yy + .035, za, zb, black)
    for zz in (za, zb): box('frame', X1 + .08, X1 + .14, ya, yb, zz - .035, zz + .035, black)
    # outside: a far ground and a low ridge, so the window shows a view, not a void
    grd, n, l, pgd = mat('outside'); pgd.inputs['Base Color'].default_value = L('#9C8467'); pgd.inputs['Roughness'].default_value = 1
    box('ground_out', X1 + T, X1 + 60, Y0 - 40, Y1 + 40, -.4, -.3, grd)
else:
    box('wall_right', X1, X1 + T, Y0, Y1, 0, H + .3, wallm)

# daylight from outside
world = bpy.data.worlds.new('w'); scn.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']
if 'sun' in R:
    bg.inputs['Color'].default_value = (.55, .68, .9, 1); bg.inputs['Strength'].default_value = .5 * R['sky']
    bpy.ops.object.light_add(type='SUN'); sun = bpy.context.object
    sun.rotation_euler = tuple(math.radians(a) for a in R['sun'])
    sun.data.energy = R['sunpow']; sun.data.angle = math.radians(1.2); sun.data.color = R.get('sunc', (1, .95, .88))
else:
    bg.inputs['Color'].default_value = (.6, .62, .65, 1); bg.inputs['Strength'].default_value = .1

# soft fill from the clerestory/window: an area light just inside the opening, so the room is evenly lit
if R.get('clerestory'):
    bpy.ops.object.light_add(type='AREA', location=(X1 - .02, 0, H - .62)); a = bpy.context.object
    a.data.shape = 'RECTANGLE'; a.data.size = .8; a.data.size_y = D; a.data.energy = 900; a.data.color = (.95, .97, 1)
    a.rotation_euler = (0, math.radians(90), 0)   # facing into the room; a.visible_camera = False
elif 'window' in R:
    ya, yb, za, zb = R['window']
    bpy.ops.object.light_add(type='AREA', location=(X1 - .02, (ya + yb) / 2, (za + zb) / 2)); a = bpy.context.object
    a.data.shape = 'RECTANGLE'; a.data.size = zb - za; a.data.size_y = yb - ya; a.data.energy = 260; a.data.color = (1, .9, .78)
    a.rotation_euler = (0, math.radians(90), 0); a.visible_camera = False

# ---------- prints ----------
def photo_material(file):
    m, n, l, p = mat('photo_' + file)
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(PH + file + '.jpg'); l.new(t.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .72; p.inputs['Specular IOR Level'].default_value = .22
    geo = n.new('ShaderNodeNewGeometry')
    tooth = n.new('ShaderNodeTexVoronoi'); tooth.inputs['Scale'].default_value = 900; tooth.feature = 'SMOOTH_F1'; l.new(geo.outputs['Position'], tooth.inputs['Vector'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .3; bp.inputs['Distance'].default_value = .0004
    l.new(tooth.outputs['Distance'], bp.inputs['Height']); l.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m

WALLS = {   # inward normal, the viewer's right when facing the wall, a point on the wall
    'front': (Vector((0, -1, 0)), Vector((1, 0, 0)), Vector((0, Y1, 0))),
    'back':  (Vector((0, 1, 0)), Vector((-1, 0, 0)), Vector((0, Y0, 0))),
    'left':  (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((X0, 0, 0))),
    'right': (Vector((-1, 0, 0)), Vector((0, -1, 0)), Vector((X1, 0, 0))),
}
def hang(wall, u, zc, w, h, file):
    nrm, rt, o = WALLS[wall]; up = Vector((0, 0, 1))
    c = o + rt * u + up * zc
    face = c + nrm * .045
    me = bpy.data.meshes.new('photo')
    vs = [face - rt * w/2 - up * h/2, face + rt * w/2 - up * h/2, face + rt * w/2 + up * h/2, face - rt * w/2 + up * h/2]
    me.from_pydata([tuple(v) for v in vs], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for li, q in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[li].uv = q
    ob = bpy.data.objects.new('photo', me); scn.collection.objects.link(ob); ob.data.materials.append(photo_material(file))
    # dibond edge and aluminium subframe behind it
    def wbox(name, a, b, depth0, depth1, z0, z1, m):
        p0 = o + rt * a + nrm * depth0; p1 = o + rt * b + nrm * depth1
        box(name, min(p0.x, p1.x), max(p0.x, p1.x), min(p0.y, p1.y), max(p0.y, p1.y), z0, z1, m)
    wbox('edge', u - w/2, u + w/2, .042 - .0001, .0447, zc - h/2, zc + h/2, black)
    wbox('sub', u - w/2 + .03, u + w/2 - .03, 0, .042, zc - h/2 + .03, zc + h/2 - .03, alu)
    return c

def spot(pos, aim, size, power):
    bpy.ops.object.light_add(type='SPOT', location=pos); s = bpy.context.object
    s.data.energy = power; s.data.spot_size = math.radians(size); s.data.spot_blend = .6; s.data.shadow_soft_size = .03; s.data.color = R['spotc']
    dv = Vector(aim) - Vector(pos); s.rotation_euler = dv.to_track_quat('-Z', 'Y').to_euler()
    cyl = bpy.data.meshes.new('can'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=.045, radius2=.045, depth=.16)
    bm.to_mesh(cyl); bm.free(); c = bpy.data.objects.new('can', cyl); scn.collection.objects.link(c); c.data.materials.append(black)
    c.location = Vector(pos) - dv.normalized() * .1; c.rotation_euler = s.rotation_euler   # the lamp sits just in front of the can's mouth
    box('stem', pos[0] - .008, pos[0] + .008, pos[1] - .008, pos[1] + .008, pos[2] + .02, H - .03, black)

C = R['C']; reach = min(1.6, .32 * H + .3)         # spots hang this far out from the wall they light
for wall, items in R['prints'].items():
    nrm, rt, o = WALLS[wall]
    length = W if wall in ('front', 'back') else D
    a, b = R.get('margin', {}).get(wall, (.8, .8))  # space kept clear at the wall's left and right ends
    sizes = [(s, s / ar) if ar >= 1 else (s * ar, s) for _, ar, s in items]
    total = sum(w for w, _ in sizes); gap = (length - a - b - total) / (len(items) + 1)
    u = -length / 2 + a + gap
    for (file, ar, s), (w, h) in zip(items, sizes):
        c = hang(wall, u + w/2, C, w, h, file)
        lamp = c + nrm * reach; lamp.z = H - .25
        spot(tuple(lamp), tuple(c), R.get('spotsize', 34) + (6 if w > 2 else 0), R['spotpow'] * (1.5 if w > 2 else 1))
        u += w + gap
    # the track the spots hang from
    p0 = o + nrm * reach + rt * (-length/2 + .5); p1 = o + nrm * reach + rt * (length/2 - .5)
    box('track', min(p0.x, p1.x) - .02, max(p0.x, p1.x) + .02, min(p0.y, p1.y) - .02, max(p0.y, p1.y) + .02, H - .035, H, black)

# ---------- a bench to suit the room ----------
kind, (bx, by) = R['bench']
if kind == 'driftwood':
    dw, n, l, p = mat('driftwood'); p.inputs['Base Color'].default_value = L('#A39784'); p.inputs['Roughness'].default_value = .85
    box('bench', bx - .22, bx + .22, by - 1.1, by + 1.1, .38, .46, dw); box('leg', bx - .2, bx + .2, by - .9, by - .78, 0, .38, dw); box('leg', bx - .2, bx + .2, by + .78, by + .9, 0, .38, dw)
elif kind == 'stone':
    st, n, l, p = mat('stone'); p.inputs['Base Color'].default_value = L('#4A4C48'); p.inputs['Roughness'].default_value = .7
    box('bench', bx - 1.0, bx + 1.0, by - .24, by + .24, 0, .44, st)
elif kind == 'steel':
    oak, n, l, p = mat('oakseat'); p.inputs['Base Color'].default_value = L('#3B2A1E'); p.inputs['Roughness'].default_value = .45
    box('bench', bx - 1.2, bx + 1.2, by - .22, by + .22, .40, .45, oak)
    for x in (bx - 1.05, bx + 1.05): box('leg', x - .02, x + .02, by - .2, by + .2, 0, .40, black)
else:
    tb, n, l, p = mat('timberbench'); p.inputs['Base Color'].default_value = L('#5B3E27'); p.inputs['Roughness'].default_value = .6
    box('bench', bx - 1.0, bx + 1.0, by - .25, by + .25, .36, .46, tb)
    for x in (bx - .85, bx + .85): box('leg', x - .06, x + .06, by - .22, by + .22, 0, .36, tb)

# ---------- camera and render ----------
pos, look, lens = R['cam']
bpy.ops.object.camera_add(location=pos); cam = bpy.context.object; scn.camera = cam
d = Vector(look) - Vector(pos); d.z = 0
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; cam.data.sensor_width = 36; cam.data.shift_y = .05
scn.render.engine = 'CYCLES'; c = scn.cycles
c.samples = SAMPLES; c.use_adaptive_sampling = True; c.adaptive_threshold = .02
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 8; c.diffuse_bounces = 5; c.glossy_bounces = 3; c.caustics_reflective = False; c.caustics_refractive = False
c.light_sampling_threshold = .01
scn.render.resolution_x = RES; scn.render.resolution_y = int(RES * .625)
scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Punchy'
scn.view_settings.exposure = EXPO if EXPO is not None else R['expo']
scn.render.filepath = OUT; scn.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
print('done', OUT)
