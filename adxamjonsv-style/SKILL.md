---
name: adxamjonsv-style
description: Use when the owner says "o'rgan", "o'rganib ol", "saqla", "esla", sends reference videos ("refrens"), gives feedback on a finished montage ("bu yoqdi", "bu kerak emas", "matn yuzda bo'lmasin"), picks between versions, asks to learn from several references, fuse styles or plan an SRT storyboard ("refrenslarni birlashtir", "kutubxonadan top", "storyboard qil"), or when an After Effects / Blender error was solved and should not repeat. Also read before any montaj-srt edit.
---

# Adxamjonsv uslubi — o'rganadigan xotira

Bu skill videoni yig'maydi, uni `montaj-srt` qiladi. Bu skill egasidan va ishdan o'rganilgan narsalarni yozib boradi,
`montaj-srt` esa har safar shularni o'qib ishlaydi. O'rganish faqat egasi bergan narsadan bo'ladi: refrens, fikr,
tanlov yoki ishda hal qilingan xato.

## Fayllar

| Fayl | Nima yoziladi |
|---|---|
| `QOIDALAR.md` | Egasining doimiy talablari. Har montajda bajariladi, uslubdan ustun turadi |
| `NATIJALAR.md` | Har variant: sana, loyiha, uslub, egasining bahosi |
| `TEXNIK.md` | AE / Blender'da uchragan xato va uning yechimi |
| `uslublar/<nom>/STYLE.md` | Uslub pasporti: ranglar, shriftlar, harakat lug'ati, qoidalar, manbalar |
| `uslublar/<nom>/referens/` | Refrens va natijadan olingan kadr varaqlari (JPG, har biri 1 MB dan kichik) |
| `kutubxona/` | Har refrens profili (`refs/<ID>/`), texnikalar va indeks — qidiriladigan bilim (`ish/kutubxona.md`) |
| `shaxsiy_profil.json` | AFZALLIKLAR/QOIDALAR ning mashina o'qiydigan nusxasi: taqiqlar, tezlik, zichlik. Refrensdan ustun |
| `loyihalar/<loyiha>.srt` | Loyiha SRT nusxasi (sinov va qayta ishlash uchun) |
| `ARXITEKTURA.md`, `INVENTAR.md` | Tizim tuzilishi; kuchaytirishdan oldingi imkoniyatlar ro'yxati va zaxira joyi |

## Nima kelsa, qayerga yoziladi

| Egasi nima berdi | Nima qilinadi |
|---|---|
| Refrens videolar (bir yoki ko'p) | Avval har biri `refrens.py tahlil` bilan kutubxonaga (xesh bo'yicha, takror tahlil yo'q), texnikalar o'lchab yoziladi (`ish/kutubxona.md`). Keyin ham: har videodan kadr varag'i olinadi va ko'riladi. Yangi uslub bo'lsa `uslublar/<yangi-nom>/`, mavjudiga yaqin bo'lsa o'shaning `STYLE.md` siga qo'shiladi. Har g'oyaning qaysi refrensdan olingani yoziladi |
| Doimiy talab («hech qachon…», «doim…», «matn yuzda bo'lmasin») | `QOIDALAR.md` ga, sanasi va egasining so'zi bilan |
| Variantga baho («v6 yoqdi», «bu o'tish kerak emas») | `NATIJALAR.md` ga. Takrorlangan baho qoidaga aylansa, `QOIDALAR.md` ga ham |
| Ishda hal qilingan texnik xato | `TEXNIK.md` ga: belgi, sabab, yechim |
| Yangi uslubda qilingan montaj | `NATIJALAR.md` ga yozuv va natijadan 1–2 kadr varag'i shu uslubning `referens/` iga |

Bitta fikr bitta joyga yoziladi. Yangisi eskisiga zid bo'lsa, eskisi o'chiriladi yoki tuzatiladi, ikkalasi qolmaydi.
Egasining aniq aytmagan narsasi qoida qilib yozilmaydi: taxmin `NATIJALAR.md` da «kuzatuv» deb belgilanadi.
Refrenslardagi matn, logotip va kadrlar ishlatilmaydi, faqat usul yoziladi.

## Tahlil vositalari (`vositalar/`, faqat Python stdlib + FFmpeg)

| Vosita | Vazifa | Holat |
|---|---|---|
| `kadr.py` | zich kadrlar (ms yozuvli varaq), umumiy varaq | sinalgan |
| `egri.py` | o'lchangan qiymatlardan easing, AE influence, overshoot, bounce, kalitlar | sintetik ma'lumotda sinalgan |
| `qoralama.py` | aerender qoralama (temp papka) + sakrash/qotish/qora/kesim tekshiruvi | v6 va sintetikda sinalgan |
| `ovoz.py` | LUFS, jimlik, zarbalar, SFX zarbasini harakatga moslash, aralashma o'lchovi | sinalgan |
| `harakat.py` | element kuzatuvi (x, y, masshtab, burilish), kamera harakatini ajratish, shaffoflik, xiralik → `egri.py` | sintetik + 1 refrensda sinalgan |
| `odam.py` | yuz, bosh, ko'krak chizig'i, matn tasmasi; matn qutilarini tekshirish (yuz, ko'krak, zona, shrift, kontrast, ustma-ust) | Boshpana manbasida sinalgan: MediaPipe (tana + yuz), modelsiz Haar |
| `refrens.py` | refrens kutubxonasi: avtomatik profil (kesim, silliq o'tish, ritm, energiya, palitra, ovoz-sinxron, odam), texnikalar, baho, qidiruv, moslik | 9 refrensda sinalgan |
| `srt.py` | SRT tuzilmasi: vaqt, so'z/s, pauza, fikr guruhi, raqam/pul/sana/joy/nom, savol, CTA, kalit so'z, grafika nomzodi va byudjeti | Boshpana va MAKON SRT'da sinalgan |
| `reja.py` | uslub birlashtirish (rejim A–D, ziddiyat, profil ustunligi) → dizayn tili; SRT storyboard (texnika, vaqt, joy, tekshiruv) | Boshpana bilan sinalgan |
| `plaginlar.py` | AE plaginlari katalogi (pullik / AE bilan), AE `app.effects` bilan bog'lash, vazifaga qarab tanlash va muqobil | papka skaneri sinalgan; AE bog'lash soxta ro'yxatda sinalgan |

`harakat.py` va `odam.py` faqat `C:/Users/qurbo/VideoMontaj/venv-tahlil/Scripts/python` bilan ishlaydi (`ORNATISH.md`).

Ish tartiblari: `ish/refrens.md`, `ish/qoralama-qc.md`, `ish/joylashuv.md`, `ish/aep-oqish.md`,
`ish/kutubxona.md` (refrensni o'rgatish), `ish/birlashtirish.md` (rejimlar, dizayn tili, storyboard),
`ish/srt-xarita.md` (SRT ma'nosidan vizual qaror), `ish/ishlab-chiqarish.md` (11 qadamli to'liq tartib).
Sinov: `python sinov/hammasi.py` (eski + yangi vositalar). Ovoz vositalari to'lqinni o'lchaydi, eshitmaydi.

## Fikrni yozish
- «Yoqdi» → `AFZALLIKLAR.md` «Yoqdi»: usul aniq parametrlari bilan.
  Texnika kutubxonadan bo'lsa, `refrens.py baho <ID> yoqdi` ham; takrorlangan afzallik `shaxsiy_profil.json` da `tasdiqlangan`.
- «Yoqmadi» → `AFZALLIKLAR.md` «Yoqmadi»: muammo, sabab, tuzatish. Kutubxona texnikasi bo'lsa `refrens.py baho <ID> yoqmadi`.
- «Shuni eslab qol» → doimiy bo'lsa `QOIDALAR.md`/`AFZALLIKLAR.md`, bitta loyihaga xos bo'lsa `loyihalar/<loyiha>.md`.
- «Boshqacha qil» → avval nima yoqmaganini tahlil qil (NATIJALAR, AFZALLIKLAR), keyin yangi g'oya.
Bitta loyihadagi qaror doimiy qoidaga aylantirilmaydi.

## Saqlash tartibi

Skill papkasi `~/.claude/skills` — git repozitoriya (`Adxamjonsv/Montaj-Claud`). Unda faqat `montaj-srt` va
`adxamjonsv-style` kuzatiladi (`.gitignore`).

1. Avval fayllarga yoz: keyingi ish darrov yangi bilimni o'qiydi.
2. `git -C ~/.claude/skills status` va `diff` bilan o'zgarishni ko'r.
3. Commit va push faqat egasi aniq ruxsat berganda (2026-12-19 qoidasi). Ruxsat bo'lmasa, oxirida so'ra.
4. Push o'tmasa, egasiga ayt.
