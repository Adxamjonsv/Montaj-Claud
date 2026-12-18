# O'rnatish

## O'rnatilgan (2026-12-19, egasi ruxsati bilan)
`C:/Users/qurbo/VideoMontaj/venv-tahlil` — alohida muhit, tizim Python'iga tegilmagan (~540 MB):
opencv-python 5.1, mediapipe 1.5, numpy 2.5, scipy 1.18.
```
C:/Users/qurbo/AppData/Local/Programs/Python/Python312/python -m venv C:/Users/qurbo/VideoMontaj/venv-tahlil
C:/Users/qurbo/VideoMontaj/venv-tahlil/Scripts/python -m pip install opencv-python mediapipe numpy scipy
```
O'chirish: papkani o'chirish kifoya. `harakat.py`, `odam.py` shu muhit Python'i bilan ishga tushiriladi.

## Hali yuklanmagan: MediaPipe modellari
MediaPipe paketi modelsiz keladi. Hozir `odam.py` OpenCV Haar (yuz) bilan ishlaydi; ko'krak chizig'i yuzdan taxmin.
Aniqroq yuz va haqiqiy tana nuqtalari uchun ikki fayl kerak (Google'ning rasmiy `storage.googleapis.com/mediapipe-models`):
- `blaze_face_short_range.tflite` (~0.2 MB) — yuz
- `pose_landmarker_lite.task` (~6 MB) — yelka, bel nuqtalari
Joyi: `C:/Users/qurbo/VideoMontaj/modellar/mediapipe/`. Fayllar bo'lsa `odam.py` ularni o'zi oladi (`manba: mediapipe`).
Yuklash egasining ruxsati bilan.

Robust Video Matting (odam maskasi) uchun mavjud `robust-video-matting` skilli ishlatiladi.
