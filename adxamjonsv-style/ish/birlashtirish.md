# Uslub birlashtirish va SRT storyboard

## 1. Rejimni tanla

| Rejim | Qachon | Nima saqlanadi | Nima almashadi |
|---|---|---|---|
| A — takrorlash | Egasi «xuddi shunday» desa, bitta refrens | harakat vaqti, egri, yo'nalish, kompozitsiya, proporsiya | odam, matn (SRT), obyekt |
| B — moslash | Bitta refrens, boshqa mavzu/format | harakat tili | vizual til mavzuga moslanadi |
| C — birlashtirish | Bir nechta refrens | har texnika o'z parametrlari bilan | rang va shrift BITTA manbadan |
| D — yangi yo'nalish | «Yangi g'oya», «boshqacha qil» | faqat tamoyillar | parametrlar yangi |

Eng yangi refrens avtomatik tanlanmaydi. Tanlov mezoni: SRT ma'nosiga moslik, footage'ga moslik (spiker bormi, fon
qanday), takrorlash mumkinligi (o'rnatilgan plaginlar — `plaginlar.py tanla`), dalil darajasi (`olchangan` ustun),
yaxlitlik (moslik), egasining bahosi va `shaxsiy_profil.json`.

«Aynan takrorlandi» deb faqat qoralama refrens bilan yonma-yon o'lchab solishtirilganda aytiladi (`harakat.py` ikkalasida,
`egri.py` natijalari farqi). Aks holda: «harakat parametrlari o'lchovdan olindi, natija tekshirilmagan».

## 2. Tanlov fayli → dizayn tili

```json
{"rejim": "C", "nom": "boshpana-v7",
 "rollar": {"rang": "Re51978bd-T1", "tipografiya": "R082e7ff1-T4",
            "harakat": ["Re51978bd-T6"], "kinetik_tipografiya": ["Rce0c69b6-T1"],
            "infografika": ["R38dde159-T1"], "2d_motion": ["Re51978bd-T2"], "otish": ["Rce0c69b6-T2"]},
 "sabab": "nega aynan shular"}
```
```
python vositalar/reja.py birlashtir --tanlov tanlov.json --chiqish dizayn_tili.json
```
To'xtatadi (kod 3): zid teglar, `yoqmadi` baholi texnika, profil taqig'i, rejim A/B da bir nechta refrens,
`rang`/`tipografiya` da bir nechta manba. Ogohlantiradi: `taxmin` texnika, rolga mos kelmagan toifa.
Profil tezligi `tasdiqlangan` bo'lsa, texnika davomiyligi shu oraliqqa keltiriladi.

## 3. SRT → storyboard

```
python vositalar/srt.py tahlil loyiha.srt --chiqish srt.json
venv-tahlil/python vositalar/odam.py video FOOTAGE --qadam 1 > odam.json
```
Claude `srt.json` dagi har segmentni o'qib to'ldiradi (`ish/srt-xarita.md`): `ma_no`, `kayfiyat`, `obyektlar`,
`vizual_qaror` — `{"toifa": ..., "texnika": "<ID>", "sabab": ...}` yoki `"faqat_subtitr"`.
To'ldirilmagan segmentda srt.py nomzodi va grafika byudjeti ishlatiladi.

```
python vositalar/reja.py storyboard --srt srt.json --dizayn dizayn_tili.json --odam odam.json --chiqish papka
```
Natija `storyboard.md` (montaj-srt 1-bo'lim jadvaliga mos) va `storyboard.json`. Tekshiradi: kirish segmentning 45%
idan oshmaydi, ketma-ket takror, 3+ ketma-ket grafikali segment, o'qish tezligi (3.5 so'z/s), matn tasmasi berilganmi.
Storyboard egasiga ko'rsatiladi; tasdiqdan keyin montaj-srt AE'da yig'adi.
