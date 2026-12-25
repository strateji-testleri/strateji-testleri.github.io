import pandas as pd, numpy as np
t=pd.read_csv('liste.csv'); print('satır',len(t),'yüzde tutarsız',[(r.hisse,round(100*(r.cikis/r.giris-1),1),r.yuzde) for r in t.itertuples() if abs(100*(r.cikis/r.giris-1)-r.yuzde)>.6])
d=pd.read_pickle('../bist-alsat/g.pkl'); R=[]
for r in t.itertuples():
    x=pd.DataFrame({k:d[k][r.hisse+'.IS'] for k in ('Open','High','Low','Close','Volume')}).dropna() if r.hisse+'.IS' in d['Close'] else None
    if x is None or len(x)==0: R.append((r.ay,r.hisse,'VERİ YOK')); continue
    a=x.loc[f'2026-{r.ay:02d}-01':(pd.Timestamp(2026,r.ay,1)+pd.offsets.MonthEnd(1)+pd.Timedelta(days=2))]; e=lambda s:[str(q.date())[5:] for q in s.index[abs(s/r.giris-1)<.0008]]
    ic=[str(q.date())[5:] for q in a.index[(a.Low<=r.giris)&(a.High>=r.giris)]]; kap,ac=e(a.Close),e(a.Open); pk=None
    f=x.loc[a.index[0]:]; H=f.High; hit=H[abs(H/r.cikis-1)<.002]; hc=f.Close[abs(f.Close/r.cikis-1)<.002]; mx=x.loc[f'2026-{r.ay:02d}-01':]; R.append((r.ay,r.hisse,r.giris,'kap:'+','.join(kap),'aç:'+','.join(ac),f'gün içi {len(ic)}: '+(','.join(ic[:6])),r.cikis,'zirve %.2f %s'%(mx.High.max(),mx.High.idxmax().strftime('%d.%m')),'high='+','.join(str(q.date())[5:] for q in hit.index[:2]),'son %.2f'%x.Close.iloc[-1]))
for q in R: print(*q,sep=' | ')
