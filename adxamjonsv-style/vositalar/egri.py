"""O'lchangan harakat qiymatlaridan animatsiya xususiyatlarini chiqaradi.

  python egri.py NAMUNALAR.json|.csv [--element nom] [--chiqish natija.json]

Kirish: vaqt bo'yicha namunalar. JSON: [{"t":0.0,"x":..,"y":..,"masshtab":..,"burilish":..,"shaffoflik":..}, ...]
yoki {"element":"nom","namunalar":[...]}; CSV: birinchi qator sarlavha, "t" ustuni majburiy.
Namunalar harakat.py, AE kalit kadrlari yoki qo'lda o'lchashdan kelishi mumkin.

Har kanal (t dan boshqa har ustun) uchun harakat bo'laklari topiladi va har biriga:
boshlanish/tugash vaqti va qiymati, davomiylik, easing turi, AE influence (chiqish/kirish), moslik xatosi,
sakrab o'tish (overshoot), tebranish (bounce), tayyorgarlik (anticipation), joyiga tushish vaqti,
eng katta tezlik va motion blur tavsiyasi. Hammasi o'lchovdan hisoblanadi, taxmin emas.
"""
import argparse
import csv
import json
import math
import os

from umumiy import Xato, chiqar


# --- AE temporal ease modeli -------------------------------------------------------------------
# Ikki kalit orasida tezlik 0 bo'lsa, normallangan progress — kubik Bezier: (0,0) (a,0) (1-b,1) (1,1),
# a = birinchi kalitning chiqish influence'i, b = ikkinchisining kirish influence'i (0..1).
def _bezier_progress(t, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        u = (lo + hi) / 2
        x = 3 * (1 - u) ** 2 * u * a + 3 * (1 - u) * u * u * (1 - b) + u ** 3
        if x < t:
            lo = u
        else:
            hi = u
    u = (lo + hi) / 2
    return 3 * (1 - u) * u * u + u ** 3


def moslash_ease(ts, ps):
    """Normallangan (t 0..1, progress) namunalarga eng yaqin AE influence juftligi."""
    eng = None
    for ai in range(1, 101, 3):
        for bi in range(1, 101, 3):
            a, b = ai / 100, bi / 100
            e = sum((_bezier_progress(t, a, b) - p) ** 2 for t, p in zip(ts, ps))
            if eng is None or e < eng[0]:
                eng = (e, ai, bi)
    _, ai, bi = eng
    for ai2 in range(max(1, ai - 3), min(100, ai + 3) + 1):  # nozik qidiruv
        for bi2 in range(max(1, bi - 3), min(100, bi + 3) + 1):
            a, b = ai2 / 100, bi2 / 100
            e = sum((_bezier_progress(t, a, b) - p) ** 2 for t, p in zip(ts, ps))
            if e < eng[0]:
                eng = (e, ai2, bi2)
    e, ai, bi = eng
    rmse = math.sqrt(e / max(1, len(ts)))
    lin = math.sqrt(sum((t - p) ** 2 for t, p in zip(ts, ps)) / max(1, len(ts)))
    return ai, bi, rmse, lin


def easing_turi(a, b, rmse, lin):
    if lin <= rmse + 0.01 and a < 25 and b < 25:
        return "linear"
    if a < 25 <= b:
        return "ease_out (tez boshlanib, yumshoq to'xtaydi)"
    if b < 25 <= a:
        return "ease_in (sekin boshlanib, tezlashib ketadi)"
    if a >= 25 and b >= 25:
        return "ease_in_out"
    return "deyarli linear"


# --- O'qish ------------------------------------------------------------------------------------
def oqish(yol):
    if not os.path.isfile(yol):
        raise Xato(f"Fayl topilmadi: {yol}")
    element = os.path.splitext(os.path.basename(yol))[0]
    if yol.lower().endswith(".csv"):
        with open(yol, encoding="utf-8") as f:
            qatorlar = [{k: float(v) for k, v in r.items() if v not in ("", None)} for r in csv.DictReader(f)]
    else:
        with open(yol, encoding="utf-8") as f:
            j = json.load(f)
        if isinstance(j, dict):
            element = j.get("element", element)
            j = j.get("namunalar", [])
        qatorlar = j
    if len(qatorlar) < 4 or any("t" not in r for r in qatorlar):
        raise Xato("Kamida 4 ta namuna va har birida 't' kerak")
    qatorlar.sort(key=lambda r: r["t"])
    return element, qatorlar


# --- Tahlil ------------------------------------------------------------------------------------
def _silliq(v, r=1):
    return [sum(v[max(0, i - r):i + r + 1]) / len(v[max(0, i - r):i + r + 1]) for i in range(len(v))]


def boliklar(ts, vs, nisbiy=0.06, mutlaq=1e-6, bosh_kadr=2):
    """Qiymat o'zgarayotgan oraliqlar (indekslar)."""
    tez = [0.0] + [(vs[i] - vs[i - 1]) / max(1e-9, ts[i] - ts[i - 1]) for i in range(1, len(vs))]
    tez = _silliq(tez)
    chegara = max(mutlaq, nisbiy * max(abs(x) for x in tez))
    harakat = [abs(x) > chegara for x in tez]
    out, i = [], 0
    while i < len(harakat):
        if harakat[i]:
            j = i
            while j + 1 < len(harakat) and (harakat[j + 1] or any(harakat[j + 1:j + 1 + bosh_kadr])):
                j += 1
            out.append((max(0, i - 1), min(len(vs) - 1, j)))
            i = j + 1
        else:
            i += 1
    out = [_aniqlash(vs, i0, i1) for i0, i1 in out]
    # Qaytish (overshoot / tebranish) alohida harakat emas: yaqin, teskari va kichikroq bo'lakni qo'shib yuboramiz
    dt = min(ts[k] - ts[k - 1] for k in range(1, len(ts)))
    birlash = []
    for b in out:
        if birlash and b[0] <= birlash[-1][1]:  # aniqlashdan keyin ustma-ust tushgan bo'laklar bitta
            birlash[-1] = (birlash[-1][0], max(b[1], birlash[-1][1]))
            continue
        if birlash:
            a0, a1 = birlash[-1]
            d1, d2 = vs[a1] - vs[a0], vs[b[1]] - vs[b[0]]
            asosiy = vs[birlash[-1][1]] - vs[birlash[-1][0]] if len(birlash[-1]) == 2 else d1
            if (ts[b[0]] - ts[a1]) <= max(3 * dt, 0.08) + 1e-9 and d1 * d2 < 0 and abs(d2) < 0.6 * abs(asosiy):
                birlash[-1] = (a0, b[1])
                continue
        birlash.append(b)
    return birlash, tez


def _aniqlash(vs, i0, i1):
    """Bo'lak chegaralarini aniqlash: qiymat o'zgarsa kengaytirish, tinch bo'lsa qisqartirish."""
    eps = max(1e-9, 1e-3 * abs(vs[i1] - vs[i0]))
    n = len(vs)
    while i0 > 0 and abs(vs[i0] - vs[i0 - 1]) > eps:
        i0 -= 1
    while i1 < n - 1 and abs(vs[i1 + 1] - vs[i1]) > eps:
        i1 += 1
    while i0 < i1 and abs(vs[i0 + 1] - vs[i0]) <= eps:
        i0 += 1
    while i1 > i0 and abs(vs[i1] - vs[i1 - 1]) <= eps:
        i1 -= 1
    return i0, i1


def eng_kam_ozgarish(kanal):
    """Shundan kichik o'zgarish o'lchov shovqini deb olinadi (px, %, gradus)."""
    k = kanal.lower()
    if "masshtab" in k or "scale" in k:
        return 0.5
    if "burilish" in k or "rot" in k:
        return 0.3
    if "shaffof" in k or "opac" in k:
        return 1.0
    return 1.0


def bolak_tahlili(ts, vs, i0, i1, kanal):
    # Tugash qiymati: bo'lakdan keyingi tinch qiymat (yoki oxirgi qiymat)
    v0 = vs[i0]
    keyin = vs[i1:min(len(vs), i1 + 6)]
    v1 = sorted(keyin)[len(keyin) // 2]
    masofa = v1 - v0
    chegara = eng_kam_ozgarish(kanal)
    if max(abs(v) for v in vs) <= 5 and chegara < 1.0 or ("masshtab" in kanal and max(abs(v) for v in vs) <= 5):
        chegara /= 100.0  # qiymat ulushda berilgan (masshtab 0.8, shaffoflik 0..1), foizda emas
    if abs(masofa) < chegara:
        return None
    yon = 1 if masofa > 0 else -1
    p = [(v - v0) / masofa for v in vs[i0:i1 + 1]]
    t = [ts[k] for k in range(i0, i1 + 1)]
    # Tayyorgarlik: asosiy harakatdan oldin teskari tomonga ketish
    tayyor = min(p) < -0.02
    # Asosiy harakat: birinchi marta 1 ga yetguncha (yoki eng katta nuqta)
    k_eng = max(range(len(p)), key=lambda k: p[k])
    # Overshoot bo'lsa asosiy harakat cho'qqigacha, bo'lmasa birinchi marta 1 ga yetguncha
    k_yet = k_eng if p[k_eng] > 1.02 else next((k for k, x in enumerate(p) if x >= 0.999), k_eng)
    k_bosh = max(k for k in range(k_yet + 1) if p[k] <= max(0.0, min(p[:k_yet + 1])) + 1e-9) if tayyor else 0
    tb, te = t[k_bosh], t[k_yet]
    dav = max(1e-9, te - tb)
    pn = [(x - p[k_bosh]) / max(1e-9, (p[k_yet] - p[k_bosh])) for x in p[k_bosh:k_yet + 1]]
    tn = [(x - tb) / dav for x in t[k_bosh:k_yet + 1]]
    a, b, rmse, lin = moslash_ease(tn, pn) if len(tn) >= 3 else (33, 33, 0.0, 0.0)
    oshish = max(p) - 1
    sakrash = oshish > 0.02
    # Tebranish: 1 atrofida ±1% dan katta har ishora almashishi
    teb, ishora = 0, 0
    for x in p[k_yet:]:
        d = x - 1
        if abs(d) > 0.01:
            s = 1 if d > 0 else -1
            if ishora and s != ishora:
                teb += 1
            ishora = s
    joy = next((t[k] for k in range(len(p) - 1, -1, -1) if abs(p[k] - 1) > 0.02), t[0])
    tez_max = max(abs(vs[k] - vs[k - 1]) / max(1e-9, ts[k] - ts[k - 1]) for k in range(i0 + 1, i1 + 1))
    kadr_dt = min(ts[k] - ts[k - 1] for k in range(1, len(ts)))
    natija = {
        "kanal": kanal,
        "boshlanish": round(t[0], 4), "tugash": round(t[-1], 4),
        "asosiy_harakat": [round(tb, 4), round(te, 4)], "davomiylik": round(te - tb, 4),
        "qiymat_boshi": round(v0, 4), "qiymat_oxiri": round(v1, 4), "yonalish": "+" if yon > 0 else "-",
        "easing": easing_turi(a, b, rmse, lin),
        "ae_influence": {"chiqish": a, "kirish": b, "moslik_xatosi": round(rmse, 4), "linear_xatosi": round(lin, 4)},
        "overshoot": sakrash, "overshoot_foiz": round(max(0.0, oshish) * 100, 1),
        "bounce_soni": teb, "anticipation": tayyor,
        "joyiga_tushish": round(joy, 4),
        "tezlik_max_birlik_s": round(tez_max, 3),
        "tezlik_max_birlik_kadr": round(tez_max * kadr_dt, 3),
    }
    # AE ga qayta qurish uchun kalitlar
    kalit = [{"t": round(tb, 4), "v": round(v0 + p[k_bosh] * masofa, 4), "chiqish_inf": a}]
    if sakrash:
        # Cho'qqidan tinch qiymatgacha bo'lgan qaytishni ham o'lchab moslaymiz
        k_tin = next((k for k in range(len(p) - 1, k_eng, -1) if abs(p[k] - 1) > 0.002), len(p) - 1)
        k_tin = min(len(p) - 1, k_tin + 1)
        q = [(p[k_eng] - x) / max(1e-9, p[k_eng] - 1) for x in p[k_eng:k_tin + 1]]
        qt = [(t[k] - t[k_eng]) / max(1e-9, t[k_tin] - t[k_eng]) for k in range(k_eng, k_tin + 1)]
        a2, b2, rmse2, _ = moslash_ease(qt, q) if len(qt) >= 3 else (33, 60, 0.0, 0.0)
        kalit.append({"t": round(t[k_eng], 4), "v": round(v0 + p[k_eng] * masofa, 4), "kirish_inf": b, "chiqish_inf": a2})
        kalit.append({"t": round(t[k_tin], 4), "v": round(v1, 4), "kirish_inf": b2})
        natija["qaytish_moslik_xatosi"] = round(rmse2, 4)
    else:
        kalit.append({"t": round(te, 4), "v": round(v1, 4), "kirish_inf": b})
    if tayyor:
        kalit.insert(0, {"t": round(t[0], 4), "v": round(v0, 4), "chiqish_inf": 33})
    natija["ae_kalitlar"] = kalit
    if kanal in ("x", "y", "pozitsiya"):
        natija["motion_blur"] = "kerak" if natija["tezlik_max_birlik_kadr"] > 25 else (
            "ixtiyoriy" if natija["tezlik_max_birlik_kadr"] > 8 else "shart emas")
    return natija


def tahlil(element, qatorlar):
    ts = [r["t"] for r in qatorlar]
    kanallar = [k for k in qatorlar[0] if k != "t"]
    out = {"element": element, "namunalar": len(ts), "vaqt": [ts[0], ts[-1]], "harakatlar": []}
    for k in kanallar:
        vs = [r.get(k, float("nan")) for r in qatorlar]
        if any(math.isnan(v) for v in vs):
            continue
        bol, _ = boliklar(ts, vs)
        for i0, i1 in bol:
            r = bolak_tahlili(ts, vs, i0, i1, k)
            if r:
                out["harakatlar"].append(r)
    out["harakatlar"].sort(key=lambda r: (r["boshlanish"], r["kanal"]))
    if not out["harakatlar"]:
        out["izoh"] = "Harakat topilmadi: qiymatlar deyarli o'zgarmaydi"
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("namunalar")
    p.add_argument("--element")
    p.add_argument("--chiqish")
    a = p.parse_args()
    try:
        el, q = oqish(a.namunalar)
        chiqar(tahlil(a.element or el, q), a.chiqish)
    except Xato as e:
        raise SystemExit(f"XATO: {e}")


if __name__ == "__main__":
    main()
