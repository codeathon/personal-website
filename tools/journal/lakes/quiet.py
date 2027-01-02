"""The Ritter Range by moonlight for the sky: `three` is the one in use, seen from the lakes end, down the valley to where he set off; the others are ways that were tried."""
from range import *; import cairocffi as cairo,json
nl,lab,st,_=cv2.connectedComponentsWithStats(np.uint8(wa>.5)); dr=np.ones(SH,'u1'); cv2.polylines(dr,[np.int32(np.c_[(rx-x0)/ST,(ry-y0)/ST])],False,0,1); dr=cv2.distanceTransform(dr,cv2.DIST_L2,5)*ST
big=np.zeros(nl,bool)
for i in range(1,nl):
    ar=st[i,4]*ST*ST/1e6; m=lab==i
    if ar>.15 and dr[m].min()<30: big[i]=True; print('lake',round(ar,2))
LK=G(big[lab].astype('f4'),.9); ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
lake=lambda k=.55: (C['lake'][0]*(1-k)+C['lake'][1]*k)*np.array([.85,.95,1.])
slate=lambda l: np.array([.10,.13,.22])*(1-l[...,None])+np.array([.80,.86,.97])*l[...,None]
sh=np.exp(-G(cv2.distanceTransform(np.uint8(LK>.5),cv2.DIST_L2,5)*ST,3)/55.)[...,None]; q_=cv2.imread('w/0303.png')[::8,::8,::-1].reshape(-1,3)/255.; q_=q_[(q_[:,1]>q_[:,0]+.13)&(q_[:,2]>q_[:,0]+.08)&(q_[:,1]>.35)&(q_[:,1]>=q_[:,2]-.04)]; turq=np.median(q_,0); print('shallows',(turq*255).astype(int)); WC=lake(.42)*(1-sh)+(turq*.8+lake(.9)*.2)*sh*.95
def water(col,al,a=1.): return col*(1-LK[...,None])+WC*LK[...,None],np.maximum(al*(1-LK),LK*a)
def one(d):      # the peaks in his colours, the land below them gone
    A=d['al']*ss(3120,3520,G(HT,5)); c=d['col']; m=c.mean(2,keepdims=True); return water((m+(c-m)*.8)*np.array([.78,.84,.95]),A*.9)
def two(d):      # moonlight: only the faces that catch the light
    l=np.clip(d['lam']**1.6*(.55+.45*d['occ'])*(.7+.6*d['det']),0,1); hi=ss(2600,3500,HT); return water(slate(l*(.45+.55*hi)),d['al']*np.clip(l*1.25-.16,0,1)*(.07+.80*hi**1.6))
wide=ss(2600,500,dr)
def three(d):      # moonlight on all of it: the range bright, the ground under the trail dim but there, and nothing between them missing
    l=np.clip(d['lam']**1.35*(.55+.45*d['occ'])*(.7+.6*d['det']),0,1); hi=ss(2550,3500,HT); c=slate(l*(.34+.66*hi)); f=tr*(1-hi); c=c*(1-.5*f[...,None])+np.array([.10,.17,.19])*(.6+1.5*l[...,None])*.5*f[...,None]
    ground=(.50+.45*l)*wide*.92; peaks=np.clip(l*1.25-.05,0,1)*(.25+.72*hi); return water(c,ss(.02,.75,d['al'])*np.maximum(ground,peaks))
def none(d): return water(d['col']*0+.1,d['al']*0)
def cont(d):
    step=70.; w=np.clip(gr,.12,9)*ST*.62; q=np.abs((HT+step/2)%step-step/2); ln=np.clip(1.25-q/w,0,1); hi=ss(2500,3700,HT)[...,None]; c=np.array([.22,.30,.50])*(1-hi)+np.array([.86,.91,1.])*hi; return water(c,d['al']*ln*(.30+.60*hi[...,0]))
def ridges(c,I,W0,s,pad,every=430,only=None):      # the land as profiles, one behind the other
    U=np.arange(0,2400)*I['PX']+I['U0']; bb=I['bb']; hor=np.full(len(U),1e9); vs=np.arange(-9000,9000,20.); rs_=[]
    for n,v in enumerate(vs):
        px=U*I['rt'][0]+v*I['fw'][0]; py=U*I['rt'][1]+v*I['fw'][1]; h=mc(G2,[(py-y0)/ST,(px-x0)/ST],order=1,cval=0); a=mc(I['al'],[(py-y0)/ST,(px-x0)/ST],order=1,cval=0); y=-(v*I['sp']+(h-I['h0'])*I['ex']*I['cp'])/I['PX']-I['oy']; ok=(a>.03)&(h>2000); vis=ok&(y<hor+.5)
        if n%int(every/20)==0: rs_.append((np.arange(len(U)),y.copy(),vis.copy(),a,h))
        hor=np.where(ok,np.minimum(hor,y),hor)
    for X_,y,vis,a,h in rs_:
        for i in range(0,len(U)-4,3):
            if vis[i] and vis[i+3]: k=ss(2500,3650,h[i]); c.move_to((X_[i]-bb[0])*s+pad,(y[i]-bb[1])*s+pad); c.line_to((X_[i+3]-bb[0])*s+pad,(y[i+3]-bb[1])*s+pad); c.set_source_rgba(.45+.45*k,.56+.36*k,.80+.18*k,a[i]*(.07+.60*k**1.3)); c.set_line_width(1.5+.9*k); c.stroke()
def skyline(c,I,s,pad):      # only the crest against the sky, one fine line, with a breath of shade under it
    U=np.arange(0,2400)*I['PX']+I['U0']; bb=I['bb']; top=np.full(len(U),1e9); hh=np.zeros(len(U)); aa=np.zeros(len(U))
    for v in np.arange(-9000,9000,20.):
        px=U*I['rt'][0]+v*I['fw'][0]; py=U*I['rt'][1]+v*I['fw'][1]; h=mc(G2,[(py-y0)/ST,(px-x0)/ST],order=1,cval=0); a=mc(I['al'],[(py-y0)/ST,(px-x0)/ST],order=1,cval=0); y=-(v*I['sp']+(h-I['h0'])*I['ex']*I['cp'])/I['PX']-I['oy']; ok=(a>.35)&(h>3050); b=ok&(y<top); top[b]=y[b]; hh[b]=h[b]; aa[b]=a[b]
    m0=int(np.argmin(top)); lim=top.min()+95/s; lo_=m0; hi_=m0
    while lo_>0 and top[lo_-1]<lim: lo_-=1
    while hi_<len(top)-1 and top[hi_+1]<lim: hi_+=1
    i=np.arange(lo_,hi_); t=np.interp(i,np.where(top<1e8)[0],top[top<1e8]); X_=(i-bb[0])*s+pad; Y_=(t-bb[1])*s+pad; e=ss(0,.22,np.minimum(np.linspace(0,1,len(i)),np.linspace(1,0,len(i))))
    for k in range(0,len(i)-3,3):
        g=cairo.LinearGradient(0,Y_[k],0,Y_[k]+120); g.add_color_stop_rgba(0,.50,.60,.84,.26*e[k]); g.add_color_stop_rgba(1,.50,.60,.84,0); c.set_source(g); c.rectangle(X_[k],Y_[k],X_[k+3]-X_[k]+.35,120); c.fill()
    for k in range(0,len(i)-3,3): c.move_to(X_[k],Y_[k]); c.line_to(X_[k+3],Y_[k+3]); c.set_source_rgba(.88,.93,1,.85*e[k]); c.set_line_width(2.4); c.stroke()
G2=G(HT,2.2)
def draw(name,style,rid=False,W0=900,pad=70,text=34,view=(240,34,1.35),trail=.62,marks=None):
    _,_,_,I0=render(*view,7); o,P,hid,I=render(*view,7,style=style); 
    # the same frame for every style
    bw=I0['bb'][2]-I0['bb'][0]; bh=I0['bb'][3]-I0['bb'][1]; z=np.zeros((bh,bw,4),'f4'); dx=I['bb'][0]-I0['bb'][0]; dy=I['bb'][1]-I0['bb'][1]; h,w=o.shape[:2]; sx,sy=max(0,-dx),max(0,-dy); h=min(h-sy,bh-max(dy,0)); w=min(w-sx,bw-max(dx,0)); z[max(dy,0):max(dy,0)+h,max(dx,0):max(dx,0)+w]=o[sy:sy+h,sx:sx+w]; P=P+[dx,dy]
    s=W0/bw; z[...,:3]*=z[...,3:]; z=cv2.resize(z,(W0,int(bh*s)),interpolation=cv2.INTER_AREA); F=np.zeros((z.shape[0]+2*pad,W0+2*pad,4),'f4'); F[pad:-pad,pad:-pad]=z; P=P*s+pad; b=np.ascontiguousarray(np.uint8(np.clip(F[...,[2,1,0,3]],0,1)*255)); S=cairo.ImageSurface.create_for_data(bytearray(b.tobytes()),cairo.FORMAT_ARGB32,b.shape[1],b.shape[0],b.shape[1]*4); c=cairo.Context(S); c.set_line_cap(1); c.set_line_join(1)
    if rid==2: skyline(c,I0,s,pad)
    if rid==1: ridges(c,I0,W0,s,pad)
    if rid: c.set_source_surface(cairo.ImageSurface.create_for_data(bytearray(b.tobytes()),cairo.FORMAT_ARGB32,b.shape[1],b.shape[0],b.shape[1]*4)); c.paint()
    c.set_source_rgba(1,.91,.68,trail); [c.line_to(*p) for p in P]; c.set_line_width(3.); c.stroke()
    if text:
        c.select_font_face('Liberation Serif',0,0); c.set_font_size(text)
        for txt,a,side in (('PCT',8*60+20,text*.85),('JMT',12*60+4,-text*.75)):
            i=int(np.argmin(abs(T-a))); v=P[int(np.argmin(abs(T-a-28)))]-P[int(np.argmin(abs(T-a+28)))]; v=v if v[0]>0 else -v; an=np.arctan2(v[1],v[0]); w_=[c.text_extents(t)[4]+text*.18 for t in txt]; c.save(); c.translate(*(P[i]+np.array([-np.sin(an),np.cos(an)])*side)); c.rotate(an); x=-sum(w_)/2; c.set_source_rgba(1,.93,.76,.62)
            for t,w1 in zip(txt,w_): c.move_to(x,text*.35); c.show_text(t); x+=w1
            c.restore()
    for txt,(x_,y_),(dx,dy),an in marks or ():      # letters beside the trail nearest to x_,y_
        i=int(np.argmin(np.hypot(P[:,0]-x_,P[:,1]-y_))); c.select_font_face('Liberation Serif',0,0); c.set_font_size(34); w_=[c.text_extents(t)[4]+6 for t in txt]; c.save(); c.translate(*(P[i]+np.array([dx,dy]))); c.rotate(np.radians(an)); x=-sum(w_)/2
        for t,w1 in zip(txt,w_): c.move_to(x,12); c.text_path(t); x+=w1
        c.set_source_rgba(.02,.03,.08,.55); c.set_line_width(6); c.stroke_preserve(); c.set_source_rgba(1,.93,.76,.85); c.fill(); c.restore()
    S.write_to_png(name); return P,(b.shape[1],b.shape[0])
if __name__=='__main__':
    from PIL import Image; P,size=draw('sky_range.png',three,view=(140,34,1.35),trail=0,text=0,marks=(('PCT',(325,300),(-36,0),84),('JMT',(493,470),(66,10),4))); Image.open('sky_range.png').save('sky_range.webp',quality=88,method=6); Q=cv2.approxPolyDP(np.float32(P).reshape(-1,1,2),.5,False)[:,0]; json.dump(dict(size=size,soft=.72,time=15,path='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in Q)),open('sky_range.json','w')); print(size,len(Q))
