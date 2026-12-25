"""Saatlik parmak izi + tablodaki satışların gerçekliği."""
import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
n=pd.read_csv('nisan_k.csv',parse_dates=['gun']); t=pd.read_csv('nisan.csv'); n['cikis']=t.cikis/n.kat; n['g']=n.giris/n.kat; s=pd.read_pickle('s.pkl'); O,H,L,C,V=[s[k] for k in('Open','High','Low','Close','Volume')]; C=C.where(C>0); D=C.index.tz_localize(None).normalize()
ilk=[];mae=[];gec=[]
for q in n.itertuples():
    x=q.hisse+'.IS'; j=np.where(D==q.gun)[0]; b=[i for i in j if L[x].iloc[i]*.999<=q.g<=H[x].iloc[i]*1.001]; ilk.append(b)
    if not b: mae.append(np.nan); gec.append(np.nan); continue
    i=b[0]; f=slice(i+1,i+120); ok=np.where((L[x].iloc[f]<=q.cikis*1.001)&(H[x].iloc[f]>=q.cikis*.999))[0]; e=i+1+ok[0] if len(ok) else None; gec.append(None if e is None else (D[e]-D[i]).days); mae.append(100*(L[x].iloc[i+1:(e or i)+1].min()/q.g-1) if e else np.nan)
n['ilk_saat']=[C.index[b[0]].strftime('%H:%M') if b else '-' for b in ilk]; n['mae']=mae; n['gec']=gec; print('fiyatı içeren ilk saatlik bar',n.ilk_saat.value_counts().sort_index().to_dict()); print('girişten satış fiyatına ulaşma (takvim günü)',pd.Series(gec).value_counts(dropna=False).sort_index().to_dict()); w=n[n.yuzde>0]; print('kazananlarda satıştan önce görülen en kötü düşüş: medyan %.1f, -%%3 altına inen %d/%d'%(w.mae.median(),(w.mae<-3.2).sum(),len(w)),w[w.mae<-3.2][['hisse','yuzde','mae','gec']].round(1).values.tolist())
print('tablo ort %.2f medyan %.2f | en iyi 3 hariç %.2f | maliyet sonrası %.2f'%(n.yuzde.mean(),n.yuzde.median(),n.yuzde.sort_values().iloc[:-3].mean(),n.yuzde.mean()-.4)); print(n.groupby('tur').yuzde.agg(['size','mean','median']).round(1).to_string())
# mekanik çıkış: aynı girişler, saatlik barla
def mek(tp,sl,g=5):
    o=[]
    for q,b in zip(n.itertuples(),ilk):
        x=q.hisse+'.IS'
        if not b: continue
        i=b[0]; r=None
        for k in range(i+1,min(i+1+9*g,len(C))):
            if L[x].iloc[k]<=q.g*(1-sl): r=min(O[x].iloc[k],q.g*(1-sl))/q.g-1; break
            if tp and H[x].iloc[k]>=q.g*(1+tp): r=max(O[x].iloc[k],q.g*(1+tp))/q.g-1; break
        if r is None: r=C[x].iloc[min(i+9*g,len(C)-1)]/q.g-1
        o.append(100*(r-.004))
    return np.nanmean(o),100*np.mean(np.array(o)>0)
print('mekanik (kâr al, zarar kes, 5 gün):',{(a,b):tuple(np.round(mek(a,b),1)) for a,b in ((.03,.03),(.05,.03),(.10,.03),(None,.03),(None,.05),(None,.10))})
e=lambda k:C.ewm(span=k,adjust=False,ignore_na=True).mean(); up=lambda a,b:(a>b)&(a.shift()<=b.shift()); mac=e(12)-e(26); ms=mac.ewm(span=9,adjust=False).mean(); d_=C.diff(); rs=100-100/(1+d_.clip(lower=0).ewm(alpha=1/14,adjust=False).mean()/(-d_.clip(upper=0)).ewm(alpha=1/14,adjust=False).mean()); tr=np.maximum(H-L,np.maximum((H-C.shift()).abs(),(L-C.shift()).abs())); atr=tr.ewm(alpha=1/10,adjust=False).mean()
def st_(m):
    a,b=((H+L)/2+m*atr).values,((H+L)/2-m*atr).values; c=C.ffill().values; fu,fd=a.copy(),b.copy(); y=np.zeros(c.shape)
    for t in range(1,len(c)): fu[t]=np.where((a[t]<fu[t-1])|(c[t-1]>fu[t-1])|np.isnan(fu[t-1]),a[t],fu[t-1]); fd[t]=np.where((b[t]>fd[t-1])|(c[t-1]<fd[t-1])|np.isnan(fd[t-1]),b[t],fd[t-1]); y[t]=np.where(c[t]>fu[t-1],1,np.where(c[t]<fd[t-1],-1,y[t-1]))
    return pd.DataFrame(y,C.index,C.columns)
s3=st_(3); s2=st_(2); m=C.rolling(20).mean(); sd=C.rolling(20).std(); w3=lambda z:z.rolling(3).max()>0
EV={'SuperTrend3 yukarı':s3>0,'SuperTrend3 dönüş':w3((s3>0)&(s3.shift()<0)),'SuperTrend2 dönüş':w3((s2>0)&(s2.shift()<0)),'MACD kesişim':w3(up(mac,ms)),'EMA9/21 kesişim':w3(up(e(9),e(21))),'EMA20/50 kesişim':w3(up(e(20),e(50))),'fiyat EMA50 kesişim':w3(up(C,e(50))),'fiyat EMA200 kesişim':w3(up(C,e(200))),'EMA50 üstü':C>e(50),'RSI>50':rs>50,'RSI 50 kesişim':w3(up(rs,rs*0+50)),'RSI 30 kesişim':w3(up(rs,rs*0+30)),'20s zirve':w3(C>H.rolling(20).max().shift()),'45s zirve':w3(C>H.rolling(45).max().shift()),'Bollinger üst':w3(C>m+2*sd),'hacim>3x20s':w3(V>3*V.rolling(20).mean().shift()),'hacim>5x20s':w3(V>5*V.rolling(20).mean().shift())}
dl=(C*V).rolling(180,min_periods=60).sum(); liq=dl.rank(axis=1,ascending=False)<=300
print('saatlik olay: giriş barında (son 3 saat) listede % | aynı saatlerde likit 300 % | t')
for a,z in EV.items():
    z=z.fillna(False); p=[];u=[]
    for q,b in zip(n.itertuples(),ilk):
        if b: p.append(np.mean([z[q.hisse+'.IS'].iloc[i] for i in b])); u.append(np.nanmean([z.iloc[i][liq.iloc[i]].mean() for i in b]))
    p,u=np.array(p),np.array(u); print(f'{a:24s} {100*p.mean():4.0f} {100*u.mean():4.0f}  {(p-u).mean()/((p-u).std()/len(p)**.5):+.1f}')
