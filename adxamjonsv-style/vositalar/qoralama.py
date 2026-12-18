"""Qoralama render va kadrma-kadr sifat tekshiruvi.

  python qoralama.py render --loyiha X.aep --komp NOM [--boshi 2.5 --oxiri 4.0 --fps 50] [--kenglik 540]
  python qoralama.py tekshir VIDEO [--chiqish hisobot.json]
  python qoralama.py sahna VIDEO          # faqat sahna kesimlari, qora va qotgan joylar

render: aerender bilan VAQTINCHALIK papkaga (%TEMP%/adxamjonsv/qoralama/...) render qiladi, asl loyiha
saqlanmaydi va o'zgarmaydi, yakuniy render papkasiga tegilmaydi. Keyin kichik nusxa yasab, avtomatik tekshiradi.
aerender loyihaning DISKDAGI saqlangan holatini oladi: AE'dagi saqlanmagan o'zgarishlar qoralamaga tushmaydi.

tekshir: har ikki qo'shni kadr orasidagi farqni o'lchaydi va topadi:
  - sakrash: bitta kadrda keskin o'zgarish (element sakrab ketgan yoki kesim),
  - qotish: harakat o'rtasida bir kadr o'zgarmay qolgan (takror kadr, stutter),
  - notekis tezlik: harakat davomida tezlik bir kadrda keskin o'zgargan (shubhali, kadrlarni ko'rish kerak),
  - qotgan oraliqlar (>=0.1 s), qora kadrlar, sahna kesimlari.
Har muammo uchun kadr.py zich buyrug'i beriladi: avtomatik natija ko'rib tasdiqlanadi.
Matn o'qilishi va ustma-ust tushish AE ichida tekshiriladi (ish/qoralama-qc.md), bu modul tasvir farqini o'lchaydi.
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import time

from umumiy import Xato, asosiy, chiqar, ishga, vaqtinchalik_papka, video_malumot

OM_SHABLONLAR = ["H.264 - Match Render Settings - 15 Mbps", "H.264 - Match Render Settings - 5 Mbps", None]


def aerender_yoli():
    nomzodlar = sorted(glob.glob(r"C:\Program Files\Adobe\Adobe After Effects*\Support Files\aerender.exe"))
    nomzodlar += sorted(glob.glob("/Applications/Adobe After Effects*/aerender"))
    if not nomzodlar:
        raise Xato("aerender topilmadi: After Effects o'rnatilgan papkani tekshiring")
    return nomzodlar[-1]


def render(a):
    if not os.path.isfile(a.loyiha):
        raise Xato(f"Loyiha topilmadi: {a.loyiha}")
    papka = vaqtinchalik_papka(f"qoralama/{a.komp}_{time.strftime('%Y%m%d_%H%M%S')}")
    asl = os.path.join(papka, "qoralama.mp4")
    cmd = [aerender_yoli(), "-project", os.path.abspath(a.loyiha), "-comp", a.komp, "-RStemplate", "Draft Settings",
           "-sound", "ON"]
    if a.boshi is not None or a.oxiri is not None:
        if not a.fps:
            raise Xato("--boshi/--oxiri bilan --fps ham bering (kompozitsiya FPS)")
        if a.boshi is not None:
            cmd += ["-s", str(int(round(a.boshi * a.fps)))]
        if a.oxiri is not None:
            cmd += ["-e", str(int(round(a.oxiri * a.fps)) - 1)]
    oxirgi = ""
    for om in OM_SHABLONLAR:
        chiqish = asl if om else os.path.join(papka, "qoralama.avi")
        c = cmd + (["-OMtemplate", om] if om else []) + ["-output", chiqish]
        r = subprocess.run(c, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=a.vaqt)
        topildi = glob.glob(os.path.join(papka, "qoralama*.*"))
        if r.returncode == 0 and topildi:
            asl = topildi[0]
            break
        oxirgi = "\n".join((r.stdout + r.stderr).strip().splitlines()[-6:])
    else:
        raise Xato(f"aerender render qila olmadi:\n{oxirgi}")
    kichik = os.path.join(papka, "qoralama_kichik.mp4")
    ishga(["ffmpeg", "-v", "error", "-y", "-i", asl, "-vf", f"scale={a.kenglik}:-2", "-c:v", "libx264", "-crf", "20",
           "-preset", "veryfast", "-c:a", "aac", kichik])
    hisobot = tekshiruv(kichik)
    hisobot["render"] = {"papka": papka, "asl": asl, "kichik": kichik, "loyiha": os.path.abspath(a.loyiha), "komp": a.komp}
    chiqar(hisobot, os.path.join(papka, "hisobot.json"))
    chiqar(_qisqa(hisobot))


def kadr_farqlari(video, kenglik=240):
    """Har kadr uchun oldingi kadrdan o'rtacha yorug'lik farqi (0..255)."""
    out, _ = ishga(["ffmpeg", "-v", "error", "-i", video, "-an", "-vf",
                    f"scale={kenglik}:-2,format=gray,boxblur=2:1,tblend=all_mode=difference,signalstats,"
                    "metadata=print:key=lavfi.signalstats.YAVG:file=-", "-f", "null", "-"])
    vaqtlar, qiymatlar, t = [], [], None
    for q in out.splitlines():
        m = re.search(r"pts_time:([\d.]+)", q)
        if m:
            t = float(m.group(1))
            continue
        m = re.search(r"YAVG=([-+\d.eE]+)", q)
        if m and t is not None:
            vaqtlar.append(t)
            qiymatlar.append(float(m.group(1)))
    return vaqtlar, qiymatlar


def sahna_malumoti(video, chegara=12.0):
    _, err = ishga(["ffmpeg", "-v", "info", "-i", video, "-an", "-vf",
                    f"scdet=threshold={chegara},blackdetect=d=0.04:pix_th=0.08,freezedetect=n=-55dB:d=0.1",
                    "-f", "null", "-"])
    kesim = [{"vaqt": round(float(t), 3), "kuch": round(float(s), 1)}
             for s, t in re.findall(r"lavfi\.scd\.score:\s*([\d.]+),\s*lavfi\.scd\.time:\s*([\d.]+)", err)]
    qora = [{"boshi": float(a), "oxiri": float(b)} for a, b in re.findall(r"black_start:([\d.]+)\s+black_end:([\d.]+)", err)]
    fs = [float(x) for x in re.findall(r"freeze_start:\s*([\d.]+)", err)]
    fe = [float(x) for x in re.findall(r"freeze_end:\s*([\d.]+)", err)]
    qot = [{"boshi": round(s, 3), "oxiri": round(e, 3) if i < len(fe) else None}
           for i, (s, e) in enumerate(zip(fs, fe + [None] * (len(fs) - len(fe))))]
    birlash = []
    for q in qot:  # bir-biriga ulangan bo'laklarni bitta oraliq qilamiz
        if birlash and birlash[-1]["oxiri"] is not None and q["boshi"] - birlash[-1]["oxiri"] < 0.03:
            birlash[-1]["oxiri"] = q["oxiri"]
        else:
            birlash.append(dict(q))
    return {"kesimlar": kesim, "qora": qora, "qotgan_oraliqlar": birlash}


def tekshiruv(video):
    m = video_malumot(video)
    ts, d = kadr_farqlari(video)
    s = sahna_malumoti(video)
    kesim_vaqtlari = [k["vaqt"] for k in s["kesimlar"]]
    dt = 1.0 / (m.get("fps") or 25)
    harakat = 0.6  # shundan katta farq — kadrda harakat bor
    muammo = []
    # Sakrash: farq mahalliy fondan (atrofdagi 9 kadr medianasi) ancha katta. Sakrab-qaytish ikki qo'shni
    # cho'qqi beradi, ular bitta hodisa qilib birlashtiriladi.
    cho = [False] * len(d)
    for i in range(len(d)):
        atrof = sorted(d[max(0, i - 4):i] + d[i + 1:i + 5])
        fon = atrof[len(atrof) // 2] if atrof else 0
        cho[i] = d[i] > 4 and d[i] > 3 * max(fon, 0.3)
    i = 0
    while i < len(d):
        if cho[i]:
            j = i
            while j + 1 < len(d) and cho[j + 1]:
                j += 1
            kesimda = any(ts[i] - 1.5 * dt <= k <= ts[j] + 1.5 * dt for k in kesim_vaqtlari)
            eng = max(d[i:j + 1])
            if kesimda or eng > 20:
                muammo.append({"vaqt": ts[i], "tur": "kesim", "farq": round(eng, 2),
                               "izoh": "sahna kesimi yoki keskin o'tish (rejadagimi?)"})
            else:
                muammo.append({"vaqt": ts[i], "tur": "sakrash", "farq": round(eng, 2), "kadrlar": j - i + 1,
                               "izoh": "sakrab qaytdi" if j > i else "bir kadrda keskin o'zgarish"})
            i = j + 1
        else:
            i += 1
    yaqin = lambda k: any(cho[max(0, k - 2):k + 3])
    for i in range(1, len(d) - 1):
        a, b, c = d[i - 1], d[i], d[i + 1]
        if yaqin(i):
            continue
        if a > harakat and c > harakat and b < 0.2 * min(a, c):
            muammo.append({"vaqt": ts[i], "tur": "qotish", "farq": round(b, 2), "izoh": "harakat o'rtasida takror kadr"})
        elif min(a, b) > 1.5 and (b / a > 3 or a / b > 3) and c > harakat:
            muammo.append({"vaqt": ts[i], "tur": "notekis_tezlik", "farq": round(b, 2), "izoh": "tezlik bir kadrda keskin o'zgardi"})
    for q in s["qotgan_oraliqlar"]:
        muammo.append({"vaqt": q["boshi"], "tur": "qotgan_oraliq", "oxiri": q["oxiri"],
                       "izoh": "tasvir o'zgarmaydi (ataylab to'xtashmi?)"})
    for q in s["qora"]:
        muammo.append({"vaqt": q["boshi"], "tur": "qora", "oxiri": q["oxiri"], "izoh": "qora kadr"})
    muammo.sort(key=lambda x: x["vaqt"])
    for x in muammo:
        x["vaqt"] = round(x["vaqt"], 3)
        x["korish"] = (f'python kadr.py zich "{video}" --boshi {max(0, x["vaqt"] - 0.12):.2f} '
                       f'--oxiri {x["vaqt"] + 0.12:.2f}')
    jiddiy = [x for x in muammo if x["tur"] in ("sakrash", "qotish", "qora")]
    return {"video": m, "kadrlar_tahlil": len(d), "sahna": s, "muammolar": muammo,
            "xulosa": {"jiddiy": len(jiddiy), "shubhali": len([x for x in muammo if x["tur"] == "notekis_tezlik"]),
                       "malumot": len([x for x in muammo if x["tur"] in ("kesim", "qotgan_oraliq")]),
                       "holat": "toza" if not jiddiy else "tuzatish kerak"},
           "farqlar": [[round(t, 3), round(v, 2)] for t, v in zip(ts, d)]}


def _qisqa(h):
    return {k: h[k] for k in ("xulosa", "muammolar") if k in h} | ({"render": h["render"]} if "render" in h else {})


def tekshir(a):
    h = tekshiruv(a.video)
    chiqar(h, a.chiqish) if a.chiqish else None
    chiqar(_qisqa(h))


def sahna(a):
    m = video_malumot(a.video)
    chiqar({"video": m} | sahna_malumoti(a.video, a.chegara))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="buyruq", required=True)
    r = s.add_parser("render")
    r.add_argument("--loyiha", required=True)
    r.add_argument("--komp", required=True)
    r.add_argument("--boshi", type=float)
    r.add_argument("--oxiri", type=float)
    r.add_argument("--fps", type=float)
    r.add_argument("--kenglik", type=int, default=540)
    r.add_argument("--vaqt", type=int, default=1800, help="aerender uchun eng ko'p soniya")
    r.set_defaults(fn=render)
    t = s.add_parser("tekshir")
    t.add_argument("video")
    t.add_argument("--chiqish")
    t.set_defaults(fn=tekshir)
    c = s.add_parser("sahna")
    c.add_argument("video")
    c.add_argument("--chegara", type=float, default=12.0)
    c.set_defaults(fn=sahna)
    a = p.parse_args()
    if a.buyruq == "render" and not shutil.which("ffmpeg"):
        raise SystemExit("XATO: ffmpeg topilmadi")
    asosiy(lambda: a.fn(a))


if __name__ == "__main__":
    main()
