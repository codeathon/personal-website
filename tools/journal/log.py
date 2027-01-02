"""What the line under each adventure says as the dot goes along: the day where there is more than one, the miles so far, and the place. Only the moments that matter.
Finds where on the drawn line each mile lies (the line and the recording are laid on each other) and writes `log` into journal/rides.json: [how far along, the words before the miles, miles, place, day, how long he stops there]. The miles in between are counted up by the page."""
import json,re,sys,numpy as np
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
def marks(u,line,M,h=0,scale=None,day=None,rng=None):      # M: mile, first words, place ('' where only the words change)
    j=ride(u); T=km(j,h); m=np.array(j['mile']); T[:,0]=np.array(j['lon'])*111*np.cos(np.radians(np.mean(j['lat']))); a,b=rng or (0,len(m)); k,e=lay(T[a:b] if h else T[a:b,:2],line); s=scale or 1; o=[]
    for mile,first,second in M: i=int(np.abs(m[a:b]-mile).argmin()); o.append([round(float(k[i]),4),first,round(mile*s),second]+([day] if day is not None else []))
    o[0][0]=0; o[-1][0]=1; print(u,'fit',round(float(e),3),o); return o
flat=lambda x:[p for l in x['line'] for p in l]
if __name__=='__main__':
    one=lambda u,M,**k: by[u].__setitem__('log',marks(u,path(by[u]) if k.get('h') else flat(by[u]),[(m,'Mile',n) for m,n in M],**k))
    one('terrible-two',[(0,'Sebastopol'),(54,'Calistoga'),(84,'The Geysers'),(110,'Lake Sonoma'),(162,'Fort Ross'),(184,'Monte Rio'),(190.3,'Sebastopol')]); by['terrible-two']['log'][-1][2]=200      # the recording stops ten miles short
    one('randonneuring-101',[(0,'Louisville'),(18,'Hygiene'),(62,'Bellvue'),(96,'Poudre Canyon, turned around'),(161,'Wellington'),(188,'Windsor'),(210,'Platteville'),(246.9,'Louisville')])
    one('the-annual',[(6,'Denver'),(47,'Idaho Springs'),(60,'Georgetown'),(76,'Loveland Pass'),(106,'Frisco'),(124,'Fremont Pass'),(136,'Leadville'),(155.5,'Twin Lakes')]); by['the-annual']['log'][0][2]=0
    one('everything-hurts',[(0,'Cañon City'),(7,'The highest point'),(17,'Royal Gorge Bridge'),(33.3,'Cañon City')],h=1)
    # two nights without stopping: the time of day, from the clock in the recording
    x=by['unbound-xl']; x['log']=marks('unbound-xl',flat(x),[(0,'Friday afternoon, mile','Emporia'),(40,'Friday evening, mile','Eskridge'),(72,'First night, mile',''),(127,'First night, mile','Alma'),(162,'Saturday, mile',''),(185,'Saturday, mile','Council Grove'),(269,'Second night, mile',''),(272,'Second night, mile','Cottonwood Falls'),(320,'Sunday 1 am, mile','Emporia, 34 hours later')])
    x=by['did-not-suck']; x['log']=[[0,'Mile',0,'Into the river'],[.5,'Mile',4,'Turned around'],[1,'Mile',8,'Out of the river']]
    by['double-triple']['log']=[[0,'Mile',0,'Avon'],[.0901,'Mile',26,'Vail Pass'],[.2626,'Mile',65,'Loveland Pass'],[.4478,'Mile',110,'Juniper Pass'],[.547,'Mile',125,'Turned back around',0,1.5],[.6152,'Mile',140,'Juniper Pass'],[.8219,'Mile',186,'Loveland Pass'],[1,'Mile',207,'Frisco']]      # the tops come from passes.py
    # many days: one `line` or one stretch of the road for each, miles added up over all of them
    x=by['long-way-home']; j=ride('long-way-home'); L=j['legs']+[len(j['mile'])]; s=j['total'][0]/j['mile'][-1]; D=[[(0,'Albuquerque'),(30,'Sandia Crest'),(60,'Albuquerque')],[(60,'Santa Fe'),(100,'Truchas'),(136,'Taos')],[(136,'Taos'),(184.8,'Into Colorado'),(203,'San Luis')],[(203,'San Luis'),(283.5,'Westcliffe')],[(283.5,'Westcliffe'),(315,'Cañon City')],[(315,'Cañon City'),(361,'Colorado Springs'),(442,'Denver')]]
    x['log']=[q for i,M in enumerate(D) for q in marks('long-way-home',x['line'][i],[(m,f'Day {i+1}, mile',n) for m,n in M],scale=s,day=i,rng=(L[i],L[i+1]))]
    x=by['bikecation']; j=ride('bikecation'); s=j['total'][0]/j['mile'][-1]; T=x['route']['towns']; at=[5,78.5,126.5,159.5,254,326,380,482.2]; k=marks('bikecation',path(x),[(5,'',''),(31,'',''),(410,'',''),(456,'',''),(482.2,'','')],scale=s); F=lambda i:f'Day {i+1}, mile'; M=lambda m:0 if m==5 else round(m*s)
    x['log']=[]
    for i in range(7): x['log']+=[[T[i][0],F(i),M(at[i]),T[i][1],i]]+([[k[1][0],F(0),k[1][2],'Half Moon Bay',0]] if i==0 else [[k[2][0],F(6),k[2][2],'Ventura',6],[k[3][0],F(6),k[3][2],'Malibu',6]] if i==6 else [])+[[T[i+1][0],F(i),M(at[i+1]),T[i+1][1],i]]
    # the hike: its recording is not in the repo, so these were read from it with lay() and written here
    by['thousand-island-lake']['log']=[[0,'Mile',0,'Agnew Meadows'],[.1639,'Mile',4,'On the PCT'],[.4021,'Mile',8,'Thousand Island Lake'],[.5334,'Mile',11,'Garnet Lake, on the JMT'],[.7739,'Mile',15,'Shadow Lake'],[1,'Mile',19,'Agnew Meadows']]
    open(J+'rides.json','w').write(json.dumps(A,separators=(',',':'),ensure_ascii='\\u' in open(J+'rides.json').read()))
