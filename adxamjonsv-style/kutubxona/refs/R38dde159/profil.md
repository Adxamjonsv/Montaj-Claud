# R38dde159 — alimarel — spiker, katta raqam, telefon

Tahlil: 2026-12-19. Fayl: `C:\Users\qurbo\Downloads\alimarel_pindown.io_1797454032.mp4` (sha1 `38dde159bfa8`).
Video: 720x1280, 30.0 fps, 42.433 s.

## Avtomatik o'lchovlar

- Kesimlar: 10 keskin, 15 silliq o'tish nomzodi; sahna davomiyligi median 2.27 s (min 0.67, max 5.37)
- Harakat energiyasi o'rtacha 1.89, tinch kadrlar 21%
- Rang: fon qorong'i, yorug'lik 0.173, kontrast 0.648, to'yinganlik 0.376
- Palitra: `#0E0D0D` 37%, `#22241A` 20%, `#403F31` 15%, `#070405` 13%, `#82745B` 8%, `#D6B48B` 7%
- Ovoz: -14.1 LUFS, 182 zarba, oraliq median 0.19 s (to'lqin o'lchovi)
- Sinxron (kesim): 90.0% zarbaga ±70 ms ichida, median -3 ms
- Sinxron (harakat_chuqqisi): 52.6% zarbaga ±70 ms ichida, median 3 ms
- Odam: {"manba": "mediapipe", "odam_bor_ulush": 0.79, "bosh_harakat_hududi": [-76, -33, 816, 1255], "matn_tasmasi": {"x": 40, "y": 1323, "w": 640, "h": 0}, "spiker_video": true}

Kadrlar: `umumiy.jpg`, `sahnalar.jpg`

## Texnikalar

### R38dde159-T1 — Gradientli katta belgi  (infografika, korilgan)
- Nima uchun ishlaydi: Ulkan raqam/belgi ma'noni bir qarashda beradi, pastki so'nish uni fonga bog'laydi
- Qanday: Tepasi yorug', pasti shaffoflashadigan gradientli katta raqam yoki belgi
- Qachon ishlatiladi: Raqam, qadam raqami, foiz
- Parametrlar: `{"davomiylik_s": 0.4}`
- Mos: qorong'i_fon, spiker; zid: —

### R38dde159-T2 — 1–2–3 qadam ko'rsatkichi  (infografika, korilgan)
- Nima uchun ishlaydi: Qadamlar soni oldindan ko'rinsa, tomoshabin jarayonni kuzatadi
- Qanday: Raqamlangan qadamlar ketma-ket yonadi
- Qachon ishlatiladi: Jarayon, ko'rsatma
- Parametrlar: `{"davomiylik_s": 0.3}`

### R38dde159-T3 — Spiker tagida qorong'i gradient  (kompozitsiya, korilgan)
- Nima uchun ishlaydi: Pastdan qorong'ilashish matnni o'qishli qiladi va yuzga tegmaydi
- Qanday: Kadr pastidan 35–45% balandlikkacha qorong'i gradient, matn uning ustida
- Qachon ishlatiladi: Spikerli kadrda har qanday matn
- Mos: spiker; zid: —

### R38dde159-T4 — Telefon ekranidagi spiker  (2d_motion, korilgan)
- Nima uchun ishlaydi: Spikerni telefon ichiga qo'yish 'qo'ng'iroq / aloqa' ma'nosini beradi
- Qanday: Spiker telefon ekranida, pastda gradient, yashil tugma silkinib bosiladi, to'lqin halqalar
- Qachon ishlatiladi: CTA: qo'ng'iroq qiling, murojaat qiling
- Parametrlar: `{"davomiylik_s": 0.5}`
- Mos: spiker; zid: —

