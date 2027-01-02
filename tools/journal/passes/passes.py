"""Double Triple in the sky: the five passes he rode, one behind the other, each with its real shape from the recording (ride.json) and its real ground:
aerial pictures of each pass from the US Geological Survey (public domain), laid on the slope from the crest down. One light goes over all five, from Vail at the back to Loveland in front."""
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
import cv2
#         picture, where the crest is in it, which way is down, picture px per page px, how far trees stand on the ridge, snow
GROUND=[('vail',(905,215),(-.97,.24),1.25,1,.25),('loveland',(640,350),(.16,.99),1.15,0,.85),('juniper',(610,440),(-.05,-1),1.2,1,0),('juniper',(640,455),(.12,.99),1.2,1,0),('loveland',(868,262),(-1,.16),1.05,0,1.)]
def trees(seed,y,h):      # spruces along the ridge
    q=np.random.RandomState(seed); o=np.zeros(W); p=0
    while p<W: k=q.uniform(.35,1)**1.5*h; w=1.2+k*.3; o=np.maximum(o,k*np.clip(1-abs(x-p)/w,0,1)); p+=q.uniform(1.5,7)
    return y-o
def skyline():            # the way over all five: along each ridge until the next one stands in front
    R=[gf(ridge(i,0)[0],1.5) for i in range(5)]; o=R[0].copy(); k=np.zeros(W,int); a=0
    for i in range(4): t,t2=L[i][3][0],L[i+1][3][0]; c=t+int(np.argmax(R[i+1][t:t2]<R[i][t:t2])); o[c:]=R[i+1][c:]; k[c:]=i+1
    return o,k
def draw(name,light=None):
    yy,xx=np.mgrid[0:H,0:W].astype('f4'); C=np.zeros((H,W,3),'f4'); A=np.zeros((H,W),'f4')
    for i in range(5):
        y,X,Y=ridge(i,3 if i<4 else 0); _,a,b_,(tx,ty),kx,ky=L[i]; near=i/4; f_,(cx,cy),(ux,uy),z,wd,sw=GROUND[i]; un=np.hypot(ux,uy); ux/=un; uy/=un; y0=y; y=trees(50+i,y,7+3*near) if wd else y
        dp=np.maximum(yy-y0[None],0); sm=gf(y0,16); face=np.tanh(-np.gradient(sm)*1.3)[None]; lx=xx-tx; side=lx*(1-.45*np.clip(dp/300,0,1)); hang=np.maximum((yy-ty)*.62+dp*.38,9)      # down the slope, mostly by height so that the tree line lies level
        g=cv2.GaussianBlur(cv2.imread(f'ground/{f_}.jpg'),(0,0),.5)[...,::-1].astype('f4')/255; px=cx+z*(hang*ux+side*uy); py=cy+z*(hang*uy-side*ux); t=cv2.remap(g,np.float32(px),np.float32(py),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT).clip(0,1)
        n=fbm(20+i,(lx-lx*np.clip(dp/420,0,1)*.9+i*311)*1.5,dp*.45+i*97); gx=np.gradient(gf(n,1.2,axis=1),axis=1); li=np.clip(.72+.42*face+1.6*gx,.16,1.5)
        t=np.clip((t-.06)/.80,0,1)**1.12; lu=t@np.array([.3,.59,.11],'f4'); t=np.clip(lu[...,None]+(t-lu[...,None])*1.12,0,1); c=t**.86*li[...,None]*1.42*np.array([.84,.94,.96])+np.array([.012,.018,.04])
        up=1-(yy-ty)/(3300*ky); w_=lx-lx*np.clip(dp/260,0,1)*.75; gul=fbm(70+i,w_*5+9*n,dp*.28+i*53,3,False); snow=sw*np.clip(ss(.75,1.15,gul+1.5*ss(.80,1.02,up)+.5*gx*6)*ss(.50,.74,up),0,1); c=c*(1-snow[...,None])+np.array([.84,.89,.98])*(.5+.6*li[...,None])*snow[...,None]
        hz=.34*(1-near); c=c*(1-hz)+np.array([.15,.20,.34])*hz; c*=(.66+.34*np.exp(-dp/190))[...,None]; c=np.clip(c*.9,0,1); foot=ty+(.94*3300*ky); m=np.clip(yy-y[None]+.5,0,1)*np.clip((foot+70+14*n-yy)/120,0,1)**1.1*ss(tx-285,tx-150,x)[None]*ss(tx+330,tx+150,x)[None]; C=C*(1-m[...,None])+c*m[...,None]; A=A*(1-m)+m
    fade=ss(2,70,x)[None]*ss(W-2,W-110,x)[None]; b=np.dstack([np.clip(C,0,1)[...,::-1]*fade[...,None],A*fade])*255; out=np.ascontiguousarray(b.clip(0,255).astype('u1')); S=cairo.ImageSurface.create_for_data(bytearray(out.tobytes()),cairo.FORMAT_ARGB32,W,H,W*4); c=cairo.Context(S); c.set_line_cap(1)
    y,k=skyline(); nr=gf(k/4.,25)
    G_=cairo.LinearGradient(0,0,W,0); [G_.add_color_stop_rgba(u/20,1,.90,.66,(.40+.36*nr[min(W-1,u*50)])*float(ss(20,110,u*50)*ss(W-4,W-130,u*50))) for u in range(21)]; c.set_source(G_); c.set_line_join(1); c.set_line_width(2.6); c.move_to(20,y[20]); [c.line_to(x[j],y[j]) for j in range(22,W-2,2)]; c.stroke()
    c=cairo.Context(S); c.select_font_face('Liberation Serif',0,0)
    for i,(txt,fs,end,o) in enumerate((('Vail',36,34,.95),('Loveland',31,20,.95),('Juniper',38,40,.95),('Juniper',38,40,.95),('Loveland',42,60,.97))):      # each name climbs its own slope, just under the ridge
        y_,_,_=ridge(i,0); tx=L[i][3][0]; c.set_font_size(fs); w=[c.text_extents(t)[4]+1.5 for t in txt]; X=np.arange(tx-320,tx-end+1); Y=gf(np.interp(X,x,y_),9); u=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]; a0=u[-1]-sum(w); at=lambda v:np.array([np.interp(v,u,X),np.interp(v,u,Y)]); q0,q1=at(a0),at(u[-1]); an=np.arctan2(*(q1-q0)[::-1]); n=np.array([-np.sin(an),np.cos(an)]); c.save(); c.translate(*(q0+n*(fs*.92+(7 if i==1 else 5)))); c.rotate(an); m=0
        for t,k_ in zip(txt,w): c.move_to(m,0); c.text_path(t); m+=k_
        c.set_line_join(1); c.set_line_width(7); c.set_source_rgba(.02,.03,.06,.6); c.stroke_preserve(); c.set_source_rgba(1,.94,.80,o); c.fill(); c.restore()
    q=(x>=46)&(x<952); P=np.c_[x[q],y[q]-3]; S.write_to_png(name); return P
if __name__=='__main__':
    from PIL import Image; import cv2
    P=draw('sky.png'); Image.open('sky.png').save('sky.webp',quality=90,method=6); Q=cv2.approxPolyDP(np.float32(P).reshape(-1,1,2),.5,False)[:,0]; json.dump(dict(size=[W,H],path='M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in Q),at=0,time=16,grow=.62),open('route.json','w')); print(len(Q))
