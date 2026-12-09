# Test 12 sağlamlık: öne çıkan rotasyonların yıllık kırılımı ve 0/3/7 gün gecikmeli uygulama. Çalıştırma: python3 aday_saglamlik.py
exec(open("dunya.py").read().split("rows = []\nfor (en, ev)")[0].split("# ---------- 1) tek varlık")[0])
exec("def ema(s, n): return s.ewm(span=n, adjust=False).mean()")
def rot2(ev, lb, k, mu, gec=0):
    # gec: ay sonundan gec gün sonra işlem (fiyat o günün kapanışı)
    ay = PT.resample("ME").last().index
    son_gun = PT.index.to_series().groupby(PT.index.to_period("M")).max().values
    gun = [PT.index[min(PT.index.get_loc(pd.Timestamp(a)) + gec, len(PT) - 1)] for a in son_gun]
    M = PT.loc[gun]; M.index = ay; N = NAKIT.loc[gun]; N.index = ay
    S = PT.resample("ME").last(); NS = NAKIT.resample("ME").last()     # sinyal ay sonu
    eq = [1.0]; tar = [ay[12]]; w0 = {}; tut = []
    for i in range(12, len(ay) - 1):
        mom = (S.iloc[i] / S.iloc[i - lb] - 1)[ev].dropna()
        if mu: mom = mom[mom > NS.iloc[i] / NS.iloc[i - lb] - 1]
        sec = list(mom.sort_values(ascending=False).index[:k]); w = {t: 1 / k for t in sec}
        r = sum((M[t].iloc[i + 1] / M[t].iloc[i] - 1) / k for t in sec) + (N.iloc[i + 1] / N.iloc[i] - 1) * (k - len(sec)) / k
        for t in set(w) | set(w0): r -= abs(w.get(t, 0) - w0.get(t, 0)) * (COST["kripto"] if t in KRIPTO else COST["diger"])
        eq.append(eq[-1] * (1 + r)); tar.append(ay[i + 1]); w0 = w; tut.append((ay[i].strftime("%Y-%m"), ",".join(sec) or "nakit"))
    return pd.Series(eq, index=tar), tut
EV1 = GRUP["ABD/dünya hisse"] + GRUP["Emtia/tahvil"] + ["XU030"]; EV2 = sum(GRUP.values(), []) + ["XU030"]
for ad, ev, lb, k in (("Hisse+emtia 12a en iyi 1", EV1, 12, 1), ("Hisse+emtia 12a en iyi 2", EV1, 12, 2), ("Hisse+emtia 12a en iyi 3", EV1, 12, 3), ("Tümü 1a en iyi 5", EV2, 1, 5), ("Tümü 1a en iyi 3", EV2, 1, 3)):
    print("\n==", ad)
    for g in (0, 3, 7):
        eq, tut = rot2(ev, lb, k, True, g); o = olcu(eq, IS0, OOS1); oo = olcu(eq, OOS0, OOS1)
        yy = eq.resample("YE").last().pct_change().dropna() * 100
        print(f" gecikme {g}g: tüm aylık {o['aylik_geo']:.1f}% DD {o['maxdd']:.0f}% %6+ay {o['ay6']:.0f}% en kötü ay {o['en_kotu_ay']:.0f}% | 23-26 aylık {oo['aylik_geo']:.1f}% DD {oo['maxdd']:.0f}% | yıllar:", " ".join(f"{d.year}:{v:+.0f}" for d, v in yy.items()))
    if g == 7 and "1 " in ad and "12a" in ad:
        from collections import Counter; print(" en çok tutulan:", Counter(sum((s.split(",") for _, s in tut), [])).most_common(8)); print(" son 6 ay:", tut[-6:])
    if "Tümü 1a en iyi 5" == ad:
        from collections import Counter; print(" en çok tutulan:", Counter(sum((s.split(",") for _, s in tut), [])).most_common(10))
for nm in ("TL para piyasası",): print(nm, {k: round(v, 1) for k, v in olcu(NAKIT, IS0, OOS1).items()})
print("USD nakit", {k: round(v, 1) for k, v in olcu(PT["USD nakit"], IS0, OOS1).items()})
