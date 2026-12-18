# Egasining doimiy qoidalari

Har montajda bajariladi. Uslub pasporti bilan zid kelsa, shu fayl ustun.

## Matn
- Spikerli kadrda matn yuzga tushmaydi, ko'krakdan pastda turadi. (2026-12-17: «text odamni yuzida bulmasin kukrakdan pastda bulsin»)
- SRT matni ekranda to'liq ko'rinadi. SRT'da yo'q matn qo'shilmaydi.
- Ekrandagi yozuv SRT'dagi so'zdan farq qilishi kerak bo'lsa (brend nomi kabi), egasi aytganini yoz. Loyihaga xos yozuvlar `loyihalar/<loyiha>.md` da.

## Sahna
- Odamning yuzi va tashqi ko'rinishi egasi aniq so'ramaguncha o'zgartirilmaydi (filtr, retush, shakl).
- Videoning oxirida 3D uycha kerak emas. (2026-12-17: «oxiridagi uycha kerak emas 3d»)
- Har yangi variant butunlay boshqa g'oya bo'lsin, refrenslardan olinib, lekin ko'chirilmasdan, moslab. (2026-12-17)

## Ish tartibi
- Javob o'zbek tilida, qisqa.
- Har variant alohida kompozitsiya va alohida `.aep` fayl (`<Loyiha>_vN/`). Avvalgi variantlar fayli o'zgartirilmaydi.
- Render egasi so'ramaguncha qilinmaydi: egasi avval o'zi ko'radi. (2026-12-17: «Avval o'zim ko'raman»)
- Egasi «refrenslarni o'rganib, srazi qil» desa, reja tasdig'ini kutmasdan yig'iladi.
- Montaj After Effects / Blender ichida MCP orqali qilinadi, montaj uchun alohida `.jsx` / `.py` fayl yaratilmaydi.
  Tahlil vositalari (`vositalar/*.py`) bundan mustasno: ular montaj emas, o'lchov. (2026-12-19, kuchaytirish so'rovi)
- Asl loyiha va yakuniy render ustidan yozilmaydi. Qoralama render faqat vaqtinchalik papkaga. Yakuniy render egasining ruxsati bilan.
- Commit va push faqat egasi aniq ruxsat berganda. (2026-12-19: «Commit and push changes only if explicitly authorized»)
- Katta o'rnatish (paket, model, muhit) faqat reja ko'rsatilib, ruxsat olingach.
