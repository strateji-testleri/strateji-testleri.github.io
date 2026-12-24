"""MAG-7 V2 Alpaca paper hesabı: aylık rapor.
Kullanım: python3 canli/mag7-v2/aylik_rapor.py [YYYY-MM]   (boşsa bir önceki ay)
Çıktı: canli/mag7-v2/raporlar/YYYY-MM.md
"""
import datetime as dt, json, os, sys
import pandas as pd, requests, yfinance as yf

BASE = "https://paper-api.alpaca.markets"
HERE = os.path.dirname(os.path.abspath(__file__))
FEE = 1.5
TEST_START = "2026-12-24"   # Alpaca denemesinin başladığı gün (ilk emirler)

def api(path, **params):
    r = requests.get(BASE + path, params=params, timeout=30); r.raise_for_status(); return r.json()

def main():
    today = dt.date.today()
    if len(sys.argv) > 1: y, m = map(int, sys.argv[1].split("-"))
    else:
        last = today.replace(day=1) - dt.timedelta(days=1); y, m = last.year, last.month
    start = dt.date(y, m, 1); end = (start + dt.timedelta(days=32)).replace(day=1) - dt.timedelta(days=1)
    acct = api("/v2/account")
    if not str(acct.get("account_number", "")).startswith("PA"): sys.exit("paper hesap değil")
    h = api("/v2/account/portfolio/history", period="1A", timeframe="1D", intraday_reporting="market_hours")
    eq = pd.Series(h["equity"], index=pd.to_datetime(h["timestamp"], unit="s").date).dropna()
    eq = eq[eq > 0]
    s0 = max(start - dt.timedelta(days=1), dt.date.fromisoformat(TEST_START))
    before = eq[eq.index <= s0]; inm = eq[(eq.index > s0) & (eq.index <= end)]
    if before.empty or inm.empty: sys.exit("Bu ay için hesap verisi yok.")
    v0, v1 = float(before.iloc[-1]), float(inm.iloc[-1]); d0 = before.index[-1]; d1 = inm.index[-1]
    allp = eq[eq.index >= dt.date.fromisoformat(TEST_START)]
    dd_all = float((allp / allp.cummax() - 1).min()); dd_m = float((pd.concat([before.iloc[-1:], inm]) / pd.concat([before.iloc[-1:], inm]).cummax() - 1).min())
    vstart = float(allp.iloc[0])
    orders = api("/v2/orders", status="closed", after=f"{start}T00:00:00Z", until=f"{end + dt.timedelta(days=1)}T00:00:00Z", limit=500, direction="asc")
    filled = [o for o in orders if o["status"] == "filled"]
    px = yf.download(["QQQ", "SPY"], start=str(d0 - dt.timedelta(days=5)), end=str(d1 + dt.timedelta(days=1)), auto_adjust=True, progress=False)["Close"]
    def ret(sym, a, b):
        s = px[sym]; return float(s[s.index.date <= b].iloc[-1] / s[s.index.date <= a].iloc[-1] - 1)
    pxa = yf.download(["QQQ", "SPY"], start=TEST_START, end=str(d1 + dt.timedelta(days=1)), auto_adjust=True, progress=False)["Close"]
    def ret_all(sym): s = pxa[sym]; return float(s.iloc[-1] / s.iloc[0] - 1)
    pos = api("/v2/positions")
    mr = v1 / v0 - 1; fees = FEE * len(filled)
    L = [f"# MAG-7 V2 · Alpaca sanal hesap · {y}-{m:02d} raporu", "",
         f"Dönem: {d0} kapanışı → {d1} kapanışı · rapor tarihi {today}", "",
         "## Ay", "", "| | Getiri | Tutar |", "|---|---|---|",
         f"| **Bot (Alpaca)** | **{mr:+.2%}** | {v1 - v0:+,.0f} $ |",
         f"| Bot, Midas ücreti düşülmüş ({len(filled)} emir × 1,5 $) | {(v1 - v0 - fees) / v0:+.2%} | {v1 - v0 - fees:+,.0f} $ |",
         f"| QQQ al-tut | {ret('QQQ', d0, d1):+.2%} | {v0 * ret('QQQ', d0, d1):+,.0f} $ |",
         f"| SPY al-tut | {ret('SPY', d0, d1):+.2%} | {v0 * ret('SPY', d0, d1):+,.0f} $ |", "",
         f"Ay içi en büyük düşüş: {dd_m:.1%}", "",
         "## Başlangıçtan bu yana", "",
         f"Başlangıç ({TEST_START}): {vstart:,.0f} $ → {v1:,.0f} $ (**{v1 / vstart - 1:+.2%}**) · QQQ {ret_all('QQQ'):+.2%} · SPY {ret_all('SPY'):+.2%}", "",
         f"Zirveden en büyük düşüş: {dd_all:.1%} (durdurma sınırı −%35)" + ("  ⚠️ **SINIR AŞILDI**" if dd_all <= -0.35 else ""), "",
         "## Ay sonu pozisyonlar", ""]
    tot = float(acct["equity"])
    L += [f"- {p['symbol']}: {float(p['market_value']):,.0f} $ (%{float(p['market_value']) / tot * 100:.1f})" for p in pos] or ["- yok"]
    L += ["", f"## Gerçekleşen emirler ({len(filled)})", "", "| Tarih | Sembol | Yön | Adet | Ort. fiyat | Tutar |", "|---|---|---|---|---|---|"]
    for o in filled:
        q = float(o["filled_qty"]); p_ = float(o["filled_avg_price"])
        L.append(f"| {o['filled_at'][:10]} | {o['symbol']} | {'AL' if o['side'] == 'buy' else 'SAT'} | {q:.4f} | {p_:,.2f} | {q * p_:,.0f} $ |")
    L += ["", "Not: Alpaca sanal hesabı ücret almaz; Midas'taki gerçek maliyet emir başı 1,5 $ olarak ayrıca hesaplanmıştır. Yatırım tavsiyesi değildir."]
    out = os.path.join(HERE, "raporlar", f"{y}-{m:02d}.md"); open(out, "w").write("\n".join(L) + "\n")
    print("\n".join(L))

if __name__ == "__main__":
    main()
