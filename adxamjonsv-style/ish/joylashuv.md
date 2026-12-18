# Joylashuv tekshiruvi: matn yuzda emas, xavfsiz zonada, ustma-ust emas, o'qiladi

Ikki qism: AE matn qutilarini beradi (MCP), `odam.py joy` kadrdagi yuz/tana bilan solishtiradi.
Tekshiruv har sahna o'rtasida va har matn kirib bo'lgan paytda qilinadi.

Holat: Python qismi (`odam.py joy`) 2026-12-19 da sinalgan; AE skripti AE ulanmagan paytda yozilgan — **hali sinalmagan**.

## 1. AE: matn qutilari va kadr (ES3, MCP orqali)
2D qatlamlar uchun parent zanjiri bo'yicha hisoblaydi (anchor → masshtab → burilish → pozitsiya). 3D qatlam yoki
kamera bo'lsa, quti taxminiy — shu qatlamni kadrda ko'z bilan tekshir (`d3: true` belgilanadi).
```jsx
var KOMP = "Boshpana_7_v6", T = 2.0, PNG = "C:/Users/qurbo/AppData/Local/Temp/adxamjonsv/joy/kadr.png";
var c = null, i; for (i = 1; i <= app.project.numItems; i++)
    if (app.project.item(i) instanceof CompItem && app.project.item(i).name === KOMP) c = app.project.item(i);
if (!c) return {xato: "komp topilmadi"};
function tr(L, p) {   // qatlam nuqtasini kompozitsiya nuqtasiga
    while (L) { var g = L.property("ADBE Transform Group"),
        a = g.property("ADBE Anchor Point").valueAtTime(T, false), s = g.property("ADBE Scale").valueAtTime(T, false),
        r = g.property("ADBE Rotate Z").valueAtTime(T, false) * Math.PI / 180,
        pos = g.property("ADBE Position").valueAtTime(T, false),
        x = (p[0] - a[0]) * s[0] / 100, y = (p[1] - a[1]) * s[1] / 100;
        p = [x * Math.cos(r) - y * Math.sin(r) + pos[0], x * Math.sin(r) + y * Math.cos(r) + pos[1]];
        L = L.parent; }
    return p; }
function shaffof(L) { var o = 1; while (L) { o *= L.property("ADBE Transform Group").property("ADBE Opacity").valueAtTime(T, false) / 100; L = L.parent; } return o; }
var out = {komp: KOMP, t: T, w: c.width, h: c.height, kadr: PNG, qutilar: []};
for (i = 1; i <= c.numLayers; i++) { var L = c.layer(i);
    if (!(L instanceof TextLayer) || !L.enabled || T < L.inPoint || T >= L.outPoint) continue;
    var o = shaffof(L); if (o < 0.05) continue;
    var b = L.sourceRectAtTime(T, false), k = [[b.left, b.top], [b.left + b.width, b.top], [b.left, b.top + b.height], [b.left + b.width, b.top + b.height]],
        x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9, j, q;
    for (j = 0; j < 4; j++) { q = tr(L, k[j]); x0 = Math.min(x0, q[0]); y0 = Math.min(y0, q[1]); x1 = Math.max(x1, q[0]); y1 = Math.max(y1, q[1]); }
    var d = L.property("ADBE Text Properties").property("ADBE Text Document").valueAtTime(T, false),
        sk = L.property("ADBE Transform Group").property("ADBE Scale").valueAtTime(T, false)[1] / 100, P = L.parent;
    while (P) { sk *= P.property("ADBE Transform Group").property("ADBE Scale").valueAtTime(T, false)[1] / 100; P = P.parent; }
    out.qutilar.push({nom: L.name, x: x0, y: y0, w: x1 - x0, h: y1 - y0, shrift_px: d.fontSize * sk,
        rang: d.applyFill ? d.fillColor : null, shaffoflik: o, d3: L.threeDLayer}); }
var f = new Folder(new File(PNG).parent.fsName); if (!f.exists) f.create();
c.saveFrameToPng(T, new File(PNG));   // asinxron: ~35 s kutib, keyin faylni o'qi (TEXNIK.md)
return out;
```
Natijani `qutilar.json` ga yoz (Write bilan, JSON sifatida).

## 2. Tekshiruv
```
C:/Users/qurbo/VideoMontaj/venv-tahlil/Scripts/python vositalar/odam.py joy KADR.png --qutilar qutilar.json
```
Kadr kompozitsiya o'lchamidan boshqacha bo'lsa, qutilar avtomatik masshtablanadi (`w`, `h` JSON'da).
Topadi: matn yuzda (jiddiy), matn bosh/yelka ustida (ko'krakdan yuqori — QOIDALAR bo'yicha jiddiy),
xavfsiz zonadan chiqqan, ikki matn ustma-ust, shrift 9:16 telefonda kichik, fon bilan kontrast past.
`belgi.png` — yuz, tana va qutilar chizilgan kadr: Read bilan ko'r.

## Chegaralar (taxminiy, egasi aytsa o'zgartiriladi)
- Xavfsiz zona 1080x1920 da: tepa 220 px, past 380 px, yonlar 60 px (Reels/TikTok interfeysi). `--zona` bilan o'zgaradi.
- Eng kichik shrift: 1080 kenglikda 42 px. Kontrast: WCAG nisbati ≥ 3 (katta matn).
- Bosh hududi ikki manbadan: yuz detektori va tana modelining yuz nuqtalari. Ko'krak chizig'i yelka–bel orasining
  30% pastida (bel ko'rinmasa yelka kengligidan). Boshpana manbasida 26/26 kadrda topildi (2026-12-19).
- Hech narsa topilmasa — bu «odam yo'q» emas (orqasi o'girilgan, kesilgan, xira): kadrni ko'z bilan tekshir.
