"""Vur-kaç: ertesi sabah açılıştan al, +%X görünce sat. Komisyon 0. Zararı kes ile aynı gün ikisi de görülürse kötümser: önce stop.
Tavan açılan (alınamayan) hisse atlanır. 'kayma': alış ve satışta birer kademe/fark için toplam %0,2."""
import os,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
D=os.path.dirname(os.path.abspath(__file__)); K=pd.read_csv(D+'/hisseler.csv',index_col=0).lot
d=pd.read_pickle(D+'/../bist-alsat/g.pkl'); O,H,L,C,V=[d[k] for k in('Open','High','Low','Close','Volume')]; C=C.where(C>0)
r=C/C.shift(); k=r.where((r<.795)|(r>1.205),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); O,H,L,C,V=O*k,H*k,L*k,C*k,V/k
r=C/C.shift()
m=(r>1)&(r<=1.11)&(C>=H*.9995)&(C>H.rolling(3).max().shift())&(C>C.ewm(span=20,adjust=False).mean())&(V>=2.3*V.shift())&(C*V>=5.3e6)&(C.notna().cumsum()>=20)
o,h,l,c=[x.values for x in(O,H,L,C)]; T=list(C.columns); I=C.index
def tek(i,j,tp,sl,gun):   # i: sinyal günü; dönüş: getiri % ya da nan
    if i+1>=len(I): return np.nan,0
    a=o[i+1,j]
    if not a>0 or not c[i,j]>0 or a>=c[i,j]*1.095 or not h[i+1,j]>0: return np.nan,0
    son=np.nan
    for n in range(1,gun+1):
        if i+n>=len(I): return np.nan,0
        if not c[i+n,j]>0: continue
        ac=o[i+n,j]
        if n>1 and ac>=a*(1+tp): return 100*(ac/a-1),1
        if sl and n>1 and ac<=a*(1-sl): return 100*(ac/a-1),0
        if sl and l[i+n,j]<=a*(1-sl): return -100*sl,0
        if h[i+n,j]>=a*(1+tp): return 100*tp,1
        son=100*(c[i+n,j]/a-1)
    return son,0
G=pd.read_pickle(os.environ.get('CIKTI','/tmp/ayirt.pkl')); G=G[G.y==1]
S={'GRUP 67 hisse':[(I.get_loc(pd.Timestamp(x.gun)),T.index(x.h+'.IS')) for x in G.itertuples() if x.h+'.IS' in T and pd.Timestamp(x.gun) in I]}
ij=np.argwhere(m.values); y=I.year.values
for ad,lo,hi in(('TARAMA 2018-22',2018,2022),('TARAMA 2023-26',2023,2026)): S[ad]=[tuple(q) for q in ij if lo<=y[q[0]]<=hi]
for ad,s in S.items():
    print('\n'+ad,'sinyal',len(s)); X=[]
    for et,gun in(('gün sonu sat',1),('en çok 5 gün bekle',5),('en çok 20 gün bekle',20)):
        for tp in(.01,.02,.03):
            for sl in(0,.02,.05):
                q=np.array([tek(i,j,tp,sl,gun)+(i,) for i,j in s]); q=q[~np.isnan(q[:,0])]; g=pd.Series(q[:,0]).groupby(q[:,2]).mean(); w=q[q[:,0]<=0,0]
                X.append((et,f'%{100*tp:.0f}',f'%{100*sl:.0f}' if sl else 'yok',len(q),100*q[:,1].mean(),w.mean() if len(w) else 0,q[:,0].min(),q[:,0].mean(),q[:,0].mean()-.2,g.mean(),g.mean()/g.std()*len(g)**.5))
    print(pd.DataFrame(X,columns=['çıkış','kâr al','stop','n','hedefi gören %','kayıplı ort','en kötü','işlem ort','kaymalı','gün ort','t']).round(2).to_string(index=False))
