"""MAG-7 V2 hedefini Alpaca PAPER (sanal) hesabında 10.000 $'lık ayrı bir KASA ile uygular.
- Sadece paper-api.alpaca.markets kullanılır; hesap numarası PA ile başlamıyorsa durur.
- Kasa, hesabın geri kalanından ayrı izlenir (alpaca_kasa.json): botun hisse adetleri ve nakdi.
  Hesaptaki diğer pozisyonlara dokunulmaz.
- Her emir için kasadan sanal 1,5 $ ücret düşülür (gerçek aracı kurum ücreti); kasanın %1'inden küçük ayarlar yapılmaz.
- Kimlik bilgisini proxy ekler (ortamın ağ sırrı: kullanıcı adı = Key ID, şifre = Secret Key).

Kullanım:
  python3 canli/mag7-v2/alpaca_paper.py --plan      # kasayı ve emirleri gösterir, göndermez
  python3 canli/mag7-v2/alpaca_paper.py --execute   # emirleri gönderir
"""
import argparse, csv, datetime, json, os, sys
import requests
import yfinance as yf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sanal import slice_for, SYMS, ASSETS  # botla birebir aynı kurallar

BASE = "https://paper-api.alpaca.markets"   # SADECE paper
HERE = os.path.dirname(os.path.abspath(__file__))
KASA = os.path.join(HERE, "alpaca_kasa.json")
LOG = os.path.join(HERE, "alpaca_emirler.csv")
GUNLUK = os.path.join(HERE, "alpaca_gunluk.csv")
FEE_USD = 1.5          # kullanıcının gerçek aracı kurumunda işlem başı ücret; kasadan sanal olarak düşülür
MIN_ORDER_PCT = 0.01   # kasanın %1'inden küçük ayarlar yapılmaz (tam çıkış hariç)

def api(method, path, **kw):
    r = requests.request(method, BASE + path, timeout=20, **kw)
    if r.status_code >= 400:
        raise RuntimeError(f"Alpaca {method} {path}: {r.status_code} {r.text[:300]}")
    return r.json() if r.text else {}

def prices_and_target():
    D = yf.download(SYMS, period="2y", interval="1d", auto_adjust=False, progress=False)
    C = D["Adj Close"].dropna(subset=["SPY"]).ffill()      # sinyal: botla aynı, düzeltilmiş fiyat
    raw = D["Close"].dropna(subset=["SPY"]).ffill()        # kasa değeri: gerçek kapanış
    n = len(C)
    tr = [slice_for(C, n - 3)[0], slice_for(C, n - 2)[0], slice_for(C, n - 1)[0]]
    tgt = {a: sum(t.get(a, 0.0) for t in tr) / 3 for a in ASSETS}
    return {k: v for k, v in tgt.items() if v > 1e-6}, raw.iloc[-1], str(C.index[-1].date())

def reconcile(k):
    """Bekleyen kasa emirlerinin gerçekleşen adet ve fiyatını kasaya işler. Hâlâ bekleyen varsa False."""
    still = []
    for p in k["bekleyen"]:
        o = api("GET", f"/v2/orders/{p['id']}")
        if o["status"] in ("filled", "canceled", "expired", "rejected"):
            q = float(o.get("filled_qty") or 0); px = float(o.get("filled_avg_price") or 0)
            sgn = 1 if o["side"] == "buy" else -1
            k["adet"][o["symbol"]] = k["adet"].get(o["symbol"], 0.0) + sgn * q
            k["nakit"] -= sgn * q * px
        else:
            still.append(p)
    k["bekleyen"] = still
    return not still

def main():
    ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--plan", action="store_true"); g.add_argument("--execute", action="store_true")
    a = ap.parse_args()
    account = api("GET", "/v2/account")
    if not str(account.get("account_number", "")).startswith("PA"):
        sys.exit("Bu bir paper (sanal) hesap değil; hiçbir emir gönderilmedi.")
    k = json.load(open(KASA))
    ok = reconcile(k)
    tgt, px, day = prices_and_target()
    val = k["nakit"] + sum(q * float(px[s]) for s, q in k["adet"].items())
    print(f"Sinyal günü {day} · kasa değeri {val:,.2f} $ (başlangıç {k['baslangic_usd']:,.0f} $, {val/k['baslangic_usd']-1:+.2%})")
    print("Kasa: " + ", ".join(f"{s} {q:.4f} adet" for s, q in k["adet"].items() if abs(q) > 1e-6) + f", nakit {k['nakit']:,.2f} $, ödenen ücret {k.get('ucret_toplam', 0):.2f} $")
    print("Hedef: " + ", ".join(f"{s} %{w*100:.1f}" for s, w in sorted(tgt.items(), key=lambda x: -x[1])))
    if not ok:
        json.dump(k, open(KASA, "w"), indent=2)
        print("  Kasanın bekleyen emri var; yeni emir verilmedi."); return
    orders = []
    for s in sorted(set(tgt) | set(k["adet"])):
        have = k["adet"].get(s, 0.0) * float(px[s]); want = tgt.get(s, 0.0) * val; d = want - have
        if s not in tgt and k["adet"].get(s, 0) > 1e-6:
            orders.append({"symbol": s, "side": "sell", "qty": round(k["adet"][s], 9), "usd": round(have, 2)})
        elif abs(d) >= max(5.0, MIN_ORDER_PCT * val):
            orders.append({"symbol": s, "side": "buy" if d > 0 else "sell", "usd": round(abs(d), 2)})
    orders.sort(key=lambda o: o["side"] != "sell")
    for o in orders: print(f"  {'SAT' if o['side']=='sell' else 'AL '} {o['symbol']:5s} {o['usd']:>10,.2f} $")
    if not orders: print("  İşlem yok.")
    if a.execute:
        if k.get("son_gun") == day:
            print(f"  {day} sinyali zaten işlendi; yeni emir verilmedi."); json.dump(k, open(KASA, "w"), indent=2); return
        new = not os.path.exists(LOG)
        with open(LOG, "a", newline="") as f:
            w = csv.writer(f)
            if new: w.writerow(["zaman_utc", "sinyal_gunu", "sembol", "yon", "tutar_usd", "emir_id", "durum"])
            for o in orders:
                body = {"symbol": o["symbol"], "side": o["side"], "type": "market", "time_in_force": "day"}
                if "qty" in o: body["qty"] = f"{o['qty']}"
                else: body["notional"] = f"{o['usd']:.2f}"
                try:
                    r = api("POST", "/v2/orders", json=body); oid, st = r["id"], r["status"]
                    k["bekleyen"].append({"id": oid, "symbol": o["symbol"], "side": o["side"]})
                    k["nakit"] -= FEE_USD; k["ucret_toplam"] = k.get("ucret_toplam", 0.0) + FEE_USD
                except Exception as e:
                    oid, st = "", f"HATA: {e}"
                w.writerow([datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), day, o["symbol"], o["side"], o["usd"], oid, st])
                print(f"  -> {o['symbol']} {o['side']}: {st}")
        k["son_gun"] = day
        new = not os.path.exists(GUNLUK)
        with open(GUNLUK, "a") as f:
            if new: f.write("tarih,kasa_usd,getiri,hedef\n")
            f.write(f"{day},{val:.2f},{val/k['baslangic_usd']-1:.4f},\"{json.dumps({s: round(w,4) for s, w in tgt.items()})}\"\n")
    json.dump(k, open(KASA, "w"), indent=2)

if __name__ == "__main__":
    main()
