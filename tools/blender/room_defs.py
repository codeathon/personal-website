# The four themed rooms (2-5): shape, surfaces, light and photos. Used by rooms.py (still renders) and bake_room.py (the web bake).
import bpy, math
from mathutils import Vector

L = lambda h: tuple((int(h[i:i+2], 16) / 255) ** 2.2 for i in (1, 3, 5)) + (1,)   # sRGB hex to linear

# ---------- the rooms ----------
# walls: front (y = D/2, facing the camera), left (x = -W/2), right (x = W/2), back (y = -D/2)
# each print: (file, aspect, size)  size = width for landscape, height for portrait
# the doorways: one at each end of the back wall, 1.6 m wide; the one towards +x leads to the next room, the other to the one before
DOOR_W, DOOR_INSET = 1.6, 1.25
def door_h(H): return min(2.7, H - .6)

# what each room is called on the site, and a line describing each photo for screen readers
TITLES = {'beach': 'Pacific edge', 'moss': 'Water and forest', 'graphite': 'City lines', 'trailhead': 'Out there'}
ALT = {
  'DSC02268': 'The sun setting into the Pacific under burning cloud, a signpost in silhouette', 'DSC00518': 'A rainbow over the surf on a rocky coast',
  'DSC00524': 'A rainbow over picnic tables on the coast', 'DSC02473': 'Haystack Rock mirrored in wet sand at low tide',
  'DSC02487': 'A boulder in the shallows with misty hills behind', 'DSC03206': 'Dusk over a calm bay, the sky orange to blue',
  'DSC02044': 'The Golden Gate Bridge seen through cypress trees above the bay',
  'DSC01907': 'A purple thistle flower against dark pines', 'DSC02709': 'A waterfall pouring out of darkness',
  'DSC02862': 'A stream tumbling over mossy rocks', 'DSC03115': 'A meadow of white wildflowers below green hills',
  'DSC02148': 'A river winding through a forested canyon', 'DSC02081': 'A river curving through a green valley in hazy light',
  'DSC03908': 'Pine trees mirrored in a still lake', 'DSC01959': 'Green hills falling away into mist',
  'DSC04864': 'Green trees reflected in a lake under a dark sky', 'DSC02735': 'A thin waterfall falling past dark trees', 'DSC01372': 'Snow-capped peaks catching pink light',
  'DSC01908': 'A Golden Gate Bridge tower rising from the headland', 'DSC03660': 'Traffic on a freeway into downtown, in black and white',
  'DSC01740': 'The Golden Gate Bridge above a seawall and waves', 'DSC01744': 'San Francisco across the bay from the Presidio',
  'DSC02539': 'A city stretched out under big clouds', 'DSC03576': 'A fountain in a city park with towers behind',
  'DSC00246': 'Railway tracks running into the distance', 'DSC01351': 'A highway heading towards snowy mountains',
  'DSC01551': 'A railway line beside an orchard in blossom', 'DSC00285': 'A railway line seen through a wire fence', 'DSC04810': 'A fountain lit up on a lake at night',
  'IMG_8292': 'Wading up a narrow red-rock canyon', 'IMG_0029': 'Riding a gravel road above a wide valley',
  'IMG_1124': 'A cyclist on a mountain road under blue sky', 'IMG_6622': 'A lone rider on a long road towards snowy peaks',
  'IMG_9807': 'Riding through falling snow', 'IMG_8722': 'A road climbing a red hillside under puffy clouds',
  'IMG_3737': 'A highway at dusk with its centre line glowing', 'IMG_9101': 'Riding a dirt trail through pine trees',
}

ROOMS = {
  'beach': dict(   # Pacific edge: a long, narrow beach house, limewashed walls, bleached oak, daylight from high windows
    W=6.2, D=12.0, H=3.9, wall='limewash', wallc='#ECE6DA', floor='oak', floorc='#C9B79C', ceil='#F1EDE6',
    clerestory=True, sun=(-35, 0, -55), sunpow=3.2, sky=1.0, spotpow=150, spotc=(1, .94, .86), expo=-.6,
    prints={'front': [('DSC02268', 1.5, 2.3)],
            'left': [('DSC03292', 1.5, 1.25), ('DSC00524', 1.5, 1.25), ('DSC02473', .667, 1.35), ('DSC02487', 1.5, 1.25)],
            'right': [('DSC03206', 1.5, 1.25), ('DSC02044', 1.5, 1.25)]},
    margin={'left': (2.2, .9), 'right': (3.2, 2.0)}, C=1.5,
    cam=((1.2, -5.3, 1.6), (-.4, 6, 1.5), 19), bench=('driftwood', (.9, 1.0))),
  'moss': dict(    # Water and forest: a smaller, lower room in deep sage limewash, slate floor, dim and warm
    W=8.0, D=7.0, H=3.6, wall='limewash', wallc='#66745F', floor='slate', floorc='#2E302E', ceil='#3E453C',
    skylight=(1.3, .9, .45), sky=.2, fill=4.5, spotpow=200, spotc=(1, .9, .78), expo=.75,
    prints={'front': [('DSC01907', .667, 1.4), ('DSC02709', .667, 1.4), ('DSC02862', .667, 1.4)],
            'left': [('DSC03115', 1.5, 1.2), ('DSC02148', .667, 1.3), ('DSC02081', 1.5, 1.2)],
            'right': [('DSC03908', 1.5, 1.2), ('DSC01959', .667, 1.3), ('DSC04864', 1.5, 1.2)],
            'back': [('DSC02735', 1.5, 1.05), ('DSC01372', 1.5, 1.05)]},
    margin={'left': (1.2, .6), 'right': (1.2, .6), 'back': (2.4, 2.4)}, C=1.5,
    cam=((1.0, -3.0, 1.6), (-.6, 4, 1.5), 17), bench=('stone', (0, .2))),
  'graphite': dict(  # City lines: a tall room, charcoal walls, polished concrete, crisp narrow spots
    W=11.0, D=8.0, H=5.5, wall='plaster', wallc='#3C3C3F', floor='concrete', floorc='#5A5A58', ceil='#1E1E20',
    skylight=(3.0, 2.0, .6), sky=.12, fill=2.2, spotpow=330, spotsize=26, spotc=(1, .97, .93), expo=1.15,
    prints={'front': [('DSC01908', .667, 1.6), ('DSC03660', 1.5, 2.5), ('DSC01740', .667, 1.6)],
            'left': [('DSC01744', 1.5, 1.3), ('DSC02539', 1.5, 1.3), ('DSC03576', 1.5, 1.3)],
            'right': [('DSC00246', .667, 1.45), ('DSC01351', 1.5, 1.3), ('DSC01551', .667, 1.45), ('DSC00285', 1.5, 1.3)],
            'back': [('DSC04810', 1.5, 1.5)]},
    margin={'left': (1.4, .7), 'right': (1.2, .7), 'back': (2.4, 2.4)}, C=1.6,
    cam=((1.6, -3.4, 1.6), (-.9, 4, 1.7), 17), bench=('steel', (0, .3))),
  'trailhead': dict(  # Out there: sandstone clay plaster, worn timber floor, low warm sun through a side window
    W=9.0, D=7.0, H=3.4, wall='clay', wallc='#B98C66', floor='timber', floorc='#7A5638', ceil='#D9CBB8',
    window=(-1.6, 1.4, .75, 2.75), sun=(-78, 0, -95), sunpow=4.5, sunc=(1, .78, .55), sky=.35, spotpow=170, spotc=(1, .88, .72), expo=.45,
    prints={'front': [('IMG_8292', .75, 1.35), ('IMG_0029', 1.5, 1.6), ('IMG_1124', .57, 1.35)],
            'left': [('IMG_6622', .97, 1.05), ('IMG_9807', 1.33, 1.1), ('IMG_8722', .75, 1.2), ('IMG_3737', 1.61, 1.15)],
            'back': [('IMG_9101', .66, 1.25)]},
    margin={'left': (1.0, .6), 'back': (2.4, 2.4)}, C=1.5, glass=[2.1, 1.85, 1.5],
    cam=((1.4, -2.9, 1.6), (-1.0, 4, 1.5), 17), bench=('timber', (.3, .1))),
}

def mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']

# ---------- wall surfaces ----------
def wall_material(kind, hexc):
    m, n, l, p = mat('wall'); tc = n.new('ShaderNodeTexCoord')
    def noise(scale, detail=6, rough=.6, dist=0):
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail
        t.inputs['Roughness'].default_value = rough; t.inputs['Distortion'].default_value = dist; l.new(tc.outputs['Object'], t.inputs['Vector']); return t
    base = Vector(L(hexc)[:3])
    ramp = n.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements
    if kind == 'limewash':      # soft clouds of lighter and darker wash, faint brush marks
        cloud = noise(.9, 6, .6, .8); var = .13
        bump_src = noise(14, 8, .7, 2.0); bstr, bdist = .08, .003; rough = .93
    elif kind == 'clay':        # hand-troweled clay: broader swirls, visible trowel relief
        cloud = noise(1.4, 8, .65, 1.5); var = .17
        bump_src = noise(5, 10, .72, 3.5); bstr, bdist = .25, .006; rough = .9
    elif kind == 'adobe':       # hand-packed mud plaster: big soft lumps, trowel swirls and fine grit
        cloud = noise(1.1, 8, .7, 1.2); var = .32
        bump_src = noise(2.4, 4, .55, .9); bstr, bdist = 1.0, .06; rough = .96
    else:                       # smooth plaster, matte
        cloud = noise(1.2, 6, .55, .5); var = .06
        bump_src = noise(40, 6, .6, 0); bstr, bdist = .04, .001; rough = .88
    e[0].position, e[0].color = .3, tuple(base * (1 - var)) + (1,); e[1].position, e[1].color = .7, tuple(base * (1 + var * .7)) + (1,)
    l.new(cloud.outputs['Fac'], ramp.inputs['Fac']); l.new(ramp.outputs['Color'], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bstr; bp.inputs['Distance'].default_value = bdist
    l.new(bump_src.outputs['Fac'], bp.inputs['Height'])
    if kind == 'adobe':         # a second, finer layer: trowel strokes and sand grains over the lumps
        fine = noise(22, 10, .75, 2.5); bf = n.new('ShaderNodeBump'); bf.inputs['Strength'].default_value = .45; bf.inputs['Distance'].default_value = .006
        l.new(fine.outputs['Fac'], bf.inputs['Height']); l.new(bf.outputs['Normal'], bp.inputs['Normal'])
    l.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m

def floor_material(kind, hexc):
    m, n, l, p = mat('floor'); tc = n.new('ShaderNodeTexCoord'); base = Vector(L(hexc)[:3])
    def noise(vec, scale, detail=6, rough=.6, dist=0):
        t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = detail
        t.inputs['Roughness'].default_value = rough; t.inputs['Distortion'].default_value = dist; l.new(vec, t.inputs['Vector']); return t
    if kind in ('oak', 'timber'):   # planks along y, each plank its own shade, grain along its length
        bw, bh = (.19, 2.1) if kind == 'oak' else (.16, 1.6)
        mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 1); l.new(tc.outputs['Object'], mp.inputs['Vector'])
        br = n.new('ShaderNodeTexBrick'); br.offset = .37; br.offset_frequency = 1
        br.inputs['Scale'].default_value = 1; br.inputs['Brick Width'].default_value = bh; br.inputs['Row Height'].default_value = bw
        br.inputs['Mortar Size'].default_value = .0015; br.inputs['Bias'].default_value = 0
        br.inputs['Color1'].default_value = (.82, .82, .82, 1); br.inputs['Color2'].default_value = (1.12, 1.12, 1.12, 1); br.inputs['Mortar'].default_value = (.45, .45, .45, 1)
        sw = n.new('ShaderNodeMapping'); sw.inputs['Rotation'].default_value = (0, 0, math.radians(90)); l.new(tc.outputs['Object'], sw.inputs['Vector']); l.new(sw.outputs['Vector'], br.inputs['Vector'])
        gs = n.new('ShaderNodeMapping'); gs.inputs['Scale'].default_value = (40, 1.2, 40); l.new(tc.outputs['Object'], gs.inputs['Vector'])
        grain = noise(gs.outputs['Vector'], 3, 8, .65, 2.5)
        gr = n.new('ShaderNodeValToRGB'); e = gr.color_ramp.elements
        e[0].position, e[0].color = .35, tuple(base * .78) + (1,); e[1].position, e[1].color = .65, tuple(base * 1.08) + (1,)
        l.new(grain.outputs['Fac'], gr.inputs['Fac'])
        mul = n.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs['Fac'].default_value = 1
        l.new(gr.outputs['Color'], mul.inputs['Color1']); l.new(br.outputs['Color'], mul.inputs['Color2']); l.new(mul.outputs['Color'], p.inputs['Base Color'])
        p.inputs['Roughness'].default_value = .5 if kind == 'oak' else .62
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .12; bp.inputs['Distance'].default_value = .002
        l.new(br.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], p.inputs['Normal'])
    elif kind == 'slate':       # 60 cm cleft slate tiles
        br = n.new('ShaderNodeTexBrick'); br.offset = .5; br.inputs['Scale'].default_value = 1
        br.inputs['Brick Width'].default_value = .6; br.inputs['Row Height'].default_value = .6; br.inputs['Mortar Size'].default_value = .004
        br.inputs['Color1'].default_value = (.9, .9, .9, 1); br.inputs['Color2'].default_value = (1.1, 1.1, 1.1, 1); br.inputs['Mortar'].default_value = (.4, .4, .4, 1)
        l.new(tc.outputs['Object'], br.inputs['Vector'])
        cleft = noise(tc.outputs['Object'], 6, 10, .7, 1.2)
        gr = n.new('ShaderNodeValToRGB'); e = gr.color_ramp.elements
        e[0].position, e[0].color = .35, tuple(base * .75) + (1,); e[1].position, e[1].color = .7, tuple(base * 1.25) + (1,)
        l.new(cleft.outputs['Fac'], gr.inputs['Fac'])
        mul = n.new('ShaderNodeMixRGB'); mul.blend_type = 'MULTIPLY'; mul.inputs['Fac'].default_value = 1
        l.new(gr.outputs['Color'], mul.inputs['Color1']); l.new(br.outputs['Color'], mul.inputs['Color2']); l.new(mul.outputs['Color'], p.inputs['Base Color'])
        rm = n.new('ShaderNodeMapRange'); rm.inputs['To Min'].default_value = .35; rm.inputs['To Max'].default_value = .6
        l.new(cleft.outputs['Fac'], rm.inputs['Value']); l.new(rm.outputs['Result'], p.inputs['Roughness'])
        bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .3; bp.inputs['Distance'].default_value = .003
        l.new(cleft.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], p.inputs['Normal'])
    else:                       # polished concrete
        cloud = noise(tc.outputs['Object'], .35, 8, .55); grain = noise(tc.outputs['Object'], 60, 4, .7); spot = noise(tc.outputs['Object'], 9, 3, .5)
        gr = n.new('ShaderNodeValToRGB'); e = gr.color_ramp.elements
        e[0].position, e[0].color = .3, tuple(base * .7) + (1,); e[1].position, e[1].color = .72, tuple(base * 1.25) + (1,)
        mx = n.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = .25
        l.new(grain.outputs['Fac'], mx.inputs[0]); l.new(cloud.outputs['Fac'], mx.inputs[2]); l.new(mx.outputs['Value'], gr.inputs['Fac'])
        l.new(gr.outputs['Color'], p.inputs['Base Color'])
        rm = n.new('ShaderNodeMapRange'); rm.inputs['To Min'].default_value = .06; rm.inputs['To Max'].default_value = .2
        l.new(spot.outputs['Fac'], rm.inputs['Value']); l.new(rm.outputs['Result'], p.inputs['Roughness'])
    return m

