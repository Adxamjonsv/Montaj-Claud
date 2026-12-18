# To'liq ish tartibi: refrens + SRT + footage → AE

Har qadam mavjud vositaga tayanadi; yig'ish `montaj-srt` skill orqali (MCP). Render va saqlash faqat egasi so'raganda.

| # | Qadam | Vosita / hujjat | Natija |
|---|---|---|---|
| 1 | Kirishni tahlil | `ovoz.py malumot`, `qoralama.py sahna`, `odam.py video`, `srt.py tahlil` | footage, ovoz, odam, SRT tuzilmasi |
| 2 | Refrenslarni tahlil | `refrens.py tahlil` (har biri alohida, xesh bo'yicha bir marta) | profillar |
| 3 | Bilimni olish | `refrens.py qidir / royxat / moslik`, `AFZALLIKLAR.md`, `NATIJALAR.md` | nomzod texnikalar |
| 4 | Ijodiy yo'nalish | rejim A/B/C/D tanlash (`ish/birlashtirish.md`) | sabab yozilgan tanlov |
| 5 | Uslub birlashtirish | `reja.py birlashtir` | `dizayn_tili.json` |
| 6 | SRT xaritasi | `ish/srt-xarita.md` — Claude `vizual_qaror` to'ldiradi | to'ldirilgan `srt.json` |
| 7 | Storyboard | `reja.py storyboard` → egasiga ko'rsatish, tasdiq | `storyboard.md` |
| 8 | AE ishlab chiqarish | `montaj-srt` (MCP), `plaginlar.py tanla`, `ish/joylashuv.md`, `TEXNIK.md` | yangi kompozitsiya / `.aep` |
| 9 | Qoralama render | `qoralama.py render` (temp papka) | kichik mp4 |
| 10 | QC | `qoralama.py tekshir`, `odam.py joy`, `ovoz.py aralash`, kadrlarni ko'rish (`ish/qoralama-qc.md`) | muammolar ro'yxati, tuzatish |
| 11 | Topshirish | egasiga: nima qilindi, manbalar, nima tekshirilmadi. Yakuniy render faqat ruxsat bilan | — |

Egasining fikri: «yoqdi/yoqmadi» → `AFZALLIKLAR.md`, `NATIJALAR.md`, `refrens.py baho`, kerak bo'lsa
`shaxsiy_profil.json` (`kuzatuv` → takrorlanganda `tasdiqlangan`).

## Odam va sahna bilan ishlash
- Matn joyi: `odam.py video` → `butun_video_matn_tasmasi` (butun video uchun xavfsiz), sahna bo'yicha `vaqt_boyicha`.
- Odam harakatlansa: `harakat.py kuzat` bilan element yoki bosh yo'lini o'lchab, AE'da null'ga kalit qilib berish;
  yoki AE 3D Camera Tracker / Mocha AE (`plaginlar.py tanla kuzatish`).
- Odam ortidagi matn: faqat odam aniq ajraladigan footage'da — `robust-video-matting` skill (alfa) + AE Track Matte;
  yuz va qiyofa o'zgartirilmaydi.
- Kamera harakati: `harakat.py kuzat --kamera` → `kamera_harakati`; grafika shu harakatga bog'lanadi.

## Realistik 3D
- 3D faqat ma'no talab qilsa (`shaxsiy_profil.json`: 3D uycha oxirida — taqiq).
- Blender sahnasi `montaj-srt` 4–5-bo'limlari bo'yicha: FPS va o'lcham AE bilan bir xil, `Standard` view transform,
  shaffof PNG ketma-ketlik. Footage ustiga qo'yishda kamera footage kamerasiga moslanadi (AE 3D Camera Tracker
  natijasi yoki `kamera_harakati`), yorug'lik yo'nalishi va rang refrens/footage profilidagi `rang.yoruglik` ga
  yaqinlashtiriladi, soya uchun shadow catcher. Bu oqim hali real loyihada sinalmagan.

## Plaginlar
`python vositalar/plaginlar.py skaner` (bir marta, katalog `~/VideoMontaj/plaginlar.json`), AE ulanganda
`app.effects` ro'yxatini JSON qilib `plaginlar.py ae FAYL` bilan bog'lash, so'ng `plaginlar.py tanla VAZIFA`.
Pullik plagin faqat AE ro'yxatida bo'lsa ishlatiladi; bo'lmasa o'rnatilgan muqobil va egasiga aytiladi.
