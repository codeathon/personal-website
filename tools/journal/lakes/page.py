# the map for the page: each lake as a path, the trail as a line, and where on the line he was at each time
from geo import *
from scipy import ndimage as nd
from scipy.ndimage import gaussian_filter1d as gf
P=5; x0,y0,x1,y1=xy(37.717,-119.20)[0],ry.min()-250,rx.max()+250,ry.max()+250; gx,gy=np.meshgrid(np.arange(x0,x1,P),np.arange(y0,y1,P)); w=at(M1,B1,gx,gy); w2=at(M2,B2,gx,gy); w=np.where(w<0,w2,w); H,W=w.shape; q=np.c_[(gf(rx,5)-x0)/P,(gf(ry,5)-y0)/P]; r=np.ones((H,W),'u1'); cv2.polylines(r,[np.int32(q)],False,0,1); dr=cv2.distanceTransform(r,cv2.DIST_L2,5)*P
m=np.uint8(w>127); lab,n=nd.label(m); k=1000/W; iq=q[(np.arange(0,len(q),3))]; out=[]; L=0; cum=np.r_[0,np.cumsum(np.hypot(*np.diff(iq,axis=0).T))]/np.hypot(*np.diff(iq,axis=0).T).sum()
for i in range(1,n+1):
    a=lab==i; s=a.sum()*P*P
    if s<1500 or dr[a].min()>230: continue
    c,_=cv2.findContours(cv2.resize(np.uint8(a),None,fx=3,fy=3,interpolation=cv2.INTER_NEAREST),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); d=''
    for z in c:
        if cv2.contourArea(z)<40: continue
        z=cv2.approxPolyDP(z,2.2,True)[:,0]/3*k; d+='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in z)+'Z'
    ys,xs=np.nonzero(a&(dr<=dr[a].min()+60)); j=min(int(np.argmin(np.hypot(iq[:,0]-u,iq[:,1]-v))) for u,v in list(zip(xs,ys))[::max(1,len(xs)//60)]); out.append((round(float(cum[j]),3),d)); print(i,int(s),out[-1][0],len(d))
line='M'+'L'.join(f'{x*k:.1f} {y*k:.1f}' for x,y in iq); tt=T[::3]; AT=[[int(t),round(float(np.interp(t,tt,cum)),3)] for t in range(int(tt[0]),int(tt[-1])+4,4)]
json.dump(dict(h=round(H*k),line=line,lakes=sorted(out),at=AT),open('map.json','w')); print(H*k,len(line),sum(len(d) for _,d in out))
