// =====================================================================
//  BTC_SUPERTREND_1S – BTC saatlik grafik, uzun/kısa SuperTrend(21, 5) + %0,5 stop
//  Strateji Testleri arşivi, Test 13 (Aralık 2026)
//
//  Kurallar (Python testindekiyle aynı):
//   - SuperTrend yukarı dönünce AL (A), aşağı dönünce AÇIĞA SAT (S); ters sinyal pozisyonu çevirir
//   - Giriş fiyatına göre %0,5 ters hareket olursa pozisyonu kapat (F) ve bir sonraki dönüşü bekle
//   - Kâr al yok: kazanç trend dönene kadar taşınır
//
//  Test (Binance BTCUSDT 2019-2026, 1x, yön başı %0,07 maliyet):
//   dolar bazında aylık ~%1,6, en büyük düşüş -%24, 8 yılın 8'i artı;
//   isabet sadece %12, en uzun kayıp serisi 38 işlem, en uzun zirve altı 342 gün.
//   Aylık %6 HEDEFİNİ KARŞILAMAZ. Önce sanal modda izleyin.
//
//  Fark: Python testinde giriş sonraki barın açılışında, stop bar içinde stop fiyatından.
//  Burada giriş sinyal barının kapanışı, stop bar içi düşük/yüksekle kontrol edilir.
// =====================================================================

var V = Sistem.GrafikVerileri;
int N = V.Count;

int   Periyot = 21;
float Carpan  = 5.0f;
float Stop    = 0.005f;   // %0,5; 0 yazarsanız stop kapanır

var ATR = new float[N]; var Ust = new float[N]; var Alt = new float[N]; var Trend = new int[N];
var Cizgi = new List<float>();

ATR[0] = V[0].High - V[0].Low;
for (int i = 1; i < N; i++)
{
    float onceki = V[i - 1].Close;
    float tr = Math.Max(V[i].High - V[i].Low, Math.Max(Math.Abs(V[i].High - onceki), Math.Abs(V[i].Low - onceki)));
    ATR[i] = ATR[i - 1] + (tr - ATR[i - 1]) / Periyot;
}
float orta0 = (V[0].High + V[0].Low) / 2;
Ust[0] = orta0 - Carpan * ATR[0]; Alt[0] = orta0 + Carpan * ATR[0]; Trend[0] = 1; Cizgi.Add(Ust[0]);
for (int i = 1; i < N; i++)
{
    float orta = (V[i].High + V[i].Low) / 2;
    float temelUst = orta - Carpan * ATR[i], temelAlt = orta + Carpan * ATR[i];
    Ust[i] = (V[i - 1].Close > Ust[i - 1]) ? Math.Max(temelUst, Ust[i - 1]) : temelUst;
    Alt[i] = (V[i - 1].Close < Alt[i - 1]) ? Math.Min(temelAlt, Alt[i - 1]) : temelAlt;
    if (V[i].Close > Alt[i - 1])      Trend[i] = 1;
    else if (V[i].Close < Ust[i - 1]) Trend[i] = -1;
    else                              Trend[i] = Trend[i - 1];
    Cizgi.Add(Trend[i] == 1 ? Ust[i] : Alt[i]);
}

int poz = 0; float giris = 0;
for (int i = Periyot; i < N; i++)
{
    // 1) stop (giriş barından sonraki barlarda)
    if (poz == 1 && Stop > 0 && V[i].Low <= giris * (1 - Stop))  { Sistem.Yon[i] = "F"; poz = 0; }
    else if (poz == -1 && Stop > 0 && V[i].High >= giris * (1 + Stop)) { Sistem.Yon[i] = "F"; poz = 0; }

    // 2) trend dönüşü: yeni pozisyon (ters pozisyon varsa çevrilir)
    if (Trend[i] == 1 && Trend[i - 1] == -1 && poz != 1)       { Sistem.Yon[i] = "A"; poz = 1;  giris = V[i].Close; }
    else if (Trend[i] == -1 && Trend[i - 1] == 1 && poz != -1) { Sistem.Yon[i] = "S"; poz = -1; giris = V[i].Close; }
}

Sistem.Cizgiler[0].Deger = Cizgi; Sistem.Cizgiler[0].Aciklama = "SuperTrend(21,5)";
