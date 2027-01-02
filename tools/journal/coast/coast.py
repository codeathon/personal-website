"""The California coast in the sky: his ride (ride.json) on the real land. Heights from the US Geological Survey (3DEP, dem.png: black 0, white 1800 m), colours from its aerial
pictures (land.png), both for longitude -123.3..-117.6 and latitude 33.5..38.2; the shore from Natural Earth (npm pack world-atlas). The land ends along the crest of the coast ranges,
found in the heights. Writes sky.webp and route.json: the road for the dot, the towns he slept in, and `waves`, pictures of the surf that rolls in when it is pointed at."""
import json,numpy as np,cv2,numba as nb,cairocffi as cairo
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as G, gaussian_filter1d as gf, map_coordinates as mc
ss=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1)); KX=111.32*np.cos(np.radians(35.9)); KY=111.; O=(-123.3,38.2)      # km east and south of the corner
d=json.load(open('/home/claude/personal-website/journal/bikecation/ride.json')); R=np.c_[(np.array(d['lon'])-O[0])*KX,(O[1]-np.array(d['lat']))*KY]; stops=[0]+list(d['legs'][1:])+[len(R)-1]
t=json.load(open('world-atlas-2.0.2/package/land-10m.json')); s=np.array(t['transform']['scale']); q=np.array(t['transform']['translate'])
ST=.25; W0,H0=int(5.7*KX/ST),int(4.7*KY/ST); P=760; wall=np.zeros((H0+2*P,W0+2*P),'u1')      # the plan: a quarter of a km a cell
for a in t['arcs']:
    a=np.cumsum(np.array(a),0)*s+q; b=np.c_[(a[:,0]-O[0])*KX,(O[1]-a[:,1])*KY]/ST+P
    if ((b>-50)&(b<[W0+2*P+50,H0+2*P+50])).all(1).any(): cv2.polylines(wall,[np.int32(np.round(np.clip(b,-5000,9000)*16))],False,255,1,8,4)
gg=lambda lo,la:(int((lo-O[0])*KX/ST+P),int((O[1]-la)*KY/ST+P)); cv2.line(wall,gg(-122.52,37.78),gg(-122.47,37.835),255,2); sea=wall.copy(); cv2.floodFill(sea,np.zeros((sea.shape[0]+2,sea.shape[1]+2),'u1'),gg(-122.6,35.6),128); 
for q_ in((-122.33,37.72),(-122.42,37.95),(-122.15,37.57)):
    x_,y_=gg(*q_)
    if sea[y_,x_]==0: cv2.floodFill(sea,np.zeros((sea.shape[0]+2,sea.shape[1]+2),'u1'),(x_,y_),64)
bay=(sea==64); print('bay km2',bay.sum()*ST*ST); sea=(sea==128)
n,lab,st,_=cv2.connectedComponentsWithStats(np.uint8(~sea)); main=lab==1+st[1:,4].argmax(); c_=slice(P,-P); D_=edt(~main)*ST; I_=edt(main)*ST; near_=edt(~sea)*ST; sea_,bay_=sea,bay; sea=sea[c_,c_]; bay=bay[c_,c_]
fit=lambda f,m=cv2.INTER_CUBIC:cv2.resize(f,(W0,H0),interpolation=m)
dm=cv2.imread('dem.png',0).astype('f4'); dm=np.where(np.abs(dm-187)<1.5,0,dm) if 0 else dm; HT=fit(dm)/255*1.8; HT[sea|bay]=0; HT=G(np.clip(HT,0,1.8),.8)
im=cv2.imread('land.png')[...,:3]; bad=np.uint8((im.min(2)>235)|(im.max(2)<14)); sm=cv2.resize(np.uint8(sea),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_AREA)>0; bad=cv2.dilate(np.uint8(bad|cv2.dilate(np.uint8(sm),np.ones((7,7)))),np.ones((3,3))); im=cv2.inpaint(im,bad,6,cv2.INPAINT_TELEA); LC=fit(im)[...,::-1].astype('f4')/255
WIDE=1.1; FOAM=.75
PK=P*ST; sea,bay,D,I,near=S_=sea_,bay_,D_,I_,near_
big=lambda f:np.pad(f,((P,P),(P,P))+((0,0),)*(f.ndim-2),mode='edge'); HT=np.pad(HT,P); LC=big(LC); HT[sea|bay]=0; R=R+PK; O=(O[0]-PK/KX,O[1]+PK/KY); H0,W0=HT.shape
SOFT=6.5; HS=G(HT,SOFT)*ss(0,1.6,near)      # the land glossed over: rounded ranges, no ridges or gullies
LC=np.dstack([G(LC[...,i],22) for i in range(3)]); hy=ss(.03,.22,HS)[...,None]; hi=ss(.55,1.15,HS)[...,None]; LC=.42*LC+.58*((np.array([.60,.52,.37])*(1-hy)+np.array([.30,.37,.21])*hy)*(1-hi)+np.array([.56,.53,.45])*hi)      # sand, then green, then pale tops
def noise(h,w,sx,sy,seed,o=4):
    r=np.random.RandomState(seed); v=0; a=1
    for _ in range(o): g=r.rand(max(4,int(h/sy)+3),max(4,int(w/sx)+3)).astype('f4'); v=v+a*(cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC)-.5); a*=.55; sx=max(1.2,sx/2); sy=max(1.2,sy/2)
    return v/v.std()
def shade(z,lx,ly,lz=.75):
    gy,gx=np.gradient(HS*z,ST); n=np.sqrt(gx**2+gy**2+1); l=np.hypot(np.hypot(lx,ly),lz); return np.clip((-gx*lx-gy*ly+lz)/n/l,0,1)
def ground(z,lx,ly,sat=1.15,gain=1.25):      # his coast: real colours, moon from over the sea
    sh=shade(z,lx,ly); c=LC*LC*.35+LC*.65; lu=c@np.array([.3,.59,.11],'f4'); c=np.clip(lu[...,None]+(c-lu[...,None])*sat,0,1); c=c*(.20+1.15*sh[...,None]**1.15)*gain*np.array([.86,.94,1.05]); sand=np.exp(-(near/WIDE)**2)*ss(.20,.03,HS); c=np.where(bay[...,None],np.array([.03,.17,.22]),c); return c*(1-.75*sand[...,None])+np.array([.80,.70,.52])*.75*sand[...,None]*(.5+.6*sh[...,None])
sm_=lambda f,r:G(f,r)
def swell():      # the real chop of the sea off Big Sur (sea.png, the same aerial pictures), turned so that its crests run with the coast
    g=cv2.imread('sea.png')[400:985,520:1195,:3].astype('f4')@np.array([.2,.5,.3],'f4'); g=g-G(g,26); g=g/np.sqrt(G(g*g,40)+30); g=np.pad(g,((585,585),(675,675)),mode='reflect'); a=np.radians(-38); k=SW; cx,cy=g.shape[1]/2,g.shape[0]/2
    M=np.float32([[np.cos(a)/k,np.sin(a)/k,0],[-np.sin(a)/k,np.cos(a)/k,0]]); M[:,2]=[cx-(M[0,0]*W0/2+M[0,1]*H0/2),cy-(M[1,0]*W0/2+M[1,1]*H0/2)]; return cv2.warpAffine(g,M,(W0,H0),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REFLECT)
SW=2.3
def water(scale):       # its colours from the same picture: turquoise over the sand, teal, then the deep blue
    dd=np.maximum(D,0)/scale; lo=noise(H0,W0,220,220,11,3); v=dd*(1+.16*lo); st=(0,5,15,42,100,400); cs=np.array([(.24,.66,.66),(.10,.52,.60),(.035,.34,.54),(.03,.22,.46),(.03,.145,.35),(.02,.08,.22)]); c=np.dstack([np.interp(v,st,cs[:,q_]) for q_ in range(3)])
    t=swell(); c=c*(1+.17*np.clip(t,-1.6,2.2))[...,None]; gl=np.clip(t-1.15,0,1.6)*ss(3,14,dd)*(.55+.45*np.clip(noise(H0,W0,170,120,21,2),-1,1)); c=c+np.array([.62,.78,.86])*(.20*gl)[...,None]      # the light on the crests
    fine=noise(H0,W0,7,7,31,3); mid=noise(H0,W0,34,34,32,3); big=noise(H0,W0,110,110,33,2)
    wide=2.0+1.5*np.clip(mid+.5*big,-1,2.2); f=ss(wide+1.0,wide-1.0,dd+.75*fine)      # the surf on the rocks, never the same width twice
    for o,w,a,cut in((7.5,1.25,.95,-.15),(14,1.15,.80,.25),(23,1.0,.60,.6)):      # the waves behind it: lit green on the way up, white where they break
        u_=dd-o-1.7*mid-.9*big; brk=ss(cut-.25,cut+.35,noise(H0,W0,90,90,int(40+o),2)+.35*mid); c=c+np.array([.05,.20,.19])*(np.exp(-((u_-1.9)/1.6)**2)*.9*brk)[...,None]; f=np.maximum(f,a*brk*ss(w+.55,w-.55,np.abs(u_)+.55*fine*ss(-2,2,-u_+1)+.25*fine)); f=np.maximum(f,a*.42*brk*ss(.15,.9,fine)*ss(-4.5,-.5,u_)*(u_<0))
    cap=ss(2.75,3.3,noise(H0,W0,9,5,77,2)+.25*t)*ss(16,40,dd); f=np.maximum(f,.7*cap)      # a few white horses far out
    isl_=edt(sea)*ST; f=np.maximum(f,.85*ss(2.2,.6,isl_+.5*fine)*(D>8)*sea)
    f=f*(FOAM*(.55+.45*ss(3,11,dd)))      # quiet enough to leave the road the brightest thing, quietest right beside it
    return np.clip(c,0,1)*(1-f[...,None])+np.array([.95,.98,.98])*f[...,None]
from skimage.graph import route_through_array
# the land ends where the mountains do: along the highest line of the coast ranges, found in the height map
g2=2; h=cv2.resize(HT,None,fx=1/g2,fy=1/g2,interpolation=cv2.INTER_AREA); i2=cv2.resize(np.float32(I),(h.shape[1],h.shape[0]),interpolation=cv2.INTER_AREA); wet=cv2.resize(np.uint8(sea|bay),(h.shape[1],h.shape[0]),interpolation=cv2.INTER_NEAREST)>0
km=ST*g2; top=h-G(h,8/km); cost=1/(.05+np.clip(h,0,1.5)*.55+np.clip(top,0,.5)*2.2)**2.1; cost*=1+np.clip((i2-48)/9,0,8)**2+np.clip((11-i2)/3,0,6); cost[wet]=4e3
pt=lambda lo,la:(int((O[1]-la)*KY/km),int((lo-O[0])*KX/km)); way=[pt(*q_) for q_ in((-122.385,37.700),(-122.05,37.22),(-121.50,36.78),(-120.62,35.62),(-119.90,34.88),(-119.20,34.56),(-118.60,34.38),(-118.12,34.29))]; line=[]
for a,b in zip(way,way[1:]): line+=route_through_array(cost,a,b,fully_connected=True,geometric=True)[0]
line+= [pt(-118.00,34.10),pt(-118.02,33.90),pt(-118.10,33.70)]
Lp=(np.array(line)[:,::-1]+.5)*g2; wall2=np.uint8(sea|bay); cv2.polylines(wall2,[np.int32(Lp*16)],False,1,3,8,4)
cv2.line(wall2,(int((-122.52-O[0])*KX/ST),int((O[1]-37.80)*KY/ST)),(int((-122.45-O[0])*KX/ST),int((O[1]-37.835)*KY/ST)),1,3); f=wall2.copy(); cv2.floodFill(f,None,(int((-121.65-O[0])*KX/ST),int((O[1]-36.15)*KY/ST)),2); ours=f==2; ours=cv2.morphologyEx(np.uint8(ours),cv2.MORPH_CLOSE,np.ones((5,5)))>0; ours&=~sea&~bay; print('km2',ours.sum()*ST*ST)
past=edt(~ours)*ST; far=ss(3.2,.3,past); far=np.where(bay,0,far)      # the far side of the crest falls away into the dark
yy,xx=np.mgrid[0:H0,0:W0]*ST; isl=~sea&(I==0)&~bay&(yy>300+PK)&(yy<R[-1,1]+38); end=ss((-117.92-O[0])*KX,(-118.26-O[0])*KX,xx+.25*(yy-460-PK))
far*=np.where(yy>440+PK,end,1)
lan=ground(28,-.80,.42,1.05,1.2); lan=lan*(1-.55*ss(0,2.6,past)[...,None]*(past>0)[...,None])
rim=np.exp(-(edt(ours)*ST/1.1)**2)*ours*ss(.2,.5,HS); lan=lan*(1+.55*rim[...,None])      # moon on the crest itself
u=(R[-1]-R[0])/np.hypot(*(R[-1]-R[0])); L=(R[-1]-R[0])@u; al=((xx-R[0,0])*u[0]+(yy-R[0,1])*u[1])/L
sw=ss(R[-1,1]+105,R[-1,1]-10,yy+.10*(R[-1,0]-xx))*ss(255,90,D)*ss(-.085,.035,al)*ss(1.10,1.0,al)
C=np.where(sea[...,None],water(1.35),lan); k=np.where(sea,sw,far); k=np.where(isl,ss(1.07,1.02,al),k); k=np.where(bay|((yy<R[0,1]-45)&~sea),0,k)
k=np.where(sea,G(k,.7),k)
SC=.5; EX,EY=170,60; OX,OY,W,H,sp,ex=250-PK/SC,70-PK*.93/SC,1500,1180,.93,15.      # the water runs EX and EY past the frame, to the left and below      # a little from the south, so that the crests stand up along the edge
@nb.njit(parallel=True,fastmath=True)
def tilt(h,k,C,W2,H2,sc,ox,oy,ST,sp,ex):
    out=np.zeros((H2,W2,4),np.float32); hh,ww=h.shape
    for c in nb.prange(W2):
        x=(c*sc-ox)/ST; i=int(np.floor(x)); top=float(H2)
        if i<0 or i>=ww-1: continue
        a=x-i
        for j in range(hh-1,-1,-1):
            kk=k[j,i]*(1-a)+k[j,i+1]*a
            y=(j*ST*sp-(h[j,i]*(1-a)+h[j,i+1]*a)*ex*min(1.,kk*1.)+oy)/sc
            if y>=top: continue
            p=int(np.ceil(top))-1
            while p>=y and p>=0:
                if p<H2:
                    for q in range(3): out[p,c,q]=(C[j,i,q]*(1-a)+C[j,i+1,q]*a)*kk
                    out[p,c,3]=kk
                p-=1
            top=min(top,y)
    return out
Z=2; A=tilt(np.float32(np.where(sea,0,HS)),np.float32(k),np.float32(C),(W+EX)*Z,(H+EY)*Z,SC/Z,(OX+EX)*SC,OY*SC,ST,sp,ex); hr=mc(HS,[R[:,1]/ST,R[:,0]/ST],order=1); P=np.c_[gf(R[:,0]/SC+OX,1.2),gf((R[:,1]*sp-hr*ex)/SC+OY,1.6)]
E_=255*np.dstack([A[...,2::-1],A[...,3:]]).clip(0,1); E_[...,:3]=np.minimum(E_[...,:3],E_[...,3:]); S=cairo.ImageSurface.create_for_data(bytearray(np.ascontiguousarray(E_.astype('u1')).tobytes()),cairo.FORMAT_ARGB32,(W+EX)*Z,(H+EY)*Z,(W+EX)*Z*4); c=cairo.Context(S); c.scale(Z,Z); c.translate(EX,0); c.set_line_cap(1); c.set_line_join(1)
for w,col in((11,(.02,.03,.05,.30)),(8.4,(.02,.03,.05,.67)),(5.6,(1,.88,.62,1))): c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; c.set_source_rgba(*col); c.set_line_width(w); c.stroke()
for i,j in enumerate(stops):      # where he slept, and both ends
    p=P[j]; big=i in(0,len(stops)-1); r=45 if big else 31; g=cairo.RadialGradient(*p,0,*p,r); g.add_color_stop_rgba(0,1,.886,.69,.9); g.add_color_stop_rgba(1,1,.886,.69,0); c.set_source(g); c.arc(*p,r,0,7); c.fill(); c.arc(*p,9.5 if big else 6.8,0,7); c.set_source_rgba(1,.97,.9,1); c.fill()
S.write_to_png('sky.png'); from PIL import Image; Image.open('sky.png').resize((W+EX,H+EY),Image.LANCZOS).save('sky.webp',quality=88,method=6)
# the waves that roll in when it is pointed at: the same broken surf, painted farther out and then nearer, shown one after the other
fine,mid,big=noise(H0,W0,7,7,31,3),noise(H0,W0,34,34,32,3),noise(H0,W0,110,110,33,2); waves=[]
for n_,(o,wd,a_) in enumerate(((34,1.5,.62),(25,1.6,.78),(16.5,1.7,.9),(9,1.9,1.))):
    u_=np.maximum(D,0)/1.35-o-2.0*mid-1.2*big; brk=ss(-.55,.25,noise(H0,W0,90,90,61,2)+.35*mid); f=brk*np.maximum(ss(wd+.6,wd-.6,np.abs(u_)+.6*fine),.45*ss(.1,.9,fine)*ss(-6,-.5,u_)*(u_<0)); f=f*a_*sea*np.clip(sw*1.3,0,1)
    w_=tilt(np.zeros((H0,W0),np.float32),np.float32(f),np.float32(np.full((H0,W0,3),.97)),W+EX,H+EY,SC,(OX+EX)*SC,OY*SC,ST,sp,ex)[...,3].clip(0,1); g_=np.dstack([np.full(w_.shape+(3,),248,'u1'),np.uint8(w_*255)]); Image.fromarray(g_).resize((int((W+EX)*.7),int((H+EY)*.7)),Image.LANCZOS).save(f'surf{n_+1}.webp',quality=70,method=6); waves.append(f'bikecation/surf{n_+1}.webp')
Q=cv2.approxPolyDP(np.float32(P).reshape(-1,1,2),1.,False)[:,0]; v=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))]; at=lambda p:round(float(v[np.hypot(*(Q-p).T).argmin()]/v[-1]),4)
TOWNS=(('San Francisco',52,30,'start','stay'),('Santa Cruz',-56,56,'end'),('Monterey',-62,34,'end'),('Big Sur',-62,40,'end'),('Morro Bay',-70,44,'end'),('Lompoc',-84,44,'end'),('Santa Barbara',-10,-158,'start'),('Los Angeles',-10,-135,'start','stay'))
names=[[at(P[j]),round(float(P[j,0]+t_[1])),round(float(P[j,1]+t_[2])),t_[0],*t_[3:]] for j,t_ in zip(stops,TOWNS)]
json.dump(dict(size=[W,H],image=[-EX,0,W+EX,H+EY],path='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in Q),time=16,type=80,names=names,waves=waves),open('route.json','w')); print(len(Q),waves,names)
q=np.array(Image.open('sky.webp').convert('RGBA')).astype(float)/255; b=q[...,:3]*q[...,3:]+np.array([.015,.03,.10])*(1-q[...,3:]); cv2.imwrite('/tmp/d.png',np.uint8(b*255)[...,::-1])
