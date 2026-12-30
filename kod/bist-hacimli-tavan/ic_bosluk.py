"""Saatlik/15dk mumlarla: açılış boşluğuna göre gün içi getiri ve 'kapanışa yakın al, ertesi sabah sat'. Net: maliyet %0,2."""
import os,numpy as np,pandas as pd; ON=os.environ['ONBELLEK']; s=pd.read_pickle(ON+'/sinyal.pkl'); pd.set_option('display.width',220)
def oz(x):
    G=x.groupby('gun').g.mean(); a=np.sort(x.g.values); o=x.gun<pd.Timestamp('2025-10-21'); return pd.Series({'n':len(x),'ort':x.g.mean(),'med':x.g.median(),'isabet':100*(x.g>0).mean(),'t':G.mean()/G.std()*len(G)**.5 if len(G)>3 else np.nan,'en iyi%5siz':a[:int(len(a)*.95)].mean(),'ilk':x.g[o].mean(),'son':x.g[~o].mean()})
for ara in('60m','15m'):
    X=pd.read_pickle(f'{ON}/{ara}.pkl'); R=[]
    for q in s.itertuples():
        z=X.get(q.t)
        if z is None: continue
        gn=z.index.normalize().tz_localize(None); D=np.unique(gn.values); k=np.searchsorted(D,np.datetime64(q.gun))
        if k<1 or k>=len(D)-1 or D[k]!=np.datetime64(q.gun): continue
        a0,a,b,e=[np.searchsorted(gn.values,D[x]) for x in(k-1,k,k+1,k+2 if k+2<len(D) else k+1)]; e=e if k+2<len(D) else len(z); o,h,l,c=[z[w].values.astype(float) for w in('Open','High','Low','Close')]; ref=c[a-1]
        if abs(ref/q.ref-1)>.03 or b-a<5 or (abs(c[a0+1:e]/c[a0:e-1]-1)>.16).any(): continue
        bos=100*(o[a]/ref-1); y=b-2; gk=100*(c[y]/ref-1)      # seçim ve alış aynı anda: sondan bir önceki mum (ilk sürüm kesin kapanışla seçiyordu, hatalıydı)
        R.append(dict(gun=q.gun,bos=bos,gk=gk,ic=100*(c[b-1]/o[a]-1)-.2 if bos<9.5 else np.nan,gece=100*(o[b]/c[y]-1)-.2 if c[y]<ref*1.09 else np.nan,gece1=100*(c[b]/c[y]-1)-.2 if c[y]<ref*1.09 else np.nan,yer=(c[y]-l[a:b-1].min())/max(h[a:b-1].max()-l[a:b-1].min(),1e-9)))
    R=pd.DataFrame(R); print('\n=====',ara,len(R),'| ortalama açılış boşluğu %.2f'%R.bos.mean())
    B=pd.cut(R.bos,[-99,-1,0,1,3,6,9.5]); print('sabah al, akşam sat; boşluğa göre'); print(pd.DataFrame({str(i):oz(x.assign(g=x.ic).dropna(subset=['g'])) for i,x in R.groupby(B,observed=True)}).T.round(2).to_string())
    G=pd.cut(R.gk,[-99,-5,-2,0,3,6,99]); print('kapanışa yakın al, ertesi açılışta sat; günün getirisine göre'); print(pd.DataFrame({'HEPSİ':oz(R.assign(g=R.gece).dropna(subset=['g'])),'HEPSİ ilk mum sonu':oz(R.assign(g=R.gece1).dropna(subset=['g'])),**{str(i):oz(x.assign(g=x.gece).dropna(subset=['g'])) for i,x in R.groupby(G,observed=True) if x.gece.notna().sum()>5},**{'gün aralığında yer '+str(i):oz(x.assign(g=x.gece).dropna(subset=['g'])) for i,x in R.groupby(pd.cut(R.yer,[-.01,.2,.5,.8,1.01]),observed=True)}}).T.round(2).to_string())
