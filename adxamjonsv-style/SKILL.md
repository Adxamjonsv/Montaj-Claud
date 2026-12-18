---
name: adxamjonsv-style
description: Use when the owner says "o'rgan", "o'rganib ol", "saqla", "esla", sends reference videos ("refrens"), gives feedback on a finished montage ("bu yoqdi", "bu kerak emas", "matn yuzda bo'lmasin"), picks between versions, or when an After Effects / Blender error was solved and should not repeat. Also read before any montaj-srt edit.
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

## Nima kelsa, qayerga yoziladi

| Egasi nima berdi | Nima qilinadi |
|---|---|
| Refrens videolar | Har videodan kadr varag'i olinadi va ko'riladi. Yangi uslub bo'lsa `uslublar/<yangi-nom>/`, mavjudiga yaqin bo'lsa o'shaning `STYLE.md` siga qo'shiladi. Har g'oyaning qaysi refrensdan olingani yoziladi |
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

`harakat.py` va `odam.py` faqat `C:/Users/qurbo/VideoMontaj/venv-tahlil/Scripts/python` bilan ishlaydi (`ORNATISH.md`).

Ish tartiblari: `ish/refrens.md`, `ish/qoralama-qc.md`, `ish/joylashuv.md`, `ish/aep-oqish.md`. Ovoz vositalari to'lqinni o'lchaydi, eshitmaydi.

## Fikrni yozish
- «Yoqdi» → `AFZALLIKLAR.md` «Yoqdi»: usul aniq parametrlari bilan.
- «Yoqmadi» → `AFZALLIKLAR.md` «Yoqmadi»: muammo, sabab, tuzatish.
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
