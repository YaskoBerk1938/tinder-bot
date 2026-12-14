"""Tip özellikleri, varsayılan ayarlar ve config.json okuma/yazma."""
import json
import sys
from pathlib import Path

if getattr(sys, "frozen", False):  # exe olarak çalışıyor
    KOK = Path(sys.executable).parent   # ayarlar, loglar, Chrome profili exe'nin yanında
    KAYNAK = Path(sys._MEIPASS)         # paketin içindeki dosyalar (site)
else:
    KOK = KAYNAK = Path(__file__).parent
DOSYA = KOK / "config.json"

# Her seçenek: ekranda görünen ad, avatar için renk/ipucu, model için İngilizce tarif
OZELLIKLER = [
    {"key": "sac_rengi", "ad": "Saç rengi", "secenekler": [
        {"ad": "Sarışın", "renk": "#e8c872", "prompt": "a photo of a woman with blonde hair"},
        {"ad": "Kumral", "renk": "#a0673a", "prompt": "a photo of a woman with light brown hair"},
        {"ad": "Koyu kahve", "renk": "#4a2c1a", "prompt": "a photo of a woman with dark brown hair"},
        {"ad": "Siyah", "renk": "#151012", "prompt": "a photo of a woman with black hair"},
        {"ad": "Kızıl", "renk": "#b8461f", "prompt": "a photo of a woman with red ginger hair"},
        {"ad": "Renkli boyalı", "renk": "#c05ad8", "prompt": "a photo of a woman with dyed pink or blue colorful hair"},
    ]},
    {"key": "sac_boyu", "ad": "Saç boyu", "secenekler": [
        {"ad": "Kısa", "prompt": "a photo of a woman with short hair"},
        {"ad": "Omuz hizası", "prompt": "a photo of a woman with shoulder-length hair"},
        {"ad": "Uzun", "prompt": "a photo of a woman with long hair"},
    ]},
    {"key": "sac_tipi", "ad": "Saç tipi", "secenekler": [
        {"ad": "Düz", "prompt": "a photo of a woman with straight hair"},
        {"ad": "Dalgalı", "prompt": "a photo of a woman with wavy hair"},
        {"ad": "Kıvırcık", "prompt": "a photo of a woman with curly hair"},
    ]},
    {"key": "vucut", "ad": "Vücut", "secenekler": [
        {"ad": "İnce", "prompt": "a photo of a slim woman"},
        {"ad": "Fit / atletik", "prompt": "a photo of an athletic fit woman"},
        {"ad": "Normal", "prompt": "a photo of a woman with an average body"},
        {"ad": "Dolgun", "prompt": "a photo of a curvy woman"},
    ]},
    {"key": "tarz", "ad": "Tarz", "secenekler": [
        {"ad": "Spor / rahat", "renk": "#7d8a99", "prompt": "a photo of a woman wearing casual sporty clothes"},
        {"ad": "Şık / klasik", "renk": "#1d1d26", "prompt": "a photo of a woman wearing elegant classy clothes"},
        {"ad": "Alternatif / rock", "renk": "#3b1f3f", "prompt": "a photo of a woman with an alternative gothic rock style"},
        {"ad": "Doğal / sade", "renk": "#d8c3a0", "prompt": "a photo of a woman with a natural look and no makeup"},
        {"ad": "Glam / makyajlı", "renk": "#c2183c", "prompt": "a photo of a woman with glamorous heavy makeup"},
    ]},
    {"key": "gozluk", "ad": "Gözlük", "secenekler": [
        {"ad": "Gözlüklü", "prompt": "a photo of a woman wearing glasses"},
        {"ad": "Gözlüksüz", "prompt": "a photo of a woman without glasses"},
    ]},
    {"key": "dovme", "ad": "Dövme", "secenekler": [
        {"ad": "Dövmeli", "prompt": "a photo of a woman with visible tattoos"},
        {"ad": "Dövmesiz", "prompt": "a photo of a woman without tattoos"},
    ]},
    {"key": "gulus", "ad": "İfade", "secenekler": [
        {"ad": "Gülümseyen", "prompt": "a photo of a smiling woman"},
        {"ad": "Ciddi / havalı", "prompt": "a photo of a woman with a serious cool expression"},
    ]},
]

# Sitedeki İngilizce adlar: özellik adı ve seçenekler (sırası yukarıdakiyle aynı)
INGILIZCE = {
    "sac_rengi": ("Hair color", ["Blonde", "Light brown", "Dark brown", "Black", "Red", "Dyed / colorful"]),
    "sac_boyu": ("Hair length", ["Short", "Shoulder-length", "Long"]),
    "sac_tipi": ("Hair type", ["Straight", "Wavy", "Curly"]),
    "vucut": ("Body", ["Slim", "Fit / athletic", "Average", "Curvy"]),
    "tarz": ("Style", ["Sporty / casual", "Classy / elegant", "Alternative / rock", "Natural / simple", "Glam / makeup"]),
    "gozluk": ("Glasses", ["With glasses", "No glasses"]),
    "dovme": ("Tattoos", ["Tattooed", "No tattoos"]),
    "gulus": ("Expression", ["Smiling", "Serious / cool"]),
}
for _o in OZELLIKLER:
    _o["en"], _secenek_adlari = INGILIZCE[_o["key"]]
    for _s, _ad in zip(_o["secenekler"], _secenek_adlari):
        _s["en"] = _ad

# "Bildiğim diller" filtresi: kod -> (İngilizce ad, Türkçe ad). Tinder dili hangi dilde yazarsa iki adla da aranır.
DILLER = {
    "en": ("English", "İngilizce"), "de": ("German", "Almanca"), "fr": ("French", "Fransızca"),
    "es": ("Spanish", "İspanyolca"), "it": ("Italian", "İtalyanca"), "pt": ("Portuguese", "Portekizce"),
    "nl": ("Dutch", "Felemenkçe"), "ru": ("Russian", "Rusça"), "uk": ("Ukrainian", "Ukraynaca"),
    "pl": ("Polish", "Lehçe"), "cs": ("Czech", "Çekçe"), "sk": ("Slovak", "Slovakça"),
    "hu": ("Hungarian", "Macarca"), "ro": ("Romanian", "Rumence"), "bg": ("Bulgarian", "Bulgarca"),
    "el": ("Greek", "Yunanca"), "sr": ("Serbian", "Sırpça"), "hr": ("Croatian", "Hırvatça"),
    "sl": ("Slovenian", "Slovence"), "sq": ("Albanian", "Arnavutça"), "lv": ("Latvian", "Letonca"),
    "lt": ("Lithuanian", "Litvanca"), "et": ("Estonian", "Estonca"), "fi": ("Finnish", "Fince"),
    "sv": ("Swedish", "İsveççe"), "no": ("Norwegian", "Norveççe"), "da": ("Danish", "Danca"),
    "tr": ("Turkish", "Türkçe"), "az": ("Azerbaijani", "Azerice"), "ka": ("Georgian", "Gürcüce"),
    "hy": ("Armenian", "Ermenice"), "ar": ("Arabic", "Arapça"), "fa": ("Persian", "Farsça"),
    "he": ("Hebrew", "İbranice"), "hi": ("Hindi", "Hintçe"), "zh": ("Chinese", "Çince"),
    "ja": ("Japanese", "Japonca"), "ko": ("Korean", "Korece"), "vi": ("Vietnamese", "Vietnamca"),
    "th": ("Thai", "Tayca"), "id": ("Indonesian", "Endonezce"),
}

MAKS_TIP = 20


def bos_tip(ad="Tip 1"):
    # secim: seçenek indeksi, None = fark etmez. onem: 1-3
    return {"ad": ad, "ozellik": {o["key"]: {"secim": None, "onem": 2} for o in OZELLIKLER}}


VARSAYILAN = {
    "tipler": [bos_tip()],  # en fazla MAKS_TIP; profil herhangi birine benzerse sağa
    "esik": 60,  # 0-100, en iyi eşleşen tipin puanı bunun üstündeyse sağa
    "dil": "en",  # sitenin dili: en / tr
    "filtre": {
        "yas_min": 18, "yas_max": 35, "mesafe_max": 50,
        "bio_olmali": [],    # biri geçmeli (boşsa kontrol yok)
        "bio_olmasin": [],   # biri geçerse sola
        "turk_isim_sola": False,
        "dil": "",  # "Bildiğim diller"de olması gereken dil kodu (DILLER), boş = fark etmez
    },
    "konum": {"enlem": None, "boylam": None},  # Tinder web konum ister
    "zaman": {
        "gunler": [0, 1, 2, 3, 4, 5, 6],  # 0 = Pazartesi
        "araliklar": [{"bas": "20:00", "bit": "23:30"}],
    },
    "limit": {
        "saatlik_like": 20, "saatlik_kaydirma": 80,
        "bekle_min": 4, "bekle_max": 10, "foto_sayisi": 3,
    },
}


def yukle():
    cfg = json.loads(json.dumps(VARSAYILAN))
    if DOSYA.exists():
        kayitli = json.loads(DOSYA.read_text(encoding="utf-8"))
        for k, v in kayitli.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    return cfg


def kaydet(cfg):
    DOSYA.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
