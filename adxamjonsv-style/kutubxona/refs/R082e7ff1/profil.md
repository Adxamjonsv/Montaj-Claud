# R082e7ff1 — subhashinich749 — oq minimal, stiker

Tahlil: 2026-12-19. Fayl: `C:\Users\qurbo\Downloads\subhashinich749_pindown.io_1797454146.mp4` (sha1 `082e7ff1fbd1`).
Video: 720x1280, 60.0 fps, 26.368 s.

## Avtomatik o'lchovlar

- Kesimlar: 0 keskin, 1 silliq o'tish nomzodi; sahna davomiyligi median 26.22 s (min 0.15, max 26.22)
- Harakat energiyasi o'rtacha 0.81, tinch kadrlar 61%
- Rang: fon yorug', yorug'lik 0.967, kontrast 0.239, to'yinganlik 0.019
- Palitra: `#FDFDFD` 88%, `#FBF2F1` 4%, `#B88D8E` 4%, `#E3E3E3` 2%, `#DFBBB8` 2%, `#59C0DE` 1%
- Ovoz: -14.5 LUFS, 107 zarba, oraliq median 0.18 s (to'lqin o'lchovi)
- Sinxron (harakat_chuqqisi): 63.6% zarbaga ±70 ms ichida, median 7 ms
- Odam: {"manba": "mediapipe", "odam_bor_ulush": 0.0, "bosh_harakat_hududi": null, "matn_tasmasi": {"x": 40, "y": 147, "w": 640, "h": 880}, "spiker_video": false}

Kadrlar: `umumiy.jpg`, `sahnalar.jpg`

## Texnikalar

### R082e7ff1-T1 — Vertikal siljish + motion blur  (kamera, korilgan)
- Nima uchun ishlaydi: Tez vertikal kamera harakati sahnalarni bitta lentaga bog'laydi
- Qanday: Kamera pastga/tepaga tez siljiydi, harakat paytida motion blur
- Qachon ishlatiladi: Ro'yxat bo'ylab yurish, sahna almashishi
- Parametrlar: `{"davomiylik_s": 0.4}`
- Mos: yorug'_fon; zid: —

### R082e7ff1-T2 — Stiker yopishishi  (2d_motion, korilgan)
- Nima uchun ishlaydi: Ortiqcha masshtab va qaytish 'yopishdi' hissini beradi
- Qanday: Masshtab 150 → 97 → 100 %, 0.3 s, ozgina burilish va soya
- Qachon ishlatiladi: Element qo'shilishi, sanash, belgi
- Parametrlar: `{"davomiylik_s": 0.3, "masshtab": [150, 97, 100]}`
- AE'da: Scale 3 kalit, ease 15/85 va 40/60; Drop Shadow
- Mos: qog'oz, daftar; zid: —

### R082e7ff1-T3 — Tushib ketish  (2d_motion, korilgan)
- Nima uchun ishlaydi: Elementning burilib tushishi 'olib tashlash' yoki yo'qotish ma'nosini beradi
- Qanday: Stiker burilib pastga uchib ketadi (gravitatsiya: sekin boshlanib tezlashadi)
- Qachon ishlatiladi: Inkor, olib tashlash, 'kerak emas'
- Parametrlar: `{"davomiylik_s": 0.5}`
- AE'da: Position Y ease 75/15, Rotation ±20°
- Mos: qog'oz; zid: —

### R082e7ff1-T4 — Qalin + italic juftlik  (tipografiya, korilgan)
- Nima uchun ishlaydi: Ikki xil vazn ierarxiya beradi: kichik italic kirish, katta qalin asosiy so'z
- Qanday: Kichik italic qator (Georgia Italic) + ostida katta qalin so'z (Inter 700–800)
- Qachon ishlatiladi: Sarlavha, kalit fikr
- Parametrlar: `{"shriftlar": ["Inter-Bold", "Inter-ExtraBold", "Georgia-Italic"]}`
- Mos: qog'oz, nur; zid: —

