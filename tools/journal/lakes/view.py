from range import *; import cairocffi as cairo,json
def grade(o):      # the same colours after sunset: darker, a little cooler, the snow and the sunlit rock still standing out
    c=o[...,:3]; l=c.mean(2,keepdims=True); c=l+(c-l)*1.25; c=c**1.12*np.array([.80,.83,.93]); o=o.copy(); o[...,:3]=np.clip(c,0,1); return o
def finish(o,P,hid,W0,name,letters=True):
    s=W0/o.shape[1]; o=o.copy(); o[...,:3]*=o[...,3:]; o=cv2.resize(o,(W0,int(o.shape[0]*s)),interpolation=cv2.INTER_AREA); P=P*s; pad=14; H_=o.shape[0]+2*pad; z=np.zeros((H_,W0+2*pad,4),'f4'); z[pad:-pad,pad:-pad]=o; P=P+pad; b=np.ascontiguousarray(np.uint8(np.clip(z[...,[2,1,0,3]],0,1)*255)); S=cairo.ImageSurface.create_for_data(bytearray(b.tobytes()),cairo.FORMAT_ARGB32,b.shape[1],b.shape[0],b.shape[1]*4); c=cairo.Context(S); c.set_line_cap(1); c.set_line_join(1)
    c.set_source_rgba(1,.90,.62,.42); [c.line_to(*p) for p in P]; c.set_line_width(3.4); c.stroke()      # where a slope stands in front of it, the line goes on, fainter
    for lw,col in((9,(0,0,0,.38)),(4.8,(1,.90,.62,1))):
        c.set_source_rgba(*col); on=False
        for p,h in zip(P,hid):
            if h: on=False; continue
            (c.line_to if on else c.move_to)(*p); on=True
        c.set_line_width(lw); c.stroke()
    if letters:
        c.select_font_face('Liberation Serif',0,1)
        for txt,a,side,f in letters:
            c.set_font_size(f); i=int(np.argmin(abs(T-a))); w_=[c.text_extents(t)[4]+f*.16 for t in txt]; X_=P[i]-[sum(w_)/2,0]; 
            e=int(np.argmin(abs(T-a-28))); q=int(np.argmin(abs(T-a+28))); v=P[e]-P[q]; v=v if v[0]>0 else -v; an=np.arctan2(v[1],v[0]); n_=np.array([-np.sin(an),np.cos(an)])*side; c.save(); c.translate(*(P[i]+n_)); c.rotate(an); x=-sum(w_)/2
            for t,w1 in zip(txt,w_): c.move_to(x,f*.35); c.text_path(t); x+=w1
            c.set_source_rgba(0,0,0,.55); c.set_line_width(5); c.stroke_preserve(); c.set_source_rgba(1,.93,.76,1); c.fill(); c.restore()
    S.write_to_png(name); return P,(W0+2*pad,H_)
if __name__=='__main__':
    o,P,hid=render(240,37,1.35,7); P,size=finish(grade(o),P,hid,900,'sky_range.png',[('PCT',8*60+20,40,50),('JMT',12*60+4,-36,50)])
    from PIL import Image; Image.open('sky_range.png').save('sky_range.webp',quality=86,method=6); Q=cv2.approxPolyDP(np.float32(P).reshape(-1,1,2),.5,False)[:,0]; json.dump(dict(size=size,path='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in Q)),open('sky_range.json','w')); print(size,len(Q))
