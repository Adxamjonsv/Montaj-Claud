# qogoz-doska — uslub pasporti

Manba: 2026-12-17 dagi refrenslarning `nur-chiziq` da ishlatilmagan g'oyalari. Birinchi qo'llanishi: After Effects
`Boshpana_7_v6`. Natija kadrlari `referens/` da.

| Refrens | Undan olingan g'oya |
|---|---|
| Vandmark712 | Punktir yo'l sahnadan sahnaga olib o'tadi, daftar varag'i, qatorlar navbati bilan yopishadi |
| subhashinich749 | Stikerlar yopishib, keyin tushib ketadi; belgi qo'yib chiqiladigan ro'yxat |
| alimarel | Telefon ekrani ichida spiker, pastdan qorong'i gradient, qo'ng'iroq tugmasi |
| RealtorAlexandru | Yirtma qog'oz bo'laklarda so'zlar ustma-ust teriladi, ruchka bilan aylantirish |

## 1. Ranglar
| Token | Hex | Qayerda |
|---|---|---|
| qog'oz | `#F6F0E3` | doska foni, ustida katak chiziqlar `#DBCFBA` |
| oq | `#FFFEFA` | polaroid hoshiyasi, oq qog'oz |
| siyoh | `#171F3D` | asosiy matn |
| qizil | `#FF573B` | punktir yo'l, ignalar, belgilar, urg'u qog'oz |
| sariq | `#FFCC47` | marker, urg'u qog'oz |
| ko'k | `#3366FF` | ruchka chizig'i, ikkinchi igna |
| pastel | `#8CC7FF`, `#9EE0A8`, `#FFB89E` | stikerlar va ro'yxat qog'ozlari |

## 2. Shriftlar
Inter Bold / ExtraBold + Georgia Italic. Bir qatorda qalin so'z va italic so'z juftligi, urg'u so'z qizil yoki sariq qog'ozda.

## 3. Harakat lug'ati
1. **Dunyo kamerasi:** hamma narsa bitta katta doskada; bitta null (anchor, scale, rotation) kamera bo'lib uchadi.
   Uchish 0.3–0.5 s, keyin sekin 2–4% siljish va ±1.5° burilish.
2. **Polaroid:** jonli video oq hoshiyali kartada, tepasida igna. Kamera unga yaqinlashsa, karta to'liq kadrga aylanadi
   (oyna o'lchami × kamera masshtabi ≥ ekran).
3. **Stiker / qog'oz yopishishi:** masshtab 150 → 97 → 100 %, 0.3 s, ozgina burilish va soya.
4. **Tushib ketish:** stikerlar burilib pastga uchib ketadi (yolg'izlik, olib tashlash ma'nosi).
5. **Daftar:** marker so'z ostini bo'yaydi, ruchka belgilarni chizib chiqadi (trim 0.34 s).
6. **Telefon:** spiker ekranda, pastda gradient, yashil tugma silkinib bosiladi, to'lqin halqalar.
7. **Ruchka urg'usi:** ko'k chiziq so'zni aylantirib chiqadi, qizil belgi ro'yxatni tasdiqlaydi.

## 4. Qoidalar
Spikerli kadrda qog'oz yozuvlar ko'krakdan pastda. Bitta sahnada 3 tadan ortiq yangi qog'oz yopishmaydi.
Kamera uchgan paytda yangi matn kirmaydi. Bog'langan qatlamlarning joyi ota qatlamga nisbatan beriladi (`TEXNIK.md`).
