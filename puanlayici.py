"""Fotoğrafları tipe göre puanlar (CLIP, bilgisayarda çalışır, ücretsiz)."""
import open_clip
import torch

from ayarlar import OZELLIKLER

MODEL = "ViT-B-32"
AGIRLIK = "laion2b_s34b_b79k"


class Puanlayici:
    def __init__(self):
        self.model, _, self.hazirla = open_clip.create_model_and_transforms(MODEL, pretrained=AGIRLIK)
        self.model.eval()
        tokenizer = open_clip.get_tokenizer(MODEL)
        self.metinler = {}
        with torch.no_grad():
            for o in OZELLIKLER:
                f = self.model.encode_text(tokenizer([s["prompt"] for s in o["secenekler"]]))
                self.metinler[o["key"]] = f / f.norm(dim=-1, keepdim=True)

    def tahmin(self, resimler):
        """Her özellik için seçenek olasılıkları (fotoların ortalaması)."""
        with torch.no_grad():
            x = torch.stack([self.hazirla(r.convert("RGB")) for r in resimler])
            f = self.model.encode_image(x)
            f = f / f.norm(dim=-1, keepdim=True)
            return {k: (100 * f @ t.T).softmax(dim=-1).mean(0).tolist() for k, t in self.metinler.items()}


def tip_puani(tahmin, tip):
    """0-100. Seçtiğin değer modelin en güçlü tahminiyse o özellik tam puan alır."""
    toplam = agirlik = 0.0
    for key, ayar in tip.items():
        if ayar.get("secim") is None:
            continue
        p = tahmin[key]
        w = ayar.get("onem", 2)
        toplam += w * p[ayar["secim"]] / max(p)
        agirlik += w
    return round(100 * toplam / agirlik) if agirlik else 0  # boş tip hiçbir şeyle eşleşmez


def ozet(tahmin):
    """Log için: her özellikte modelin en olası gördüğü değer."""
    parcalar = []
    for o in OZELLIKLER:
        p = tahmin[o["key"]]
        i = max(range(len(p)), key=p.__getitem__)
        parcalar.append(f'{o["ad"]}: {o["secenekler"][i]["ad"]}')
    return ", ".join(parcalar)
