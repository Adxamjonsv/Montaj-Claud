"""Kadrdagi odam: yuz, bosh, yelka/ko'krak chizig'i, matn uchun bo'sh joy va matn joylashuvi tekshiruvi.

Muhit: C:/Users/qurbo/VideoMontaj/venv-tahlil (ORNATISH.md).

  python odam.py kadr RASM.png|VIDEO [--vaqt 2.0]       # bitta kadr: yuz, tana, matn uchun bo'sh joy, belgi.png
  python odam.py video VIDEO [--qadam 0.5]              # butun video: yuz qayerlarda bo'ldi, matn uchun xavfsiz tasma
  python odam.py joy RASM.png --qutilar qutilar.json [--zona 220,380,60]   # matn qutilarini tekshirish

Aniqlash manbai: MediaPipe (yuz + tana nuqtalari) — modellar `C:/Users/qurbo/VideoMontaj/modellar/mediapipe/`
da bo'lsa (`blaze_face_short_range.tflite`, `pose_landmarker_lite.task`); bo'lmasa OpenCV Haar (yuz, OpenCV bilan
birga keladi) va ko'krak chizig'i yuz o'lchamidan taxmin qilinadi. Natijada "manba" yoziladi.
Bu modul yuzni faqat topadi: odamning ko'rinishi o'zgartirilmaydi.
Yuz topilmasa — bu yuz yo'q degani emas (kichik, burilgan, xira yuz o'tib ketadi): kadrni ko'z bilan tekshir.
"""
import argparse
import json
import os
import sys

os.environ.setdefault("GLOG_minloglevel", "2")       # MediaPipe/LiteRT INFO jurnali
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

try:
    import cv2
    import numpy as np
except ImportError:
    raise SystemExit("XATO: cv2/numpy yo'q. Muhit: C:/Users/qurbo/VideoMontaj/venv-tahlil/Scripts/python (ORNATISH.md)")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umumiy import Xato, asosiy, chiqar, vaqtinchalik_papka  # noqa: E402

MODEL_PAPKA = os.path.join(os.path.expanduser("~"), "VideoMontaj", "modellar", "mediapipe")
YUZ_MODEL = os.path.join(MODEL_PAPKA, "blaze_face_short_range.tflite")
TANA_MODEL = os.path.join(MODEL_PAPKA, "pose_landmarker_lite.task")
ENG_KICHIK_SHRIFT = 42      # px, 1080 kenglikda
KONTRAST_MIN = 3.0          # WCAG, katta matn


class Aniqlovchi:
    def __init__(self):
        self.manba = "opencv-haar"
        self.mp_yuz = self.mp_tana = None
        if os.path.isfile(YUZ_MODEL):
            try:
                import mediapipe as mp
                from mediapipe.tasks.python.core.base_options import BaseOptions
                from mediapipe.tasks.python.vision import face_detector as fd
                self._mp = mp
                self.mp_yuz = fd.FaceDetector.create_from_options(
                    fd.FaceDetectorOptions(base_options=BaseOptions(model_asset_path=YUZ_MODEL), min_detection_confidence=0.5))
                if os.path.isfile(TANA_MODEL):
                    from mediapipe.tasks.python.vision import pose_landmarker as pl
                    self.mp_tana = pl.PoseLandmarker.create_from_options(
                        pl.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=TANA_MODEL), num_poses=3))
                self.manba = "mediapipe" + ("" if self.mp_tana else " (yuz) + taxminiy tana")
            except Exception as e:  # model buzuq yoki API boshqa — Haar bilan davom etiladi
                self.manba = f"opencv-haar (MediaPipe ishlamadi: {type(e).__name__})"
        d = cv2.data.haarcascades
        self.haar = [cv2.CascadeClassifier(os.path.join(d, f)) for f in
                     ("haarcascade_frontalface_default.xml", "haarcascade_profileface.xml")]

    def yuzlar(self, rasm):
        H, W = rasm.shape[:2]
        if self.mp_yuz is not None:
            img = self._mp.Image(image_format=self._mp.ImageFormat.SRGB, data=cv2.cvtColor(rasm, cv2.COLOR_BGR2RGB))
            r = self.mp_yuz.detect(img)
            return [{"x": d.bounding_box.origin_x, "y": d.bounding_box.origin_y, "w": d.bounding_box.width,
                     "h": d.bounding_box.height, "ishonch": round(d.categories[0].score, 3)} for d in r.detections]
        k = 720.0 / max(W, H) if max(W, H) > 720 else 1.0
        g = cv2.equalizeHist(cv2.cvtColor(cv2.resize(rasm, None, fx=k, fy=k), cv2.COLOR_BGR2GRAY))
        topil = []
        for i, c in enumerate(self.haar):
            for flip in ((False, True) if i == 1 else (False,)):
                gg = cv2.flip(g, 1) if flip else g
                for (x, y, w, h) in c.detectMultiScale(gg, 1.1, 6, minSize=(24, 24)):
                    if flip:
                        x = gg.shape[1] - x - w
                    topil.append([x / k, y / k, w / k, h / k])
        topil = _birlashtir(topil)
        # Haar soxta topilmasi: kattaroq yuzning tanasi ichida (undan pastda, yelkalar orasida) turgan kichik "yuz"
        toza = []
        for b in topil:
            soxta = any(o is not b and o[2] >= 0.7 * b[2] and o[1] + o[3] < b[1] < o[1] + 5 * o[3]
                        and abs((b[0] + b[2] / 2) - (o[0] + o[2] / 2)) < 1.6 * o[2] for o in topil)
            if not soxta:
                toza.append(b)
        if toza:  # Haar'da kichik soxta topilmalar ko'p: eng katta yuzning 60% idan kichiklari tashlanadi
            eng = max(b[2] for b in toza)
            toza = [b for b in toza if b[2] >= 0.6 * eng]
        return [{"x": x, "y": y, "w": w, "h": h, "ishonch": None} for x, y, w, h in toza]

    def tana(self, rasm, yuzlar):
        """Har odam uchun: yelka va ko'krak chizig'i (y), tana kengligi. MediaPipe tana bo'lsa — nuqtalardan."""
        H, W = rasm.shape[:2]
        out = []
        if self.mp_tana is not None:
            img = self._mp.Image(image_format=self._mp.ImageFormat.SRGB, data=cv2.cvtColor(rasm, cv2.COLOR_BGR2RGB))
            for lm in self.mp_tana.detect(img).pose_landmarks:
                p = lambda i: (lm[i].x * W, lm[i].y * H, lm[i].visibility or 0)
                ys, yo, bs, bo = p(11), p(12), p(23), p(24)
                yelka = (ys[1] + yo[1]) / 2
                bel = (bs[1] + bo[1]) / 2 if min(bs[2], bo[2]) > 0.3 else None
                kenglik = abs(ys[0] - yo[0])
                kokrak = yelka + (0.3 * (bel - yelka) if bel else 0.45 * kenglik)
                # Bosh: tana modelining yuz nuqtalari (0-10: burun, ko'z, quloq, og'iz) + soch/iyak uchun zaxira
                yx = [lm[i].x * W for i in range(11)]
                yy = [lm[i].y * H for i in range(11)]
                bw = max(max(yx) - min(yx), 0.35 * kenglik)
                bosh = [min(yx) - 0.25 * bw, min(yy) - 0.9 * bw, 1.5 * bw, (max(yy) - min(yy)) + 1.45 * bw]
                out.append({"yelka_y": round(yelka), "kokrak_y": round(kokrak), "x0": round(min(ys[0], yo[0]) - 0.15 * kenglik),
                            "x1": round(max(ys[0], yo[0]) + 0.15 * kenglik), "manba": "tana nuqtalari",
                            "bosh": [round(v) for v in bosh]})
            if out:
                return out
        for f in yuzlar:  # yuzdan taxmin: odam boshi taxminan 1/7.5 bo'y; yelka iyakdan ~0.4 yuz, ko'krak ~1.2 yuz pastda
            pas = f["y"] + f["h"]
            out.append({"yelka_y": round(pas + 0.4 * f["h"]), "kokrak_y": round(pas + 1.2 * f["h"]),
                        "x0": round(f["x"] + f["w"] / 2 - 1.6 * f["w"]), "x1": round(f["x"] + f["w"] / 2 + 1.6 * f["w"]),
                        "manba": "yuzdan taxmin"})
        return out


def _birlashtir(q):
    q = sorted(q, key=lambda b: -b[2] * b[3])
    out = []
    for b in q:
        if all(_kesishish(b, o) < 0.3 * min(b[2] * b[3], o[2] * o[3]) for o in out):
            out.append(b)
    return out


def _kesishish(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    return max(0, x1 - x0) * max(0, y1 - y0)


def _bosh(f):
    """Yuz qutisini sochi va iyagi bilan kengaytirilgan bosh hududi."""
    return [f["x"] - 0.25 * f["w"], f["y"] - 0.45 * f["h"], 1.5 * f["w"], 1.65 * f["h"]]


def _rasm_ol(yol, vaqt):
    if not os.path.isfile(yol):
        raise Xato(f"Fayl topilmadi: {yol}")
    if os.path.splitext(yol)[1].lower() in (".png", ".jpg", ".jpeg", ".bmp", ".webp"):
        r = cv2.imread(yol)
    else:
        c = cv2.VideoCapture(yol)
        c.set(cv2.CAP_PROP_POS_MSEC, (vaqt or 0) * 1000)
        ok, r = c.read()
        c.release()
        r = r if ok else None
    if r is None:
        raise Xato(f"Rasm o'qilmadi: {yol}")
    return r


def _zona(s, W, H):
    t, p, y = [float(v) for v in s.split(",")]
    k = W / 1080.0  # chegaralar 1080x1920 uchun berilgan
    return t * k, p * k, y * k


def tahlil(rasm, aniq, zona):
    H, W = rasm.shape[:2]
    yuz = aniq.yuzlar(rasm)
    tana = aniq.tana(rasm, yuz)
    tepa, past, yon = zona
    bandlar = [_bosh(f) for f in yuz]
    for t in tana:  # yuz detektori o'tkazib yuborgan boshni tana nuqtalaridan qo'shamiz
        b = t.pop("bosh", None)
        if b and all(_kesishish(b, o) < 0.3 * b[2] * b[3] for o in bandlar):
            bandlar.append(b)
    kokrak = max([t["kokrak_y"] for t in tana], default=None)
    # Matn uchun tasma: ko'krakdan pastda va xavfsiz zona ichida
    boshi = max(kokrak or tepa, tepa)
    tasma = {"x": round(yon), "y": round(boshi), "w": round(W - 2 * yon), "h": round(max(0, H - past - boshi))}
    return {"o'lcham": [W, H], "manba": aniq.manba,
            "yuzlar": [{k: (round(v) if isinstance(v, float) and k != "ishonch" else v) for k, v in f.items()} for f in yuz],
            "boshlar": [[round(v) for v in b] for b in bandlar], "tana": tana,
            "matn_tasmasi": tasma,
            "izoh": None if bandlar else "Yuz topilmadi — kadrni ko'z bilan tekshir"}


def _belgi(rasm, natija, qutilar=None, muammolar=()):
    r = rasm.copy()
    H, W = r.shape[:2]
    q = max(2, W // 400)
    for b in natija["boshlar"]:
        cv2.rectangle(r, (b[0], b[1]), (b[0] + b[2], b[1] + b[3]), (0, 0, 255), q)
    for t in natija["tana"]:
        cv2.line(r, (t["x0"], t["kokrak_y"]), (t["x1"], t["kokrak_y"]), (0, 165, 255), q)
    s = natija["matn_tasmasi"]
    cv2.rectangle(r, (s["x"], s["y"]), (s["x"] + s["w"], s["y"] + s["h"]), (0, 200, 0), q)
    yomon = {m["quti"] for m in muammolar if m.get("jiddiy")}
    for b in qutilar or []:
        rang = (255, 0, 255) if b["nom"] in yomon else (255, 200, 0)
        cv2.rectangle(r, (int(b["x"]), int(b["y"])), (int(b["x"] + b["w"]), int(b["y"] + b["h"])), rang, q)
    k = min(1.0, 720.0 / W)
    return cv2.resize(r, None, fx=k, fy=k)


def kadr(a):
    rasm = _rasm_ol(a.fayl, a.vaqt)
    H, W = rasm.shape[:2]
    n = tahlil(rasm, Aniqlovchi(), _zona(a.zona, W, H))
    papka = a.chiqish or vaqtinchalik_papka("odam")
    os.makedirs(papka, exist_ok=True)
    n["belgi"] = os.path.join(papka, "belgi.png")
    cv2.imwrite(n["belgi"], _belgi(rasm, n))
    chiqar(n)


def video(a):
    if not os.path.isfile(a.fayl):
        raise Xato(f"Fayl topilmadi: {a.fayl}")
    c = cv2.VideoCapture(a.fayl)
    dav = c.get(cv2.CAP_PROP_FRAME_COUNT) / (c.get(cv2.CAP_PROP_FPS) or 25)
    aniq, t, nam = Aniqlovchi(), 0.0, []
    W = H = None
    while t < dav:
        c.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, r = c.read()
        if not ok:
            break
        H, W = r.shape[:2]
        n = tahlil(r, aniq, _zona(a.zona, W, H))
        nam.append({"t": round(t, 2), "boshlar": n["boshlar"], "kokrak_y": max([x["kokrak_y"] for x in n["tana"]], default=None)})
        t += a.qadam
    c.release()
    if not nam:
        raise Xato("Videodan kadr o'qilmadi")
    bor = [x for x in nam if x["boshlar"]]
    tepa, past, yon = _zona(a.zona, W, H)
    eng_past_kokrak = max([x["kokrak_y"] for x in nam if x["kokrak_y"]], default=None)
    bosh_birlashma = None
    if bor:
        bb = [b for x in bor for b in x["boshlar"]]
        x0, y0 = min(b[0] for b in bb), min(b[1] for b in bb)
        bosh_birlashma = [x0, y0, max(b[0] + b[2] for b in bb) - x0, max(b[1] + b[3] for b in bb) - y0]
    boshi = max(eng_past_kokrak or tepa, tepa)
    chiqar({"video": a.fayl, "o'lcham": [W, H], "manba": aniq.manba, "namunalar": len(nam),
            "yuz_bor_kadrlar": len(bor), "yuz_yoq_vaqtlar": [x["t"] for x in nam if not x["boshlar"]][:40],
            "bosh_harakat_hududi": bosh_birlashma,
            "butun_video_matn_tasmasi": {"x": round(yon), "y": round(boshi), "w": round(W - 2 * yon),
                                         "h": round(max(0, H - past - boshi))},
            "izoh": "Tasma butun video uchun eng xavfsiz: har vaqtda ko'krakdan pastda. Har sahnani alohida ham tekshir.",
            "vaqt_boyicha": nam})


def _nisbiy_yorug(rgb):
    def ch(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def joy(a):
    rasm = _rasm_ol(a.fayl, None)
    H, W = rasm.shape[:2]
    if not os.path.isfile(a.qutilar):
        raise Xato(f"Qutilar fayli topilmadi: {a.qutilar}")
    with open(a.qutilar, encoding="utf-8") as f:
        j = json.load(f)
    qutilar = j["qutilar"] if isinstance(j, dict) else j
    kw = W / float(j.get("w", W)) if isinstance(j, dict) else 1.0
    kh = H / float(j.get("h", H)) if isinstance(j, dict) else 1.0
    for b in qutilar:
        b["x"], b["w"], b["y"], b["h"] = b["x"] * kw, b["w"] * kw, b["y"] * kh, b["h"] * kh
        if b.get("shrift_px"):
            b["shrift_px"] *= kh
    zona = _zona(a.zona, W, H)
    n = tahlil(rasm, Aniqlovchi(), zona)
    tepa, past, yon = zona
    m = []
    for b in qutilar:
        bq = [b["x"], b["y"], b["w"], b["h"]]
        for bh in n["boshlar"]:
            if _kesishish(bq, bh) > 0:
                m.append({"quti": b["nom"], "tur": "yuzda", "jiddiy": True, "izoh": "matn bosh/yuz ustiga tushadi"})
        for t in n["tana"]:
            ustma = min(b["x"] + b["w"], t["x1"]) - max(b["x"], t["x0"]) > 0
            if ustma and b["y"] < t["kokrak_y"] and not any(x["quti"] == b["nom"] and x["tur"] == "yuzda" for x in m):
                m.append({"quti": b["nom"], "tur": "kokrakdan_yuqori", "jiddiy": True,
                          "izoh": f"matn yuqori cheti {round(b['y'])} px, ko'krak chizig'i {t['kokrak_y']} px (QOIDALAR)"})
        if b["y"] < tepa or b["y"] + b["h"] > H - past or b["x"] < yon or b["x"] + b["w"] > W - yon:
            m.append({"quti": b["nom"], "tur": "xavfsiz_zonadan_tashqari", "jiddiy": False,
                      "izoh": "Reels/TikTok interfeysi yopishi mumkin"})
        if b.get("shrift_px") and b["shrift_px"] * 1080.0 / W < ENG_KICHIK_SHRIFT:
            m.append({"quti": b["nom"], "tur": "kichik_shrift", "jiddiy": False,
                      "izoh": f"{round(b['shrift_px'] * 1080.0 / W)} px (1080 da) < {ENG_KICHIK_SHRIFT}: telefonda qiyin o'qiladi"})
        if b.get("rang"):
            x0, y0 = int(max(0, b["x"] - 6)), int(max(0, b["y"] - 6))
            x1, y1 = int(min(W, b["x"] + b["w"] + 6)), int(min(H, b["y"] + b["h"] + 6))
            hud = rasm[y0:y1, x0:x1].reshape(-1, 3)[:, ::-1] / 255.0
            if len(hud):
                matn = _nisbiy_yorug(b["rang"][:3])
                # fon: matn rangidan eng uzoq yarim piksel (matn piksellari chiqarib tashlanadi)
                yor = np.array([_nisbiy_yorug(p) for p in hud[:: max(1, len(hud) // 4000)]])
                fon = float(np.median(yor[np.argsort(np.abs(yor - matn))[len(yor) // 2:]]))
                k = (max(matn, fon) + 0.05) / (min(matn, fon) + 0.05)
                if k < KONTRAST_MIN:
                    m.append({"quti": b["nom"], "tur": "past_kontrast", "jiddiy": False, "kontrast": round(k, 2),
                              "izoh": f"kontrast {k:.1f} < {KONTRAST_MIN}: soya, plashka yoki rang kerak"})
    for i in range(len(qutilar)):
        for k in range(i + 1, len(qutilar)):
            p, q = qutilar[i], qutilar[k]
            s = _kesishish([p["x"], p["y"], p["w"], p["h"]], [q["x"], q["y"], q["w"], q["h"]])
            if s > 0.02 * min(p["w"] * p["h"], q["w"] * q["h"]):
                m.append({"quti": p["nom"], "bilan": q["nom"], "tur": "ustma_ust", "jiddiy": True,
                          "izoh": "ikki matn ustma-ust tushadi"})
    papka = a.chiqish or vaqtinchalik_papka("odam")
    os.makedirs(papka, exist_ok=True)
    belgi = os.path.join(papka, "belgi_joy.png")
    cv2.imwrite(belgi, _belgi(rasm, n, qutilar, m))
    chiqar({"holat": "toza" if not any(x["jiddiy"] for x in m) else "tuzatish kerak", "muammolar": m,
            "manba": n["manba"], "matn_tasmasi": n["matn_tasmasi"], "belgi": belgi,
            "izoh": n["izoh"]})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="buyruq", required=True)
    for nom, fn in (("kadr", kadr), ("video", video), ("joy", joy)):
        q = s.add_parser(nom)
        q.add_argument("fayl")
        q.add_argument("--zona", default="220,380,60", help="tepa,past,yon px (1080x1920 uchun)")
        q.add_argument("--chiqish")
        q.set_defaults(fn=fn)
        if nom == "kadr":
            q.add_argument("--vaqt", type=float)
        if nom == "video":
            q.add_argument("--qadam", type=float, default=0.5)
        if nom == "joy":
            q.add_argument("--qutilar", required=True)
    a = p.parse_args()
    asosiy(lambda: a.fn(a))


if __name__ == "__main__":
    main()
