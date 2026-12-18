# Refrensni tahlil qilish va takrorlash rejasi

Maqsad: refrensdagi harakatni ko'z bilan taxmin qilmasdan, o'lchab, AE kalitlariga aylantirish.
Refrensning matni, logotipi va kadrlari ishlatilmaydi, faqat usul olinadi.

## 1. Umumiy ko'rinish
```
python vositalar/kadr.py umumiy REFRENS.mp4 --soni 24
python vositalar/qoralama.py sahna REFRENS.mp4          # kesimlar, qora va qotgan joylar
python vositalar/ovoz.py malumot REFRENS.mp4            # LUFS, zarbalar (ovoz o'lchovi, eshitish emas)
```
Varaqni Read bilan ko'r. Sahna jadvalini yoz: vaqt, sahna, kompozitsiya, tipografiya, rang, o'tish turi.
`scdet` kesim topmasa, o'tishlar silliq (masshtab, blur, maska) — ularni zich kadrda ko'r.

## 2. Harakatni o'lchash
1. Kerakli oraliqni zich ol: `kadr.py zich REFRENS.mp4 --boshi 4.2 --oxiri 4.8` (har kadrda ms yozuvi bor).
   Kichik elementga `--kesim x,y,w,h` bilan yaqinlash.
2. Varaqdan elementning birinchi kadrdagi qutisini o'lcha (to'liq o'lcham pikselida) va kuzat:
   `venv-tahlil/Scripts/python vositalar/harakat.py kuzat REFRENS.mp4 --boshi 4.2 --oxiri 4.8 --quti x,y,w,h --kamera`
   Natija: `namunalar.json` (t, x, y, masshtab, burilish, kamera_*, nisbiy_*), `egri.json`, `iz.jpg`.
   `past_ishonchli_kadrlar` bo'lsa, o'sha kadrlarni ko'z bilan tekshir. Teksturasiz element (bir rangli plashka) yomon
   kuzatiladi — chetini o'z ichiga olgan quti tanla yoki qo'lda o'lcha.
   Shaffoflik: `harakat.py shaffoflik ... --bosh <element yo'q vaqt> --toliq <to'liq ko'ringan vaqt>`.
3. `egri.json` (yoki qo'lda o'lchangan namunalarga `python vositalar/egri.py namunalar.json`) — har kanal uchun:
   easing turi, AE influence, overshoot %, bounce, anticipation, joyiga tushish vaqti, motion blur va `ae_kalitlar`.
   Element uchun `nisbiy_*` kanallarini ol (kameradan tozalangan); `x/y` ekrandagi qiymat, kamera bilan aralash.
4. Natija ishonchliligi: `moslik_xatosi` < 0.03 — model to'g'ri; kattaroq bo'lsa, harakat egri chiziq emas
   (expression, wiggle, kamera) — kadrlarni qayta ko'r.

## 3. Kamera va obyekt harakatini ajratish
`--kamera` qutidan tashqaridagi fon nuqtalarini kuzatadi: `kamera_harakati` — kamera (AE'da kamera yoki null),
`nisbiy_*` — elementning o'z harakati. Sintetik sinovda (2026-12-19) 2 px/kadr kamera panorama va element
200→700 px, ×1.25, 10° aynan ajratildi.

## 4. Nima deb aytiladi
- O'lchanganini aniq son bilan: «kirish 0.36 s, influence 15/85, overshoot yo'q».
- Plagin, shrift, effekt nomini faqat dalil bo'lsa (loyiha fayli, ekrandagi yozuv). Aks holda: «Glow'ga o'xshaydi,
  AE'ning `ADBE Glo2` bilan yaqin natija beraman» — taxmin ekanini ayt.

## 5. Takrorlash rejasi (AE)
Har element uchun jadval: qatlam turi, kalitlar (`egri.py` dan), effektlar (faqat o'rnatilganlar), motion blur.
Keyin `montaj-srt` tartibida yig'iladi va `qoralama-qc.md` bo'yicha tekshiriladi.
Refrens bilan solishtirish: o'z qoralamangni ham shu oraliqda `kadr.py zich` qilib, ikki varaqni yonma-yon ko'r.
