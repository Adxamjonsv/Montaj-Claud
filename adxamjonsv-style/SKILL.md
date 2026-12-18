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

## Saqlash tartibi

Skill papkasi `~/.claude/skills` — git repozitoriya (`Adxamjonsv/Montaj-Claud`). Unda faqat `montaj-srt` va
`adxamjonsv-style` kuzatiladi (`.gitignore`), boshqa skillar GitHub'ga ketmaydi.

1. Avval fayllarga yoz: keyingi ish darrov yangi bilimni o'qiydi.
2. `git -C ~/.claude/skills status` bilan faqat shu ikki skill o'zgarganini tekshir.
3. Commit qil: sarlavha nima o'rganilganini aytadi (`adxamjonsv-style: qogoz-doska uslubi qo'shildi`).
4. `git push`. Egasi «o'rgan» yoki «saqla» deganda push alohida so'ralmaydi; boshqa holatda oxirida so'ra.
5. Push o'tmasa (internet, ruxsat), yozilganlar kompyuterda qoladi: egasiga ayt va keyingi safar qayta push qil.

Oxirida egasiga bir-ikki qatorda ayt: nimani o'rganding, qaysi faylga yozding, GitHub'ga tushdimi.
