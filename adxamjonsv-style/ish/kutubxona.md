# Refrensni kutubxonaga o'rgatish

Kutubxona: `kutubxona/refs/<ID>/` (profil.json, profil.md, umumiy.jpg, sahnalar.jpg, olchov/), indeks `kutubxona/indeks.json`.
Vosita: `vositalar/refrens.py` (venv-tahlil python bilan — odam tahlili ham ishlaydi; tizim python'ida `--odamsiz`).

## 1. Avtomatik profil (har refrens alohida)

```
python vositalar/refrens.py tahlil VIDEO --nom "muallif — qisqa tavsif"
```
- ID fayl xeshidan: bir video (boshqa nom yoki papkada bo'lsa ham) ikki marta tahlil qilinmaydi. Nomni o'zgartirish
  ham qayta tahlilsiz. Yangidan o'lchash faqat `--qayta` bilan (texnikalar saqlanadi).
- O'lchaydi: keskin kesim + silliq o'tish nomzodlari, sahna davomiyligi, harakat energiyasi egri chizig'i (0.25 s),
  palitra (k-means), yorug'lik/kontrast/to'yinganlik, LUFS va zarbalar, kesim/harakat cho'qqisining zarbaga tushishi,
  odam bormi va matn tasmasi. Varaqlar: `umumiy.jpg` (24 kadr) va `sahnalar.jpg` (har sahna o'rtasi).
- Bu raqamlar texnika emas. Silliq o'tish — nomzod, kadrda tasdiqlanadi. Ovoz — to'lqin o'lchovi, eshitilmagan.

## 2. Texnikalarni yozish (Claude)

1. `umumiy.jpg` va `sahnalar.jpg` ni ko'r. Har kuchli usul uchun vaqtini belgila.
2. Muhim harakatni o'lcha: `kadr.py zich` (sekin varaq), `harakat.py kuzat` (x, y, masshtab, burilish, kamera),
   `harakat.py shaffoflik`, `egri.py` (`ish/refrens.md`). O'lchov fayllarini `refs/<ID>/olchov/` ga nusxala.
3. JSON yoz va qo'sh: `python vositalar/refrens.py texnika <ID> --fayl tex.json` (bitta obyekt yoki ro'yxat;
   bir xil `nom` qayta berilsa yangilanadi).

Majburiy maydonlar: `toifa`, `nom`, `qanday`, `qachon`, `ishonch`. Tavsiya: `nima_uchun`, `vaqtlar` ([[boshi, oxiri]]),
`parametrlar` (`davomiylik_s` — reja.py shu bilan vaqtni moslaydi; `ranglar`, `shriftlar`, influence...),
`teglar`, `mos`, `zid`, `foydalanish`, `takrorlash` (AE'da qanday qilinadi).

| ishonch | Qachon | Kalit kadrlarda |
|---|---|---|
| `olchangan` | vosita raqami bor; `olchov` maydoni majburiy (vosita, fayllar, cheklov) | aniq son |
| `korilgan` | kadrlarda ko'rildi, raqam taxminiy | taxminiy, qoralamada tekshiriladi |
| `taxmin` | faqat g'oya | ishlatishdan oldin o'lchanadi |

Toifalar: `python vositalar/refrens.py royxat` yoki `refrens.py` boshidagi `TOIFALAR` (tipografiya, kinetik_tipografiya,
3d_grafika, 2d_motion, infografika, kamera, otish, pastki_yozuv, subtitr, zarrachalar, kino_effekt, rang, yoruglik,
ovoz_dizayn, kompozitsiya, maska_qatlam, obyekt_animatsiya, reklama, hujjatli, ijtimoiy_tarmoq).

Teglar ziddiyatni topish uchun: `zid: ["qorong'i_fon"]` bo'lgan texnika `qorong'i_fon` tegli texnika bilan birga
tanlansa, `reja.py birlashtir` to'xtaydi.

## 3. Qidirish, moslik, baho

```
python vositalar/refrens.py qidir raqam foiz --toifa infografika
python vositalar/refrens.py qidir --teg spiker --faqat-olchangan
python vositalar/refrens.py moslik Re51978bd R51f5142f Rce0c69b6-T2
python vositalar/refrens.py baho Re51978bd-T6 yoqdi --izoh "v7 da yaxshi tushdi"
```
- Qidiruv bahoni hisobga oladi: `yoqdi` yuqoriga, `yoqmadi` pastga (va `reja.py` uni ishlatmaydi).
- Egasining bahosi `AFZALLIKLAR.md` ga ham yoziladi (asosiy matnli xotira o'sha).

## 4. Qoidalar
- Refrensdagi matn, logotip, odam va kadr olinmaydi — faqat usul (QOIDALAR).
- Texnika manbasi (`manba.ref`) avtomatik yoziladi; pasportdan olingani `pasport` maydonida.
- `uslublar/<nom>/STYLE.md` pasportlari o'z joyida qoladi: kutubxona — har refrens alohida, pasport — birlashtirilgan
  yo'nalish.
