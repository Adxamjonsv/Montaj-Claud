---
name: montaj-srt
description: Use when the user gives an .srt subtitle file and wants a motion-graphics edit, a scene plan, or After Effects (.jsx) / Blender (.py) scripts built from it. Triggers - "srt bo'yicha montaj", "srt dan sahna rejasi", "subtitrga animatsiya qil", "AE skript yoz", "Blender skript yoz".
---

# SRT bo'yicha montaj (After Effects + Blender)

SRT vaqti, ma'nosi va ritmi sahnani belgilaydi; skript faqat shu kompyuterda bor vositalar bilan yoziladi.

Tartib: **SRT tahlili → vositalar → uslub miksi → sahna rejasi → skriptlar → tekshiruv.**

## 1. SRT → sahna rejasi

Faylni UTF-8 (BOM bo'lishi mumkin) deb o'qi. Har bir qator uchun hisobla:

- `davomiylik = tugash − boshlanish`
- `ritm = belgilar soni / davomiylik` (belgi/s, bo'shliq va tinish belgilari bilan)
- `pauza = boshlanish − oldingi qatorning tugashi`

| Belgi | Sahna qarori |
|---|---|
| Ritm > 18 belgi/s | Tez: qisqa kirish (0.2–0.3 s), bitta kalit so'z katta, qolgan matn kichik, oddiy kompozitsiya |
| Ritm 10–18 | O'rtacha: so'z guruhlari bilan kirish (0.3–0.5 s) |
| Ritm < 10 | Sekin: uzun kirish (0.6–1 s), kamera harakati, ko'proq bo'sh joy |
| Pauza > 0.6 s | O'tish shu yerda: eski sahna pauza o'rtasigacha turadi, yangisi shundan boshlanadi, ekran bo'sh qolmaydi |
| Pauza ≈ 0 va bir fikr davomi | Sahna kesilmaydi, oldingi element o'zgaradi |

Bular boshlang'ich chegaralar. Butun SRT o'rtachasi 10–18 dan tashqarida bo'lsa, ritmni o'rtachaga nisbatan bahola.
Ritm harakat tezligini, ma'no esa vizual g'oyani belgilaydi. Ikkisi zid kelsa (tez aytilgan savol), tezlikda ritm ustun.

Ma'nosiga qarab vizual g'oya tanla: raqam → sanoq/diagramma; qarama-qarshilik → ikkiga bo'lish; sanash → ketma-ket
elementlar; savol → pauza va bo'shliq; xulosa/CTA → eng katta urg'u. Bir vaqtda bitta g'oya.

Natija — har bir SRT qatori kirgan jadval. Skript yozishdan oldin foydalanuvchiga ko'rsatib, tasdiq ol
(rejasiz qilishni aytgan yoki oldindan rozilik bergan bo'lsa, to'xtamay davom et):

| SRT № | Vaqt | Matn | Ma'no / kayfiyat | Ritm | Sahna va harakat | AE / Blender | Vosita | Uslub manbai |
|---|---|---|---|---|---|---|---|---|

Matnni SRT'dan aynan ko'chir. To'liq matn ekranda ko'rinadi, uslub pasporti talab qilsa ham
SRT'da yo'q matn qo'shilmaydi. Imlo xatosini ko'rsang, o'zing tuzatma, jadval ostida ayt.
Blender faqat haqiqiy 3D kerak bo'lgan sahnaga; qolgani AE'da.

## 2. Mavjud vositalarni tekshirish

1. Loyihadagi `local_machine.md` ni o'qi (bo'lsa).
2. U yo'q, eskirgan yoki to'liq bo'lmasa, papkalarni tekshir:

| Dastur | Windows | macOS |
|---|---|---|
| AE plaginlari | `C:/Program Files/Adobe/Adobe After Effects */Support Files/Plug-ins` | `/Applications/Adobe After Effects */Plug-ins` |
| Umumiy plaginlar | `C:/Program Files/Adobe/Common/Plug-ins/7.0/MediaCore` | `/Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore` |
| Blender addonlari | `%APPDATA%/Blender Foundation/Blender/<versiya>/{scripts/addons,extensions}` | `~/Library/Application Support/Blender/<versiya>/{scripts/addons,extensions}` |

Blender'da yoqilgan addonlar ro'yxati:
`blender -b --python-expr "import bpy; print(sorted(bpy.context.preferences.addons.keys()))"`

`blender` PATH'da bo'lmasa, to'liq yo'lni ishlat: `C:/Program Files/Blender Foundation/Blender */blender.exe`.

**Shriftlar:** uslubdagi shrift o'rnatilganini tekshir (Windows: `C:/Windows/Fonts` va
`%LOCALAPPDATA%/Microsoft/Windows/Fonts`; macOS: `/Library/Fonts`, `~/Library/Fonts`). Yo'q bo'lsa, o'rnatilganlardan eng
yaqinini tanla va foydalanuvchiga ayt. AE'da shriftning PostScript nomi yoziladi.

Papkadagi fayl nomi effektning `matchName`'i emas. Uchinchi tomon effektining nomini `app.effects` ro'yxatidan
(`displayName`, `matchName`) ol. AE'ga ulanib bo'lmasa, skriptning o'zi nomni `findEffect` bilan qidirsin.
AE'ning o'z effektlari uchun `matchName` ni bevosita yoz (`ADBE Gaussian Blur 2`).

Skriptda faqat topilgan vositalar ishlatiladi. Kerakli plagin yo'q bo'lsa, o'rnatilgan effekt bilan qil
(masalan, Deep Glow yo'q → `ADBE Glo2`) va buni foydalanuvchiga ayt. Litsenziya yoki ishga tushishni papka isbotlamaydi.

## 3. Uslub miksi

`style_library/` dagi hamma uslub fayllarini o'qi. U yo'q bo'lsa, `~/VideoMontaj/styles/*/STYLE.md` ni qara.

0. Formatga mos kelmaydigan uslublarni chiqarib tashla (boshqa nisbat, yo'q video-kadr talab qiladigan).
1. SRT kayfiyatini aniqla (energiyali, jiddiy, iliq, dramatik...) va qayerda o'zgarishini belgila.
2. Bitta **asosiy** uslub tanla: rang va shrift faqat undan olinadi, video yaxlit turadi.
3. Yana 1–2 uslubdan **harakat, o'tish yoki kompozitsiya** elementini ol va mos sahnalarga taqsimla.
4. Ketma-ket ikki sahnada bir xil kirish + kompozitsiya juftligi bo'lmasin. Pauzasiz davom etgan qatorlar bitta sahna
   hisoblanadi: element qoladi, uning harakati o'zgaradi.
5. Oldingi loyiha rejasi qo'lingda bo'lsa, o'sha miksni takrorlama.

Jadvalning «Uslub manbai» ustunida har elementning manbasi yoziladi: `green-minimal (rang) + asror (o'tish)`.
Bitta uslub topilsa, uning ichidagi elementlarni variatsiya qil. Hech qanday uslub topilmasa, shuni ayt va SRT
kayfiyatidan yo'nalish taklif qil. Foydalanuvchi aniq bitta uslubni aytsa, faqat o'sha ishlatiladi.

## 4. Harakat: tabiiy tezlanish

Har bir harakat kalit kadri egri chiziqli bo'ladi. Linear faqat doimiy tezlik ma'noga mos joyda (tinimsiz aylanish,
sanoq, ticker), Hold esa keskin almashishda.

| Harakat | Chiqish / kirish influence |
|---|---|
| Kirish | 15 / 85: tez boshlanib, yumshoq to'xtaydi |
| Chiqish | 75 / 15: sekin boshlanib, tezlashib ketadi |
| Kamera, sekin siljish | 60 / 60 |
| Oddiy Easy Ease | 33.33 / 33.33 |

### After Effects (`.jsx`)

ExtendScript ES3: `var` va oddiy `function`; `let`, `const`, `=>`, template string yo'q. Faylni UTF-8 saqla.
`keyframeVelocity` alohida funksiya emas: Keyframe Velocity qiymatlari `KeyframeEase(speed, influence)` orqali beriladi.

```jsx
// Ikki qo'shni kalit orasiga egri chiziq. influence: 0.1–100
function easeSegment(prop, key, outInf, inInf) {
    var t = prop.propertyValueType, V = PropertyValueType, n = 1;
    // Fazoviy xususiyat (Position) va rangda bitta ease; Scale kabilarda har o'lchamga bittadan
    if (t === V.TwoD) n = 2;
    if (t === V.ThreeD) n = 3;
    function arr(inf) {
        var a = [];
        for (var i = 0; i < n; i++) a.push(new KeyframeEase(0, inf));
        return a;
    }
    var B = KeyframeInterpolationType.BEZIER;
    var inType = prop.keyInInterpolationType(key), outType = prop.keyOutInterpolationType(key + 1);
    prop.setTemporalEaseAtKey(key, prop.keyInTemporalEase(key), arr(outInf));
    prop.setTemporalEaseAtKey(key + 1, arr(inInf), prop.keyOutTemporalEase(key + 1));
    // Turlar oxirida: qo'shni segmentdagi Hold/Linear tomon saqlanib qolsin
    prop.setInterpolationTypeAtKey(key, inType, B);
    prop.setInterpolationTypeAtKey(key + 1, B, outType);
}

// O'rnatilgan effektni ko'rinadigan nomi bo'yicha topadi; yo'q bo'lsa null
function findEffect(namePart) {
    for (var i = 0; i < app.effects.length; i++) {
        if (app.effects[i].displayName.toLowerCase().indexOf(namePart.toLowerCase()) !== -1)
            return app.effects[i].matchName;
    }
    return null;
}
```

Barcha kalitlarni qo'yib bo'lgach `easeSegment` chaqir: yangi kalit indekslarni suradi.
Skriptni `app.beginUndoGroup()` / `app.endUndoGroup()` ichiga ol. Yangi kompozitsiya yarat, mavjudini o'zgartirma.
SRT vaqtlarini massivda bir joyda saqla, `inPoint` / `outPoint` shundan hisoblansin (o'tish uchun pauzaga cho'ziladi).
Shape guruhiga yangi element qo'shilsa, oldin olingan havolalar eskiradi: ularni nomi bo'yicha qayta ol.
Shape gradient ranglarini skript o'rnata olmaydi: `ADBE Ramp` effektini ishlat.

### Blender (`.py`)

Blender 5.x da `action.fcurves` yo'q, egri chiziqlar channelbag ichida. Quyidagi funksiya ikkala API bilan ishlaydi:

```python
def iter_fcurves(id_block):
    """Obyekt, kamera yoki material animatsiyasidagi barcha F-Curve'lar."""
    action = id_block.animation_data.action
    if hasattr(action, "fcurves"):          # Blender 4.x
        yield from action.fcurves
        return
    for layer in action.layers:             # Blender 5.x
        for strip in layer.strips:
            for bag in strip.channelbags:
                yield from bag.fcurves


def ease_segment(fc, i, out_inf=0.15, in_inf=0.85):
    """i va i+1 kalitlar orasi: AE influence'iga mos (0..1), chekkalarda tezlik 0."""
    a, b = fc.keyframe_points[i], fc.keyframe_points[i + 1]
    span = b.co.x - a.co.x
    a.interpolation = "BEZIER"
    a.handle_right_type = b.handle_left_type = "FREE"
    a.handle_right = (a.co.x + span * out_inf, a.co.y)
    b.handle_left = (b.co.x - span * in_inf, b.co.y)
```

Barcha kalitlar qo'yilgach har segmentga `ease_segment`, oxirida bir marta `fc.update()` chaqir.
Kadr raqami: `round((soniya − klip_boshi) * fps) + scene.frame_start`, `klip_boshi` — sahnaning montajdagi boshlanishi. FPS va o'lcham AE kompozitsiyasi bilan bir xil bo'lsin.
Foydalanuvchining ochiq `.blend` faylidagi obyektlarni o'chirma, yangi sahna yarat.
Uslubning HEX ranglari o'zgarmasligi uchun `scene.view_settings.view_transform = "Standard"` qo'y.
EEVEE nomi versiyaga bog'liq (`BLENDER_EEVEE` yoki `BLENDER_EEVEE_NEXT`): mavjudini tanla.

**Blender → AE:** shaffof fonda (`film_transparent`) PNG ketma-ketligi: `render/sahna<N>/sahna<N>_####.png`, yo'l skriptga nisbatan.
`.py` to'liq renderni faqat `-- --render` bilan boshlaydi. `.jsx` shu papkani o'qiydi; fayllar hali yo'q bo'lsa,
vaqtincha belgi (placeholder) qo'yib, ogohlantiradi.

## 5. Topshirishdan oldin tekshiruv

- [ ] Har bir SRT qatori jadvalda va skriptda bor, vaqtlari mos
- [ ] Har bir plagin/addon 2-bo'limda topilgan ro'yxatda bor
- [ ] Ketma-ket sahnalar takrorlanmagan, uslub manbasi yozilgan
- [ ] Har bir harakat segmentiga egri chiziq berilgan; Linear/Hold faqat 4-bo'limda ruxsat etilgan joyda
- [ ] `.py` fonda sinalgan: `blender -b --python-exit-code 1 --python skript.py`; 3–5 kadr kichik
      o'lchamda render qilinib, ko'zdan kechirilgan
- [ ] `.jsx` AE'da ishga tushirilgan; imkon bo'lmasa, «AE'da sinalmagan» deb ochiq ayt

SRT yonidagi `<srt nomi>_montaj/` papkasiga topshiriladi: `reja.md`, `montaj.jsx`, kerak bo'lsa `sahna<N>.py`, ishlatilgan vositalar va almashtirilganlari ro'yxati.
