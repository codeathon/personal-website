import json,glob,numpy as np,cv2
S=json.load(open(glob.glob('/tmp/claude-tool-results/*/toolu_01SfWzapDWDQo8aHHShBYFdB-*.txt')[0])); L=np.array(S['location']); D=np.array(S['distance'])/1609.34; T=np.array(S['time'])/60+6*60+34.65; A=np.array(S['altitude'])
k=1304/1400; KX=111320*np.cos(np.radians(37.705)); KY=111000; O=(-119.13,37.705)
def sheet(f,w,h,box):
    a=cv2.imread(f,0); x=(1400-w)/2*k; y=(992-h)/2*k; a=a[round(y)+2:round(y+h*k)-2,round(x)+2:round(x+w*k)-2]; W,S_,E,N=box; c=(S_+N)/2; hh=(E-W)*h/w/2; return 255-a,(W,c-hh,E,c+hh)
M1,B1=sheet('nhd1.jpg',1140,958,(-119.2,37.69,-119.15,37.732)); M2,B2=sheet('nhd2.jpg',1350,720,(-119.21,37.665,-119.06,37.745))
def xy(la,lo): return (lo-O[0])*KX,(O[1]-la)*KY
def at(M,B,x,y): lo=x/KX+O[0]; la=O[1]-y/KY; W,S_,E,N=B; u=(lo-W)/(E-W)*M.shape[1]-.5; v=(N-la)/(N-S_)*M.shape[0]-.5; return cv2.remap(M.astype('f4'),u.astype('f4'),v.astype('f4'),cv2.INTER_CUBIC,borderValue=-1)
rx,ry=xy(L[:,0],L[:,1])
