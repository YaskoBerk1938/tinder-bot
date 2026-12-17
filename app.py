"""Ayar sitesi: http://localhost:9999 — yazan: yasko"""
import csv
import json
import subprocess
import sys
import webbrowser

from flask import Flask, jsonify, request, send_from_directory

from ayarlar import DILLER, KAYNAK, KOK, MAKS_TIP, OZELLIKLER, bos_tip, kaydet, yukle

app = Flask(__name__, static_folder=None)
LOG = KOK / "logs"
bot = None


@app.get("/")
def index():
    return send_from_directory(KAYNAK / "static", "index.html")


@app.get("/api/ayarlar")
def ayarlari_ver():
    return jsonify({"config": yukle(), "ozellikler": OZELLIKLER, "maks_tip": MAKS_TIP, "diller": DILLER})


@app.post("/api/ayarlar")
def ayarlari_kaydet():
    cfg = request.get_json()
    cfg["tipler"] = cfg["tipler"][:MAKS_TIP] or [bos_tip()]
    kaydet(cfg)
    return jsonify(ok=True)


def calisiyor():
    return bot is not None and bot.poll() is None


@app.post("/api/baslat")
def baslat():
    global bot
    if not calisiyor():
        komut = [sys.executable, "--bot"] if getattr(sys, "frozen", False) else [sys.executable, str(KOK / "bot.py")]
        # çıktı pencereye yazılmaz: siyah pencereye tıklanınca Windows yazdırmayı dondurup botu kilitliyor (log sitede var)
        bot = subprocess.Popen(komut, cwd=KOK, stdout=subprocess.DEVNULL)
    return jsonify(ok=True)


@app.post("/api/durdur")
def durdur():
    if calisiyor():
        # bot + açtığı tarayıcıyı birlikte kapat
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(bot.pid)], capture_output=True)
    return jsonify(ok=True)


@app.get("/api/durum")
def durum():
    satirlar = []
    if (LOG / "bot.log").exists():
        satirlar = (LOG / "bot.log").read_text(encoding="utf-8").splitlines()[-40:]
    sayac = {}
    if (LOG / "sayac.json").exists():
        sayac = json.loads((LOG / "sayac.json").read_text(encoding="utf-8"))
    return jsonify(calisiyor=calisiyor(), log=satirlar, sayac=sayac)


@app.get("/api/canli")
def canli_durum():
    try:
        return jsonify(json.loads((LOG / "canli.json").read_text(encoding="utf-8")))
    except (OSError, ValueError):  # henüz yok ya da bot tam o an yazıyor
        return jsonify(durum=None)


@app.get("/api/canli.jpg")
def canli_resim():
    if not (LOG / "canli.jpg").exists():
        return "", 404
    cevap = send_from_directory(LOG, "canli.jpg", max_age=0)
    cevap.headers["Cache-Control"] = "no-store"
    return cevap


@app.get("/api/eslesmeler")
def eslesmeler():
    def oku(ad, varsayilan):
        yol = LOG / ad
        return json.loads(yol.read_text(encoding="utf-8")) if yol.exists() else varsayilan

    liste = sorted(oku("eslesmeler.json", {}).values(), key=lambda m: m["tarih"], reverse=True)
    like = bot_eslesme = 0
    if (LOG / "kararlar.csv").exists():
        with open(LOG / "kararlar.csv", encoding="utf-8-sig") as f:
            for satir in csv.DictReader(f):
                like += satir["karar"] == "SAĞ"
                bot_eslesme += satir.get("eslesme") == "1"
    return jsonify(liste=liste, begenen=oku("begenen.json", None),
                   bot_like=like, bot_eslesme=bot_eslesme)


def calistir():
    webbrowser.open("http://localhost:9999")
    app.run(host="127.0.0.1", port=9999)


if __name__ == "__main__":
    calistir()
