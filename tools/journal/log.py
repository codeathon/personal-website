"""What the line under each adventure says as the dot goes along: the day where there is more than one, the miles so far, and the place. Only the moments that matter.
Finds where on the drawn line each mile lies (the line and the recording are laid on each other) and writes `log` into journal/rides.json: [how far along, first line, second line, day]."""
import json,re,sys,glob,numpy as np
J=__file__.rsplit('/tools/',1)[0]+'/journal/'; A=json.load(open(J+'rides.json')); by={x['url'].strip('/'):x for x in A}
def even(P,n): u=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))]; t=np.linspace(0,u[-1],n); return np.c_[[np.interp(t,u,P[:,i]) for i in range(P.shape[1])]].T
def dtw(a,b):
    n,m=len(a),len(b); C=((a[:,None]-b[None])**2).sum(2); D=np.full((n+1,m+1),1e18); D[0,0]=0
    for i in range(n):
        r=np.minimum(D[i,:-1],D[i,1:])+C[i]; row=D[i+1]; v=1e18
        for j in range(m): v=min(r[j],v+C[i,j]); row[j+1]=v
    i,j=n-1,m-1; o=[]
    while i>=0 and j>=0: o.append((i,j)); k=np.argmin((D[i,j],D[i,j+1],D[i+1,j])); i,j=(i-1,j-1) if k==0 else (i-1,j) if k==1 else (i,j-1)
    return np.array(o[::-1])
def lay(track,line,n=420,iso=False):      # for each point of the recording, how far along the drawn line it is (0 to 1)
    Q=even(np.array(line,float),n); S=Q.std(); Q=(Q-Q.mean(0))/S; i=np.linspace(0,len(track)-1,n).astype(int); T=track[i]; T=(T-T.mean(0))/np.maximum(T.std(0).max(),1e-9); T1=np.c_[T,np.ones(n)]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(T[:,:2],axis=0).T))]; w=np.c_[np.arange(n),(d/d[-1]*(n-1)).astype(int)]
    for _ in range(25): M=np.linalg.lstsq(T1[w[:,0]],Q[w[:,1]],rcond=None)[0]; w=dtw(T1@M,Q)
    k=np.array([w[w[:,0]==q,1].mean() for q in range(n)])/(n-1); e=np.sqrt(((T1@M)[w[:,0]]-Q[w[:,1]])**2).mean(); return np.interp(np.arange(len(track)),i,k),e
ride=lambda u:json.load(open(J+u+'/ride.json')); km=lambda j,h=0:np.c_[np.array(j['lon'])*88.*(1 if 'lon' in j else 1),-np.array(j['lat'])*111.,np.array(j['ft'])*.0003*h]
path=lambda x:np.array(re.findall(r'-?[\d.]+',x['route']['path']),float).reshape(-1,2)
def marks(u,line,M,h=0,scale=None,day=None,rng=None):
    j=ride(u); T=km(j,h); m=np.array(j['mile']); T[:,0]=np.array(j['lon'])*111*np.cos(np.radians(np.mean(j['lat']))); a,b=rng or (0,len(m)); k,e=lay(T[a:b] if h else T[a:b,:2],line); s=scale or 1; o=[]
    for mile,first,second in M: i=int(np.abs(m[a:b]-mile).argmin()); o.append([round(float(k[i]),4),first.replace('#',f'{mile*s:.0f}'),second]+([day] if day is not None else []))
    print(u,'fit',round(float(e),3),o); return o
flat=lambda x:[p for l in x['line'] for p in l]
if __name__=='__main__':
    x=by['terrible-two']; x['log']=marks('terrible-two',flat(x),[(0,'Mile 0','Sebastopol'),(54,'Mile #','Calistoga'),(84,'Mile #','The Geysers'),(110,'Mile #','Lake Sonoma'),(162,'Mile #','Fort Ross'),(184,'Mile #','Monte Rio')]); x['log'].append([.992,'Mile 200','Sebastopol'])
    x=by['unbound-xl']; x['log']=marks('unbound-xl',flat(x),[(0,'Friday 3 pm, mile 0','Emporia'),(40,'Friday evening, mile #','Eskridge'),(127,'First night, mile #','Alma'),(185,'Saturday, mile #','Council Grove'),(272,'Second night, mile #','Cottonwood Falls'),(320,'Sunday 1 am, mile #','Emporia, 34 hours later')])
    x=by['randonneuring-101']; x['log']=marks('randonneuring-101',flat(x),[(0,'Mile 0','Louisville'),(18,'Mile #','Hygiene'),(62,'Mile #','Bellvue'),(96,'Mile #','Poudre Canyon, turned around'),(161,'Mile #','Wellington'),(188,'Mile #','Windsor'),(210,'Mile #','Platteville'),(246.9,'Mile #','Louisville')])
    x=by['the-annual']; x['log']=marks('the-annual',flat(x),[(6,'Mile 0','Denver'),(47,'Mile #','Idaho Springs'),(60,'Mile #','Georgetown'),(76,'Mile #','Loveland Pass'),(106,'Mile #','Frisco'),(124,'Mile #','Fremont Pass'),(136,'Mile #','Leadville'),(155.5,'Mile #','Twin Lakes')])
    x=by['everything-hurts']; x['log']=marks('everything-hurts',path(x),[(0,'Mile 0','Cañon City'),(7,'Mile #','The highest point'),(17,'Mile #','Royal Gorge Bridge'),(33.3,'Mile #','Cañon City')],h=1)
    x=by['did-not-suck']; x['log']=[[0,'Mile 0','Into the river'],[.49,'Mile 4','Turned around'],[.985,'Mile 8','Out of the river']]
    x=by['double-triple']; s=x['route'].pop('says',None); x['log']=x.get('log') if s is None else [[0,'Mile 0','Avon'],[.055,'Mile 26',s[0][1]],*[[q[0],f'Mile {n}',q[1]] for q,n in zip(s[1:],(65,110,125,140,186))],[.985,'Mile 207','Frisco']]
    # many days: one `line` or one stretch of the road for each, miles added up over all of them
    x=by['long-way-home']; j=ride('long-way-home'); L=j['legs']+[len(j['mile'])]; s=j['total'][0]/j['mile'][-1]; D=[[(0,'Albuquerque'),(30,'Sandia Crest'),(60,'Albuquerque')],[(60,'Santa Fe'),(100,'Truchas'),(136,'Taos')],[(136,'Taos'),(184.8,'Into Colorado'),(203,'San Luis')],[(203,'San Luis'),(283.5,'Westcliffe')],[(283.5,'Westcliffe'),(315,'Cañon City')],[(315,'Cañon City'),(361,'Colorado Springs'),(442,'Denver')]]
    x['log']=[q for i,M in enumerate(D) for q in marks('long-way-home',x['line'][i],[(m,f'Day {i+1}, mile #',n) for m,n in M],scale=s,day=i,rng=(L[i],L[i+1]))]
    x=by['bikecation']; j=ride('bikecation'); s=j['total'][0]/j['mile'][-1]; T=x['route']['towns']; mid={0:(31,'Half Moon Bay'),6:((410,'Ventura'),(456,'Malibu'))}; at=[5,78.5,126.5,159.5,254,326,380,482.2]; k=marks('bikecation',path(x),[(m,'#','') for m in (31,410,456)],scale=s); F=lambda i,m:f'Day {i+1}, mile {0 if m==5 else round(m*s)}'
    x['log']=[]
    for i in range(7): x['log']+=[[T[i][0],F(i,at[i]),T[i][1],i]]+([[k[0][0],F(0,31),'Half Moon Bay',0]] if i==0 else [[k[1][0],F(6,410),'Ventura',6],[k[2][0],F(6,456),'Malibu',6]] if i==6 else [])+[[T[i+1][0],F(i,at[i+1]),T[i+1][1],i]]
    print(x['log'])
    # the hike: its recording is not in the repo, so the picture's tool gives the track
    x=by['thousand-island-lake']; x['log']=json.load(open(sys.argv[1])) if len(sys.argv)>1 else x['log']
    open(J+'rides.json','w').write(json.dumps(A,separators=(',',':'),ensure_ascii='\\u' in open(J+'rides.json').read()))
