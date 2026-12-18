"""Elementni kadrma-kadr kuzatish (OpenCV): pozitsiya, masshtab, burilish, kamera harakatidan ajratilgan.

Muhit: C:/Users/qurbo/VideoMontaj/venv-tahlil (ORNATISH.md). Tizim Python'ida cv2 yo'q.

  python harakat.py kuzat VIDEO --boshi 1.0 --oxiri 2.0 --quti x,y,w,h [--kamera] [--chiqish papka]
  python harakat.py shaffoflik VIDEO --quti x,y,w,h --bosh 0.9 --toliq 1.6 [--boshi .. --oxiri ..]

kuzat: --quti — element `--boshi` kadridagi to'rtburchagi (to'liq o'lcham pikselida; kadr.py varag'idan o'lchanadi).
  Quti ichidagi nuqtalar optik oqim (Lucas-Kanade) bilan kuzatiladi va har kadrda o'xshashlik o'zgarishi
  (siljish + masshtab + burilish) hisoblanadi. --kamera: qutidan tashqaridagi fon nuqtalari ham kuzatiladi;
  fon harakati kamera deb olinadi va element qiymatlari kameraga nisbatan ham beriladi.
  Natija: namunalar.json (egri.py kiritadigan format), namunalar.csv, egri.json (egri.py natijasi),
  iz.jpg (birinchi kadrda element izi). Har kadrda xiralik (Laplacian dispersiyasi) — motion blur belgisi.
shaffoflik: element turg'un bo'lganda alfa = (kadr − fon)·(to'liq − fon) / |to'liq − fon|²,
  fon = element yo'q kadr (--bosh), to'liq = element to'liq ko'ringan kadr (--toliq).
Cheklov: tekis, teksturasiz element (bir rangli plashka) yaxshi kuzatilmaydi — natijada nuqtalar soni kam
bo'ladi va `ishonch` past; bunday elementni chetini o'z ichiga olgan qutini tanla.
"""
import argparse
import json
import math
import os
import sys

try:
    import cv2
    import numpy as np
except ImportError:
    raise SystemExit("XATO: cv2/numpy yo'q. Muhit: C:/Users/qurbo/VideoMontaj/venv-tahlil/Scripts/python (ORNATISH.md)")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umumiy import Xato, asosiy, chiqar, vaqtinchalik_papka  # noqa: E402


def _ochish(video):
    if not os.path.isfile(video):
        raise Xato(f"Video topilmadi: {video}")
    cap = cv2.VideoCapture(video)
    if not cap.isOpened():
        raise Xato(f"Video ochilmadi: {video}")
    return cap, cap.get(cv2.CAP_PROP_FPS) or 25.0


def _quti(s):
    try:
        x, y, w, h = [float(v) for v in s.split(",")]
    except ValueError:
        raise Xato("--quti x,y,w,h ko'rinishida bo'lsin")
    if w <= 4 or h <= 4:
        raise Xato("Quti juda kichik")
    return x, y, w, h


def _kadrlar(cap, fps, boshi, oxiri):
    cap.set(cv2.CAP_PROP_POS_MSEC, max(0.0, boshi) * 1000)
    while True:
        t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000.0
        ok, k = cap.read()
        if not ok or (oxiri is not None and t > oxiri + 1e-6):
            return
        yield t, k


def _nuqtalar(gray, niqob, soni=200):
    p = cv2.goodFeaturesToTrack(gray, maxCorners=soni, qualityLevel=0.01, minDistance=5, mask=niqob, blockSize=7)
    return p if p is not None else np.empty((0, 1, 2), np.float32)


def _oqim(oldin, hozir, p, taxmin=None):
    """Oldinga-orqaga tekshirilgan LK oqimi. taxmin: oldingi kadr harakati (2x3) — tez harakatda boshlang'ich taxmin."""
    if len(p) < 3:
        return p[:0], p[:0]
    lk = dict(winSize=(31, 31), maxLevel=5, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))
    if taxmin is not None:
        q0 = cv2.transform(p, taxmin).astype(np.float32)
        q, st, _ = cv2.calcOpticalFlowPyrLK(oldin, hozir, p, q0, flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk)
    else:
        q, st, _ = cv2.calcOpticalFlowPyrLK(oldin, hozir, p, None, **lk)
    r, st2, _ = cv2.calcOpticalFlowPyrLK(hozir, oldin, q, None, **lk)
    yaxshi = (st.ravel() == 1) & (st2.ravel() == 1) & (np.linalg.norm((r - p).reshape(-1, 2), axis=1) < 1.0)
    return p[yaxshi], q[yaxshi]


def _oxshash(a, b):
    """a -> b o'xshashlik o'zgarishi: (2x3 matritsa, ichki nuqtalar ulushi) yoki (None, 0)."""
    if len(a) < 3:
        return None, 0.0
    M, ichki = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    if M is None:
        return None, 0.0
    return M, float(ichki.sum()) / len(a)


def _shablon(oldin, hozir, E, quti, oxirgi):
    """Element bo'lagini oldingi kadrdan olib, hozirgi kadrda kengroq hududda qidiradi -> siljish (2x3) yoki None."""
    x, y, w, h = quti
    bx = cv2.transform(np.array([[[x, y], [x + w, y], [x, y + h], [x + w, y + h]]], np.float32), E[:2])[0]
    x0, y0 = np.maximum(bx.min(0).astype(int), 0)
    x1, y1 = np.minimum(bx.max(0).astype(int), [oldin.shape[1], oldin.shape[0]])
    if x1 - x0 < 8 or y1 - y0 < 8:
        return None
    sh = oldin[y0:y1, x0:x1]
    dx0, dy0 = (oxirgi[0, 2], oxirgi[1, 2]) if oxirgi is not None else (0.0, 0.0)
    r = int(max(w, h) * 1.5)
    cx, cy = int(x0 + dx0), int(y0 + dy0)
    sx0, sy0 = max(0, cx - r), max(0, cy - r)
    sx1, sy1 = min(hozir.shape[1], cx + (x1 - x0) + r), min(hozir.shape[0], cy + (y1 - y0) + r)
    hud = hozir[sy0:sy1, sx0:sx1]
    if hud.shape[0] < sh.shape[0] or hud.shape[1] < sh.shape[1]:
        return None
    res = cv2.matchTemplate(hud, sh, cv2.TM_CCOEFF_NORMED)
    _, eng, _, joy = cv2.minMaxLoc(res)
    if eng < 0.3:
        return None
    return np.array([[1, 0, sx0 + joy[0] - x0], [0, 1, sy0 + joy[1] - y0]], np.float64)


def _orb_mutlaq(orb, ref_kp, ref_ds, g):
    """Birinchi kadrdagi element -> hozirgi kadr o'xshashlik o'zgarishi (3x3) yoki None."""
    if ref_ds is None or len(ref_kp) < 8:
        return None
    kp, ds = orb.detectAndCompute(g, None)
    if ds is None or len(kp) < 8:
        return None
    jup = cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(ref_ds, ds, k=2)
    yax = [m for m, n in (j for j in jup if len(j) == 2) if m.distance < 0.75 * n.distance]
    if len(yax) < 8:
        return None
    a = np.float32([ref_kp[m.queryIdx].pt for m in yax]).reshape(-1, 1, 2)
    b = np.float32([kp[m.trainIdx].pt for m in yax]).reshape(-1, 1, 2)
    M, ichki = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if M is None or ichki.sum() < 8:
        return None
    return _3x3(M)


def _3x3(M):
    return np.vstack([M, [0, 0, 1]])


def kuzat(a):
    x, y, w, h = _quti(a.quti)
    cap, fps = _ochish(a.video)
    papka = a.chiqish or vaqtinchalik_papka(f"harakat/{os.path.splitext(os.path.basename(a.video))[0]}_{a.boshi:.2f}")
    os.makedirs(papka, exist_ok=True)
    it = _kadrlar(cap, fps, a.boshi, a.oxiri)
    try:
        t0, k0 = next(it)
    except StopIteration:
        raise Xato("Oraliqda kadr yo'q")
    H, W = k0.shape[:2]
    if x < 0 or y < 0 or x + w > W or y + h > H:
        raise Xato(f"Quti kadrdan chiqib ketgan (kadr {W}x{H})")
    g0 = cv2.cvtColor(k0, cv2.COLOR_BGR2GRAY)
    ichki = np.zeros_like(g0)
    ichki[int(y):int(y + h), int(x):int(x + w)] = 255
    tashqi = 255 - cv2.dilate(ichki, np.ones((31, 31), np.uint8))
    pe = _nuqtalar(g0, ichki)
    pk = _nuqtalar(g0, tashqi, 300) if a.kamera else None
    if len(pe) < 6:
        raise Xato(f"Qutida kuzatiladigan nuqta kam ({len(pe)}): teksturali yoki kattaroq quti tanlang")
    E = np.eye(3)   # element: birinchi kadrdan hozirgacha
    K = np.eye(3)   # kamera (fon)
    mark = np.array([x + w / 2, y + h / 2, 1.0])
    qator, iz, oldin, oxirgi = [], [], g0, None
    orb = cv2.ORB_create(1500)
    ref_kp, ref_ds = orb.detectAndCompute(g0, ichki)
    ishonchlar = []

    def yoz(t, g, ish, kam):
        c = E @ mark
        s = math.hypot(E[0, 0], E[1, 0])
        r = math.degrees(math.atan2(E[1, 0], E[0, 0]))
        q = {"t": round(t, 4), "x": round(float(c[0]), 2), "y": round(float(c[1]), 2),
             "masshtab": round(s * 100, 2), "burilish": round(r, 2)}
        if a.kamera:
            Ki = np.linalg.inv(K)
            n = Ki @ c
            Rn = Ki @ E
            q.update({"kamera_x": round(float(K[0, 2]), 2), "kamera_y": round(float(K[1, 2]), 2),
                      "kamera_masshtab": round(math.hypot(K[0, 0], K[1, 0]) * 100, 2),
                      "nisbiy_x": round(float(n[0]), 2), "nisbiy_y": round(float(n[1]), 2),
                      "nisbiy_masshtab": round(math.hypot(Rn[0, 0], Rn[1, 0]) * 100, 2)})
        bx = cv2.transform(np.array([[[x, y], [x + w, y], [x, y + h], [x + w, y + h]]], np.float32), E[:2])[0]
        x0, y0 = np.clip(bx.min(0).astype(int), 0, [W - 1, H - 1])
        x1, y1 = np.clip(bx.max(0).astype(int), 1, [W, H])
        bol = g[y0:y1, x0:x1]
        xir = float(cv2.Laplacian(bol, cv2.CV_64F).var()) if bol.size > 16 else 0.0
        qator.append(q)
        iz.append((float(c[0]), float(c[1])))
        ishonchlar.append({"t": q["t"], "ishonch": round(ish, 3), "nuqtalar": kam, "xiralik": round(xir, 1)})

    yoz(t0, g0, 1.0, len(pe))
    for t, k in it:
        g = cv2.cvtColor(k, cv2.COLOR_BGR2GRAY)
        a1, b1 = _oqim(oldin, g, pe, oxirgi)
        M, ish = _oxshash(a1, b1)
        if M is None or ish < 0.5 or len(a1) < 0.3 * len(pe):
            # Adashdi (tez harakat): element birinchi kadrga ORB bilan to'g'ridan-to'g'ri moslanadi
            Ea = _orb_mutlaq(orb, ref_kp, ref_ds, g)
            if Ea is not None:
                M = Ea @ np.linalg.inv(E)
                M, ish = M[:2], 0.5
                E = Ea
                n = np.zeros_like(g)
                bx = cv2.transform(np.array([[[x, y], [x + w, y], [x + w, y + h], [x, y + h]]], np.float32), E[:2])[0]
                cv2.fillConvexPoly(n, bx.astype(np.int32), 255)
                b1 = _nuqtalar(g, cv2.erode(n, np.ones((5, 5), np.uint8)))
                oxirgi = M
            else:
                M2 = _shablon(oldin, g, E, (x, y, w, h), oxirgi)
                if M2 is not None:
                    a1, b1 = _oqim(oldin, g, pe, M2)
                    M, ish = _oxshash(a1, b1)
                    if M is None:
                        M, ish = M2, 0.3
                if M is not None:
                    E = _3x3(M) @ E
                    oxirgi = M
        else:
            E = _3x3(M) @ E
            oxirgi = M
        if a.kamera and pk is not None:
            a2, b2 = _oqim(oldin, g, pk)
            Mk, _ = _oxshash(a2, b2)
            if Mk is not None:
                K = _3x3(Mk) @ K
            pk = b2.reshape(-1, 1, 2)
            if len(pk) < 40:  # fon nuqtalarini yangilash: element hozirgi joyidan tashqarida
                bx = cv2.transform(np.array([[[x, y], [x + w, y], [x + w, y + h], [x, y + h]]], np.float32), E[:2])[0]
                n = np.full_like(g, 255)
                cv2.fillConvexPoly(n, bx.astype(np.int32), 0)
                n = cv2.erode(n, np.ones((31, 31), np.uint8))
                pk = np.concatenate([pk, _nuqtalar(g, n, 300 - len(pk))]).astype(np.float32)
        pe = b1.reshape(-1, 1, 2)
        if len(pe) < 12:  # element nuqtalarini yangilash: hozirgi quti ichidan
            bx = cv2.transform(np.array([[[x, y], [x + w, y], [x + w, y + h], [x, y + h]]], np.float32), E[:2])[0]
            n = np.zeros_like(g)
            cv2.fillConvexPoly(n, bx.astype(np.int32), 255)
            n = cv2.erode(n, np.ones((5, 5), np.uint8))
            pe = np.concatenate([pe, _nuqtalar(g, n)]).astype(np.float32)
        yoz(t, g, ish, len(pe))
        oldin = g
    cap.release()
    if len(qator) < 4:
        raise Xato("Kamida 4 kadr kerak")
    with open(os.path.join(papka, "namunalar.json"), "w", encoding="utf-8") as f:
        json.dump({"element": a.nom or "element", "namunalar": qator}, f, ensure_ascii=False)
    with open(os.path.join(papka, "namunalar.csv"), "w", encoding="utf-8") as f:
        kal = list(qator[0])
        f.write(",".join(kal) + "\n")
        for q in qator:
            f.write(",".join(str(q[k]) for k in kal) + "\n")
    rasm = k0.copy()
    cv2.rectangle(rasm, (int(x), int(y)), (int(x + w), int(y + h)), (0, 200, 255), max(2, W // 400))
    cv2.polylines(rasm, [np.array(iz, np.int32)], False, (60, 60, 255), max(2, W // 400))
    cv2.imwrite(os.path.join(papka, "iz.jpg"), cv2.resize(rasm, (min(W, 720), int(H * min(W, 720) / W))),
                [cv2.IMWRITE_JPEG_QUALITY, 85])
    from egri import tahlil
    kanallar = ["x", "y", "masshtab", "burilish"] + (["nisbiy_x", "nisbiy_y", "nisbiy_masshtab"] if a.kamera else [])
    eg = tahlil(a.nom or "element", [{k: q[k] for k in ["t"] + kanallar} for q in qator])
    if a.kamera:
        eg_k = tahlil("kamera", [{k: q[k] for k in ("t", "kamera_x", "kamera_y", "kamera_masshtab")} for q in qator])
        eg["kamera_harakati"] = eg_k["harakatlar"]
    chiqar(eg, os.path.join(papka, "egri.json"))
    past = [i for i in ishonchlar if i["ishonch"] < 0.5 or i["nuqtalar"] < 6]
    xr = [i["xiralik"] for i in ishonchlar]
    chiqar({"papka": papka, "kadrlar": len(qator), "fps": round(fps, 3),
            "past_ishonchli_kadrlar": [i["t"] for i in past][:30],
            "xiralik": {"min": min(xr), "max": max(xr),
                        "izoh": "harakat paytida keskin pasaysa — motion blur bor (kalitda motion blur yoqilgan)"},
            "harakatlar": [{k: h[k] for k in ("kanal", "asosiy_harakat", "qiymat_boshi", "qiymat_oxiri", "easing",
                                               "ae_influence", "overshoot_foiz", "bounce_soni")} for h in eg["harakatlar"]],
            "kamera_harakati": [{k: h[k] for k in ("kanal", "asosiy_harakat", "qiymat_boshi", "qiymat_oxiri", "easing")}
                                for h in eg.get("kamera_harakati", [])]})


def shaffoflik(a):
    x, y, w, h = [int(round(v)) for v in _quti(a.quti)]
    cap, fps = _ochish(a.video)

    def kadr(t):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, k = cap.read()
        if not ok:
            raise Xato(f"{t} s da kadr yo'q")
        return k[y:y + h, x:x + w].astype(np.float64)

    B, F = kadr(a.bosh), kadr(a.toliq)
    d = (F - B).ravel()
    n = float(d @ d)
    if n < 1e-3 * d.size:
        raise Xato("Fon va to'liq kadr deyarli bir xil: quti yoki vaqtlar noto'g'ri")
    out = []
    boshi = a.boshi if a.boshi is not None else min(a.bosh, a.toliq)
    oxiri = a.oxiri if a.oxiri is not None else max(a.bosh, a.toliq)
    for t, k in _kadrlar(cap, fps, boshi, oxiri):
        I = k[y:y + h, x:x + w].astype(np.float64).ravel() - B.ravel()
        out.append({"t": round(t, 4), "shaffoflik": round(float(np.clip(I @ d / n, -0.2, 1.2)) * 100, 1)})
    cap.release()
    from egri import tahlil
    chiqar({"namunalar": out, "egri": tahlil("shaffoflik", out)["harakatlar"] if len(out) >= 4 else []})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="buyruq", required=True)
    k = s.add_parser("kuzat")
    k.add_argument("video")
    k.add_argument("--boshi", type=float, required=True)
    k.add_argument("--oxiri", type=float, required=True)
    k.add_argument("--quti", required=True)
    k.add_argument("--kamera", action="store_true")
    k.add_argument("--nom")
    k.add_argument("--chiqish")
    k.set_defaults(fn=kuzat)
    o = s.add_parser("shaffoflik")
    o.add_argument("video")
    o.add_argument("--quti", required=True)
    o.add_argument("--bosh", type=float, required=True, help="element yo'q kadr vaqti")
    o.add_argument("--toliq", type=float, required=True, help="element to'liq ko'ringan kadr vaqti")
    o.add_argument("--boshi", type=float)
    o.add_argument("--oxiri", type=float)
    o.set_defaults(fn=shaffoflik)
    a = p.parse_args()
    asosiy(lambda: a.fn(a))


if __name__ == "__main__":
    main()
