"""MAG-7 V2 hedefini Alpaca PAPER (sanal) hesabının TAMAMINA uygular.
- Sadece paper-api.alpaca.markets kullanılır; hesap numarası PA ile başlamıyorsa durur.
- Hedef: botun düzeltilmiş sürümü (son 3 günün dilim ortalaması), hesap değerinin %99,5'i üzerinden.
- Hedefte olmayan her pozisyon kapatılır. Hesap değerinin %1'inden küçük ayarlar yapılmaz (tam çıkış hariç).
- Bekleyen emir varsa ya da aynı sinyal günü zaten işlendiyse yeni emir verilmez.
- Alpaca paper ücret almaz; kullanıcının aracı kurumundaki işlem başı 1,5 $ ücret alpaca_ucret.csv'de ayrıca tutulur.
- Kimlik bilgisini proxy ekler (ortamın ağ sırrı: kullanıcı adı = Key ID, şifre = Secret Key).

Kullanım:
  python3 canli/mag7-v2/alpaca_paper.py --plan      # hesabı ve emirleri gösterir, göndermez
  python3 canli/mag7-v2/alpaca_paper.py --execute   # emirleri gönderir
"""
import argparse, csv, datetime, json, os, sys
import requests
import yfinance as yf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sanal import slice_for, SYMS, ASSETS  # botla birebir aynı kurallar

BASE = "https://paper-api.alpaca.markets"   # SADECE paper
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "alpaca_emirler.csv")
GUNLUK = os.path.join(HERE, "alpaca_gunluk.csv")
SON = os.path.join(HERE, "alpaca_son_gun.txt")
CASH_BUFFER = 0.005
MIN_ORDER_PCT = 0.01
FEE_USD = 1.5

def api(method, path, **kw):
    r = requests.request(method, BASE + path, timeout=20, **kw)
    if r.status_code >= 400:
        raise RuntimeError(f"Alpaca {method} {path}: {r.status_code} {r.text[:300]}")
    return r.json() if r.text else {}

def target_weights():
    D = yf.download(SYMS, period="2y", interval="1d", auto_adjust=False, progress=False)
    C = D["Adj Close"].dropna(subset=["SPY"]).ffill()   # botla aynı: düzeltilmiş fiyat
    n = len(C)
    tr = [slice_for(C, n - 3)[0], slice_for(C, n - 2)[0], slice_for(C, n - 1)[0]]
    tgt = {a: sum(t.get(a, 0.0) for t in tr) / 3 for a in ASSETS}
    return {k: v for k, v in tgt.items() if v > 1e-6}, str(C.index[-1].date())

def main():
    ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true"); g.add_argument("--execute", action="store_true")
    a = ap.parse_args()
    acct = api("GET", "/v2/account")
    if not str(acct.get("account_number", "")).startswith("PA"):
        sys.exit("Bu bir paper (sanal) hesap değil; hiçbir emir gönderilmedi.")
    tgt, day = target_weights()
    eq = float(acct["equity"]); inv = eq * (1 - CASH_BUFFER)
    pos = {p["symbol"]: p for p in api("GET", "/v2/positions")}
    print(f"Sinyal günü {day} · hesap değeri {eq:,.2f} $")
    print("Pozisyonlar: " + (", ".join(f"{s} %{float(p['market_value'])/eq*100:.1f}" for s, p in pos.items()) or "yok"))
    print("Hedef: " + ", ".join(f"{s} %{w*100:.1f}" for s, w in sorted(tgt.items(), key=lambda x: -x[1])))
    orders = []
    for s in sorted(set(tgt) | set(pos)):
        have = float(pos[s]["market_value"]) if s in pos else 0.0
        if s not in tgt:
            orders.append({"symbol": s, "side": "sell", "qty": pos[s]["qty"], "usd": round(have, 2)}); continue
        d = tgt[s] * inv - have
        if abs(d) >= max(5.0, MIN_ORDER_PCT * eq):
            orders.append({"symbol": s, "side": "buy" if d > 0 else "sell", "usd": round(abs(d), 2)})
    orders.sort(key=lambda o: o["side"] != "sell")
    for o in orders: print(f"  {'SAT' if o['side']=='sell' else 'AL '} {o['symbol']:5s} {o['usd']:>12,.2f} $" + (" (tamamı)" if "qty" in o else ""))
    if not orders: print("  İşlem yok.")
    if not a.execute: return
    if api("GET", "/v2/orders", params={"status": "open"}):
        print("  Bekleyen emir var; yeni emir verilmedi."); return
    if os.path.exists(SON) and open(SON).read().strip() == day:
        print(f"  {day} sinyali zaten işlendi; yeni emir verilmedi."); return
    new = not os.path.exists(LOG)
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(["zaman_utc", "sinyal_gunu", "sembol", "yon", "tutar_usd", "emir_id", "durum", "ucret_usd"])
        for o in orders:
            body = {"symbol": o["symbol"], "side": o["side"], "type": "market", "time_in_force": "day"}
            if "qty" in o: body["qty"] = o["qty"]
            else: body["notional"] = f"{o['usd']:.2f}"
            try:
                r = api("POST", "/v2/orders", json=body); oid, st, fee = r["id"], r["status"], FEE_USD
            except Exception as e:
                oid, st, fee = "", f"HATA: {e}", 0
            w.writerow([datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), day, o["symbol"], o["side"], o["usd"], oid, st, fee])
            print(f"  -> {o['symbol']} {o['side']}: {st}")
    open(SON, "w").write(day + "\n")
    new = not os.path.exists(GUNLUK)
    with open(GUNLUK, "a") as f:
        if new: f.write("tarih,hesap_usd,hedef\n")
        f.write(f"{day},{eq:.2f},\"{json.dumps({s: round(x, 4) for s, x in tgt.items()})}\"\n")

if __name__ == "__main__":
    main()
