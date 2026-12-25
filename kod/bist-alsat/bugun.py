"""İkinci kırılım stratejisi, günlük durum. Kural: hisse son 3-15 işlem günü içinde hacimli tavan taramasına girmiş;
bugün önceki 15 günün zirvesini aşıyor, artış < %9, likit ilk 200. Piyasa filtresi: likit endeks > EMA50. Çıkış: kapanış < EMA20."""
import os, sys, numpy as np, pandas as pd, yfinance as yf, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); from veri import indir
H_=os.path.dirname(os.path.abspath(__file__)); T=list(pd.read_csv(os.path.join(H_,'..','bist-hacimli-tavan','hisseler.csv')).iloc[:,0])
d=indir(T,period='1y'); C,H,V=d['Close'],d['High'],d['Volume']
if len(sys.argv)>1: C,H,V=[x.loc[:sys.argv[1]] for x in (C,H,V)]
r=C/C.shift(); J=(r<.795)|(r>1.205); f=r.where(J,1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); C,H,V=C*f,H*f,V/f; r=C/C.shift()-1; E=C.ewm(span=20,adjust=False).mean()
LQ=((C*V).rolling(20).median().rank(axis=1,ascending=False)<=200)&(C.notna().rolling(120).sum()>=110); MI=(1+r.where(LQ).mean(axis=1).fillna(0)).cumprod(); up=MI.iloc[-1]>MI.ewm(span=50).mean().iloc[-1]
scan=(C>=H*.9995)&(r>0)&(C>H.rolling(3).max().shift())&(V>=2.3*V.shift())&(C>E); rec=(scan.shift(3).rolling(13).max()>0).iloc[-1]; z=H.shift().rolling(15).max().iloc[-1]; c=C.iloc[-1]; g=r.iloc[-1]; lq=LQ.iloc[-1]
r_=C/C.shift()-1; vo=r_.rolling(20).std(); mom=(C.shift(5)/C.shift(130)-1).rank(axis=1,pct=True); SES=LQ&(r_<.09)&(r_>0)&(mom>.7)&(C>H.rolling(60).max().shift()*.95)&(vo<=vo.rolling(120).quantile(.3)); ses=(SES&~(SES.shift().rolling(20).max().fillna(0)>0)).iloc[-1]; sesiz=(SES.iloc[-6:].any()|(lq&(mom.iloc[-1]>.7)&(c>H.rolling(60).max().shift().iloc[-1]*.95)&(vo.iloc[-1]<=vo.rolling(120).quantile(.3).iloc[-1])))&~ses; E5=C.ewm(span=50,adjust=False).mean().iloc[-1]
al=rec&lq&(c>z)&(g<.09); iz=(scan.shift(1).rolling(14).max()>0).iloc[-1]&lq&(c<=z)&(c>=z*.93)&(c>E.iloc[-1]); gs=scan.iloc[-16:].apply(lambda x:x[x].index[-1].strftime('%d.%m') if x.any() else '')
BT=pd.read_csv(os.path.join(H_,'..','brut_takas.csv')); gn=str(C.index[-1].date()); brut={q.hisse+'.IS' for q in BT.itertuples() if q.baslangic<=gn<=q.bitis}; bm=pd.Series([k in brut for k in C.columns],C.columns); elenen=[k[:-3] for k in C.columns[bm&(al|iz|ses|sesiz)]]; al,iz,ses,sesiz=[m&~bm for m in (al,iz,ses,sesiz)]
X=pd.DataFrame({'fiyat':c,'bugün %':100*g,'kırılım seviyesi':z,'uzaklık %':100*(z/c-1),'EMA20 (çıkış)':E.iloc[-1],'taramaya giriş':gs,'EMA50 (çıkış)':E5,'6 ay %':100*(c/C.iloc[-126]-1)}); X.index=X.index.str.replace('.IS','')
print(f"{C.index[-1].date()} verisi · piyasa filtresi: {'AÇIK (alış serbest)' if up else 'KAPALI (yeni alış yok)'} · likit endeks/EMA50 {100*(MI.iloc[-1]/MI.ewm(span=50).mean().iloc[-1]-1):+.1f}%")
for ad,m in (('AL SİNYALİ',al),('İZLEME (kırılıma %7den yakın)',iz)): m.index=X.index; print(f'\n{ad}: {int(m.sum())}'); print(X[m].round(2).sort_values('uzaklık %').to_string()) if m.any() else None
for ad,m in (('SESSİZ GÜÇ - YENİ SİNYAL (çıkış EMA50)',ses),('SESSİZ GÜÇ - sıkışması sürenler (izleme)',sesiz)):
    m.index=X.index; print(f'\n{ad}: {int(m.sum())}'); print(X.loc[m,['fiyat','bugün %','6 ay %','EMA50 (çıkış)']].round(2).to_string()) if m.any() else None
print('\nBRÜT TAKAS nedeniyle elenen:',', '.join(elenen) or '-')
P=pd.read_csv(os.path.join(H_,'pozisyon.csv'))
if len(P): print('\nELDEKİLER'); [print(f"{p.hisse}: {X.fiyat[p.hisse]:.2f} ({100*(X.fiyat[p.hisse]/p.alis_fiyati-1):+.1f}%) EMA20 {X['EMA20 (çıkış)'][p.hisse]:.2f} -> {'SAT' if X.fiyat[p.hisse]<X['EMA20 (çıkış)'][p.hisse] else 'TUT'}") for p in P.itertuples()]
