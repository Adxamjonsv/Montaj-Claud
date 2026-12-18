"""Yangi modullar sinovlari (refrens, srt, reja, plaginlar). sinov/hammasi.py chaqiradi.

Kutubxona sinovi alohida vaqtinchalik papkada (ADXAMJONSV_KUTUBXONA) — haqiqiy kutubxonaga tegmaydi.
"""
import json
import os
import shutil
import subprocess

ILDIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ILDIZ, "vositalar")
BOSHPANA_SRT = os.path.join(ILDIZ, "loyihalar", "boshpana.srt")
MAKON_SRT = "C:/Users/qurbo/Videos/MAKON_PAKET/SUBTITR/SUB_IMPACT_1QATOR.srt"


def royxatga(sinov, ishla, yaqin, PY, VENV, TMP, natijalar):
    kut = os.path.join(TMP, "kutubxona")
    shutil.rmtree(kut, ignore_errors=True)
    os.environ["ADXAMJONSV_KUTUBXONA"] = kut  # bola jarayonlarga o'tadi

    def ishla_kod(*args):
        r = subprocess.run([PY, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=V)
        return r.returncode, r.stdout + r.stderr

    def video():
        p = os.path.join(TMP, "ref_sintetik.mp4")
        # 0–1.4 s qorong'i fonda harakatlanuvchi to'q sariq kvadrat, 1.4 s da keskin kesim — yorug' fon
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x0B0705:s=360x640:r=30:d=1.4",
                        "-f", "lavfi", "-i", "color=c=0xFF7A14:s=80x80:r=30:d=1.4",
                        "-f", "lavfi", "-i", "color=c=0xF6F0E3:s=360x640:r=30:d=1.6",
                        "-f", "lavfi", "-i", "sine=f=440:d=3:sample_rate=48000",
                        "-filter_complex", "[0][1]overlay=x='40+150*t':y=280[a];[a][2]concat=n=2:v=1:a=0[v]",
                        "-map", "[v]", "-map", "3:a", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-shortest", p], check=True)
        return p

    holat = {}

    @sinov("refrens: tahlil, kesim, palitra, takror tahlil yo'q")
    def _():
        v = video()
        d = ishla(PY, "refrens.py", "tahlil", v, "--nom", "sintetik", "--odamsiz")
        holat["id"] = d["id"]
        q = d["qisqa"]
        assert q["kesimlar"] == 1, q
        pal = [c.upper() for c in q["palitra"]]
        assert any(c.startswith("#0") or c.startswith("#1") for c in pal), pal  # qorong'i fon
        assert os.path.isfile(os.path.join(kut, "refs", d["id"], "umumiy.jpg"))
        d2 = ishla(PY, "refrens.py", "tahlil", v)
        assert d2["holat"].startswith("kutubxonada bor"), d2

    @sinov("refrens: texnika qo'shish, tekshiruv, qidiruv, baho, moslik")
    def _():
        rid = holat["id"]
        t = os.path.join(TMP, "tex.json")
        json.dump([{"toifa": "obyekt_animatsiya", "nom": "Kvadrat siljishi", "qanday": "chapdan o'ngga", "qachon": "sinov",
                    "ishonch": "korilgan", "teglar": ["qorong'i_fon"], "parametrlar": {"davomiylik_s": 0.6}},
                   {"toifa": "rang", "nom": "Qog'oz fon", "qanday": "yorug'", "qachon": "sinov", "ishonch": "korilgan",
                    "teglar": ["yorug'_fon"], "zid": ["qorong'i_fon"]}], open(t, "w", encoding="utf-8"))
        d = ishla(PY, "refrens.py", "texnika", rid, "--fayl", t)
        assert [x["id"] for x in d["natija"]] == [f"{rid}-T1", f"{rid}-T2"], d
        json.dump({"toifa": "kamera", "nom": "x", "qanday": "x", "qachon": "x", "ishonch": "olchangan"}, open(t, "w"))
        kod, out = ishla_kod("refrens.py", "texnika", rid, "--fayl", t)
        assert kod == 2 and "olchov" in out, out
        d = ishla(PY, "refrens.py", "qidir", "kvadrat")
        assert d["natija"] and d["natija"][0]["id"] == f"{rid}-T1", d
        ishla(PY, "refrens.py", "baho", f"{rid}-T1", "yoqdi")
        d = ishla(PY, "refrens.py", "moslik", f"{rid}-T1", f"{rid}-T2")
        assert d["juftlar"][0]["xulosa"] == "zid", d

    @sinov("srt: Boshpana tuzilmasi (CTA, sanash, joy, savol)")
    def _():
        d = ishla(PY, "srt.py", "tahlil", BOSHPANA_SRT)
        s = d["segmentlar"]
        assert len(s) == 7 and s[1]["savol"] and s[3]["chaqiriq"] and s[5]["sanash"] and s[5]["joy"], s
        assert not s[2]["raqamlar"] and not s[2]["son_sozlar"], "«bir o'zingiz» raqam deb olinmasin"
        assert 0 < len(d["grafika_fikrlari"]) < d["fikrlar_soni"], "har fikrga grafika bo'lmasin"

    @sinov("srt: MAKON pul va raqam", kerak=lambda: os.path.isfile(MAKON_SRT))
    def _():
        d = ishla(PY, "srt.py", "tahlil", MAKON_SRT)
        s0 = d["segmentlar"][0]
        assert s0["pul"] and "700" in s0["raqamlar"], s0
        assert any(n["toifa"] == "infografika" for n in s0["nomzodlar"])

    @sinov("reja: birlashtirish, ziddiyat, storyboard")
    def _():
        rid = holat["id"]
        t = os.path.join(TMP, "tanlov.json")
        json.dump({"rejim": "B", "nom": "sinov", "rollar": {"harakat": [f"{rid}-T1"], "rang": f"{rid}-T2"}},
                  open(t, "w", encoding="utf-8"))
        kod, out = ishla_kod("reja.py", "birlashtir", "--tanlov", t)
        assert kod == 3 and "zid" in out, out
        json.dump({"rejim": "B", "nom": "sinov", "rollar": {"harakat": [f"{rid}-T1"]}}, open(t, "w", encoding="utf-8"))
        dz = os.path.join(TMP, "dizayn.json")
        d = ishla(PY, "reja.py", "birlashtir", "--tanlov", t, "--chiqish", dz)
        assert d["holat"] == "tayyor", d
        sj = os.path.join(TMP, "srt.json")
        ishla(PY, "srt.py", "tahlil", BOSHPANA_SRT, "--chiqish", sj)
        odam = os.path.join(TMP, "odam_soxta.json")
        json.dump({"o'lcham": [2160, 3840], "butun_video_matn_tasmasi": {"x": 120, "y": 2119, "w": 1920, "h": 961}},
                  open(odam, "w"))
        d = ishla(PY, "reja.py", "storyboard", "--srt", sj, "--dizayn", dz, "--odam", odam, "--chiqish",
                  os.path.join(TMP, "sb"))
        sb = json.load(open(os.path.join(TMP, "sb", "storyboard.json"), encoding="utf-8"))
        assert len(sb["sahnalar"]) == 7 and sb["matn_tasmasi"]["y"] == 1060, sb["matn_tasmasi"]
        assert all(x["kirish_s"] is None or x["kirish_s"] <= 0.45 * (x["oxiri"] - x["boshi"]) + 1e-6 for x in sb["sahnalar"])
        assert 0 < sb["grafika_ulush"] < 1, sb["grafika_ulush"]

    @sinov("plaginlar: skaner va tanlash")
    def _():
        k = os.path.join(TMP, "plaginlar.json")
        d = ishla(PY, "plaginlar.py", "skaner", "--chiqish", k)
        assert os.path.isfile(k)
        d = ishla(PY, "plaginlar.py", "tanla", "glow", "--katalog", k)
        assert d["tavsiya"] and any(m["nom"] == "ADBE Glo2" for m in d["muqobillar"]), d
