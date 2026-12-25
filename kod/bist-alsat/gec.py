from portfoy import *
S=pd.DataFrame(S0,C.index,C.columns)&~near&UP; g_=(O.shift(-1)/C-1).where(S); 
for ad,p in (('18-22',TR),('23-26',TE)): x=g_.loc[p].stack().dropna(); print(ad,'kapanıştan ertesi açılışa ort %+.2f medyan %+.2f n=%d, tavandan açılan %%%.0f'%(100*x.mean(),100*x.median(),len(x),100*(x>.09).mean()))
f=lambda **k:np.round(np.median([sim(S0&up.values[:,None],seed=s,hold=60,ex='ema',**k) for s in range(4)],axis=0),1)
print('filtreli, tüm dönem 10 poz',f(N=10),'15 poz',f(N=15),'20 poz',f(N=20)); m=S.loc['2018':].sum(axis=1); print('filtreli sinyal yılda',round(m.sum()/9),'filtre açık gün oranı',round(up.loc['2018':].mean(),2))
