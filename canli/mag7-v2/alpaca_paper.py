"""MAG-7 V2 hedefini Alpaca PAPER (sanal) hesabına emir olarak uygular.
Sadece paper-api.alpaca.markets kullanılır; gerçek hesaba emir göndermez.
Anahtar ortamın ağ sırrı (network secret, kullanıcı adı = Key ID, şifre = Secret Key) olarak proxy tarafından eklenir;
kodda gerçek anahtar yoktur.

Kullanım:
  python3 canli/mag7-v2/alpaca_paper.py --plan      # hesabı okur, emirleri gösterir, göndermez
  python3 canli/mag7-v2/alpaca_paper.py --execute   # emirleri gönderir
"""
import argparse, csv, datetime, json, os, sys
import requests
import yfinance as yf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sanal import slice_for, SYMS, ASSETS  # botla birebir aynı kurallar

BASE = "https://paper-api.alpaca.markets"   # SADECE paper
HDR = {}  # kimlik bilgisini proxy ekler (ortamın ağ sırrı, kullanıcı adı/şifre biçiminde)
HERE = os.path.dirname(os.path.abspath(__file__))
MIN_ORDER_USD = 5.0     # bundan küçük farklar işlenmez
CASH_BUFFER = 0.005     # hesabın %0,5'i nakitte bırakılır (kayma/komisyon tamponu)

def api(method, path, **kw):
    r = requests.request(method, BASE + path, headers=HDR, timeout=20, **kw)
    if r.status_code >= 400:
        raise RuntimeError(f"Alpaca {method} {path}: {r.status_code} {r.text[:300]}")
    return r.json() if r.text else {}

def target_weights():
    C = yf.download(SYMS, period="2y", interval="1d", auto_adjust=True, progress=False)["Close"]
    C = C.dropna(subset=["SPY"]).ffill()
    n = len(C)
    tr = [slice_for(C, n - 3)[0], slice_for(C, n - 2)[0], slice_for(C, n - 1)[0]]
    tgt = {a: sum(t.get(a, 0.0) for t in tr) / 3 for a in ASSETS}
    return {k: v for k, v in tgt.items() if v > 1e-6}, str(C.index[-1].date())

def plan(account, positions, quotes, tgt):
    equity = float(account["equity"]) * (1 - CASH_BUFFER)
    cur = {p["symbol"]: float(p["market_value"]) for p in positions}
    orders = []
    for sym in sorted(set(tgt) | set(cur)):
        want = tgt.get(sym, 0.0) * equity; have = cur.get(sym, 0.0); diff = want - have
        if abs(diff) < MIN_ORDER_USD: continue
        if sym not in tgt:   # hedefte yoksa tamamen kapat
            orders.append({"symbol": sym, "side": "sell", "close_all": True, "usd": round(have, 2)}); continue
        orders.append({"symbol": sym, "side": "buy" if diff > 0 else "sell", "usd": round(abs(diff), 2)})
    orders.sort(key=lambda o: o["side"] != "sell")   # önce satışlar
    return orders, equity

def send(o):
    if o.get("close_all"):
        return api("DELETE", f"/v2/positions/{o['symbol']}")
    body = {"symbol": o["symbol"], "side": o["side"], "type": "market", "time_in_force": "day", "notional": f"{o['usd']:.2f}"}
    return api("POST", "/v2/orders", json=body)

def main():
    ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true"); g.add_argument("--execute", action="store_true")
    a = ap.parse_args()
    tgt, day = target_weights()
    account = api("GET", "/v2/account")
    if not str(account.get("account_number", "")).startswith("PA"):
        sys.exit("Bu bir paper (sanal) hesap değil; hiçbir emir gönderilmedi.")
    clock = api("GET", "/v2/clock")
    positions = api("GET", "/v2/positions")
    orders, eq = plan(account, positions, None, tgt)
    print(f"Sinyal günü {day} · hesap değeri {float(account['equity']):,.2f} $ · piyasa {'AÇIK' if clock['is_open'] else 'KAPALI'}")
    print("Hedef: " + ", ".join(f"{k} %{v*100:.1f}" for k, v in sorted(tgt.items(), key=lambda x: -x[1])))
    for o in orders: print(f"  {'SAT' if o['side']=='sell' else 'AL '} {o['symbol']:5s} {o['usd']:>12,.2f} $" + (" (tamamı)" if o.get('close_all') else ""))
    if not orders: print("  İşlem yok.")
    open_orders = api("GET", "/v2/orders", params={"status": "open"})
    done_file = os.path.join(HERE, "alpaca_son_gun.txt")
    last_done = open(done_file).read().strip() if os.path.exists(done_file) else ""
    if a.execute and open_orders:
        print(f"  Bekleyen {len(open_orders)} emir var; yeni emir verilmedi."); return
    if a.execute and last_done == day:
        print(f"  {day} sinyali zaten işlendi; yeni emir verilmedi."); return
    if a.execute:
        open(done_file, "w").write(day + "\n")
    if a.execute and orders:
        log = os.path.join(HERE, "alpaca_emirler.csv"); new = not os.path.exists(log)
        with open(log, "a", newline="") as f:
            w = csv.writer(f)
            if new: w.writerow(["zaman_utc", "sinyal_gunu", "sembol", "yon", "tutar_usd", "emir_id", "durum"])
            for o in orders:
                try:
                    r = send(o); oid, st = r.get("id", ""), r.get("status", "gönderildi")
                except Exception as e:
                    oid, st = "", f"HATA: {e}"
                w.writerow([datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), day, o["symbol"], o["side"], o["usd"], oid, st])
                print(f"  -> {o['symbol']} {o['side']}: {st}")

if __name__ == "__main__":
    main()
