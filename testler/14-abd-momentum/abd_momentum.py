# Test 14: ABD hisse momentumu (2018 sonunun en büyük ~100 ABD şirketi), TL bazında. Önce: python3 indir.py
# Her ay sonu sinyal, ertesi işlem günü kapanışında işlem. Maliyet yön başı %0,2 (komisyon + makas).
# Filtre kapalıyken para TL para piyasasında. Kaldıraç finansmanı yıllık %8 (USD).
import pandas as pd, numpy as np, itertools, warnings; warnings.filterwarnings("ignore")
FAIZ = {2018: .16, 2019: .19, 2020: .105, 2021: .175, 2022: .125, 2023: .22, 2024: .49, 2025: .43, 2026: .35}
NET, COST, FIN = 0.9, 0.002, 0.08
IS0, IS1, OOS0, OOS1 = "2019-01-01", "2023-01-01", "2023-01-01", "2027-01-01"

P = pd.read_csv("abd_kapanis.csv", index_col=0, parse_dates=True).dropna(axis=1, how="all")
U = pd.read_csv("usdtry.csv", index_col=0, parse_dates=True).iloc[:, 0].reindex(P.index).ffill().bfill()
SPY = P.pop("SPY"); HIS = list(P.columns)
gun = P.index
rf_gun = pd.Series([FAIZ[d.year] * NET for d in gun], index=gun)
NAKIT = (1 + rf_gun * gun.to_series().diff().dt.days.fillna(0) / 365).cumprod()
ay_son = gun.to_series().groupby(gun.to_period("M")).max().values
ema200 = SPY.ewm(span=200, adjust=False).mean()

def strateji(lb, k, filtre, L, gec=1):
    eq = [1.0]; tar = []; w0 = set()
    for i in range(13, len(ay_son) - 1):
        t0 = pd.Timestamp(ay_son[i]); t1 = pd.Timestamp(ay_son[i + 1])
        g0 = gun[min(gun.get_loc(t0) + gec, len(gun) - 1)]; g1 = gun[min(gun.get_loc(t1) + gec, len(gun) - 1)]
        if not tar: tar.append(g0)
        if lb == "12-1": m = P.loc[pd.Timestamp(ay_son[i - 1])] / P.loc[pd.Timestamp(ay_son[i - 12])] - 1
        else: m = P.loc[t0] / P.loc[pd.Timestamp(ay_son[i - lb])] - 1
        risk = (not filtre) or SPY[t0] > ema200[t0]
        sec = set(m.dropna().sort_values(ascending=False).index[:k]) if risk else set()
        r_nakit = NAKIT[g1] / NAKIT[g0] - 1
        if sec:
            r_usd = (P.loc[g1, list(sec)] / P.loc[g0, list(sec)] - 1).mean()
            gun_say = (g1 - g0).days
            r_lev = L * r_usd - (L - 1) * FIN * gun_say / 365
            r = (1 + r_lev) * (U[g1] / U[g0]) - 1
        else: r = r_nakit
        devir = len(sec ^ w0) / k if sec or w0 else 0
        r -= COST * devir * L
        eq.append(eq[-1] * (1 + r)); tar.append(g1); w0 = sec
    return pd.Series(eq, index=tar)

def olcu(eq, a, b):
    e = eq[(eq.index >= a) & (eq.index < b)]
    if len(e) < 6: return {}
    e = e / e.iloc[0]; m = e.pct_change().dropna(); n = len(m); top = e.iloc[-1] - 1
    return dict(aylik=((1 + top) ** (1 / n) - 1) * 100 if top > -1 else -100, ay6=(m >= .06).mean() * 100, ay_eksi=(m < 0).mean() * 100,
                kotu_ay=m.min() * 100, maxdd=(e / e.cummax() - 1).min() * 100)
def satir(d, eq):
    for kk, (a, b) in {"is": (IS0, IS1), "oos": (OOS0, OOS1), "tum": (IS0, OOS1)}.items():
        d.update({f"{kk}_{x}": v for x, v in olcu(eq, a, b).items()})
    return d

if __name__ == "__main__":
    rows = []
    for lb, k, f, L in itertools.product([1, 3, 6, 12, "12-1"], [3, 5, 10, 20], [False, True], [1, 1.5, 2]):
        rows.append(satir(dict(bakis=str(lb), adet=k, filtre="SPY>EMA200" if f else "yok", kaldirac=L), strateji(lb, k, f, L)))
    R = pd.DataFrame(rows)
    # referanslar (aylık seriler, aynı tarihler)
    tar = strateji(12, 10, False, 1).index
    ref = []
    for nm, s in (("SPY", SPY * U), ("100 hisse eşit ağırlık", (P.pct_change().mean(axis=1).fillna(0) + 1).cumprod() * U), ("TL para piyasası", NAKIT)):
        ref.append(satir(dict(bakis=nm), s.reindex(tar)))
    R = pd.concat([R, pd.DataFrame(ref)]); R.round(2).to_csv("sonuclar.csv", index=False)
    pd.set_option("display.width", 250); c = ["aylik", "ay6", "kotu_ay", "maxdd"]
    print(pd.DataFrame(ref)[["bakis"] + [f"{p}_{x}" for p in ("is", "oos", "tum") for x in ("aylik", "maxdd")]].round(1).to_string(index=False))
    S = R[R.adet.notna()]
    print("\n2019-22 seçimi (DD>=-30) -> 2023-26:")
    print(S[S.is_maxdd >= -30].sort_values("is_aylik", ascending=False).head(12)[["bakis", "adet", "filtre", "kaldirac"] + [f"is_{x}" for x in c] + [f"oos_{x}" for x in c]].round(1).to_string(index=False))
    print("\n2023-26'da DD>=-30 tutan en iyiler:")
    print(S[S.oos_maxdd >= -30].sort_values("oos_aylik", ascending=False).head(8)[["bakis", "adet", "filtre", "kaldirac"] + [f"oos_{x}" for x in c] + ["tum_aylik", "tum_maxdd"]].round(1).to_string(index=False))
    print("\ntüm dönem aylık>=6:", (S.tum_aylik >= 6).sum(), "; bunlardan DD>=-30:", ((S.tum_aylik >= 6) & (S.tum_maxdd >= -30)).sum(), "; DD>=-30 içinde en iyi tüm: %.1f" % S[S.tum_maxdd >= -30].tum_aylik.max())
