# Qoralama render va tuzatish halqasi

Asl `.aep` va yakuniy renderga tegilmaydi. aerender diskdagi saqlangan loyihani oladi: AE'da saqlanmagan
o'zgarish qoralamaga tushmaydi. Egasining loyihasini o'zing saqlama — saqlash kerak bo'lsa, so'ra.

## Halqa
1. Render (qisqa oraliq — tezroq; 1.5 s v6'da ~55 s ketdi):
   `python vositalar/qoralama.py render --loyiha X.aep --komp NOM --boshi 2 --oxiri 5 --fps 50`
   Natija `%TEMP%/adxamjonsv/qoralama/<komp>_<vaqt>/`: `qoralama.mp4`, kichik nusxa, `hisobot.json`.
2. Hisobotni o'qi. `muammolar` turlari:
   - `sakrash` — element bir kadrda keskin o'zgargan (kalit xatosi, Hold, noto'g'ri parent) — **jiddiy**
   - `qotish` — harakat o'rtasida takror kadr (ikki kalit bir xil qiymatda, kompozitsiya FPS mos emas) — **jiddiy**
   - `qora` — qora kadr — **jiddiy**
   - `notekis_tezlik` — tezlik bir kadrda o'zgargan — shubhali, ko'rib tasdiqla
   - `kesim`, `qotgan_oraliq` — ma'lumot: rejadagimi, tekshir
3. Har muammoning `korish` buyrug'i bilan zich kadr ol va Read bilan ko'r. Avtomatik natija ko'rmasdan tuzatilmaydi.
4. Matn o'qilishi, xavfsiz zona, yuz va ustma-ust tushish: `joylashuv.md` dagi AE tekshiruvi.
5. Tuzat (MCP orqali), egasi ruxsat bersa saqla, qayta render qil. 2–3 aylanishda hal bo'lmasa, egasiga ayt.

## Chegaralar
- Farq o'lchovi butun kadr bo'yicha: kichik element harakati katta fon harakatida ko'rinmasligi mumkin.
  Kerak bo'lsa avval `kadr.py zich --kesim` bilan shu hududni ko'r.
- Sintetik sinovda (2026-12-19) ekilgan qotish, sakrash va kesim to'g'ri topildi; haqiqiy refrensda motion blur'li
  o'tishlar soxta signal bermadi. Har yangi turdagi videoda birinchi natijani ko'z bilan tasdiqla.
