src=open('mock.py').read(); exec(src[:src.index("g_e=g['e']")])
W,H=1200,620; O=790; C0=(1000,1840); walk=main[i0:i1]; pts=np.c_[walk[:,1],walk[:,0],bed[i0:i1]-1330+.5]
sx=(np.arange(W)+.5)/W*2-1; sy=1-(np.arange(H)+.5)/H*2; SX,SY=np.meshgrid(sx*W/H*O,sy*O); wx,wy=C0[0]-SY,C0[1]-SX
em=cv2.remap(g['e'],np.float32(wx/P),np.float32(wy/P),cv2.INTER_LINEAR,borderValue=999)
e=(*C0,3000); a,b=render('S',W,H,1,1,e,(*C0,0),30,232,30,2,ortho=O,up=(-1,0))
A=tm(a,.62)*np.array([.96,.88,.90]); l=A.mean(2,keepdims=True); A=l+(A-l)*.95
wm=np.clip((19-em)/5,0,1)[...,None]; wl=cv2.GaussianBlur(tm(a,1.).mean(2),(0,0),1)[...,None]; rs=np.random.RandomState(2); n=cv2.resize(np.float32(rs.rand(H//3,W//3)),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
cold=np.array([.13,.35,.47])*(.85+.45*n); sh=np.exp(-np.clip(em-16,0,400)/30.)[...,None]*(1-wm); A=A*(1-wm)*(1-.45*sh)+cold*wm
p,z=project(pts,W,H,e,b,30,O); k=np.zeros((H,W),'u1'); cv2.polylines(k,[np.int32(p*16)],False,255,4,cv2.LINE_AA,4); k=np.float32(k)/255; gl=cv2.GaussianBlur(k,(0,0),4)*.25+cv2.GaussianBlur(k,(0,0),12)*.25
A=1-(1-np.clip(A,0,1))*(1-np.clip(gl[...,None]*np.array([1,.82,.55])*.5,0,1)); A=A*(1-k[...,None])+k[...,None]*np.array([1,.94,.80])
q=cv2.GaussianBlur(np.float32(rs.rand(H,W)),(0,0),26); q=(q-q.mean())/q.std(); dw=cv2.distanceTransform(np.uint8(k<.5),cv2.DIST_L2,5)*2*O/H; D=dw+q*26; t=np.clip((D-90)/(400-90),0,1); al=1-t*t*(3-2*t)
fr=np.minimum.reduce([np.broadcast_to(np.arange(W),(H,W)),np.broadcast_to(W-1-np.arange(W),(H,W)),np.broadcast_to(np.arange(H)[:,None],(H,W)),np.broadcast_to(H-1-np.arange(H)[:,None],(H,W))])/90.; fr=np.clip(fr,0,1); al*=fr*fr*(3-2*fr); al=np.maximum(al,k)
from PIL import Image
im=Image.fromarray(np.uint8(np.dstack([np.clip(A,0,1),al])*255)); bb=im.getchannel('A').point(lambda v:255*(v>10)).getbbox(); print(bb,p.min(0),p.max(0)); im=im.crop(bb); im.thumbnail((800,800),Image.LANCZOS); im.save('../../../journal/did-not-suck/sky.webp',quality=88,method=6); print(im.size)
