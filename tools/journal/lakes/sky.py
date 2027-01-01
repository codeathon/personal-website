from geo import *
from scipy import ndimage as nd
from scipy.ndimage import gaussian_filter1d as gf
from PIL import Image
def make(name,box,P,gain,line,la,near=230,fadeout=None):
    x0,y0,x1,y1=box; gx,gy=np.meshgrid(np.arange(x0,x1,P),np.arange(y0,y1,P)); w=at(M1,B1,gx,gy); w2=at(M2,B2,gx,gy); w=np.where(w<0,w2,w); H,W=w.shape
    q=np.c_[(gf(rx,4)-x0)/P,(gf(ry,4)-y0)/P]; r=np.ones((H,W),'u1'); cv2.polylines(r,[np.int32(q)],False,0,1); dr=cv2.distanceTransform(r,cv2.DIST_L2,5)*P
    lab,n=nd.label(w>127); mn=nd.minimum(dr,lab,range(n+1)); lon=nd.mean(gx,lab,range(n+1)); lat=nd.mean(gy,lab,range(n+1)); mx,my=xy(37.6895,-119.1448)
    keep=np.array([i>0 and mn[i]<near and lon[i]<3000 and np.hypot(lon[i]-mx,lat[i]-my)>260 for i in range(n+1)]); m=keep[lab]; al=np.clip(cv2.GaussianBlur(np.where(m|(nd.binary_dilation(m,iterations=3)),w,0).astype('f4')/255,(0,0),.8),0,1)
    t=cv2.imread('water.png')[...,::-1]/255.; t=cv2.resize(t,(W,H),interpolation=cv2.INTER_AREA); bl=cv2.GaussianBlur(t,(0,0),60); t=t/(bl+.02)*bl.mean((0,1)); d=cv2.distanceTransform(np.uint8(al>.5),cv2.DIST_L2,5)*P; sh=np.exp(-d/55.)[...,None]
    c=t*np.array([.9,1.,1.06])*gain*(1-sh)+np.array([.20,.47,.55])*sh*.9; c=np.clip(c,0,1)
    A=np.dstack([c,al*.97]); k=np.zeros((H*2,W*2),'u1'); cv2.polylines(k,[np.int32(q*2*16)],False,255,line,cv2.LINE_AA,4); k=cv2.resize(k,(W,H),interpolation=cv2.INTER_AREA)/255.*la
    if fadeout is not None: k*=np.clip((fadeout-gx)/900.,0,1)
    a=A[...,3]; o=k+a*(1-k); rgb=(np.array([1,.93,.76])*k[...,None]+A[...,:3]*(a*(1-k))[...,None])/np.maximum(o,1e-4)[...,None]; im=Image.fromarray(np.uint8(np.clip(np.dstack([rgb,o]),0,1)*255)); bb=im.getchannel('A').point(lambda v:255*(v>10)).getbbox(); im=im.crop(bb); o=im.width; im.thumbnail((820,620),Image.LANCZOS); im.save(name); print(im.size); return (q-[bb[0],bb[1]])*im.width/o
if __name__=='__main__':
    X=xy(37.717,-119.20)[0]; make('sky.png',(X,ry.min()-300,1150,xy(37.69,0)[1]+150),4,1.02,8,.72,fadeout=1100); a=Image.open('sky.png'); b=Image.new('RGBA',(a.width,a.height+110)); b.paste(a,(0,35)); b.save('sky.webp',quality=90,method=6)
