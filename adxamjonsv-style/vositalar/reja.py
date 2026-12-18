"""Uslub birlashtirish va SRT storyboard.

  python reja.py birlashtir --tanlov tanlov.json [--chiqish dizayn_tili.json]
  python reja.py storyboard --srt srt.json --dizayn dizayn_tili.json [--odam odam.json] [--chiqish papka]

tanlov.json — Claude texnikalarni kutubxonadan (refrens.py qidir) tanlab yozadi:
  {"rejim": "A|B|C|D", "nom": "loyiha-v7",
   "rollar": {"rang": "R…-T2", "tipografiya": "R…-T1", "harakat": ["R…-T3"], "otish": ["R…-T5"],
              "kinetik_tipografiya": [...], "infografika": [...], "2d_motion": [...], "3d_grafika": [...],
              "kamera": [...], "ovoz_dizayn": [...]},
   "sabab": "nega aynan shular"}
Rejimlar: A — bitta refrensni bevosita takrorlash; B — bitta refrensni yangi mavzuga moslash;
C — bir nechta refrens texnikasini birlashtirish; D — refrenslardan ilhomlangan yangi yo'nalish.

birlashtir: texnikalarni yuklaydi, shaxsiy profil bilan tekshiradi (taqiq teglari, yoqmagan baho), ziddiyatlarni topadi,
rang va shriftni BITTA manbadan oladi, harakat vaqtlarini profil tezligiga moslaydi va dizayn tilini yozadi.
storyboard: srt.py natijasidagi har segmentga dizayn tilidan texnika, vaqt, joy (odam.py tasmasi) va saund belgilaydi,
qoidalarni tekshiradi va montaj-srt jadvalini (storyboard.md) chiqaradi.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umumiy import Xato, asosiy, chiqar  # noqa: E402
import refrens  # noqa: E402

SKILL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFIL = os.path.join(SKILL, "shaxsiy_profil.json")
YAKKA = ("rang", "tipografiya")
ROL_TOIFA = {"rang": {"rang", "yoruglik"}, "tipografiya": {"tipografiya", "subtitr"},
             "harakat": {"obyekt_animatsiya", "kinetik_tipografiya", "2d_motion"}, "otish": {"otish"},
             "kamera": {"kamera"}, "ovoz_dizayn": {"ovoz_dizayn"}}


def _profil():
    if not os.path.isfile(PROFIL):
        return {"taqiqlar": [], "tezlik": {}, "zichlik": {}}
    with open(PROFIL, encoding="utf-8") as f:
        return json.load(f)


def _oqi(yol):
    if not yol or not os.path.isfile(yol):
        raise Xato(f"Fayl topilmadi: {yol}")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def texnika_ol(tid):
    pr = refrens.profil_oqi(tid.split("-T")[0])
    t = next((x for x in pr["texnikalar"] if x["id"] == tid), None)
    if not t:
        raise Xato(f"Texnika topilmadi: {tid}")
    return t, pr


def birlashtir(a):
    tan = _oqi(a.tanlov)
    rejim = tan.get("rejim")
    if rejim not in ("A", "B", "C", "D"):
        raise Xato("rejim A, B, C yoki D bo'lsin")
    prof = _profil()
    taqiq = {t["teg"] for t in prof.get("taqiqlar", []) if t.get("holat") == "tasdiqlangan"}
    yoqmagan = set(prof.get("yoqmagan_texnikalar", []))
    tex, xato, ogoh = {}, [], []
    for rol, qiymat in tan.get("rollar", {}).items():
        idlar = [qiymat] if isinstance(qiymat, str) else list(qiymat or [])
        if rol in YAKKA and len(idlar) > 1:
            xato.append(f"'{rol}' bitta manbadan olinadi (yaxlitlik), {len(idlar)} ta berildi")
        for tid in idlar:
            t, pr = texnika_ol(tid)
            if t.get("baho") == "yoqmadi" or tid in yoqmagan:
                xato.append(f"{tid} ({t['nom']}) egasiga yoqmagan — ishlatilmaydi")
            tq = taqiq & set(t.get("teglar", []))
            if tq:
                xato.append(f"{tid} shaxsiy profil taqig'iga tegadi: {', '.join(sorted(tq))}")
            if rol in ROL_TOIFA and t["toifa"] not in ROL_TOIFA[rol]:
                ogoh.append(f"{tid} toifasi '{t['toifa']}', '{rol}' roli uchun odatiy emas")
            if t["ishonch"] == "taxmin":
                ogoh.append(f"{tid} faqat taxmin — o'lchab yoki kadrda ko'rib tasdiqlang")
            tex.setdefault(rol, []).append({"t": t, "pr": pr})
    hamma = [x for v in tex.values() for x in v]
    refs = sorted({x["pr"]["id"] for x in hamma})
    if rejim in ("A", "B") and len(refs) > 1:
        xato.append(f"Rejim {rejim} bitta refrensga asoslanadi, {len(refs)} ta refrens tanlangan: {refs}")
    if rejim == "C" and len(refs) < 2:
        ogoh.append("Rejim C (birlashtirish), lekin bitta refrens — A yoki B to'g'riroq")
    # Ziddiyatlar: bir texnikaning zid tegi boshqasining tegi/toifasida bo'lsa
    for i, x in enumerate(hamma):
        for y in hamma[i + 1:]:
            ty = set(y["t"].get("teglar", [])) | {y["t"]["toifa"]}
            tx = set(x["t"].get("teglar", [])) | {x["t"]["toifa"]}
            z = (set(x["t"].get("zid", [])) & ty) | (set(y["t"].get("zid", [])) & tx)
            if z:
                xato.append(f"{x['t']['id']} va {y['t']['id']} zid: {', '.join(sorted(z))}")
    # Rang va shrift — bitta manbadan; qolgan refrenslar rangi ishlatilmaydi
    rang_manba = tex.get("rang", [None])[0]
    palitra = None
    if rang_manba:
        p = rang_manba["t"].get("parametrlar", {})
        palitra = p.get("ranglar") or [c["hex"] for c in rang_manba["pr"]["avtomatik"]["rang"]["palitra"][:5]]
    elif prof.get("ranglar", {}).get("palitralar"):
        palitra = prof["ranglar"]["palitralar"][0]
    tip = tex.get("tipografiya", [None])[0]
    # Tezlik: texnikadagi davomiylik profil oralig'iga keltiriladi (profil ustun)
    oraliq = prof.get("tezlik", {})
    harakatlar = []
    for rol, ro in tex.items():
        if rol in YAKKA:
            continue
        for x in ro:
            p = x["t"].get("parametrlar", {})
            d = p.get("davomiylik_s")
            chegara = oraliq.get("otish_s" if rol == "otish" else "kirish_s")
            moslangan = d
            if d is not None and chegara and oraliq.get("holat") == "tasdiqlangan":
                moslangan = min(max(d, chegara[0]), chegara[1])
            harakatlar.append({"rol": rol, "id": x["t"]["id"], "nom": x["t"]["nom"], "toifa": x["t"]["toifa"],
                               "manba_ref": x["pr"]["id"], "manba_nom": x["pr"]["nom"], "ishonch": x["t"]["ishonch"],
                               "davomiylik_s": d, "moslangan_s": moslangan, "parametrlar": p,
                               "qachon": x["t"]["qachon"], "takrorlash": x["t"].get("takrorlash"),
                               "teglar": x["t"].get("teglar", [])})
    sadoqat = {"A": "harakat va vizual sadoqat maksimal; mavzu (odam, matn, obyekt) almashtiriladi",
               "B": "harakat sadoqati saqlanadi, vizual til yangi mavzuga moslanadi",
               "C": "har texnika o'z manbasining harakat parametrlari bilan, umumiy rang/shrift bitta manbadan",
               "D": "refrenslardan faqat tamoyil olinadi; parametrlar yangi, aniq takrorlash da'vo qilinmaydi"}[rejim]
    natija = {"nom": tan.get("nom"), "rejim": rejim, "sadoqat": sadoqat, "sabab": tan.get("sabab"),
              "refrenslar": refs, "palitra": palitra,
              "palitra_manbasi": rang_manba["t"]["id"] if rang_manba else ("shaxsiy_profil" if palitra else None),
              "tipografiya": ({"id": tip["t"]["id"], "nom": tip["t"]["nom"], "parametrlar": tip["t"].get("parametrlar", {}),
                               "manba_ref": tip["pr"]["id"]} if tip else None),
              "harakatlar": harakatlar, "profil_qoidalari": sorted(taqiq),
              "xatolar": xato, "ogohlantirishlar": ogoh, "holat": "xato" if xato else "tayyor"}
    chiqar(natija, a.chiqish)
    if a.chiqish:
        chiqar({k: natija[k] for k in ("holat", "rejim", "refrenslar", "palitra", "xatolar", "ogohlantirishlar")}
               | {"chiqish": a.chiqish})
    if xato:
        sys.exit(3)


# --- Storyboard -----------------------------------------------------------------------------------
TOIFA_ROL = {"kinetik_tipografiya": ["kinetik_tipografiya", "harakat"], "tipografiya": ["kinetik_tipografiya", "harakat"],
             "infografika": ["infografika", "harakat"], "2d_motion": ["2d_motion", "harakat"],
             "3d_grafika": ["3d_grafika"], "kamera": ["kamera"], "otish": ["otish"]}


def _texnika_tanla(toifa, dizayn, oldingi):
    rollar = TOIFA_ROL.get(toifa, [toifa])
    nomzod = [h for r in rollar for h in dizayn["harakatlar"] if h["rol"] == r or h["toifa"] == toifa]
    if not nomzod:
        return None
    for h in nomzod:  # ketma-ket takrorlanmasin
        if h["id"] != oldingi:
            return h
    return nomzod[0]


def storyboard(a):
    srt = _oqi(a.srt)
    diz = _oqi(a.dizayn)
    if diz.get("holat") != "tayyor":
        raise Xato("Dizayn tilida xato bor — avval reja.py birlashtir xatolarini tuzating")
    odam = None
    if a.odam:
        odam = _oqi(a.odam)
    tasma = None
    if odam:
        W, H = odam["o'lcham"]
        k = 1080 / W
        t = odam["butun_video_matn_tasmasi"]
        tasma = {"x": round(t["x"] * k), "y": round(t["y"] * k), "w": round(t["w"] * k), "h": round(t["h"] * k),
                 "izoh": "1080x1920 kompozitsiyaga o'tkazilgan; ko'krakdan pastda"}
    otishlar = [h for h in diz["harakatlar"] if h["rol"] == "otish"]
    sahnalar, ogoh, oldingi, ketma = [], [], None, 0
    for s in srt["segmentlar"]:
        q = s.get("vizual_qaror")
        if isinstance(q, str):
            q = {"toifa": q}
        if q and q.get("toifa") in ("faqat_subtitr", None) and not q.get("texnika"):
            h, sabab = None, q.get("sabab", "Claude qarori: faqat subtitr")
        elif q:
            h = (next((x for x in diz["harakatlar"] if x["id"] == q.get("texnika")), None)
                 or _texnika_tanla(q.get("toifa"), diz, oldingi))
            sabab = q.get("sabab") or "Claude qarori"
            if q.get("texnika") and (not h or h["id"] != q["texnika"]):
                ogoh.append(f"{s['boshi']} s: {q['texnika']} dizayn tilida yo'q — {h['id'] if h else 'subtitr'} olindi")
        elif s.get("grafika_nomzodi") and s["nomzodlar"]:
            n = max(s["nomzodlar"], key=lambda x: x["kuch"])
            h, sabab = _texnika_tanla(n["toifa"], diz, oldingi), "srt.py nomzodi: " + n["sabab"]
        else:
            h, sabab = None, "grafika byudjetidan tashqari yoki nomzod yo'q — faqat subtitr"
        kirish = None
        if h:
            d = h["moslangan_s"] or 0.4
            kirish = round(min(d, 0.45 * s["dav"]), 3)
            if kirish < d - 1e-6:
                ogoh.append(f"{s['boshi']} s: {h['id']} kirishi {d} s → {kirish} s ga qisqardi (segment {s['dav']} s)")
        ketma = ketma + 1 if h else 0
        if ketma >= 3:
            ogoh.append(f"{s['boshi']} s: ketma-ket {ketma} grafikali segment — dam beradigan oddiy sahna qo'shing")
        if h and oldingi == h["id"]:
            ogoh.append(f"{s['boshi']} s: {h['id']} ketma-ket takrorlandi")
        if not s["oqishga_yetarli"]:
            ogoh.append(f"{s['boshi']} s: {s['soz_s']} so'z/s — matn o'qishga qiyin, kalit so'zni ajrating")
        otish = None
        if otishlar and s["pauza_oldin"] > 0.6:
            otish = otishlar[len(sahnalar) % len(otishlar)]["id"]
        sahnalar.append({"boshi": s["boshi"], "oxiri": s["oxiri"], "matn": s["matn"], "fikr": s["fikr"],
                         "texnika": h["id"] if h else None, "texnika_nom": h["nom"] if h else "faqat subtitr",
                         "manba": f"{h['manba_nom']} ({h['manba_ref']})" if h else None,
                         "ishonch": h["ishonch"] if h else None, "kirish_s": kirish, "sabab": sabab,
                         "kalit_sozlar": s["kalit_sozlar"], "otish_oldin": otish, "joy": tasma,
                         "ma_no": s.get("ma_no"), "kayfiyat": s.get("kayfiyat")})
        oldingi = h["id"] if h else None
    if not tasma:
        ogoh.append("odam.py video natijasi berilmadi — matn joyi tekshirilmagan (QOIDALAR: yuz va ko'krakdan yuqori taqiq)")
    grafikali = sum(1 for x in sahnalar if x["texnika"])
    natija = {"nom": diz.get("nom"), "rejim": diz["rejim"], "palitra": diz["palitra"],
              "tipografiya": diz.get("tipografiya"), "matn_tasmasi": tasma, "sahnalar": sahnalar,
              "grafika_ulush": round(grafikali / max(1, len(sahnalar)), 2), "ogohlantirishlar": ogoh}
    papka = a.chiqish
    if papka:
        os.makedirs(papka, exist_ok=True)
        chiqar(natija, os.path.join(papka, "storyboard.json"))
        with open(os.path.join(papka, "storyboard.md"), "w", encoding="utf-8") as f:
            f.write(_md(natija))
        chiqar({"sahnalar": len(sahnalar), "grafikali": grafikali, "ogohlantirishlar": ogoh,
                "fayllar": [os.path.join(papka, "storyboard.md"), os.path.join(papka, "storyboard.json")]})
    else:
        chiqar(natija)


def _md(n):
    L = [f"# Storyboard: {n['nom']} (rejim {n['rejim']})", "",
         f"Palitra: {', '.join(f'`{c}`' for c in (n['palitra'] or [])) or '—'}. "
         f"Tipografiya: {n['tipografiya']['nom'] + ' (' + n['tipografiya']['id'] + ')' if n['tipografiya'] else '—'}.",
         f"Matn tasmasi (1080x1920): {json.dumps(n['matn_tasmasi'], ensure_ascii=False) if n['matn_tasmasi'] else 'tekshirilmagan'}.",
         f"Grafikali segmentlar: {round(100 * n['grafika_ulush'])}%.", "",
         "| Vaqt | Matn | Ma'no / kayfiyat | Sahna va harakat | Kirish | O'tish | Uslub manbai | Sabab |",
         "|---|---|---|---|---|---|---|---|"]
    for s in n["sahnalar"]:
        L.append(f"| {s['boshi']:.2f}–{s['oxiri']:.2f} | {s['matn']} | {s['ma_no'] or '—'} / {s['kayfiyat'] or '—'} | "
                 f"{s['texnika_nom']}{' `' + s['texnika'] + '`' if s['texnika'] else ''} | {s['kirish_s'] or '—'} | "
                 f"{s['otish_oldin'] or '—'} | {s['manba'] or '—'} | {s['sabab']} |")
    if n["ogohlantirishlar"]:
        L += ["", "## Ogohlantirishlar", ""] + [f"- {o}" for o in n["ogohlantirishlar"]]
    return "\n".join(L) + "\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="buyruq", required=True)
    b = s.add_parser("birlashtir")
    b.add_argument("--tanlov", required=True)
    b.add_argument("--chiqish")
    b.set_defaults(fn=birlashtir)
    t = s.add_parser("storyboard")
    t.add_argument("--srt", required=True)
    t.add_argument("--dizayn", required=True)
    t.add_argument("--odam")
    t.add_argument("--chiqish")
    t.set_defaults(fn=storyboard)
    a = p.parse_args()
    asosiy(lambda: a.fn(a))


if __name__ == "__main__":
    main()
