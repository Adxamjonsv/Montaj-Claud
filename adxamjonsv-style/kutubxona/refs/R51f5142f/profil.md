# R51f5142f — Vandmark — daftar, perspektiva kartochka

Tahlil: 2026-12-19. Fayl: `C:\Users\qurbo\Downloads\Vandmark712_pindown.io_1797454291.mp4` (sha1 `51f5142f2656`).
Video: 720x1280, 60.0 fps, 33.045 s.

## Avtomatik o'lchovlar

- Kesimlar: 0 keskin, 2 silliq o'tish nomzodi; sahna davomiyligi median 11.73 s (min 4.16, max 17.16)
- Harakat energiyasi o'rtacha 1.24, tinch kadrlar 46%
- Rang: fon yorug', yorug'lik 0.928, kontrast 0.291, to'yinganlik 0.054
- Palitra: `#FBFBFB` 48%, `#FAF5EB` 17%, `#E4E8F0` 16%, `#C1CADA` 9%, `#9296AF` 5%, `#F7E7D0` 4%
- Ovoz: -17.0 LUFS, 101 zarba, oraliq median 0.27 s (to'lqin o'lchovi)
- Sinxron (harakat_chuqqisi): 56.2% zarbaga ±70 ms ichida, median 3 ms
- Odam: {"manba": "mediapipe", "odam_bor_ulush": 0.0, "bosh_harakat_hududi": null, "matn_tasmasi": {"x": 40, "y": 147, "w": 640, "h": 880}, "spiker_video": false}

Kadrlar: `umumiy.jpg`, `sahnalar.jpg`

## Texnikalar

### R51f5142f-T1 — Perspektiva panel  (kompozitsiya, korilgan)
- Nima uchun ishlaydi: Orqaga yotgan panel chuqurlik beradi va ro'yxatni o'qishga tayyorlaydi
- Qanday: Panel X bo'yicha −25…−35° yotadi, qatorlar navbati bilan chap-o'ngdan siljib kiradi (0.06 s oraliq)
- Qachon ishlatiladi: Ro'yxat, sanash, bir nechta shart
- Parametrlar: `{"burilish_x_deg": [-35, -25], "stagger_s": 0.06, "davomiylik_s": 0.4}`
- AE'da: 3D qatlamlar, X Rotation, har qatorga 0.06 s siljigan kalitlar; 3D tartib uchun precompose (TEXNIK.md)
- Mos: qog'oz, daftar; zid: —

### R51f5142f-T2 — Punktir yo'l  (2d_motion, korilgan)
- Nima uchun ishlaydi: Yo'l chizig'i sahnalarni bitta xaritaga bog'laydi
- Qanday: Punktir chiziq sahnadan sahnaga chizilib boradi, keyingi element yo'l oxirida paydo bo'ladi
- Qachon ishlatiladi: Jarayon, qadamlar, joydan joyga o'tish
- Parametrlar: `{"davomiylik_s": 0.4}`
- AE'da: Shape stroke Dashes + Trim Paths, kamera null yo'l bo'ylab
- Mos: qog'oz; zid: —

### R51f5142f-T3 — Oq qog'oz palitrasi  (rang, korilgan)
- Nima uchun ishlaydi: Yorug' neytral fon matnni o'qishli qiladi, rangli urg'ular kam bo'lsa ham ko'rinadi
- Qanday: Oq / sut fon, kulrang-ko'k soyalar, siyohrang matn (palitra avtomatik o'lchovdan)
- Qachon ishlatiladi: Tushuntirish, qadamlar, ma'lumot
- Mos: qog'oz, daftar; zid: qorong'i_fon

### R51f5142f-T4 — Daftar marker va ruchka  (kinetik_tipografiya, korilgan)
- Nima uchun ishlaydi: Qo'lda belgilash tabiiy urg'u beradi va matnni 'tirik' qiladi
- Qanday: Marker so'z ostini bo'yaydi, ruchka belgilarni chizadi (trim ≈0.34 s)
- Qachon ishlatiladi: Kalit so'zni ajratish, ro'yxatni tasdiqlash
- Parametrlar: `{"davomiylik_s": 0.34}`
- AE'da: Shape stroke + Trim Paths 0→100, 0.34 s, ease 15/85
- Mos: qog'oz; zid: —

### R51f5142f-T5 — Dunyo kamerasi (doska)  (kamera, korilgan)
- Nima uchun ishlaydi: Hamma element bitta katta maydonda — kamera uchishi sahna almashishini mantiqiy qiladi
- Qanday: Bitta null (anchor, scale, rotation) kamera: uchish 0.3–0.5 s, keyin sekin 2–4% siljish va ±1.5° burilish
- Qachon ishlatiladi: Ko'p elementli tushuntirish, bir fikrdan ikkinchisiga o'tish
- Parametrlar: `{"davomiylik_s": 0.4, "sekin_siljish_foiz": [2, 4], "burilish_deg": 1.5}`
- AE'da: Null parent hamma qatlamga; null Position/Scale/Rotation kalitlari; kamera uchganda yangi matn kirmaydi
- Mos: qog'oz, daftar; zid: —

