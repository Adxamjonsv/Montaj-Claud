# SRT ma'nosidan vizual qaror

`srt.py tahlil` tuzilmani beradi (vaqt, so'z/s, pauza, fikr guruhi, raqam, pul/foiz, sana, joy, nom, savol, undov,
sanash, chaqiriq, kalit so'zlar, grafika nomzodlari). Ma'noni Claude o'qib hal qiladi.

## Har segment uchun savollar
1. Bu gap nima demoqchi (`ma_no`)? Kayfiyati (`kayfiyat`): qiziqtiruvchi, ishonchli, shoshilinch, iliq, jiddiy...
2. Tilga olingan narsa yoki harakat bormi (`obyektlar`): uy, kalit, telefon, pul, xarita, oila...
3. Ko'rsatish ma'noni kuchaytiradimi? Yo'q bo'lsa — `faqat_subtitr`. Har gapga grafika qo'yilmaydi.

| Ma'no | Vizual | Toifa |
|---|---|---|
| Raqam, narx, foiz | katta raqam, sanoq, diagramma | infografika |
| Sanash (A, B va C) | ketma-ket yonadigan elementlar, ro'yxat | 2d_motion / infografika |
| Taqqoslash, qarama-qarshilik | ikkiga bo'lish, oldin/keyin | infografika |
| Joy, lokatsiya | xarita belgisi, yo'l | 2d_motion |
| Aniq narsa (uy, kalit) | ikonka; 3D faqat ma'no talab qilsa va profil ruxsat bersa | 2d_motion / 3d_grafika |
| Savol | so'zma-so'z ochilish, pauza | kinetik_tipografiya |
| Chaqiriq (CTA), brend | eng katta urg'u, kapsula, kontakt | kinetik_tipografiya / obyekt_animatsiya |
| Davom etgan gap (pauza ≈ 0) | sahna kesilmaydi, element o'zgaradi | — |

## Cheklovlar
- Matn SRT'dan aynan, to'liq; qo'shimcha matn yo'q (QOIDALAR). Imlo xatosini o'zing tuzatma, ayt.
- Matn yuzga va ko'krakdan yuqoriga tushmaydi (`odam.py video` tasmasi, keyin `odam.py joy`).
- Bitta sahnada bitta g'oya. Kalit so'z — bittasi katta.
- Grafika ulushi `shaxsiy_profil.json` → `zichlik.grafika_ulush` (hozir 0.6, kuzatuv).
