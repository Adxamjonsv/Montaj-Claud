# O'rnatish

## O'rnatilgan (2026-12-19, egasi ruxsati bilan)
`C:/Users/qurbo/VideoMontaj/venv-tahlil` — alohida muhit, tizim Python'iga tegilmagan (~540 MB):
opencv-python 5.1, mediapipe 1.5, numpy 2.5, scipy 1.18.
```
C:/Users/qurbo/AppData/Local/Programs/Python/Python312/python -m venv C:/Users/qurbo/VideoMontaj/venv-tahlil
C:/Users/qurbo/VideoMontaj/venv-tahlil/Scripts/python -m pip install opencv-python mediapipe numpy scipy
```
O'chirish: papkani o'chirish kifoya. `harakat.py`, `odam.py` shu muhit Python'i bilan ishga tushiriladi.

## MediaPipe modellari (2026-12-19 yuklangan, egasi ruxsati bilan)
`C:/Users/qurbo/VideoMontaj/modellar/mediapipe/`, manba: `storage.googleapis.com/mediapipe-models` (rasmiy):
- `blaze_face_short_range.tflite` (230 KB, sha256 `b4578f35…0152f`) — yuz. Yaqin masofa modeli: butun bo'y
  ko'ringan kadrda yuzning ~40 foizini o'tkazib yubordi, shuning uchun bosh tana nuqtalaridan ham olinadi.
- `pose_landmarker_lite.task` (5.8 MB, sha256 `59929e1d…0d574a`) — yelka, bel, yuz nuqtalari; ko'krak chizig'i shundan.
Fayllar bo'lmasa `odam.py` OpenCV Haar'ga qaytadi (`manba` maydoni qaysi biri ishlaganini aytadi).

Robust Video Matting (odam maskasi) uchun mavjud `robust-video-matting` skilli ishlatiladi.
