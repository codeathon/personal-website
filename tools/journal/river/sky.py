"""The river in the night sky: only the part that was walked in the water, filled with the water of one of the photos (water.png, a crop of IMG_8355, not in git)."""
import cairocffi as cairo,numpy as np
from scipy.ndimage import gaussian_filter1d as gf
g=np.load('g.npz'); w=g['main'][int(g['i0']):int(g['i1'])][:,::-1].copy(); w=w[int(.372*len(w)):]; w=np.c_[gf(w[:,0],6),gf(w[:,1],6)]; print('m in the water',len(w)*2,np.ptp(w,axis=0))
def turn(p,deg): a=np.radians(deg); return p@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
def fit(p,W,H,pad): s=min((W-2*pad)/np.ptp(p[:,0]),(H-2*pad)/np.ptp(p[:,1])); return (p-(p.max(0)+p.min(0))/2)*s+[W/2,H/2]
def dens(p,n=900): d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,d[-1],n); return np.c_[np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1])],d[-1]
def draw(name,deg,W,H,wid,style,line=2.4,la=.6):
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(S); c.set_line_cap(1); c.set_line_join(1); p,L=dens(fit(turn(w,deg),W,H,wid*.75+14)); t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]; nrm=np.c_[-t[:,1],t[:,0]]; rs=np.random.RandomState(4); n=len(p)
    vw=1+.16*gf(rs.normal(size=n),22)*6; vw=np.clip(vw,.78,1.25); half=wid/2*vw
    def poly(q,col,a,lw): c.new_path(); [c.line_to(*v) for v in q]; c.set_source_rgba(*col,a); c.set_line_width(lw); c.stroke()
    fade=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/26.,0,1)
    if style=='water':
        c.new_path(); [c.line_to(*v) for v in p+nrm*half[:,None]]; [c.line_to(*v) for v in (p-nrm*half[:,None])[::-1]]; c.close_path(); c.set_source_rgb(.62,.76,.75); c.fill_preserve(); c.set_line_width(2); c.stroke()
        for k,col in ((.86,(.50,.68,.68)),(.68,(.38,.58,.60)),(.44,(.29,.49,.53))): c.new_path(); o=gf(rs.normal(size=n),16)*wid*.35; [c.line_to(*v) for v in p+nrm*(half*k+o*(1-k))[:,None]]; [c.line_to(*v) for v in (p-nrm*(half*k-o*(1-k))[:,None])[::-1]]; c.close_path(); c.set_source_rgba(*col,.8); c.fill()
        for _ in range(int(L*wid/260)):
            a=rs.randint(0,n-30); m=rs.randint(7,26); o=rs.uniform(-.85,.85); i=np.arange(a,min(n,a+m)); q=p[i]+nrm[i]*(half[i]*o+np.sin(i*.35+a)*wid*.018)[:,None]; b=rs.rand(); poly(q,(.90,.97,.96) if b<.62 else (.16,.33,.38),.20+.38*rs.rand() if b<.62 else .22,rs.uniform(.8,2.2)*wid/42)
    if style=='strands':
        for o in np.linspace(-1,1,9):
            q=p+nrm*(half*o+gf(rs.normal(size=n),12)*wid*.28)[:,None]; e=abs(o); poly(q,(.80-.25*(1-e),.93-.10*(1-e),.93-.06*(1-e)),.40+.42*e,wid/30)
    if style=='glow':
        for k,a in ((2.3,.05),(1.8,.07),(1.4,.10)): poly(p,(.55,.85,.86),a,wid*k)
        poly(p,(.47,.70,.71),1,wid); poly(p,(.30,.52,.56),.75,wid*.62); q=p-nrm*(wid*.30); poly(q,(.90,.98,.97),.50,wid*.07)
    wob=gf(rs.normal(size=n),9)*wid*.35; poly(p+nrm*wob[:,None],(1,.96,.86),la,line); S.write_to_png(f'{name}.png')
import cv2
from scipy.spatial import cKDTree
w=w[:int(.962*len(w))]
def river(name,deg,W,H,wid,tex,tint,gain,line,la,K=2):
    p,_=dens(fit(turn(w,deg),W*K,H*K,wid*K*.62+6*K),2600); rs=np.random.RandomState(6); n=len(p); vw=np.clip(1+gf(rs.normal(size=n),70)*1.9,.80,1.22)*wid*K/2; en=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/170.,0,1); fd=np.clip(np.minimum(np.arange(n),n-1-np.arange(n))/300.,0,1); fd=fd*fd*(3-2*fd)
    yy,xx=np.mgrid[0:H*K,0:W*K]; D,I=cKDTree(p).query(np.c_[xx.ravel(),yy.ravel()],workers=2); D=D.reshape(H*K,W*K); hw=vw[I].reshape(D.shape); hw=cv2.GaussianBlur(hw,(0,0),4); N=sum(a_*(lambda z:(z-z.mean())/z.std())(cv2.GaussianBlur(np.float32(rs.rand(*D.shape)),(0,0),s_)) for a_,s_ in ((.09,30),(.03,13))); hw=hw*(1+N); FD=cv2.GaussianBlur(fd[I].reshape(D.shape),(0,0),5); e=D/hw; al=np.clip((hw-D)/(2.2*K)+.5,0,1)*FD
    t=np.tile(tex,(H*K//tex.shape[0]+1,W*K//tex.shape[1]+1,1))[:H*K,:W*K]; l=t.mean(2,keepdims=True); c=l+(t-l)*.55; c=c*tint*gain; c=np.where(c>.42,.42+.42*(1-np.exp(-(np.maximum(c,.42)-.42)/.42)),c); deep=np.clip(1-e,0,1)[...,None]; c=c*(.62+.52*np.clip(deep/.35,0,1))
    k=np.zeros((H*K,W*K),'u1'); wob=gf(rs.normal(size=n),60); wob=wob/np.abs(wob).max()*wid*K*.36; t_=np.gradient(p,axis=0); t_/=np.hypot(*t_.T)[:,None]; q=p+np.c_[-t_[:,1],t_[:,0]]*wob[:,None]; cv2.polylines(k,[np.int32(q[20:-20]*16)],False,255,int(line*K),cv2.LINE_AA,4); k=(k/255.*la)[...,None]; c=c*(1-k)+np.array([1,.96,.86])*k
    o=np.dstack([np.clip(c,0,1)*al[...,None],al]); o=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA); a=o[...,3:]; o[...,:3]=np.where(a>0,o[...,:3]/np.maximum(a,1e-4),0); cv2.imwrite(f'{name}.png',np.uint8(np.clip(o,0,1)[...,[2,1,0,3]]*255))
def cover(a,W,H): k=max(W/a.shape[1],H/a.shape[0]); a=cv2.resize(a,(int(a.shape[1]*k)+1,int(a.shape[0]*k)+1),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC)[:H,:W]; m=cv2.GaussianBlur(a,(0,0),150); return a/(m+.03)*m.mean((0,1))
S=cv2.imread('water.png')[...,::-1]/255.
if __name__=='__main__':
    T=np.array([.66,1.0,1.06]); river('sky',-18,620,700,56,cover(S,1240,1400),T,1.05,2.8,.8)
