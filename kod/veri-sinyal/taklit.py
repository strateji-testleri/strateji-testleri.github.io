"""Kanalı taklit modeli: bütün tarihli sinyallerden (Oca-Haz 2026) önceki kapanış özellikleriyle lojistik puan; 2018-25'te tamamen örnek dışı portföy."""
import sys,contextlib,io,os; h=os.getcwd(); os.chdir('../bist-alsat'); sys.path.insert(0,'.')
with contextlib.redirect_stdout(io.StringIO()): exec(open('oz.py').read()); import portfoy as pf
os.chdir(h); from sklearn.linear_model import LogisticRegression; from sklearn.model_selection import GroupKFold; from sklearn.metrics import roc_auc_score; from multiprocessing import Pool
F2={a:FX[a] for a in FX if a not in('tarama','fiyat')}; F2.update({'max10':r.rolling(10).max(),'vol':vol,'burst':V.rolling(10).max()/V.rolling(60).mean(),'aralik':(H-L)/C,'yas':C.notna().cumsum(),'g3':C/C.shift(3)-1,'g5':C/C.shift(5)-1,'fiyat':C})
L3=(lq.rank(axis=1,ascending=False)<=300)&(C.notna().rolling(60).sum()>=55); names=list(F2); X=np.stack([F2[k].where(L3).rank(axis=1,pct=True).fillna(.5).values-.5 for k in names],2); X=np.concatenate([X,X[:,:,:]**2],2)
z=[pd.read_csv('nisan_k.csv',parse_dates=['gun'])[['gun','hisse']]]; k=pd.read_csv('kesin_tarihli.csv'); k=k[~k.tarih.str.contains(r'\?')]; k['gun']=pd.to_datetime(k.tarih); z.append(k[['gun','hisse']]); q=pd.read_csv('gunlu.csv',parse_dates=['gun']); q=q[q.maliyet<=1]; z.append(q[['gun','hisse']]); a=pd.concat(z).drop_duplicates(); col={c:i for i,c in enumerate(C.columns)}
Ym=np.zeros(C.shape,bool); 
for g,x in zip(a.gun,a.hisse): Ym[C.index.get_loc(g)-1,col[x+'.IS']]=True
gun=np.where(Ym.any(1))[0]; l3=L3.values; xs=np.concatenate([X[t][l3[t]] for t in gun]); ys=np.concatenate([Ym[t][l3[t]] for t in gun]); gr=np.concatenate([np.full(l3[t].sum(),t) for t in gun]); print('sinyal',len(a),'likit 300 içinde',ys.sum(),'gün',len(gun))
mk=lambda:LogisticRegression(C=.05,class_weight='balanced',max_iter=2000); oof=np.zeros(len(ys))
for tr,te in GroupKFold(8).split(xs,ys,gr): oof[te]=mk().fit(xs[tr],ys[tr]).decision_function(xs[te])
rk=pd.Series(oof).groupby(gr).rank(ascending=False).values; print('görmediği günlerde AUC %.2f'%roc_auc_score(ys,oof),'| gerçek sinyalin ilk 10a girme oranı %%%.0f (şans %%%.0f), ilk 30: %%%.0f (şans %%%.0f)'%(100*(rk[ys]<=10).mean(),100*10/300,100*(rk[ys]<=30).mean(),10))
m=mk().fit(xs,ys); w=pd.Series(m.coef_[0],names+[n+'²' for n in names]).sort_values(key=abs,ascending=False); print(w.head(12).round(2).to_dict()); sc=np.where(l3,(X@m.coef_[0]),-np.inf); top=lambda n:(-sc).argsort(1).argsort(1)<n; iy=[C.index.searchsorted(pd.Timestamp(x)) for x in ('2018-01-01','2023-01-01','2026-01-01')]
mid=np.argsort(np.argsort(-sc,1),1); rng=np.random.default_rng(0)
SG={'model ilk 5':top(5),'model ilk 15':top(15),'likit 300 rastgele':l3&(rng.random(l3.shape)<.05),'model ilk 15 + piyasa kuralı':top(15)&up.values[:,None]}; SG={k:v&l3 for k,v in SG.items()}
def jb(t): k,hd,st=t; f=lambda i,j:np.median([pf.sim(SG[k],i0=i,i1=j,seed=s,hold=hd,stop=st,N=20) for s in range(3)],axis=0); return t,f(iy[0],iy[1]),f(iy[1],iy[2]),f(iy[2],len(C))
if __name__=='__main__':
    print('yıllık, düşüş, işlem/yıl, işlem net %, kazanan, sharpe'); 
    with Pool(4) as p:
        for t,b,c,d_ in p.imap(jb,[(k,hd,st) for k in SG for hd,st in ((20,0),(20,.10),(5,0))]): print(f'{str(t):48s} 18-22',np.round(b,1),'23-25',np.round(c,1),'2026',np.round(d_[:2],0))
    bn=lambda i,j:tuple(np.round(pf.bench(pf.xu,i,j),1)); print('BIST100',bn(iy[0],iy[1]),bn(iy[1],iy[2]),bn(iy[2],len(C)),'likit',*[tuple(np.round(pf.bench(MI,i,j),1)) for i,j in ((iy[0],iy[1]),(iy[1],iy[2]),(iy[2],len(C)))])
