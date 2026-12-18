# Texnik saboqlar (After Effects, MCP orqali)

Har yozuv: belgi → sabab → yechim.

## Qatlam va bog'lash
- **Bog'langan qatlam ekrandan qochib ketdi.** `setParentWithJump` qiymatni o'zgartirmaydi, faqat bog'laydi: bolaning
  joyi endi ota qatlamga nisbatan o'qiladi. → Bog'lashdan oldin bolaning joyini `bola − ota` qilib ber yoki joyni
  bog'lagandan keyin nisbiy qiymat bilan qo'y.
- **3D kapsula ichidagi matn va belgi xira / orqada qoldi.** 3D qatlamlar chuqurlik bo'yicha saralanadi, z ni surish
  yomonlashtiradi. → Kapsula, belgi va matnni bitta precomp qil (ichida 2D), faqat precomp qatlami 3D bo'lsin.

## Kalit kadrlar
- `setSpatialTangentsAtKey` 3 elementli massiv talab qiladi (`[0,0,0]`), 2D qatlamda ham.
- Kamera yoki dunyo nullining kalitlarini ko'p o'zgartirganda indekslar suriladi: kalitlarni o'chirib, butun ro'yxatni
  qaytadan qo'y va har segmentga ease ber.

## Matn
- Yangi matn qatlami AE panelidagi oxirgi shrift va CAPS sozlamasini oladi: har doim `TextDocument` ni to'liq
  qayta yoz (`resetCharStyle`, shrift, o'lcham, rang), keyin kengligini o'lchab kichraytir.

## Kadr tekshirish
- `comp.saveFrameToPng` asinxron: chaqiruvdan keyin ~35 s kutib, keyin PNG larni o'qi. Ko'p kadrni bitta varaqqa yig'ib ko'r.

## Ovoz
- Effektning zarbasi harakatning eng tez nuqtasiga tushsin: faylning eng baland nuqtasini topib, `startTime` ni shunga
  qarab hisobla. Aralashmani oldindan hisoblab, umumiy balandlik ≈ −14 LUFS, cho'qqi −1 dBFS dan past bo'lsin.
