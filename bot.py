"""Tinder web botu. Ayar sitesinden başlatılır (app.py)."""
import csv
import datetime as dt
import hashlib
import io
import json
import os
import random
import re
import sys
import time
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

from ayarlar import DILLER, KOK, yukle
from puanlayici import Puanlayici, ozet, tip_puani
from turk_isimleri import turkce_isim

LOG = KOK / "logs"
LOG.mkdir(exist_ok=True)
SAYAC = LOG / "sayac.json"
KARARLAR = LOG / "kararlar.csv"
ESLESMELER = LOG / "eslesmeler.json"
BEGENEN = LOG / "begenen.json"
CANLI = LOG / "canli.json"
CANLI_RESIM = LOG / "canli.jpg"
ESLESME_YAZISI = ["s a match", "eşleştiniz"]  # "It's/It’s a Match", "EŞLEŞTİNİZ"
RECS = "https://tinder.com/app/recs"
MOLA_ARASI = (12, 30)   # kaç profilde bir mola
MOLA_DAKIKA = (2, 10)   # mola süresi
ZORLA_SOL = (3, 5)      # kaç profilde bir, kim olursa olsun sola

BEGENI_BITTI = ["out of likes", "beğeni hakkın", "beğenilerin bitti"]
PROFIL_BITTI = ["no one new", "run out of potential matches", "yeni kimse yok", "etrafında yeni kimse"]


def log(mesaj):
    satir = f"[{dt.datetime.now():%H:%M:%S}] {mesaj}"
    print(satir, flush=True)
    with open(LOG / "bot.log", "a", encoding="utf-8") as f:
        f.write(satir + "\n")


def sayac_oku():
    bugun = dt.date.today().isoformat()
    s = json.loads(SAYAC.read_text(encoding="utf-8")) if SAYAC.exists() else {}
    s = s if s.get("tarih") == bugun else {"tarih": bugun, "like": 0, "kaydirma": 0}
    s.setdefault("eslesme", 0)
    saat = dt.datetime.now().strftime("%Y-%m-%dT%H")
    if s.get("saat") != saat:  # yeni saat: saatlik sayaçlar sıfırlanır
        s.update(saat=saat, saat_like=0, saat_kaydirma=0)
    return s


def json_oku(yol, varsayilan):
    return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else varsayilan


def json_yaz(yol, veri):
    yol.write_text(json.dumps(veri, ensure_ascii=False, indent=1), encoding="utf-8")


_son_resim = 0


def canli(durum, page=None, acik=True):
    """Sitedeki Canlı sekmesi için o anki durumu ve Chrome'un ekran görüntüsünü kaydeder."""
    global _son_resim
    if page is not None:
        try:
            gecici = LOG / "canli_yeni.jpg"
            page.screenshot(path=str(gecici), type="jpeg", quality=60)
            os.replace(gecici, CANLI_RESIM)  # site yarım dosya görmesin
            _son_resim = time.time()
        except Exception:
            pass  # görüntü alınamazsa bot durmasın
    try:
        json_yaz(CANLI, {"durum": durum, "zaman": dt.datetime.now().strftime("%H:%M:%S"),
                         "acik": acik, "resim": _son_resim})
    except Exception:
        pass


def yanitlari_isle(yanitlar):
    """Tinder sayfasının kendi çektiği eşleşme / beğeni verisini kaydeder (ek istek atılmaz)."""
    for r in yanitlar:
        try:
            if "/v2/matches" in r.url:
                kayit = json_oku(ESLESMELER, {})
                for m in r.json()["data"]["matches"]:
                    p = m.get("person") or {}
                    foto = (p.get("photos") or [{}])[0].get("url", "")
                    dogum = p.get("birth_date", "")[:4]
                    kayit[m["_id"]] = {
                        "ad": p.get("name", "?"), "foto": foto,
                        "yas": dt.date.today().year - int(dogum) if dogum.isdigit() else None,
                        "tarih": m.get("created_date", "")[:10],
                    }
                json_yaz(ESLESMELER, kayit)
            elif "/v2/fast-match/count" in r.url:
                json_yaz(BEGENEN, {"sayi": r.json()["data"]["count"],
                                   "zaman": dt.datetime.now().isoformat(timespec="minutes")})
        except Exception:
            pass  # format değişirse bot durmasın
    yanitlar.clear()


def calisma_saati(cfg):
    simdi = dt.datetime.now()
    if simdi.weekday() not in cfg["zaman"]["gunler"]:
        return False
    t = simdi.strftime("%H:%M")
    for a in cfg["zaman"]["araliklar"]:
        if a["bas"] <= a["bit"]:
            if a["bas"] <= t < a["bit"]:
                return True
        elif t >= a["bas"] or t < a["bit"]:  # gece yarısını geçen aralık, örn. 22:00-02:00
            return True
    return False


def sayfa_metni(page):
    main = page.locator("main")
    return kucuk(main.first.inner_text() if main.count() else page.inner_text("body"))


def kucuk(metin):
    return metin.lower().replace("̇", "")  # "İ".lower() = "i̇" olmasın


def ayristir(metin):
    # Tinder isim ve yaşı bitişik yazıyor: "nellija19" (bazen "ayşe 24")
    ust = re.search(r"(?m)^\s*([^\d\n]{1,40}?)\s*(1[89]|[2-9]\d)\s*$", metin)
    km = re.search(r"(\d+)\s*(?:km|kilomet)", metin)
    mil = re.search(r"(\d+)\s*(?:miles?|mil)\b", metin)
    mesafe = int(km.group(1)) if km else round(int(mil.group(1)) * 1.6) if mil else None
    return {"isim": ust.group(1).strip() if ust else None,
            "yas": int(ust.group(2)) if ust else None, "mesafe": mesafe}


DIL_BASLIGI = re.compile(r"(?:bildiğim diller|languages i know)\s*\n((?:.*\n?){1,8})")


def bildigi_diller(metin):
    """Profildeki "Bildiğim diller" kısmının altındaki birkaç satır; kısım yoksa None."""
    m = DIL_BASLIGI.search(metin)
    return m.group(1) if m else None


def filtre_kontrol(bilgi, metin, f):
    if f.get("turk_isim_sola") and bilgi["isim"] and turkce_isim(bilgi["isim"]):
        return False, f"Türkçe isim ({bilgi['isim']})"
    if bilgi["yas"] and not f["yas_min"] <= bilgi["yas"] <= f["yas_max"]:
        return False, f"yaş {bilgi['yas']}"
    if bilgi["mesafe"] is not None and bilgi["mesafe"] > f["mesafe_max"]:
        return False, f"mesafe {bilgi['mesafe']} km"
    for k in f["bio_olmasin"]:
        if k in metin:
            return False, f"bio'da '{k}' var"
    if f["bio_olmali"] and not any(k in metin for k in f["bio_olmali"]):
        return False, "bio'da istenen kelime yok"
    if f.get("dil") in DILLER:
        diller = bildigi_diller(metin)
        if diller is not None and not any(kucuk(ad) in diller for ad in DILLER[f["dil"]]):
            return False, f"{DILLER[f['dil']][1]} bilmiyor"
    return True, ""


def fotolar(page, adet):
    """Fotoları tek tek gezer; her birinde birkaç saniye durur. Bazen ayarlanandan 1-2 fazla bakar."""
    main = page.locator("main")
    hedef = main.first if main.count() else page
    resimler = []
    adet += random.choice([0, 0, 1, 2])
    for i in range(adet):
        time.sleep(random.uniform(1.2, 3.5))  # fotoya bakma süresi
        canli(f"Fotoğraf {i + 1}/{adet} inceleniyor", page)
        resimler.append(Image.open(io.BytesIO(hedef.screenshot())))
        if i < adet - 1:
            page.keyboard.press("Space")  # sonraki foto
    return resimler


def profili_oku(page):
    """Profili açar, bioyu birkaç adımda aşağı kaydırıp uzunluğuna göre okur, kapatır."""
    page.keyboard.press("ArrowUp")
    time.sleep(random.uniform(1.0, 2.0))
    canli("Profil açıldı, bio okunuyor", page)
    metin = sayfa_metni(page)
    vp = page.viewport_size
    page.mouse.move(vp["width"] * random.uniform(0.55, 0.65), vp["height"] * random.uniform(0.45, 0.6))
    okuma = min(len(metin) / random.uniform(20, 35), 12)  # ~ saniyede 20-35 karakter, en fazla 12 sn
    adim = random.randint(2, 4)
    for i in range(adim):
        page.mouse.wheel(0, random.randint(180, 420))
        time.sleep(okuma / adim + random.uniform(0.3, 1.0))
        canli(f"Bio okunuyor ({i + 1}/{adim})", page)
    if random.random() < 0.3:  # bazen fotolara geri döner gibi yukarı kaydır
        page.mouse.wheel(0, -random.randint(300, 700))
        time.sleep(random.uniform(0.8, 2.0))
    metin = max(metin, sayfa_metni(page), key=len)  # kaydırınca yüklenen kısımlar dahil
    page.keyboard.press("ArrowDown")
    time.sleep(random.uniform(0.5, 1.2))
    return metin


def engel_var(page):
    return any("arkoselabs" in fr.url or "captcha" in fr.url for fr in page.frames)


def giris_bekle(page):
    uyardi = False
    girisli = 'a[href*="/app/profile"], a[href*="/app/matches"]'  # sadece giriş yapınca görünür
    while "/app/" not in page.url or page.locator(girisli).count() == 0:
        if not uyardi:
            log("Açılan pencerede Tinder'a kendin giriş yap. Giriş yapınca bot devam edecek.")
            uyardi = True
        canli("Giriş bekleniyor: Chrome penceresinden Tinder'a giriş yap", page)
        time.sleep(3)


def karar_kaydet(satir):
    yeni = not KARARLAR.exists()
    with open(KARARLAR, "a", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        if yeni:
            w.writerow(["zaman", "karar", "yas", "mesafe_km", "puan", "sebep", "modelin_gordugu", "eslesme"])
        w.writerow(satir)


def bekleme_nedeni(cfg, s):
    L = cfg["limit"]
    if not calisma_saati(cfg):
        return "Çalışma saati dışında"
    if s["saat_like"] >= L["saatlik_like"]:
        return "Bu saatin like limiti doldu"
    if s["saat_kaydirma"] >= L["saatlik_kaydirma"]:
        return "Bu saatin kaydırma limiti doldu"
    return None


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    model_klasoru = Path.home() / ".cache/huggingface/hub/models--laion--CLIP-ViT-B-32-laion2B-s34B-b79K"
    if model_klasoru.exists():
        log("Bot başlıyor, model diskten yükleniyor...")
    else:
        log("Bot başlıyor, model ilk kez indiriliyor (~600 MB, sadece bir kere)...")
    puanlayici = Puanlayici()

    with sync_playwright() as p:
        son = None
        while True:
            neden = bekleme_nedeni(yukle(), sayac_oku())
            if neden:  # Chrome kapalıyken bekle
                if neden != son:
                    log(f"{neden}, Chrome kapalı bekliyorum.")
                    son = neden
                canli(f"{neden}, Chrome kapalı bekliyor", acik=False)
                time.sleep(60)
                continue
            son = None
            try:
                if oturum(p, puanlayici) == "begeni_bitti":
                    canli("Tinder beğeni hakkı bitti, 1 saat Chrome kapalı bekleniyor", acik=False)
                    time.sleep(3600)
            except Exception as e:  # pencere kapatıldı vb. — çökmek yerine yeniden aç
                log(f"Hata: {(str(e).splitlines() or ['?'])[0][:150]} | 1 dk sonra Chrome'u yeniden açıyorum.")
                canli("Hata oldu, Chrome 1 dk sonra yeniden açılacak", acik=False)
                time.sleep(60)


def oturum(p, puanlayici):
    """Chrome'u açar; çalışma saati bitince ya da limit dolunca kapatıp döner."""
    # Konum izni her zaman verilir (yoksa Tinder kimseyi göstermez).
    # Sitede koordinat girildiyse o kullanılır, girilmediyse Chrome'un/Windows'un kendi konumu.
    konum = yukle().get("konum") or {}
    ek = {"permissions": ["geolocation"]}
    if konum.get("enlem") and konum.get("boylam"):
        ek["geolocation"] = {"latitude": konum["enlem"], "longitude": konum["boylam"]}

    canli("Chrome açılıyor")
    ctx = p.chromium.launch_persistent_context(
        str(KOK / "tarayici_profili"), headless=False, channel="chrome",  # bilgisayardaki Chrome, ayrı profil
        viewport={"width": 1280, "height": 860}, locale="tr-TR", **ek)
    try:
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        yanitlar = []
        page.on("response", lambda r: yanitlar.append(r) if "api.gotinder.com" in r.url else None)
        page.goto(RECS)
        time.sleep(5)
        giris_bekle(page)
        log("Giriş tamam.")

        son_hash, ayni, debug_yazildi, captcha_uyardi = None, 0, False, False
        mola_sayaci = random.randint(*MOLA_ARASI)
        zorla_sol = random.randint(*ZORLA_SOL)
        son_like, gecmeyen, like_sonrasi = None, 0, ""
        while True:
            yanitlari_isle(yanitlar)
            cfg = yukle()  # siteden yapılan değişiklikler anında geçerli
            L, s = cfg["limit"], sayac_oku()

            neden = bekleme_nedeni(cfg, s)
            if neden:
                log(f"{neden}, Chrome'u kapatıyorum.")
                canli(f"{neden}, Chrome kapanıyor", page)
                return
            if engel_var(page):
                if not captcha_uyardi:
                    log("Doğrulama (captcha) çıktı: pencerede kendin çöz, sonra devam ederim.")
                    captcha_uyardi = True
                canli("Captcha çıktı: Chrome penceresinde kendin çöz", page)
                time.sleep(30)
                continue
            captcha_uyardi = False

            if "/app/recs" not in page.url:
                page.goto(RECS)
                time.sleep(5)
                giris_bekle(page)

            metin = sayfa_metni(page)
            if any(k in metin for k in BEGENI_BITTI):
                log("Tinder beğeni hakkın bitti diyor, 1 saat bekliyorum.")
                canli("Tinder beğeni hakkı bitti, 1 saat bekleniyor", page)
                page.keyboard.press("Escape")
                time.sleep(3600)
                continue
            if any(k in metin for k in PROFIL_BITTI):
                log("Yakında yeni profil kalmadı, 15 dk sonra tekrar bakarım.")
                canli("Yakında yeni profil yok, 15 dk bekleniyor", page)
                time.sleep(900)
                page.reload()
                continue

            # --- profili oku ---
            resimler = fotolar(page, max(1, L["foto_sayisi"]))
            h = hashlib.md5(resimler[0].tobytes()).hexdigest()
            if h == son_hash:  # yeni kart gelmedi (popup ya da yükleniyor)
                ayni += 1
                page.keyboard.press("Escape")
                if ayni >= 3:
                    log("Ekran değişmiyor, sayfayı yeniliyorum.")
                    page.reload()
                    ayni = 0
                time.sleep(5)
                continue
            son_hash, ayni = h, 0

            metin = profili_oku(page)

            if not debug_yazildi:  # sorun olursa bakmak için ilk profilin ham hali
                resimler[0].save(LOG / "debug_foto.png")
                (LOG / "debug_metin.txt").write_text(metin, encoding="utf-8")
                debug_yazildi = True

            # --- karar ---
            bilgi = ayristir(metin)
            kisi = (bilgi["isim"], bilgi["yas"], bilgi["mesafe"])
            tekrar = bilgi["isim"] is not None and kisi == son_like  # like'tan sonra aynı kişi: like geçmemiş
            gecmeyen = gecmeyen + 1 if tekrar else 0
            if tekrar:  # geçmeyen like sayılmasın
                for k in ("like", "kaydirma", "saat_like", "saat_kaydirma"):
                    s[k] = max(0, s[k] - 1)
                SAYAC.write_text(json.dumps(s), encoding="utf-8")
                (LOG / "debug_begeni.txt").write_text(like_sonrasi, encoding="utf-8")
                if gecmeyen >= 2:
                    log("Like'lar geçmiyor, Tinder beğeni hakkın bitmiş görünüyor. Chrome'u kapatıp 1 saat bekliyorum.")
                    return "begeni_bitti"

            begen, sebep = filtre_kontrol(bilgi, metin, cfg["filtre"])
            puan, gorulen = "", ""
            if tekrar:
                begen, sebep = True, "önceki like geçmedi, tekrar deniyorum"
            elif begen:
                tahmin = puanlayici.tahmin(resimler)
                puan, en_iyi = max((tip_puani(tahmin, t["ozellik"]), t["ad"]) for t in cfg["tipler"])
                gorulen = ozet(tahmin)
                begen = puan >= cfg["esik"]
                sebep = f"en yakın tip '{en_iyi}' puan {puan}/{cfg['esik']}"

            zorla_sol -= 1
            if zorla_sol <= 0:
                zorla_sol = random.randint(*ZORLA_SOL)
                if begen and not tekrar:
                    begen, sebep = False, sebep + " → rastgele sola"

            canli(f"Karar: {'SAĞ ❤' if begen else 'SOL ✗'} | {bilgi['isim'] or '?'} | {sebep}", page)
            time.sleep(random.uniform(0.6, 2.5))  # karar vermeden önce kısa duraksama
            page.keyboard.press("ArrowRight" if begen else "ArrowLeft")
            time.sleep(1.5)
            like_sonrasi = kucuk(page.inner_text("body")) if begen else ""
            son_like = kisi if begen else None
            eslesti = any(k in like_sonrasi for k in ESLESME_YAZISI)
            if eslesti:
                canli(f"EŞLEŞME! 🎉 {bilgi['isim'] or ''}", page)
                time.sleep(random.uniform(2, 4))  # eşleşme ekranına biraz bak
            page.keyboard.press("Escape")  # "It's a Match" vb. popup'ı kapat

            s["kaydirma"] += 1
            s["like"] += begen
            s["saat_kaydirma"] += 1
            s["saat_like"] += begen
            s["eslesme"] += eslesti
            SAYAC.write_text(json.dumps(s), encoding="utf-8")
            karar = "SAĞ" if begen else "SOL"
            if eslesti:
                log("EŞLEŞME! 🎉")
            log(f"{karar} | {bilgi['isim'] or '?'}, {bilgi['yas'] or '?'} | {bilgi['mesafe'] if bilgi['mesafe'] is not None else '?'} km | {sebep}"
                + (f" | {gorulen}" if gorulen else ""))
            karar_kaydet([dt.datetime.now().isoformat(timespec="seconds"), karar, bilgi["yas"],
                          bilgi["mesafe"], puan, sebep, gorulen, int(eslesti)])

            bekle = random.uniform(L["bekle_min"], max(L["bekle_min"], L["bekle_max"]))
            canli(f"Sonraki profil için {bekle:.0f} sn bekleniyor", page)
            time.sleep(bekle)

            mola_sayaci -= 1
            if mola_sayaci <= 0:  # birkaç profilde bir telefonu bırakmış gibi mola
                dk = random.uniform(*MOLA_DAKIKA)
                log(f"Mola: {dk:.0f} dk.")
                canli(f"Mola: {dk:.0f} dk", page)
                time.sleep(dk * 60)
                mola_sayaci = random.randint(*MOLA_ARASI)
    finally:
        try:
            ctx.close()
        except Exception:
            pass  # pencere zaten kapatılmışsa


if __name__ == "__main__":
    main()
