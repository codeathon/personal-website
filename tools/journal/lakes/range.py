"""The real land of the Mammoth hike for the sky: height from the US Geological Survey (3DEP), where snow, trees, rock and water lie from its aerial picture and lake map,
the colours from his own photos: each kind of ground has a tone in the shade and a tone in the light."""
import cv2,numpy as np,sys,numba as nb
from scipy.ndimage import gaussian_filter as G, map_coordinates as mc, gaussian_filter1d as gf
from geo import rx,ry,xy,KX,KY,O,T,D,M2,B2,at as nhd
@nb.njit(parallel=True,fastmath=True)
def cast(ch,U,V,rt,fw,x0,y0,ST,sp,cp,ex,h0,PX,oy,H_):      # column by column, near to far: whatever stands up above what is in front of it
    h,w,n=ch.shape; out=np.zeros((H_,len(U),4),np.float32)
    for c in nb.prange(len(U)):
        hor=-1; s=np.zeros(n)
        for q in range(len(V)):
            v=V[q]; fx=(U[c]*rt[0]+v*fw[0]-x0)/ST; fy=(U[c]*rt[1]+v*fw[1]-y0)/ST; i=int(np.floor(fx)); j=int(np.floor(fy))
            if i<0 or j<0 or i>=w-1 or j>=h-1: continue
            if ch[j,i,1]<.004: continue
            a=fx-i; b=fy-j
            for k in range(n): s[k]=(ch[j,i,k]*(1-a)+ch[j,i+1,k]*a)*(1-b)+(ch[j+1,i,k]*(1-a)+ch[j+1,i+1,k]*a)*b
            y=max(0,int(-(v*sp+(s[0]-h0)*ex*cp)/PX-oy))
            if hor<0: hor=min(H_-1,y+1)      # the nearest land: nothing hangs below it
            while hor>y:
                hor-=1
                for k in range(3): out[hor,c,k]=s[2+k]
                out[hor,c,3]=s[1]
    return out
@nb.njit(parallel=True)
def behind(HV,px,py,ph,fw,x0,y0,ST,ex,tp):
    r=np.zeros(len(px),np.bool_)
    for i in nb.prange(len(px)):
        for k in range(2,300):
            d=k*20.; a=int((px[i]-fw[0]*d-x0)/ST); b=int((py[i]-fw[1]*d-y0)/ST)
            if a<0 or b<0 or a>=HV.shape[1] or b>=HV.shape[0]: break
            if HV[b,a]*ex>(ph[i]+25)*ex+d*tp: r[i]=True; break
    return r
FRONT=.8      # how softly the near side ends
W,S_,E,N=-119.245,37.64,-119.065,37.76; ST=8.
def crop(f,g=1): a=cv2.imread(f,0 if g else 1); H_,W_=a.shape[:2]; s=min(W_/1350,1.); w,h=1350*s,900*s; return a[int(round((H_-h)/2)):int(round((H_+h)/2)),int(round((W_-w)/2)):int(round((W_+w)/2))]
x0,y0=(W-O[0])*KX,(O[1]-N)*KY; x1,y1=(E-O[0])*KX,(O[1]-S_)*KY; X,Y=np.meshgrid(np.arange(x0,x1,ST),np.arange(y0,y1,ST)); SH=X.shape
up=lambda a: cv2.resize(a,(SH[1],SH[0]),interpolation=cv2.INTER_CUBIC)
lo,hi=up(crop('dem/lo.jpg').astype('f4')),up(crop('dem/hi.jpg').astype('f4')); Hl,Hh=2200+lo/255*920,3100+hi/255*920; k=np.clip((Hl-3040)/50,0,1); k=np.where((hi<5)&(Hl<3110),0,k); HT=Hl*(1-k)+np.maximum(Hh,3090)*k; md=cv2.medianBlur(np.float32(HT),5); md=cv2.medianBlur(md,5); md2=cv2.resize(cv2.medianBlur(np.float32(cv2.resize(HT,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)),5),(SH[1],SH[0]),interpolation=cv2.INTER_CUBIC); bad=cv2.dilate(np.uint8(np.abs(HT-md)>9),np.ones((7,7))); bad&=np.uint8((Hl>2900)&(Hl<3115)|(Hh<3180)&(Hh>3095)); HT=G(np.where(bad>0,md2,HT),1.1)
a=[crop(f'dem/a{i}{j}.jpg',0) for i in(0,1) for j in(0,1)]; AE=up(np.vstack([np.hstack(a[:2]),np.hstack(a[2:])])).clip(0,255).astype('f4')/255
b,g,r=[AE[...,i] for i in range(3)]; lum=AE.mean(2); sat=AE.max(2)-AE.min(2)
water=nhd(M2,B2,X,Y); inb=water>=0; dk=((lum<.20)&(b>r+.02)).astype('f4'); dk=cv2.morphologyEx(dk,cv2.MORPH_OPEN,np.ones((5,5))); wa=G(np.where(inb,np.clip(water/255,0,1),dk),.7); ice=wa.copy(); sl0=np.degrees(np.arctan(np.hypot(*np.gradient(G(HT,2.5),ST)))); wa=wa*np.clip((9-sl0)/4,0,1); ice=np.clip(ice-wa,0,1)
sn=np.clip((lum-.80)/.08,0,1)*np.clip((.09-sat)/.04,0,1)
gy,gx=np.gradient(G(HT,1.5),ST); gr=np.hypot(gx,gy); slope=np.degrees(np.arctan(gr)); ne=(gy*.7-gx*.7); rs=np.random.RandomState(4); nz=G(rs.rand(*SH),9); nz=(nz-nz.mean())/nz.std()
more=np.clip((HT-3050)/250,0,1)*np.clip((ne/(gr+1e-3)+.1)/.5,0,1)*np.clip((40-slope)/8,0,1)*np.clip(nz*.9+.2,0,1); sn=np.maximum(np.maximum(sn,ice),more*.95)*(1-wa)      # his July had more snow left on the north-east slopes than the aerial picture
tr=np.clip((.37-lum)/.10,0,1)*np.clip((g-b)/.03,0,1)*(HT<3250); mead=np.clip((g-r-.01)/.04,0,1)*(1-tr); DARK=np.clip((HT-3080)/300,0,1)*np.clip((slope-24)/16,0,1)
def tones(n,box,lo=12,hi=88,green=0): a=cv2.imread(f'w/{n}.png'); f=a.shape[1]/620; p=a[int(box[1]*f):int(box[3]*f),int(box[0]*f):int(box[2]*f)].reshape(-1,3)[...,::-1]/255.; p=p[p[:,1]>p[:,2]+.06] if green else p; l=p.mean(1); q=np.percentile(l,[lo,hi]); return np.array([p[l<=q[0]].mean(0),p[l>=q[1]].mean(0)])
C=dict(peak=tones('0268',(215,385,300,440)),granite=tones('0268',(20,540,250,610),15,80),snow=tones('0268',(338,408,380,432),20,60),tree=tones('0279',(130,10,400,80),20,80,1),grass=tones('0279',(20,180,150,240),15,65),lake=tones('0281',(250,180,590,285),25,70))
def render(az,pitch,ex,PX,sun=(-.62,.38,.68),fade=900,style=None):      # looking toward az, from this far above; sun = (to the right, toward you, up)
    A_=np.radians(az); fw=np.array([np.sin(A_),-np.cos(A_)]); rt=np.array([np.cos(A_),np.sin(A_)])
    n=np.dstack([-gx*ex,-gy*ex,np.ones(SH)]); n/=np.linalg.norm(n,axis=2,keepdims=True); L3=np.array([*(rt*sun[0]-fw*sun[1]),sun[2]]); L3/=np.linalg.norm(L3); lam=np.clip(n@L3,0,1); occ=np.clip(.5+(HT-G(HT,45))/420,0,1); l=np.clip(.10+1.05*lam**1.25,0,1)*(.62+.38*occ); det=np.clip(.5+(lum-G(lum,7))*2.2,0,1); l=np.clip(l*(.72+.56*det),0,1)[...,None]
    mix=lambda c,q=l: c[0]*(1-q)+c[1]*q
    col=mix(C['granite'])*(1-DARK[...,None])+mix(C['peak'])*DARK[...,None]; col=col*(1-mead[...,None]*.6)+mix(C['grass'])*mead[...,None]*.6; col=col*(1-tr[...,None])+mix(C['tree'])*tr[...,None]; col=col*(1-sn[...,None])+mix(C['snow'],np.clip(l*1.1+.1,0,1))*sn[...,None]; col=col*(1-wa[...,None])+mix(C['lake'],np.clip(.5+.15*nz,0,1)[...,None])*wa[...,None]
    pts=np.r_[np.c_[rx,ry],[xy(37.6975,-119.196),xy(37.6895,-119.2015),xy(37.672,-119.185),xy(37.662,-119.172),xy(37.745,-119.125),xy(37.742,-119.15),xy(37.72,-119.092),xy(37.70,-119.076),xy(37.675,-119.074)]]; hull=cv2.convexHull(np.float32((pts-[x0,y0])/ST))[:,0]; m=np.zeros(SH,'u1'); cv2.fillPoly(m,[np.int32(hull)],1); dd=cv2.distanceTransform(1-m,cv2.DIST_L2,5)*ST; vv=X*fw[0]+Y*fw[1]; fd=np.where(vv<np.median(rx*fw[0]+ry*fw[1]),fade*FRONT,fade); fd=G(fd,40); al=1-np.clip((dd+nz*(fd*.13)-90)/fd,0,1); al=al*al*(3-2*al)
    al0=al
    if style: col,al=style(dict(l=l[...,0],al=al,col=col,lam=lam,occ=occ,det=det)); al=np.maximum(al,.0045*(al0>.004))
    K=np.array([[x0,y0],[x1,y0],[x0,y1],[x1,y1]]); U=np.arange((K@rt).min(),(K@rt).max(),PX); V=np.arange((K@fw).min(),(K@fw).max(),PX*.5); sp,cp=np.sin(np.radians(pitch)),np.cos(np.radians(pitch)); h0=2400.; scr=lambda v,h: -(v*sp+(h-h0)*ex*cp)/PX; oy=scr(V[-1],4010)-20; H_=int(scr(V[0],2200)-oy)+30
    out=cast(np.dstack([HT,al,col]).astype('f4'),U,V,rt,fw,x0,y0,ST,sp,cp,ex,h0,PX,oy,H_)
    rh=mc(HT,[(ry-y0)/ST,(rx-x0)/ST],order=1); P=np.c_[(rx*rt[0]+ry*rt[1]-U[0])/PX,scr(rx*fw[0]+ry*fw[1],rh+14)-oy]; P=np.c_[gf(P[:,0],1.5),gf(P[:,1],1.5)]; hid=behind(np.where(al0>.3,HT,0),rx,ry,rh,fw,x0,y0,ST,ex,sp/cp)
    ys,xs=np.nonzero(out[...,3]>.05); bb=(xs.min(),ys.min(),xs.max()+1,ys.max()+1); return np.clip(out[bb[1]:bb[3],bb[0]:bb[2]],0,1),P-[bb[0],bb[1]],hid,dict(rt=rt,fw=fw,sp=sp,cp=cp,ex=ex,h0=h0,PX=PX,oy=oy,U0=U[0],bb=bb,al=al0)
if __name__=='__main__':
    print('highest',round(HT.max())); [print(n_,(v*255).astype(int).tolist()) for n_,v in C.items()]; R=[]
    for az,pi in((215,34),(250,34),(290,32),(320,32)):
        o,P,hid=render(az,pi,1.25,15); b=np.ones((*o.shape[:2],3))*np.array([.03,.05,.16]); b=b*(1-o[...,3:])+o[...,:3]*o[...,3:]; b=np.uint8(b[...,::-1]*255).copy()
        for i in range(len(P)-1):
            if not hid[i]: cv2.line(b,tuple(int(v) for v in P[i]),tuple(int(v) for v in P[i+1]),(150,225,255),2,cv2.LINE_AA)
        cv2.putText(b,f'{az}/{pi} hidden {hid.mean():.2f}',(10,24),0,.7,(255,255,255),1); s=900/b.shape[1]; b=cv2.resize(b,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); z=np.zeros((660,900,3),'u1'); z[:min(660,b.shape[0])]=b[:660]; R.append(z)
    cv2.imwrite('/tmp/rg.png',np.vstack([np.hstack(R[:2]),np.hstack(R[2:])]))
