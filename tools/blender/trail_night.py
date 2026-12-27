# The journal's front page: the trail outside the courtyard at night, lamps along it, a wide empty sky (the page draws the rides there).
# Run:  python trail_night.py OUT.jpg WIDTH HEIGHT SAMPLES
import bpy, bmesh, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from room_defs import L, mat, wall_material
OUT, WW, HH, SAMPLES = sys.argv[1], *map(int, sys.argv[2:5])
bpy.ops.wm.read_factory_settings(use_empty=True); scn = bpy.context.scene
def emit(name, col, s):
    m, n, l, _ = mat(name); e = n.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*col, 1); e.inputs['Strength'].default_value = s; l.new(e.outputs[0], n['Material Output'].inputs['Surface']); return m
def trail(v): return 1.1*math.sin(v*.16 + .4)*min(1, v/6) + .9*math.sin(v*.07)
def land(u, v):
    k = min(1, abs(u - trail(v))/1.3); h = (.10*math.sin(u*.9 + v*.4) + .06*math.sin(u*2.3 - v*.9) + .5*math.sin(u*.21 + 1)*min(1, v/12))*k
    b = max(0, v - 26); s = 1 - math.exp(-b/26); return h + s*(4.2 + 2.6*math.sin(u*.075 + .9) + 1.5*math.sin(u*.17 + v*.05) + .6*math.sin(u*.47 + v*.16) + .18*math.sin(u*.9 + v*.11 + 2*math.sin(u*.13)))
sand = wall_material('adobe', '#8A5F42'); me = bpy.data.meshes.new('land'); bm = bmesh.new(); NX, NY = 420, 300; vs = []
for j in range(NY):
    v = (j/(NY - 1))**2.1*120 - 1; w = 9 + max(0, v)*2.4; vs.append([bm.verts.new((u, v, land(u, v))) for u in [((i/(NX - 1)) - .5)*w for i in range(NX)]])
for j in range(NY - 1):
    for i in range(NX - 1): bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i])).smooth = True
bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new('land', me); scn.collection.objects.link(ob); me.materials.append(sand)
at = me.color_attributes.new('trail', 'FLOAT_COLOR', 'POINT')
for vx, cd in zip(me.vertices, at.data):
    v, u = vx.co.y, vx.co.x; w = .5 + .07*math.sin(v*1.7); t = min(1, max(0, (w + .3 - abs(u - trail(v)))/.4)); t = t*t*(3 - 2*t)*(1 if v < 30 else max(0, 1 - (v - 30)/12)); cd.color = (t, t, t, 1)
nt = sand.node_tree; n, l = nt.nodes, nt.links; bc = n['Principled BSDF'].inputs['Base Color']; src = bc.links[0].from_socket
va = n.new('ShaderNodeVertexColor'); va.layer_name = 'trail'; mx = n.new('ShaderNodeMixRGB'); l.new(va.outputs['Color'], mx.inputs['Fac']); l.new(src, mx.inputs['Color1']); mx.inputs['Color2'].default_value = L('#B99068'); l.new(mx.outputs[0], bc)
clay = mat('clay'); clay[3].inputs['Base Color'].default_value = L('#7A3E1E'); flame = emit('flame', (1, .62, .25), 40)
for k, v in enumerate((3.2, 5.4, 8.2, 11.8, 16.5, 22.5, 30)):
    x = trail(v) + (.85 if k % 2 else -.85); z = land(x, v)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.07, location=(x, v, z + .03)); o = bpy.context.object; o.scale.z = .45; o.data.materials.append(clay[0])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.018, location=(x, v, z + .1)); o = bpy.context.object; o.scale.z = 2.3; o.data.materials.append(flame)
    bpy.ops.object.light_add(type='POINT', location=(x, v, z + .22)); o = bpy.context.object; o.data.energy = 14 + v*1.4; o.data.color = (1, .6, .28); o.data.shadow_soft_size = .03
bpy.ops.object.light_add(type='SUN', rotation=(math.radians(58), 0, math.radians(-50))); o = bpy.context.object; o.data.energy = .6; o.data.color = (.6, .72, 1); o.data.angle = .02
wd = bpy.data.worlds.new('w'); scn.world = wd; wd.use_nodes = True; n, l = wd.node_tree.nodes, wd.node_tree.links
tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); rp = n.new('ShaderNodeValToRGB'); l.new(tc.outputs['Generated'], sp.inputs[0]); l.new(sp.outputs['Z'], rp.inputs[0])
e = rp.color_ramp.elements; e[0].position = 0; e[0].color = L('#7A5A70'); e[1].position = .8; e[1].color = L('#070B1C')
for q, c in ((.08, '#4A4468'), (.2, '#232C54'), (.42, '#101836')): k = e.new(q); k.color = L(c)
l.new(rp.outputs[0], n['Background'].inputs[0]); n['Background'].inputs['Strength'].default_value = .55
bpy.ops.object.camera_add(location=(0, -.6, 1.75)); cam = bpy.context.object; scn.camera = cam; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'
tall = HH > WW; cam.data.lens = 30 if tall else 24; cam.rotation_euler = (math.radians(90 + (24 if tall else 13.5)), 0, 0)
r = scn.render; r.resolution_x, r.resolution_y = WW, HH; r.engine = 'CYCLES'; c = scn.cycles; c.samples = SAMPLES; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.sample_clamp_indirect = 5
scn.view_settings.view_transform = 'AgX'; scn.view_settings.look = 'AgX - Punchy'; scn.view_settings.exposure = .9
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92; r.filepath = OUT; bpy.ops.render.render(write_still=True); print('done')
