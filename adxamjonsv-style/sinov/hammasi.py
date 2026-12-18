"""Regressiya sinovlari: har vosita ma'lum natijali kirish bilan tekshiriladi.

  python sinov/hammasi.py            # tizim Python'i: stdlib vositalari; venv bo'lsa harakat/odam ham
  python sinov/hammasi.py --tez      # og'ir sinovlarsiz (aerender, butun video odam)

Sintetik ma'lumot vaqtinchalik papkada yaratiladi; asl fayllarga tegilmaydi.
Har sinov: nomi, natija (OK / XATO / O'TKAZILDI) va sabab. Chiqish kodi — xatolar soni.
"""
import json
import os
import subprocess
import sys
import tempfile

ILDIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = os.path.join(ILDIZ, "vositalar")
sys.path.insert(0, V)
PY = sys.executable
VENV = os.path.join(os.path.expanduser("~"), "VideoMontaj", "venv-tahlil", "Scripts", "python.exe")
TMP = os.path.join(tempfile.gettempdir(), "adxamjonsv", "sinov_hammasi")
os.makedirs(TMP, exist_ok=True)
BOSHPANA = "D:/Adxam/export/06.12.2026_7.mp4"
SFX = os.path.join(os.path.expanduser("~"), "VideoMontaj", "assets", "ovoz", "pop.mp3")
TEZ = "--tez" in sys.argv
natijalar = []


def ishla(py, *args):
    r = subprocess.run([py, *args], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=V)
    if r.returncode != 0:
        raise AssertionError((r.stdout + r.stderr).strip().splitlines()[-1] if (r.stdout + r.stderr).strip() else f"kod {r.returncode}")
    return json.loads(r.stdout) if r.stdout.strip().startswith(("{", "[")) else r.stdout


def sinov(nom, kerak=None):
    def dek(fn):
        if kerak and not kerak():
            natijalar.append((nom, "O'TKAZILDI", "shart bajarilmadi"))
            return fn
        try:
            fn()
            natijalar.append((nom, "OK", ""))
        except Exception as e:  # sinov natijasi sifatida yoziladi
            natijalar.append((nom, "XATO", f"{type(e).__name__}: {e}"))
        return fn
    return dek


def yaqin(a, b, tol, nom):
    assert abs(a - b) <= tol, f"{nom}: {a} != {b} ± {tol}"


# --- Sintetik ma'lumotlar ----------------------------------------------------------------------
from egri import _bezier_progress as bp  # noqa: E402


def sintetik_egri():
    rows = []
    for f in range(120):
        t = f / 50
        u = min(1, max(0, (t - 1.2) / 0.4))
        s = 0.8 if t < 1.2 else (0.8 + 0.28 * bp((t - 1.2) / 0.3, .2, .6) if t < 1.5 else (
            1.08 - 0.08 * bp((t - 1.5) / 0.3, .4, .7) if t < 1.8 else 1.0))
        rows.append({"t": t, "x": 1920 + (650 - 1920) * bp(u, .15, .85), "masshtab": s,
                     "shaffoflik": min(100, max(0, (t - 1.2) / 0.2 * 100))})
    p = os.path.join(TMP, "egri.json")
    json.dump({"element": "s", "namunalar": rows}, open(p, "w"))
    return p


def sintetik_qc():
    W, H, fr = 320, 180, []
    for f in range(100):
        x = 6 * f if f != 25 else 6 * 24
        if f == 40:
            x += 80
        b = bytearray([30 if f < 70 else 140]) * (W * H)
        xx = x % (W - 40)
        for y in range(70, 110):
            b[y * W + xx:y * W + xx + 40] = bytes([235]) * 40
        fr.append(bytes(b))
    p = os.path.join(TMP, "qc.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", "50",
                    "-i", "-", "-c:v", "libx264", "-crf", "12", "-pix_fmt", "yuv420p", p], input=b"".join(fr), check=True)
    return p


# --- Sinovlar -----------------------------------------------------------------------------------
@sinov("egri: ease 15/85, overshoot, linear")
def _():
    d = ishla(PY, "egri.py", sintetik_egri())
    h = {x["kanal"]: x for x in d["harakatlar"]}
    assert set(h) == {"x", "masshtab", "shaffoflik"}, list(h)
    yaqin(h["x"]["ae_influence"]["chiqish"], 15, 2, "x chiqish")
    yaqin(h["x"]["ae_influence"]["kirish"], 85, 2, "x kirish")
    assert h["masshtab"]["overshoot"], "masshtab overshoot topilmadi"
    assert h["shaffoflik"]["easing"] == "linear", h["shaffoflik"]["easing"]


@sinov("kadr: zich varaq va xato oraliq")
def _():
    v = sintetik_qc()
    d = ishla(PY, "kadr.py", "zich", v, "--boshi", "0.2", "--oxiri", "0.5", "--chiqish", os.path.join(TMP, "kadr"))
    assert os.path.isfile(os.path.join(TMP, "kadr", "varaq.jpg"))
    try:
        ishla(PY, "kadr.py", "zich", v, "--boshi", "1", "--oxiri", "0.5")
        raise AssertionError("noto'g'ri oraliq qabul qilindi")
    except AssertionError as e:
        assert "qabul" not in str(e), str(e)


@sinov("qoralama tekshir: qotish, sakrash, kesim")
def _():
    d = ishla(PY, "qoralama.py", "tekshir", sintetik_qc())
    tur = [(round(m["vaqt"], 2), m["tur"]) for m in d["muammolar"]]
    assert (0.5, "qotish") in tur, tur
    assert any(t == "sakrash" and 0.78 <= v <= 0.96 for v, t in tur), tur
    assert any(t == "kesim" and 1.38 <= v <= 1.42 for v, t in tur), tur


@sinov("ovoz: malumot va aralash", kerak=lambda: os.path.isfile(BOSHPANA) and os.path.isfile(SFX))
def _():
    d = ishla(PY, "ovoz.py", "malumot", BOSHPANA)
    yaqin(d["lufs"], -18.7, 0.3, "LUFS")
    r = os.path.join(TMP, "reja.json")
    json.dump([{"fayl": SFX, "hodisa": 1.1, "db": -12}], open(r, "w"))
    d = ishla(PY, "ovoz.py", "aralash", "--asosiy", BOSHPANA, "--sfx", r, "--davomiylik", "12.98",
              "--wav", os.path.join(TMP, "mix.wav"))
    yaqin(d["ae_qatlamlar"][0]["zarba_vaqti"], 1.1, 0.02, "zarba vaqti")


@sinov("harakat: kamera ajratish, ×1.25, 10°", kerak=lambda: os.path.isfile(VENV))
def _():
    gen = os.path.join(TMP, "gen_harakat.py")
    open(gen, "w", encoding="utf-8").write(r'''
import sys, numpy as np, cv2
sys.path.insert(0, sys.argv[2]); from egri import _bezier_progress as bp
rng=np.random.default_rng(1); W,H=720,1280
fon=cv2.cvtColor(cv2.GaussianBlur((rng.random((H,W*2))*255).astype(np.uint8),(0,0),3),cv2.COLOR_GRAY2BGR)
karta=cv2.resize((rng.random((40,40,3))*255).astype(np.uint8),(200,200),interpolation=cv2.INTER_NEAREST)
vw=cv2.VideoWriter(sys.argv[1],cv2.VideoWriter_fourcc(*'mp4v'),50,(W,H))
for f in range(100):
    t=f/50; p=bp(min(1,max(0,(t-1.2)/0.4)),.15,.85); kam=2*f; k=fon[:,kam:kam+W].copy()
    M=cv2.getRotationMatrix2D((100,100),-10*p,0.8+0.2*p); M[0,2]+=200+500*p-100-kam; M[1,2]+=540
    m=cv2.warpAffine(np.full((200,200),255,np.uint8),M,(W,H)); e=cv2.warpAffine(karta,M,(W,H)); k[m>0]=e[m>0]; vw.write(k)
vw.release()''')
    v = os.path.join(TMP, "harakat.mp4")
    subprocess.run([VENV, gen, v, V], check=True)
    d = ishla(VENV, "harakat.py", "kuzat", v, "--boshi", "0", "--oxiri", "2", "--quti", "120,560,160,160",
              "--kamera", "--chiqish", os.path.join(TMP, "harakat"))
    h = {x["kanal"]: x for x in d["harakatlar"]}
    yaqin(h["nisbiy_x"]["qiymat_oxiri"] - h["nisbiy_x"]["qiymat_boshi"], 500, 6, "nisbiy_x")
    yaqin(h["nisbiy_x"]["ae_influence"]["kirish"], 85, 6, "nisbiy_x kirish")
    yaqin(h["masshtab"]["qiymat_oxiri"] / h["masshtab"]["qiymat_boshi"], 1.25, 0.02, "masshtab")
    yaqin(h["burilish"]["qiymat_oxiri"], 10, 0.5, "burilish")
    yaqin(d["kamera_harakati"][0]["qiymat_oxiri"], -198, 3, "kamera")


@sinov("odam: bosh topiladi, joy tekshiruvi", kerak=lambda: os.path.isfile(VENV) and os.path.isfile(BOSHPANA))
def _():
    png = os.path.join(TMP, "kadr2.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2", "-i", BOSHPANA, "-frames:v", "1", png], check=True)
    q = os.path.join(TMP, "qutilar.json")
    json.dump({"w": 1080, "h": 1920, "qutilar": [
        {"nom": "yuzdagi", "x": 420, "y": 560, "w": 300, "h": 80, "shrift_px": 60, "rang": [1, 1, 1]},
        {"nom": "togri", "x": 200, "y": 1250, "w": 680, "h": 110, "shrift_px": 72, "rang": [1, 1, 1]}]}, open(q, "w"))
    d = ishla(VENV, "odam.py", "joy", png, "--qutilar", q, "--chiqish", os.path.join(TMP, "odam"))
    turlar = {(m["quti"], m["tur"]) for m in d["muammolar"]}
    assert ("yuzdagi", "yuzda") in turlar, turlar
    assert not any(m["quti"] == "togri" for m in d["muammolar"]), turlar


@sinov("qoralama render (aerender, v6 1 s)", kerak=lambda: not TEZ and os.path.isfile("D:/Adxam/Boshpana_7_v6/Boshpana_7_v6.aep"))
def _():
    import hashlib
    aep = "D:/Adxam/Boshpana_7_v6/Boshpana_7_v6.aep"
    oldin = hashlib.sha1(open(aep, "rb").read()).hexdigest()
    d = ishla(PY, "qoralama.py", "render", "--loyiha", aep, "--komp", "Boshpana_7_v6", "--boshi", "0", "--oxiri", "1",
              "--fps", "50", "--vaqt", "560")
    assert os.path.isfile(d["render"]["kichik"])
    assert hashlib.sha1(open(aep, "rb").read()).hexdigest() == oldin, "asl .aep o'zgardi!"


# Yangi modullar sinovlari shu yerdan keyin qo'shiladi (sinov/yangi.py import qilinadi, bo'lsa)
if os.path.isfile(os.path.join(os.path.dirname(__file__), "yangi.py")):
    sys.path.insert(0, os.path.dirname(__file__))
    import yangi  # noqa: F401,E402
    yangi.royxatga(sinov, ishla, yaqin, PY, VENV, TMP, natijalar)

sys.stdout.reconfigure(encoding="utf-8")
xato = 0
for nom, holat, sabab in natijalar:
    print(f"{holat:11} {nom}" + (f"  — {sabab}" if sabab else ""))
    xato += holat == "XATO"
print(f"\nJami: {len(natijalar)}, xato: {xato}")
sys.exit(xato)
