# Paints the top of the swarmandal (wood, rings around the sound hole, note names beside the pins) for swarmandal.py. Run with system python: python3 swarmandal_top.py  -> $TEX/swar-top.png (4 px per unit)
import os, math, numpy as np, cv2, cairocffi as cairo
from swarmandal_plan import *
K=4; W,H=int(X1*K),int(Y1*K); rng=np.random.default_rng(7)
# spruce: fine straight grain up the length, wider and paler towards one side, with slow drifts of tone
xs=np.arange(W)/K; g=np.zeros(W,np.float32); x=0.
while x<X1:
    w=rng.uniform(1.3,3.1); d=rng.uniform(.25,1.); t=(xs-x)/w; g+=np.where((t>=0)&(t<1),d*np.clip(t,0,1)**3,0); x+=w
wav=np.cumsum(rng.normal(0,1,H//40+3)); wav=cv2.resize(cv2.GaussianBlur(wav.astype(np.float32)[:,None],(1,9),2),(1,H),interpolation=cv2.INTER_CUBIC)[:,0]; wav-=wav.mean(); wav*=5/max(1,abs(wav).max())
mx,my=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32)); grain=cv2.remap(np.repeat(g[None].astype(np.float32),2,0),mx+wav[:,None].astype(np.float32),np.zeros_like(mx),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def cloud(a,b): c=rng.normal(0,1,(b,a)).astype(np.float32); return cv2.resize(c,(W,H),interpolation=cv2.INTER_CUBIC)
fine=cloud(W//3,H//60)*.05+cloud(W//10,H//160)*.05; slow=cloud(5,7)*.045+cloud(14,9)*.02
v=1-.13*grain+fine+slow; base=np.array([216,160,94],np.float32); im=np.clip(base*v[...,None]**np.array([.8,1.1,1.6],np.float32),0,255).astype(np.uint8)
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(s); buf=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4); buf[...,:3]=im[...,::-1]; buf[...,3]=255; s.mark_dirty()
c.scale(K,-K); c.translate(0,-Y1)
c.set_source_rgb(.035,.03,.03)
for r0,r1 in RINGS: c.new_path(); c.set_line_width(r1-r0); c.arc(*HOLE,(r0+r1)/2,0,2*math.pi); c.stroke()
# the printed mark, only as an impression: a small dark figure on a stem inside a ring of tiny lettering
c.set_source_rgba(.10,.05,.02,.85); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); r2=np.random.default_rng(3)
for k in range(34):
    a=math.radians(-35+k*7.6)
    if 14<k<17: continue
    c.new_path(); c.set_line_width(.8); u,w=r2.uniform(-.8,.8),r2.uniform(3.2,4.6); x,y=94+27*math.cos(a),682+34*math.sin(a); c.move_to(x-u,y-w/2); c.line_to(x+u,y+w/2); c.stroke()
for k in range(26):
    x,y=94+r2.normal(0,6.5),684+r2.normal(0,9); c.new_path(); c.set_line_width(r2.uniform(.9,2.2)); c.move_to(x,y); c.curve_to(x+r2.uniform(-6,6),y+r2.uniform(-4,8),x+r2.uniform(-5,8),y+r2.uniform(2,10),x+r2.uniform(-3,7),y+r2.uniform(3,13)); c.stroke()
for w,p in ((1.6,((98,672),(97,660),(90,652),(93,640))),(1.5,((93,640),(98,632),(94,626),(96,620))),(1.2,((90,652),(84,646),(82,640),(80,634))),(1.2,((78,612),(86,614),(98,612),(108,615)))):
    c.new_path(); c.set_line_width(w); c.move_to(*p[0]); c.curve_to(*p[1],*p[2],*p[3]); c.stroke()
# a fine dark line just inside the edge
O=outline(); c.new_path(); c.save(); c.translate(250,450); c.scale(.978,.988); c.translate(-250,-450); c.move_to(*O[0]); [c.line_to(*q) for q in O[1:]]; c.close_path(); c.restore(); c.set_source_rgba(.12,.06,.02,.75); c.set_line_width(1.0); c.stroke(); c.set_source_rgba(.07,.035,.02,.8)
# note names, in little rings
c.select_font_face('DejaVu Sans',0,1)
for (px,py),(dx,dy),n in LABELS:
    c.new_path(); c.set_line_width(.7); c.save(); c.translate(px,py); c.scale(5.6,3.9); c.arc(0,0,1,0,2*math.pi); c.restore(); c.stroke(); c.new_path()
    c.save(); c.translate(px,py); c.scale(1,-1); c.set_font_size(5.4); e=c.text_extents(n); c.move_to(-e[2]/2-e[0],-e[3]/2-e[1]); c.show_text(n); c.new_path(); c.restore()
s.flush(); o=np.array(buf[...,:3]); T=os.environ.get('TEX','/tmp/baithak-textures'); os.makedirs(T,exist_ok=True); cv2.imwrite(os.path.join(T,'swar-top.png'),o); print(W,H)
