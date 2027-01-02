"""Mountains for the empty middle of the Mammoth loop: peaks cut from his own photos, kept only as shades. Not where the real ones stand."""
import cv2,numpy as np
F=3024/620
def cut(n,box,W,tall,foot,clouds=False,far=0,seed=1):      # box in the 620-wide preview: x0,y0,x1,y1 ; W = width on the map
    a=cv2.imread(f'w/{n}.png'); f=a.shape[1]/620; x0,y0,x1,y1=[int(v*f) for v in box]; a=a[y0:y1,x0:x1]; k=900/a.shape[1]; a=cv2.resize(a,(900,int(a.shape[0]*k)),interpolation=cv2.INTER_AREA); H=a.shape[0]
    b,g,r=[a[...,i].astype(int) for i in range(3)]; sky=(b-r>45)&(b>90)
    if clouds:
        m=np.full(a.shape[:2],cv2.GC_PR_BGD,'u1'); gray=a.mean(2); m[(gray<115)&(b-r<45)]=cv2.GC_PR_FGD; m[sky]=cv2.GC_BGD; m[:int(H*.03)]=cv2.GC_BGD; m[int(H*.72):]=cv2.GC_FGD; cv2.grabCut(a,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); land=np.isin(m,(1,3))
    else: _,ls=cv2.connectedComponents(np.uint8((b-r>75)&(b>165))); land=ls!=ls[2,450]
    land=cv2.morphologyEx(np.uint8(land),cv2.MORPH_OPEN,np.ones((7,7))); nl,lab,st,_=cv2.connectedComponentsWithStats(land); land=lab==1+np.argmax(st[1:,4])
    top=np.where(land.any(0),land.argmax(0),H-1); from scipy.ndimage import median_filter; top=np.minimum(median_filter(top,9),median_filter(top,81)+12); yy,xx=np.mgrid[0:H,0:900]; land=cv2.GaussianBlur(np.float32(yy>=top[None]+1),(0,0),1.2)
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); g=cv2.bilateralFilter(g,11,38,9); g=cv2.createCLAHE(2.2,(5,3)).apply(g)/255.; lo,hi=np.percentile(g[land>.9],[4,97]); g=np.clip((g-lo)/(hi-lo),0,1); big=cv2.GaussianBlur(np.float32(g),(0,0),9); g=np.clip(.62*g+.38*big,0,1)**1.15
    # one light from the left: slopes that face it are lit, the others fall into shade; the photo gives the rock and the snow on top of that
    sm=cv2.GaussianBlur(np.float32(top)[None],(0,0),11)[0]; sl=-np.gradient(sm); yyf=np.arange(H)[:,None]; v=np.clip((yy-top)/np.maximum(foot*H-top,20),0,1.5)
    face=np.zeros((H,900),'f4'); cur=np.tanh(sl*1.5)
    for y in range(H): face[y]=cur; cur=cv2.GaussianBlur(np.float32(cur)[None],(0,0),.9)[0] if y%2 else cur
    loc=g-cv2.GaussianBlur(np.float32(g),(0,0),60); lit=np.clip(.50+.36*face+.55*loc,0,1); snow=np.clip((g-.62)/.25,0,1)*np.clip(1-v/.62,0,1)
    dark,mid,hi_=np.array([15,20,40])/255.,np.array([88,104,146])/255.,np.array([205,214,234])/255.; c=dark+(mid-dark)*(lit**1.5)[...,None]; c=c+(hi_*(.45+.55*lit[...,None])-c)*(snow*.85)[...,None]; night=np.array([6,10,34])/255.; d=np.clip(v,0,1)**1.5*.9; c=c*(1-d[...,None])+night*d[...,None]; c=c*(1-far)+np.array([26,34,66])/255.*far
    side=np.clip(np.minimum(xx,899-xx)/40.,0,1); side=side*side*(3-2*side); al=land*np.clip((1.0-v)/.6,0,1)**.8*side
    o=np.dstack([c*al[...,None],al]); u=np.minimum(np.arange(900),899-np.arange(900))/899.; t=np.clip(u/.40,0,1); t=np.maximum(t**.85,.02); fy=foot*H; o=cv2.remap(np.float32(o),np.float32(xx),np.float32(fy-(fy-yy)/t[None]),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)      # the ridge comes down to the ground at both ends
    h=int(W*H/900*tall); o=cv2.resize(np.float32(o),(W*3,h*3),interpolation=cv2.INTER_AREA); return o
def put(C,o,x,y):
    h,w=o.shape[:2]; x,y=x*3,y*3-h      # y: where it stands
    t=C[y:y+h,x:x+w]; t[:]=o+t*(1-o[...,3:])
C=np.zeros((580*3,958*3,4),'f4')
put(C,cut('0305',(95,85,410,185),140,1.9,1.0,far=.34),356,184)
put(C,cut('0305',(95,85,410,185),140,2.2,1.0,far=.22),436,322)
put(C,cut('0268',(120,345,495,480),198,2.3,1.0,clouds=True),446,326)
put(C,cut('0304',(185,140,619,240),118,2.4,1.0,far=.06),542,332)
O=cv2.resize(C,(958*2,580*2),interpolation=cv2.INTER_AREA); a=O[...,3:]; O[...,:3]=np.where(a>0,O[...,:3]/np.maximum(a,1e-4),0); O=np.uint8(np.clip(O,0,1)*255); from PIL import Image
ys,xs=np.nonzero(O[...,3]>3); x0,y0,x1,y1=xs.min()//2*2,ys.min()//2*2,xs.max()+1,ys.max()+1; im=Image.fromarray(O).crop((x0,y0,x1,y1)); im.save('peaks.webp',quality=90,method=6); print('box',[x0/2,y0/2,(x1-x0)/2,(y1-y0)/2])
