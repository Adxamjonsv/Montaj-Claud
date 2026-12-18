# Arxitektura: refrensdan o'rganish, uslub birlashtirish, SRT bo'yicha ishlab chiqarish

Bu skill o'rganadi va rejalaydi; After Effects'da yig'ishni `montaj-srt` qiladi (MCP orqali).

```
 refrens videolar ──► refrens.py tahlil ──► kutubxona/refs/<ID>/profil.json  (avtomatik o'lchovlar)
                         │                         ▲
     kadr.py zich, harakat.py, egri.py, ovoz.py ───┘  texnikalar (Claude kadrlarni ko'rib, o'lchab yozadi)
                                                   │
                         kutubxona/indeks.json ◄───┘  ◄── refrens.py qidir / moslik
                                  │
 SRT ──► srt.py ──► segmentlar ───┤
 footage ──► odam.py video ───────┤
 shaxsiy_profil.json ─────────────┤
                                  ▼
                reja.py birlashtir ──► dizayn_tili.json   (yagona dizayn tili, ziddiyatlar)
                reja.py storyboard ──► storyboard.md/json (har SRT qatori: texnika, vaqt, joy, tekshiruvlar)
                                  │
                montaj-srt (AE, MCP) ──► qoralama.py ──► odam.py joy ──► egasi
                                                                │
                           Yoqdi / Yoqmadi ──► AFZALLIKLAR.md, shaxsiy_profil.json, texnika bahosi
```

## Qatlamlar

| Qatlam | Fayl | Vazifa |
|---|---|---|
| O'lchov | `vositalar/kadr, harakat, egri, ovoz, odam, qoralama` | Kadr, harakat, egri, ovoz, odam — raqamlar |
| Bilim | `kutubxona/` + `vositalar/refrens.py` | Har refrens profili, texnikalar, qidiruv, moslik |
| Ma'no | `vositalar/srt.py` | SRT tuzilmasi: vaqt, ritm, raqam, nom, kalit so'z, grafik nomzodlari |
| Qaror | `vositalar/reja.py` + `shaxsiy_profil.json` | Dizayn tili, ziddiyatlar, storyboard |
| Plaginlar | `vositalar/plaginlar.py` → `~/VideoMontaj/plaginlar.json` | O'rnatilgan pullik/bepul plaginlar, vazifaga qarab tanlash, muqobil |
| Ishlab chiqarish | `montaj-srt` skill + `ish/*.md` | AE'da yig'ish, qoralama, QC |

## Asosiy tushunchalar

- **Refrens profili** — bitta video: avtomatik o'lchovlar (`avtomatik`) va texnikalar ro'yxati (`texnikalar`).
- **Texnika** — qayta ishlatiladigan usul: toifa, nima uchun / qanday / qachon, parametrlar, vaqtlar, dalil darajasi,
  mos va zid teglar, AE'da takrorlash yo'li, egasining bahosi. ID: `<refID>-T<n>`.
- **Dalil darajasi** (`ishonch`): `olchangan` (vosita raqami bor), `korilgan` (kadrlarda ko'rildi, raqam taxminiy),
  `taxmin`. Kalit kadrlar faqat `olchangan` bo'lsa aniq son bilan beriladi.
- **Aniqlik turlari:** vizual aniqlik (rang, shakl, proporsiya), harakat aniqligi (vaqt, egri, yo'nalish),
  ma'no moslash (matn SRT'dan), sub'yekt moslash (refrensdagi odam/narsa o'rniga loyihadagisi).
- **Rejimlar:** A — bitta refrensni aynan takrorlash; B — bitta refrens, boshqa mazmun; C — bir nechta refrens
  birlashmasi; D — refrenslardan ilhomlangan yangi yo'nalish.
- **Shaxsiy profil** refrensdan ustun: refrens egasining tasdiqlangan afzalligini o'zgartira olmaydi.

## Saqlash
- `kutubxona/` git'da (skill bilan birga), kadr varaqlari JPG < 1 MB. Asl videolar kutubxonaga ko'chirilmaydi:
  profil faqat yo'li va sha1 xeshini saqlaydi (fayl joyi o'zgarsa ham xesh bilan topiladi).
- Bir xil fayl ikki marta tahlil qilinmaydi (xesh bo'yicha), `--qayta` bilan yangilanadi.

## Qo'shimcha tamoyil
Bu tizim mavjud skill ustiga qo'shildi (2026-12-19): eski fayllar, buyruqlar va qoidalar o'zgarmagan, faqat havola va
yangi qatorlar qo'shilgan (`INVENTAR.md`). To'liq ish tartibi: `ish/ishlab-chiqarish.md`.
