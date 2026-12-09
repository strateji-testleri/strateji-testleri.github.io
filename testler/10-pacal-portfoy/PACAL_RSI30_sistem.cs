// =====================================================================
//  PACAL_RSI30 – günlük grafik SİSTEMİ (her hisse için aynı)
//  Strateji Testleri arşivi, Test 10 (Aralık 2026)
//
//  Kurallar (Python portföy testindekiyle aynı):
//   - RSI(14) 30'u aşağıdan yukarı kestiğinde 1 birim al
//     (MaksBirim'e kadar; 1 = ekleme yok, 3 = orijinal paçal)
//   - Her birim eşit TL; ortalama maliyet = toplam TL / toplam adet
//   - Kapanış >= ortalama maliyet x (1 + KarAl)  -> hepsini sat
//   - Kapanış <= ortalama maliyet x (1 - Stop)   -> hepsini sat (Stop = 0 ise kapalı)
//   - Sinyal günün kapanışında oluşur; robot ertesi gün piyasa emriyle uygular
//
//  Çıktılar:
//   Sistem.Yon         : "A" = birim eklendi, "F" = pozisyon kapandı
//   Sistem.SayiListesi : her barda olması gereken birim sayısı (robot bunu okur)
//
//  Kurulum: grafik penceresi > "S" menüsü > SİSTEM TANIMLARI > yeni sistem,
//  adını PACAL_RSI30 koyun, bu kodu yapıştırıp kaydedin. Günlük grafikte çalıştırın.
//
//  Varsayılan: 3 birime kadar paçal + ortalama maliyete göre %10 stop
//  (robotta birim = sermayenin %5'i). Test 10'da bu ayar 2019-26'da yılda %31,9,
//  en büyük düşüş -%10; 8 yılın 7'sinde faizli nakitten iyi. Önce sanal modda izleyin.
// =====================================================================

int   RsiPeriyot = 14;
float RsiSeviye  = 30f;
int   MaksBirim  = 3;      // 3: paçal (varsayılan), 1: ekleme yok
float KarAl      = 0.05f;  // %5
float Stop       = 0.10f;  // %10 (ortalama maliyete göre); 0 yazarsanız stop kapanır
// Bu tarihten önceki alım sinyalleri yok sayılır: robot ilk açıldığında eski döngülerdeki
// pozisyonları birden almaz ve sanal defterle (sanal/sanal_takip.py) aynı yerden başlar.
// Grafikte geçmiş işlemleri görmek için geçici olarak new DateTime(2019, 1, 1) yazın.
DateTime Baslangic = new DateTime(2026, 12, 9);

var V   = Sistem.GrafikVerileri;
var C   = Sistem.GrafikFiyatSec("Kapanis");
var RSI = Sistem.RSI(RsiPeriyot);

var Birim    = Sistem.SayiListesi;   // robotun okuyacağı liste
var OrtMal   = Sistem.Liste(0);      // grafikte ortalama maliyet çizgisi
var Hedef    = Sistem.Liste(0);      // kâr al seviyesi
var StopCiz  = Sistem.Liste(0);      // stop seviyesi

int    n        = 0;     // eldeki birim sayısı
double toplamTL = 0;     // birim başına 1 TL varsayımıyla toplam TL
double toplamAd = 0;     // toplam adet (1 / fiyat toplamı)
string sonYon   = "";

Birim[0] = 0;
for (int i = 1; i < Sistem.BarSayisi; i++)
{
    Birim[i] = n;

    // 1) Elde pozisyon varsa çıkış kontrolü (kapanışa göre)
    if (n > 0)
    {
        double ort = toplamTL / toplamAd;
        bool karAl  = C[i] >= ort * (1 + KarAl);
        bool stopOl = Stop > 0 && C[i] <= ort * (1 - Stop);
        if (karAl || stopOl)
        {
            n = 0; toplamTL = 0; toplamAd = 0;
            Birim[i] = 0;
            Sistem.Yon[i] = "F"; sonYon = "F";
            continue;   // aynı gün yeniden alım yok
        }
    }

    // 2) Alım sinyali: RSI 30'u yukarı kesti
    if (RSI[i - 1] <= RsiSeviye && RSI[i] > RsiSeviye && n < MaksBirim && C[i] > 0
        && V[i].Date.Date >= Baslangic)
    {
        n++;
        toplamTL += 1.0;
        toplamAd += 1.0 / C[i];
        Birim[i] = n;
        Sistem.Yon[i] = "A"; sonYon = "A";
    }

    if (n > 0)
    {
        double ort = toplamTL / toplamAd;
        OrtMal[i]  = (float)ort;
        Hedef[i]   = (float)(ort * (1 + KarAl));
        StopCiz[i] = Stop > 0 ? (float)(ort * (1 - Stop)) : 0f;
    }
}

Sistem.Cizgiler[0].Deger = OrtMal;   Sistem.Cizgiler[0].Aciklama = "Ortalama maliyet";
Sistem.Cizgiler[1].Deger = Hedef;    Sistem.Cizgiler[1].Aciklama = "Kar al";
Sistem.Cizgiler[2].Deger = StopCiz;  Sistem.Cizgiler[2].Aciklama = "Stop";
Sistem.Cizgiler[3].Deger = RSI;      Sistem.Cizgiler[3].Aciklama = "RSI"; Sistem.Cizgiler[3].Panel = 2;
