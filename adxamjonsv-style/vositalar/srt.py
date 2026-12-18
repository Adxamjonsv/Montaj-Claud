"""SRT tuzilmasi: vaqt, ritm, pauza, fikr guruhlari, raqamlar, nomlar, kalit so'zlar va grafika nomzodlari.

  python srt.py tahlil FAYL.srt [--chiqish srt.json] [--grafika-ulush 0.6]

Bu modul matnning TUZILMASINI o'lchaydi. Gapning ma'nosi, kayfiyati, qaysi obyekt tilga olingani — Claude o'qib
`ma_no`, `kayfiyat`, `obyektlar`, `vizual_qaror` maydonlarini to'ldiradi (ish/srt-xarita.md). Nomzodlar — qoidaga
asoslangan taklif, qaror emas.

Har segment: vaqt, davomiylik, belgi/s, so'z/s, oldingi pauza, o'qishga yetarli vaqtmi, raqam/pul/foiz/sana,
nomlar (ichki bosh harf), savol/undov, sanash, kalit so'zlar, fikr guruhi.
Grafika zichligi: barcha fikrlarning `--grafika-ulush` qismigacha grafika nomzodi oladi; qolgani faqat subtitr
(SRT matni baribir ekranda to'liq — QOIDALAR).
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umumiy import Xato, asosiy, chiqar  # noqa: E402

VAQT = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")
SOZ = re.compile(r"[0-9A-Za-zА-Яа-яЁёЎўҚқҒғҲҳ'ʻʼ‘’`-]+", re.U)
TOXTASH = set("""va bilan uchun bu u shu ham esa lekin ammo yoki bir mi da ga ni dan siz biz men sen ular kabi qilib holda
nazar qat'i emas bor yo'q juda eng har hech nima qanday qachon qayerda nega yana endi hali faqat agar chunki deb
o'zi o'z sizga sizni sizning bizga bizning ularning shunday mana ana ham-da hamda the a an and or of to in on for
is are be with you your we our it this that""".split())
OYLAR = "yanvar fevral mart aprel may iyun iyul avgust sentabr oktabr noyabr dekabr".split()
PUL = re.compile(r"(\$|€|so'm|som|сум|dollar|evro|euro|usd|mln|million|mlrd|ming)", re.I)
FOIZ = re.compile(r"\d+([.,]\d+)?\s*(%|foiz)", re.I)
RAQAM = re.compile(r"\d+(?:[.,\s]\d{3})*(?:[.,]\d+)?")
# "bir" ko'pincha "bitta/qandaydir" ma'nosida (bir o'zingiz) — raqam deb olinmaydi
SON_SOZ = set("ikki uch to'rt besh olti yetti sakkiz to'qqiz o'n yigirma o'ttiz qirq ellik oltmish yetmish "
              "sakson to'qson yuz ming".split())
CHAQIRIQ = re.compile(r"\b\w+(ing|ingiz|nglar|ng)\b[.!]?\s*$|qo'ng'iroq|bog'laning|yozing|murojaat|obuna|bosing|"
                      r"keling|ulguring|buyurtma", re.I)
JOY = re.compile(r"(shahar|tuman|viloyat|ko'cha|mahalla|metro|markaz|lokatsiya|manzil|toshkent|samarqand|buxoro|"
                 r"andijon|farg'ona|namangan|xorazm|qarshi|navoiy|jizzax|nukus|termiz|guliston)", re.I)


def _norm(s):
    return re.sub(r"[ʻʼ‘’`]", "'", s)


def _t(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")[:3]) / 1000


def oqish(yol):
    if not os.path.isfile(yol):
        raise Xato(f"SRT topilmadi: {yol}")
    with open(yol, encoding="utf-8-sig", errors="replace") as f:
        bloklar = re.split(r"\n\s*\n", f.read().replace("\r\n", "\n").strip())
    seg = []
    for b in bloklar:
        q = [x for x in b.split("\n") if x.strip()]
        i = next((k for k, x in enumerate(q) if VAQT.search(x)), None)
        if i is None:
            continue
        m = VAQT.search(q[i]).groups()
        matn = _norm(" ".join(q[i + 1:]).strip())
        if matn:
            seg.append({"boshi": round(_t(*m[:4]), 3), "oxiri": round(_t(*m[4:]), 3), "matn": matn})
    if not seg:
        raise Xato("SRT da segment topilmadi")
    seg.sort(key=lambda x: x["boshi"])
    return seg


def _kalitlar(matn, n=3):
    sozlar = [s.strip("-'") for s in SOZ.findall(matn)]
    nomzod = [s for s in sozlar if s and s.lower() not in TOXTASH and len(s) > 2 and not s.isdigit()]
    # uzunroq va bosh harfli so'zlar oldinda (o'zbek tilida o'zak + qo'shimcha uzun so'z ko'pincha mazmunli)
    nomzod.sort(key=lambda s: (-(s[0].isupper()), -len(s)))
    out = []
    for s in nomzod:
        if s.lower() not in [o.lower() for o in out]:
            out.append(s)
    return out[:n]


def segment_tahlili(s, oldingi):
    m = s["matn"]
    dav = max(0.001, s["oxiri"] - s["boshi"])
    sozlar = SOZ.findall(m)
    bosh_harf = m.isupper() and len(m) > 3
    nomlar = []
    if not bosh_harf:
        for i, w in enumerate(sozlar):
            boshida = i == 0 or re.search(re.escape(w), m).start() == 0
            if w[:1].isupper() and not boshida and w.lower() not in TOXTASH:
                nomlar.append(w)
    raqamlar = [r.strip() for r in RAQAM.findall(m) if r.strip()]
    son_sozlar = [w for w in sozlar if w.lower() in SON_SOZ]
    r = {
        "boshi": s["boshi"], "oxiri": s["oxiri"], "dav": round(dav, 3), "matn": m,
        "belgi_s": round(len(m) / dav, 1), "soz_s": round(len(sozlar) / dav, 2),
        "pauza_oldin": round(s["boshi"] - oldingi["oxiri"], 3) if oldingi else round(s["boshi"], 3),
        "oqishga_yetarli": len(sozlar) / dav <= 3.5,
        "raqamlar": raqamlar, "son_sozlar": son_sozlar,
        "pul": bool(PUL.search(m)) and bool(raqamlar or son_sozlar), "foiz": bool(FOIZ.search(m)),
        "sana": any(o in m.lower() for o in OYLAR) or bool(re.search(r"\b(19|20)\d{2}\b", m)),
        "joy": [j for j in JOY.findall(m)], "nomlar": nomlar,
        "savol": m.rstrip().endswith("?"), "undov": m.rstrip().endswith("!"),
        "sanash": m.count(",") >= 2 or (m.count(",") >= 1 and " va " in m),
        "bosh_harfli": bosh_harf, "kalit_sozlar": _kalitlar(m),
        "chaqiriq": bool(CHAQIRIQ.search(m.lower())),
        "gap_tugadi": bool(re.search(r"[.?!…]\s*$", m)),
        # Claude to'ldiradi:
        "ma_no": None, "kayfiyat": None, "obyektlar": None, "vizual_qaror": None,
    }
    return r


def _nomzodlar(r):
    n = []
    if r["foiz"] or r["pul"]:
        n.append(("infografika", "raqamli qiymat (pul/foiz) — katta raqam, sanoq animatsiyasi", 3))
    elif r["raqamlar"] or r["son_sozlar"]:
        n.append(("infografika", "raqam tilga olingan — sanoq yoki raqam urg'usi", 2))
    if r["sana"]:
        n.append(("infografika", "sana/yil — vaqt chizig'i yoki sana plashkasi", 1))
    if r["sanash"]:
        n.append(("2d_motion", "sanash — ketma-ket elementlar, ro'yxat yoki ikonkalar", 2))
    if r["joy"]:
        n.append(("2d_motion", "joy nomi — xarita belgisi yoki joylashuv ikonkasi", 2))
    if r["nomlar"]:
        n.append(("tipografiya", "nom/brend — tipografik urg'u yoki pastki yozuv", 2))
    if r["chaqiriq"]:
        n.append(("kinetik_tipografiya", "chaqiriq (CTA) — eng katta urg'u, brend/kontakt", 3))
    if r["savol"]:
        n.append(("kinetik_tipografiya", "savol — so'zma-so'z ochilish, javobdan oldin pauza", 1))
    if r["undov"]:
        n.append(("kinetik_tipografiya", "undov — kuchli urg'u, zarba bilan", 1))
    return [{"toifa": t, "sabab": s, "kuch": k} for t, s, k in n]


def tahlil(a):
    seg = oqish(a.fayl)
    out, oldingi, fikr, oldingi_r, fikr_boshi = [], None, 0, None, seg[0]["boshi"]
    for s in seg:
        r = segment_tahlili(s, oldingi)
        if oldingi is not None and (oldingi_r["gap_tugadi"] or r["pauza_oldin"] > 0.35
                                    or (r["boshi"] - fikr_boshi > 4.0 and not oldingi_r["matn"].rstrip().endswith(","))):
            fikr += 1
        if oldingi is None or fikr != (oldingi_r.get("fikr") if oldingi_r else -1):
            fikr_boshi = r["boshi"]
        r["fikr"] = fikr
        r["nomzodlar"] = _nomzodlar(r)
        out.append(r)
        oldingi, oldingi_r = s, r
    # Fikr darajasida grafika zichligi: eng kuchli nomzodli fikrlar tanlanadi, ketma-ket 3 og'ir sahna bo'lmaydi
    fikrlar = {}
    for r in out:
        fikrlar.setdefault(r["fikr"], []).append(r)
    kuch = {f: max([n["kuch"] for r in rr for n in r["nomzodlar"]] or [0]) for f, rr in fikrlar.items()}
    byudjet = max(1, round(a.grafika_ulush * len(fikrlar)))
    tanlangan = set(sorted([f for f in kuch if kuch[f] > 0], key=lambda f: (-kuch[f], f))[:byudjet])
    ketma = 0
    for f in sorted(fikrlar):
        if f in tanlangan:
            ketma += 1
            if ketma >= 3 and kuch[f] < 3:
                tanlangan.discard(f)
                ketma = 0
        else:
            ketma = 0
    oxirgi = max(fikrlar)
    for r in out:
        r["grafika_nomzodi"] = r["fikr"] in tanlangan
        if r["fikr"] == oxirgi and not r["nomzodlar"]:
            r["nomzodlar"].append({"toifa": "kinetik_tipografiya", "sabab": "oxirgi fikr — xulosa/CTA urg'usi bo'lishi mumkin", "kuch": 1})
    dav = out[-1]["oxiri"]
    jami_soz = sum(len(SOZ.findall(r["matn"])) for r in out)
    natija = {
        "fayl": os.path.abspath(a.fayl), "segmentlar_soni": len(out), "fikrlar_soni": len(fikrlar),
        "davomiylik": dav, "ortacha_soz_s": round(jami_soz / max(0.001, sum(r["dav"] for r in out)), 2),
        "ritm": "tez" if jami_soz / dav > 3 else ("sekin" if jami_soz / dav < 1.8 else "o'rta"),
        "uzun_pauzalar": [{"vaqt": r["boshi"], "pauza": r["pauza_oldin"]} for r in out if r["pauza_oldin"] > 0.6],
        "oqishga_qiyin": [r["boshi"] for r in out if not r["oqishga_yetarli"]],
        "grafika_fikrlari": sorted(tanlangan), "segmentlar": out,
        "claude_uchun": "Har segmentni o'qib ma_no, kayfiyat, obyektlar (tilga olingan narsa/harakat) va vizual_qaror "
                        "(toifa + texnika ID yoki 'faqat subtitr') maydonlarini to'ldir. Nomzodlar faqat taklif.",
    }
    chiqar(natija, a.chiqish)
    if a.chiqish:
        chiqar({k: natija[k] for k in ("segmentlar_soni", "fikrlar_soni", "ritm", "grafika_fikrlari", "uzun_pauzalar",
                                        "oqishga_qiyin")} | {"chiqish": a.chiqish})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="buyruq", required=True)
    t = s.add_parser("tahlil")
    t.add_argument("fayl")
    t.add_argument("--chiqish")
    t.add_argument("--grafika-ulush", type=float, default=0.6)
    t.set_defaults(fn=tahlil)
    a = p.parse_args()
    asosiy(lambda: a.fn(a))


if __name__ == "__main__":
    main()
