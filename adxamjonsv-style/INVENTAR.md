# Inventar: kuchaytirishdan oldingi imkoniyatlar va ularning holati

Kuchaytirish qoidasi (egasi, 2026-12-19): **avval saqla, keyin kengaytir, hammasini sina.** Hech narsa o'chirilmaydi,
qisqartirilmaydi yoki almashtirilmaydi. Yangi imkoniyat faqat qo'shiladi.

Zaxira: `C:/Users/qurbo/VideoMontaj/zaxira/adxamjonsv-style_20261219_033026/` (`git HEAD 1647543` holati,
`adxamjonsv-style` + `montaj-srt` + `.gitignore`, `CHECKSUMS.sha256`, `TUZILMA.txt`, `SINOV_OLDIN.txt`).
Ish `kuchaytirish/refrens-kutubxona` branchida; `main` o'zgarmagan.

## Oldingi imkoniyatlar (hammasi saqlanadi)

| Imkoniyat | Fayl | Buyruqlar / mazmun | Holat keyin |
|---|---|---|---|
| Doimiy qoidalar | `QOIDALAR.md` | matn yuzda emas, SRT to'liq, 3D uycha yo'q, variant = alohida `.aep`, render ruxsat bilan, MCP | o'zgarmagan |
| Variantlar va baho | `NATIJALAR.md` | v3–v6 jadvali | o'zgarmagan |
| AE/Blender xatolari | `TEXNIK.md` | parent, 3D tartib, tangent, matn hujjati, saveFrameToPng, SFX | o'zgarmagan |
| Afzalliklar | `AFZALLIKLAR.md` | Yoqdi / Yoqmadi / tipografiya | o'zgarmagan; mashina o'qiydigan nusxa `shaxsiy_profil.json` qo'shiladi |
| Uslub pasportlari | `uslublar/nur-chiziq`, `uslublar/qogoz-doska` | ranglar, shriftlar, harakat lug'ati, refrens varaqlari | o'zgarmagan; texnikalari kutubxonaga manba havolasi bilan ko'chiriladi (nusxa, asl joyida qoladi) |
| Loyiha xotirasi | `loyihalar/boshpana.md` | manba, Boshpanagoga yozuvi | o'zgarmagan; SRT qo'shiladi |
| O'rnatish | `ORNATISH.md` | venv-tahlil, MediaPipe modellari | o'zgarmagan |
| Ish tartiblari | `ish/refrens.md`, `qoralama-qc.md`, `joylashuv.md`, `aep-oqish.md` | refrens o'lchash, QC halqasi, joylashuv, .aep o'qish | o'zgarmagan; yangi tartiblar alohida faylda |
| Kadrlar | `vositalar/kadr.py` | `zich`, `umumiy` | o'zgarmagan |
| Egri | `vositalar/egri.py` | namunalar → easing, influence, overshoot, kalitlar | o'zgarmagan |
| Qoralama + QC | `vositalar/qoralama.py` | `render`, `tekshir`, `sahna` | o'zgarmagan; `kadr_farqlari`, `sahna_malumoti` refrens.py'dan chaqiriladi |
| Ovoz | `vositalar/ovoz.py` | `malumot`, `zarba`, `aralash` | o'zgarmagan; refrens.py ichki funksiyalarini chaqiradi |
| Harakat | `vositalar/harakat.py` | `kuzat`, `shaffoflik` | o'zgarmagan |
| Odam | `vositalar/odam.py` | `kadr`, `video`, `joy` | o'zgarmagan; refrens.py `video` ni chaqiradi |
| Umumiy | `vositalar/umumiy.py` | Xato, ishga, video_malumot, chiqar... | o'zgarmagan |
| Montaj (AE/Blender, MCP) | `../montaj-srt/SKILL.md` | SRT→reja, plaginlar, uslub miksi, easing, Blender, saund, tekshiruv | o'zgarmagan; faqat yangi bosqichlarga havola qo'shilishi mumkin |

## Aniqlangan ziddiyatlar va yechim

| Yangi talab | Mavjud qoida | Yechim |
|---|---|---|
| Modul va skriptlar yozish | QOIDALAR: montaj uchun `.jsx/.py` yaratilmaydi | 2026-12-19 dagi istisno saqlanadi: tahlil vositalari mumkin, AE montaji MCP orqali |
| STEP 11 yakuniy topshirish | QOIDALAR: render egasi so'ramaguncha yo'q | Qoida ustun: yakuniy render faqat ruxsat bilan, qoralama vaqtinchalik papkaga |
| Blender 3D, AE avtomatlashtirish | `montaj-srt` 4–5-bo'limlar | Takrorlanmaydi: yangi storyboard `montaj-srt` ga topshiriladi |
| Pullik plaginlarni topish, avto tanlash | `montaj-srt` 2-bo'lim (qo'lda tekshirish) | Qo'shimcha: `plaginlar.py` ro'yxat chiqaradi, tanlov qoidasi o'sha bo'lim bo'yicha |
| Refrens kutubxonasi | `uslublar/` pasportlari | Ikkalasi qoladi: kutubxona — har refrens, `uslublar/` — birlashtirilgan yo'nalish |
| Commit/push | QOIDALAR: faqat aniq ruxsat bilan | Bu kuchaytirishda commit qilinmaydi, oxirida so'raladi |

## Oldin va keyin (2026-12-19, `sinov/hammasi.py`)

| Imkoniyat | Oldin | Keyin |
|---|---|---|
| Kadr, egri, qoralama+QC, ovoz, harakat (OpenCV), odam (MediaPipe) | 7/7 sinov OK | o'sha 7 sinov OK, kodi o'zgarmagan |
| Refrens o'rganish | qo'lda, uslub pasportiga | + kutubxona: avtomatik profil, 24 texnika (1 ta o'lchangan), qidiruv, moslik, baho |
| Ko'p refrens | bitta pasportga aralash | + har biri alohida profil, xesh bo'yicha takror tahlil yo'q |
| Uslub birlashtirish | montaj-srt 3-bo'lim (qo'lda) | + `reja.py birlashtir`: rejim A–D, ziddiyat, profil ustunligi |
| SRT tahlili | montaj-srt 1-bo'lim (qo'lda) | + `srt.py`: raqam, pul, joy, CTA, fikr guruhi, grafika byudjeti |
| Storyboard | qo'lda jadval | + `reja.py storyboard`: texnika, kirish vaqti, matn tasmasi, tekshiruvlar |
| Shaxsiy profil | AFZALLIKLAR.md (matn) | + `shaxsiy_profil.json` (mashina o'qiydi), matn ustun |
| Plaginlar | montaj-srt 2-bo'lim (qo'lda) | + `plaginlar.py`: katalog, AE ro'yxati bilan bog'lash, muqobil |

Sinovlar: 13/13 OK. Asl fayllar zaxira bilan solishtirildi (qator oxiri farqisiz): faqat `SKILL.md` o'zgargan, unda
eski matn to'liq qolgan, yangi qatorlar qo'shilgan. Sinalmagan: AE ichidagi qismlar (AE MCP ulanmagan), Blender 3D
kompozit oqimi, haqiqiy AE `app.effects` bilan plagin bog'lash.
