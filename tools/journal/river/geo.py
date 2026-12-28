import numpy as np,cv2
from scipy.ndimage import gaussian_filter,gaussian_filter1d as gf,zoom
from scipy.spatial import cKDTree
from skimage.graph import route_through_array
z=np.load('z.npz'); H=z['H']; P=3.0; px,py=z['px'],z['py']
def way(a,b,k=6.): 
    q,_=route_through_array(np.exp(np.minimum((H-1335)/k,60))+.6,a,b,fully_connected=True,geometric=True); return np.array(q,float)
# local floor: cost relative to a gently rising river bed
rows=np.arange(H.shape[0])[:,None]; bed=np.interp(rows,[0,230,1040,1294],[1440,1428,1352,1338]); cost=np.exp(np.clip((H-bed)/12.,-2,14))+.05
def way(a,b): q,_=route_through_array(cost,a,b,fully_connected=True,geometric=True); return np.array(q,float)
low=int(np.argmin(H[1290,250:400]))+250; fork=(232,338); a=way((1290,low),fork); b=way(fork,(0,185+int(np.argmin(H[0,180:200]))-5))
main=np.r_[a,b[1:]]; main=np.c_[gf(main[:,0],8),gf(main[:,1],8)]*P      # y,x metres
d=np.r_[0,np.cumsum(np.hypot(*np.diff(main,axis=0).T))]; u=np.arange(0,d[-1],2.); main=np.c_[np.interp(u,d,main[:,0]),np.interp(u,d,main[:,1])]
T=cKDTree(main); i0=T.query([py[0],px[0]])[1]; i1=T.query([fork[0]*P,fork[1]*P])[1]; print('river m',len(main)*2,'walk m',(i1-i0)*2, 'miles there and back',(i1-i0)*4/1609)
dist,_=T.query(np.c_[py,px]); print('gps from river m',np.percentile(dist,(50,90)))
K=2; G=zoom(gaussian_filter(H,.6),K,order=3); p=P/K; yy,xx=np.mgrid[0:G.shape[0],0:G.shape[1]]*p; D,I=T.query(np.c_[yy.ravel(),xx.ravel()],workers=2); D=D.reshape(G.shape); I=I.reshape(G.shape)
bedz=np.array([G[int(np.clip(y/p,0,G.shape[0]-1)),int(np.clip(x/p,0,G.shape[1]-1))] for y,x in main]); bedz=np.minimum.accumulate(gf(bedz,30)[::-1])[::-1]; bedz=gf(bedz,20)
rs=np.random.RandomState(3); wid=10.5+gf(rs.normal(size=len(main)),14)*9; wid=np.clip(wid,7,15); W=wid[I]
B=bedz[I]; e=D-W; t=np.clip(e/14,0,1); G=np.where(e<0,B,np.maximum(B+.8*np.clip(e/3,0,1),B*(1-t)+np.maximum(G,B)*t))
np.savez('g.npz',G=G.astype('f4'),e=e.astype('f4'),s=(I*2.).astype('f4'),B=B.astype('f4'),main=main,bedz=bedz,i0=i0,i1=i1,p=p); G.astype('f4').tofile('G.bin'); e.astype('f4').tofile('e.bin'); (I*2.).astype('f4').tofile('s.bin'); B.astype('f4').tofile('B.bin'); print(G.shape,p)
v=cv2.cvtColor(np.uint8(np.clip((H-1330)/600,0,1)*255),cv2.COLOR_GRAY2BGR); cv2.polylines(v,[np.int32(main[:,::-1]/P)],False,(255,200,0),1,cv2.LINE_AA); cv2.polylines(v,[np.int32(main[i0:i1,::-1]/P)],False,(0,140,255),2,cv2.LINE_AA); cv2.imwrite('o.png',v)
