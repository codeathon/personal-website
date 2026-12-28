import subprocess,numpy as np,cv2,sys
g=np.load('g.npz'); main,bed,i0,i1=g['main'],g['bedz'],int(g['i0']),int(g['i1']); GH,GW=g['G'].shape; P=float(g['p'])
def render(name,W,H,mode,ve,eye,tg,fov,az,el,aa,ortho=0,up=(0,-1)):
    o=subprocess.run(['./r',name+'.f',W,H,mode,ve,*eye,*tg,fov,az,el,aa,ortho,GH,GW,P,*up] and [str(v) for v in ['./r',name+'.f',W,H,mode,ve,*eye,*tg,fov,az,el,aa,ortho,GH,GW,P,*up]],capture_output=True,text=True); b=np.array(o.stdout.split(),float).reshape(3,3); a=np.fromfile(name+'.f','f4').reshape(H,W,4); return a,b
def project(pts,W,H,eye,b,fov,ortho): # pts x,y,z world
    d=pts-np.array(eye); x,y,z=(d@b.T).T
    if ortho: return np.c_[(x/ortho*H/W+1)/2*W,(1-y/ortho)/2*H],z
    k=np.tan(np.radians(fov/2)); return np.c_[(x/z/k*H/W+1)/2*W,(1-y/z/k)/2*H],z
def tm(a,ex=1.15): x=np.clip(a[...,:3]*ex,0,None); x=x*(2.51*x+.03)/(x*(2.43*x+.59)+.14); return np.clip(x,0,1)**(1/2.2)
