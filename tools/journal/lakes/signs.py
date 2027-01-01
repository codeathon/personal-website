"""The lakes in the sky with the Pacific Crest Trail and the John Muir Trail called out on the line."""
import sys,cairocffi as cairo; from sky import *
X=xy(37.717,-119.20)[0]; box=(X,ry.min()-300,rx.max()+150,ry.max()+150); q=make('b0.png',box,4,1.02,8,0.004); base=Image.open('b0.png')
ja=int(np.argmin(np.hypot(rx-xy(37.7285,-119.1700)[0],ry-xy(37.7285,-119.1700)[1]))); jb=int(np.argmin(abs(T-(13*60+3)))); print('JMT from mi',D[ja],'to',D[jb])
W0,H0=1300,900; off=np.array([60,130]); Q=q+off
def wood():      # the grain of his own sign
    a=Image.open('w/0298.png'); k=a.width/1500; return a.crop([int(v*k) for v in(330,700,720,850)])
WD=wood()
def board(c,x,y,w,txt,f,post,tilt=0):
    h=w*.46; c.save(); c.translate(x,y); c.rotate(np.radians(tilt))
    def grain(wd,hg): a=np.asarray(WD.resize((int(wd)+2,int(hg)+2),Image.LANCZOS)).astype(float); a=a*[.92,.86,.82]*GAIN; b=np.zeros((*a.shape[:2],4),'u1'); b[...,:3]=np.clip(a,0,255)[...,::-1]; b[...,3]=255; b=np.ascontiguousarray(b); return cairo.ImageSurface.create_for_data(bytearray(b.tobytes()),cairo.FORMAT_ARGB32,b.shape[1],b.shape[0],b.shape[1]*4)
    c.rectangle(-w*.05,-h*.62,w*.10,h*.62+post); c.set_source_rgb(.33*GAIN,.22*GAIN,.13*GAIN); c.fill(); c.rectangle(-w*.05,-h*.62,w*.03,h*.62+post); c.set_source_rgba(1,.85,.6,.16); c.fill()
    P=[(-.5,-.36),(-.16,-.52),(.5,-.28),(.47,.04),(.38,.46),(-.38,.48),(-.47,.05)]; c.new_path(); [c.line_to(a*w,b*h) for a,b in P]; c.close_path(); c.save(); c.clip_preserve(); c.set_source_surface(grain(w,h*1.1),-w/2,-h*.56); c.paint(); c.restore(); c.set_source_rgba(.95,.78,.55,.38); c.set_line_width(2); c.set_line_join(1); c.stroke()
    c.select_font_face('Liberation Serif',0,1); c.set_font_size(f); e=c.text_extents(txt); tx,ty=-e[0]-e[2]/2,h*.03-e[1]-e[3]/2-1
    c.move_to(tx+1.6,ty+1.8); c.set_source_rgba(.06,.03,.02,.9); c.show_text(txt); c.move_to(tx,ty); c.set_source_rgb(.97,.89,.72); c.show_text(txt); c.restore()
def path(c,i0,i1,col,a,lw,fade=False):
    for i in range(i0,i1-1,2):
        f=np.clip((1100-rx[i])/900,0,1) if fade else 1
        if f<=0: continue
        c.move_to(*Q[i]); c.line_to(*Q[min(i+2,i1)]); c.set_source_rgba(*col,a*f); c.set_line_width(lw); c.stroke()
def along(c,txt,i0,i1,f,gap,col,a,side=1):      # letters that follow the trail
    c.select_font_face('Liberation Serif',0,0); c.set_font_size(f); S=np.c_[gf(Q[:,0],22),gf(Q[:,1],22)][i0:i1]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(S,axis=0).T))]; wd=[c.text_extents(t)[4]+gap for t in txt]; s=d[-1]/2-sum(wd)/2; P=lambda u:np.array([np.interp(u,d,S[:,0]),np.interp(u,d,S[:,1])]); c.set_source_rgba(*col,a)
    for t,w in zip(txt,wd): p0,p1=P(s),P(s+w); m=P(s+w/2); an=np.arctan2(*(p1-p0)[::-1]); n=np.array([np.sin(an),-np.cos(an)]); m=m+n*(side*f*.30 if side>0 else -f*.95); c.save(); c.translate(*m); c.rotate(an); c.move_to(-w/2,0); c.show_text(t); c.restore(); s+=w
GAIN=.95; CR=(1,.93,.76)
def near(x): return int(np.argmin(abs(Q[:ja,0]-x)))
FS=50; PC=(330,600); JM_=(.50,.72)
def go(k,name):
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W0,H0); c=cairo.Context(S); b=np.zeros((H0,W0,4),'f4'); a=np.asarray(base).astype('f4')/255; b[off[1]:off[1]+a.shape[0],off[0]:off[0]+a.shape[1]]=a; b[...,:3]*=b[...,3:]; z=np.ascontiguousarray(np.uint8(b[...,[2,1,0,3]]*255)); c.set_source_surface(cairo.ImageSurface.create_for_data(bytearray(z.tobytes()),cairo.FORMAT_ARGB32,W0,H0,W0*4)); c.paint(); c.set_line_cap(1); c.set_line_join(1)
    JM=(ja+jb)//2; order=range(ja-1,0,-1)
    if k in(1,2): path(c,0,len(rx)-1,CR,.78,4.0)
    if k==1:
        i=near(620); x,y=Q[i]; board(c,x,y-62,128,'PCT',49,62,-3); m=int(ja+.66*(jb-ja)); x,y=Q[m]; board(c,x+62,y-44,128,'JMT',49,62,3)
    if k==2:
        i0,i1=near(PC[1]),near(PC[0]); R_=sorted((i0,i1)); Qs=Q.copy(); Q[R_[0]:R_[1]]=Qs[R_[0]:R_[1]][::-1]; along(c,'PCT',R_[0],R_[1],FS,FS*.16,CR,.95); Q[:]=Qs
        along(c,'JMT',int(ja+JM_[0]*(jb-ja)),int(ja+JM_[1]*(jb-ja)),FS,FS*.14,CR,.95)
    if k==3:      # the two famous stretches drawn stronger, one gold and one pale green, each with its small sign at the place where it began or ended
        G=(1,.80,.42); V=(.80,.92,.66); path(c,jb,len(rx)-1,CR,.5,3.4); path(c,0,ja,G,.95,6); path(c,ja,jb,V,.95,6)
        c.select_font_face('Liberation Serif',0,1); c.set_font_size(62)
        i=near(640); c.set_source_rgba(*G,1); c.move_to(Q[i][0]-10,Q[i][1]-34); c.show_text('PCT'); m=int(ja+.60*(jb-ja)); c.set_source_rgba(*V,1); c.move_to(Q[m][0]+28,Q[m][1]-4); c.show_text('JMT')
    if k==4:      # only his sign, where it stood, at the end of the JMT; the PCT one where the two trails meet
        path(c,0,len(rx)-1,CR,.78,4.0); x,y=Q[ja]; board(c,x-34,y-60,128,'PCT',49,62,-3); x,y=Q[jb]; board(c,x-14,y-64,128,'JMT',49,66,3)
    S.write_to_png(name); im=Image.open(name); im=im.crop(im.getchannel('A').getbbox()); z=Image.new('RGBA',(im.width,im.height+12)); z.paste(im,(0,0)); im=z; im.save(name); print(k,im.size)
if __name__=='__main__':
    go(2,'l_2.png')
