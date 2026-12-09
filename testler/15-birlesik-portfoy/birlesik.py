# Test 15: Test 10, 12, 13, 14 sistemlerinin birleşik portföyü (TL, aylık yeniden dengeleme).
# Girdi: aylik_getiriler.csv (her sistemin aylık TL getirisi, %). Seriler ilgili testlerin betikleriyle üretildi:
#  Paçal = Test 10 stoplu paçal (birim %5, 3 birim, stop %10); Dünya ETF mom. = Test 12 hisse+emtia 12 ay en iyi 2, mutlak filtre, 3 gün gecikme;
#  Dünya geniş = aynı kural SPY EFA EEM GLD TLT DBC XU030 ile; BTC SuperTrend = Test 13 adayı (maliyet %0,07) x USDTRY;
#  ABD mom. 5/10 = Test 14 12-1 momentum, 1x, 1 gün gecikme; Nakit = TL para piyasası (faiz tablosu x 0,9).
import pandas as pd, numpy as np, itertools
R = pd.read_csv("aylik_getiriler.csv", index_col=0, parse_dates=True) / 100
FAIZ = {2019: .19, 2020: .105, 2021: .175, 2022: .125, 2023: .22, 2024: .49, 2025: .43, 2026: .35}
borc = pd.Series([(FAIZ[d.year] + 0.05) / 12 for d in R.index], index=R.index)   # kaldıraç borcu: TL faizi + %5
def olc(r):
    e = (1 + r).cumprod(); n = len(r)
    return dict(aylik=(e.iloc[-1] ** (1 / n) - 1) * 100, ay6=(r >= .06).mean() * 100, ay_eksi=(r < 0).mean() * 100, kotu_ay=r.min() * 100,
                maxdd=(e / e.cummax() - 1).min() * 100, kotu12=((1 + r).rolling(12).apply(np.prod, raw=True) - 1).min() * 100)
pd.set_option("display.width", 250)
print("Tek tek:"); print(pd.DataFrame({k: olc(R[k]) for k in R}).T.round(1).to_string())
print("\nKorelasyon:"); print(R.corr().round(2).to_string())
# ağırlık taraması: 2019-22'de seç, 2023-26'da sına
ad = ["Paçal", "Dünya ETF mom.", "BTC SuperTrend", "ABD mom. 10", "ABD mom. 5", "Nakit (TL)"]
IS, OOS = R[R.index < "2023-01-01"], R[R.index >= "2023-01-01"]; rows = []
for w in itertools.product(range(11), repeat=5):
    if sum(w) > 10: continue
    w = np.array(list(w) + [10 - sum(w)]) / 10; d = dict(zip(ad, w))
    for p, X in (("is", IS), ("oos", OOS), ("tum", R)): d.update({f"{p}_{k}": v for k, v in olc(X[ad] @ w).items()})
    rows.append(d)
W = pd.DataFrame(rows); W.round(3).to_csv("agirlik_tarama.csv", index=False)
c = ["aylik", "ay6", "kotu_ay", "maxdd"]
print("\n2019-22'de seçilen ağırlıklar (DD>=-30) -> 2023-26:"); print(W[W.is_maxdd >= -30].sort_values("is_aylik", ascending=False).head(3)[ad + [f"is_{k}" for k in c] + [f"oos_{k}" for k in c]].round(2).to_string(index=False))
print("tüm dönem aylık>=6 olan ağırlık:", (W.tum_aylik >= 6).sum())
# eşit ağırlık + kaldıraç
for ad_, cols in (("4 sistem eşit (dünya geniş, ABD 10)", ["Paçal", "Dünya geniş", "BTC SuperTrend", "ABD mom. 10"]),
                  ("4 sistem eşit (dünya SMH'li, ABD 5)", ["Paçal", "Dünya ETF mom.", "BTC SuperTrend", "ABD mom. 5"]),
                  ("3 sistem eşit (paçalsız; dünya geniş, BTC, ABD 10)", ["Dünya geniş", "BTC SuperTrend", "ABD mom. 10"])):
    r0 = R[cols].mean(axis=1); print(f"\n== {ad_}")
    for L in (1, 1.25, 1.5, 1.75, 2, 2.5):
        r = L * r0 - (L - 1) * borc; o, oi, oo = olc(r), olc(r[r.index < "2023-01-01"]), olc(r[r.index >= "2023-01-01"])
        print(f" {L:4}x: aylık {o['aylik']:.1f}% | %6+ ay {o['ay6']:.0f}% | eksi ay {o['ay_eksi']:.0f}% | en kötü ay {o['kotu_ay']:.0f}% | DD {o['maxdd']:.0f}% | en kötü 12 ay {o['kotu12']:+.0f}% || 19-22 {oi['aylik']:.1f}% / 23-26 {oo['aylik']:.1f}% (DD {oo['maxdd']:.0f}%)")
