# Re51978bd — Motionsmate — nur chiziq, qorong'i iliq

Tahlil: 2026-12-19. Fayl: `C:\Users\qurbo\Downloads\Motionsmate_pindown.io_1797454214.mp4` (sha1 `e51978bdb625`).
Video: 720x1280, 30.0 fps, 34.368 s.

## Avtomatik o'lchovlar

- Kesimlar: 7 keskin, 8 silliq o'tish nomzodi; sahna davomiyligi median 2.4 s (min 0.3, max 12.0)
- Harakat energiyasi o'rtacha 2.21, tinch kadrlar 32%
- Rang: fon qorong'i, yorug'lik 0.312, kontrast 0.966, to'yinganlik 0.566
- Palitra: `#0B0502` 37%, `#FCF8ED` 24%, `#0B0905` 15%, `#AC6D25` 12%, `#150C05` 8%, `#3C2113` 5%
- Ovoz: -18.2 LUFS, 20 zarba, oraliq median 1.24 s (to'lqin o'lchovi)
- Sinxron (kesim): 0.0% zarbaga ±70 ms ichida, median None ms
- Sinxron (harakat_chuqqisi): 13.6% zarbaga ±70 ms ichida, median 10 ms
- Odam: {"manba": "mediapipe", "odam_bor_ulush": 0.17, "bosh_harakat_hududi": [-128, 266, 885, 974], "matn_tasmasi": {"x": 40, "y": 1829, "w": 640, "h": 0}, "spiker_video": false}

Kadrlar: `umumiy.jpg`, `sahnalar.jpg`

## Texnikalar

### Re51978bd-T1 — Iliq tun palitrasi  (rang, korilgan)
- Nima uchun ishlaydi: Qora fonda bitta iliq nur rangi ko'zni bitta nuqtaga yig'adi
- Qanday: Iliq qora fon, to'q sariq nur, oltin urg'u, sutrang matn
- Qachon ishlatiladi: Premium, sokin, texnologik mavzu; grafik sahnalar foni
- Parametrlar: `{"ranglar": ["#0B0705", "#FF7A14", "#FFC04A", "#FFF6EA"]}`
- Mos: nur, shisha; zid: qog'oz, yorug'_fon

### Re51978bd-T2 — Yo'lboshchi nuqta  (2d_motion, korilgan)
- Nima uchun ishlaydi: Bitta harakatlanuvchi nuqta ko'zni sahnadan sahnaga olib boradi, montaj yaxlit ko'rinadi
- Qanday: Oq nuqta orqasidan so'nuvchi chiziq bilan yuradi va har yangi elementni o'zi ochadi; bitta nuqta, bitta yo'l
- Qachon ishlatiladi: Ketma-ket fikrlarni bog'lash, sanash, kirish sahnasi
- Parametrlar: `{"davomiylik_s": 0.5}`
- AE'da: Shape nuqta + Trim Paths iz, Position yo'li egri, iz uchun Echo yoki trim end kechikishi
- Mos: qorong'i_fon; zid: —

### Re51978bd-T3 — Kapsula yoritish  (obyekt_animatsiya, korilgan)
- Nima uchun ishlaydi: Kontur chizilishi elementni 'yoqadi' — matn kirishidan oldin kutish hosil qiladi
- Qanday: Nuqta kapsula konturini ≈0.5 s da chizib chiqadi, kontur cho'g'lanadi, keyin matn chapdan ochiladi
- Qachon ishlatiladi: Kalit so'z, CTA, ro'yxat elementi
- Parametrlar: `{"davomiylik_s": 0.5}`
- AE'da: Rounded rect stroke + Trim Paths 0→100, Glow; matn Linear Wipe yoki maska
- Mos: nur, qorong'i_fon; zid: —

### Re51978bd-T4 — Erigan nur ochilishi  (otish, korilgan)
- Nima uchun ishlaydi: Yorug'lik to'lqini o'tish va matn ochilishini bitta harakatga birlashtiradi
- Qanday: Nur to'lqini ekrandan o'tadi, orqasidan keyingi matn yoki sahna paydo bo'ladi
- Qachon ishlatiladi: Sahna almashishi, fikrdan fikrga o'tish
- Parametrlar: `{"davomiylik_s": 0.4}`
- Mos: qorong'i_fon; zid: —

### Re51978bd-T5 — Shisha kapsula plashka  (kinetik_tipografiya, korilgan)
- Nima uchun ishlaydi: Yarim shaffof plashka matnni fondan ajratadi, lekin fonni yopmaydi
- Qanday: Yarim shaffof kapsula, ingichka yorug' hoshiya, orqasi xira (backdrop blur), belgi + qalin matn + kichik izoh
- Qachon ishlatiladi: Afzallik, xususiyat, qisqa xulosa
- Parametrlar: `{"davomiylik_s": 0.4}`
- Mos: nur, spiker; zid: —

### Re51978bd-T6 — Kapsula belgisi aylanib joyiga tushishi  (obyekt_animatsiya, olchangan)
- Nima uchun ishlaydi: Belgi kapsula ochilishi bilan bir vaqtda aylanib to'xtaydi — kapsula 'tirik' bo'ladi, ko'z belgidan matnga o'tadi
- Qanday: Kapsula paydo bo'lgan zahoti belgi tez boshlanib yumshoq to'xtaydi: chapga ~108 px (720 kenglikda) siljiydi va −111° aylanadi; matn belgidan o'ngda maska bilan ochiladi
- Qachon ishlatiladi: Xususiyat yoki xulosa plashkasi, CTA kapsulasi
- Vaqtlar: 7.43–8.3 s
- Parametrlar: `{"davomiylik_s": 0.87, "x_px_720": [280, 172], "burilish_deg": [0, -111.4], "x_influence": {"chiqish": 1, "kirish": 73}, "burilish_influence": {"chiqish": 1, "kirish": 76}, "joyiga_tushish_s": 8.3, "overshoot": false}`
- AE'da: Belgi qatlami: Position X 2 kalit (0.87 s), Rotation 0→−111°; chiqish influence 1 (boshida tezlik bor — birinchi kalitga speed bering), kirish 73–76; kapsula ochilishi bilan bir kadrda boshlansin
- Mos: nur, shisha, qorong'i_fon; zid: —

