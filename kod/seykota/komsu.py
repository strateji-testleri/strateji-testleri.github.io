"""ABD: hayatta kalma yanlılığı kontrolü (aynı evrene göre fark) ve komşu ayarlar."""
import pandas as pd, numpy as np
from multiprocessing import Pool
import sey
E=pd.read_pickle('etf.pkl'); cs=E['Close']['BIL'].pct_change().fillna(0).values; D=pd.read_pickle('abd.pkl').reindex(E.index)
def q(a):
    sy,x,y=a; O,H,L,C=[D[k] for k in('Open','High','Low','Close')]; P=sey.prep(O,H,L,C)
    if sy=='EA': u=C.ewm(span=x,adjust=False).mean()>C.ewm(span=y,adjust=False).mean(); w=C.notna().rolling(y+10,min_periods=1).sum()>=y+10; P['EA']=((u&~u.shift(fill_value=False)&w).values,(~u).values,P['EA'][2])
    else: lo=L.rolling(y).min().shift(); P['SR']=((C>H.rolling(x).max().shift()).values,(C<lo).values,(C-lo).values)
    e,_,_=sey.sim(P,sy,'2008-01-02','2026-12-24',cash=cs,mx=.1); return a,sey.st(e),sey.st(e.loc['2017':])
if __name__=='__main__':
    with Pool(4) as p:
        for a,s,t in p.imap(q,[('EA',10,100),('EA',15,100),('EA',20,200),('EA',30,150),('SR',100,20),('SR',140,40),('SR',200,20),('SR',60,20)]): print(a,'tüm',np.round(s,2),'2017-',np.round(t,2))
