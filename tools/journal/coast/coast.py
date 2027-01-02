"""The California coast in the sky: the ride (ride.json) on the real shore (Natural Earth 1:10m, public domain; npm pack world-atlas), with the sea lying along it.
Writes sky.webp and route.json: the road for the dot, and `waves`, the lines that roll in when it is pointed at."""
import json,numpy as np,cv2,cairocffi as cairo
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as G, gaussian_filter1d as gf, map_coordinates as mc
from skimage.measure import find_contours
from PIL import Image
d=json.load(open('/home/claude/personal-website/journal/bikecation/ride.json')); t=json.load(open('world-atlas-2.0.2/package/land-10m.json')); s=np.array(t['transform']['scale']); q=np.array(t['transform']['translate'])
W,H,Z,PAD=1180,1180,2,300; K=np.cos(np.radians(35.9)); xy=lambda lo,la:np.c_[(np.asarray(lo)+123.3)*K*230+45,(38.1-np.asarray(la))*230+55]; ss=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1))
B=[xy(*(np.cumsum(np.array(a),0)*s+q).T) for a in t['arcs']]; SH=((H+2*PAD)*Z,(W+2*PAD)*Z); wall=np.zeros(SH,'u1'); px=lambda p:np.int32(np.round((np.clip(p,-9000,9000)+PAD)*Z*16))
for b in B:
    if ((b>-PAD)&(b<W+PAD)).all(1).any(): cv2.polylines(wall,[px(b)],False,255,1,8,4)
cv2.line(wall,*[tuple(int(v) for v in ((p+PAD)*Z)) for p in xy([-122.52,-122.47],[37.78,37.835])],255,2)      # the Golden Gate: the bay is not the sea
sea=wall.copy(); x0,y0=((xy([-122.6],[35.6])[0]+PAD)*Z).astype(int); cv2.floodFill(sea,np.zeros((SH[0]+2,SH[1]+2),'u1'),(x0,y0),128); sea=sea==128
main=np.uint8(~sea); n,lab,st,_=cv2.connectedComponentsWithStats(main); main=lab==1+st[1:,4].argmax(); D=edt(~main)/Z; I=edt(sea)/Z; c_=slice(PAD*Z,-PAD*Z); D,I,sea=D[c_,c_],I[c_,c_],sea[c_,c_].astype('f4')
yy,xx=np.mgrid[0:H*Z,0:W*Z].astype('f4')/Z; R=xy(d['lon'],d['lat']); u=((R[-1]-R[0])/np.hypot(*(R[-1]-R[0]))); L=(R[-1]-R[0])@u; along=((xx-R[0,0])*u[0]+(yy-R[0,1])*u[1])/L; ends=ss(-.09,.05,along)*ss(1.09,.97,along)*ss(0,70,xx)*ss(1118,1060,yy); Ds=G(D,5)
deep=np.exp(-Ds/62)*ss(215,120,Ds); al=(.80*deep+.0)*ends*G(sea,1); k=np.exp(-I/5.5); col=np.array([.055,.19,.30])*(1-deep[...,None])+np.array([.10,.40,.52])*deep[...,None]; surf=.75*np.exp(-(I/1.9)**2)*ends*G(sea,.7); foam=.30*k*ends*sea
a=1-(1-al)*(1-surf)*(1-foam); C=col*al[...,None]; 
for m,cc in((foam,(.30,.62,.70)),(surf,(.72,.88,.92))): C=C*(1-m[...,None])+np.array(cc)*m[...,None]
im=np.ascontiguousarray((np.dstack([C[...,::-1],a]).clip(0,1)*255).astype('u1')); im[...,:3]=np.minimum(im[...,:3],im[...,3:]); S=cairo.ImageSurface.create_for_data(bytearray(im.tobytes()),cairo.FORMAT_ARGB32,W*Z,H*Z,W*Z*4); c=cairo.Context(S); c.scale(Z,Z); c.set_line_cap(1); c.set_line_join(1)
P=np.c_[gf(R[:,0],1.2),gf(R[:,1],1.2)]
for w,o in((17,.05),(10,.09),(5.4,.95)): c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.set_source_rgba(1,.87,.62,o) if w>5 else c.set_source_rgba(.93,.79,.55,o); c.set_line_width(w); c.stroke()
m=np.array(d['mile']); mi=np.array(d['min'] if 'min' in d else m); stops=[0]+list(d['legs'][1:] )+[len(R)-1]
for i,j in enumerate(stops):      # where he slept, and both ends
    p=P[j]; big=i in(0,len(stops)-1); r=43 if big else 31; g=cairo.RadialGradient(*p,0,*p,r); g.add_color_stop_rgba(0,1,.886,.69,.9); g.add_color_stop_rgba(1,1,.886,.69,0); c.set_source(g); c.arc(*p,r,0,7); c.fill(); c.arc(*p,9 if big else 6.4,0,7); c.set_source_rgba(1,.97,.9,1); c.fill()
S.write_to_png('sky.png'); Image.open('sky.png').resize((W,H),Image.LANCZOS).save('sky.webp',quality=88,method=6)
waves=[]
for off in(15,31,50,72):
    o=''
    for e in find_contours(D[::2,::2],off):
        if len(e)<300: continue
        e=e[:,::-1]; e=np.c_[gf(e[:,0],3+off*.12,mode='nearest'),gf(e[:,1],3+off*.12,mode='nearest')]; w=((e-R[0])@u)/L; e=e[(w>-.1)&(w<1.1)]
        if len(e)<300: continue
        e=cv2.approxPolyDP(np.float32(e).reshape(-1,1,2),.9,False)[:,0]; o+='M'+'L'.join(f'{x:.0f} {y:.0f}' for x,y in e)
    waves.append(o)
Q=cv2.approxPolyDP(np.float32(P).reshape(-1,1,2),1.,False)[:,0]; A,Bb=R[0]-u*.09*L,R[0]+u*1.09*L
v=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; far=lambda p:round(float(v[np.hypot(*(Q-p).T).argmin()]/v[-1]),4)
TOWNS=(('San Francisco',40,28,'stay'),('Santa Cruz',48,16),('Monterey',48,26),('Big Sur',46,20),('Morro Bay',46,10),('Lompoc',46,8),('Santa Barbara',-30,-112),('Los Angeles',-60,-62,'stay'))      # where he slept; the two ends are always there
names=[[far(P[j]),round(float(P[j,0]+t[1])),round(float(P[j,1]+t[2])),t[0],'start',*t[3:]] for j,t in zip(stops,TOWNS)]
json.dump(dict(size=[W,H],path='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in Q),time=16,type=88,names=names,waves=dict(lines=waves,ends=[round(float(v)) for v in(*A,*Bb)])),open('route.json','w')); print(len(Q),[len(w) for w in waves],stops)
q=np.array(Image.open('sky.webp').convert('RGBA')).astype(float)/255; b=q[...,:3]*q[...,3:]+np.array([.015,.03,.10])*(1-q[...,3:]); cv2.imwrite('/tmp/d.png',np.uint8(b*255)[...,::-1])
