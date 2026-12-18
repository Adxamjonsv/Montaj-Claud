---
name: montaj-srt
description: Use when the user gives an .srt subtitle file and wants a motion-graphics edit, a scene plan, or scenes built from it live in After Effects or Blender over MCP. Triggers - "srt bo'yicha montaj", "srt dan sahna rejasi", "subtitrga animatsiya qil", "AE'da yig'", "Blender'da sahna qil".
---

# SRT bo'yicha montaj (After Effects + Blender)

SRT vaqti, ma'nosi va ritmi sahnani belgilaydi. Montaj ochiq turgan After Effects va Blender ichida, MCP orqali,
faqat shu kompyuterda bor vositalar bilan yig'iladi.

Tartib: **ulanish → SRT tahlili → vositalar → uslub miksi → sahna rejasi → TASDIQ → MCP orqali yig'ish → tekshiruv.**

## 0. Faqat MCP

| Dastur | Asbob | Ulanish tekshiruvi |
|---|---|---|
| After Effects | `adobe-aftereffects` → `execute_extend_script` | `return app.version;` |
| Blender | `Blender` → `execute_blender_code` | `result = {"v": bpy.app.version_string}` |

- `.jsx` yoki `.py` fayl **yaratilmaydi**: kod to'g'ridan-to'g'ri MCP chaqiruvida yuboriladi. Foydalanuvchidan skript ishga
  tushirish so'ralmaydi.
- Tasdiqdan oldin faqat o'qiydigan so'rovlar yuboriladi. Reja tasdiqlangach, undagi hamma amal qayta so'ramasdan bajariladi.
- Reja yozishdan oldin kerakli dasturlarning ulanishini tekshir (Blender faqat 3D sahna bo'lsa). Yig'ish oldidan takrorla.
- Ulanish yo'q bo'lsa, rejani ko'rsat, lekin yig'ishni boshlama va fayl yozishga o'tma. Nimani yoqish kerakligini ayt:
  - AE: dastur ochiq, `node proxy.js` (`adb-proxy-socket`) ishlayapti, **AfterEffects MCP Agent** paneli **Connected**.
  - Blender: dastur ochiq, MCP addoni yoqilgan va serveri ishga tushirilgan (`localhost:9876`).
- Chaqiruv timeout bersa, u baribir bajarilgan bo'lishi mumkin: qaytarishdan oldin kompozitsiya yoki sahna holatini o'qi.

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

Natija — har bir SRT qatori kirgan jadval. Uni foydalanuvchiga ko'rsat va **tasdig'ini kut**
(rejasiz qilishni aytgan yoki oldindan rozilik bergan bo'lsa, to'xtamay davom et):

| SRT № | Vaqt | Matn | Ma'no / kayfiyat | Ritm | Sahna va harakat | AE / Blender | Vosita | Saund | Uslub manbai |
|---|---|---|---|---|---|---|---|---|---|

Matnni SRT'dan aynan ko'chir. To'liq matn ekranda ko'rinadi, uslub pasporti talab qilsa ham
SRT'da yo'q matn qo'shilmaydi. Imlo xatosini ko'rsang, o'zing tuzatma, jadval ostida ayt.
Blender faqat haqiqiy 3D kerak bo'lgan sahnaga; qolgani AE'da.

Jadval ostida yoz: kompozitsiya nomi, o'lchami va FPS, fon musiqasi, Blender sahnalari qaysi papkaga render qilinishi.
Tasdiq shularni ham qamrab oladi. Rejada yo'q narsa (loyihani saqlash, yakuniy eksport, mavjud qatlamni o'chirish) alohida so'raladi.

## 2. Mavjud vositalarni tekshirish

1. Loyihadagi `local_machine.md` ni o'qi (bo'lsa).
2. U yo'q, eskirgan yoki to'liq bo'lmasa, papkalarni tekshir:

| Dastur | Windows | macOS |
|---|---|---|
| AE plaginlari | `C:/Program Files/Adobe/Adobe After Effects */Support Files/Plug-ins` | `/Applications/Adobe After Effects */Plug-ins` |
| Umumiy plaginlar | `C:/Program Files/Adobe/Common/Plug-ins/7.0/MediaCore` | `/Library/Application Support/Adobe/Common/Plug-ins/7.0/MediaCore` |
| Blender addonlari | `%APPDATA%/Blender Foundation/Blender/<versiya>/{scripts/addons,extensions}` | `~/Library/Application Support/Blender/<versiya>/{scripts/addons,extensions}` |

Blender'da yoqilgan addonlar: `result = {"addons": sorted(bpy.context.preferences.addons.keys())}`.

**Shriftlar:** uslubdagi shrift o'rnatilganini tekshir (Windows: `C:/Windows/Fonts` va
`%LOCALAPPDATA%/Microsoft/Windows/Fonts`; macOS: `/Library/Fonts`, `~/Library/Fonts`). Yo'q bo'lsa, o'rnatilganlardan eng
yaqinini tanla va foydalanuvchiga ayt. AE'da shriftning PostScript nomi yoziladi.

Papkadagi fayl nomi effektning `matchName`'i emas. Uchinchi tomon effektining nomini `app.effects` ro'yxatidan
(`displayName`, `matchName`) MCP orqali ol.
AE'ning o'z effektlari uchun `matchName` ni bevosita yoz (`ADBE Gaussian Blur 2`).

Faqat topilgan vositalar ishlatiladi. Kerakli plagin yo'q bo'lsa, o'rnatilgan effekt bilan qil
(masalan, Deep Glow yo'q → `ADBE Glo2`) va buni foydalanuvchiga ayt. Litsenziya yoki ishga tushishni papka isbotlamaydi.

## 3. Uslub miksi

Avval `adxamjonsv-style` skillining fayllarini o'qi: `QOIDALAR.md` (egasining doimiy talablari, ular uslubdan ustun),
`NATIJALAR.md` (qaysi variant yoqqan) va `TEXNIK.md` (AE'da uchragan xatolar va yechimlari). Keyin uslublarni o'qi:
`~/.claude/skills/adxamjonsv-style/uslublar/*/STYLE.md`, so'ng `~/VideoMontaj/styles/*/STYLE.md`. Bir xil nomli uslub
bo'lsa, `adxamjonsv-style` dagisi ishlatiladi. `NATIJALAR.md` da yoqqan deb yozilgan uslubga ustunlik ber.

Egasi ish davomida «o'rgan», yangi refrens yoki fikr bersa, `adxamjonsv-style` skilli bo'yicha yozib qo'y.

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

### After Effects (`execute_extend_script`)

ExtendScript ES3: `var` va oddiy `function`; `let`, `const`, `=>`, template string yo'q. Natija `return` bilan qaytadi.
Chaqiruvlar orasida funksiyalar saqlanmaydi: keraklisini har chaqiruv boshiga qo'sh.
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

// O'rnatilgan effektni ko'rinadigan nomi bo'yicha topadi; yo'q bo'lsa null. Natijani tekshirib ol
function findEffect(namePart) {
    for (var i = 0; i < app.effects.length; i++) {
        if (app.effects[i].displayName.toLowerCase().indexOf(namePart.toLowerCase()) !== -1)
            return app.effects[i].matchName;
    }
    return null;
}
```

Barcha kalitlarni qo'yib bo'lgach `easeSegment` chaqir: yangi kalit indekslarni suradi.
Har chaqiruv bitta mantiqiy qadam, o'z `app.beginUndoGroup()` / `app.endUndoGroup()` juftligi bilan. Yangi kompozitsiya yarat,
mavjudini o'zgartirma. Kompozitsiya va qatlamlarga aniq nom ber (`S01_matn`, `SFX_whoosh`), keyingi chaqiruvda shu nom bilan top.
SRT vaqtlari rejadan olinadi, `inPoint` / `outPoint` shundan hisoblansin (o'tish uchun pauzaga cho'ziladi).
Ichma-ich ternary'ni qavsga ol: `a ? x : (b ? y : z)`, ExtendScript qavssizini noto'g'ri hisoblaydi.
Kompozitsiyaning `bgColor` foni renderga tushmaydi: har doim alohida `FON` qatlamini qo'sh.
Shape guruhiga yangi element qo'shilsa, oldin olingan havolalar eskiradi: ularni nomi bo'yicha qayta ol.
Shape gradient ranglarini skript o'rnata olmaydi: `ADBE Ramp` effektini ishlat.

Matn faqat `setText` bilan qo'yiladi: yangi matn qatlami AE panelidagi oxirgi shrift va CAPS sozlamasini oladi.
`maxWidth` = (kompozitsiya kengligi − 2 × chet) / kameraning eng katta yaqinlashtirishi. Masalan 1080 da, kamera 1.25× yaqinlashsa: 960 / 1.25.

```jsx
// font: PostScript nomi. Matn maxWidth'dan keng bo'lsa, o'lchami kichraytiriladi
function setText(layer, text, font, size, rgb, maxWidth) {
    var p = layer.property("ADBE Text Properties").property("ADBE Text Document"), d = p.value, w;
    d.resetCharStyle();
    d.text = text;
    d.font = font;
    d.fontSize = size;
    d.applyFill = true;
    d.fillColor = rgb;
    d.applyStroke = false;
    d.justification = ParagraphJustification.CENTER_JUSTIFY;
    p.setValue(d);
    w = layer.sourceRectAtTime(layer.inPoint, false).width;
    if (w > maxWidth) {
        d = p.value;
        d.fontSize = Math.floor(size * maxWidth / w);
        p.setValue(d);
    }
}
```

### Blender (`execute_blender_code`)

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

## 5. MCP orqali yig'ish tartibi

Har qadamdan keyin natijani o'qib tekshir, keyin davom et:

1. **AE:** yangi kompozitsiya (o'lcham, FPS, davomiylik rejadan) va `FON` qatlami.
2. **Blender** (3D sahna bo'lsa): yangi sahna, obyektlar, material, yorug'lik, kamera harakati, egri chiziqlar. 3–5 kadrni kichik
   o'lchamda render qilib ko'r, keyin rejadagi papkaga shaffof (`film_transparent`) PNG ketma-ketlik chiqar:
   `sahna<N>/sahna<N>_####.png`. Timeout bo'lmasligi uchun kadrlarni bo'lib-bo'lib render qil.
3. **AE:** PNG ketma-ketlikni import qilib (`ImportOptions.sequence = true`, `mainSource.conformFrameRate = fps`) joyiga qo'y.
4. **AE:** har sahna uchun matn va qatlamlar, effekt/plaginlar, kalit kadrlar, so'ng `easeSegment`.
5. **AE:** kamera harakati: kamera qatlami yoki null rig, qatlamlar `threeDLayer = true`.
6. **AE:** saundlar.

### Saundlar

Faqat lokal kutubxonadan: `~/VideoMontaj/assets/ovoz/royxat.json` (effektlar, `qachon` maydoni qaysi harakatga mosligini aytadi) va
`~/VideoMontaj/assets/musiqa/royxat.json` (fon musiqasi). Boshqa joy `local_machine.md` da yozilgan bo'lsa, o'shani ol.
Mos saund topilmasa, ayt; internetdan yuklama.

- Har asosiy kirish, o'tish va urg'uga bitta effekt. Zarbasi harakatning eng tez nuqtasiga tushsin.
- Bir saundni ketma-ket ikki marta ishlatma; `zarba` kabi kuchlilari videoda 1–2 marta.
- Boshlang'ich balandlik: effektlar −14…−8 dB, fon musiqasi taxminan −26 dB, oxirgi 1.2 soniyada so'nadi.

```jsx
// path: to'liq yo'l, "/" bilan. db: balandlik. Qayta chaqirilsa, fayl ikkinchi marta import qilinmaydi
function addSound(comp, path, atTime, db, layerName) {
    var file = new File(path), item = null, i, it;
    if (!file.exists) throw new Error("Saund topilmadi: " + path);
    for (i = 1; i <= app.project.numItems; i++) {
        it = app.project.item(i);
        if (it instanceof FootageItem && it.file && it.file.fsName === file.fsName) { item = it; break; }
    }
    if (!item) item = app.project.importFile(new ImportOptions(file));
    var layer = comp.layers.add(item);
    layer.name = layerName;
    layer.startTime = atTime;
    layer.property("ADBE Audio Group").property("ADBE Audio Levels").setValue([db, db]);
    return layer;
}
```

## 6. Topshirishdan oldin tekshiruv

- [ ] Har bir SRT qatori jadvalda va kompozitsiyada bor, vaqtlari mos (qatlamlarni MCP orqali qayta o'qib solishtir)
- [ ] Har bir plagin/addon 2-bo'limda topilgan ro'yxatda bor
- [ ] Ketma-ket sahnalar takrorlanmagan, uslub manbasi yozilgan
- [ ] Har bir harakat segmentiga egri chiziq berilgan; Linear/Hold faqat 4-bo'limda ruxsat etilgan joyda
- [ ] Har sahna o'rtasidan kadr ko'rilgan: AE'da `comp.saveFrameToPng(vaqt, new File(yo'l))` vaqtinchalik papkaga, Blender'da kichik
      render. Kesilgan matn, bo'sh joy, ustma-ust tushish yo'q
- [ ] Saundlar vaqti va balandligi rejadagidek
- [ ] `.jsx` / `.py` fayl yaratilmagan

Yakunda foydalanuvchiga ayt: qaysi kompozitsiya va sahnalar yaratildi, qaysi vosita va saundlar ishlatildi, nima almashtirildi,
nima tekshirilmay qoldi. Loyihani saqlash va yakuniy renderni o'zing boshlama, so'ra.
