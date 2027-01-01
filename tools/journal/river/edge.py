"""The river in the night sky with hints of its edges: short pieces of the canyon wall, a broken bank, boulders in the bed and along the sides."""
from sky import *
def noise(rs,sh,sc): z=cv2.GaussianBlur(np.float32(rs.rand(*sh)),(0,0),sc); return (z-z.mean())/z.std()
R1=cv2.imread('8378-1600.jpg')[...,::-1]/255.; h_,w_=R1.shape[:2]; R1=R1[int(.10*h_):int(.56*h_),int(.36*w_):int(.985*w_)]
def boulder(img,al,cx,cy,r,rs,wet,K):
    R=int(r*1.9)+4; x0,y0=int(cx)-R,int(cy)-R
    if x0<0 or y0<0 or x0+2*R>=img.shape[1] or y0+2*R>=img.shape[0]: return
    yy,xx=np.mgrid[-R:R,-R:R]/r; a=rs.uniform(0,np.pi); q=rs.uniform(.62,.9); u=xx*np.cos(a)+yy*np.sin(a); v=(-xx*np.sin(a)+yy*np.cos(a))/q; th=np.arctan2(v,u); ph=rs.uniform(0,6.3,4); rr=1+.10*np.sin(2*th+ph[0])+.07*np.sin(3*th+ph[1])+.04*np.sin(5*th+ph[2]); rho=np.hypot(u,v)/rr
    z=np.power(np.clip(1-rho**2.6,0,1),.62); z+=.07*noise(rs,z.shape,max(1,r*.16))*(z>0); 
    for _ in range(3): b=rs.uniform(0,6.3); z=np.minimum(z,.98-.55*np.clip(np.cos(b)*u+np.sin(b)*v-.15,0,9))      # worn flat faces
    z=cv2.GaussianBlur(np.float32(z),(0,0),max(.8,r*.045)); gy,gx=np.gradient(z*r*.75); n=np.dstack([-gx,-gy,np.ones_like(gx)]); n/=np.linalg.norm(n,axis=2,keepdims=True); l=np.clip(n@np.array([-.55,-.62,.56]),0,1)
    col=np.array([[.62,.61,.60],[.60,.54,.49],[.53,.57,.60],[.64,.52,.43]])[rs.randint(4)]*rs.uniform(.8,1.1); c=col*(.16+1.02*l**1.25)[...,None]*(1+.10*noise(rs,z.shape,max(.8,r*.07)))[...,None]
    if wet: c*=1-.42*np.clip((rho-.62)/.38,0,1)[...,None]
    m=np.clip((1-rho)*r/K+.5,0,1); s=np.clip(1.25-np.hypot((u-.0),(v))/rr,0,1); S=img[y0:y0+2*R,x0:x0+2*R]; A=al[y0:y0+2*R,x0:x0+2*R]
    M=np.float32([[1,0,.24*r],[0,1,.30*r]]); sh=cv2.GaussianBlur(cv2.warpAffine(np.float32(m),M,(2*R,2*R)),(0,0),r*.16)*.62; S*=1-(sh*np.clip(A,0,1))[...,None]
    if wet: f=np.exp(-((rho-1.10)/.10)**2)*np.clip(.15+.85*(-yy*.8+xx*.25),0,1)*np.clip(.6+.5*noise(rs,z.shape,r*.12),0,1)*.62; S[:]=S*(1-f[...,None])+np.array([.66,.80,.80])*f[...,None]
    S[:]=S*(1-m[...,None])+np.clip(c,0,1)*m[...,None]; A[:]=np.maximum(A,m)
WALL=.74
def D_hw(hw,p,nr,i,s): q=p[i]; v=hw[np.clip(q[:,1].astype(int),0,hw.shape[0]-1),np.clip(q[:,0].astype(int),0,hw.shape[1]-1)]; return gf(v,6)
def head(img,al,cx,cy,r,rs,fl,K):      # a rock standing in the river: its dry head, a dark wet band, the rest lost under the water, a broken ring of foam and a wake
    R=int(r*3.2)+4; x0,y0=int(cx)-R,int(cy)-R
    if x0<0 or y0<0 or x0+2*R>=img.shape[1] or y0+2*R>=img.shape[0]: return
    yy,xx=np.mgrid[-R:R,-R:R]/r; S=img[y0:y0+2*R,x0:x0+2*R]; sh=xx.shape; ph=rs.uniform(0,6.3,4); q=rs.uniform(.72,.92); sk=rs.uniform(-.25,.25); u=xx+sk*yy; th=np.arctan2(yy/q,u); rr=1+.09*np.sin(2*th+ph[0])+.07*np.sin(3*th+ph[1])+.04*np.sin(5*th+ph[2]); rho=np.hypot(u,yy/q)/rr
    z=np.power(np.clip(1-rho**2.4,0,1),.6)
    for _ in range(4): b=rs.uniform(0,6.3); z=np.minimum(z,1.0-.62*np.clip(np.cos(b)*u+np.sin(b)*yy/q-.10,0,9))
    z=cv2.GaussianBlur(np.float32(z+.05*noise(rs,sh,max(1,r*.16))*(z>0)),(0,0),max(.8,r*.05)); gy,gx=np.gradient(z*r*.85); n=np.dstack([-gx,-gy,np.ones_like(gx)]); n/=np.linalg.norm(n,axis=2,keepdims=True); l=np.clip(n@np.array([-.50,-.68,.54]),0,1)
    col=np.array([[.66,.64,.62],[.64,.57,.51],[.56,.60,.62],[.68,.55,.45]])[rs.randint(4)]*rs.uniform(.85,1.08); c=col*(.13+1.08*l**1.2)[...,None]*(1+.10*noise(rs,sh,max(.8,r*.07)))[...,None]
    wl=.30-.30*xx**2+.05*np.sin(5*xx+ph[3]); d=yy-wl; m=np.clip((1-rho)*r/K+.5,0,1); c*=(1-.50*np.clip((d+.26)/.16,0,1))[...,None]                # the wet band above the waterline
    sub=np.clip((1.25-np.hypot(xx,(yy-.28)/.85))/.5,0,1); S*=(1-.38*sub)[...,None]                                                                    # darker water round its foot
    under=m*np.clip(d*r/K,0,1)*np.exp(-np.clip(d,0,9)/.30)*.55; S[:]=S*(1-under[...,None])+c*np.array([.45,.75,.78])*under[...,None]
    a=xx*fl[0]+yy*fl[1]; b=-xx*fl[1]+yy*fl[0]; w=np.exp(-((np.abs(b)-.62-.20*np.clip(a,0,9))/.10)**2)*np.clip(a/.5,0,1)*np.clip(1-a/2.9,0,1)*np.clip(.5+.6*noise(rs,sh,r*.13),0,1)*.42; S[:]=S*(1-w[...,None])+np.array([.60,.78,.79])*w[...,None]
    top=m*np.clip(-d*r/K+.5,0,1); S[:]=S*(1-top[...,None])+np.clip(c,0,1)*top[...,None]
    f=np.exp(-(d/.085)**2)*np.clip((1.10-np.abs(u)/rr)/.12,0,1)*np.clip(.55+.5*noise(rs,sh,r*.11),0,1)*.80; S[:]=S*(1-f[...,None])+np.array([.72,.86,.86])*f[...,None]
def river2(name,deg,W,H,wid,tex,tint,gain,line,la,K=2,walls=(),bank=(),bed=0,side=(),sand=(),heads=0,seed=6):
    p,_=dens(fit(turn(w,deg),W*K,H*K,wid*K*.62+20*K),2600); rs=np.random.RandomState(6); n=len(p); vw=np.clip(1+gf(rs.normal(size=n),70)*1.9,.80,1.22)*wid*K/2; E=np.minimum(np.arange(n),n-1-np.arange(n)); fd=np.clip(E/300.,0,1); fd=fd*fd*(3-2*fd); sh=(H*K,W*K)
    t_=np.gradient(p,axis=0); t_/=np.hypot(*t_.T)[:,None]; nr=np.c_[-t_[:,1],t_[:,0]]
    yy,xx=np.mgrid[0:H*K,0:W*K]; D,I=cKDTree(p).query(np.c_[xx.ravel(),yy.ravel()],workers=2); D=D.reshape(sh); I=I.reshape(sh); hw=cv2.GaussianBlur(vw[I],(0,0),4); hw=hw*(1+.09*noise(rs,sh,30)+.03*noise(rs,sh,13)); FD=cv2.GaussianBlur(fd[I],(0,0),5); e=D/hw; al=np.clip((hw-D)/(2.2*K)+.5,0,1)*FD; sg=np.sign((xx-p[I,0])*nr[I,0]+(yy-p[I,1])*nr[I,1]); o=D-hw
    t=np.tile(tex,(H*K//tex.shape[0]+1,W*K//tex.shape[1]+1,1))[:H*K,:W*K]; l=t.mean(2,keepdims=True); c=(l+(t-l)*.55)*tint*gain; c=np.where(c>.42,.42+.42*(1-np.exp(-(np.maximum(c,.42)-.42)/.42)),c); c=c*(.62+.52*np.clip(np.clip(1-e,0,1)[...,None]/.35,0,1))
    r2=np.random.RandomState(seed); L1,L2,L3=noise(r2,sh,5*K),noise(r2,sh,16*K),noise(r2,sh,1.6*K)
    def span(a,b,ft=.28): u=(I/n-a)/(b-a); return np.clip(np.minimum(u,1-u)/ft,0,1)*((u>0)&(u<1))
    for a,b,s,ht in sand:      # a low bar of sand and gravel on the inside of a bend
        m=span(a,b,.5)*(sg==s); q=np.sqrt(m)*ht*K*(1+.12*L1); A=np.clip((q-np.abs(o-.1*q))/(5*K),0,1)*np.clip((o+3*K)/(4*K),0,1)*m**.4; A*=.72; cc=np.array([.40,.34,.28])*(1+.10*L3+.07*L1)[...,None]; al2=A+al*(1-A); c=(cc*A[...,None]+c*(al*(1-A))[...,None])/np.maximum(al2,1e-4)[...,None]; al=al2
    for a,b,s,ht,tp in walls:     # the canyon wall: it stands up behind the far bank, in the rock of his own photo, and sinks away at both ends
        i=np.arange(int(a*n),int(b*n)); B_=p[i]+nr[i]*s*(D_hw(hw,p,nr,i,s)-1.5*K)[:,None]; X=np.arange(W*K); by=np.full(W*K,np.nan)
        for (x0,y0),(x1,y1) in zip(B_[:-1],B_[1:]):
            for x in range(int(np.ceil(min(x0,x1))),int(max(x0,x1))+1): y=y0 if x1==x0 else y0+(y1-y0)*(x-x0)/(x1-x0); by[x]=y if np.isnan(by[x]) else min(by[x],y)
        ok=np.where(~np.isnan(by))[0]; x0,x1=ok[0],ok[-1]; by=np.interp(X,ok,by[ok]); u=(X-x0)/(x1-x0); en=np.clip(np.minimum(u,1-u)/tp,0,1); en=en*en*(3-2*en)
        rq=np.random.RandomState(int(a*1000)); st=np.repeat(rq.uniform(.72,1.05,60),rq.randint(12,34,60)*K)[:W*K]; st=np.pad(st,(0,max(0,W*K-len(st))),mode='edge'); top=ht*K*(.10+.90*en)*gf(st,2.0*K)+gf(rq.normal(size=W*K),2.5*K)*2.2*K
        h=by[None]-yy+0.; v=h/np.maximum(top,1)[None]; ins=(u[None]>0)&(u[None]<1)
        sc=(R1.shape[0]-2)/(ht*K*1.25); rk=cv2.remap(np.float32(R1),np.float32(np.abs(((xx-x0)*sc+40)%(2*(R1.shape[1]-3))-(R1.shape[1]-3))),np.float32(R1.shape[0]-2-np.clip(h,0,ht*K*1.2)*sc),cv2.INTER_AREA); rk=cv2.GaussianBlur(rk,(0,0),.7*K); lu=rk.mean(2,keepdims=True); rk=(rk*.8+lu*.2)**1.15
        fl=gf(rq.normal(size=W*K),2.2*K); fl/=fl.std(); rk=rk*(1+.20*fl.clip(-1.6,1.6))[None,:,None]*np.array([.98,.82,.73])*WALL; rk*=(.42+.58*np.clip(v/.55,0,1)+.14*np.exp(-((v-.97)/.05)**2))[...,None]
        A=np.clip(h/K+.5,0,1)*np.clip((top[None]-h)/K+.5,0,1)*ins*np.clip(en*3,0,1)[None]
        rf=np.clip(1+h/(13*K),0,1)*(h<0)*ins*en[None]*.42; c=c*(1-rf[...,None])+np.array([.16,.12,.11])*rf[...,None]*.8; al2=A+al*(1-A); c=(rk*A[...,None]+c*(al*(1-A))[...,None])/np.maximum(al2,1e-4)[...,None]; al=al2
    for a,b,s in bank:         # only a thin line of pale stone, broken, thicker in the middle
        m=span(a,b,.4)*(sg==s); q=m*(1.9+.9*L2.clip(-1.5,1.5))*K; A=np.clip((q-np.abs(o-.6*K))/(.9*K)+.3,0,1)*(q>.25*K)*np.clip(.75+.45*L1,0,1)*.85; cc=np.array([.70,.60,.49])*(1+.12*L3)[...,None]; al2=A+al*(1-A); c=(cc*A[...,None]+c*(al*(1-A))[...,None])/np.maximum(al2,1e-4)[...,None]; al=al2
    wob=gf(rs.normal(size=n),60); wob=wob/np.abs(wob).max()*wid*K*.36; c=np.array(c)
    st=[]; rb=np.random.RandomState(seed+3)
    for a,b,s,k in side:
        for _ in range(k): i=int(n*rb.uniform(a,b)); rr=K*rb.choice([2.4,4.2,6.5,9,12],p=[.16,.24,.28,.20,.12]); st.append((i,s*(vw[i]*rb.normal(1.03,.07)+rr*rb.uniform(-.5,.45)),rr,0))
    j=0
    while j<bed:
        i=int(n*rb.uniform(.10,.90)); of=rb.uniform(-.8,.8)*vw[i]; rr=K*rb.choice([4,6,8.5,11],p=[.25,.33,.27,.15]);
        if abs(of-wob[i])<rr+3*K: continue
        for h in range(rb.randint(1,4)): st.append((min(n-1,i+rb.randint(-26,26)*(h>0)),of+(h>0)*rb.normal(0,5*K),rr*(1 if h==0 else rb.uniform(.35,.7)),1))
        j+=1
    done=[]
    for i,of,rr,wet in sorted(st,key=lambda v:-v[2]):
        q=p[i]+nr[i]*of
        if any(np.hypot(*(q-d))<.8*(rr+z) for d,z in done) or abs(of-wob[i])<rr+2.5*K or E[i]<230: continue
        done.append((q,rr)); boulder(c,al,*q,rr,rb,wet or abs(of)<vw[i]*.95,K)
    rh=np.random.RandomState(seed+11); hs=[]; z0=0
    while len(hs)<heads and z0<4000:
        z0+=1; rr=K*rh.choice([6.5,9,12,15],p=[.24,.32,.28,.16]); i=int(n*rh.uniform(.10,.93)); of=rh.uniform(-.82,.82)*vw[i]; q=p[i]+nr[i]*of
        if abs(of)>vw[i]-.8*rr or abs(of-wob[i])<rr*1.02+2*K or any(np.hypot(*(q-v[0]))<(1.45 if rh.rand()<.25 else 3.2)*(rr+v[1])*.72 for v in hs) or np.abs((np.hypot(*(p[::6]-q).T)[np.abs(np.arange(0,n,6)-i)>120])).min()<vw[i]*1.0: continue
        hs.append((q,rr,-t_[i]))
    for q,rr,f_ in sorted(hs,key=lambda v:v[0][1]): head(c,al,*q,rr,rh,f_,K)
    k=np.zeros(sh,'u1'); q=p+nr*wob[:,None]; cv2.polylines(k,[np.int32(q[20:-20]*16)],False,255,int(line*K),cv2.LINE_AA,4); k=(k/255.*la)[...,None]; c=c*(1-k)+np.array([1,.96,.86])*k
    O=np.dstack([np.clip(c,0,1)*al[...,None],al]); O=cv2.resize(O,(W,H),interpolation=cv2.INTER_AREA); a=O[...,3:]; O[...,:3]=np.where(a>0,O[...,:3]/np.maximum(a,1e-4),0); cv2.imwrite(name,np.uint8(np.clip(O,0,1)[...,[2,1,0,3]]*255)); return p,nr,vw
if __name__=='__main__':
    bank=[(.14,.27,1),(.20,.30,-1),(.43,.53,-1),(.56,.65,1),(.63,.71,-1),(.74,.80,-1),(.70,.78,1)]
    river2('edge.png',-18,620,700,56,cover(S,1240,1400),np.array([.66,1.0,1.06]),1.05,2.4,.8,walls=[(.775,.925,-1,32,.40),(.255,.395,1,27,.36)],bank=bank,heads=20,side=[(.45,.50,-1,2),(.63,.68,-1,1)],seed=21)
