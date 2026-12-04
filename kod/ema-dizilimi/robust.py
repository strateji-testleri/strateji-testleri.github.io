import pickle,numpy as np,pandas as pd, bt
data=pickle.load(open('data.pkl','rb')); K=data['Kripto']
def show(tag,dd,ppy,st=None,end=None):
    if end: dd={k:v[v.index<end] for k,v in dd.items() if (v.index<end).sum()>400}
    r,ps,pb,tr=bt.universe(dd,'A',ppy,st)
    print(f"{tag:28s} n={r['n']:4d} avgR={r['avgR']:+.2f} ex5={r['top5']:+6.0f} beat={r['beat']}/{r['N']} port={r['port'][0]:+.0%} dd={r['port'][2]:.0%} | BH={r['bh'][0]:+.0%} dd={r['bh'][2]:.0%}")
print('--- dönem bölme')
show('Kripto 2018-2021',K,365,None,'2022-01-01')
show('Kripto 2022-2026',K,365,'2022-01-01')
show('BTC 2018-2021',{'b':K['BTC-USD']},365,None,'2022-01-01')
show('BTC 2022-2026',{'b':K['BTC-USD']},365,'2022-01-01')
show('BTC 2019-2026',{'b':K['BTC-USD']},365,'2019-01-01')
show('ABD 2016-2020',data['ABD'],252,'2016-01-01','2021-01-01')
show('ABD 2021-2026',data['ABD'],252,'2021-01-01')
print('--- EMA sapması: alternatif filtreler (Kripto 1G, BTC, ABD)')
orig=bt.ind
def mk(kind):
    def f(d):
        c=d.Close; e=lambda p:c.ewm(span=p,adjust=False).mean()
        tr=pd.concat([d.High-d.Low,(d.High-c.shift()).abs(),(d.Low-c.shift()).abs()],axis=1).max(axis=1)
        atr=tr.ewm(alpha=1/14,adjust=False).mean().values
        if kind=='fiyat>55': s=c>e(55); return s.values,(~s).values,atr
        if kind=='21>55': s=e(21)>e(55); return s.values,(~s).values,atr
        if kind=='fiyat>200SMA': m=c.rolling(200).mean(); s=c>m; return s.values,(~s).values,atr
        if kind.startswith('x'):
            ps=[int(x) for x in kind[1:].split('/')]; es=[e(p) for p in ps]
            lo=np.minimum.reduce([x.values for x in es[:-1]]); hi=np.maximum.reduce([x.values for x in es[:-1]])
            return es[-1].values<lo, es[-1].values>hi, atr
    return f
for kind in ['x8/13/21/55','x5/10/20/50','x10/20/30/100','x8/13/21/34','fiyat>55','21>55','fiyat>200SMA']:
    bt.ind=mk(kind)
    for nm,dd,ppy,st in [('Kripto',K,365,None),('BTC',{'b':K['BTC-USD']},365,None),('ABD',data['ABD'],252,'2016-01-01')]:
        show(f'{kind} {nm}',dd,ppy,st)
bt.ind=orig
