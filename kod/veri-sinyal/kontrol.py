"""Kural 1 (patlama + dinlenme): komşu ayarlar, rastgele kıyas (aynı piyasa kuralı), 'patlamasız dinlenme' placebo ve ikinci kırılım."""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): from sade import *
def k1(gun=(2,10),hac=.7,uz=.9,pat_=pat): return (son(pat_,*gun)&(V<hac*a20)&(r.abs()<.03)&ust&(C>uz*h10)).fillna(False).astype(bool)&LQ
rng=np.random.default_rng(5); yok=(C>0)&~son(pat,0,10); T_=len(C)
Q={'KURAL 1':k1(),'gün 2-15':k1((2,15)),'gün 3-8':k1((3,8)),'hacim<0,6':k1(hac=.6),'hacim<0,85':k1(hac=.85),'zirveye %5':k1(uz=.95),'zirveye %15':k1(uz=.85),'yalnız tavan patlaması':k1(pat_=(r>=.09)),
 'PLACEBO patlama yok, gerisi aynı':(yok&(V<.7*a20)&(r.abs()<.03)&ust&(C>.9*h10)).fillna(False).astype(bool)&LQ,'RASTGELE likit 200':LQ&(rng.random(LQ.shape)<.06),'RASTGELE + EMA20/50 üstü':LQ&ust&(rng.random(LQ.shape)<.12),'İKİNCİ KIRILIM (elimizdeki)':pd.DataFrame(pf.S0,C.index,C.columns)}
def jj(t): k,f_=t; S=Q[k].values&(up.values[:,None] if f_ else True); kw=dict(hold=60,ex='ema') if 'KIRILIM' in k else dict(hold=20); g=lambda i,j:np.median([pf.sim(S,i0=i,i1=j,seed=s,stop=0,N=20,**kw) for s in range(3)],axis=0); return t,g(iy[0],iy[1]),g(iy[1],T_)
if __name__=='__main__':
    print('piyasa kuralı açık: yıllık, düşüş, işlem/yıl, net, kazanan, sharpe')
    with Pool(4) as p:
        for t,b,c in p.imap(jj,[(k,1) for k in Q]): print(f'{t[0]:36s} 18-22',np.round(b,1),' 23-26',np.round(c,1))
    s=Q['KURAL 1']; print('24 Aralık sinyali:',[x[:-3] for x in C.columns[s.iloc[-1]]],'| son 5 gün',{str(g.date()):[x[:-3] for x in C.columns[s.loc[g]]] for g in C.index[-6:-1]})
