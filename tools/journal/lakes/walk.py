"""The Mammoth loop for the sky: lakes.webp (the lakes and the trail names, no trail) and the trail itself as a path, written into rides.json as `walk`."""
import json; import signs; from signs import *
signs.FS=36; signs.PC=(345,560); real=signs.path; signs.path=lambda *a,**k:None
R='/home/claude/personal-website/journal/'
# the same picture as signs.go(2), without the trail and uncropped
save=Image.Image.crop; signs.go.__globals__['Image']=Image
S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W0,H0); c=cairo.Context(S); b=np.zeros((H0,W0,4),'f4'); a=np.asarray(base).astype('f4')/255; b[off[1]:off[1]+a.shape[0],off[0]:off[0]+a.shape[1]]=a; b[...,:3]*=b[...,3:]; z=np.ascontiguousarray(np.uint8(b[...,[2,1,0,3]]*255)); c.set_source_surface(cairo.ImageSurface.create_for_data(bytearray(z.tobytes()),cairo.FORMAT_ARGB32,W0,H0,W0*4)); c.paint()
i0,i1=near(signs.PC[1]),near(signs.PC[0]); r=sorted((i0,i1)); Qs=Q.copy(); Q[r[0]:r[1]]=Qs[r[0]:r[1]][::-1]; along(c,'PCT',r[0],r[1],36,6,CR,.95); Q[:]=Qs
along(c,'JMT',int(ja+.53*(jb-ja)),int(ja+.69*(jb-ja)),36,5,CR,.95)
S.write_to_png('k.png'); im=Image.open('k.png'); al=np.asarray(im)[...,3]; yy,xx_=np.nonzero(al>10); x0=int(min(xx_.min(),Q[:,0].min()))-4; y0=int(min(yy.min(),Q[:,1].min()))-4; x1=int(max(xx_.max(),Q[:,0].max()))+5; y1=int(max(yy.max(),Q[:,1].max()))+5
im=im.crop((x0,y0,x1,y1)); im.save(R+'thousand-island-lake/lakes.webp',quality=92,method=6); P=Q-[x0,y0]
P=cv2.approxPolyDP(np.float32(P).reshape(-1,1,2),.55,False)[:,0]; d='M'+'L'.join(f'{x:.1f} {y:.1f}' for x,y in P)
cut=float((xy(37.7,0)[0]*0+1150-(box[0]))); k=(Q[-1,0]-Q[0,0]); sx=(Q[:,0].max()-Q[:,0].min())/(rx.max()-rx.min()); edge=Q[:,0].min()+(1000-rx.min())*sx-x0; low=Q[ja:jb,1].max()-y0
print(im.size,len(P),len(d),'edge',edge,'low',low); w={'pic':'thousand-island-lake/lakes.webp?v=1','size':list(im.size),'path':d,'rest':[0,0,round(edge),round(low)+6]}
p=R+'rides.json'; s=open(p).read(); A=json.loads(s)
for r in A:
    if r['url']=='thousand-island-lake/': r.pop('pic',None); r['walk']=w
open(p,'w').write(json.dumps(A,separators=(',',':'),ensure_ascii='\\u' in s))
