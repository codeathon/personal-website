import cv2,json,numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
s=1304/1400; im=cv2.imread('z.jpg'); w,h=595,960; x=(1400-w)/2*s; y=(992-h)/2*s; g=im[round(y)+1:round(y+h*s)-1,round(x)+1:round(x+w*s)-1,0].astype(float)
W,S,E,N=-112.95744,37.28218,-112.93576,37.31000; c=(S+N)/2; hh=(E-W)*h/w/2; S,N=c-hh,c+hh
KX=111320*np.cos(np.radians(c)); KY=111000; mw,mh=(E-W)*KX,(N-S)*KY; print('metres',mw,mh,g.shape)
R=json.load(open('../../../journal/did-not-suck/ride.json')); px=(np.array(R['lon'])-W)/(E-W)*mw; py=(N-np.array(R['lat']))/(N-S)*mh
P=3.0; gx,gy=np.meshgrid(np.arange(0,mw,P),np.arange(0,mh,P)); H=1330+map_coordinates(gaussian_filter(g,.7),[gy/mh*g.shape[0]-.5,gx/mw*g.shape[1]-.5],order=3,mode='nearest')/255*1020
np.savez('z.npz',H=H,px=px,py=py,P=P,ft=R['ft'],mi=R['min'])
hg=map_coordinates(H,[py/P,px/P],order=1); print('ground minus gps m',np.percentile(hg-np.array(R['ft'])*.3048,(10,50,90)))
v=cv2.cvtColor(np.uint8(np.clip((H-1330)/600,0,1)*255),cv2.COLOR_GRAY2BGR); cv2.polylines(v,[np.int32(np.c_[px,py]/P)],False,(0,120,255),2,cv2.LINE_AA); cv2.imwrite('o.png',v); print(v.shape)
