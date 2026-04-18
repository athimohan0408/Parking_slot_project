import cv2
import re
import easyocr

# =========================
# INITIALIZE OCR (STABLE)
# =========================
import torch
reader = easyocr.Reader(
    ['en'],
    gpu=torch.cuda.is_available()
)

ALLOWED_CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"


# =========================
# PREPROCESS PLATE IMAGE
# =========================
def preprocess_plate(plate_img):
    gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)

    # Noise reduction
    gray = cv2.bilateralFilter(gray, 11, 17, 17)

    # Improve contrast
    gray = cv2.equalizeHist(gray)

    # Adaptive threshold
    thresh = cv2.adaptiveThreshold(
        gray,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,
        2
    )

    # Upscale for OCR
    thresh = cv2.resize(
        thresh, None, fx=2.0, fy=2.0, interpolation=cv2.INTER_CUBIC
    )

    return thresh


# =========================
# CLEAN OCR OUTPUT
# =========================
def clean_plate(text):
    text = text.upper()
    return re.sub(rf"[^{ALLOWED_CHARS}]", "", text)


# =========================
# READ LICENSE PLATE
# =========================
def read_license_plate(plate_img):
    results = reader.readtext(
        plate_img,
        allowlist=ALLOWED_CHARS,
        detail=1,
        paragraph=False
    )

    best_text = None
    best_conf = 0.0

    for _, text, conf in results:
        text = clean_plate(text)

        if len(text) < 6:
            continue

        if conf > best_conf:
            best_text = text
            best_conf = conf

    if best_conf < 0.5:
        return None, best_conf

    return best_text, best_conf
