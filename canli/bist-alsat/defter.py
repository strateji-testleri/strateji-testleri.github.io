"""İkinci kırılım stratejisi: kâğıt üzerinde üç defter (tum = bütün sinyaller, filtreli = yalnız piyasa kuralı açıkken).
Üçüncü defter birlesik = ikinci kırılım + sessiz güç sinyalleri, çıkış EMA50.
Kapanıştan sonra (18:40+) çalışır, işlenmemiş günleri sırayla işler. Alış ve satış o günün kapanışından, yön başı %0,2 maliyet."""
import os, sys, json, numpy as np, pandas as pd, yfinance as yf, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','kod')); from veri import indir
H_=os.path.dirname(os.path.abspath(__file__)); D=os.environ.get('DEFTER',H_); DF=os.path.join(D,'durum.json'); N=20; COST=.002; BAS=os.environ.get('BASLANGIC','2026-12-25')
T=list(pd.read_csv(os.path.join(H_,'..','..','kod','bist-hacimli-tavan','hisseler.csv')).iloc[:,0])
d=indir(T,period='1y'); now=pd.Timestamp.now(tz='Europe/Istanbul'); bit=[t for t in d.index if t.date()<now.date() or now.hour*60+now.minute>=18*60+30]; d=d.loc[bit]; RC=d['Close']
if RC.iloc[-1].notna().sum()<500: sys.exit('Veri eksik (500 hisseden az); defter işlenmedi.')
C,H,V=d['Close'],d['High'],d['Volume']; rr=C/C.shift(); J=(rr<.795)|(rr>1.205); f=rr.where(J,1.).fillna(1.)[::-1].cumprod()[::-1].shift(-1).fillna(1.); C,H,V=C*f,H*f,V/f; r=C/C.shift()-1; E=C.ewm(span=20,adjust=False).mean(); TL=(C*V).rolling(20).median()
LQ=(TL.rank(axis=1,ascending=False)<=200)&(C.notna().rolling(120).sum()>=110); MI=(1+r.where(LQ).mean(axis=1).fillna(0)).cumprod(); UP=MI>MI.ewm(span=50).mean()
scan=(C>=H*.9995)&(r>0)&(C>H.rolling(3).max().shift())&(V>=2.3*V.shift())&(C>E); AL=(scan.shift(3).rolling(13).max()>0)&LQ&(C>H.shift().rolling(15).max())&(r<.09)&~J
E5=C.ewm(span=50,adjust=False).mean(); vo=r.rolling(20).std(); SES=LQ&(r<.09)&(r>0)&((C.shift(5)/C.shift(130)-1).rank(axis=1,pct=True)>.7)&(C>H.rolling(60).max().shift()*.95)&(vo<=vo.rolling(120).quantile(.3)); SES=SES&~(SES.shift().rolling(20).max().fillna(0)>0)&~J
BT=pd.read_csv(os.path.join(H_,'..','..','kod','brut_takas.csv'),parse_dates=['baslangic','bitis'])   # 25 Aralık 2026: brüt takastaki hisse alınmaz (kullanıcı isteği)
for q in BT.itertuples():
    k=q.hisse+'.IS'
    if k in C: w=(C.index>=q.baslangic)&(C.index<=q.bitis); AL.loc[w,k]=False; SES.loc[w,k]=False
st=json.load(open(DF)) if os.path.exists(DF) else {'son':None,'defter':{k:{'nakit':10000.0,'poz':{}} for k in ('tum','filtreli','birlesik')}}
isl=[];gun=[]; son=st['son']; days=[t for t in C.index if t>=pd.Timestamp(BAS) and (son is None or t>pd.Timestamp(son))]
for t in days:
    g=str(t.date()); px=RC.loc[t]
    for ad,b in st['defter'].items():
        P=b['poz']
        for s in list(P):
            q=P[s]; k=s+'.IS'
            if J.at[t,k]: q['adet']/=rr.at[t,k]; q['alis']*=rr.at[t,k]                 # bölünme düzeltmesi
            if px[k]>0: q['son']=float(px[k]); q['gun']+=1
            if px[k]>0 and (C.at[t,k]<(E5 if ad=='birlesik' else E).at[t,k] or q['gun']>=60) and r.at[t,k]>-.095:   # tabanda satılamaz
                b['nakit']+=q['adet']*q['son']*(1-COST); isl.append([g,ad,s,'SAT',round(q['son'],2),round(q['adet'],2),round(100*(q['son']*(1-COST)/(q['alis']*(1+COST))-1),2)]); del P[s]
        val=b['nakit']+sum(q['adet']*q['son'] for q in P.values())
        if ad!='filtreli' or UP[t]:
            for k in TL.loc[t][(AL|SES).loc[t] if ad=='birlesik' else AL.loc[t]].sort_values(ascending=False).index:           # çok sinyal varsa hacmi yüksek olan önce
                s=k[:-3]; 
                if len(P)>=N or s in P: continue
                a=int(min(val/N,b['nakit'])/(px[k]*(1+COST)))
                if a<1: isl.append([g,ad,s,'ALINAMADI',round(float(px[k]),2),0,'']); continue
                b['nakit']-=a*px[k]*(1+COST); P[s]={'adet':a,'alis':float(px[k]),'son':float(px[k]),'gun':0,'tarih':g}; isl.append([g,ad,s,'AL',round(float(px[k]),2),a,''])
        gun.append([g,ad,round(float(b['nakit']+sum(q['adet']*q['son'] for q in P.values())),2),len(P),'ACIK' if UP[t] else 'KAPALI',round(float(MI[t]),5)])
    st['son']=g
for ad,rows,cols in (('islemler.csv',isl,'tarih,defter,hisse,yon,fiyat,adet,kar_yuzde'),('gunluk.csv',gun,'tarih,defter,deger_tl,pozisyon,filtre,likit_endeks')):
    p=os.path.join(D,ad); pd.DataFrame(rows,columns=cols.split(',')).to_csv(p,mode='a',header=not os.path.exists(p),index=False)
json.dump(st,open(DF,'w'),indent=1,ensure_ascii=False)
print(f"işlenen gün {len(days)} · son {st['son']}"); [print(' ',*x) for x in isl[-40:]]
for ad,b in st['defter'].items():
    print(f"{ad}: {b['nakit']+sum(q['adet']*q['son'] for q in b['poz'].values()):,.0f} TL · {len(b['poz'])} pozisyon · nakit {b['nakit']:,.0f}"); [print(f"   {s} {q['adet']:g} adet, alış {q['alis']:.2f}, son {q['son']:.2f} ({100*(q['son']/q['alis']-1):+.1f}%), çıkış {(E5 if ad=='birlesik' else E)[s+'.IS'].iloc[-1]:.2f}") for s,q in b['poz'].items()]
