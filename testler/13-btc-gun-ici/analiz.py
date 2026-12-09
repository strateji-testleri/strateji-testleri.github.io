# Test 13 analizleri. Önce: python3 indir.py && python3 btc_gun_ici.py (tarama.pkl). USDTRY için ../12-dunya-kripto/usdtry.csv gerekir.
# 1) paylaşım penceresi ve 2019-26 özeti
import pickle, pandas as pd, numpy as np
GUN, ISLEM = pickle.load(open("tarama.pkl", "rb"))
def pf(t): g=t[t>0].sum(); b=-t[t<0].sum(); return g/b if b>0 else np.inf
def olcu(eq, a="2019-01-01", b="2027-01-01"):
    e=eq[(eq.index>=a)&(eq.index<b)]; e=e/e.iloc[0]
    me=e.resample("ME").last(); m=me.pct_change(); m.iloc[0]=me.iloc[0]-1
    top=e.iloc[-1]-1; return dict(aylik=((1+top)**(1/len(m))-1)*100 if top>-1 else -100, ay6=(m>=0.06).mean()*100, ay_eksi=(m<0).mean()*100, maxdd=(e/e.cummax()-1).min()*100, kotu_ay=m.min()*100)
A,B=pd.Timestamp("2026-11-23"),pd.Timestamp("2026-12-04 07:00")
rows=[]
for k,t in ISLEM.items():
    w=t[(t.index>=A)&(t.index<B)]
    r=dict(tf=k[0],sinyal=k[1],tp=k[2],sl=k[3],p_islem=len(w),p_isabet=(w>0).mean()*100 if len(w) else 0,p_pf=pf(w) if len(w) else 0,p_getiri=(np.prod(1+w)-1)*100,
           islem_8y=len(t),isabet_8y=(t>0).mean()*100,pf_8y=pf(t))
    r.update(olcu(GUN[k])); rows.append(r)
R=pd.DataFrame(rows); R.to_pickle("ozet.pkl")
pd.set_option("display.width",250)
P=R[(R.p_islem>=12)&(R.p_isabet>=75)&(R.p_pf>=5)].sort_values("p_getiri",ascending=False)
print("Paylaşım penceresinde (23.11-04.12) ≥12 işlem, ≥%75 isabet, PF≥5:",len(P),"/",len(R))
print(P.head(15).round(1).to_string(index=False))
print("\nBu sistemlerin 2019-26 aylık getirisi: medyan %.1f, en iyi %.1f; DD medyan %.0f"%(P.aylik.median(),P.aylik.max(),P.maxdd.median()))
print("\nTüm 1425 sistem, 2019-26 aylık getiri dağılımı:",R.aylik.describe().round(1).to_dict())
print("\nEn iyi 15 (2019-26, geriye dönük):"); print(R.sort_values("aylik",ascending=False).head(15).round(1).to_string(index=False))
print("\nmaxdd>=-30 içinde en iyi 10:"); print(R[R.maxdd>=-30].sort_values("aylik",ascending=False).head(10).round(1).to_string(index=False))

# 2) ileri test (çeyreklik yeniden seçim) ve TL karşılığı
pd.set_option("display.width",250)
print(R.sort_values("aylik",ascending=False).head(8)[["tf","sinyal","tp","sl","islem_8y","isabet_8y","pf_8y","aylik","ay6","maxdd","kotu_ay"]].round(3).to_string(index=False))
K=list(GUN); E=pd.DataFrame({i:GUN[k] for i,k in enumerate(K)}).ffill()
U=pd.read_csv("../12-dunya-kripto/usdtry.csv",index_col=0,parse_dates=True).iloc[:,0].reindex(E.index).ffill().bfill()
def olcu(e):
    e=e/e.iloc[0]; me=e.resample("ME").last(); m=me.pct_change(); m.iloc[0]=me.iloc[0]-1; top=e.iloc[-1]-1
    return dict(aylik=((1+top)**(1/len(m))-1)*100 if top>-1 else -100, ay6=(m>=0.06).mean()*100, ay_eksi=(m<0).mean()*100, maxdd=(e/e.cummax()-1).min()*100, kotu_ay=m.min()*100)
qs=pd.date_range("2020-01-01","2027-01-01",freq="QS")
for kural in ("getiri","getiri, DD>=-20","getiri/DD"):
  for top in (1,5):
    parca=[]; secim=[]
    for a,b in zip(qs[:-1],qs[1:]):
        g=E[(E.index>=a-pd.DateOffset(months=12))&(E.index<a)]
        ret=g.iloc[-1]/g.iloc[0]-1; dd=(g/g.cummax()-1).min()
        if kural=="getiri": sk=ret
        elif kural=="getiri, DD>=-20": sk=ret.where(dd>=-0.20,-9)
        else: sk=ret/(-dd+0.05)
        best=sk.sort_values(ascending=False).index[:top]
        h=E.loc[(E.index>=a)&(E.index<b),best]; h=h/E.loc[E.index<a,best].iloc[-1]; parca.append(h.mean(axis=1)); secim.append(K[best[0]])
    s=pd.concat(parca); eq=s.copy(); 
    # zincirleme
    out=[];v=1.0
    for p in parca: out.append(p*v); v=(p*v).iloc[-1]
    eq=pd.concat(out); tl=eq*U.reindex(eq.index)/U.reindex(eq.index).iloc[0]
    o=olcu(eq); ot=olcu(tl)
    print(f"İleri test seçim={kural:18s} en iyi {top}: USD aylık {o['aylik']:.1f}% DD {o['maxdd']:.0f}% %6+ay {o['ay6']:.0f}% en kötü ay {o['kotu_ay']:.0f}% | TL aylık {ot['aylik']:.1f}% DD {ot['maxdd']:.0f}%  son seçim: {secim[-1][:2]}")
b=E[R.sort_values("aylik").index[-1]]; b=b[b.index>="2020-01-01"]; print("Geriye dönük en iyi (2020-26):",olcu(b))
btc=pd.read_pickle("btc5m.pkl").Close.resample("D").last(); btc=btc[btc.index>="2020-01-01"]; print("BTC al-tut 2020-26 USD:",{k:round(v,1) for k,v in olcu(btc).items()})
print("USD nakit (TL bazında):",{k:round(v,1) for k,v in olcu(U[U.index>="2020-01-01"]).items()})
