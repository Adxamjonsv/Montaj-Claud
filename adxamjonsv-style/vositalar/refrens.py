"""Refrens bilim kutubxonasi: tahlil, texnikalar, qidiruv, moslik.

  python refrens.py tahlil VIDEO [--nom "qisqa nom"] [--qayta] [--odamsiz]
  python refrens.py texnika REF_ID --fayl texnika.json          # bitta texnika yoki ro'yxat qo'shish/yangilash
  python refrens.py baho TEXNIKA_ID yoqdi|yoqmadi|tozalash [--izoh "..."]
  python refrens.py qidir [so'zlar ...] [--toifa kamera] [--teg spiker] [--faqat-olchangan] [--soni 15]
  python refrens.py moslik ID ID ...                            # refrens yoki texnika IDlari
  python refrens.py royxat
  python refrens.py indeks                                      # indeks.json ni qayta qurish

Kutubxona: `<skill>/kutubxona/refs/<ID>/` — profil.json, profil.md, umumiy.jpg, sahnalar.jpg.
ID — fayl sha1 xeshidan (`R` + 8 belgi): bir video ikki marta tahlil qilinmaydi.
`tahlil` faqat o'lchaydi (kesim, ritm, harakat energiyasi, palitra, yorug'lik, ovoz, sinxron, odam).
Texnikalarni (nima uchun / qanday / qachon) Claude kadrlarni ko'rib va harakat.py/egri.py bilan o'lchab yozadi.
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umumiy import Xato, asosiy, chiqar, ishga, shrift_yoli, vaqtinchalik_papka, video_malumot  # noqa: E402

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KUTUBXONA = os.environ.get("ADXAMJONSV_KUTUBXONA") or os.path.join(SKILL, "kutubxona")  # sinovlar alohida papka beradi
REFS = os.path.join(KUTUBXONA, "refs")
INDEKS = os.path.join(KUTUBXONA, "indeks.json")
VENV_PY = os.path.join(os.path.expanduser("~"), "VideoMontaj", "venv-tahlil", "Scripts", "python.exe")

TOIFALAR = {
    "tipografiya": "shrift, o'lcham, ierarxiya, juftliklar",
    "kinetik_tipografiya": "matn animatsiyasi, so'zma-so'z, maska bilan ochilish",
    "3d_grafika": "3D obyekt, chuqurlik, perspektiva",
    "2d_motion": "shakllar, ikonkalar, chiziqlar, stikerlar",
    "infografika": "raqam, diagramma, ro'yxat, taqqoslash",
    "kamera": "kamera / null harakati, zoom, panorama, parallaks",
    "otish": "sahnalar orasidagi o'tish",
    "pastki_yozuv": "lower third, ism-lavozim plashkasi",
    "subtitr": "subtitr uslubi va joyi",
    "zarrachalar": "particle, chang, uchqun",
    "kino_effekt": "glow, blur, light leak, grain, flare",
    "rang": "palitra, grading, kontrast",
    "yoruglik": "yorug'lik, soya, chuqurlik",
    "ovoz_dizayn": "SFX, musiqa, ritm, sinxron",
    "kompozitsiya": "joylashuv, bo'sh joy, odam va matn munosabati",
    "maska_qatlam": "maska, matte, odam ortidagi matn, qatlamlar",
    "obyekt_animatsiya": "element harakati: kirish, chiqish, overshoot",
    "reklama": "tijorat reklamasi tili",
    "hujjatli": "hujjatli film grafikasi",
    "ijtimoiy_tarmoq": "Reels/TikTok montaj tili",
}
ISHONCH = ("olchangan", "korilgan", "taxmin")
SOZ = re.compile(r"[\w'ʻʼ‘’]+", re.U)


# --- Yordamchilar -------------------------------------------------------------------------------
def _norm(s):
    return re.sub(r"[ʻʼ‘’`]", "'", (s or "").lower())


def _sha1(yol):
    h = hashlib.sha1()
    with open(yol, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _profil_yoli(rid):
    return os.path.join(REFS, rid, "profil.json")


def profil_oqi(rid):
    p = _profil_yoli(rid)
    if not os.path.isfile(p):
        raise Xato(f"Refrens topilmadi: {rid} (refrens.py royxat)")
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def profil_yoz(pr):
    os.makedirs(os.path.join(REFS, pr["id"]), exist_ok=True)
    chiqar(pr, _profil_yoli(pr["id"]))
    with open(os.path.join(REFS, pr["id"], "profil.md"), "w", encoding="utf-8") as f:
        f.write(_markdown(pr))


def hamma_profillar():
    if not os.path.isdir(REFS):
        return []
    out = []
    for d in sorted(os.listdir(REFS)):
        if os.path.isfile(_profil_yoli(d)):
            out.append(profil_oqi(d))
    return out


# --- Avtomatik o'lchovlar -------------------------------------------------------------------------
def _palitra(video, dav, k=6):
    """Video bo'ylab 24 kadrdan piksel olib k-means (stdlib). Ulush bilan HEX palitra va umumiy yorug'lik."""
    qadam = max(dav / 24.0, 0.05)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-an", "-vf",
                        f"fps=1/{qadam:.4f},scale=36:64:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise Xato("Palitra uchun kadr o'qilmadi")
    b = r.stdout
    px = [(b[i], b[i + 1], b[i + 2]) for i in range(0, len(b) - 2, 3)]
    # yorug'lik / to'yinganlik
    yor = [(0.2126 * p[0] + 0.7152 * p[1] + 0.0722 * p[2]) / 255 for p in px]
    toy = [((max(p) - min(p)) / max(p)) if max(p) else 0 for p in px]
    ys = sorted(yor)
    # k-means++ ga o'xshash boshlash: yorug'lik bo'yicha teng bo'laklardan
    srt = sorted(px, key=lambda p: sum(p))
    mark = [srt[int((i + 0.5) * len(srt) / k)] for i in range(k)]
    for _ in range(12):
        guruh = [[] for _ in range(k)]
        for p in px[::2]:
            j = min(range(k), key=lambda c: (p[0] - mark[c][0]) ** 2 + (p[1] - mark[c][1]) ** 2 + (p[2] - mark[c][2]) ** 2)
            guruh[j].append(p)
        mark = [tuple(sum(c[i] for c in g) / len(g) for i in range(3)) if g else mark[j] for j, g in enumerate(guruh)]
    jami = sum(len(g) for g in guruh) or 1
    pal = sorted(({"hex": "#%02X%02X%02X" % tuple(int(round(v)) for v in m), "ulush": round(len(g) / jami, 3)}
                  for m, g in zip(mark, guruh) if g), key=lambda x: -x["ulush"])
    return {"palitra": pal, "yoruglik": round(sum(yor) / len(yor), 3),
            "kontrast": round(ys[int(0.95 * len(ys))] - ys[int(0.05 * len(ys))], 3),
            "toyinganlik": round(sum(toy) / len(toy), 3),
            "fon": "qorong'i" if ys[len(ys) // 2] < 0.3 else ("yorug'" if ys[len(ys) // 2] > 0.65 else "o'rta")}


def _harakat(video):
    from qoralama import kadr_farqlari
    ts, d = kadr_farqlari(video, 240)
    if not d:
        return {}, []
    s = sorted(d)
    p90 = s[int(0.9 * len(s))]
    egri, i, bin_ = [], 0, 0.25
    while i < len(ts):
        t0 = ts[i]
        bol = []
        while i < len(ts) and ts[i] < t0 + bin_:
            bol.append(d[i])
            i += 1
        egri.append([round(t0, 2), round(sum(bol) / len(bol), 2)])
    cho = [round(ts[j], 3) for j in range(1, len(d) - 1)
           if d[j] >= max(p90, 1.0) and d[j] >= d[j - 1] and d[j] >= d[j + 1]]
    tinch = sum(1 for v in d if v < 0.3) / len(d)
    # Silliq o'tish nomzodlari: kadr farqi mahalliy fondan ancha baland bo'lgan qisqa oraliqlar (blur, zoom, maska)
    med = s[len(s) // 2]
    chegara = max(12.0, 6 * med)
    otish, j = [], 0
    while j < len(d):
        if d[j] >= chegara:
            k = j
            while k + 1 < len(d) and d[k + 1] >= 0.5 * chegara:
                k += 1
            if k - j <= 30:  # 0.5–1 s dan uzun bo'lsa — bu o'tish emas, uzoq harakat
                otish.append({"boshi": round(ts[j], 3), "oxiri": round(ts[k], 3), "kuch": round(max(d[j:k + 1]), 1)})
            j = k + 1
        else:
            j += 1
    return {"ortacha": round(sum(d) / len(d), 2), "p90": round(p90, 2), "tinch_ulush": round(tinch, 3),
            "egri_025s": egri, "chuqqilar": cho[:200], "silliq_otishlar": otish}, cho


def _ovoz(video):
    import ovoz
    try:
        ts, ds = ovoz._darajalar(video)
    except Xato:
        return None, []
    z = ovoz.zarbalar(ts, ds)
    ol = ovoz._ebur128(video)
    zt = [x["vaqt"] for x in z]
    oraliq = sorted(b - a for a, b in zip(zt, zt[1:]))
    return {"lufs": ol["lufs"], "true_peak_dbfs": ol["true_peak_dbfs"], "lra": ol["lra"], "zarbalar_soni": len(z),
            "zarbalar": z[:120], "zarba_oraliq_median": round(oraliq[len(oraliq) // 2], 3) if oraliq else None,
            "izoh": "to'lqin o'lchovi; ovoz mazmuni (musiqa janri, so'z) eshitilmagan"}, zt


def _sinxron(hodisalar, zarbalar, oyna=0.07):
    if not hodisalar or not zarbalar:
        return None
    sil = []
    for h in hodisalar:
        z = min(zarbalar, key=lambda x: abs(x - h))
        sil.append(z - h)
    yaqin = [s for s in sil if abs(s) <= oyna]
    ss = sorted(yaqin)
    return {"hodisalar": len(hodisalar), "zarbaga_tushgan_foiz": round(100 * len(yaqin) / len(hodisalar), 1),
            "median_siljish_ms": round(1000 * ss[len(ss) // 2]) if ss else None}


def _odam(video):
    if not os.path.isfile(VENV_PY):
        return {"izoh": "venv-tahlil yo'q — odam tahlili o'tkazib yuborildi"}
    r = subprocess.run([VENV_PY, os.path.join(os.path.dirname(__file__), "odam.py"), "video", video, "--qadam", "1"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        return {"izoh": "odam.py xato: " + (r.stdout + r.stderr).strip().splitlines()[-1][:200]}
    j = json.loads(r.stdout)
    n = j["namunalar"] or 1
    return {"manba": j["manba"], "odam_bor_ulush": round(j["yuz_bor_kadrlar"] / n, 2),
            "bosh_harakat_hududi": j["bosh_harakat_hududi"], "matn_tasmasi": j["butun_video_matn_tasmasi"],
            "spiker_video": j["yuz_bor_kadrlar"] / n > 0.5}


def _varaqlar(video, papka, vaqtlar, nom, kenglik=240, ustun=6):
    """Berilgan vaqtlardagi kadrlarni vaqt yozuvi bilan bitta JPG varaqqa yig'adi."""
    tmp = vaqtinchalik_papka("refrens_kadr_" + os.path.basename(papka))
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    sh = shrift_yoli()
    for i, t in enumerate(vaqtlar):
        dt = (f",drawtext=fontfile='{sh}':text='{t:.2f} s':x=6:y=6:fontsize=20:fontcolor=white:"
              "box=1:boxcolor=black@0.6:boxborderw=4") if sh else ""
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(0, t):.3f}", "-i", video, "-frames:v", "1",
                        "-vf", f"scale={kenglik}:-2{dt}", "-q:v", "4", os.path.join(tmp, f"k_{i:03d}.jpg")],
                       capture_output=True)
    n = len([f for f in os.listdir(tmp) if f.endswith(".jpg")])
    if not n:
        return None
    qator = math.ceil(n / ustun)
    chiq = os.path.join(papka, nom)
    ishga(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", os.path.join(tmp, "k_%03d.jpg"), "-vf",
           f"tile={min(ustun, n)}x{qator}:padding=4:color=gray", "-frames:v", "1", "-q:v", "5", chiq])
    if os.path.getsize(chiq) > 1_000_000:  # kutubxona qoidasi: varaq 1 MB dan kichik
        ishga(["ffmpeg", "-v", "error", "-y", "-i", chiq, "-vf", "scale=iw*0.7:-2", "-q:v", "7", chiq + ".tmp.jpg"])
        os.replace(chiq + ".tmp.jpg", chiq)
    return nom


def tahlil(a):
    video = os.path.abspath(a.video)
    m = video_malumot(video)
    if "kenglik" not in m:
        raise Xato("Videoda tasvir oqimi yo'q")
    sha = _sha1(video)
    rid = "R" + sha[:8]
    if os.path.isfile(_profil_yoli(rid)) and not a.qayta:
        pr = profil_oqi(rid)
        ozgardi = False
        if video not in pr["fayl"]["yollar"]:
            pr["fayl"]["yollar"].append(video)
            ozgardi = True
        if a.nom and a.nom != pr["nom"]:  # nomni yangilash qayta tahlilsiz
            pr["nom"] = a.nom
            ozgardi = True
        if ozgardi:
            profil_yoz(pr)
            indeks_qur()
        chiqar({"id": rid, "holat": "kutubxonada bor — qayta tahlil qilinmadi (--qayta bilan yangilanadi)",
                "texnikalar": len(pr["texnikalar"]), "profil": _profil_yoli(rid)})
        return
    from qoralama import sahna_malumoti
    dav = m["davomiylik"]
    sahna = sahna_malumoti(video)
    kes = [k["vaqt"] for k in sahna["kesimlar"]]
    chegaralar = [0.0] + kes + [dav]
    kadr_dav = sorted(b - a_ for a_, b in zip(chegaralar, chegaralar[1:]) if b - a_ > 0.02)
    harakat, cho = _harakat(video)
    # Sahna chegaralari: keskin kesimlar + silliq o'tishlar (0.3 s ichidagilar birlashtiriladi)
    hamma = sorted(kes + [(o["boshi"] + o["oxiri"]) / 2 for o in harakat.get("silliq_otishlar", [])])
    birl = []
    for t in hamma:
        if not birl or t - birl[-1] > 0.3:
            birl.append(t)
    chegaralar = [0.0] + birl + [dav]
    kadr_dav = sorted(b - a_ for a_, b in zip(chegaralar, chegaralar[1:]) if b - a_ > 0.02)
    rang = _palitra(video, dav)
    ovoz_, zt = _ovoz(video) if m.get("ovoz") else (None, [])
    pr_eski = profil_oqi(rid) if os.path.isfile(_profil_yoli(rid)) else None
    pr = {
        "id": rid, "nom": a.nom or (pr_eski or {}).get("nom") or os.path.splitext(os.path.basename(video))[0],
        "tahlil_sanasi": datetime.date.today().isoformat(),
        "fayl": {"yollar": [video], "sha1": sha, "hajm": os.path.getsize(video)},
        "video": {k: m.get(k) for k in ("davomiylik", "kenglik", "balandlik", "fps", "ovoz")},
        "avtomatik": {
            "kesimlar": sahna["kesimlar"], "qotgan_oraliqlar": sahna["qotgan_oraliqlar"], "qora": sahna["qora"],
            "kadr_davomiyligi": {"soni": len(kadr_dav), "median": round(kadr_dav[len(kadr_dav) // 2], 2),
                                 "ortacha": round(sum(kadr_dav) / len(kadr_dav), 2),
                                 "min": round(kadr_dav[0], 2), "max": round(kadr_dav[-1], 2),
                                 "keskin_kesimlar": len(kes), "silliq_otishlar": len(harakat.get("silliq_otishlar", [])),
                                 "izoh": "kesim (scdet) + silliq o'tish nomzodlari (kadr farqi cho'qqisi); nomzodni kadrda tasdiqla"},
            "harakat": harakat, "rang": rang, "ovoz": ovoz_,
            "sinxron": {"kesim": _sinxron(kes, zt), "harakat_chuqqisi": _sinxron(cho, zt)} if zt else None,
            "odam": None if a.odamsiz else _odam(video),
        },
        "toifalar": (pr_eski or {}).get("toifalar", []),
        "texnikalar": (pr_eski or {}).get("texnikalar", []),
        "kadrlar": {},
    }
    papka = os.path.join(REFS, rid)
    os.makedirs(papka, exist_ok=True)
    umumiy_v = [dav * (i + 0.5) / 24 for i in range(24)]
    pr["kadrlar"]["umumiy"] = _varaqlar(video, papka, umumiy_v, "umumiy.jpg")
    orta = [(b + a_) / 2 for a_, b in zip(chegaralar, chegaralar[1:]) if b - a_ > 0.02][:24]
    if len(orta) > 1:
        pr["kadrlar"]["sahnalar"] = _varaqlar(video, papka, orta, "sahnalar.jpg")
    profil_yoz(pr)
    indeks_qur()
    chiqar({"id": rid, "holat": "tahlil qilindi", "profil": _profil_yoli(rid),
            "korish": [os.path.join(papka, v) for v in pr["kadrlar"].values() if v],
            "qisqa": _qisqa(pr), "keyingi_qadam": "Varaqlarni ko'r, muhim harakatlarni kadr.py zich + harakat.py bilan o'lcha, "
                                                 "texnikalarni `refrens.py texnika` bilan yoz (ish/kutubxona.md)"})


def _qisqa(pr):
    av = pr["avtomatik"]
    kd = av["kadr_davomiyligi"]
    s = {"davomiylik": pr["video"]["davomiylik"], "kesimlar": len(av["kesimlar"]),
         "silliq_otishlar": kd.get("silliq_otishlar"), "kadr_median_s": kd["median"],
         "harakat_ortacha": av["harakat"].get("ortacha"), "tinch_ulush": av["harakat"].get("tinch_ulush"),
         "fon": av["rang"]["fon"], "palitra": [p["hex"] for p in av["rang"]["palitra"][:5]]}
    if av.get("ovoz"):
        s["lufs"] = av["ovoz"]["lufs"]
        s["zarbalar"] = av["ovoz"]["zarbalar_soni"]
    if av.get("sinxron") and av["sinxron"].get("kesim"):
        s["kesim_zarbada_foiz"] = av["sinxron"]["kesim"]["zarbaga_tushgan_foiz"]
    if av.get("odam") and "spiker_video" in av["odam"]:
        s["spiker"] = av["odam"]["spiker_video"]
    return s


def _markdown(pr):
    av = pr["avtomatik"]
    q = _qisqa(pr)
    L = [f"# {pr['id']} — {pr['nom']}", "",
         f"Tahlil: {pr['tahlil_sanasi']}. Fayl: `{pr['fayl']['yollar'][0]}` (sha1 `{pr['fayl']['sha1'][:12]}`).",
         f"Video: {pr['video']['kenglik']}x{pr['video']['balandlik']}, {pr['video']['fps']} fps, {pr['video']['davomiylik']} s.",
         "", "## Avtomatik o'lchovlar", "",
         f"- Kesimlar: {q['kesimlar']} keskin, {q.get('silliq_otishlar')} silliq o'tish nomzodi; sahna davomiyligi median {q['kadr_median_s']} s "
         f"(min {av['kadr_davomiyligi']['min']}, max {av['kadr_davomiyligi']['max']})",
         f"- Harakat energiyasi o'rtacha {q['harakat_ortacha']}, tinch kadrlar {round(100 * (q['tinch_ulush'] or 0))}%",
         f"- Rang: fon {q['fon']}, yorug'lik {av['rang']['yoruglik']}, kontrast {av['rang']['kontrast']}, "
         f"to'yinganlik {av['rang']['toyinganlik']}",
         "- Palitra: " + ", ".join(f"`{p['hex']}` {round(100 * p['ulush'])}%" for p in av["rang"]["palitra"])]
    if av.get("ovoz"):
        L.append(f"- Ovoz: {av['ovoz']['lufs']} LUFS, {av['ovoz']['zarbalar_soni']} zarba, "
                 f"oraliq median {av['ovoz']['zarba_oraliq_median']} s (to'lqin o'lchovi)")
    if av.get("sinxron"):
        for k, v in av["sinxron"].items():
            if v:
                L.append(f"- Sinxron ({k}): {v['zarbaga_tushgan_foiz']}% zarbaga ±70 ms ichida, median {v['median_siljish_ms']} ms")
    if av.get("odam"):
        L.append(f"- Odam: {json.dumps(av['odam'], ensure_ascii=False)}")
    L += ["", "Kadrlar: " + ", ".join(f"`{v}`" for v in pr["kadrlar"].values() if v), "",
          "## Texnikalar", ""]
    if not pr["texnikalar"]:
        L.append("Hali yozilmagan.")
    for t in pr["texnikalar"]:
        L += [f"### {t['id']} — {t['nom']}  ({t['toifa']}, {t['ishonch']}{', baho: ' + t['baho'] if t.get('baho') else ''})",
              f"- Nima uchun ishlaydi: {t.get('nima_uchun', '—')}", f"- Qanday: {t['qanday']}",
              f"- Qachon ishlatiladi: {t['qachon']}"]
        if t.get("vaqtlar"):
            L.append("- Vaqtlar: " + ", ".join(f"{v[0]}–{v[1]} s" for v in t["vaqtlar"]))
        if t.get("parametrlar"):
            L.append(f"- Parametrlar: `{json.dumps(t['parametrlar'], ensure_ascii=False)}`")
        if t.get("takrorlash"):
            L.append(f"- AE'da: {t['takrorlash']}")
        if t.get("mos") or t.get("zid"):
            L.append(f"- Mos: {', '.join(t.get('mos', [])) or '—'}; zid: {', '.join(t.get('zid', [])) or '—'}")
        L.append("")
    return "\n".join(L) + "\n"


# --- Texnikalar ----------------------------------------------------------------------------------
MAJBURIY = ("toifa", "nom", "qanday", "qachon", "ishonch")


def texnika(a):
    pr = profil_oqi(a.ref)
    with open(a.fayl, encoding="utf-8") as f:
        j = json.load(f)
    royxat = j if isinstance(j, list) else [j]
    natija = []
    for t in royxat:
        yoq = [k for k in MAJBURIY if not t.get(k)]
        if yoq:
            raise Xato(f"Texnikada majburiy maydon yo'q: {yoq} ({t.get('nom')})")
        if t["toifa"] not in TOIFALAR:
            raise Xato(f"Noma'lum toifa '{t['toifa']}'. Mavjud: {', '.join(TOIFALAR)}")
        if t["ishonch"] not in ISHONCH:
            raise Xato(f"ishonch quyidagilardan biri: {ISHONCH}")
        if t["ishonch"] == "olchangan" and not t.get("olchov"):
            raise Xato(f"'{t['nom']}': olchangan deyilgan, lekin `olchov` (vosita va natija fayli) berilmagan")
        for k in ("teglar", "mos", "zid", "foydalanish"):
            t[k] = [_norm(x) for x in t.get(k, [])]
        eski = next((x for x in pr["texnikalar"] if (t.get("id") and x["id"] == t["id"]) or x["nom"] == t["nom"]), None)
        if eski:
            t["id"] = eski["id"]
            t.setdefault("baho", eski.get("baho"))
            pr["texnikalar"][pr["texnikalar"].index(eski)] = t
            natija.append({"id": t["id"], "holat": "yangilandi"})
        else:
            n = 1 + max([int(x["id"].split("-T")[1]) for x in pr["texnikalar"]] or [0])
            t["id"] = f"{pr['id']}-T{n}"
            t.setdefault("baho", None)
            pr["texnikalar"].append(t)
            natija.append({"id": t["id"], "holat": "qo'shildi"})
        t["manba"] = {"ref": pr["id"], "nom": pr["nom"]}
    pr["toifalar"] = sorted({t["toifa"] for t in pr["texnikalar"]})
    profil_yoz(pr)
    indeks_qur()
    chiqar({"ref": pr["id"], "natija": natija})


def baho(a):
    rid = a.texnika.split("-T")[0]
    pr = profil_oqi(rid)
    t = next((x for x in pr["texnikalar"] if x["id"] == a.texnika), None)
    if not t:
        raise Xato(f"Texnika topilmadi: {a.texnika}")
    t["baho"] = None if a.qiymat == "tozalash" else a.qiymat
    if a.izoh:
        t["baho_izoh"] = f"{datetime.date.today().isoformat()}: {a.izoh}"
    profil_yoz(pr)
    indeks_qur()
    chiqar({"id": t["id"], "baho": t["baho"]})


# --- Indeks, qidiruv -----------------------------------------------------------------------------
def indeks_qur():
    refs, tex = [], []
    for pr in hamma_profillar():
        q = _qisqa(pr)
        refs.append({"id": pr["id"], "nom": pr["nom"], "toifalar": pr["toifalar"], "texnikalar": len(pr["texnikalar"]),
                     **{k: q.get(k) for k in ("davomiylik", "kadr_median_s", "fon", "palitra", "spiker")}})
        for t in pr["texnikalar"]:
            tex.append({k: t.get(k) for k in ("id", "nom", "toifa", "ishonch", "baho", "teglar", "mos", "zid",
                                              "foydalanish", "qachon", "nima_uchun", "qanday")} | {"ref": pr["id"]})
    os.makedirs(KUTUBXONA, exist_ok=True)
    chiqar({"yangilandi": datetime.datetime.now().isoformat(timespec="seconds"), "refs": refs, "texnikalar": tex}, INDEKS)
    return refs, tex


def _indeks():
    if not os.path.isfile(INDEKS):
        return indeks_qur()
    with open(INDEKS, encoding="utf-8") as f:
        j = json.load(f)
    return j["refs"], j["texnikalar"]


def _ball(t, sozlar):
    if not sozlar:
        return 1.0
    matn = _norm(" ".join([t["nom"] or "", t.get("qanday") or "", t.get("qachon") or "", t.get("nima_uchun") or "",
                           " ".join(t.get("teglar") or []), " ".join(t.get("foydalanish") or []), t["toifa"]]))
    tok = set(SOZ.findall(matn))
    b = 0.0
    for s in sozlar:
        if s in tok:
            b += 2
        elif any(x.startswith(s[:max(4, len(s) - 2)]) for x in tok):  # o'zbek qo'shimchalari: "raqamlar" ~ "raqam"
            b += 1
        if s in (t.get("teglar") or []) or s == t["toifa"]:
            b += 2
    return b


def qidir(a):
    _, tex = _indeks()
    sozlar = [_norm(s) for s in a.sozlar]
    out = []
    for t in tex:
        if a.toifa and t["toifa"] != a.toifa:
            continue
        if a.teg and _norm(a.teg) not in (t.get("teglar") or []):
            continue
        if a.faqat_olchangan and t["ishonch"] != "olchangan":
            continue
        b = _ball(t, sozlar)
        if sozlar and b == 0:
            continue
        b += {"yoqdi": 3, "yoqmadi": -6}.get(t.get("baho"), 0) + {"olchangan": 1, "korilgan": 0.5}.get(t["ishonch"], 0)
        out.append((b, t))
    out.sort(key=lambda x: -x[0])
    chiqar({"topildi": len(out), "natija": [{"ball": round(b, 1), **{k: t.get(k) for k in
            ("id", "nom", "toifa", "ishonch", "baho", "qachon", "teglar")}} for b, t in out[:a.soni]],
            "izoh": "baho 'yoqmadi' bo'lgan texnika ro'yxatda qoladi, lekin ishlatilmaydi (AFZALLIKLAR.md)"})


def royxat(a):
    refs, tex = _indeks()
    chiqar({"refrenslar": refs, "texnikalar_soni": len(tex),
            "toifalar": {k: sum(1 for t in tex if t["toifa"] == k) for k in TOIFALAR if any(t["toifa"] == k for t in tex)}})


# --- Moslik ---------------------------------------------------------------------------------------
def _lab(hexs):
    r, g, b = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in (r, g, b)]
    x = (0.4124 * lin[0] + 0.3576 * lin[1] + 0.1805 * lin[2]) / 0.95047
    y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    z = (0.0193 * lin[0] + 0.1192 * lin[1] + 0.9505 * lin[2]) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    return 116 * f(y) - 16, 500 * (f(x) - f(y)), 200 * (f(y) - f(z))


def _palitra_masofa(p1, p2):
    """Vaznli o'rtacha: har rangdan ikkinchi palitradagi eng yaqin ranggacha ΔE76."""
    def bir(a, b):
        return sum(x["ulush"] * min(math.dist(_lab(x["hex"]), _lab(y["hex"])) for y in b) for x in a) / max(
            1e-9, sum(x["ulush"] for x in a))
    return (bir(p1, p2) + bir(p2, p1)) / 2


def moslik(a):
    birliklar = []
    for i in a.idlar:
        if "-T" in i:
            pr = profil_oqi(i.split("-T")[0])
            t = next((x for x in pr["texnikalar"] if x["id"] == i), None)
            if not t:
                raise Xato(f"Texnika topilmadi: {i}")
            birliklar.append({"id": i, "pr": pr, "tex": [t]})
        else:
            pr = profil_oqi(i)
            birliklar.append({"id": i, "pr": pr, "tex": pr["texnikalar"]})
    juft = []
    for x in range(len(birliklar)):
        for y in range(x + 1, len(birliklar)):
            A, B = birliklar[x], birliklar[y]
            sabab, daraja = [], 0
            if A["pr"]["id"] != B["pr"]["id"]:
                ra, rb = A["pr"]["avtomatik"]["rang"], B["pr"]["avtomatik"]["rang"]
                dE = _palitra_masofa(ra["palitra"], rb["palitra"])
                if ra["fon"] != rb["fon"] and "o'rta" not in (ra["fon"], rb["fon"]):
                    sabab.append(f"fon: {ra['fon']} va {rb['fon']} — bitta videoda faqat bittasi asosiy bo'lsin")
                    daraja = max(daraja, 1)
                if dE > 35:
                    sabab.append(f"palitralar uzoq (ΔE≈{dE:.0f}) — rangni bitta refrensdan oling")
                    daraja = max(daraja, 1)
                ka, kb = A["pr"]["avtomatik"]["kadr_davomiyligi"]["median"], B["pr"]["avtomatik"]["kadr_davomiyligi"]["median"]
                if max(ka, kb) / max(0.05, min(ka, kb)) > 3:
                    sabab.append(f"montaj ritmi farqli (kadr median {ka} va {kb} s) — bitta ritmga keltiring")
                    daraja = max(daraja, 1)
            ta = {tg for t in A["tex"] for tg in (t.get("teglar") or []) + [t["toifa"]]}
            tb = {tg for t in B["tex"] for tg in (t.get("teglar") or []) + [t["toifa"]]}
            za = {z for t in A["tex"] for z in (t.get("zid") or [])}
            zb = {z for t in B["tex"] for z in (t.get("zid") or [])}
            z = (za & tb) | (zb & ta)
            if z:
                sabab.append(f"texnika ziddiyati: {', '.join(sorted(z))}")
                daraja = 2
            m = ({mm for t in A["tex"] for mm in (t.get("mos") or [])} & tb) | ({mm for t in B["tex"] for mm in (t.get("mos") or [])} & ta)
            if m:
                sabab.append(f"mos teglar: {', '.join(sorted(m))}")
            juft.append({"a": A["id"], "b": B["id"], "xulosa": ("mos", "ehtiyot", "zid")[daraja], "sabablar": sabab})
    chiqar({"juftlar": juft, "izoh": "Bu o'lchov va teglarga asoslangan maslahat; yakuniy qaror reja.py birlashtir va "
                                    "egasining profili bilan qilinadi"})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="buyruq", required=True)
    t = s.add_parser("tahlil")
    t.add_argument("video")
    t.add_argument("--nom")
    t.add_argument("--qayta", action="store_true")
    t.add_argument("--odamsiz", action="store_true")
    t.set_defaults(fn=tahlil)
    x = s.add_parser("texnika")
    x.add_argument("ref")
    x.add_argument("--fayl", required=True)
    x.set_defaults(fn=texnika)
    b = s.add_parser("baho")
    b.add_argument("texnika")
    b.add_argument("qiymat", choices=["yoqdi", "yoqmadi", "tozalash"])
    b.add_argument("--izoh")
    b.set_defaults(fn=baho)
    q = s.add_parser("qidir")
    q.add_argument("sozlar", nargs="*")
    q.add_argument("--toifa", choices=list(TOIFALAR))
    q.add_argument("--teg")
    q.add_argument("--faqat-olchangan", action="store_true")
    q.add_argument("--soni", type=int, default=15)
    q.set_defaults(fn=qidir)
    m = s.add_parser("moslik")
    m.add_argument("idlar", nargs="+")
    m.set_defaults(fn=moslik)
    s.add_parser("royxat").set_defaults(fn=royxat)
    s.add_parser("indeks").set_defaults(fn=lambda a: chiqar({"refs": len(indeks_qur()[0])}))
    a = p.parse_args()
    asosiy(lambda: a.fn(a))


if __name__ == "__main__":
    main()
