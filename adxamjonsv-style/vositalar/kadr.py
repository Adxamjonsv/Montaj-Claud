"""Kadr olish: zich (har kadr) yoki umumiy varaq.

  python kadr.py zich VIDEO --boshi 2.8 --oxiri 3.4 [--qadam 1] [--kesim x,y,w,h] [--chiqish PAPKA]
  python kadr.py umumiy VIDEO [--soni 24] [--ustun 6] [--chiqish varaq.jpg]

zich: oraliqdagi kadrlar asl o'lchamda (yoki kesim) PNG bo'lib yoziladi, yonida vaqt yozilgan varaq.jpg
va kadrlar.json (har kadr: raqam, vaqt, fayl). Animatsiya hodisasini o'rganishda shu ishlatiladi,
umumiy varaq faqat videoni tanishish uchun.
"""
import argparse
import glob
import os

from umumiy import Xato, asosiy, chiqar, ishga, shrift_yoli, vaqtinchalik_papka, video_malumot


def _varaq(kirish_naqsh, fps_kirish, ustun, kenglik, chiqish, boshlanish_vaqti, kadr_qadam, fps):
    sonlar = len(glob.glob(kirish_naqsh.replace("%05d", "*")))
    if not sonlar:
        raise Xato("Varaq uchun kadr topilmadi")
    qator = (sonlar + ustun - 1) // ustun
    sh = shrift_yoli()
    # Har kadrga uning asl videodagi vaqti yoziladi
    matn = ""
    if sh:
        ifoda = f"%{{eif\\:{boshlanish_vaqti * 1000:.0f}+n*{kadr_qadam / fps * 1000:.4f}+0.5\\:d}} ms"
        matn = (f",drawtext=fontfile='{sh}':text='{ifoda}':x=8:y=8:fontsize=h/14:"
                f"fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=6")
    vf = f"scale={kenglik}:-2{matn},tile={ustun}x{qator}:padding=4:margin=4:color=gray"
    ishga(["ffmpeg", "-v", "error", "-y", "-framerate", str(fps_kirish), "-i", kirish_naqsh,
           "-vf", vf, "-frames:v", "1", "-q:v", "3", chiqish])


def zich(a):
    m = video_malumot(a.video)
    fps = m.get("fps") or 0
    if not fps:
        raise Xato("Videoda tasvir oqimi yo'q")
    boshi = max(0.0, a.boshi)
    oxiri = min(m["davomiylik"], a.oxiri)
    if oxiri <= boshi:
        raise Xato(f"Oraliq noto'g'ri: {boshi}–{oxiri} (video {m['davomiylik']} s)")
    soni = int((oxiri - boshi) * fps / a.qadam) + 1
    if soni > 400:
        raise Xato(f"{soni} kadr juda ko'p: oraliqni qisqartiring yoki --qadam ni oshiring")
    papka = a.chiqish or vaqtinchalik_papka(f"kadr/{os.path.splitext(os.path.basename(a.video))[0]}_{boshi:.2f}")
    os.makedirs(papka, exist_ok=True)
    for f in glob.glob(os.path.join(papka, "k_*.png")):
        os.remove(f)
    vf = [f"select='gte(t\\,{boshi})*lte(t\\,{oxiri})*not(mod(n\\,{a.qadam}))'"]
    if a.kesim:
        x, y, w, h = [int(v) for v in a.kesim.split(",")]
        vf.append(f"crop={w}:{h}:{x}:{y}")
    naqsh = os.path.join(papka, "k_%05d.png")
    ishga(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", ",".join(vf), "-fps_mode", "passthrough", naqsh])
    fayllar = sorted(glob.glob(os.path.join(papka, "k_*.png")))
    birinchi = int(round(boshi * fps))
    birinchi += (-birinchi) % a.qadam
    kadrlar = [{"kadr": birinchi + i * a.qadam, "vaqt": round((birinchi + i * a.qadam) / fps, 4), "fayl": f}
               for i, f in enumerate(fayllar)]
    varaq = os.path.join(papka, "varaq.jpg")
    ust = a.ustun or min(8, max(1, len(fayllar)))
    _varaq(naqsh, 25, ust, a.kenglik, varaq, birinchi / fps, a.qadam, fps)
    natija = {"video": m, "oraliq": [boshi, oxiri], "qadam_kadr": a.qadam, "soni": len(kadrlar),
              "papka": papka, "varaq": varaq, "kadrlar": kadrlar}
    chiqar(natija, os.path.join(papka, "kadrlar.json"))
    chiqar({k: natija[k] for k in ("papka", "varaq", "soni", "oraliq")})


def umumiy(a):
    m = video_malumot(a.video)
    if not m.get("fps"):
        raise Xato("Videoda tasvir oqimi yo'q")
    chiqish = a.chiqish or os.path.join(vaqtinchalik_papka("kadr"),
                                        os.path.splitext(os.path.basename(a.video))[0] + "_umumiy.jpg")
    qadam_s = m["davomiylik"] / a.soni
    papka = vaqtinchalik_papka("kadr/_umumiy_tmp")
    for f in glob.glob(os.path.join(papka, "u_*.png")):
        os.remove(f)
    naqsh = os.path.join(papka, "u_%05d.png")
    ishga(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", f"fps=1/{qadam_s:.5f}", "-frames:v", str(a.soni), naqsh])
    qadam_kadr = qadam_s * m["fps"]
    _varaq(naqsh, 25, a.ustun, a.kenglik, chiqish, 0.0, qadam_kadr, m["fps"])
    chiqar({"varaq": chiqish, "soni": a.soni, "qadam_s": round(qadam_s, 3), "video": m})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="buyruq", required=True)
    z = s.add_parser("zich")
    z.add_argument("video")
    z.add_argument("--boshi", type=float, required=True)
    z.add_argument("--oxiri", type=float, required=True)
    z.add_argument("--qadam", type=int, default=1, help="har nechanchi kadr (1 = har kadr)")
    z.add_argument("--kesim", help="x,y,w,h — faqat shu hudud (asl piksellarda)")
    z.add_argument("--ustun", type=int, default=0)
    z.add_argument("--kenglik", type=int, default=360, help="varaqdagi bitta katak kengligi")
    z.add_argument("--chiqish")
    z.set_defaults(fn=zich)
    u = s.add_parser("umumiy")
    u.add_argument("video")
    u.add_argument("--soni", type=int, default=24)
    u.add_argument("--ustun", type=int, default=6)
    u.add_argument("--kenglik", type=int, default=320)
    u.add_argument("--chiqish")
    u.set_defaults(fn=umumiy)
    a = p.parse_args()
    asosiy(lambda: a.fn(a))


if __name__ == "__main__":
    main()
