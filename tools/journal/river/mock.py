from go import *
import cairocffi as cairo
W,H=1600,910; walk=main[i0:i1]; pts=np.c_[walk[:,1],walk[:,0],bed[i0:i1]-1330+.5]
def glow(img,p,vis,core,wide,col=(1.,.84,.56),wd=None):
    big=np.zeros((H,W),'f4'); 
    for k in range(len(p)-1):
        if not vis[k]: continue
        q=p[k:k+2]; 
        if (np.abs(q)>6000).any() : continue
        cv2.line(big,tuple(int(v*16) for v in q[0]),tuple(int(v*16) for v in q[1]),float(vis[k]),max(1,int(round(core if wd is None else wd[k]))),cv2.LINE_AA,4)
    g=cv2.GaussianBlur(big,(0,0),wide)*1.5+cv2.GaussianBlur(big,(0,0),wide*3)*1.3; c=np.array(col); out=1-(1-img)*(1-np.clip(g[...,None]*c*.60,0,1)); return out*(1-big[...,None]*.95)+big[...,None]*.95*np.array([1,.95,.84])
def page(img,name,ty=.44):
    x=np.linspace(0,1,W)[None,:,None]; y=np.linspace(0,1,H)[:,None,None]
    img=img*(1-.62*np.clip(1-x/.52,0,1)**1.1)*(1-(.55 if ty>.5 else 0)*np.clip(1-x/.62,0,1)*np.clip((y-.5)/.3,0,1))
    img=img*(1-.55*np.clip(1-y/.13,0,1)); b=np.uint8(np.clip(img,0,1)*255); bb=np.zeros((H,W,4),'u1'); bb[...,:3]=b[...,::-1]; bb[...,3]=255
    s=cairo.ImageSurface.create_for_data(bytearray(bb.tobytes()),cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); c.select_font_face('Liberation Serif')
    def t(tx,x,y,z,a=1): c.set_font_size(z); c.set_source_rgba(.95,.92,.87,a); c.move_to(x,y); c.show_text(tx)
    for w,x0 in (('Home',585),('Gallery',666),('Music',760),('Adventure Journal',842)): t(w,x0,36,19)
    t('I walked up a river',92,H*ty,62); t('in December.',92,H*ty+72,62); t('Zion, Utah',94,H*ty+122,24,.82); t('December 2024',94,H*ty+154,24,.82); s.write_to_png(name)
def vis(p,z,dep,tol): 
    o=[]; 
    for (a,b),d in zip(p,z): o.append(1. if d>0 and 0<=a<W and 0<=b<H and dep[int(b),int(a)]>d*(1-tol)-3 else 0.)
    return np.array(o)
import os

g_e=g['e']; O=620; C0=(1010,1330)
def emap():
    sx=(np.arange(W)+.5)/W*2-1; sy=1-(np.arange(H)+.5)/H*2; SX,SY=np.meshgrid(sx*W/H*O,sy*O); return cv2.remap(g_e,np.float32((C0[0]-SY)/P),np.float32((C0[1]-SX)/P),cv2.INTER_LINEAR,borderValue=999)
em=emap()
def steps(img,p,z,v,rad,gap,al=.95):      # the walk as footsteps of light
    k=np.zeros((H,W),'u1'); d=np.r_[0,np.cumsum(np.hypot(*np.diff(pts_w[:,:2],axis=0).T))]; side=1
    for m in np.arange(0,d[-1],gap):
        i=int(np.searchsorted(d,m)); i=min(i,len(p)-2); side=-side
        if not v[i]: continue
        t=p[i+1]-p[i]; t=t/(np.hypot(*t)+1e-6); R_=rad(z[i]); q=p[i]+np.array([-t[1],t[0]])*side*R_*1.25; an=np.degrees(np.arctan2(t[1],t[0]))
        cv2.ellipse(k,(int(q[0]*16),int(q[1]*16)),(int(R_*1.55*16),int(R_*.8*16)),an,0,360,255,-1,cv2.LINE_AA,4)
    k=np.float32(k)/255; gl=cv2.GaussianBlur(k,(0,0),4)*.9+cv2.GaussianBlur(k,(0,0),13)*1.1; img=1-(1-img)*(1-np.clip(gl[...,None]*np.array([1,.80,.50])*.75,0,1)); return img*(1-k[...,None]*al)+k[...,None]*al*np.array([1,.95,.83])
e=(*C0,3000); a,b=render('A',W,H,1,1,e,(*C0,0),30,232,30,2,ortho=O,up=(-1,0)); A=tm(a,.52)*np.array([.92,.88,.92]); lum=A.mean(2,keepdims=True); A=lum+(A-lum)*.80
wm=np.clip((1.2-em)/1.8,0,1)[...,None]; wl=tm(a,1.0).mean(2,keepdims=True); cold=np.array([.07,.24,.36])*.30+np.array([.50,.80,.96])*wl**1.25*.98; A=A*(1-wm)+cold*wm; sh=np.exp(-np.clip(em,0,400)/26.)[...,None]*(1-wm); A=A*(1-.35*sh)+np.array([.10,.20,.27])*sh*.35
pts_w=pts; p,z=project(pts,W,H,e,b,30,O); page(steps(A,p,z,np.ones(len(p)),lambda z:2.6,17),'River mockup 1 from above.png',.70)
B_,b=render('B',W,H,2,1,e,(*C0,0),30,232,30,2,ortho=O,up=(-1,0)); B=np.clip(B_[...,:3],0,1)**.80; B=B*(1-wm)+np.clip(cold*.92,0,1)*wm; page(steps(B,p,z,np.ones(len(p)),lambda z:2.6,17),'River mockup 2 lines.png',.70)
j=int(np.argmin(abs(main[:,0]-760)+(np.arange(len(main))>i1)*9999)); y,x=main[j]; y2,x2=main[j+42]; e=(x,y,bed[j]-1330+3.2); tg=(x2,y2,bed[j+42]-1330+14); c,b=render('C',W,H,1,1,e,tg,72,232,34,2); C=np.clip(tm(c,1.4)*np.array([.93,.985,1.06]),0,1)
q=main[j+2:i1]; f=np.linspace(0,1,(len(q)-1)*8+1)*(len(q)-1); yy=np.interp(f,np.arange(len(q)),q[:,0]); xx=np.interp(f,np.arange(len(q)),q[:,1]); bz=np.interp(f,np.arange(len(q)),bed[j+2:i1]); pts_w=np.c_[xx,yy,bz-1330+.25]; p,z=project(pts_w,W,H,e,b,72,0); v=vis(p,z,c[...,3],.05)*(z>5); page(steps(C,p,z,v*(z<150),lambda z:float(np.clip(105/z,.6,9)),1.9),'River mockup 3 in the water.png')
