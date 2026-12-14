<div align="center">

# 🔥 tinder-bot

**Tipini çiz, gerisini bota bırak.**

Karakter düzenler gibi tipini ayarla; bot Tinder'da profilleri senin yerine gezsin,<br>
fotoğrafları yapay zekâyla puanlasın, tipine benzeyenleri sağa kaydırsın.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-Chrome-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)
![CLIP](https://img.shields.io/badge/AI-CLIP-FF6F00?style=for-the-badge&logo=pytorch&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Site-000000?style=for-the-badge&logo=flask&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-10%2F11-0078D6?style=for-the-badge&logo=windows&logoColor=white)
![License](https://img.shields.io/badge/Lisans-MIT-FD297B?style=for-the-badge)

<img src="docs/tip-editoru.png" alt="Tip editörü" width="420">

<sub>Tip editörü: ok tuşlarıyla özellik seç, avatar anında değişsin.</sub>

</div>

---

> [!WARNING]
> Tinder'ın kullanım şartları bot kullanımını yasaklar. Hesabın kısıtlanabilir ya da banlanabilir. **Kullanım sorumluluğu tamamen sende.**

## ✨ Özellikler

| | Özellik | Açıklama |
|---|---|---|
| 🎨 | **Tip editörü** | Saç rengi, boyu, tipi, vücut, tarz, gözlük, dövme, ifade. Ok tuşlarıyla seç, her özelliğe ★ önem ver. **20 tipe kadar** kaydet. |
| 🧠 | **Yapay zekâ puanlama** | Fotoğraflar bilgisayarında çalışan CLIP modeliyle puanlanır. Bulut yok, ücret yok. |
| 🎯 | **Filtreler** | Yaş aralığı, mesafe, bio'da olması / olmaması gereken kelimeler, Türkçe isim filtresi. |
| ⏰ | **Zamanlama** | Gün ve saat aralıkları, saatlik like / kaydırma limiti. Saat dışında Chrome kapanır, saati gelince kendiliğinden açılır. |
| 🧍 | **İnsan gibi gezinme** | Fotolara tek tek bakar, bio'yu okur gibi kaydırır, karar öncesi duraksar, arada mola verir, 3–5 profilde bir rastgele sola kaydırır. |
| 📺 | **Canlı izle** | Botun Chrome ekranını ve o an ne yaptığını sitede canlı izle. |
| 💘 | **Eşleşmeler** | Eşleşme listesi, seni beğenenlerin sayısı, botun like → eşleşme oranı. |
| 📍 | **Konum** | Chrome'a konum izni otomatik verilir; istersen koordinat gir. |
| 📝 | **Kayıtlar** | Her karar, puanı ve modelin profilde ne gördüğüyle birlikte `logs/kararlar.csv`'ye yazılır. |

## 🧠 Nasıl çalışır?

```mermaid
flowchart LR
    A[🕐 Çalışma saati mi?] -->|Evet| B[🌐 Chrome açılır]
    A -->|Hayır| Z[😴 Chrome kapalı bekler]
    B --> C[📸 Fotolara bakar]
    C --> D[📖 Bio'yu okur]
    D --> E{🎯 Filtrelerden<br>geçti mi?}
    E -->|Hayır| L[👈 Sola]
    E -->|Evet| F[🧠 CLIP her tipe<br>puan verir]
    F --> G{En iyi puan<br>≥ eşik?}
    G -->|Evet| R[👉 Sağa ❤]
    G -->|Hayır| L
    R --> H[⏳ Bekle / mola]
    L --> H
    H --> A
```

Bot her profilin fotoğraflarını CLIP'e verir ve modelin "uzun dalgalı kumral saç", "fit", "gülümseyen" gibi tariflere ne kadar benzediğini ölçer. Profil, tiplerinden **en çok benzediği** tipin puanını alır. Bu puan eşiği geçerse sağa kaydırılır.

## 📦 Hızlı başlangıç (exe)

Python kurmana gerek yok:

1. [**Releases**](https://github.com/YaskoBerk1938/tinder-bot/releases/latest) sayfasından `TinderBot-windows.zip` dosyasını indir.
2. Zip'i bir klasöre çıkar.
3. **`TinderBot.exe`**'ye çift tıkla → site <http://localhost:9999> adresinde açılır.

> [!NOTE]
> - Bilgisayarında **Google Chrome** kurulu olmalı.
> - Exe imzalı olmadığı için Windows SmartScreen uyarı verebilir: **Ek bilgi → Yine de çalıştır**.
> - İlk çalıştırmada görsel model (~600 MB) iner. Ayarların, logların ve Chrome profilin exe'nin yanındaki klasörde durur.

## 🚀 Kurulum (kaynak koddan)

**Gerekenler:** Windows, **Python 3.11** ve **Google Chrome**.

```powershell
git clone https://github.com/YaskoBerk1938/tinder-bot.git
cd tinder-bot
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv\Scripts\python.exe -m pip install open_clip_torch flask playwright pillow
```

> [!NOTE]
> İlk çalıştırmada görsel model (~600 MB) otomatik iner.

## 🎮 Kullanım

1. **`baslat.bat`**'a çift tıkla → site <http://localhost:9999> adresinde açılır. Siyah konsol penceresini açık bırak.
2. Tiplerini, filtrelerini ve çalışma saatlerini ayarla. Her şey otomatik kaydedilir.
3. **Botu başlat**'a bas, açılan Chrome penceresinde Tinder'a kendin giriş yap.
4. **Canlı izle** sekmesinden botu izle. 🍿

### ⌨️ Tip editörü kısayolları

| Tuş | Ne yapar |
|---|---|
| <kbd>↑</kbd> <kbd>↓</kbd> | Özellik seç |
| <kbd>←</kbd> <kbd>→</kbd> | Değeri değiştir |
| <kbd>1</kbd> <kbd>2</kbd> <kbd>3</kbd> | Önem (★) |
| <kbd>Q</kbd> <kbd>E</kbd> | Tipler arasında geç |

<details>
<summary>🛠️ Giriş ekranı takılıyorsa</summary>

Botu durdur, şu komutla normal bir Chrome açıp oradan giriş yap, sonra botu tekrar başlat:

```powershell
& "C:\Program Files\Google\Chrome\Application\chrome.exe" --user-data-dir="$PWD\tarayici_profili" https://tinder.com
```

</details>

<details>
<summary>🧩 Captcha çıkarsa</summary>

Bot durur ve Chrome penceresinde senin çözmeni bekler. Çözünce kaldığı yerden devam eder.

</details>

## 📁 Proje yapısı

```
tinder-bot/
├── tinder_bot.py     # exe giriş noktası (site ya da --bot)
├── app.py            # Ayar sitesi (Flask), botu başlatır / durdurur
├── bot.py            # Chrome'u açar, profilleri okur, karar verir, kaydırır
├── puanlayici.py     # Fotoğrafları tiplere göre puanlar (CLIP)
├── ayarlar.py        # Tip özellikleri ve varsayılan ayarlar
├── turk_isimleri.py  # Türkçe isim tespiti
├── static/
│   └── index.html    # Sitenin arayüzü
└── baslat.bat        # Tek tıkla başlat
```

> [!IMPORTANT]
> `tarayici_profili/` (Tinder oturumun), `logs/` ve `config.json` **asla** repoya yüklenmez (`.gitignore`).

## 📜 Lisans

[MIT](LICENSE): telif hakkı ve lisans metni korunduğu sürece kullanmak, değiştirmek ve dağıtmak serbest.

---

<div align="center">

**yasko** tarafından ❤️ ile yapıldı

</div>
