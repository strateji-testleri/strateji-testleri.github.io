"""Tavan kapatan liste hissesi ertesi gün: açılışta al / boşluğa göre seç / ilk saati bekle. Üstüne +tp satış emri, dolmazsa gün sonu satış. Saatlik mum, maliyet %0,2."""
import os,numpy as np,pandas as pd; ON=os.environ['ONBELLEK']; s=pd.read_pickle(ON+'/sinyal.pkl'); s=s[s.tavan]; X=pd.read_pickle(ON+'/60m.pkl'); R=[]; pd.set_option('display.width',200)
for q in s.itertuples():
    z=X.get(q.t)
    if z is None: continue
    g=z.index.normalize().tz_localize(None).values; a=np.searchsorted(g,np.datetime64(q.gun)); b=np.searchsorted(g,np.datetime64(q.gun),side='right')
    if b-a<5 or a<1: continue
    o,h,l,c=[z[w].values.astype(float) for w in('Open','High','Low','Close')]; ref=c[a-1]
    if abs(ref/q.ref-1)>.03 or (abs(c[a:b]/c[a-1:b-1]-1)>.16).any(): continue
    bos=100*(o[a]/ref-1); f=lambda p,i,tp:100*((1+tp if h[i:b].max()>=p*(1+tp) else c[b-1]/p)-1)-.2
    x=dict(gun=q.gun,bos=bos,ilk=100*(c[a]/o[a]-1),tavanac=bos>=9.5)
    for tp in(.01,.02,.03,.05,9): x[f'a{tp}']=f(o[a],a,tp); x[f'b{tp}']=f(c[a],a+1,tp) if c[a]<ref*1.095 else np.nan
    R.append(x)
R=pd.DataFrame(R); bol=pd.Timestamp('2025-08-01'); print('hisse-gün',len(R),'| tavandan açılan %',round(100*R.tavanac.mean(),1)); A=R[~R.tavanac]
def oz(q,k):
    y=q[k].dropna(); G=y.groupby(q.gun).mean(); return f'{y.mean():+.2f} (kâr %{100*(y>0).mean():.0f}, t {G.mean()/G.std()*len(G)**.5:+.1f}, {y[q.gun<bol].mean():+.2f}/{y[q.gun>=bol].mean():+.2f})'
D={'hepsi':A,'eksi açılan (<=-1)':A[A.bos<=-1],'-1..0':A[(A.bos>-1)&(A.bos<=0)],'0..1':A[(A.bos>0)&(A.bos<=1)],'1..3':A[(A.bos>1)&(A.bos<=3)],'3+':A[A.bos>3]}
for e,ad in(('a','AÇILIŞTA AL'),('b','İLK SAATİ BEKLE, SONRA AL')):
    print('\n'+ad); print(pd.DataFrame({k+f' n={len(q)}':{(f'+%{100*tp:.0f}' if tp<9 else 'gün sonu'):oz(q,f'{e}{tp}') for tp in(.01,.02,.03,.05,9)} for k,q in D.items()}).T.to_string())
print('\nilk saat yeşilse / kırmızıysa bekleyip al (gün sonu):',oz(A[A.ilk>0],'b9'),'|',oz(A[A.ilk<=0],'b9')); print('gün içi -%3 ve altı kapanış oranı, açılıştan alana göre',round(100*(A['a9']<-3).mean(),1))
