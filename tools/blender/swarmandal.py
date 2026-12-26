# The swarmandal, from swarmandal_plan.py and the painted top (run swarmandal_top.py first). add(scn, at) stands it on its foot; the front faces -y.
import bpy, math, os
from mathutils import Vector, Matrix, Euler
from tanpura import mat, lin
from swarmandal_plan import *
U=.00062; DEEP=66
def add(scn,at=(0,0,0),yaw=0,lean=0,roll=0,scale=1):
    objs=[]; W=lambda x,y,z=0: ((x-250)*U,-z*U,y*U)      # z: how far in front of the top
    def link(name,data,m,smooth=False):
        data.materials.append(m)
        if smooth: [setattr(p,'use_smooth',True) for p in data.polygons]
        o=bpy.data.objects.new(name,data); scn.collection.objects.link(o); objs.append(o); return o
    def mesh(name,v,f,m,smooth=False): me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); return link(name,me,m,smooth)
    def tube(name,P,r,m,cyc=False):
        cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r*U; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.use_cyclic_u=cyc
        for a,b in zip(sp.points,P): a.co=(*W(*b),1)
        return link(name,cu,m)
    def cyl(name,a,b,r,m,r2=None,n=28):                  # a round bar between two points
        a,b=Vector(W(*a)),Vector(W(*b)); q=(b-a).to_track_quat('Z','Y'); v=[]; r2=r if r2 is None else r2
        for c,k in((a,r),(b,r2)): v+=[tuple(c+q@Vector((k*U*math.cos(2*math.pi*i/n),k*U*math.sin(2*math.pi*i/n),0))) for i in range(n)]
        return mesh(name,v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n,2*n)),tuple(range(n-1,-1,-1))],m)
    def slab(name,P,z0,z1,m,bev=0):                      # a flat shape with thickness
        n=len(P); o=mesh(name,[W(*p,z0) for p in P]+[W(*p,z1) for p in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)
        if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev*U; b.segments=3; b.limit_method='ANGLE'
        return o
    wood,n,l,p=mat('swar top','#C08040',.34,.35); tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.vector_type='POINT'; mp.inputs['Rotation'].default_value=(math.radians(-90),0,0); mp.inputs['Scale'].default_value=(1/(X1*U),1,1/(Y1*U)); mp.inputs['Location'].default_value=(250/X1,0,0)
    t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.join(os.environ.get('TEX','/tmp/baithak-textures'),'swar-top.png'),check_existing=True); t.extension='EXTEND'
    sx=n.new('ShaderNodeSeparateXYZ'); cx=n.new('ShaderNodeCombineXYZ'); l.new(tc.outputs['Object'],sx.inputs[0])
    for k,(a,b) in enumerate(((1/(X1*U),250/X1),(1/(Y1*U),0))): q=n.new('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; q.inputs[1].default_value=a; q.inputs[2].default_value=b; l.new(sx.outputs[(0,2)[k]],q.inputs[0]); l.new(q.outputs[0],cx.inputs[k])
    n.remove(mp); l.new(cx.outputs[0],t.inputs[0]); l.new(t.outputs[0],p.inputs['Base Color'])
    black=mat('swar black','#0B0B0D',.25,.6)[0]; cream=mat('swar binding','#E3CF9C',.4,.3)[0]; steel=mat('swar steel','#B9BCC0',.3,0,1)[0]; bronze=mat('swar bronze','#C89A54',.35,0,1)[0]; pinm=mat('swar pin','#7E8084',.32,0,1)[0]; inner=mat('swar inside','#4A2216',.8)[0]; paper=mat('swar label','#C9BE9E',.8)[0]; plate=mat('swar plate','#A9AAA4',.45,0,.5)[0]; ink=mat('swar ink','#3A3226',.8)[0]
    O=outline(); N=len(O)
    # the top, with its hole
    cu=bpy.data.curves.new('swar top','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=1.5*U
    for P in(O,[(HOLE[0]+HR*math.cos(2*math.pi*i/96),HOLE[1]+HR*math.sin(2*math.pi*i/96)) for i in range(96)]):
        s=cu.splines.new('POLY'); s.points.add(len(P)-1); s.use_cyclic_u=True
        for a,b in zip(s.points,P): a.co=((b[0]-250)*U,b[1]*U,0,1)
    tmp=bpy.data.objects.new('t',cu); scn.collection.objects.link(tmp); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(tmp); me.transform(Matrix.Rotation(math.radians(90),4,'X')); me.transform(Matrix.Translation((0,1.5*U,0))); me.materials.clear(); link('swar top',me,wood)
    # sides and back
    band=lambda name,a,b,m,x=[]: mesh(name,[W(*q,-a) for q in O]+[W(*q,-b) for q in O],[(i,i+N,(i+1)%N+N,(i+1)%N) for i in range(N)]+x,m)
    band('swar binding',1.5,14,cream); band('swar sides',14,DEEP,black,[tuple(range(N,2*N))]); tube('swar binding2',[(*q,-1.2) for q in O],1.5,cream,True); tube('swar edge',[(*q,-DEEP) for q in O],2.0,black,True)
    mesh('swar inside',[W(*q,-DEEP+6) for q in((90,150),(370,150),(370,450),(90,450))],[(0,1,2,3)],inner)
    a=math.radians(-6); R=lambda x,y:(HOLE[0]+2+x*math.cos(a)-y*math.sin(a),HOLE[1]-14+x*math.sin(a)+y*math.cos(a)); mesh('swar label',[W(*R(*q),-DEEP+7) for q in((-48,-40),(48,-40),(48,38),(-48,38))],[(0,1,2,3)],paper)
    for y,x0,x1 in((16,-22,22),(2,-34,34),(-10,-34,34),(-24,-14,14)): tube('swar ink',[(*R(x0,y),-DEEP+7.4),(*R(x1,y),-DEEP+7.4)],.55,ink)
    # the bent bar, with the pale rod the strings rest on
    def off(P,d):
        a,b,c=P; f=lambda p,q:(lambda L:(-(q[1]-p[1])/L,(q[0]-p[0])/L))(math.hypot(q[0]-p[0],q[1]-p[1])); n1,n2=f(a,b),f(b,c); m=(n1[0]+n2[0],n1[1]+n2[1]); k=d/(1+n1[0]*n2[0]+n1[1]*n2[1]); return [(a[0]+n1[0]*d,a[1]+n1[1]*d),(b[0]+m[0]*k,b[1]+m[1]*k),(c[0]+n2[0]*d,c[1]+n2[1]*d)]
    up,dn=off(BAR,BARW/2),off(BAR,-BARW/2); slab('swar bar',up+dn[::-1],0,11,black,2.5)
    rod=off(BAR,-7); tube('swar rod',[(*q,11.5) for q in rod],1.8,mat('swar rod','#D8D4CC',.3,0,.4)[0])
    # strings, guides and pins
    for x,c,q,wound in STR:
        p0=cross(x)[0]; nn=cross(x)[1]; g=(p0[0]+nn[0]*5,p0[1]+nn[1]*5); z=14
        tube('swar string',[(x*1.03,4,9.6),(x*1.03,27,12.4),(p0[0],p0[1]-7/max(.4,nn[1]),z),(*g,13.0),(p0[0]+nn[0]*18+(q[0]-p0[0]-nn[0]*18)*.02,p0[1]+nn[1]*18,12.2),(q[0]-3.2,q[1],9)],.78 if wound else .55,bronze if wound else steel)
        cyl('swar guide',(*g,10),(*g,12.6),1.9,black,1.5,14)
        d=(.10,.16); pt=lambda h:(q[0]+d[0]*h,q[1]+d[1]*h,h); cyl('swar pin',pt(0),pt(15),3.0,pinm); cyl('swar pinhead',pt(15),pt(27),2.7,pinm,2.5,4); cyl('swar collar',pt(14),pt(15.6),3.4,pinm)
        tube('swar coil',[(q[0]+3.4*math.cos(t*.5)+d[0]*(5+t*.13),q[1]+3.4*math.sin(t*.5)+d[1]*(5+t*.13),5+t*.13) for t in range(38)],.5,bronze if wound else steel)
    # the foot: a pale metal plate, and below it a black strip with a groove for each string
    slab('swar foot',[(8,2),(452,2),(452,28),(8,28)],0,11,black,2); slab('swar plate',[(14,31),(448,31),(448,102),(14,102)],0,4,plate,1)
    for i,(x,*_) in enumerate(STR):
        X=x*1.03; cyl('swar ridge',(X+5.4,3,10.6),(X+5.4,27.5,10.6),1.9,black,n=12); cyl('swar screw',(X,96,3.6),(X,96,5),1.5,black,n=12)
        if i%4 in(1,2) and 6<i<34: slab('swar slot',[(X-1.9,60),(X+1.9,60),(X+1.9,80),(X-1.9,80)],3,4.7,black)
        if i%2: cyl('swar dot',(X,46,3.6),(X,46,4.6),.9,black,n=10)
    cyl('swar knob',(455,452,0),(459,450,20),4.6,black,4); cyl('swar knob2',(459,450,20),(461,449,27),7.5,black,6.5)
    root=bpy.data.objects.new('swar_root',None); scn.collection.objects.link(root)
    for o in objs: o.parent=root
    root.scale=(scale,)*3; root.location=at; root.rotation_mode='XYZ'; root.rotation_euler=(math.radians(-lean),math.radians(roll),yaw); return root
if __name__=='__main__':                                 # a portrait of it alone: python swarmandal.py OUT.png [HEIGHT] [SAMPLES]
    import sys; out=sys.argv[1]; H=int(sys.argv[2]) if len(sys.argv)>2 else 1400; S=int(sys.argv[3]) if len(sys.argv)>3 else 64
    bpy.ops.wm.read_factory_settings(use_empty=True); scn=bpy.context.scene; add(scn,yaw=math.radians(float(os.environ.get('YAW',18))))
    w=bpy.data.worlds.new('w'); scn.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=lin('#2A211B'); w.node_tree.nodes['Background'].inputs[1].default_value=.5
    def area(at,to,e,c,sz): d=bpy.data.lights.new('a','AREA'); d.energy=e; d.color=lin(c)[:3]; d.size=sz; o=bpy.data.objects.new('a',d); scn.collection.objects.link(o); o.location=at; o.rotation_euler=(Vector(to)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    area((-1.0,-1.1,1.3),(0,0,.3),30,'#FFE2BE',.6); area((1.2,-.5,.6),(0,0,.3),9,'#FFD0A0',.4)
    d=bpy.data.cameras.new('c'); d.lens=85; co=bpy.data.objects.new('c',d); scn.collection.objects.link(co); f=[float(v) for v in os.environ.get('LOOK','0,.28,1.45').split(',')]; tgt=Vector((f[0],0,f[1])); co.location=tgt+Vector((0,-f[2],.05*f[2])); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler(); scn.camera=co
    r=scn.render; r.engine='CYCLES'; scn.cycles.samples=S; scn.cycles.use_denoising=True; r.resolution_y=H; r.resolution_x=int(H*.78); r.filepath=out; scn.view_settings.view_transform='AgX'; bpy.ops.render.render(write_still=True)
