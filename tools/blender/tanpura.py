# The tanpura, built from the outline and textures in tanpura_inlay.py (run that first). add(scn, at=(x,y,z), yaw, lean) puts it in a scene, standing on a small teak platform; the front faces -y.
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix
U=.00131
OUT=[(0,6),(20,6.3),(38,8),(62,12),(89,20),(108,30),(121,41),(134,60),(139,80),(140.5,100),(138,120),(132,140),(121,160),(110,171),(97,181),(82,191),(70,200),(58,210),(48,220),(41.5,230),(37,240),(34,250),(32.5,262),(32,275),(32,300),(31.5,600),(31,900),(31,1078)]
def lin(h): return [((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(1,3,5)]+[1]
def mat(name,col,rough=.5,coat=0,metal=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=lin(col); p.inputs['Roughness'].default_value=rough; p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.06; p.inputs['Metallic'].default_value=metal
    for a,b in k.items(): p.inputs[a.replace('_',' ')].default_value=b
    return m,m.node_tree.nodes,m.node_tree.links,p
def PI(x,y):          # a smooth curve through the points that never overshoots (Fritsch-Carlson)
    h=np.diff(x); d=np.diff(y)/h; m=np.zeros(len(x)); m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(x)-1):
        if d[i-1]*d[i]>0: a,b=2*h[i]+h[i-1],h[i]+2*h[i-1]; m[i]=(a+b)/(a/d[i-1]+b/d[i])
    def f(v):
        v=np.asarray(v,float); i=np.clip(np.searchsorted(x,v,side='right')-1,0,len(h)-1); t=(v-x[i])/h[i]; return (2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(3*t*t-2*t**3)*y[i+1]+(t**3-t*t)*h[i]*m[i+1]
    return f
def add(scn,at=(0,0,0),yaw=0,lean=0,platform=True,scale=1):
    objs=[]
    def link(name,me,m,smooth=True):
        o=bpy.data.objects.new(name,me); scn.collection.objects.link(o); me.materials.append(m) if m else None
        for p in me.polygons: p.use_smooth=smooth
        objs.append(o); return o
    # ---- materials
    lac,n,l,p=mat('lacquer','#070505',.22,.8); tc=n.new('ShaderNodeUVMap'); 
    im=lambda f,cs:(lambda t:(setattr(t,'image',bpy.data.images.load(os.path.join(os.environ.get('TEX','/tmp/baithak-textures'),f),check_existing=True)),setattr(t.image.colorspace_settings,'name',cs),setattr(t,'extension','EXTEND'),l.new(tc.outputs[0],t.inputs[0]),t)[-1])(n.new('ShaderNodeTexImage'))
    col,hgt=im('colour.png','sRGB'),im('height.png','Non-Color'); front=n.new('ShaderNodeAttribute'); front.attribute_name='front'
    # behind the front: rosewood neck, and a gourd that goes from black at the shoulder to burnt orange
    geo=n.new('ShaderNodeAttribute'); geo.attribute_name='up'; ramp=n.new('ShaderNodeValToRGB'); e=ramp.color_ramp.elements; e[0].position=0;e[0].color=lin('#8A3A14'); e[1].position=.30; e[1].color=lin('#24090A'); q=e.new(.13); q.color=lin('#94420F'); q=e.new(.205); q.color=lin('#3A1208'); l.new(geo.outputs['Fac'],ramp.inputs[0])
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9; nz.inputs['Detail'].default_value=6; tco=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3,3,.7); l.new(tco.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],nz.inputs['Vector']); mul=n.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=.55; l.new(ramp.outputs[0],mul.inputs[6]); l.new(nz.outputs['Fac'],mul.inputs[7])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(front.outputs['Fac'],mx.inputs[0]); l.new(mul.outputs[2],mx.inputs[6]); l.new(col.outputs[0],mx.inputs[7]); l.new(mx.outputs[2],p.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Distance'].default_value=.0006; bp.inputs['Strength'].default_value=.8; hm=n.new('ShaderNodeMath'); hm.operation='MULTIPLY'; l.new(hgt.outputs[0],hm.inputs[0]); l.new(front.outputs['Fac'],hm.inputs[1]); l.new(hm.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],p.inputs['Normal'])
    ivory=mat('ivory','#E6DCBE',.35,.2,Subsurface_Weight=.15,Subsurface_Radius=(.004,.003,.002))[0]; ebony=mat('ebony','#080606',.18,.9)[0]; steel=mat('string','#C9CCD0',.25,0,1)[0]; pearl=mat('bead','#B9CBD2',.25,.6)[0]; brass=mat('brass t','#B8893A',.28,0,1)[0]; teak=mat('stand teak','#3A1F10',.38,.35)[0]; cloth=mat('stand cloth','#5E1219',.85,0,0,Sheen_Weight=.5)[0]
    # ---- the body: one ring of points for each height
    pts=np.array(OUT,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts,axis=0).T))]
    fx,fy=PI(d,pts[:,0]),PI(d,pts[:,1]); s=np.r_[np.linspace(.5,d[20],150),np.linspace(d[20],d[-1],60)[1:]]
    def depth(y):          # how far the back stands behind the front
        g=205*math.sqrt(max(0,1-((112-y)/107)**2)) if y<112 else 205*(.5+.5*math.cos(math.pi*min(1,(y-112)/165)))
        return max(g,(40 if y>112 else 0))
    bulge=lambda y,h:(15 if y<180 else 15-6*min(1,(y-180)/90))*(min(1,h/70) if y<150 else 1)
    N=96; V=[];F=[];UV=[];FR=[];UP=[]
    for t in s:
        h,y=float(fx(t)),float(fy(t)); D=depth(y); b=bulge(y,h); flat=1 if y>250 else .0
        for k in range(N):
            a=2*math.pi*k/N; c,q=math.cos(a),math.sin(a); X=h*c
            if q<=0: Z=-b*(1-c*c)**(.8); fr=1       # the front, gently domed
            else:
                ex=.5 if y>250 else .5+.0; X=h*c*(1+.05*math.sin(a)*(1 if y<230 else 0)); Z=D*(q**(.75 if y>250 else .95)); fr=0
            V.append((X*U,Z*U,y*U)); UV.append(((X+150)/300,(y+10)/1110)); FR.append(fr); UP.append(y/1090)
    M=len(s)
    for i in range(M-1):
        for k in range(N): F.append((i*N+k,i*N+(k+1)%N,(i+1)*N+(k+1)%N,(i+1)*N+k))
    # the rounded cap on the head
    base=(M-1)*N
    for j,(sc,dy) in enumerate(((.97,5),(.88,9),(.6,12),(.2,13.5))):
        for k in range(N): v=V[base+k]; V.append((v[0]*sc,(v[1]-.018)*sc+.018,(1078+dy)*U)); UV.append((.5,.999)); FR.append(0); UP.append(1)
        o=base+(j)*N
        for k in range(N): F.append((o+k,o+(k+1)%N,o+N+(k+1)%N,o+N+k))
    F.append(tuple(base+4*N+k for k in range(N))); F.append(tuple(range(N-1,-1,-1)))
    me=bpy.data.meshes.new('tanpura'); me.from_pydata(V,[],F); uv=me.uv_layers.new()
    # a face belongs to the front if all its corners do
    fa=me.attributes.new('front','FLOAT','CORNER'); ua=me.attributes.new('up','FLOAT','POINT'); ua.data.foreach_set('value',UP)
    for f in me.polygons:
        v=1. if np.mean([V[i][1] for i in f.vertices])<=1e-6 and f.index<(M-1)*N else 0.
        for li in f.loop_indices: uv.data[li].uv=UV[me.loops[li].vertex_index]; fa.data[li].value=v
    link('tanpura',me,lac)
    def prim(kind,name,m,loc,scale=(1,1,1),rot=(0,0,0),bev=0,**k):
        bm=bmesh.new(); {'cube':lambda:bmesh.ops.create_cube(bm,size=1),'ball':lambda:bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=1),'cyl':lambda:bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=1,radius2=k.get('r2',1),depth=1)}[kind]()
        me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.transform(Matrix.Diagonal((*scale,1))); me.transform(Matrix.LocRotScale(Vector([v*U for v in loc]),__import__('mathutils').Euler(rot).to_quaternion(),Vector((U,U,U)))); o=link(name,me,m,kind!='cube')
        if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev*U; b.segments=3
        return o
    zf=lambda x,y:-bulge(y,float(fx(np.interp(y,fy(s),s))))*max(0,1-(x/max(1,float(fx(np.interp(y,fy(s),s)))))**2)**.8     # the front's surface
    # ---- bridge, tail piece, upper bridge
    z=zf(0,97); prim('cube','jawari',ivory,(0,z-21,97),(63,9,27),bev=1.5); [prim('cube','foot',ivory,(x,z-8,97),(9,18,25),bev=1.5) for x in(-26,26)]
    prim('cube','langot',ivory,(0,-4,3),(60,9,13),bev=1.5); prim('cube','langot2',ivory,(0,10,-2),(48,26,6),bev=1.5); prim('cube','nut',ivory,(0,zf(0,908)-3.4,908),(52,9,6),bev=1)
    # ---- strings, with their beads
    tune=[-22.5,-7.5,7.5,22.5]; top=[(-17,1062),(-7,1018),(6,975),(15,966)]
    def tube(P,r,m):
        cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r*U; sp=cu.splines.new('POLY'); sp.points.add(len(P)-1)
        for a,b in zip(sp.points,P): a.co=(*[v*U for v in b],1)
        cu.materials.append(m); o=bpy.data.objects.new('string',cu); scn.collection.objects.link(o); objs.append(o)
    for x,(tx,ty) in zip(tune,top):
        x0=x*.82; nx=x*.62; zb=z-26; tube([(x0,-9.5,5),(x*.95,zb,92),(x,zb-.3,104),(nx,zf(0,908)-8.4,908),(tx,-8 if ty not in(1018,966) else -5,ty)],.42,steel)
        P=lambda y:(x0+(x*.95-x0)*(y-5)/87,-9.5+(zb+9.5)*(y-5)/87,y)
        for y in np.arange(11,40,6.2): prim('ball','bead',pearl,P(y),(3.1,3.1,3.0)); prim('ball','bead2',ivory,P(y+3.1),(2.2,2.2,1.1))
        prim('ball','manka',ivory,P(50),(6.4,6.4,7.4)); prim('cyl','bead3',pearl,P(66),(3.9,3.9,15),rot=(math.atan2(zb+9.5,87)*-1*-1,0,0)); prim('cyl','bead4',ivory,P(75.5),(4.2,4.2,3))
    # ---- pegs: two in front, one on each side
    def peg(loc,dirn):
        R=Vector(dirn).to_track_quat('Z','Y').to_euler(); at_=lambda t:[a+b*t for a,b in zip(loc,dirn)]
        prim('cyl','peg',ebony,at_(12),(6.3,6.3,44),rot=R,r2=.8); prim('cyl','collar',ivory,at_(1.5),(7.6,7.6,3),rot=R); prim('ball','knob',ebony,at_(42),(17,17,11.5),rot=R); prim('ball','knob2',ebony,at_(35),(9,9,7),rot=R); prim('ball','tip',ivory,at_(53.4),(2.6,2.6,1.6),rot=R)
    peg((-11,-8,1052),(0,-1,0)); peg((9,-8,975),(0,-1,0)); peg((-31,18,1018),(-1,0,0)); peg((31,18,966),(1,0,0))
    # ---- stand it up: the gourd sits in a ring of cloth on a low teak platform, a slim teak post behind holds the neck
    root=bpy.data.objects.new('tanpura_root',None); scn.collection.objects.link(root)
    PH=.23; sit=PH+.032
    body=bpy.data.objects.new('tanpura_body',None); scn.collection.objects.link(body); body.parent=root; body.location=(0,-.10,sit+.004); body.rotation_euler=(math.radians(-lean),0,0)
    for o in objs: o.parent=body
    n0=len(objs)
    if platform:
        def bx(name,m,x,y,z0,z1,w,dp,bev=.004): o=prim('cube',name,m,(0,0,0),(1/U,1/U,1/U)); o.data.transform(Matrix.Diagonal((w,dp,z1-z0,1))); o.data.transform(Matrix.Translation((x,y,(z0+z1)/2))); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; return o
        bx('top',teak,0,0,PH-.035,PH,.56,.50,.008); bx('apron',teak,0,0,PH-.075,PH-.035,.50,.44); bx('line',brass,0,0,PH-.024,PH-.019,.563,.503,.001)
        for x in(-.225,.225):
            for y in(-.195,.195):
                for (a,b,r) in((0,.02,.022),(.02,.035,.03),(.035,.150,.023),(.150,.156,.031)): o=prim('cyl','leg',teak,(0,0,0),(r/U,r/U,(b-a)/U)); o.data.transform(Matrix.Translation((x,y,(a+b)/2)))
        bpy.ops.mesh.primitive_torus_add(major_radius=.115,minor_radius=.036,major_segments=72,minor_segments=24,location=(0,0,0)); t=bpy.context.object; t.data.transform(Matrix.Diagonal((1,1,.85,1))); t.data.transform(Matrix.Translation((0,.03,PH+.028))); t.data.materials.append(cloth); [setattr(p,'use_smooth',True) for p in t.data.polygons]; objs.append(t)
        bx('post',teak,0,.215,PH,PH+.80,.034,.022); bx('rest',teak,0,.10,PH+.755,PH+.785,.10,.23,.006)
    for o in objs[n0:]: o.parent=root
    root.scale=(scale,)*3; root.location=at; root.rotation_euler=(0,0,yaw); return root
