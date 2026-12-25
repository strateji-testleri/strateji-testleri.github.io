"""Nisan tablosu: fiyat kontrolü, bölünme katsayısı, satışın ilk görüldüğü gün. -> nisan_k.csv"""
import pandas as pd, numpy as np, yfinance as yf
from concurrent.futures import ThreadPoolExecutor
t=pd.read_csv('nisan.csv'); d=pd.read_pickle('../bist-alsat/g.pkl'); sp=dict(zip(t.hisse.unique(),ThreadPoolExecutor(6).map(lambda h:yf.Ticker(h+'.IS').splits,t.hisse.unique()))); o=[]
print('yüzde tutarsız',[(r.hisse,r.yuzde) for r in t.itertuples() if abs(100*(r.cikis/r.giris-1)-r.yuzde)>.11])
for r in t.itertuples():
    x=r.hisse+'.IS'; g=pd.Timestamp(2026,4,r.gun); s=sp[r.hisse]; k=float(s[s.index.tz_localize(None)>g+pd.Timedelta(days=1)].prod()) if len(s) else 1.; q=pd.DataFrame({c:d[c][x] for c in('Open','High','Low','Close','Volume')}).dropna()
    if not q.Low[g]*.999<=r.giris<=q.High[g]*1.001: q.iloc[:,:4]*=k
    else: k=1.
    i=q.index.get_loc(g); a=q.iloc[i]; uy=a.Low*.999<=r.giris<=a.High*1.001; f=q.iloc[i:i+25]; h=f.index[(f.Low<=r.cikis*1.001)&(f.High>=r.cikis*.999)]; n=q.index.get_loc(h[0])-i if len(h) else None
    o.append((g.date(),r.hisse,r.tur,r.giris,k,uy,100*(r.giris/a.Open-1),100*(r.giris/q.Close.iloc[i-1]-1),100*(r.giris-a.Low)/(a.High-a.Low),100*(a.Close/q.Close.iloc[i-1]-1),100*(q.Close.iloc[i-1]/q.Close.iloc[i-2]-1),a.Volume/q.Volume.iloc[i-20:i].mean(),n,r.yuzde,100*(a.Close/r.giris-1),100*(f.High.max()/r.giris-1)))
o=pd.DataFrame(o,columns='gun hisse tur giris kat uyuyor acilisa onceki_kapanisa gun_ici_konum gun_yuzde onceki_gun_yuzde hacim20 satis_gunu yuzde kapanis_yuzde zirve25'.split()); o.to_csv('nisan_k.csv',index=False); pd.set_option('display.width',250); print(o.round(1).to_string(index=False)); print('uyan',o.uyuyor.sum(),'/',len(o)); print(o[['acilisa','onceki_kapanisa','gun_ici_konum','gun_yuzde','onceki_gun_yuzde','hacim20','yuzde','kapanis_yuzde','zirve25']].describe().round(2).to_string()); print('satış günü',o.satis_gunu.value_counts(dropna=False).to_dict()); print('kazanan %',100*(o.yuzde>0).mean())
