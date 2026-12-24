# The baithak's two rugs, Mughal-style carpets drawn one pixel to a knot, with the far end up. Metres, origin in the middle.
# Run:  python rug.py  and  python rug.py stage     (needs cairocffi, numpy and opencv; writes to TEX, default /tmp/baithak-textures)
import cairocffi as cairo, numpy as np, cv2, math
import sys, os
TEX=os.environ.get('TEX','/tmp/baithak-textures'); os.makedirs(TEX,exist_ok=True)
STAGE=len(sys.argv)>1 and sys.argv[1]=='stage'      # python rug.py stage: the smaller one for the stage, 3.0 x 1.38 m, the same flowers on ivory
W,L,K,NX,NY,NAME=(5.4,2.484,.00396,6,2,'rug-stage.png') if STAGE else (4.6,4.4,.0022,6,4,'rug.png'); w,h=round(W/K),round(L/K)
C=dict(madder='#7A1A1B',deep='#5A1016',indigo='#18213F',night='#0F152B',ivory='#E2D1AC',gold='#C08C42',olive='#5E6339',rose='#B9584C',sky='#7590A0',dark='#1B0F10',camel='#A87A4A',border='#18213F')
if STAGE: C.update(madder='#EFE8D8',border='#E8DDC6',ivory='#8A2A28',deep='#7A2422',rose='#C4695A',camel='#B99463',olive='#77794A',dark='#45302A',indigo='#2A3A63')      # an ivory ground, with madder and blue flowers
s=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h); c=cairo.Context(s); c.set_antialias(cairo.ANTIALIAS_NONE); c.translate(w/2,h/2); c.scale(1/K,-1/K); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
def col(n): q=C[n]; c.set_source_rgb(*[int(q[i:i+2],16)/255 for i in(1,3,5)])
def paint(fill,line='dark',lw=.0045):
    if line: col(line); c.set_line_width(lw*2); c.stroke_preserve()
    col(fill); c.fill()
def petal(a,l,b,r0=0,tip=.12):      # one petal, l long and b wide, pointing along a
    c.save(); c.rotate(a-math.pi/2); c.move_to(0,r0); c.curve_to(-b*.75,r0+l*.25,-b*.62,l*.78,-b*.0,l*(1+tip)); c.curve_to(b*.62,l*.78,b*.75,r0+l*.25,0,r0); c.close_path(); c.restore()
def rosette(x,y,r,cols=('ivory','rose','gold'),n=8,rot=0):
    c.save(); c.translate(x,y); c.rotate(rot)
    for i in range(n): petal(2*math.pi*i/n,r,r*.52,0,.02); paint(cols[0])
    for i in range(n): petal(2*math.pi*(i+.5)/n,r*.58,r*.3,0,.02); paint(cols[1],None)
    c.arc(0,0,r*.24,0,7); paint(cols[2]); c.restore()
def lotus(x,y,r,a=math.pi/2,cols=('ivory','rose','indigo','gold')):   # a palmette: a lotus seen from the side, opening along a
    c.save(); c.translate(x,y); c.rotate(a-math.pi/2)
    for k,(rad,wd,cc,sp,n) in enumerate(((1.0,.40,cols[0],1.95,7),(.74,.34,cols[1],1.55,5),(.50,.28,cols[2],1.1,3))):
        for i in sorted(range(n),key=lambda i:-abs(i-(n-1)/2)): t=(i/(n-1)-.5)*2*sp; petal(math.pi/2+t,r*rad*(1-.10*abs(t)),r*wd); paint(cc,'dark',.0035 if k else .0045)
    petal(math.pi/2,r*.28,r*.16); paint(cols[3],None); 
    for d in(-1,1): petal(math.pi/2+d*2.45,r*.55,r*.26); paint('olive')
    c.arc(0,-r*.05,r*.15,0,7); paint(cols[3]); c.restore()
def saz(x,y,l,a,bend=.35,cols=('olive','gold')):       # a long curved leaf with a serrated edge and a midrib
    c.save(); c.translate(x,y); c.rotate(a-math.pi/2); sp=lambda t:(bend*l*t*t,l*t*(1-.12*t)); n=9; A=[];B=[]
    for i in range(n*2+1):
        t=i/(n*2); X,Y=sp(t); wd=l*.17*math.sin(math.pi*min(1,t*.96+.03))**.8*(1.0 if i%2 else .74); A.append((X-wd,Y)); B.append((X+wd,Y))
    c.move_to(*A[0]); [c.line_to(*p) for p in A[1:]+B[::-1]]; c.close_path(); paint(cols[0]); c.move_to(*sp(.05)); [c.line_to(*sp(i/12)) for i in range(1,12)]; col(cols[1]); c.set_line_width(.007); c.stroke(); c.restore()
def bud(x,y,l,a,cc='rose'): 
    c.save(); c.translate(x,y); petal(a,l,l*.55); paint(cc); petal(a-.5,l*.55,l*.3); paint('olive',None); petal(a+.5,l*.55,l*.3); paint('olive',None); c.restore()
def vine(P,cc='gold',lw=.011):
    for q,k in(('dark',lw+.008),(cc,lw)): c.move_to(*P[0]); [c.line_to(*p) for p in P[1:]]; col(q); c.set_line_width(k); c.stroke()
def spiral(x,y,r,a0,turn,cc='gold'):
    P=[(x+r*(1-.78*t)*math.cos(a0+turn*t)-r*math.cos(a0),y+r*(1-.78*t)*math.sin(a0+turn*t)-r*math.sin(a0)) for t in np.linspace(0,1,40)]; vine(P,cc,.008); return P
B=.50; FX,FY=W/2-B,L/2-B
# ---- the field: an ogee trellis of vines, a lotus in every opening, blossoms where the vines meet
col('madder'); c.rectangle(-W/2,-L/2,W,L); c.fill(); c.save(); c.rectangle(-FX,-FY,2*FX,2*FY); c.clip()
PX,PY=FX*2/NX,FY*2/NY; amp=PX/2
for k in range(-4,5):
    for sg in(1,-1): vine([(k*PX+sg*amp*math.sin(2*math.pi*y/(2*PY))*.985,y) for y in np.linspace(-FY-.1,FY+.1,400)],'gold',.013)
def opening(x,y):
    for d in(-1,1):
        P=spiral(x,y-.17,.115,math.pi/2 if 0 else (0 if d<0 else math.pi),d*-3.9,'olive'); bud(*P[-1],.05,math.pi/2,'ivory'); rosette(*P[16],.026,('sky','ivory','rose'),6)
        saz(x+d*.055,y+.13,.17,math.pi/2-d*.55,d*.32,('indigo','sky')); saz(x+d*.05,y-.20,.13,-math.pi/2+d*.6,-d*-.3,('olive','gold'))
    lotus(x,y-.03,.150); bud(x,y+.17,.07,math.pi/2,'ivory')
for k in range(-4,5):
    for j in range(-5,6):
        y=(j+.5)*PY; opening(k*PX,y); 
for k in range(-4,5):
    for j in range(-4,5):
        x,y=k*PX,j*PY; rosette(x,y,.075,('ivory','indigo','gold') if (k+j)%2 else ('rose','ivory','gold'),10)
        for d in(-1,1):
            for e in(-1,1): bud(x+d*.075,y+e*.105,.05,math.atan2(e,d*.4),'sky')
        for e in(-1,1): X=x+PX/2; rosette(X,y+PY/2,.052,('gold','ivory','deep'),8); saz(X,y+PY/2+e*.05,.10,e*math.pi/2+.35,.3,('olive','gold')); saz(X,y+PY/2+e*.05,.10,e*math.pi/2-.35,-.3,('olive','gold'))
def second(x,y):
    for d in(-1,1):
        P=spiral(x,y+.02,.085,math.pi if d>0 else 0,d*-3.6,'gold'); bud(*P[-1],.042,math.pi/2,'sky'); Q=spiral(x,y-.03,.075,math.pi if d>0 else 0,d*3.4,'gold'); bud(*Q[-1],.040,-math.pi/2,'ivory')
        saz(x+d*.03,y+.09,.13,math.pi/2-d*.5,d*.3,('olive','gold')); saz(x+d*.03,y-.09,.13,-math.pi/2+d*.5,-d*-.3,('olive','gold')); rosette(x+d*.105,y,.024,('ivory','rose','gold'),6)
    rosette(x,y,.078,('gold','ivory','indigo'),12); rosette(x,y,.040,('rose','ivory','madder'),8); bud(x,y+.15,.055,math.pi/2,'rose'); bud(x,y-.15,.055,-math.pi/2,'rose')
for k in range(-4,5):
    for j in range(-4,5): second((k+.5)*PX,j*PY)
c.restore()
# ---- the border, from the inside out: guard, main border, guard, plain edge
def band(o,wd,cc): col(cc); c.set_line_width(wd); m=o+wd/2; c.set_line_join(cairo.LINE_JOIN_MITER); c.rectangle(-W/2+m,-L/2+m,W-2*m,L-2*m); c.stroke(); c.set_line_join(cairo.LINE_JOIN_ROUND)
band(0,.030,'deep'); band(.030,.008,'ivory'); band(.038,.066,'camel'); band(.104,.007,'dark'); band(.111,.300,'border'); band(.411,.007,'dark'); band(.418,.060,'ivory'); band(.478,.008,'dark'); band(.486,.014,'gold')
def side(f,ln,off,rep,draw,ends=0):      # runs a pattern along all four sides, a whole number of times
    for a,l,dd in((0,W,L),(math.pi/2,L,W),(math.pi,W,L),(-math.pi/2,L,W)):
        c.save(); c.rotate(a); c.translate(0,dd/2-off); run=l-2*off; n=max(1,round((run-ends)/rep)); st=(run-ends)/n
        for i in range(n): c.save(); c.translate(-(run-ends)/2+st*(i+.5),0); draw(i,st); c.restore()
        c.restore()
corners=[(sx*(W/2-o),sy*(L/2-o),o) for o in(.071,.448) for sx in(-1,1) for sy in(-1,1)]
def g1(i,st): rosette(0,0,.021,('madder','ivory','indigo') if i%2 else ('indigo','ivory','madder'),6); bud(st*.36,0,.022,0,'olive'); bud(-st*.36,0,.022,math.pi,'olive')
def g2(i,st): vine([(x,.011*math.sin(2*math.pi*x/st)) for x in np.linspace(-st/2,st/2,24)],'olive',.004); rosette(st*.25,-.006,.017,('madder','gold','ivory'),6); rosette(-st*.25,.006,.017,('indigo','sky','ivory'),6)
side(None,0,.071,.105,g1,.10); side(None,0,.448,.13,g2,.09)
def main(i,st):
    vine([(x,.075*math.sin(2*math.pi*x/st)) for x in np.linspace(-st/2,st/2,60)],'gold',.010)
    for d,cc in((1,('ivory','rose','madder','gold')),(-1,('rose','ivory','madder','gold'))):
        x,y=d*st*.25,-d*.022; saz(x+.06,y-d*.02,.17,(0 if 1 else 0)+d*.35,d*-.35,('olive','gold')); saz(x-.06,y-d*.02,.17,math.pi-d*.35,d*.35,('sky','ivory')); lotus(x,y-d*.03,.108,d*math.pi/2,cc); rosette(x,d*-.112 if 0 else y-d*.092,.026,('gold','ivory','rose'),6)
    rosette(0,0,.040,('sky','ivory','rose'),8); rosette(-st/2,0,.040,('sky','ivory','rose'),8)
side(None,0,.261,.62,main,.30)
for sx in(-1,1):
    for sy in(-1,1):
        x,y=sx*(W/2-.261),sy*(L/2-.261); 
        for t in(0,math.pi/2,math.pi,-math.pi/2): saz(x,y,.16,t+math.pi/4,.25,('olive','gold'))
        rosette(x,y,.105,('ivory','madder','gold'),10)
        for o in(.071,.448): rosette(sx*(W/2-o),sy*(L/2-o),.026,('ivory','madder','gold'),8)
s.flush(); a=np.frombuffer(bytes(s.get_data()),np.uint8).reshape(h,w,4)[...,:3].astype(np.float32)
# ---- wool: every knot takes the dye a little differently, whole rows drift in shade (abrash), and the foot traffic has faded it
rng=np.random.default_rng(7); drift=cv2.GaussianBlur(rng.normal(size=(h,1)).astype(np.float32),(1,81),1,sigmaY=22); drift/=drift.std(); fade=cv2.resize(rng.random((9,9)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
a*=(1+(.03 if STAGE else .055)*rng.normal(size=(h,w))+(.018 if STAGE else .045)*drift)[...,None]; g=a.mean(2,keepdims=True); f=((.03+.05*fade) if STAGE else (.10+.14*fade))[...,None]; a=a*(1-f)+(g*.5+np.array([92,112,140])*.5)*f
big=cv2.resize(a,(w*2,h*2),interpolation=cv2.INTER_NEAREST); 
# the little V of each knot
yy,xx=np.mgrid[0:2,0:2]; big*=np.tile(np.array([[1.05,.95],[.97,.90]],np.float32),(h,w))[...,None]
cv2.imwrite(TEX+'/'+NAME,big.clip(0,255).astype(np.uint8))
