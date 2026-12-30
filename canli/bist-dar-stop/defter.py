# BIST dar stop – sanal (kağıt üzerinde) ileri test defteri
# Martin Luk pullback stratejisi, sadece stopu %2,2 veya daha dar sinyaller (Test 4'teki kural).
#
#   pip install yfinance pandas tabulate
#   python3 defter.py            # sanal defteri başlangıçtan bugüne yeniden hesaplar, dosyaları yazar
#   python3 defter.py --gecmis   # aynı motorla 2024–2026 geriye dönük kontrol (kuralların doğru kurulduğunu sınamak için)
#
# Defter her çalıştırmada başlangıçtan bugüne AYNI kurallarla yeniden hesaplanır; durum dosyası tutulmaz.
# KURALLAR VE AYARLAR BAŞLANGIÇTAN SONRA DEĞİŞTİRİLMEZ. Değişiklik gerekirse yeni bir defter açılır.
import os, sys, time, warnings
import numpy as np, pandas as pd, yfinance as yf
warnings.filterwarnings("ignore")
KLASOR = os.path.dirname(os.path.abspath(__file__))

# ---- Ayarlar (21 Aralık 2026'da donduruldu) ----
BASLANGIC   = "2026-12-21"   # ilk işlem günü
SERMAYE     = 100_000.0      # TL
RISK        = 0.005          # işlem başına riske edilen: sermayenin %0,5'i
MAKS_POZ    = 0.25           # tek pozisyon en fazla portföyün %25'i (kaldıraç yok)
DAR_STOP    = 0.022          # stop mesafesi bundan genişse sinyal alınmaz
MALIYET     = 0.001          # yön başı komisyon + kayma (ana defter)
MALIYET_ALT = (0.002, 0.003) # duyarlılık: aynı işlemler bu maliyetlerle de raporlanır
LISTE_N     = 20             # aylık tarama: son 6 ayın en güçlü 20 hissesi
MAKS_GIRIS  = 2              # aynı gün aynı hissede en fazla 2 giriş (1 tekrar giriş)
HISSELER = ("AEFES AGHOL AKBNK AKSA AKSEN ALARK ALFAS ARCLK ASELS ASTOR BIMAS BRSAN BRYAT BTCIM CANTE CCOLA CIMSA "
            "CWENE DOAS DOHOL ECILC EGEEN EKGYO ENERY ENJSA ENKAI EREGL EUPWR FROTO GARAN GESAN GUBRF HALKB HEKTS "
            "ISCTR ISMEN KCAER KCHOL KONTR KONYA KRDMD MAVI MGROS MIATK MPARK ODAS OTKAR OYAKC PETKM PGSUS REEDR "
            "SAHOL SASA SDTTR SISE SKBNK SMRTG SOKM TABGD TAVHL TCELL THYAO TKFEN TOASO TSKB TTKOM TTRAK TUKAS "
            "TUPRS TURSG ULKER VAKBN VESBE VESTL YEOTK YKBNK ZOREN AGROT ANSGR BINHO DSTKF GRSEL KTLEV LMKDC "
            "OBAMS PASEU RALYH TRALT TRMET TRENJ GLRMK BSOKE CLEBI KLRHO ENSRI MAGEN QUAGR").split()


def indir(semboller, **kw):
    for k in range(4):
        try:
            d = yf.download([s + ".IS" for s in semboller], progress=False, auto_adjust=False, group_by="ticker", threads=True, **kw)
            if len(d):
                return {s: d[s + ".IS"].dropna(how="all") for s in semboller if s + ".IS" in d.columns.get_level_values(0)}
        except Exception as e:
            print("indirme hatası:", e)
        time.sleep(5)
    sys.exit("veri indirilemedi")


def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()


def hazirla():
    # Sadece saatlik veri kullanılır; günlük çubuklar saatlikten üretilir. (Yahoo'nun BIST günlük verisi bedelsiz
    # bölünmeleri düzeltmiyor, saatlik veri düzeltiyor; ikisini karıştırmak sahte dev kazançlar üretiyor.)
    S = indir(HISSELER, period="730d", interval="1h")
    eksik = [t for t in HISSELER if t not in S or not len(S[t])]
    if eksik:
        S.update(indir(eksik, start=(pd.Timestamp.today() - pd.Timedelta(days=720)).strftime("%Y-%m-%d"), interval="1h"))
    gun = {}
    for t in HISSELER:
        if t not in S or len(S[t]) < 8 * 150: continue
        h = S[t][["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Open", "High", "Low", "Close"]).copy()
        h.index = pd.to_datetime(h.index).tz_convert("Europe/Istanbul").tz_localize(None)
        d = h.resample("D").agg(dict(Open="first", High="max", Low="min", Close="last")).dropna()
        d["e9"], d["e21"] = ema(d.Close, 9), ema(d.Close, 21)
        # Kurulum dünkü kapanışla bilinir: trend (kapanış 9 ve 21 EMA üstünde, 9 > 21) ve geri çekilme (dünkü dip 9 EMA'ya değdi)
        d["kurulum"] = ((d.Close > d.e9) & (d.Close > d.e21) & (d.e9 > d.e21) & (d.Low <= d.e9)).shift(1).fillna(False)
        d["cikis"] = d.Close < d.e21          # günlük kapanış 21 EMA altında → kapanışta çık
        gun[t] = (d, h)
    return gun


def aylik_liste(gun):
    """Her ay başı, sadece önceki ay sonuna kadarki veriyle son 6 ayın (126 gün) en güçlü LISTE_N hissesi."""
    C = pd.DataFrame({t: gun[t][0].Close for t in gun})
    ay_sonu = C.groupby(C.index.to_period("M")).tail(1).index
    liste = {}
    for a in ay_sonu:
        g = C.loc[:a].iloc[-1] / C.loc[:a].iloc[-127] - 1 if len(C.loc[:a]) > 127 else None
        if g is None: continue
        liste[(a.to_period("M") + 1)] = list(g.dropna().sort_values(ascending=False).index[:LISTE_N])
    return liste


def acilis_araligi(h):
    """Açılış aralığı: Yahoo'nun ilk saatlik çubuğu (TR 09:30 etiketli). Hacmi sıfırsa (sadece açılış seansı) bir sonrakiyle birleştirilir."""
    n = 1 if h.Volume.iloc[0] > 0 or len(h) < 2 else 2
    return h.High.iloc[:n].max(), h.Low.iloc[:n].min(), n


def sinyaller(gun, liste, bas, bit=None):
    """Bütün işlem adaylarını (portföy kısıtı olmadan) saatlik çubuklarla üretir."""
    out = []
    for t, (d, h) in gun.items():
        hg = h.groupby(h.index.normalize())
        acik = None
        for g, hb in hg:
            if g < pd.Timestamp(bas) or (bit and g > pd.Timestamp(bit)) or g not in d.index: continue
            if t not in liste.get(g.to_period("M"), []): continue
            if not d.at[g, "kurulum"] or len(hb) < 3: continue
            ust, alt, n = acilis_araligi(hb)
            giris_say, dip = 0, alt
            i = n
            while i < len(hb) and giris_say < MAKS_GIRIS:
                b = hb.iloc[i]
                if b.High > ust:
                    fiyat = max(ust, b.Open)
                    stop = dip
                    mesafe = (fiyat - stop) / fiyat
                    if mesafe <= 0: break
                    giris_say += 1
                    s = dict(hisse=t, tarih=g.date(), giris_saat=hb.index[i].strftime("%H:%M"), giris=fiyat, stop=stop,
                             stop_yuzde=mesafe * 100, deneme=giris_say, dar=mesafe <= DAR_STOP and mesafe > 0)
                    # aynı çubukta stop: muhafazakâr varsayım, giriş çubuğunun dibi stopu kırdıysa stop oldu
                    j = i
                    cikis = None
                    while j < len(hb):
                        bj = hb.iloc[j]
                        if bj.Low <= stop:
                            cikis = (hb.index[j], min(stop, bj.Open) if j > i else stop, "stop"); break
                        j += 1
                    if cikis is None:   # gün stopsuz bitti → sonraki günlerde izle
                        s["acik_takip"] = True
                    else:
                        s.update(cikis_zaman=cikis[0], cikis=cikis[1], neden=cikis[2])
                    out.append(s)
                    if cikis is None: break
                    dip = min(dip, hb.Low.iloc[:j + 1].min()); i = j + 1   # tekrar giriş: kurulum bozulmadı, yeni gün dibi altına stop
                    continue
                dip = min(dip, b.Low); i += 1
    # günü stopsuz bitenleri sonraki günlerde takip et
    for s in out:
        if not s.pop("acik_takip", False): continue
        d, h = gun[s["hisse"]]
        g0 = pd.Timestamp(s["tarih"])
        if d.at[g0, "cikis"]:
            s.update(cikis_zaman=h[h.index.normalize() == g0].index[-1], cikis=d.at[g0, "Close"], neden="21 EMA altı kapanış"); continue
        sonra = h[h.index.normalize() > g0]
        for z, b in sonra.iterrows():
            if b.Low <= s["stop"]:
                s.update(cikis_zaman=z, cikis=min(s["stop"], b.Open), neden="stop"); break
            gz = z.normalize()
            if gz in d.index and d.at[gz, "cikis"] and z == sonra[sonra.index.normalize() == gz].index[-1]:
                s.update(cikis_zaman=z, cikis=d.at[gz, "Close"], neden="21 EMA altı kapanış"); break
    T = pd.DataFrame(out)
    for k in ("cikis_zaman", "cikis", "neden"):   # hiçbir işlem kapanmamışsa sütunlar yine olsun
        if len(T) and k not in T: T[k] = np.nan
    if len(T):
        rk = {t: i for i, t in enumerate(HISSELER)}
        T["sira"] = [liste[pd.Timestamp(x).to_period("M")].index(h) for x, h in zip(T.tarih, T.hisse)]
        T["giris_zaman"] = pd.to_datetime(T.tarih.astype(str) + " " + T.giris_saat)
        T = T.sort_values(["giris_zaman", "sira"]).reset_index(drop=True)
    return T


def r_hesapla(T, maliyet):
    risk = T.giris - T.stop
    return ((T.cikis - T.giris) - maliyet * (T.giris + T.cikis)) / risk


def portfoy(T, son_fiyat):
    """Sermaye kısıtıyla defter: işlemler giriş sırasına göre, nakit yetiyorsa açılır."""
    nakit, acik, kayit, gunluk = SERMAYE, [], [], []
    # aynı zamanda: önce girişler, sonra çıkışlar (giriş çubuğunda stop olan işlem de kapanabilsin)
    olaylar = sorted([(r.giris_zaman, 0, i) for i, r in T.iterrows()] +
                     [(r.cikis_zaman, 1, i) for i, r in T.iterrows() if pd.notna(r.get("cikis_zaman"))])
    adet = {}
    for z, tip, i in olaylar:
        r = T.loc[i]
        if tip == 1 and i in adet:
            a = adet.pop(i); nakit += a * r.cikis * (1 - MALIYET); acik.remove(i)
            kayit.append(dict(zaman=z, hisse=r.hisse, islem="SATIŞ", neden=r.neden, fiyat=round(r.cikis, 2), adet=a,
                              kar_zarar_tl=round(a * (r.cikis * (1 - MALIYET) - r.giris * (1 + MALIYET))),
                              R=round(r_hesapla(T.loc[[i]], MALIYET).iloc[0], 2)))
        elif tip == 0:
            deger = nakit + sum(adet[k] * T.at[k, "giris"] for k in acik)
            a = int(min(deger * RISK / (r.giris - r.stop), deger * MAKS_POZ / r.giris))
            tutar = a * r.giris * (1 + MALIYET)
            if a < 1 or tutar > nakit:
                kayit.append(dict(zaman=z, hisse=r.hisse, islem="ATLANDI", neden="nakit yetersiz", fiyat=round(r.giris, 2), adet=0)); continue
            nakit -= tutar; adet[i] = a; acik.append(i)
            kayit.append(dict(zaman=z, hisse=r.hisse, islem="ALIŞ", neden=f"kırılım ({r.deneme}. deneme), stop %{r.stop_yuzde:.1f}",
                              fiyat=round(r.giris, 2), adet=a, stop=round(r.stop, 2)))
    acik_poz = [dict(hisse=T.at[k, "hisse"], giris_tarihi=T.at[k, "tarih"], adet=adet[k], giris=round(T.at[k, "giris"], 2),
                     stop=round(T.at[k, "stop"], 2), son=round(son_fiyat.get(T.at[k, "hisse"], np.nan), 2),
                     kar_zarar_tl=round(adet[k] * (son_fiyat.get(T.at[k, "hisse"], np.nan) - T.at[k, "giris"])))
                for k in acik]
    deger = nakit + sum(adet[k] * son_fiyat.get(T.at[k, "hisse"], T.at[k, "giris"]) for k in acik)
    return deger, nakit, pd.DataFrame(kayit), pd.DataFrame(acik_poz)


def ozet(T, etiket):
    K = T[T.cikis.notna()]
    if not len(K): return f"{etiket}: kapanan işlem yok"
    r = r_hesapla(K, MALIYET)
    ilk5 = r.sort_values(ascending=False).iloc[5:].sum()
    alt = ", ".join(f"%{m*100:.1f}: {r_hesapla(K, m).mean():+.2f}R" for m in MALIYET_ALT)
    return (f"{etiket}: {len(K)} işlem, işlem başı {r.mean():+.2f}R (maliyet %{MALIYET*100:.1f}), "
            f"kazanan %{(r > 0).mean()*100:.0f}, toplam {r.sum():+.0f}R, en iyi 5 hariç {ilk5:+.0f}R | maliyet {alt}")


def gecmis():
    gun = hazirla(); liste = aylik_liste(gun)
    T = sinyaller(gun, liste, "2025-07-01")
    print(ozet(T, "Tüm sinyaller"))
    print(ozet(T[T.dar], "Sadece dar stop (≤%2,2)"))
    D = T[T.dar].copy(); D["yari"] = np.where(pd.to_datetime(D.tarih) < pd.Timestamp("2026-03-01"), 1, 2)
    for y in (1, 2): print(ozet(D[D.yari == y], f"  dar stop, {y}. yarı"))
    D.to_csv(os.path.join(KLASOR, "gecmis_dar_stop.csv"), index=False)


def izleme_listesi(gun, liste, son_gun):
    """Yarın kurulumu hazır olan hisseler: bugünkü kapanışla trend + geri çekilme."""
    ay = (son_gun + pd.offsets.BDay(1)).to_period("M")   # bir sonraki iş gününün ayı (defterle aynı liste)
    L = liste.get(ay, liste.get(son_gun.to_period("M"), []))
    out = []
    for t in L:
        d = gun[t][0]
        if son_gun not in d.index: continue
        x = d.loc[son_gun]
        if x.Close > x.e9 and x.Close > x.e21 and x.e9 > x.e21 and x.Low <= x.e9:
            out.append(dict(hisse=t, aylik_sira=L.index(t) + 1, kapanis=round(x.Close, 2), ema9=round(x.e9, 2), ema21=round(x.e21, 2)))
    return pd.DataFrame(out)


def main():
    gun = hazirla(); liste = aylik_liste(gun)
    T = sinyaller(gun, liste, BASLANGIC)
    son_gun = max(d.index[-1] for d, _ in gun.values())
    son_fiyat = {t: h.Close.iloc[-1] for t, (_, h) in gun.items()}
    D = T[T.dar].reset_index(drop=True) if len(T) else T
    if len(D): deger, nakit, I, A = portfoy(D, son_fiyat)
    else: deger, nakit, I, A = SERMAYE, SERMAYE, pd.DataFrame(), pd.DataFrame()
    xu = indir(["XU100"], start=BASLANGIC, interval="1d").get("XU100") if son_gun >= pd.Timestamp(BASLANGIC) else None
    xu_g = (xu.Close.iloc[-1] / xu.Open.iloc[0] - 1) * 100 if xu is not None and len(xu) else np.nan
    W = izleme_listesi(gun, liste, son_gun)

    gunluk_yol = os.path.join(KLASOR, "gunluk.csv")
    G = pd.read_csv(gunluk_yol) if os.path.exists(gunluk_yol) else pd.DataFrame(columns=["tarih", "portfoy", "nakit", "xu100_yuzde"])
    G = G[G.tarih != str(son_gun.date())]
    if son_gun >= pd.Timestamp(BASLANGIC):
        G = pd.concat([G, pd.DataFrame([dict(tarih=str(son_gun.date()), portfoy=round(deger), nakit=round(nakit), xu100_yuzde=round(xu_g, 2))])])
    G.to_csv(gunluk_yol, index=False)
    I.to_csv(os.path.join(KLASOR, "islemler.csv"), index=False)
    if len(D): D.drop(columns=["sira"]).to_csv(os.path.join(KLASOR, "sinyaller.csv"), index=False)
    W.to_csv(os.path.join(KLASOR, "yarinki_izleme.csv"), index=False)

    K = D[D.cikis.notna()] if len(D) else D
    r = r_hesapla(K, MALIYET) if len(K) else pd.Series(dtype=float)
    tepe = G.portfoy.cummax() if len(G) else pd.Series([SERMAYE])
    dd = ((G.portfoy / tepe - 1).min() * 100) if len(G) else 0.0
    s = ["# BIST dar stop – sanal defter", "",
         f"Son güncelleme: **{son_gun.date()}** kapanışı. Başlangıç: {BASLANGIC}, {SERMAYE:,.0f} TL. Kurallar: [README](README.md).", "",
         "| | Değer |", "|---|---|",
         f"| Portföy | {deger:,.0f} TL ({(deger / SERMAYE - 1) * 100:+.2f}%) |",
         f"| Aynı sürede XU100 | {xu_g:+.2f}% |",
         f"| En büyük düşüş | {dd:.1f}% |",
         f"| Kapanan dar stop sinyali | {len(K)} (ara kontrol 30, değerlendirme 60) |",
         f"| En iyi 5 hariç toplam | {r.sort_values(ascending=False).iloc[5:].sum():+.0f}R |" if len(K) else None,
         f"| İşlem başı ortalama (maliyet %0,1) | {r.mean():+.2f}R |" if len(K) else "| İşlem başı ortalama | henüz yok |",
         f"| Aynı işlemler maliyet %0,2 / %0,3 ile | {r_hesapla(K, 0.002).mean():+.2f}R / {r_hesapla(K, 0.003).mean():+.2f}R |" if len(K) else None,
         f"| Kazanan oranı | %{(r > 0).mean() * 100:.0f} |" if len(K) else None,
         "", "## Yarın izlenecek hisseler", "",
         "Bugünkü kapanışla kurulumu hazır olanlar. Yarın ilk saatlik çubuk kapanınca: tepesine alış-stop emri, "
         "stop o günün dibi. **Stop mesafesi %2,2'den genişse işlem yok.**", ""]
    s += [W.to_markdown(index=False) if len(W) else "Kurulum yok.", "", "## Açık pozisyonlar", ""]
    s += [A.to_markdown(index=False) if len(A) else "Açık pozisyon yok.", "", "## Son 15 işlem", ""]
    s += [I.tail(15).to_markdown(index=False) if len(I) else "Henüz işlem yok.", ""]
    s = [x for x in s if x is not None]
    open(os.path.join(KLASOR, "durum.md"), "w").write("\n".join(s))
    print("\n".join(s[:14]))


if __name__ == "__main__":
    gecmis() if "--gecmis" in sys.argv else main()
