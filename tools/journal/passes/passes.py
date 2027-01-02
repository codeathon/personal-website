"""Double Triple in the sky: the five passes he rode, one behind the other, each with its real shape from the recording (ride.json); the nearest carries the road, and one light goes up and over it."""
import json,sys,numpy as np,cairocffi as cairo
from scipy.ndimage import gaussian_filter1d as gf
r=json.load(open('/home/claude/personal-website/journal/double-triple/ride.json')); d,f=[np.array(r[k],float) for k in('mile','ft')]; W,H=1000,600; x=np.arange(W)
ss=lambda a,b,v:(lambda q:q*q*(3-2*q))(np.clip((v-a)/(b-a),0,1))
#      far to near, in the order he rode them: miles, where the top stands, its height on the page, px a mile, px a foot
L=[('Vail Pass',0,47,(215,150),8.2,.052),('Loveland Pass',47,94,(405,112),8.6,.056),('Juniper Pass',94,125,(640,172),10.5,.058),('Juniper Pass',125,157,(820,226),10.5,.058),('Loveland Pass',157,203,(480,262),10.2,.060)]
def jag(seed,a):
    q=np.random.RandomState(seed); v=np.zeros(1100)
    for p,k in((46,1.),(21,.6),(9,.35),(4,.16)): n=np.arange(0,1101+p,p); v+=np.interp(np.arange(1100),n,q.uniform(-1,1,len(n)))*k
    return v[:W]*a
def ridge(i,rough):
    _,a,b,(tx,ty),kx,ky=L[i]; m=(d>=a)&(d<=b); dd,ff=d[m],gf(f,2)[m]; t=int(np.argmax(ff)); y=ty+(ff[t]-ff)*ky; X=tx+(dd-dd[t])*kx; o=np.interp(x,X,y); l,r_=X[0],X[-1]; sl=.12; o=np.where(x<l,y[0]+(l-x)*sl,np.where(x>r_,y[-1]+(x-r_)*sl,o)); return o+jag(7+i,rough)*ss(0,40,abs(x-tx)+14),X,y
def draw(name,light=None,variant=0):
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S); sea=540
    for i in range(5):
        y,X,Y=ridge(i,5 if i<4 else 0); k=i/4; top=np.array([.30,.37,.56])*(1-k)+np.array([.12,.15,.29])*k; low=np.array([.035,.05,.13]); g=cairo.LinearGradient(0,y.min(),0,y.min()+250); g.add_color_stop_rgba(0,*top,1); g.add_color_stop_rgba(.55,*(top*.35+low*.65),1); g.add_color_stop_rgba(1,*low,1)
        c.move_to(0,H); [c.line_to(a,b) for a,b in zip(x,y)]; c.line_to(W,H); c.close_path(); c.set_source(g); c.fill()
        if i<4:
            for j in range(0,W-2,2): c.move_to(x[j],y[j]); c.line_to(x[j+2],y[j+2]); c.set_source_rgba(.70,.77,.95,(.34-.04*i)*float(1-ss(90,250,abs(x[j]-L[i][3][0])))); c.set_line_width(2); c.stroke()
        else: F=(X,Y); c.move_to(x[0],y[0]); [c.line_to(a,b) for a,b in zip(x[1:],y[1:])]; c.set_source_rgba(1,.90,.66,.62); c.set_line_width(3); c.set_line_join(1); c.stroke()
    b=np.frombuffer(S.get_data(),'u1').reshape(H,S.get_stride()//4,4)[:,:W].astype('f4'); yy=np.arange(H)[:,None]; fy=y[None]; a=np.clip(1-(yy-np.maximum(fy,300))/190.,0,1)**1.3*ss(20,300,x)[None]*ss(W-10,W-260,x)[None]; b*=a[...,None]; out=np.ascontiguousarray(b.astype('u1')); S=cairo.ImageSurface.create_for_data(bytearray(out.tobytes()),cairo.FORMAT_ARGB32,W,H,W*4)
    q=(x>120)&(x<880); P=np.c_[x[q],y[q]-4]; 
    if light is not None:
        c=cairo.Context(S); p=P[int(len(P)*light)]
        for R,o in((60,1.),): g=cairo.RadialGradient(*p,0,*p,R); [g.add_color_stop_rgba(u,1,.92,.72,o*k) for u,k in((0,1),(.15,.55),(.35,.22),(.6,.07),(1,0))]; c.set_source(g); c.arc(*p,R,0,7); c.fill()
        c.arc(*p,8,0,7); c.set_source_rgba(1,1,1,1); c.fill()
    S.write_to_png(name); return P
if __name__=='__main__':
    from PIL import Image; import cv2
    P=draw('sky.png'); Image.open('sky.png').save('sky.webp',quality=90,method=6); Q=cv2.approxPolyDP(np.float32(P).reshape(-1,1,2),.5,False)[:,0]; json.dump(dict(size=[W,H],path='M'+'L'.join(f'{a:.1f} {b:.1f}' for a,b in Q),at=.30),open('route.json','w')); print(len(Q))
