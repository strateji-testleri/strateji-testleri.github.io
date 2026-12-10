# ABD hisse momentumu (Test 14) ve dünya ETF momentumu (Test 12) – SANAL (kağıt üzerinde) ileri test defteri
# Her işlem günü kapanıştan sonra çalıştırın:  pip install yfinance pandas tabulate ; python3 sanal_momentum.py
# Başlangıçtan bugüne kadar iki portföyü AYNI kurallarla yeniden hesaplar (durum dosyası yok), sonra
# durum.md, islemler.csv, gunluk.csv ve hedef_portfoy.csv dosyalarını yazar.
import os, warnings
import numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings("ignore")
KLASOR = os.path.dirname(os.path.abspath(__file__))

# ---- Ayarlar ----
BASLANGIC = "2026-12-09"   # ilk portföy Kasım sonu sinyaliyle, bu tarihten sonraki ilk işlem günü kapanışında kurulur
SERMAYE = 100_000.0        # her defter için TL
FAIZ = {2025: .43, 2026: .35, 2027: .35}   # TL para piyasası yıllık (x 0,9 net); 2026 sonrası VARSAYIM, kendi fon getirinizi yazın
NET = 0.9
ABD = dict(ad="ABD 12-1 momentum, en iyi 10", adet=10, maliyet=0.002,
           evren="""AAPL MSFT AMZN GOOGL META BRK-B JNJ JPM XOM V WMT BAC PG UNH VZ T INTC CVX PFE CSCO HD MRK KO WFC BA DIS PEP CMCSA MA ORCL C ABT MCD NFLX ABBV NKE ADBE AMGN PM IBM MDT HON UNP TXN CRM AVGO LLY ACN MMM PYPL NVDA COST TMO NEE RTX GILD SBUX BMY CVS LOW USB AXP MO BKNG CAT CHTR GS UPS QCOM COP DHR ELV MDLZ BLK LMT CI SPG MS GE DUK SO BIIB EXC KHC F GM MET AIG FDX OXY EMR GD ALL KMI SLB TGT COF CL HAL EOG""".split())
DUNYA = dict(ad="Dünya ETF momentumu, en iyi 2 + nakit filtresi", adet=2, maliyet=0.0025,
             evren="SPY EFA EEM GLD TLT DBC XU030.IS".split())

def indir():
    t = ABD["evren"] + DUNYA["evren"] + ["TRY=X"]
    bas = (pd.Timestamp(BASLANGIC) - pd.DateOffset(months=15)).strftime("%Y-%m-%d")
    d = yf.download(sorted(set(t)), start=bas, auto_adjust=True, progress=False)["Close"]
    d.index = pd.to_datetime(d.index).tz_localize(None)
    gun = pd.bdate_range(d.index[0], d.index[-1])
    d = d.reindex(gun).ffill()
    son = d.index[-1]
    return d, son

def nakit_endeksi(idx):
    r = [FAIZ.get(g.year, 0.35) * NET * (idx[i] - idx[i - 1]).days / 365 if i else 0 for i, g in enumerate(idx)]
    return pd.Series(np.cumprod(1 + np.array(r)), index=idx)

def ay_sonlari(idx):
    s = idx.to_series(); return list(s.groupby(idx.to_period("M")).max().values)

def secim(kural, PT, PU, N, t, ay):
    """t: sinyal günü (ay sonu). ABD: son ay hariç 12 ay (USD); Dünya: 12 ay (TL), nakitten iyi olanlar."""
    i = [pd.Timestamp(a) for a in ay]; k = i.index(t)
    if kural is ABD:
        m = PU.loc[i[k - 1], ABD["evren"]] / PU.loc[i[k - 12], ABD["evren"]] - 1
        return list(m.dropna().sort_values(ascending=False).index[:ABD["adet"]]), m
    m = PT.loc[t, DUNYA["evren"]] / PT.loc[i[k - 12], DUNYA["evren"]] - 1
    nk = N[t] / N[i[k - 12]] - 1
    return list(m[m > nk].sort_values(ascending=False).index[:DUNYA["adet"]]), m

def defter(kural, PT, PU, N, son):
    idx = PT.index[PT.index > pd.Timestamp(BASLANGIC)]
    ay = ay_sonlari(PT.index)
    # işlem günleri: başlangıçtan sonraki ilk gün (Kasım sonu sinyali) + her ay sonundan sonraki ilk iş günü
    islem_gun = {}
    ilk_sinyal = max(pd.Timestamp(a) for a in ay if pd.Timestamp(a) < pd.Timestamp(BASLANGIC).replace(day=1))   # başlangıçtan önceki ay sonu
    if len(idx): islem_gun[idx[0]] = ilk_sinyal
    for a in ay:
        a = pd.Timestamp(a)
        if a >= pd.Timestamp(BASLANGIC) and a < son:
            sonraki = PT.index[PT.index > a]
            if len(sonraki): islem_gun[sonraki[0]] = a
    adet = {}; maliyet_tl = {}; nakit = SERMAYE; gunluk = []; islemler = []; onceki = None
    for g in idx:
        if onceki is not None: nakit *= N[g] / N[onceki]
        if g in islem_gun:
            sec, _ = secim(kural, PT, PU, N, islem_gun[g], ay)
            deger = nakit + sum(a_ * PT.at[g, t] for t, a_ in adet.items())
            w = {t: 1 / kural["adet"] for t in sec}
            hedef = {t: w[t] * deger for t in sec}
            eski = {t: a_ * PT.at[g, t] for t, a_ in adet.items()}
            devir = sum(abs(hedef.get(t, 0) - eski.get(t, 0)) for t in set(hedef) | set(eski))
            maliyet = devir * kural["maliyet"]
            for t in set(hedef) | set(eski):
                fark = hedef.get(t, 0) - eski.get(t, 0)
                if abs(fark) > 1:
                    islemler.append(dict(tarih=g.date(), sinyal_ayi=islem_gun[g].strftime("%Y-%m"), sembol=t, islem="AL" if fark > 0 else "SAT",
                                         tutar_TL=round(abs(fark)), fiyat_TL=round(PT.at[g, t], 2)))
            yeni = {t: hedef[t] * (1 - maliyet / deger) / PT.at[g, t] for t in sec}
            for t in set(yeni) | set(adet):     # ortalama maliyet (TL): alışta eklenir, satışta orantılı düşer
                a0, a1 = adet.get(t, 0), yeni.get(t, 0)
                if a1 >= a0: maliyet_tl[t] = maliyet_tl.get(t, 0) + (a1 - a0) * PT.at[g, t] / (1 - kural["maliyet"])
                else: maliyet_tl[t] = maliyet_tl.get(t, 0) * a1 / a0
            maliyet_tl = {t: v for t, v in maliyet_tl.items() if t in yeni}
            adet = yeni
            nakit = deger - maliyet - sum(a_ * PT.at[g, t] for t, a_ in adet.items())
        deger = nakit + sum(a_ * PT.at[g, t] for t, a_ in adet.items())
        gunluk.append(dict(tarih=g.date(), deger_TL=round(deger, 2), nakit_TL=round(nakit, 2), tutulan=",".join(adet) or "nakit"))
        onceki = g
    return pd.DataFrame(gunluk), pd.DataFrame(islemler), adet, nakit, maliyet_tl

def main():
    d, son = indir()
    U = d["TRY=X"]
    PU = d.drop(columns=["TRY=X"])
    PT = PU.mul(U, axis=0); PT["XU030.IS"] = PU["XU030.IS"]     # XU030 zaten TL
    N = nakit_endeksi(PT.index)
    satir = []; pozisyon = []; tum_islem = []; tum_gun = []; hedef = []
    ay = ay_sonlari(PT.index); son_ay = [pd.Timestamp(a) for a in ay if pd.Timestamp(a) < son.replace(day=1)][-1]
    for kural in (ABD, DUNYA):
        g, i, adet, nakit, mal = defter(kural, PT, PU, N, son)
        for t, a_ in adet.items():
            v = a_ * PT.at[son, t]
            pozisyon.append(dict(defter=kural["ad"], sembol=t, maliyet_tl=round(mal[t]), deger_tl=round(v), kar_zarar_tl=round(v - mal[t]), kar_zarar_yuzde=round((v / mal[t] - 1) * 100, 1)))
        if len(g):
            g.insert(0, "defter", kural["ad"]); tum_gun.append(g)
            if len(i): i.insert(0, "defter", kural["ad"]); tum_islem.append(i)
            ilk = SERMAYE; s = g.deger_TL.iloc[-1]
            dun = g.deger_TL.iloc[-2] if len(g) > 1 else ilk
            satir.append((kural["ad"], f"{s:,.0f}", f"{s - dun:+,.0f}", f"{s - ilk:+,.0f} ({(s / ilk - 1) * 100:+.1f}%)", g.tutulan.iloc[-1]))
        sec, m = secim(kural, PT, PU, N, son_ay, ay)
        for t in sec: hedef.append(dict(defter=kural["ad"], sinyal_ayi=son_ay.strftime("%Y-%m"), sembol=t, agirlik=f"%{100 / kural['adet']:.0f}", momentum=f"{m[t] * 100:+.1f}%"))
        if kural is DUNYA and len(sec) < kural["adet"]:
            hedef.append(dict(defter=kural["ad"], sinyal_ayi=son_ay.strftime("%Y-%m"), sembol="TL para piyasası", agirlik=f"%{100 * (kural['adet'] - len(sec)) / kural['adet']:.0f}", momentum=""))
    bas = PT.index[PT.index > pd.Timestamp(BASLANGIC)]
    ref = []
    if len(bas):
        b0 = PT.index[PT.index <= pd.Timestamp(BASLANGIC)][-1]
        for nm, s in (("S&P 500 (SPY, TL)", PT["SPY"]), ("XU030", PT["XU030.IS"]), ("TL para piyasası", N)):
            ref.append((nm, f"{(s[son] / s[b0] - 1) * 100:+.1f}%"))
    (pd.concat(tum_gun) if tum_gun else pd.DataFrame()).to_csv(os.path.join(KLASOR, "gunluk.csv"), index=False)
    (pd.concat(tum_islem) if tum_islem else pd.DataFrame(columns=["defter", "tarih", "sinyal_ayi", "sembol", "islem", "tutar_TL", "fiyat_TL"])).to_csv(os.path.join(KLASOR, "islemler.csv"), index=False)
    pd.DataFrame(hedef).to_csv(os.path.join(KLASOR, "hedef_portfoy.csv"), index=False)
    sonraki = [pd.Timestamp(a) for a in pd.bdate_range(son, son + pd.DateOffset(months=2)).to_series().groupby(lambda x: x.to_period("M")).max().values]
    sonraki = [a for a in sonraki if a >= son][0]
    md = [f"# Momentum sanal defteri", "", f"Son güncelleme: **{son.date()}** kapanışı. Başlangıç: {BASLANGIC}, her defter {SERMAYE:,.0f} TL.", "",
          "| Defter | Değer (TL) | Bugünkü K/Z (TL) | Toplam K/Z (TL) | Tutulan |", "|---|---|---|---|---|"] + [f"| {a} | {b} | {c} | {d_} | {e} |" for a, b, c, d_, e in satir]
    if satir:
        top = sum(float(x[1].replace(",", "")) for x in satir); n_ = len(satir)
        md += [f"| **Toplam** | {top:,.0f} | {sum(float(x[2].replace(',', '')) for x in satir):+,.0f} | {top - n_ * SERMAYE:+,.0f} ({(top / (n_ * SERMAYE) - 1) * 100:+.1f}%) | |"]
    md += ["", "## Açık pozisyonlar", "", pd.DataFrame(pozisyon).to_markdown(index=False) if pozisyon else "Açık pozisyon yok.",
           "", "Nakitteki kısım TL para piyasası getirisi alır; K/Z tablosu yalnız varlıkları gösterir."]
    md += ["", "Aynı dönemde: " + ", ".join(f"{a} {b}" for a, b in ref), "",
           f"## Şu anki hedef portföy ({son_ay.strftime('%Y-%m')} sonu sinyali)", "",
           pd.DataFrame(hedef).drop(columns=["sinyal_ayi"]).to_markdown(index=False) if hedef else "-", "",
           f"Sonraki yeniden dengeleme: {sonraki.date()} kapanış sinyali, ertesi iş günü kapanışında işlem.", "",
           "Kurallar: Test 14 (ABD 12-1, en iyi 10, eşit ağırlık) ve Test 12 (SPY EFA EEM GLD TLT DBC XU030, 12 ay TL getirisi, "
           "nakitten iyi olanlardan en iyi 2). Fiyatlar Yahoo düzeltilmiş kapanış (temettü dahil), TL'ye USDTRY ile çevrilir. Maliyet yön başı ABD %0,2, ETF %0,25."]
    open(os.path.join(KLASOR, "durum.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("\n".join(md))

if __name__ == "__main__":
    main()
