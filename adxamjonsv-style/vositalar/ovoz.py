"""Ovoz tahlili: o'lchov, zarbalar, effektni harakatga moslash, aralashmani oldindan hisoblash.

  python ovoz.py malumot FAYL                 # davomiylik, LUFS, true peak, jimlik, zarbalar
  python ovoz.py zarba SFX1.mp3 SFX2.mp3 ...   # har effektning eng baland nuqtasi (fayl boshidan, s)
  python ovoz.py aralash --asosiy nutq.wav --sfx reja.json [--davomiylik 12.98] [--wav mix.wav]

reja.json: [{"fayl": "...whoosh.mp3", "hodisa": 1.77, "db": -8}, {"fayl": "...", "start": 3.2, "db": -12}, ...]
  "hodisa" — harakatning eng tez nuqtasi: effekt zarbasi aynan shu vaqtga tushadigan start hisoblanadi.
  "start"  — tayyor start vaqti (AE layer startTime).
Natija: har effektning AE uchun startTime va dB, aralashma LUFS, true peak, clipping, qoida buzilishlari.

Muhim: bu modul to'lqin shaklini O'LCHAYDI (balandlik, cho'qqi, jimlik). Ovozning ma'nosini (so'z, kayfiyat,
tembr) eshitmaydi. Nutq matni kerak bo'lsa whisper ishlatiladi; ovoz haqida "eshitdim" deyilmaydi.
"""
import argparse
import json
import math
import os
import re

from umumiy import Xato, asosiy, chiqar, fayl_bor, ishga, vaqtinchalik_papka

OYNA = 480  # 48 kHz da 10 ms


def _darajalar(fayl):
    """Har 10 ms oynaning cho'qqi darajasi (dBFS)."""
    out, _ = ishga(["ffmpeg", "-v", "error", "-i", fayl, "-af",
                    f"aresample=48000,asetnsamples={OYNA},astats=metadata=1:reset=1,"
                    "ametadata=print:key=lavfi.astats.Overall.Peak_level:file=-", "-f", "null", "-"])
    ts, ds, t = [], [], None
    for q in out.splitlines():
        m = re.search(r"pts_time:([-+\d.eE]+)", q)
        if m:
            t = float(m.group(1))
            continue
        m = re.search(r"Peak_level=(\S+)", q)
        if m and t is not None:
            v = m.group(1)
            ts.append(t)
            ds.append(-120.0 if "inf" in v else max(-120.0, float(v)))
    if not ts:
        raise Xato(f"Ovoz o'qilmadi (ovoz oqimi yo'qmi?): {fayl}")
    return ts, ds


def _ebur128(fayl_yoki_args):
    args = fayl_yoki_args if isinstance(fayl_yoki_args, list) else ["-i", fayl_yoki_args]
    _, err = ishga(["ffmpeg", "-v", "info", "-nostats"] + args + ["-af", "ebur128=peak=true", "-f", "null", "-"]
                   if not isinstance(fayl_yoki_args, list) else ["ffmpeg", "-v", "info", "-nostats"] + args)
    xulosa = err[err.rfind("Summary:"):]
    g = lambda r: (float(re.search(r, xulosa).group(1)) if re.search(r, xulosa) else None)
    return {"lufs": g(r"I:\s*(-?[\d.]+)\s*LUFS"), "lra": g(r"LRA:\s*(-?[\d.]+)\s*LU"),
            "true_peak_dbfs": g(r"Peak:\s*(-?[\d.]+)\s*dBFS")}


def zarbalar(ts, ds, chegara=-30.0, otish=9.0, oraliq=0.08):
    """Keskin ko'tarilish nuqtalari: daraja oldingi 100 ms eng pastidan `otish` dB ga oshgan mahalliy cho'qqi."""
    out = []
    for i in range(1, len(ds) - 1):
        if ds[i] < chegara or ds[i] < ds[i - 1] or ds[i] < ds[i + 1]:
            continue
        oldin = min(ds[max(0, i - 10):i])
        if ds[i] - oldin >= otish and (not out or ts[i] - out[-1]["vaqt"] >= oraliq):
            out.append({"vaqt": round(ts[i], 3), "db": round(ds[i], 1), "kotarilish_db": round(ds[i] - oldin, 1)})
    return out


def jimliklar(fayl, chegara_db=-40, eng_kam=0.25):
    _, err = ishga(["ffmpeg", "-v", "info", "-nostats", "-i", fayl, "-af",
                    f"silencedetect=n={chegara_db}dB:d={eng_kam}", "-f", "null", "-"])
    bosh = [float(x) for x in re.findall(r"silence_start:\s*([-\d.]+)", err)]
    oxir = [float(x) for x in re.findall(r"silence_end:\s*([-\d.]+)", err)]
    return [{"boshi": round(max(0, b), 3), "oxiri": round(oxir[i], 3) if i < len(oxir) else None}
            for i, b in enumerate(bosh)]


def malumot(a):
    f = fayl_bor(a.fayl)
    ts, ds = _darajalar(f)
    r = {"fayl": f, "davomiylik": round(ts[-1] + OYNA / 48000, 3), "eng_baland_db": round(max(ds), 1),
         "eng_baland_vaqt": round(ts[ds.index(max(ds))], 3)}
    r.update(_ebur128(f))
    r["jimliklar"] = jimliklar(f)
    r["zarbalar"] = zarbalar(ts, ds)
    r["izoh"] = "To'lqin o'lchovi; ovoz mazmuni eshitilmagan."
    chiqar(r)


def zarba_nuqtasi(f):
    ts, ds = _darajalar(f)
    i = ds.index(max(ds))
    return {"fayl": f, "zarba_s": round(ts[i], 3), "zarba_db": round(ds[i], 1),
            "davomiylik": round(ts[-1] + OYNA / 48000, 3)}


def zarba(a):
    chiqar([zarba_nuqtasi(fayl_bor(f)) for f in a.fayllar])


def aralash(a):
    asos = fayl_bor(a.asosiy)
    with open(fayl_bor(a.sfx), encoding="utf-8") as fh:
        reja = json.load(fh)
    if not isinstance(reja, list) or not reja:
        raise Xato("reja.json bo'sh bo'lmagan ro'yxat bo'lishi kerak")
    keshlar, natija, ogoh = {}, [], []
    for i, r in enumerate(reja):
        f = fayl_bor(r["fayl"])
        if f not in keshlar:
            keshlar[f] = zarba_nuqtasi(f)
        z = keshlar[f]
        if "hodisa" in r:
            start = r["hodisa"] - z["zarba_s"]
        elif "start" in r:
            start = r["start"]
        else:
            raise Xato(f"{i + 1}-effektda 'hodisa' yoki 'start' yo'q")
        natija.append({"n": i + 1, "fayl": f, "nom": os.path.splitext(os.path.basename(f))[0],
                       "start": round(start, 3), "zarba_vaqti": round(start + z["zarba_s"], 3),
                       "db": r.get("db", -10)})
    tartib = sorted(natija, key=lambda x: x["zarba_vaqti"])
    for p, q in zip(tartib, tartib[1:]):
        if p["nom"] == q["nom"]:
            ogoh.append(f"{p['nom']} ketma-ket ikki marta ({p['zarba_vaqti']} va {q['zarba_vaqti']} s)")
    # Aralashma: asosiy ovoz + har effekt o'z start'ida (manfiy start — fayl boshidan kesiladi)
    kirish, filtr = ["-i", asos], []
    for k, r in enumerate(natija, start=1):
        kirish += ["-i", r["fayl"]]
        kes = f"atrim=start={-r['start']:.3f}," if r["start"] < 0 else ""
        kech = int(round(max(0, r["start"]) * 1000))
        filtr.append(f"[{k}:a]aresample=48000,{kes}asetpts=PTS-STARTPTS,adelay={kech}:all=1,volume={r['db']}dB[s{k}]")
    yorliq = "".join(f"[s{k}]" for k in range(1, len(natija) + 1))
    filtr.append(f"[0:a]aresample=48000[n0];[n0]{yorliq}amix=inputs={len(natija) + 1}:normalize=0:duration=first[m]")
    if a.davomiylik:
        filtr[-1] += f";[m]atrim=0:{a.davomiylik}[m2]"
    son = "[m2]" if a.davomiylik else "[m]"
    wav = a.wav or os.path.join(vaqtinchalik_papka("ovoz"), "aralashma.wav")
    ishga(["ffmpeg", "-v", "error", "-y"] + kirish + ["-filter_complex", ";".join(filtr), "-map", son, wav])
    olchov = _ebur128(wav)
    ts, ds = _darajalar(wav)
    clip = [round(t, 2) for t, d in zip(ts, ds) if d >= -0.1]
    if olchov["true_peak_dbfs"] is not None and olchov["true_peak_dbfs"] > -1.0:
        ogoh.append(f"true peak {olchov['true_peak_dbfs']} dBFS: -1 dBFS dan yuqori, effektlarni pasaytiring")
    if clip:
        ogoh.append(f"clipping: {clip[:10]}")
    chiqar({"ae_qatlamlar": [{k: r[k] for k in ("n", "nom", "start", "db", "zarba_vaqti")} for r in natija],
            "aralashma": wav, "olchov": olchov, "eng_baland_vaqt": round(ts[ds.index(max(ds))], 3),
            "ogohlantirish": ogoh, "izoh": "To'lqin o'lchovi; tinglab tekshirish egasida."})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="buyruq", required=True)
    m = s.add_parser("malumot")
    m.add_argument("fayl")
    m.set_defaults(fn=malumot)
    z = s.add_parser("zarba")
    z.add_argument("fayllar", nargs="+")
    z.set_defaults(fn=zarba)
    r = s.add_parser("aralash")
    r.add_argument("--asosiy", required=True)
    r.add_argument("--sfx", required=True)
    r.add_argument("--davomiylik", type=float)
    r.add_argument("--wav")
    r.set_defaults(fn=aralash)
    a = p.parse_args()
    asosiy(lambda: a.fn(a))


if __name__ == "__main__":
    main()
