# Stoplu paçal – SANAL (kağıt üzerinde) ileri test defteri
# Her işlem günü kapanıştan sonra çalıştırın:  pip install yfinance pandas ; python3 sanal_takip.py
# Başlangıçtan bugüne kadar portföyü AYNI kurallarla yeniden hesaplar (durum dosyası yok, kayma olmaz),
# sonra durum.md, islemler.csv, gunluk.csv ve yarinki_emirler.csv dosyalarını yazar.
import os, sys, time, warnings
import numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings("ignore")
KLASOR = os.path.dirname(os.path.abspath(__file__))

# ---- Ayarlar (İdeal sistem ve robotundaki varsayılanlarla aynı) ----
BASLANGIC  = "2026-12-09"     # bu günün kapanış sinyalleri ilk emirleri üretir
SERMAYE    = 100_000.0
BIRIM_ORAN = 0.05             # her birim portföy değerinin %5'i
MAKS_BIRIM = 3
KAR_AL     = 0.05
STOP       = 0.10
MALIYET    = 0.001            # yön başı komisyon + kayma
FAIZ_YILLIK_NET = 0.35 * 0.9  # boştaki nakit için varsayım; kendi para piyasası fonu getirinizi yazın
HISSELER = ("AEFES AKBNK ASELS ASTOR BIMAS EKGYO ENKAI EREGL FROTO GARAN GUBRF ISCTR KCHOL KRDMD MGROS "
            "PETKM PGSUS SAHOL SASA SISE TAVHL TCELL THYAO TOASO TRALT TRMET TTKOM TUPRS VAKBN YKBNK").split()

def indir(sembol, bas="2025-06-01"):
    for k in range(4):
        try:
            d = yf.download(sembol, start=bas, interval="1d", progress=False, auto_adjust=False)
            if len(d):
                d.columns = [c[0] for c in d.columns]; return d.dropna()
        except Exception as e:
            print("indirme hatası", sembol, e)
        time.sleep(3)
    sys.exit(f"{sembol} indirilemedi")

def rsi(c, n=14):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); l = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + u / l)

def main():
    D = {t: indir(t + ".IS") for t in HISSELER}
    xu = indir("XU030.IS")
    idx = pd.DatetimeIndex(sorted(set().union(*[D[t].index for t in HISSELER])))
    idx = idx[idx >= BASLANGIC]
    O = pd.DataFrame({t: D[t].Open for t in HISSELER}).reindex(idx).values
    C = pd.DataFrame({t: D[t].Close for t in HISSELER}).reindex(idx).values
    R = pd.DataFrame({t: rsi(D[t].Close) for t in HISSELER})
    AL = ((R > 30) & (R.shift() <= 30)).reindex(idx).fillna(False).values

    nakit = SERMAYE; n = len(HISSELER)
    adet = np.zeros(n); tl = np.zeros(n); birim = np.zeros(n, int); son_c = np.full(n, np.nan)
    bek_al = np.zeros(n, bool); bek_sat = np.zeros(n, bool); neden = [""] * n
    islemler = []; gunluk = []
    for i, gun in enumerate(idx):
        if i > 0: nakit *= 1 + FAIZ_YILLIK_NET * (gun - idx[i - 1]).days / 365
        for j in range(n):                                   # açılışta bekleyen emirler
            if np.isnan(O[i, j]): continue
            if bek_sat[j] and adet[j] > 0:
                gelir = adet[j] * O[i, j] * (1 - MALIYET)
                islemler.append(dict(tarih=gun.date(), hisse=HISSELER[j], islem="SATIŞ", neden=neden[j], fiyat=round(O[i, j], 2),
                                     adet=round(adet[j], 2), tutar=round(gelir, 0), birim=birim[j], getiri_yuzde=round((gelir / tl[j] - 1) * 100, 2)))
                nakit += gelir; adet[j] = 0; tl[j] = 0; birim[j] = 0
            if bek_al[j] and birim[j] < MAKS_BIRIM:
                deger = nakit + np.nansum(adet * np.nan_to_num(son_c))
                tutar = min(deger * BIRIM_ORAN, nakit)
                if tutar >= deger * BIRIM_ORAN * 0.5:
                    a = tutar * (1 - MALIYET) / O[i, j]; adet[j] += a; tl[j] += tutar; birim[j] += 1; nakit -= tutar
                    islemler.append(dict(tarih=gun.date(), hisse=HISSELER[j], islem="ALIŞ", neden=f"RSI30 ({birim[j]}. birim)", fiyat=round(O[i, j], 2),
                                         adet=round(a, 2), tutar=round(tutar, 0), birim=birim[j], getiri_yuzde=np.nan))
                else:
                    islemler.append(dict(tarih=gun.date(), hisse=HISSELER[j], islem="ATLANDI", neden="nakit yetersiz", fiyat=np.nan, adet=0, tutar=0, birim=birim[j], getiri_yuzde=np.nan))
        bek_al[:] = False; bek_sat[:] = False
        son_c = np.where(np.isnan(C[i]), son_c, C[i])           # kapanışta değerleme ve yeni sinyaller
        deger = nakit + np.nansum(adet * np.nan_to_num(son_c))
        gunluk.append(dict(tarih=gun.date(), portfoy=round(deger, 0), nakit=round(nakit, 0), hissede_yuzde=round((1 - nakit / deger) * 100, 1)))
        for j in range(n):
            if np.isnan(C[i, j]): continue
            if adet[j] > 0:
                ort = tl[j] / adet[j]
                if C[i, j] >= ort * (1 + KAR_AL): bek_sat[j] = True; neden[j] = "kâr al %5"
                elif C[i, j] <= ort * (1 - STOP): bek_sat[j] = True; neden[j] = "stop %10"
            if AL[i, j] and not bek_sat[j] and birim[j] < MAKS_BIRIM: bek_al[j] = True

    G = pd.DataFrame(gunluk); I = pd.DataFrame(islemler)
    G.to_csv(os.path.join(KLASOR, "gunluk.csv"), index=False)
    I.to_csv(os.path.join(KLASOR, "islemler.csv"), index=False)
    son = idx[-1].date(); deger = G.portfoy.iloc[-1]
    # yarının emirleri (bugünkü kapanış sinyalleri)
    yarin = []
    for j in range(n):
        if bek_sat[j]: yarin.append(dict(hisse=HISSELER[j], islem="SATIŞ (tümü)", neden=neden[j], birim=birim[j], adet=round(adet[j], 2)))
        if bek_al[j]: yarin.append(dict(hisse=HISSELER[j], islem="ALIŞ", neden=f"RSI30 ({birim[j] + 1}. birim)", birim=birim[j] + 1,
                                        yaklasik_tl=round(deger * BIRIM_ORAN, 0)))
    pd.DataFrame(yarin).to_csv(os.path.join(KLASOR, "yarinki_emirler.csv"), index=False)
    # kıyaslar
    x = xu.Close[xu.index >= BASLANGIC]; xu_g = (x.iloc[-1] / x.iloc[0] - 1) * 100
    gun_say = (idx[-1] - idx[0]).days; nakit_g = ((1 + FAIZ_YILLIK_NET * 1) ** (gun_say / 365) - 1) * 100
    kapanan = I[I.islem == "SATIŞ"] if len(I) else pd.DataFrame(columns=["getiri_yuzde", "neden"])
    acik = [dict(hisse=HISSELER[j], birim=int(birim[j]), ortalama_maliyet=round(tl[j] / adet[j], 2), son=round(son_c[j], 2),
                 kar_zarar_tl=round(son_c[j] * adet[j] - tl[j]), kar_zarar_yuzde=round((son_c[j] * adet[j] / tl[j] - 1) * 100, 1), kar_al=round(tl[j] / adet[j] * (1 + KAR_AL), 2),
                 stop=round(tl[j] / adet[j] * (1 - STOP), 2)) for j in range(n) if adet[j] > 0]
    gunluk_kz = deger - (G.portfoy.iloc[-2] if len(G) > 1 else SERMAYE)
    acik_kz = sum(a["kar_zarar_tl"] for a in acik)
    gercek_kz = float((kapanan.tutar * (1 - 1 / (1 + kapanan.getiri_yuzde / 100))).sum()) if len(kapanan) else 0.0
    faiz_kz = deger - SERMAYE - acik_kz - gercek_kz
    s = [f"# Stoplu paçal – sanal defter", "",
         f"Son güncelleme: **{son}** kapanışı. Başlangıç: {BASLANGIC}, {SERMAYE:,.0f} TL.", "",
         "| | Değer |", "|---|---|",
         f"| Portföy | {deger:,.0f} TL ({(deger / SERMAYE - 1) * 100:+.2f}%) |",
         f"| Bugünkü K/Z | {gunluk_kz:+,.0f} TL |",
         f"| Toplam K/Z | {deger - SERMAYE:+,.0f} TL (gerçekleşen {gercek_kz:+,.0f}, açık pozisyon {acik_kz:+,.0f}, nakit faizi ve maliyet {faiz_kz:+,.0f}) |",
         f"| Nakit | {G.nakit.iloc[-1]:,.0f} TL (hissede %{G.hissede_yuzde.iloc[-1]}) |",
         f"| Aynı sürede sadece nakit (varsayım %{FAIZ_YILLIK_NET * 100:.1f} net) | {nakit_g:+.2f}% |",
         f"| Aynı sürede XU030 | {xu_g:+.2f}% |",
         f"| Kapanan işlem | {len(kapanan)} (kârlı {int((kapanan.getiri_yuzde > 0).sum())}, stop {int((kapanan.neden == 'stop %10').sum())}) |", "",
         "## Yarın açılışta verilmesi gereken emirler", "",
         "İdeal robotu sanal modda bu emirleri vermeli. Vermiyorsa ya da farklı veriyorsa robot ayarını kontrol edin.", ""]
    s += [pd.DataFrame(yarin).to_markdown(index=False) if yarin else "Emir yok.", "", "## Açık pozisyonlar", ""]
    s += [pd.DataFrame(acik).to_markdown(index=False) if acik else "Açık pozisyon yok.", "", "## Son 15 işlem", ""]
    s += [I.tail(15).to_markdown(index=False) if len(I) else "Henüz işlem yok.", ""]
    open(os.path.join(KLASOR, "durum.md"), "w").write("\n".join(s))
    print("\n".join(s[:12]))

if __name__ == "__main__":
    main()
