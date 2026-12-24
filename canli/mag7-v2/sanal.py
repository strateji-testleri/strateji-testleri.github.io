"""MAG-7 V2 sanal (kâğıt üzerinde) ileri test defteri.
Kurallar stratejitestleri/bist7-bot deposundaki mag7_v2_telegram_bot.py ile birebir aynı,
3 dilim: hedef = son 3 işlem gününün sinyal dilimlerinin ortalaması (her gün veriden yeniden hesaplanır).
İşlem: sinyal günü kapanış fiyatından, yön başı %0,05 maliyet. Başlangıç 100.000 $.
Her işlem gününden sonra bir kez çalıştırılır:  python3 canli/mag7-v2/sanal.py
"""
import json, os, sys, datetime
import numpy as np, pandas as pd, yfinance as yf

HERE = os.path.dirname(os.path.abspath(__file__))
STOCKS = ["AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA"]
SYMS = STOCKS + ["SPY", "GLD", "BIL", "QQQ"]
ASSETS = STOCKS + ["GLD", "BIL"]
COST = 0.0005
START_CASH = 100000.0
STATE = os.path.join(HERE, "durum.json")

def fetch():
    d = yf.download(SYMS, period="2y", interval="1d", auto_adjust=True, progress=False)["Close"]
    d = d.dropna(subset=["SPY"]).ffill()
    return d

def slice_for(C, t):
    """Botun compute_signal() fonksiyonunun t günü kapanışındaki çıktısı."""
    c = C.iloc[: t + 1]
    spy = c.SPY
    bull = spy.iloc[-1] > spy.rolling(200).mean().iloc[-1]
    best, bestsc = None, None
    for s in STOCKS:
        ser = c[s]
        cl = ser.iloc[-1]; e20 = ser.ewm(span=20, adjust=False).mean().iloc[-1]
        e50 = ser.ewm(span=50, adjust=False).mean().iloc[-1]; s50 = ser.rolling(50).mean().iloc[-1]
        m20 = cl / ser.iloc[-21] - 1; m60 = cl / ser.iloc[-61] - 1; m120 = cl / ser.iloc[-121] - 1
        v20 = ser.pct_change().iloc[-20:].std() * np.sqrt(252)
        sc = (0.4 * m20 + 0.4 * m60 + 0.2 * m120) / (v20 + 0.05)
        ok = cl > e50 if bull else (cl > e20 and cl > s50 and m20 > 0.03)
        if ok and (bestsc is None or sc > bestsc):
            best, bestsc, bv, be20, bcl = s, sc, v20, e20, cl
    w = {}
    rem = 1.0
    if best:
        x = min(1.0, 0.55 / max(bv, 0.05))
        if bcl < be20: x *= 0.5
        w[best] = x; rem = max(0.0, 1 - x)
    g = c.GLD
    gtr = g.iloc[-1] > g.rolling(50).mean().iloc[-1] and g.iloc[-1] / g.iloc[-21] - 1 > 0
    if rem > 1e-6:
        if gtr:
            gw = min(0.5, rem); w["GLD"] = gw
            if rem - gw > 1e-6: w["BIL"] = rem - gw
        else:
            w["BIL"] = rem
    return w, bool(bull), best

def main():
    C = fetch()
    day = str(C.index[-1].date())
    st = json.load(open(STATE)) if os.path.exists(STATE) else None
    if st and st["last_date"] >= day:
        print("Bugün zaten işlendi:", day); return
    px = C.iloc[-1]
    sl, bull, pick = slice_for(C, len(C) - 1)
    if st is None:
        st = {"start": day, "last_date": None, "cash": START_CASH, "shares": {a: 0.0 for a in ASSETS},
              "tranches": [], "bench0": {"QQQ": float(px.QQQ), "SPY": float(px.SPY)}, "peak": START_CASH}
    # Düzeltilmiş botla aynı: dilimler kayıttan değil, son 3 günün verisinden yeniden hesaplanır.
    tr = [slice_for(C, len(C) - 3)[0], slice_for(C, len(C) - 2)[0], sl]
    st["tranches"] = tr
    tgt = {a: sum(t.get(a, 0.0) for t in tr) / 3 for a in ASSETS}
    val = st["cash"] + sum(st["shares"][a] * px[a] for a in ASSETS)
    trades = []
    for a in ASSETS:
        cur = st["shares"][a] * px[a]; want = tgt[a] * val; diff = want - cur
        if abs(diff) < 1.0: continue
        fee = abs(diff) * COST
        st["shares"][a] += diff / px[a]; st["cash"] -= diff + fee
        trades.append({"tarih": day, "varlik": a, "yon": "AL" if diff > 0 else "SAT", "tutar_usd": round(abs(diff), 2),
                       "fiyat": round(float(px[a]), 4), "maliyet_usd": round(fee, 2)})
    val = st["cash"] + sum(st["shares"][a] * px[a] for a in ASSETS)
    st["peak"] = max(st["peak"], val); dd = val / st["peak"] - 1
    q = px.QQQ / st["bench0"]["QQQ"] * START_CASH; s = px.SPY / st["bench0"]["SPY"] * START_CASH
    st["last_date"] = day
    json.dump(st, open(STATE, "w"), indent=2)
    g = os.path.join(HERE, "gunluk.csv"); new = not os.path.exists(g)
    with open(g, "a") as f:
        if new: f.write("tarih,rejim,lider,portfoy_usd,dusus,qqq_usd,spy_usd," + ",".join(f"agirlik_{a}" for a in ASSETS) + "\n")
        w_now = {a: st["shares"][a] * px[a] / val for a in ASSETS}
        f.write(f"{day},{'BOGA' if bull else 'AYI'},{pick or 'YOK'},{val:.2f},{dd:.4f},{q:.2f},{s:.2f}," + ",".join(f"{w_now[a]:.4f}" for a in ASSETS) + "\n")
    if trades:
        p = os.path.join(HERE, "islemler.csv"); new = not os.path.exists(p)
        pd.DataFrame(trades).to_csv(p, mode="a", header=new, index=False)
    G = pd.read_csv(g)
    lines = [f"# MAG-7 V2 sanal defter: durum ({day})", "",
             f"Başlangıç: {st['start']} · 100.000 $ · {len(G)} işlem günü", "",
             "| | Değer | Getiri |", "|---|---|---|",
             f"| Portföy | {val:,.0f} $ | {val/START_CASH-1:+.2%} |",
             f"| QQQ al-tut | {q:,.0f} $ | {q/START_CASH-1:+.2%} |",
             f"| SPY al-tut | {s:,.0f} $ | {s/START_CASH-1:+.2%} |", "",
             f"Zirveden düşüş: {dd:.2%} · en kötü: {G.dusus.min():.2%}", "",
             f"Rejim: {'BOĞA' if bull else 'AYI / SAVUNMA'} · bugünkü lider: {pick or 'yok (savunma)'}", "",
             "Güncel ağırlıklar: " + ", ".join(f"{a} %{w_now[a]*100:.1f}" for a in ASSETS if w_now[a] > 0.001)]
    open(os.path.join(HERE, "durum.md"), "w").write("\n".join(lines).replace(",", ".", 0) + "\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
