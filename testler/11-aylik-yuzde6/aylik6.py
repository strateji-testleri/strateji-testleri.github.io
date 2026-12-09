# Test 11: Aylık %6 hedefi. VİOP XU030 vadeli (yaklaşık), momentum rotasyonu, paçal, karma.
# Veri: ../7-ideal-bist30/backtest.py ile indirilen data_*.csv (30 hisse, XU030, USDTRY) bu klasörde olmalı.
# Çalıştırma: python3 aylik6.py
import pandas as pd, numpy as np, itertools, warnings; warnings.filterwarnings("ignore")

# paçal simülasyonu ve gösterge fonksiyonları Test 10 betiğinden
SRC = open("../10-pacal-portfoy/pacal_portfoy.py", encoding="utf-8").read()
exec(SRC[:SRC.index("import itertools, time\nB,E=")])

NET = 0.9
VIOP_COST = 0.0005     # vadeli: yön başı %0,05 (komisyon + makas), nominal üzerinden
ROLL_COST = 0.0005     # 2 ayda bir vade devri, nominal üzerinden
IS0, IS1, OOS0, OOS1 = "2019-01-01", "2023-01-01", "2023-01-01", "2027-01-01"

X = pd.read_csv("data_XU030.csv", index_col=0, parse_dates=True).dropna()
xr = X.Close.pct_change().fillna(0)
gap = X.index.to_series().diff().dt.days.fillna(1).values
yil = X.index.year.values
rf_g = np.array([FAIZ[y] for y in yil]) * gap / 365          # brüt faiz (vadeli taşıma maliyeti)
rf_n = rf_g * NET                                            # teminatın net getirisi (para piyasası)
RF_N = pd.Series(rf_n, index=X.index); EXC = pd.Series(xr.values - rf_g, index=X.index)

def sinyaller():
    S = {}
    for n in (10, 20, 50, 100, 200): S[f"Kapanış>EMA{n}"] = (X.Close > ema(X.Close, n)).astype(int)
    for a, b in ((5, 20), (10, 50), (20, 100), (50, 200)): S[f"EMA{a}/{b}"] = sig_ema(X, a, b)
    for n, m in itertools.product((7, 10, 14, 21), (2, 3)): S[f"SuperTrend{n},{m}"] = sig_st(X, n, m)
    for a, b in ((20, 10), (55, 20), (120, 60)): S[f"Donchian{a}/{b}"] = sig_don(X, a, b)
    S["Hep al (al-tut)"] = pd.Series(1, index=X.index)
    return S
SIGS = sinyaller()
VOL = xr.rolling(20).std() * np.sqrt(252)

def vadeli(sig, L, mod, gecikme=1):
    """sig kapanışta; pozisyon `gecikme` gün sonra. L sayı: sabit kaldıraç; 'vtX': hedef oynaklık X (en çok 5x)."""
    s = sig if mod == "uzun" else 2 * sig - 1
    if isinstance(L, str): lev = (float(L[2:]) / 100 / VOL).clip(upper=5).fillna(1)
    else: lev = pd.Series(float(L), index=X.index)
    p = (s * lev).shift(gecikme).fillna(0)
    r = RF_N + p * EXC - VIOP_COST * p.diff().abs().fillna(0)
    r -= ROLL_COST * p.abs() / 42                                  # devir maliyeti günlüğe yayılmış
    eq = (1 + r).cumprod(); eq[eq.cummin() <= 0.0] = 0              # batış
    return eq, p

def olcu(eq, a, b):
    e = eq[(eq.index >= a) & (eq.index < b)]
    if len(e) < 20 or e.iloc[0] <= 0: return None
    e = e / e.iloc[0]
    me = e.resample("ME").last(); m = me.pct_change(); m.iloc[0] = me.iloc[0] - 1; m = m.dropna()
    yr = (e.index[-1] - e.index[0]).days / 365.25; top = e.iloc[-1] - 1
    return dict(aylik_geo=((1 + top) ** (1 / len(m)) - 1) * 100 if top > -1 else -100, yillik=((1 + top) ** (1 / yr) - 1) * 100 if top > -1 else -100,
                ay6=(m >= 0.06).mean() * 100, ay_eksi=(m < 0).mean() * 100, en_kotu_ay=m.min() * 100, maxdd=(e / e.cummax() - 1).min() * 100,
                yil12_min=((1 + m).rolling(12).apply(np.prod, raw=True) - 1).min() * 100, aylar=len(m))

# ---------- 1) VİOP XU030 vadeli ----------
rows = []
for (ad, sg), L, mod in itertools.product(SIGS.items(), [1, 1.5, 2, 3, 4, 5, "vt20", "vt30", "vt40"], ["uzun", "uzun/kısa"]):
    if ad.startswith("Hep") and mod != "uzun": continue
    eq, p = vadeli(sg, L, mod)
    r = dict(sinyal=ad, kaldirac=L, mod=mod)
    for k, (a, b) in {"is": (IS0, IS1), "oos": (OOS0, OOS1), "tum": (IS0, OOS1)}.items():
        o = olcu(eq, a, b) or {}
        r.update({f"{k}_{x}": v for x, v in o.items()})
    rows.append(r)
V = pd.DataFrame(rows)

# ---------- 2) momentum rotasyonu (30 hisse, kaldıraçsız) ----------
Cl = pd.DataFrame({t: D[t].Close for t in T}); Op = pd.DataFrame({t: D[t].Open for t in T})
idx = Cl.index
ay_son = idx.to_series().groupby([idx.year, idx.month]).max().values
def momentum(lb, k, filtre):
    eq = [1.0]; tar = [idx[idx.get_indexer([ay_son[0]])[0]]]; w_eski = {}
    for i in range(len(ay_son) - 1):
        t0, t1 = ay_son[i], ay_son[i + 1]
        i0 = idx.get_loc(t0); i1 = idx.get_loc(t1)
        if i1 + 1 >= len(idx): break
        g0, g1 = idx[i0 + 1], idx[i1 + 1]                     # ertesi gün açılıştan ertesi ay açılışa
        nakit_r = FAIZ[g0.year] * NET * (g1 - g0).days / 365
        risk = True
        if filtre: risk = X.Close.asof(t0) > ema(X.Close, filtre).asof(t0)
        sec = []
        if risk and i0 >= lb * 21:
            mom = Cl.iloc[i0] / Cl.iloc[i0 - lb * 21] - 1
            mom = mom[Cl.iloc[max(0, i0 - 250):i0 + 1].notna().sum() > 100].dropna()
            sec = list(mom.sort_values(ascending=False).index[:k])
        w = {t: 1 / k for t in sec}
        devir = sum(abs(w.get(t, 0) - w_eski.get(t, 0)) for t in set(w) | set(w_eski))
        if sec:
            rr = (Op.loc[g1, sec] / Op.loc[g0, sec] - 1).fillna(0).mean()
            r = rr * len(sec) / k + nakit_r * (k - len(sec)) / k
        else: r = nakit_r
        r -= COST * devir
        eq.append(eq[-1] * (1 + r)); tar.append(g1); w_eski = w
    return pd.Series(eq, index=pd.DatetimeIndex(tar))
mrows = []
for lb, k, f in itertools.product([1, 3, 6, 12], [3, 5, 10], [None, 100, 200]):
    eq = momentum(lb, k, f); r = dict(sinyal=f"Momentum {lb} ay, en iyi {k}", filtre=f"XU030>EMA{f}" if f else "yok")
    for kk, (a, b) in {"is": (IS0, IS1), "oos": (OOS0, OOS1), "tum": (IS0, OOS1)}.items():
        r.update({f"{kk}_{x}": v for x, v in (olcu(eq, a, b) or {}).items()})
    mrows.append(r)
M = pd.DataFrame(mrows)

# ---------- 3) paçal (birim büyüklüğü) ve 4) paçal + vadeli trend ----------
prows = []; PAC = {}
for birim in (0.05, 0.10, 0.15):
    eq = sim(IS0, OOS1, birim, 3, 0.05, 0.10)[0]; PAC[birim] = eq
    r = dict(sinyal=f"Stoplu paçal, birim %{int(birim*100)}", kaldirac=0)
    for kk, (a, b) in {"is": (IS0, IS1), "oos": (OOS0, OOS1), "tum": (IS0, OOS1)}.items():
        r.update({f"{kk}_{x}": v for x, v in (olcu(eq, a, b) or {}).items()})
    prows.append(r)
# karma: paçalın nakdi vadeli teminatı olur; üstüne trend vadeli (nakit faizi paçalda zaten var)
for birim, (ad, L) in itertools.product((0.05, 0.10), [(a, L) for a in ("Kapanış>EMA50", "Kapanış>EMA100", "EMA10/50", "SuperTrend14,3", "SuperTrend21,3") for L in (1, 2, 3)]):
    pr = PAC[birim].pct_change().fillna(0).reindex(X.index).fillna(0)
    p = (SIGS[ad] * L).shift(1).fillna(0)
    r_ = pr + p * EXC - VIOP_COST * p.diff().abs().fillna(0) - ROLL_COST * p.abs() / 42
    eq = (1 + r_).cumprod(); eq = eq[eq.index >= PAC[birim].index[0]]
    r = dict(sinyal=f"Paçal %{int(birim*100)} + vadeli {ad}", kaldirac=L)
    for kk, (a, b) in {"is": (IS0, IS1), "oos": (OOS0, OOS1), "tum": (IS0, OOS1)}.items():
        r.update({f"{kk}_{x}": v for x, v in (olcu(eq, a, b) or {}).items()})
    prows.append(r)
P = pd.DataFrame(prows)

# referanslar
nak = (1 + RF_N).cumprod(); xu = X.Close / X.Close.iloc[0]
REF = []
for nm, eq in (("Para piyasası (faiz)", nak), ("XU030 al-tut", xu)):
    r = dict(sinyal=nm)
    for kk, (a, b) in {"is": (IS0, IS1), "oos": (OOS0, OOS1), "tum": (IS0, OOS1)}.items():
        r.update({f"{kk}_{x}": v for x, v in (olcu(eq, a, b) or {}).items()})
    REF.append(r)
REF = pd.DataFrame(REF)

for nm, df in (("vadeli", V), ("momentum", M), ("pacal_karma", P), ("referans", REF)): df.round(2).to_csv(f"{nm}.csv", index=False)
print("bitti", len(V), len(M), len(P))
