# The tanpura's front, traced from the photo: colour.png and height.png. Units are photo pixels (1.31 mm), x from the middle, y from the bottom.
# Run:  python tanpura_inlay.py     (needs cairocffi, numpy and opencv; writes to TEX, default /tmp/baithak-textures)
import cairocffi as cairo, numpy as np, cv2, math, os
TEX=os.environ.get('TEX','/tmp/baithak-textures'); os.makedirs(TEX,exist_ok=True)
S=8; X0,X1,Y0,Y1=-150,150,-10,1100; W,H=(X1-X0)*S,(Y1-Y0)*S
OUT=[(0,6),(20,6.3),(38,8),(62,12),(89,20),(108,30),(121,41),(134,60),(139,80),(140.5,100),(138,120),(132,140),(121,160),(110,171),(97,181),(82,191),(70,200),(58,210),(48,220),(41.5,230),(37,240),(34,250),(32.5,262),(32,275),(32,300),(31.5,600),(31,900),(31,1078)]
def layer():
    s=cairo.ImageSurface(cairo.FORMAT_A8,W,H); c=cairo.Context(s); c.translate(-X0*S,Y1*S); c.scale(S,-S); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); return s,c
def arr(s): s.flush(); return np.frombuffer(bytes(s.get_data()),np.uint8).reshape(H,s.get_stride())[:,:W].copy()
def curve(c,p,close=False):
    p=[np.array(q,float) for q in p]; n=len(p); g=(lambda i:p[i%n]) if close else (lambda i:p[min(max(i,0),n-1)]); c.move_to(*p[0])
    for i in range(n if close else n-1): a,b,d,e=g(i-1),g(i),g(i+1),g(i+2); c.curve_to(*(b+(d-a)/6),*(d-(e-b)/6),*d)
    if close: c.close_path()
both=lambda c,f:[(c.save(),c.scale(k,1),f(c),c.restore()) for k in(1,-1)]
wire,cw=layer(); pearl,cp=layer(); blue,cb=layer(); bone,cn=layer(); dark,cd=layer()
def leaf(c,x,y,a,s=4.6):          # a small heart-shaped leaf, its tip pointing along a (degrees)
    c.save(); c.translate(x,y); c.rotate(math.radians(a-90)); c.scale(s,s); c.move_to(0,1.05); c.curve_to(.35,.55,1.0,.35,.92,-.25); c.curve_to(.85,-.8,.2,-.85,0,-.38); c.curve_to(-.2,-.85,-.85,-.8,-.92,-.25); c.curve_to(-1.0,.35,-.35,.55,0,1.05); c.fill(); c.restore()
def rose(x,y,r=4.3):
    for c,q in((cp,r),(cd,r*.4),(cp,r*.3)): c.arc(x,y,q,0,7); c.fill()
VINE=[[(1,127),(6,138),(13,147),(24,152),(33,149),(37,141),(35,133),(28,129),(21,131),(17.5,137),(18,141),(21,141)],[(36.5,143),(38.5,130),(45,118),(56,113),(66,113),(73,120),(74,129),(69,137),(61,138),(56,133),(56.5,126),(61,125)],[(69,114),(74,118),(80,123),(89,126),(99,127),(107,124),(111,115),(109,105),(102,100),(95,102),(93,108),(94.5,112),(98,112)],[(109,106),(104,99),(100,95)],[(13,147),(22,156),(33,161),(39,167),(40,176),(35,185),(27,188),(19,185),(16,178),(19,173),(23,173),(26,176)],[(36,184),(35,190),(33,195)],
 [(1.5,293),(4,284),(9,276),(17,274),(24,279),(25,287),(20,292),(13,290),(11,284),(15,283)],[(1,277),(10,270),(20,265),(25.5,257),(24,247),(17,243),(10,246),(9,253),(14,256)],[(21,272),(25,269)],[(23,246),(21,240)]]
def vines(c):
    for p in VINE: curve(c,p); c.set_line_width(1.35); c.stroke()
both(cw,vines); cw.set_line_width(1.35); cw.move_to(0,128); cw.line_to(0,191); cw.stroke(); cw.move_to(0,296); cw.line_to(0,230); cw.stroke()
LEAF=[(8.5,138,120),(19,157,110),(40.5,140,20),(44,114,235),(72,113,300),(44,168,25),(41,158,320),(83,130.5,100),(94.5,122,275),(106,131.5,75),(114.5,108,340),(99,92.5,250),(33,197.5,95),(5.4,175,0),(5.4,158,0),(24.5,293.5,60),(25.5,270.5,20),(20.5,237,265),(5.2,264,0),(5.2,238,0)]
def leaves(c):
    for x,y,a in LEAF: leaf(c,x,y,a)
both(cp,leaves)
for k in(1,-1):
    for x,y in((21,140),(61.5,125),(98,112),(26,176.5),(15.5,283),(14.5,255.5)): rose(k*x,y)
rose(0,192,4.6)
for a in(0,90,180,270): leaf(cp,4.6*math.cos(math.radians(a)),224+4.6*math.sin(math.radians(a)),a,4)
leaf(cp,0,269,90,4)
# the pot the vines grow from
curve(cp,[(-7,127.5),(7,127.5),(5.5,124.5),(8,120),(6.5,115),(0,113.2),(-6.5,115),(-8,120),(-5.5,124.5)],True); cp.fill(); cb.arc(0,119.5,4.2,0,7); cb.fill()
for a in range(6): cp.arc(2.3*math.cos(a*math.pi/3),119.5+2.3*math.sin(a*math.pi/3),1.0,0,7); cp.fill()
BIRD=[(56.5,160),(56.3,164.5),(58.5,168.3),(62.5,169.3),(65.6,167.6),(71,165.4),(65.6,164.2),(65,161.6),(70,160.6),(77,162),(85,162.3),(91.5,158.5),(96.5,150),(100,140),(100.5,131.5),(95,136),(89.5,143.5),(84,151),(77,151.8),(71,149),(65,146.8),(60.5,149.5),(57.5,154)]
both(cp,lambda c:(curve(c,BIRD,True),c.fill()))
def bird(c):
    c.set_line_width(.7)
    for p in([(64,157),(71,158.5),(80,157)],[(66,153.5),(74,155.5),(83,154)],[(87,158),(92,150),(96,140)],[(90.5,157.5),(95.5,149),(98.5,138)],[(85,154.5),(89,148.5),(93,141)]): curve(c,p); c.stroke()
    c.arc(62.3,166.4,.95,0,7); c.fill()
def crest(c):
    c.set_line_width(.8)
    for p in([(60,168.6),(58,173.5)],[(61.5,169),(61.5,174.8)],[(63,169),(65,174)],[(70,149.5),(68.5,141.5)],[(74.5,151),(74,142.5)],[(68.5,141.5),(72,140.5)],[(74,142.5),(77.5,141.5)]): curve(c,p); c.stroke()
    for x,y in((58,173.5),(61.5,174.8),(65,174)): c.arc(x,y,1.0,0,7); c.fill()
both(cp,crest)
both(cd,bird)
# the rope of bone round the edge, and the bands across the neck
import itertools
L=[(x,y) for x,y in OUT if y<=300]; curve(cp,[(-x,y) for x,y in L[::-1]]+L[1:]); cp.set_line_width(11.5); cp.stroke()
curve(cd,[(-x,y) for x,y in L[::-1]]+L[1:]); cd.set_line_width(11.5); cd.set_dash([.5,2.9]); cd.set_line_cap(cairo.LINE_CAP_BUTT); cd.stroke(); cd.set_dash([])
def rect(c,x,y,w,h): c.rectangle(x,y,w,h); c.fill()
def tri(c,*p): c.move_to(*p[0]); [c.line_to(*q) for q in p[1:]]; c.close_path(); c.fill()
rect(cp,-32,298,64,11.5); rect(cp,-32,880,64,17); rect(cp,-32,920,64,11)
def neck(c): c.set_line_width(1.5); c.move_to(27.6,310); c.line_to(27.6,880); c.stroke()
both(cp,neck)
both(cp,lambda c:(tri(c,(28.3,309),(28.3,323),(16,309)),tri(c,(28,881),(28,870),(16,881)),tri(c,(25,931),(25,942),(13,931)),tri(c,(25,1071),(25,1057),(12,1071))))
both(cb,lambda c:(tri(c,(26.6,311),(26.6,318.5),(20,311)),tri(c,(26.3,880),(26.3,874),(19.5,880)),tri(c,(23.4,931.5),(23.4,937.5),(17,931.5)),tri(c,(23.4,1070),(23.4,1062),(16.5,1070))))
both(cp,lambda c:rect(c,24.4,931,6.6,150)); rect(cp,-31,1070.5,62,10.5)
rect(cn,-32,898,64,21); 
for y in(900.5,916): cd.set_line_width(.5); cd.move_to(-32,y); cd.line_to(32,y); cd.stroke()
A={k:arr(v).astype(np.float32)/255 for k,v in dict(wire=wire,pearl=pearl,blue=blue,bone=bone,dark=dark).items()}
# mother of pearl: small tiles that differ, white to sea blue; the bands and the birds carry more blue
rng=np.random.default_rng(3); f=lambda n,k:cv2.resize(rng.random((H//n+2,W//n+2)).astype(np.float32),(W,H),interpolation=k)
tile=f(14,cv2.INTER_NEAREST)*.6+f(40,cv2.INTER_CUBIC)*.5; yy=np.arange(H)[:,None]; Y=Y1-yy/S; Xg=np.abs(X0+np.arange(W)[None]/S); band=((Y>296)&(Y<311)|(Y>868))*1.; brd=((Y>135)&(Y<173)&(Xg>54)&(Xg<100))*1.
k=np.clip((tile-.45)*(.35+.9*band+1.1*brd),0,1)[...,None]; P=np.array([232,234,226],np.float32)*(1-k)+np.array([96,142,164],np.float32)*k
base=np.full((H,W,3),(9,6,6),np.float32); mix=lambda b,c,a:b*(1-a[...,None])+c*a[...,None]
base=mix(base,np.array([205,190,176],np.float32),A['wire']); base=mix(base,P,A['pearl']); base=mix(base,np.array([52,84,112],np.float32),A['blue']*.85); base=mix(base,np.array([226,216,188],np.float32),A['bone']); inl=np.clip(A['wire']+A['pearl']+A['bone'],0,1); base=mix(base,np.array([30,32,36],np.float32),A['dark']*.75*inl)
cv2.imwrite(TEX+'/colour.png',base[...,::-1].clip(0,255).astype(np.uint8)); cv2.imwrite(TEX+'/height.png',(cv2.GaussianBlur(inl,(0,0),2)*255).astype(np.uint8))
