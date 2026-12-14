# tinder-bot

by **yasko**

Tinder web'de (tinder.com) senin yerine kaydıran bot. Tipini bir "karakter düzenleyici" sitesinde ayarlarsın, bot her profilin fotolarını bilgisayarında çalışan bir görsel modelle (CLIP) bu tiplere göre puanlar; tipine benzeyenleri sağa, benzemeyenleri sola kaydırır.

> ⚠️ Tinder'ın kullanım şartları bot kullanımını yasaklar. Hesabın kısıtlanabilir ya da banlanabilir. Kullanım sorumluluğu sende.

## Özellikler

- **Tip ayarlayıcı site** (`http://localhost:9999`): ok tuşlarıyla saç rengi/boyu/tipi, vücut, tarz, gözlük, dövme, ifade seçilir; avatar canlı değişir. 20 tipe kadar kaydedilebilir, profil herhangi birine benziyorsa sağa kaydırılır.
- **Filtreler:** yaş aralığı, en fazla mesafe, bio'da olması / olmaması gereken kelimeler, Türkçe isimlileri sola kaydırma.
- **Zamanlama ve limitler:** çalışma günleri ve saat aralıkları, günlük like / kaydırma limiti. Saat dışında ve limit dolunca Chrome kapanır, saat gelince yeniden açılır.
- **Doğal gezinme:** fotolara tek tek bakar, bio'yu okur gibi kaydırır, karar öncesi duraksar, arada mola verir, 3–5 profilde bir kim olursa olsun sola kaydırır.
- **Canlı izle:** sitedeki ayrı sekmede botun Chrome ekranı ve o an ne yaptığı (fotoğrafa bakıyor, bio okuyor, karar…) görünür.
- **Konum:** Chrome'a konum izni otomatik verilir; sitede koordinat girilirse o konum kullanılır.
- **Eşleşmeler:** sitede eşleşme listesi, seni beğenenlerin sayısı ve botun like → eşleşme oranı.
- **Kayıtlar:** `logs/bot.log` ve her karar için `logs/kararlar.csv` (modelin profilde ne gördüğü dahil).

## Kurulum (Windows)

Gerekenler: **Python 3.11** (torch henüz 3.15'i desteklemiyor) ve **Google Chrome**.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv\Scripts\python.exe -m pip install open_clip_torch flask playwright pillow
```

İlk çalıştırmada görsel model (~600 MB) otomatik iner.

## Kullanım

1. `baslat.bat`'a çift tıkla. Site `http://localhost:9999` adresinde açılır. Siyah konsol penceresini açık bırak.
2. Tiplerini, filtrelerini ve çalışma saatlerini ayarla. Ayarlar otomatik kaydedilir (`config.json`).
3. **Botu başlat**'a bas. Açılan Chrome penceresinde Tinder'a kendin giriş yap.
   - Giriş ekranı takılırsa botu durdur, şu komutla normal bir Chrome açıp oradan giriş yap, sonra botu tekrar başlat:
     ```powershell
     & "C:\Program Files\Google\Chrome\Application\chrome.exe" --user-data-dir="$PWD\tarayici_profili" https://tinder.com
     ```
4. Captcha çıkarsa bot durur ve senin çözmeni bekler.

## Dosyalar

| Dosya | Ne yapar |
|---|---|
| `app.py` | Ayar sitesi (Flask), botu başlatır / durdurur |
| `static/index.html` | Sitenin arayüzü |
| `bot.py` | Chrome'u açar, profilleri okur, karar verir, kaydırır |
| `puanlayici.py` | Fotoları tiplere göre puanlar (CLIP) |
| `ayarlar.py` | Tip özellikleri ve varsayılan ayarlar |
| `turk_isimleri.py` | Türkçe isim tespiti |

`tarayici_profili/` (Tinder oturumun), `logs/` ve `config.json` repoya yüklenmez.

## Lisans

MIT. Telif hakkı ve lisans metni korunduğu sürece kullanmak, değiştirmek ve dağıtmak serbest. Ayrıntılar: [LICENSE](LICENSE).
