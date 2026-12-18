# Rce0c69b6 — anasshaikhonwork — spiker, shisha bildirishnoma

Tahlil: 2026-12-19. Fayl: `C:\Users\qurbo\Downloads\anasshaikhonwork_pindown.io_1797453817.mp4` (sha1 `ce0c69b61230`).
Video: 720x1280, 29.97 fps, 32.904 s.

## Avtomatik o'lchovlar

- Kesimlar: 6 keskin, 8 silliq o'tish nomzodi; sahna davomiyligi median 3.44 s (min 1.7, max 8.14)
- Harakat energiyasi o'rtacha 6.18, tinch kadrlar 5%
- Rang: fon o'rta, yorug'lik 0.444, kontrast 0.803, to'yinganlik 0.343
- Palitra: `#121D12` 20%, `#ABADA6` 18%, `#666241` 17%, `#8A7E6D` 17%, `#354435` 14%, `#E2DAC0` 14%
- Ovoz: -14.6 LUFS, 106 zarba, oraliq median 0.23 s (to'lqin o'lchovi)
- Sinxron (kesim): 50.0% zarbaga ±70 ms ichida, median 18 ms
- Sinxron (harakat_chuqqisi): 65.0% zarbaga ±70 ms ichida, median 18 ms
- Odam: {"manba": "mediapipe", "odam_bor_ulush": 0.97, "bosh_harakat_hududi": [184, -99, 442, 746], "matn_tasmasi": {"x": 40, "y": 834, "w": 640, "h": 193}, "spiker_video": true}

Kadrlar: `umumiy.jpg`, `sahnalar.jpg`

## Texnikalar

### Rce0c69b6-T1 — Spiker ustida so'zma-so'z matn  (kinetik_tipografiya, korilgan)
- Nima uchun ishlaydi: So'zlar ovoz bilan birga chiqsa, ovozsiz ko'rganda ham gap tushuniladi
- Qanday: Spiker gapi so'zma-so'z chiqadi, kalit so'z boshqa rang yoki kattalikda
- Qachon ishlatiladi: Har qanday spikerli segment
- Parametrlar: `{"davomiylik_s": 0.15}`
- Mos: spiker; zid: —

### Rce0c69b6-T2 — Blur almashish  (otish, korilgan)
- Nima uchun ishlaydi: Qisqa xiralik kesimni yumshatadi, lekin tezlikni saqlaydi
- Qanday: Kadr 0.1 s xiralashadi, keyingisi 0.15 s da tiniqlashadi
- Qachon ishlatiladi: Spiker kadrlari orasida, ritmli montaj
- Parametrlar: `{"davomiylik_s": 0.25}`
- AE'da: Adjustment layer Gaussian Blur 0→40→0, kalitlar 0.1 / 0.15 s
- Mos: spiker; zid: —

### Rce0c69b6-T3 — Shisha bildirishnoma  (2d_motion, korilgan)
- Nima uchun ishlaydi: Telefon bildirishnomasi shakli tanish — xabar 'kelgan' hissini beradi
- Qanday: Yarim shaffof bildirishnoma kartasi tepadan tushadi, yorug'lik chaqnashi
- Qachon ishlatiladi: Yangilik, taklif, eslatma
- Parametrlar: `{"davomiylik_s": 0.35}`
- Mos: spiker, nur; zid: —

