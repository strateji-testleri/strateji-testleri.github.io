import contextlib, io
from portfoy import *
import portfoy as PF
upv=up.values; av=lambda n:V.rolling(n).mean(); up40=V.where(r>0,0).rolling(40).sum()/V.where(r<0,0).rolling(40).sum(); obv=(np.sign(r.fillna(0))*V.fillna(0)).cumsum(); g=lambda n:C/C.shift(n)-1
z250=H.rolling(250,min_periods=120).max(); z60=hh(60); rg60=(H.rolling(60).max()/L.rolling(60).min()-1).shift(); calm=(r<.09); e200=C/E200-1; RS=C.div(MI,axis=0); hv=vol.rolling(5).mean()
base_=LQ&calm&(r>0)
A={'A hacim rejimi (KBORU tipi)':base_&(av(20)>=1.5*av(100))&(up40>=1.8)&(g(20)>.05)&(g(20)<.25)&(e200>-.03)&(e200<.15)&(rg60<.6),
'B kuruyan hacim + dönüş (MERCN tipi)':base_&(av(20).shift()<=.75*av(100).shift())&(C<z250*.75)&(C>E20)&(C.shift()<=E20.shift())&(V>=1.5*av(20).shift())&(e200>-.05)&(r>.03),
'C OBV zirvede, fiyat değil':base_&(obv>=obv.rolling(120).max())&(C<H.rolling(120).max()*.95)&(C>E50)&(e200<.2),
'D EMA200 üstüne ilk çıkış':base_&(C>E200)&((C<E200).shift().rolling(40).sum()>=35)&(V>=1.5*av(20).shift())&(E50>E50.shift(10)),
'E dar bant, zirveye yakın, güçlü':base_&(m126.rank(axis=1,pct=True)>.7)&(C>z60*.95)&(vol<=vol.rolling(120).quantile(.3)),
'F endekse göre güç zirvede, fiyat değil':base_&(RS>=RS.rolling(120).max())&(C<z250*.9)&(C>E50)}
def fresh(S,n=20): return S&~(S.shift().rolling(n).max().fillna(0)>0)
A={k:fresh(S.fillna(False)) for k,S in A.items()}
def ev2(S,p,n): F=C.shift(-n)/O.shift(-1)-1; b=F.where(ok).mean(axis=1); x=F.where(S&ok).loc[p]; q=x.stack().dropna(); z=x.sub(b.loc[p],axis=0).stack().dropna(); mx=(H[::-1].rolling(n).max()[::-1].shift(-1)/O.shift(-1)-1).where(S&ok).loc[p].stack().dropna(); return len(q),100*(q.mean()-cost),100*(z.mean()-cost),100*q.median(),100*(mx>=.3).mean()
def jb(a):
    k,S,x,flt=a; PF.e20=(E20 if x==20 else E50).values; s_=S.values&(upv[:,None] if flt else True); f=lambda i,j:np.median([sim(s_,i0=i,i1=j,seed=s,hold=60,ex='ema',stop=0,N=15) for s in range(3)],axis=0); return k,x,flt,f(i18,i23),f(i23,T)
if __name__=='__main__':
    base=pd.DataFrame(True,C.index,C.columns)
    for nm,p in (('18-22',TR),('23-26',TE)): print('rastgele likit hissede 60 günde %30 görme',nm,round(ev2(base&LQ,p,60)[4]))
    print('n, net%, piyasa üstü%, medyan%, vadede %30 görme oranı')
    for k,S in A.items():
        for n in (20,40,60): print(f'{k:40s} {n}g 18-22',np.round(ev2(S,TR,n),1),' 23-26',np.round(ev2(S,TE,n),1))
    for s,a in (('MERCN','2025-06'),('KBORU','2025-06')): print(s,{k[:1]:[str(t.date()) for t in S.index[S[s+'.IS']] if '2025-05-15'<=str(t.date())<='2025-07-15'] for k,S in A.items()})
    print('PORTFÖY 15 poz: yıllık, düşüş, işlem/yıl, işlem net, kazanan, sharpe')
    with Pool(4) as p:
        for k,x,fl,a,b in p.map(jb,[(k,S,x,fl) for k,S in A.items() for x in (20,50) for fl in (0,1)]): print(f"{k:40s} EMA{x} {'filtre' if fl else '      '} 18-22",np.round(a,1),' 23-26',np.round(b,1))
