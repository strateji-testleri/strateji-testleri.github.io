# Test 12: Dünya piyasaları + kripto, TL bazında aylık %6 hedefi, en büyük düşüş sınırı -%30.
# Veri: python3 indir.py (kapanis.csv, usdtry.csv) + data_XU030.csv. Çalıştırma: python3 dunya.py
import pandas as pd, numpy as np, itertools, warnings; warnings.filterwarnings("ignore")

FAIZ = {2018: .16, 2019: .19, 2020: .105, 2021: .175, 2022: .125, 2023: .22, 2024: .49, 2025: .43, 2026: .35}  # TL politika faizi ort. (yaklaşık)
NET = 0.9
USD_FIN = 0.08          # kaldıraçlı ABD/kripto pozisyonunun yıllık USD finansman maliyeti
COST = {"kripto": 0.003, "diger": 0.0025}   # yön başı; döviz çevirme + komisyon + makas
IS0, IS1, OOS0, OOS1 = "2019-01-01", "2023-01-01", "2023-01-01", "2027-01-01"

P = pd.read_csv("kapanis.csv", index_col=0, parse_dates=True)
U = pd.read_csv("usdtry.csv", index_col=0, parse_dates=True).iloc[:, 0]
XU = pd.read_csv("data_XU030.csv", index_col=0, parse_dates=True).Close
GRUP = {"ABD/dünya hisse": "SPY QQQ IWM EFA EEM VGK EWJ INDA EWZ FXI SMH XLE".split(),
        "Emtia/tahvil": "GLD SLV USO DBC TLT".split(), "Kaldıraçlı ETF (3x)": "TQQQ UPRO SOXL".split(),
        "Kripto": "BTC-USD ETH-USD SOL-USD BNB-USD XRP-USD DOGE-USD".split()}
KRIPTO = set(GRUP["Kripto"])

# Takvim: tüm günler (kripto hafta sonu da işlem görür); hisse/ETF fiyatı ve kur ileri taşınır
idx = pd.date_range("2018-01-01", "2026-12-09", freq="D")
USD = U.reindex(idx).ffill().bfill()
PU = P.reindex(idx).ffill()                       # USD fiyat
PT = PU.mul(USD, axis=0)                          # TL fiyat
PT["XU030"] = XU.reindex(idx).ffill()
PT["USD nakit"] = USD
rf = pd.Series([FAIZ[d.year] * NET / 365 for d in idx], index=idx)   # günlük TL para piyasası
NAKIT = (1 + rf).cumprod()

def olcu(eq, a, b):
    e = eq[(eq.index >= a) & (eq.index < b)].dropna()
    if len(e) < 12 or e.iloc[0] <= 0: return {}
    e = e / e.iloc[0]
    me = e.resample("ME").last(); m = me.pct_change(); m.iloc[0] = me.iloc[0] - 1; m = m.dropna()
    top = e.iloc[-1] - 1
    return dict(aylik_geo=((1 + top) ** (1 / len(m)) - 1) * 100 if top > -1 else -100, ay6=(m >= 0.06).mean() * 100,
                ay_eksi=(m < 0).mean() * 100, en_kotu_ay=m.min() * 100, maxdd=(e / e.cummax() - 1).min() * 100,
                en_kotu_12ay=((1 + m).rolling(12).apply(np.prod, raw=True) - 1).min() * 100, aylar=len(m))
def satir(d, eq):
    for k, (a, b) in {"is": (IS0, IS1), "oos": (OOS0, OOS1), "tum": (IS0, OOS1)}.items():
        d.update({f"{k}_{x}": v for x, v in olcu(eq, a, b).items()})
    return d

def ema(s, n): return s.ewm(span=n, adjust=False).mean()

# ---------- 1) tek varlık: al-tut ve trend (kaldıraçlı) ----------
rows = []
for t in list(P.columns) + ["XU030", "USD nakit"]:
    pu = PU[t] if t in P.columns else None
    tl = PT[t]; ok = tl.first_valid_index()
    rows.append(satir(dict(varlik=t, strateji="al-tut", kaldirac=1), tl[tl.index >= ok]))
    if t in ("USD nakit",): continue
    c = PT[t] if t == "XU030" else pu                 # sinyal yerel fiyattan
    fx = USD.pct_change().fillna(0) if t != "XU030" else pd.Series(0.0, index=idx)
    ra = (c.pct_change().fillna(0))
    maliyet = COST["kripto"] if t in KRIPTO else COST["diger"]
    for n, L in itertools.product((20, 50, 100, 200), (1, 2, 3)):
        if L > 1 and t in GRUP["Kaldıraçlı ETF (3x)"]: continue
        s = (c > ema(c, n)).astype(float).shift(1).fillna(0)                 # dünkü kapanış sinyali
        fin = (USD_FIN if t != "XU030" else FAIZ.get(2022, .2)) / 365
        r_lev = L * ra - (L - 1) * fin                                        # yerel para getirisi
        r_in = (1 + r_lev) * (1 + fx) - 1                                     # TL getirisi
        r = s * r_in + (1 - s) * rf - maliyet * L * s.diff().abs().fillna(0)
        eq = (1 + r).cumprod(); eq[eq.cummin() <= 0] = 0
        eq = eq[eq.index >= ok + pd.Timedelta(days=n)]
        rows.append(satir(dict(varlik=t, strateji=f"Kapanış>EMA{n}", kaldirac=L), eq))
TEK = pd.DataFrame(rows)

# ---------- 2) varlıklar arası momentum rotasyonu (aylık) ----------
ME = PT.resample("ME").last()
NK = NAKIT.resample("ME").last()
EVREN = {"Hisse+emtia (kaldıraçsız)": GRUP["ABD/dünya hisse"] + GRUP["Emtia/tahvil"] + ["XU030"],
         "Tümü (3x ETF + kripto dahil)": sum(GRUP.values(), []) + ["XU030"],
         "Sadece kripto": GRUP["Kripto"]}
def rotasyon(ev, lb, k, mutlak):
    eq = [1.0]; tar = [ME.index[12]]; w_eski = {}
    for i in range(12, len(ME) - 1):
        mom = (ME.iloc[i] / ME.iloc[i - lb] - 1)[ev].dropna()
        nk = NK.iloc[i] / NK.iloc[i - lb] - 1
        if mutlak: mom = mom[mom > nk]                     # nakitten iyi olmayan elenir
        sec = list(mom.sort_values(ascending=False).index[:k])
        w = {t: 1 / k for t in sec}
        r_n = NK.iloc[i + 1] / NK.iloc[i] - 1
        r = sum((ME[t].iloc[i + 1] / ME[t].iloc[i] - 1) / k for t in sec) + r_n * (k - len(sec)) / k
        for t in set(w) | set(w_eski):
            r -= abs(w.get(t, 0) - w_eski.get(t, 0)) * (COST["kripto"] if t in KRIPTO else COST["diger"])
        eq.append(eq[-1] * (1 + r)); tar.append(ME.index[i + 1]); w_eski = w
    return pd.Series(eq, index=tar)
rows = []
for (en, ev), lb, k, mu in itertools.product(EVREN.items(), (1, 3, 6, 12), (1, 2, 3, 5), (False, True)):
    if k >= len(ev): continue
    rows.append(satir(dict(evren=en, strateji=f"Momentum {lb} ay, en iyi {k}" + (" + mutlak filtre" if mu else "")), rotasyon(ev, lb, k, mu)))
ROT = pd.DataFrame(rows)

REF = pd.DataFrame([satir(dict(varlik="TL para piyasası"), NAKIT)])
for nm, df in (("tek_varlik", TEK), ("rotasyon", ROT), ("referans", REF)): df.round(2).to_csv(f"{nm}.csv", index=False)
print("bitti", len(TEK), len(ROT))
