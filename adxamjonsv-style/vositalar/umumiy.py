"""Umumiy yordamchilar: ffmpeg/ffprobe chaqirish, video ma'lumoti, JSON chiqarish.

Faqat Python standart kutubxonasi va PATH dagi ffmpeg/ffprobe kerak.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile


class Xato(Exception):
    """Foydalanuvchiga tushunarli xabar bilan to'xtash."""


def tekshir_ffmpeg():
    for d in ("ffmpeg", "ffprobe"):
        if not shutil.which(d):
            raise Xato(f"{d} topilmadi: FFmpeg o'rnatilganini va PATH da ekanini tekshiring")


def ishga(cmd, kirish=None):
    """Buyruqni ishga tushiradi, natija (stdout, stderr). Xato bo'lsa oxirgi qatorlar bilan Xato."""
    r = subprocess.run(cmd, input=kirish, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        dum = "\n".join((r.stderr or "").strip().splitlines()[-8:])
        raise Xato(f"Buyruq xato bilan tugadi ({r.returncode}): {' '.join(cmd[:3])} ...\n{dum}")
    return r.stdout, r.stderr


def fayl_bor(p):
    if not os.path.isfile(p):
        raise Xato(f"Fayl topilmadi: {p}")
    return os.path.abspath(p)


def video_malumot(p):
    """Davomiylik, fps, o'lcham, kadrlar soni, ovoz bormi."""
    fayl_bor(p)
    out, _ = ishga(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", p])
    j = json.loads(out)
    v = next((s for s in j.get("streams", []) if s.get("codec_type") == "video"), None)
    a = next((s for s in j.get("streams", []) if s.get("codec_type") == "audio"), None)
    dur = float(j.get("format", {}).get("duration") or 0)
    m = {"fayl": p, "davomiylik": round(dur, 3), "ovoz": a is not None}
    if v:
        n, d = (v.get("avg_frame_rate") or v.get("r_frame_rate") or "0/1").split("/")
        fps = float(n) / float(d) if float(d) else 0.0
        m.update({"kenglik": int(v["width"]), "balandlik": int(v["height"]), "fps": round(fps, 3),
                  "kadrlar": int(v.get("nb_frames") or round(dur * fps))})
    if a:
        m["ovoz_chastota"] = int(a.get("sample_rate") or 0)
    return m


def vaqtinchalik_papka(nom):
    """Asl loyihaga tegmaydigan vaqtinchalik papka: %TEMP%/adxamjonsv/<nom>."""
    p = os.path.join(tempfile.gettempdir(), "adxamjonsv", nom)
    os.makedirs(p, exist_ok=True)
    return p


def chiqar(obj, yol=None):
    """JSON ni faylga yoki stdout ga yozadi."""
    matn = json.dumps(obj, ensure_ascii=False, indent=2)
    if yol:
        os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(matn)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(matn)


def shrift_yoli():
    """drawtext uchun shrift (Windows yo'lida ':' qochiriladi)."""
    for p in (r"C:\Windows\Fonts\arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
              "/System/Library/Fonts/Helvetica.ttc"):
        if os.path.isfile(p):
            return p.replace("\\", "/").replace(":", "\\:")
    return None


def asosiy(fn):
    """CLI ni Xato larda chiroyli to'xtatadigan o'ram."""
    try:
        tekshir_ffmpeg()
        fn()
    except Xato as e:
        sys.stderr.write(f"XATO: {e}\n")
        sys.exit(2)
