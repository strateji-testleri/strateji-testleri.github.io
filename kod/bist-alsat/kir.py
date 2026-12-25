from portfoy import *
import yfinance as yf
K=dict(hold=60,ex='ema',stop=0)
upv=up.values
V_={'ANA (3-15 gün)':S0,'piyasa filtresi':S0&upv[:,None],'pencere 2-10':sinyal(2,10),'pencere 3-10':sinyal(3,10),'pencere 3-20':sinyal(3,20),'pencere 5-25':sinyal(5,25),
'taramasız: 15 gün zirve kırılımı':((C>H.shift().rolling(15).max())&(r<.09)&LQ).values,'taramasız, hacim 2.3x':((C>H.shift().rolling(15).max())&(r<.09)&LQ&(V>=2.3*V.shift())).values}
def j2(a):
    k,S,kw=a; f=lambda x,y:np.median([sim(S,i0=x,i1=y,seed=s,**{**K,**kw}) for s in range(4)],axis=0); return k,f(i18,i23),f(i23,T)
if __name__=='__main__':
    L_=[(k,S,{}) for k,S in V_.items()]+[('5 pozisyon',S0,dict(N=5)),('15 pozisyon',S0,dict(N=15)),('maliyet %0,2',S0,dict(cost=.002)),('maliyet %1',S0,dict(cost=.01))]
    with Pool(4) as p: 
        for k,a,b in p.map(j2,L_): print(f'{k:32s} 18-22',np.round(a,1),' 23-26',np.round(b,1))
    fx=yf.download('TRY=X',start='2017-12-20',progress=False)['Close']; fx=(fx.iloc[:,0] if hasattr(fx,'columns') else fx).reindex(C.index,method='ffill')
    PPF={2018:17.5,2019:20,2020:10.5,2021:17.5,2022:12,2023:19,2024:49,2025:44,2026:38}
    A=[sim(S0,seed=s,ret=True,**K) for s in range(10)]; q=pd.concat([a[1] for a in A],axis=1); y=lambda x:x.groupby(x.index.year).last().pct_change().fillna(x.groupby(x.index.year).last()/x.iloc[0]-1)*100
    m=q.median(axis=1); t=pd.DataFrame({'strateji':y(m),'en kötü sıra':q.apply(y).min(axis=1),'en iyi sıra':q.apply(y).max(axis=1),'BIST100':y(xu.loc['2018':]),'likit eşit':y(MI.loc['2018':]),'dolar':y(fx.loc['2018':]),'mevduat~':pd.Series(PPF)*.9}); print(t.round(0).astype(int).to_string())
    for ad,i in (('18-22',0),('23-26',1)): 
        S_=[sim(S0,i0=(i18,i23)[i],i1=(i23,T)[i],seed=s,ret=True,**K) for s in range(5)]; tr=np.sort(np.concatenate([np.array(a[2]) for a in S_])); n=len(tr); print(ad,'işlem başı ort %.1f medyan %.1f, en iyi %%5 hariç %.1f, en kötü %%5 %.1f, kazanan ort %.1f kaybeden ort %.1f'%tuple(100*np.array([tr.mean(),np.median(tr),tr[:int(n*.95)].mean(),np.quantile(tr,.05),tr[tr>0].mean(),tr[tr<=0].mean()])))
    print('dolar yıllık 23-26 %.0f, 18-22 %.0f'%(bench(fx,i23,T)[0],bench(fx,i18,i23)[0])); print('24 Aralık sinyalleri',[s[:-3] for s in C.columns[S0[-1]]],'23 Aralık',[s[:-3] for s in C.columns[S0[-2]]],'son 20 gün günde ort',S0[-20:].sum(axis=1).mean())
