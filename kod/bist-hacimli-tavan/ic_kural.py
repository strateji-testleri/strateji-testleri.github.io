"""Listedeki hisseyi YALNIZ o gün, gün içi kuralla al. Karar mum kapanışında, işlem bir sonraki mumun açılışında. Net = maliyet toplam %0,2 (kayma; komisyon 0).
Çıkış: 'gün' = kural çıkışı yoksa gün sonu; 'taşı' = en çok 5 işlem günü. Tavana yakın (>=%9,5) alınamaz, tabana yakın (<=-%9,5) satılamaz."""
import os,sys,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
ON=os.environ['ONBELLEK']; ARA=sys.argv[1]; s=pd.read_pickle(ON+'/sinyal.pkl'); X=pd.read_pickle(f'{ON}/{ARA}.pkl'); M={'15m':1,'60m':4}[ARA]
def ema(c,n): return pd.Series(c).ewm(span=n,adjust=False).mean().values
G={}
for t,q in X.items():
    if len(q)<60: continue
    g=q.index.normalize().tz_localize(None).values; o,h,l,c,v=[q[k].values.astype(float) for k in('Open','High','Low','Close','Volume')]; bas=np.r_[0,np.flatnonzero(g[1:]!=g[:-1])+1]; gi=np.searchsorted(bas,np.arange(len(g)),side='right')-1
    pc=np.r_[np.nan,c[bas[1:]-1]][gi]; tv=(h+l+c)/3*v; cv=np.cumsum(v); ct=np.cumsum(tv); b0=bas[gi]; vw=(ct-np.where(b0>0,ct[b0-1],0))/np.maximum(cv-np.where(b0>0,cv[b0-1],0),1)
    G[t]=dict(g=g,o=o,h=h,l=l,c=c,v=v,bas=bas,gi=gi,pc=pc,vw=vw,e={n:ema(c,n) for n in(5,8,9,13,20,21,34,50)})
PR=[(5,8),(8,13),(8,21),(9,21),(13,21),(20,50)]
def giris(z,ad,a,b,ref):
    """a: günün ilk mumu, b: son mum+1; karar mumunu döndürür (-1: açılışta al)"""
    c,o,h,l,e=z['c'],z['o'],z['h'],z['l'],z['e']; r=range(a,b-1)
    if ad=='açılış': return a-1
    if ad[0]=='kes': x,y=e[ad[1]],e[ad[2]]; return next((i for i in r if x[i]>y[i] and x[i-1]<=y[i-1]),None)
    if ad[0]=='üst': x,y=e[ad[1]],e[ad[2]]; return next((i for i in r if x[i]>y[i] and c[i]>x[i]),None)
    if ad=='8>13>21 dizili': return next((i for i in r if e[8][i]>e[13][i]>e[21][i] and c[i]>e[8][i]),None)
    if ad[0]=='kır':
        n=max(1,ad[1]*4//60*1//1) if M==4 else ad[1]//15
        n=max(1,ad[1]//60) if M==4 else n; w=h[a:a+n].max(); return next((i for i in range(a+n,b-1) if c[i]>w),None)
    if ad=='VWAP üstüne çıkış': return next((i for i in range(a+1,b-1) if c[i]>z['vw'][i] and c[i-1]<=z['vw'][i-1]),None)
    if ad=='EMA21e çekilip dönüş': return next((i for i in range(a+1,b-1) if l[i-1]<=e[21][i-1]*1.002 and c[i]>e[8][i] and c[i]>o[i]),None)
    if ad=='ilk mum yeşil': return a if c[a]>o[a] else None
    if ad=='dünün kapanışına dönüş': return next((i for i in range(a+1,b-1) if min(l[a:i+1])<ref and c[i]>ref and c[i-1]<=ref),None)
def cikis(z,ad,i0,p,tasi,ref):
    c,o,h,l,e=z['c'],z['o'],z['h'],z['l'],z['e']; gi=z['gi']; bas=z['bas']; g=gi[i0]+(5 if tasi else 1); son=(bas[g] if g<len(bas) else len(c)); 
    if tasi and g>=len(bas) : pass
    zir=p
    for i in range(i0,son-1):
        zir=max(zir,h[i]); x=0
        if ad[0]=='ters': x=e[ad[1]][i]<e[ad[2]][i]
        elif ad[0]=='alt': x=c[i]<e[ad[1]][i]
        elif ad[0]=='iz': x=c[i]<zir*(1-ad[1])
        elif ad=='VWAP altı': x=c[i]<z['vw'][i]
        if x and o[i+1]>z['pc'][i+1]*.905: return o[i+1]
    return c[son-1]
GR=['açılış','8>13>21 dizili','VWAP üstüne çıkış','EMA21e çekilip dönüş','ilk mum yeşil','dünün kapanışına dönüş',('kır',15),('kır',30),('kır',60)]+[('kes',*p) for p in PR]+[('üst',*p) for p in PR]
if M==4: GR=[g for g in GR if g not in(('kır',15),('kır',30))]
CK=[('ters',8,13),('ters',8,21),('ters',13,21),('ters',5,8),('alt',21),('iz',.02),('iz',.04),'VWAP altı','süre sonu']; R=[]
for q in s.itertuples():
    z=G.get(q.t)
    if z is None: continue
    k=np.searchsorted(z['g'][z['bas']],np.datetime64(q.gun))
    if k>=len(z['bas']) or z['g'][z['bas'][k]]!=np.datetime64(q.gun) or k<3: continue
    a=z['bas'][k]; b=z['bas'][k+1] if k+1<len(z['bas']) else len(z['c']); u=z['bas'][k+5] if k+5<len(z['bas']) else len(z['c']); ref=z['c'][a-1]
    if b-a<(15 if M==1 else 5) or abs(ref/q.ref-1)>.03: continue
    seg=z['c'][a-60 if a>60 else 0:u]
    if (abs(seg[1:]/seg[:-1]-1)>.16).any(): continue          # bölünme/bozuk veri
    for ga in GR:
        i=giris(z,ga,a,b,ref)
        if i is None: continue
        p=z['o'][i+1]
        if not p>0 or p>=ref*1.095: continue
        for tasi in(0,1):
            if tasi and k+5>len(z['bas']): continue
            for ck in CK: R.append((q.gun,q.t,q.tavan,str(ga),str(ck),'taşı' if tasi else 'gün',100*(cikis(z,ck,i+1,p,tasi,ref)/p-1)-.2))
R=pd.DataFrame(R,columns=['gun','t','tavan','al','sat','tut','g']); R.to_pickle(f'{ON}/R_{ARA}.pkl'); print(ARA,'işlem günü',R.gun.nunique(),'hisse-gün',R.drop_duplicates(['gun','t']).shape[0],'|',R.gun.min().date(),R.gun.max().date())
