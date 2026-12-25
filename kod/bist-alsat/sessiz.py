import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): from topla import *
def Es(m=.7,z=.95,q=.3): return base_&(m126.rank(axis=1,pct=True)>m)&(C>z60*z)&(vol<=vol.rolling(120).quantile(q))
E0=fresh(Es().fillna(False)); PF.e20=E50.values; tar=pd.DataFrame(S0,C.index,C.columns)
Q={'ANA':(E0,{}),'momentum >%60':(fresh(Es(m=.6)),{}),'momentum >%80':(fresh(Es(m=.8)),{}),'zirveye %10':(fresh(Es(z=.9)),{}),'zirveye %3':(fresh(Es(z=.97)),{}),'daralma %20':(fresh(Es(q=.2)),{}),'daralma %40':(fresh(Es(q=.4)),{}),
'+OBV 120g zirvede':(fresh(Es()&(obv>=obv.rolling(120).max()*.999)),{}),'+yukarı hacim 1,5x':(fresh(Es()&(up40>=1.5)),{}),'+yukarı hacim <1,5x':(fresh(Es()&(up40<1.5)),{}),
'KONTROL yalnız momentum':(fresh(base_&(m126.rank(axis=1,pct=True)>.7)),{}),'KONTROL yalnız daralma+zirve':(fresh(base_&(C>z60*.95)&(vol<=vol.rolling(120).quantile(.3))),{}),
'10 poz':(E0,dict(N=10)),'20 poz':(E0,dict(N=20)),'maliyet %1':(E0,dict(cost=.01)),'E + ikinci kırılım':(E0|tar,dict(N=20))}
def jq(a): k,S,kw=a; f=lambda i,j:np.median([sim(S.values,i0=i,i1=j,seed=s,**{**dict(hold=60,ex='ema',stop=0,N=15),**kw}) for s in range(3)],axis=0); return k,f(i18,i23),f(i23,T)
if __name__=='__main__':
    with Pool(4) as p:
        for k,a,b in p.map(jq,[(k,)+v for k,v in Q.items()],chunksize=1): print(f'{k:30s} 18-22',np.round(a,1),' 23-26',np.round(b,1))
    A_=[sim(E0.values,seed=s,ret=True,hold=60,ex='ema',stop=0,N=15) for s in range(3)]; q=pd.concat([a[1] for a in A_],axis=1).median(axis=1); y=q.groupby(q.index.year).last(); print('yıllık',(100*(y/y.shift().fillna(1)-1)).round().astype(int).to_dict())
    tr=np.sort(np.concatenate([sim(E0.values,i0=i23,seed=s,ret=True,hold=60,ex='ema',stop=0,N=15)[2] for s in range(3)])); n=len(tr); print('23-26 işlem ort %.1f medyan %.1f en iyi %%5 hariç %.1f en kötü %%5 %.0f en kötü %.0f; >%%30 kazandıran %%%.0f, >%%50 %%%.0f'%tuple(100*np.array([tr.mean(),np.median(tr),tr[:int(.95*n)].mean(),np.quantile(tr,.05),tr[0],(tr>.3).mean(),(tr>.5).mean()])))
    # tutma süresi
    dd=[]
    for i,j in zip(*np.where(E0.values[i23:T-61]&ok.values[i23:T-61])):
        i+=i23; below=c_[i+1:i+61,j]<E50.values[i+1:i+61,j]; dd.append(below.argmax()+1 if below.any() else 60)
    print('tutma günü çeyrekler',np.percentile(dd,[10,25,50,75,90]))
    print('yakın sinyaller:'); [print(t.date(),'filtre','AÇIK' if up[t] else 'KAPALI',[s[:-3] for s in C.columns[E0.loc[t]]]) for t in C.index[-12:]]
