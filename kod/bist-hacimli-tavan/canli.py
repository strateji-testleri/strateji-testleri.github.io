"""Kapanıştan önce (17:40) o günün taraması. Yahoo BIST verisi ~15 dk gecikmelidir.
Kural tarama.py ile aynı; hacim o ana kadarki hacimdir. Çıktı: tavandakiler, tavan altındakiler, sınırdakiler."""
import os, sys, numpy as np, pandas as pd, yfinance as yf
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from veri import indir
H_=os.path.dirname(os.path.abspath(__file__)); K=pd.read_csv(os.path.join(H_,'hisseler.csv'),index_col=0).lot
now=pd.Timestamp.now(tz='Europe/Istanbul'); d=indir(K.index,period='6mo')
C,H,V=d['Close'],d['High'],d['Volume']
if C.index[-1].date()!=now.date(): sys.exit(f'{now:%d.%m %H:%M}: bugünün verisi yok (tatil ya da veri gecikmesi). Son gün {C.index[-1].date()}')
raw=C.iloc[-2].copy(); r=C/C.shift(); k=r.where((r<.885)|(r>1.115),1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); C,H,V=C*k,H*k,V/k
c,p=C.iloc[-1],C.iloc[-2]; a=100*(c/p-1); E=C.ewm(span=20,adjust=False).mean().iloc[-1]; hk=V.iloc[-1]/V.iloc[-2]; tl=c*V.iloc[-1]/1e6; hi=H.iloc[-1]
tick=pd.cut(raw,[0,20,50,100,250,500,1000,2500,1e9],labels=[.01,.02,.05,.1,.25,.5,1,2.5],right=False).astype(float); tavan=np.floor(raw*1.1/tick+1e-6)*tick
m=(a>0)&(a<=11)&(c>H.iloc[-4:-1].max())&(c>E)&(tl>=5.3)&((c*K.reindex(c.index)).fillna(9e9)>=6e8)&(C.notna().sum()>=20)
T=pd.DataFrame({'fiyat':c,'artış %':a,'hacim/dün':hk,'hacim mn TL':tl,'tavan':tavan}).round(2); T.index=T.index.str.replace('.IS',''); m.index=T.index; z=pd.Series((c>=hi*.9995).values,T.index); hk.index=T.index; y=pd.Series((c>=hi*.99).values,T.index); t=pd.Series((c>=tavan-1e-6).values,T.index)
BT=pd.read_csv(os.path.join(H_,'..','brut_takas.csv')); gn=str(now.date()); T['brüt takas']=['EVET' if any(q.hisse==h and q.baslangic<=gn<=q.bitis for q in BT.itertuples()) else '' for h in T.index]
print(f"{now:%d.%m.%Y %H:%M} (veri ~15 dk geriden) · fiyatı olan hisse {int(c.notna().sum())}")
for ad,s in (('TAVANDA',m&z&t&(hk>=2.3)),('ZİRVEDE, TAVAN ALTI',m&z&~t&(hk>=2.3)),('SINIRDA (zirveye %1 yakın ya da hacim 1,8-2,3 kat)',m&y&(a>=4)&(hk>=1.8)&~(z&(hk>=2.3)))):
    print(f'\n{ad}: {int(s.sum())}'); 
    if s.any(): print(T[s].sort_values('artış %',ascending=False).to_string())
