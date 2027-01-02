"""Double Triple in the sky: the five passes he rode, one behind the other, each with its real shape from the recording (ride.json); the nearest carries the road, and one light goes up and over it."""
import json,sys,numpy as np,cairocffi as cairo
from scipy.ndimage import gaussian_filter1d as gf
r=json.load(open('/home/claude/personal-website/journal/double-triple/ride.json')); d,f=[np.array(r[k],float) for k in('mile','ft')]; W,H=1000,600; x=np.arange(W)
ss=lambda a,b,v:(lambda q:q*q*(3-2*q))(np.clip((v-a)/(b-a),0,1))
#      far to near and left to right, in the order he rode them: miles, where the top stands, its height on the page, px a mile, px a foot
L=[('Vail Pass',0,47,(132,172),7.0,.050),('Loveland Pass',47,94,(292,106),7.4,.056),('Juniper Pass',94,125,(462,166),9.6,.060),('Juniper Pass',125,157,(622,206),9.6,.060),('Loveland Pass',157,203,(800,212),8.6,.066)]
def jag(seed,a):
    q=np.random.RandomState(seed); v=np.zeros(1100)
    for p,k in((46,1.),(21,.6),(9,.35),(4,.16)): n=np.arange(0,1101+p,p); v+=np.interp(np.arange(1100),n,q.uniform(-1,1,len(n)))*k
    return v[:W]*a
def ridge(i,rough):
    _,a,b,(tx,ty),kx,ky=L[i]; m=(d>=a)&(d<=b); dd,ff=d[m],gf(f,2)[m]; t=int(np.argmax(ff)); y=ty+(ff[t]-ff)*ky; X=tx+(dd-dd[t])*kx; o=np.interp(x,X,y); l,r_=X[0],X[-1]; sl=.12; o=np.where(x<l,y[0]+(l-x)*sl,np.where(x>r_,y[-1]+(x-r_)*sl,o)); return o+jag(7+i,rough)*ss(0,40,abs(x-tx)+14),X,y
def fbm(seed,u,v,ox=5,ridged=True):      # noise read at (u, v)
    import cv2; o=0; am=1.; q=np.random.RandomState(seed); fr=1/90.
    for _ in range(ox): g=q.rand(256,256).astype('f4'); n=cv2.remap(g,np.float32((u*fr)%255),np.float32((v*fr)%255),cv2.INTER_CUBIC); o=o+am*((1-abs(2*n-1)) if ridged else n); am*=.55; fr*=2.05
    return (o-o.mean())/o.std()
def draw(name,light=None):
    yy,xx=np.mgrid[0:H,0:W].astype('f4'); C=np.zeros((H,W,3),'f4'); A=np.zeros((H,W),'f4')
    for i in range(5):
        y,X,Y=ridge(i,4 if i<4 else 0); _,a,b_,(tx,ty),kx,ky=L[i]; near=i/4; dp=np.maximum(yy-y[None],0); sm=gf(y,16); face=np.tanh(-np.gradient(sm)*1.3)[None]      # slopes facing left are lit
        u=xx-(xx-tx)*np.clip(dp/420,0,1)*.9+i*311; v=dp*.55+i*97; n=fbm(20+i,u*1.5,v); gx=np.gradient(gf(n,1.2,axis=1),axis=1); li=np.clip(.40+.20*face+1.5*gx+.05*n,0.04,1)
        up=1-(yy-ty)/(3300*ky)+.06*n      # 1 at the top, 0 at the valley
        snow=ss(.62,.72,up+.05*gx*8)*np.clip(1-dp/150,0,1); wood=ss(.46,.24,up)*ss(-.5,.7,n)
        rock=np.array([.20,.225,.30]); c=rock*(.35+1.35*li[...,None]); gr=np.array([.095,.215,.14])*(.45+1.5*li[...,None]); c=c*(1-.85*wood[...,None])+gr*.85*wood[...,None]; sn=np.array([.90,.94,1.0])*(.40+1.05*li[...,None]); c=c*(1-snow[...,None])+sn*snow[...,None]
        hz=.40*(1-near); c=c*(1-hz)+np.array([.17,.22,.37])*hz; c*=(.62+.38*np.exp(-dp/170))[...,None]; foot=ty+(.94*3300*ky); m=np.clip(yy-y[None]+.5,0,1)*np.clip((foot+70+14*n-yy)/120,0,1)**1.1*ss(tx-285,tx-150,x)[None]*ss(tx+330,tx+150,x)[None]; C=C*(1-m[...,None])+c*m[...,None]; A=A*(1-m)+m
    fade=ss(2,70,x)[None]*ss(W-2,W-110,x)[None]; b=np.dstack([np.clip(C,0,1)[...,::-1]*fade[...,None],A*fade])*255; out=np.ascontiguousarray(b.astype('u1')); S=cairo.ImageSurface.create_for_data(bytearray(out.tobytes()),cairo.FORMAT_ARGB32,W,H,W*4); c=cairo.Context(S); c.set_line_cap(1)
    for j in range(0,W-2,2): c.move_to(x[j],y[j]); c.line_to(x[j+2],y[j+2]); c.set_source_rgba(1,.90,.66,.72*float(ss(500,590,x[j])*ss(W-4,W-130,x[j]))); c.set_line_width(3.2); c.stroke()
    c=cairo.Context(S); c.select_font_face('Liberation Serif',0,0)
    for i,(txt,fs,end,o) in enumerate((('Vail',36,34,.9),('Loveland',31,20,.9),('Juniper',38,40,.9),('Juniper',38,40,.9),('Loveland',42,60,.97))):      # each name climbs its own slope, just under the ridge
        y_,_,_=ridge(i,0); tx=L[i][3][0]; c.set_font_size(fs); w=[c.text_extents(t)[4]+1.5 for t in txt]; X=np.arange(tx-320,tx-end+1); Y=gf(np.interp(X,x,y_),9); u=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]; a0=u[-1]-sum(w); at=lambda v:np.array([np.interp(v,u,X),np.interp(v,u,Y)]); q0,q1=at(a0),at(u[-1]); an=np.arctan2(*(q1-q0)[::-1]); n=np.array([-np.sin(an),np.cos(an)]); c.save(); c.translate(*(q0+n*(fs*.92+(7 if i==1 else 4)))); c.rotate(an); m=0
        for t,k in zip(txt,w): c.move_to(m,0); c.text_path(t); m+=k
        c.set_line_join(1); c.set_line_width(7); c.set_source_rgba(.02,.03,.08,.55); c.stroke_preserve(); c.set_source_rgba(*((1,.91,.70) if i==4 else (.90,.93,1)),o); c.fill(); c.restore()
    q=(x>545)&(x<950); P=np.c_[x[q],y[q]-4]; 
    if light is not None:
        c=cairo.Context(S); p=P[int(len(P)*light)]
        for R,o in((60,1.),): g=cairo.RadialGradient(*p,0,*p,R); [g.add_color_stop_rgba(u,1,.92,.72,o*k) for u,k in((0,1),(.15,.55),(.35,.22),(.6,.07),(1,0))]; c.set_source(g); c.arc(*p,R,0,7); c.fill()
        c.arc(*p,8,0,7); c.set_source_rgba(1,1,1,1); c.fill()
    S.write_to_png(name); return P
if __name__=='__main__':
    from PIL import Image; import cv2
    P=draw('sky.png'); Image.open('sky.png').save('sky.webp',quality=90,method=6); Q=cv2.approxPolyDP(np.float32(P).reshape(-1,1,2),.5,False)[:,0]; json.dump(dict(size=[W,H],path='M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in Q),at=.10,time=6.5),open('route.json','w')); print(len(Q))
