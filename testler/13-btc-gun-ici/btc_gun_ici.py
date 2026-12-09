# Test 13: BTC gün içi uzun/kısa sistem taraması (5dk / 15dk / 1s), 2019-2026, Binance BTCUSDT.
# Sinyal bar kapanışında, işlem sonraki bar açılışında. Kâr-al / stop bar içinde (ikisi aynı barda: stop varsayılır).
# Maliyet yön başı %0,07 (vadeli komisyon + kayma). Fonlama ücreti yok sayıldı. Kaldıraç 1x.
import pandas as pd, numpy as np, itertools, time, pickle
from numba import njit

COST = 0.0007
D5 = pd.read_pickle("btc5m.pkl")   # indir.py ile oluşturulur

def yeniden(d, kural):
    if kural == "5min": return d
    return d.resample(kural, label="left", closed="left").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna()

@njit(cache=True)
def motor(o, h, l, c, al, sat, tp, sl, cost):
    n = len(c); eq = np.empty(n); poz = 0; giris = 0.0; kasa = 1.0
    tr_r = np.empty(n); tr_bit = np.empty(n, np.int64); nt = 0
    bek = 0
    for i in range(n):
        # 1) bekleyen emir bu barın açılışında
        if bek != 0:
            if poz != 0:   # ters sinyal: kapat
                r = (o[i] / giris - 1) * poz - 2 * cost
                kasa *= 1 + r; tr_r[nt] = r; tr_bit[nt] = i; nt += 1; poz = 0
            poz = bek; giris = o[i]
            bek = 0
        # 2) bar içi kâr-al / stop
        if poz != 0:
            if poz == 1:
                st = giris * (1 - sl); hd = giris * (1 + tp)
                if sl > 0 and l[i] <= st:
                    px = min(st, o[i]); r = (px / giris - 1) - 2 * cost
                    kasa *= 1 + r; tr_r[nt] = r; tr_bit[nt] = i; nt += 1; poz = 0
                elif tp > 0 and h[i] >= hd:
                    px = max(hd, o[i]); r = (px / giris - 1) - 2 * cost
                    kasa *= 1 + r; tr_r[nt] = r; tr_bit[nt] = i; nt += 1; poz = 0
            else:
                st = giris * (1 + sl); hd = giris * (1 - tp)
                if sl > 0 and h[i] >= st:
                    px = max(st, o[i]); r = -(px / giris - 1) - 2 * cost
                    kasa *= 1 + r; tr_r[nt] = r; tr_bit[nt] = i; nt += 1; poz = 0
                elif tp > 0 and l[i] <= hd:
                    px = min(hd, o[i]); r = -(px / giris - 1) - 2 * cost
                    kasa *= 1 + r; tr_r[nt] = r; tr_bit[nt] = i; nt += 1; poz = 0
        # 3) kapanışta değerleme ve yeni sinyal
        if poz != 0: eq[i] = kasa * (1 + (c[i] / giris - 1) * poz)
        else: eq[i] = kasa
        if kasa <= 0:
            for j in range(i, n): eq[j] = 0.0
            break
        if al[i] and poz != 1: bek = 1
        elif sat[i] and poz != -1: bek = -1
    return eq, tr_r[:nt], tr_bit[:nt]

def ema(s, n): return s.ewm(span=n, adjust=False).mean()
def rsi(c, n):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); v = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + u / v)
def supertrend(d, n, m):
    tr = pd.concat([d.High - d.Low, (d.High - d.Close.shift()).abs(), (d.Low - d.Close.shift()).abs()], axis=1).max(axis=1)
    atr = tr.ewm(alpha=1 / n, adjust=False).mean().values; hl = ((d.High + d.Low) / 2).values; c = d.Close.values
    up = hl - m * atr; dn = hl + m * atr; yon = np.ones(len(c)); fu = up.copy(); fd = dn.copy()
    for i in range(1, len(c)):
        fu[i] = max(up[i], fu[i - 1]) if c[i - 1] > fu[i - 1] else up[i]
        fd[i] = min(dn[i], fd[i - 1]) if c[i - 1] < fd[i - 1] else dn[i]
        yon[i] = 1 if c[i] > fd[i - 1] else (-1 if c[i] < fu[i - 1] else yon[i - 1])
    return pd.Series(yon, index=d.index)
def kes_yukari(a, b): return (a > b) & (a.shift() <= b.shift())

def sinyaller(d):
    c = d.Close; S = {}
    for a, b in ((5, 20), (9, 21), (12, 26), (20, 50), (50, 200)):
        ea, eb = ema(c, a), ema(c, b); S[f"EMA{a}/{b}"] = (kes_yukari(ea, eb), kes_yukari(eb, ea))
    for n, m in ((10, 2), (10, 3), (14, 3), (21, 3), (21, 5)):
        st = supertrend(d, n, m); S[f"SuperTrend{n},{m}"] = ((st == 1) & (st.shift() == -1), (st == -1) & (st.shift() == 1))
    for n in (20, 55, 100):
        hh = d.High.rolling(n).max().shift(); ll = d.Low.rolling(n).min().shift(); S[f"Donchian{n}"] = (c > hh, c < ll)
    for n, L in ((7, 20), (14, 25), (14, 30)):
        r = rsi(c, n); S[f"RSI{n} {L}/{100-L} dönüş"] = (kes_yukari(r, pd.Series(L, index=r.index)), kes_yukari(pd.Series(100 - L, index=r.index), r))
    for n, k in ((20, 2), (20, 2.5), (50, 2.5)):
        m = c.rolling(n).mean(); s = c.rolling(n).std(); S[f"Bollinger{n},{k} dönüş"] = (kes_yukari(c, m - k * s), kes_yukari(m + k * s, c))
    return S

if __name__ == "__main__":
    t0 = time.time(); GUN = {}; ISLEM = {}
    for tf in ("5min", "15min", "1h"):
        d = yeniden(D5, tf); o, h, l, c = (d[x].values for x in ("Open", "High", "Low", "Close"))
        for ad, (a, s) in sinyaller(d).items():
            a = a.fillna(False).values; s = s.fillna(False).values
            for tp, sl in itertools.product((0, 0.005, 0.01, 0.02, 0.04), (0, 0.005, 0.01, 0.02, 0.04)):
                eq, tr, tb = motor(o, h, l, c, a, s, tp, sl, COST)
                k = (tf, ad, tp, sl)
                GUN[k] = pd.Series(eq, index=d.index).resample("D").last().ffill()
                ISLEM[k] = pd.Series(tr, index=d.index[tb])
        print(tf, "bitti", round(time.time() - t0), "sn", flush=True)
    pickle.dump((GUN, ISLEM), open("tarama.pkl", "wb"))
