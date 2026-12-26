# The swarmandal's measurements, taken from a concert photograph and a close one. x to the right, y up, about 900 units (22 inches) tall.
import math
X1,Y1=504,908
CORNERS=[((0,0),16),((0,886),30),((112,884),160),((222,902),44),((500,490),60),((500,0),16)]
HOLE,HR=(213,352),59; RINGS=((67,72.5),(79,84.5))
BAR=[(18,805),(160,818),(428,430)]; BARW=34           # the bent black bar the strings cross
NOTES='F G C D E F F# G'.split()+('A A# B C C# D D# E F F# G G#'.split()*3)[:28]
def outline(n=14):                                      # the outline, with rounded corners
    o=[]; N=len(CORNERS)
    for i,(p,r) in enumerate(CORNERS):
        a,b=CORNERS[i-1][0],CORNERS[(i+1)%N][0]; u=[a[k]-p[k] for k in(0,1)]; v=[b[k]-p[k] for k in(0,1)]; U,V=math.hypot(*u),math.hypot(*v); u=[k/U for k in u]; v=[k/V for k in v]
        d=min(r/math.tan(math.acos(max(-1,min(1,u[0]*v[0]+u[1]*v[1])))/2),U*.48,V*.48)
        A=[p[k]+u[k]*d for k in(0,1)]; B=[p[k]+v[k]*d for k in(0,1)]
        o+=[tuple((1-t)**2*A[k]+2*(1-t)*t*p[k]+t*t*B[k] for k in(0,1)) for t in [j/n for j in range(n+1)]]
    return o
def cross(x):                                           # where a string at x crosses the bar, and the way out towards the pins
    a,b=(BAR[0],BAR[1]) if x<BAR[1][0] else (BAR[1],BAR[2]); t=(x-a[0])/(b[0]-a[0]); L=math.hypot(b[0]-a[0],b[1]-a[1]); n=(-(b[1]-a[1])/L,(b[0]-a[0])/L)
    return (x,a[1]+t*(b[1]-a[1])),(n if n[1]>0 else (-n[0],-n[1]))
STR=[]; LABELS=[]                                       # each string: x, crossing, pin, wound?
for i in range(36):
    x=36+i*(410-36)/35; p,n=cross(x); row=(31,55)[i%2]
    if x<BAR[1][0]: q=(p[0]+n[0]*row+3,p[1]+n[1]*row-4)
    else: q=(p[0]+n[0]*row+0,p[1]+n[1]*row+8)
    STR.append((x,p,q,i<14)); LABELS.append(((q[0]+(0 if x<BAR[1][0] else 2),q[1]-10.5),(0,0),NOTES[i]))
