# Binance BTCUSDT 5 dakikalık veri arşivi (data.binance.vision), 2019-01 .. 2026-12-08 -> btc5m.pkl
import urllib.request, zipfile, io, pandas as pd, numpy as np, os
fr = []
aylar = [f"{y}-{m:02d}" for y in range(2019, 2027) for m in range(1, 13) if f"{y}-{m:02d}" <= "2026-11"]
url = "https://data.binance.vision/data/spot/{}/klines/BTCUSDT/5m/BTCUSDT-5m-{}.zip"
for p in aylar + [f"2026-12-{g:02d}" for g in range(1, 9)]:
    u = url.format("monthly" if len(p) == 7 else "daily", p)
    z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u).read()))
    fr.append(pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4, 5]))
d = pd.concat(fr); d.columns = ["t", "Open", "High", "Low", "Close", "Volume"]; d = d.apply(pd.to_numeric, errors="coerce").dropna()
d["t"] = np.where(d.t > 1e14, d.t / 1000, d.t)            # 2025'ten sonra mikrosaniye
d.index = pd.to_datetime(d.t, unit="ms"); d = d.drop(columns="t").sort_index(); d = d[~d.index.duplicated()]
d.to_pickle("btc5m.pkl"); print(d.shape)
