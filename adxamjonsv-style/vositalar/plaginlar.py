"""After Effects plaginlarini topish va vazifaga qarab tanlash.

  python plaginlar.py skaner [--chiqish ~/VideoMontaj/plaginlar.json]   # papkalardagi plaginlar katalogi
  python plaginlar.py ae FAYL.json                                       # AE app.effects ro'yxatini katalogga qo'shish
  python plaginlar.py tanla VAZIFA [--katalog ...]                       # masalan: glow, 3d_obyekt, zarracha, kuzatish
  python plaginlar.py vazifalar

Papkadagi fayl plagin o'rnatilganini ko'rsatadi, lekin litsenziya va ishlashini isbotlamaydi: yakuniy tekshiruv AE ichida
`app.effects` (displayName, matchName) — montaj-srt 2-bo'lim. `ae` buyrug'i shu ro'yxatni (MCP orqali olingan JSON)
katalogga qo'shib, faylni aniq matchName bilan bog'laydi. Pullik plagin yo'q bo'lsa — o'rnatilgan muqobil tavsiya qilinadi.
"""
import argparse
import datetime
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from umumiy import Xato, asosiy, chiqar  # noqa: E402

KATALOG = os.path.join(os.path.expanduser("~"), "VideoMontaj", "plaginlar.json")
PAPKALAR = ["C:/Program Files/Adobe/Adobe After Effects */Support Files/Plug-ins",
            "C:/Program Files/Adobe/Common/Plug-ins/7.0/MediaCore",
            "/Applications/Adobe After Effects */Plug-ins",
            "/Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore"]

# fayl/papka nomidagi kalit (kichik harf) -> ma'lumot. pullik: True = uchinchi tomon pullik, False = AE bilan keladi yoki bepul
MALUM = {
    "deepglow": {"nom": "Deep Glow", "ishlab": "Plugin Everything", "pullik": True, "vazifalar": ["glow", "nur"]},
    "ae glass": {"nom": "AE Glass", "ishlab": "uchinchi tomon", "pullik": True, "vazifalar": ["shisha"]},
    "element": {"nom": "Element 3D", "ishlab": "Video Copilot", "pullik": True, "vazifalar": ["3d_obyekt", "3d_matn"]},
    "saber": {"nom": "Saber", "ishlab": "Video Copilot", "pullik": False, "vazifalar": ["nur", "glow", "energiya_chizigi"]},
    "opticalflares": {"nom": "Optical Flares", "ishlab": "Video Copilot", "pullik": True, "vazifalar": ["lens_flare", "nur"]},
    "particular": {"nom": "Trapcode Particular", "ishlab": "Maxon (Red Giant)", "pullik": True, "vazifalar": ["zarracha"]},
    "trapcode form": {"nom": "Trapcode Form", "ishlab": "Maxon (Red Giant)", "pullik": True, "vazifalar": ["zarracha"]},
    "shine": {"nom": "Trapcode Shine", "ishlab": "Maxon (Red Giant)", "pullik": True, "vazifalar": ["nur", "yorug'lik_nurlari"]},
    "universe": {"nom": "Red Giant Universe", "ishlab": "Maxon", "pullik": True, "vazifalar": ["glitch", "otish", "glow"]},
    "sapphire": {"nom": "Sapphire", "ishlab": "Boris FX", "pullik": True, "vazifalar": ["glow", "lens_flare", "otish", "glitch"]},
    "bcc": {"nom": "Boris Continuum", "ishlab": "Boris FX", "pullik": True, "vazifalar": ["glow", "otish", "glitch", "kuzatish"]},
    "twitch": {"nom": "Twitch", "ishlab": "Video Copilot", "pullik": True, "vazifalar": ["glitch"]},
    "rsmb": {"nom": "ReelSmart Motion Blur", "ishlab": "RE:Vision", "pullik": True, "vazifalar": ["motion_blur"]},
    "twixtor": {"nom": "Twixtor", "ishlab": "RE:Vision", "pullik": True, "vazifalar": ["sekin_harakat"]},
    "plexus": {"nom": "Plexus", "ishlab": "Rowbyte", "pullik": True, "vazifalar": ["zarracha", "chiziq_tarmoq"]},
    "stardust": {"nom": "Stardust", "ishlab": "Superluminal", "pullik": True, "vazifalar": ["zarracha", "3d_obyekt"]},
    "misterhorse": {"nom": "Animation Composer", "ishlab": "Mister Horse", "pullik": False, "vazifalar": ["preset_animatsiya", "otish"]},
    "mocha": {"nom": "Mocha AE", "ishlab": "Boris FX (AE bilan)", "pullik": False, "vazifalar": ["kuzatish", "maska_kuzatish"]},
    "cycorefx": {"nom": "CycoreFX HD", "ishlab": "Cycore (AE bilan)", "pullik": False, "vazifalar": ["buzilish", "yorug'lik_nurlari"]},
    "keylight": {"nom": "Keylight", "ishlab": "Foundry (AE bilan)", "pullik": False, "vazifalar": ["keying"]},
    "cineware": {"nom": "Cineware", "ishlab": "Maxon (AE bilan)", "pullik": False, "vazifalar": ["3d_sahna"]},
    "3d camera tracker": {"nom": "3D Camera Tracker", "ishlab": "Adobe", "pullik": False, "vazifalar": ["kuzatish", "3d_kuzatish"]},
}
# O'rnatilgan (AE bilan keladigan) muqobillar — matchName montaj-srt va TEXNIK.md bilan bir xil
MUQOBIL = {
    "glow": [("ADBE Glo2", "Glow: bir necha nusxa, har xil radius — Deep Glow'ga yaqinlashadi")],
    "nur": [("ADBE Glo2", "Glow + Trim Paths chiziq"), ("CC Light Rays", "CycoreFX nur")],
    "shisha": [("ADBE Gaussian Blur 2", "orqa fonni xiralashtirish + yarim shaffof shape va ingichka stroke"),
               ("CC Glass", "CycoreFX shisha buzilishi")],
    "3d_obyekt": [("Blender", "Blender'da render, shaffof PNG ketma-ketlik (montaj-srt 5-bo'lim)"),
                  ("ADBE Extrude", "AE 3D qatlam, Cinema 4D renderer bilan extrude")],
    "3d_matn": [("ADBE Extrude", "Cinema 4D renderer bilan matn qalinligi"), ("Blender", "Blender matn obyekti")],
    "zarracha": [("CC Particle World", "CycoreFX zarracha"), ("ADBE Fractal Noise", "chang/tuman fon")],
    "lens_flare": [("ADBE Lens Flare", "o'rnatilgan Lens Flare")],
    "motion_blur": [("ADBE Pixel Motion Blur", "Pixel Motion Blur"), ("CC Force Motion Blur", "CycoreFX")],
    "glitch": [("ADBE Displacement Map", "Displacement + Fractal Noise"), ("CC Block Load", "CycoreFX")],
    "otish": [("ADBE Gaussian Blur 2", "blur almashish"), ("ADBE Linear Wipe", "maska/wipe")],
    "kuzatish": [("3D Camera Tracker", "AE kamera kuzatuvchisi"), ("harakat.py", "OpenCV kuzatuv, kalitlarga o'tkazish")],
    "keying": [("Keylight 906", "Keylight"), ("robust-video-matting", "yashil fonsiz odam ajratish (skill)")],
    "odam_ortida_matn": [("robust-video-matting", "alfa matte, AE Track Matte"), ("ADBE Roto Brush 3", "Roto Brush")],
    "sekin_harakat": [("ADBE Timewarp", "Timewarp")],
    "preset_animatsiya": [("Animation Presets", "AE o'z presetlari")],
}


def _kalit(nom):
    n = nom.lower().replace("_", " ").replace("-", " ")
    for k in sorted(MALUM, key=len, reverse=True):
        if k in n or k.replace(" ", "") in n.replace(" ", ""):
            return k
    return None


def skaner(a):
    topildi, korilgan = {}, set()
    for naqsh in PAPKALAR:
        for papka in glob.glob(naqsh):
            for ildiz, _, files in os.walk(papka):
                for f in files:  # papka nomi ham hisobga olinadi (masalan MisterHorse/...)
                    if not f.lower().endswith((".aex", ".prm", ".plugin", ".dll")):
                        continue
                    yol = os.path.join(ildiz, f)
                    k = _kalit(os.path.relpath(yol, papka))
                    if not k:
                        continue
                    if k not in topildi:
                        topildi[k] = dict(MALUM[k], kalit=k, fayllar=[])
                    if yol not in korilgan:
                        korilgan.add(yol)
                        if len(topildi[k]["fayllar"]) < 5:
                            topildi[k]["fayllar"].append(yol.replace("\\", "/"))
                        topildi[k]["fayl_soni"] = topildi[k].get("fayl_soni", 0) + 1
    eski = {}
    if os.path.isfile(a.chiqish):
        with open(a.chiqish, encoding="utf-8") as f:
            eski = json.load(f)
    kat = {"yangilandi": datetime.datetime.now().isoformat(timespec="seconds"),
           "izoh": "Papkadagi fayl litsenziyani isbotlamaydi; matchName uchun `plaginlar.py ae` bilan AE ro'yxatini qo'sh",
           "plaginlar": sorted(topildi.values(), key=lambda x: (not x["pullik"], x["nom"])),
           "ae_effektlar": eski.get("ae_effektlar", [])}
    os.makedirs(os.path.dirname(a.chiqish), exist_ok=True)
    chiqar(kat, a.chiqish)
    chiqar({"katalog": a.chiqish, "pullik": [p["nom"] for p in kat["plaginlar"] if p["pullik"]],
            "bepul_yoki_ae_bilan": [p["nom"] for p in kat["plaginlar"] if not p["pullik"]],
            "ae_effektlar": len(kat["ae_effektlar"])})


def ae(a):
    """AE'dan olingan [{displayName, matchName, category}] ro'yxatini katalogga yozadi."""
    with open(a.fayl, encoding="utf-8") as f:
        ro = json.load(f)
    if isinstance(ro, dict):
        ro = ro.get("effects") or ro.get("effektlar") or []
    if not ro or "matchName" not in ro[0]:
        raise Xato("Kutilgan format: [{\"displayName\": ..., \"matchName\": ..., \"category\": ...}]")
    kat = _katalog(a.katalog)
    kat["ae_effektlar"] = ro
    kat["ae_yangilandi"] = datetime.datetime.now().isoformat(timespec="seconds")
    for p in kat["plaginlar"]:
        p["matchName"] = sorted({e["matchName"] for e in ro if _kalit(e.get("displayName", "") + " " + e["matchName"]) == p["kalit"]})
    chiqar(kat, a.katalog)
    chiqar({"effektlar": len(ro), "bog'landi": {p["nom"]: p["matchName"] for p in kat["plaginlar"] if p.get("matchName")}})


def _katalog(yol):
    if not os.path.isfile(yol):
        raise Xato(f"Katalog yo'q: {yol} — avval `plaginlar.py skaner`")
    with open(yol, encoding="utf-8") as f:
        return json.load(f)


def tanla(a):
    kat = _katalog(a.katalog)
    v = a.vazifa
    bor = [p for p in kat["plaginlar"] if v in p["vazifalar"]]
    bor.sort(key=lambda p: (not p["pullik"], bool(p.get("matchName")) is False))
    royxat = [{"nom": p["nom"], "tur": "pullik" if p["pullik"] else "AE bilan / bepul",
               "matchName": p.get("matchName") or "AE ichida app.effects bilan aniqla",
               "tasdiq": "AE ro'yxatida bor" if p.get("matchName") else "faqat papkada topildi"} for p in bor]
    muq = [{"nom": n, "izoh": i} for n, i in MUQOBIL.get(v, [])]
    if not royxat and not muq:
        raise Xato(f"Noma'lum vazifa '{v}'. `plaginlar.py vazifalar`")
    chiqar({"vazifa": v, "tavsiya": royxat[0] if royxat else (muq[0] if muq else None), "o'rnatilgan_plaginlar": royxat,
            "muqobillar": muq,
            "qoida": "Faqat o'rnatilgan va AE ro'yxatida tasdiqlangan plagin ishlatiladi; yo'q bo'lsa muqobil va egasiga aytiladi"})


def vazifalar(a):
    v = sorted({x for p in MALUM.values() for x in p["vazifalar"]} | set(MUQOBIL))
    chiqar({"vazifalar": v})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = p.add_subparsers(dest="buyruq", required=True)
    k = s.add_parser("skaner")
    k.add_argument("--chiqish", default=KATALOG)
    k.set_defaults(fn=skaner)
    e = s.add_parser("ae")
    e.add_argument("fayl")
    e.add_argument("--katalog", default=KATALOG)
    e.set_defaults(fn=ae)
    t = s.add_parser("tanla")
    t.add_argument("vazifa")
    t.add_argument("--katalog", default=KATALOG)
    t.set_defaults(fn=tanla)
    s.add_parser("vazifalar").set_defaults(fn=vazifalar)
    a = p.parse_args()
    asosiy(lambda: a.fn(a))


if __name__ == "__main__":
    main()
