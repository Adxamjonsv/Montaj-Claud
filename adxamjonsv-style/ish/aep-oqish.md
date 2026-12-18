# `.aep` loyihani o'qish — asosiy haqiqat manbai

Refrensning `.aep` fayli bo'lsa, videodan taxmin qilinmaydi: kalit, expression, effekt, maska, parent, matte va
shrift loyihadan o'qiladi. O'qish faqat o'qiydi, loyihani o'zgartirmaydi va saqlamaydi.

Holat: kod 2026-12-19 da yozildi, AE ulanmagan edi — **hali sinalmagan**. Birinchi ishlatishda natijani kichik
kompozitsiyada tekshir va bu qatorni yangila.

## Tartib
1. Egasidan so'ra: loyihani AE'da ochish kerakmi (ochiq loyiha yopiladi — saqlanmagan o'zgarish bo'lsa, avval so'ra).
2. Kompozitsiyalar ro'yxati, keyin kerakli kompozitsiyani quyidagi skript bilan o'qi (MCP, `execute_extend_script`).
3. Katta kompozitsiyada `MAKS` ni kamaytir yoki qatlamlarni bo'lib o'qi: javob juda uzun bo'lsa MCP uziladi.
4. Natijani `uslublar/<nom>/STYLE.md` ga usul sifatida yoz (qiymatlar bilan), matn/logotipni emas.

## Skript (ES3)
```jsx
var KOMP = "Main", MAKS = 400;          // kompozitsiya nomi; eng ko'p xususiyat yozuvi
var c = null, i, out = {qatlamlar: []}, sanoq = 0;
for (i = 1; i <= app.project.numItems; i++)
    if (app.project.item(i) instanceof CompItem && app.project.item(i).name === KOMP) c = app.project.item(i);
if (!c) return {xato: "komp topilmadi", kompozitsiyalar: (function () { var a = [];
    for (var k = 1; k <= app.project.numItems; k++) if (app.project.item(k) instanceof CompItem) a.push(app.project.item(k).name);
    return a; })()};
out.komp = {nom: c.name, w: c.width, h: c.height, fps: c.frameRate, dav: c.duration};

function qiymat(v) { return (v && v.text !== undefined) ? {matn: v.text, shrift: v.font, olcham: v.fontSize,
    rang: v.applyFill ? v.fillColor : null, kuzatuv: v.tracking, qator: v.leading} : v; }
function xususiyat(p, yol, natija) {
    if (sanoq >= MAKS) return;
    if (p.propertyType === PropertyType.PROPERTY) {
        var kalit = p.numKeys > 0, ifoda = p.canSetExpression && p.expressionEnabled;
        if (!kalit && !ifoda) return;
        var r = {yol: yol + p.name, mn: p.matchName};
        if (ifoda) r.ifoda = p.expression;
        if (kalit) { r.kalitlar = [];
            for (var k = 1; k <= p.numKeys; k++) {
                var e = {t: p.keyTime(k), v: qiymat(p.keyValue(k)),
                    kir: p.keyInInterpolationType(k), chiq: p.keyOutInterpolationType(k)};
                try { var a = p.keyInTemporalEase(k), b = p.keyOutTemporalEase(k);
                      e.kir_inf = a[0].influence; e.kir_tez = a[0].speed; e.chiq_inf = b[0].influence; e.chiq_tez = b[0].speed; } catch (x) {}
                r.kalitlar.push(e); } }
        natija.push(r); sanoq++;
    } else for (var j = 1; j <= p.numProperties; j++) xususiyat(p.property(j), yol + p.name + "/", natija);
}
for (i = 1; i <= c.numLayers; i++) {
    var L = c.layer(i), q = {n: i, nom: L.name, kirish: L.inPoint, chiqish: L.outPoint, start: L.startTime,
        parent: L.parent ? L.parent.name : null, d3: L.threeDLayer, rejim: L.blendingMode,
        matte: L.hasTrackMatte ? L.trackMatteType : null, manba: L.source ? L.source.name : null,
        tur: (L instanceof TextLayer) ? "matn" : ((L instanceof ShapeLayer) ? "shakl" : ((L instanceof CameraLayer) ? "kamera" : "boshqa")),
        effektlar: [], maskalar: 0, xususiyatlar: []};
    var ef = L.property("ADBE Effect Parade");
    if (ef) for (var f = 1; f <= ef.numProperties; f++) q.effektlar.push({nom: ef.property(f).name, mn: ef.property(f).matchName});
    var mk = L.property("ADBE Mask Parade"); if (mk) q.maskalar = mk.numProperties;
    if (L instanceof TextLayer) q.matn = qiymat(L.property("ADBE Text Properties").property("ADBE Text Document").value);
    for (var g = 1; g <= L.numProperties; g++) xususiyat(L.property(g), "", q.xususiyatlar);
    out.qatlamlar.push(q);
}
out.toliq = sanoq < MAKS;
return out;
```

## Talqin
- `mn` (matchName) effekt yoki plaginni aniq aytadi. `app.effects` da yo'q bo'lsa — plagin bu kompyuterda o'rnatilmagan:
  o'rnatilgan o'rinbosarni taklif qil, nomini egasiga ayt.
- Shrift `font` — PostScript nomi; o'rnatilganmi, `montaj-srt` 2-bo'limi bo'yicha tekshir.
- Kalitlardagi `chiq_inf`/`kir_inf` va tezlik — aynan takrorlash uchun; `egri.py` kerak emas.
- Expression bo'lsa, matnini o'qib tushuntir; uni kalitga aylantirma (wiggle, loopOut va h.k. o'zi ishlaydi).
