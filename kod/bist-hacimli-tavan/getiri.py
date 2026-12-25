"""Grup listesindeki hisseler, ertesi sabah açılıştan alınsa ne olurdu? Fazla verilenlerle ve piyasayla karşılaştırma. Önce ayirt.py çalışmalı."""
import os,sys,numpy as np,pandas as pd
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from veri import indir
D=os.path.dirname(os.path.abspath(__file__)); R=pd.read_pickle(os.environ.get('CIKTI','/tmp/ayirt.pkl'))
d=indir(pd.read_csv(D+'/hisseler.csv').iloc[:,0],start='2026-05-01'); O,C,V=d['Open'],d['Close'],d['Volume']
r=C/C.shift(); k=r.where((r<.885)|(r>1.115),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); O,C,V=O*k,C*k,V/k; LQ=(C*V).rolling(20).median().rank(axis=1,ascending=False)<=200
P={}
for i,x in R.iterrows():
    j=C.index.get_loc(pd.Timestamp(x.gun)); s=x.h+'.IS'
    for n in(1,2,5,10):
        if j+n<len(C): R.loc[i,f'g{n}']=100*(C[s].iloc[j+n]/O[s].iloc[j+1]-1); w=LQ.iloc[j]; m=100*(C.loc[:,w].iloc[j+n]/O.loc[:,w].iloc[j+1]-1).mean(); R.loc[i,f'f{n}']=R.loc[i,f'g{n}']-m
    if j+1<len(C): R.loc[i,'acilis']=100*(O[s].iloc[j+1]/C[s].iloc[j]-1)
print('açılış sıçraması',R.groupby('y').acilis.mean().round(1).to_dict())
for ad,q in (('GERÇEK (grup listesi)',R[R.y==1]),('FAZLA',R[R.y==0])):
    for n in(1,2,5,10):
        a=q.dropna(subset=[f'g{n}']); G=a.groupby('gun')[f'f{n}'].mean(); print(f"{ad:22s} {n:2d}. gün kapanışı: ort {a[f'g{n}'].mean():+.1f}% medyan {a[f'g{n}'].median():+.1f}% artıda %{100*(a[f'g{n}']>0).mean():.0f} | piyasaya göre {a[f'f{n}'].mean():+.1f}% (gün ort {G.mean():+.1f}, t {G.mean()/G.std()*len(G)**.5:+.1f}) | {len(a)} hisse {len(G)} gün")
