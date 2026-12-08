"""Reads the three QR files back and checks they all give the app's fixed address.
Run from the repository folder:   python3 cable-scan-log/tests/t_qr.py
Needs OpenCV (cv2), numpy, and pdftoppm (poppler) for the PDF.  The SVG is drawn by ImageMagick when it is installed, else skipped."""
import os
import re
import shutil
import subprocess
import sys
import tempfile

import cv2
import numpy as np

sys.dont_write_bytecode = True  # importing make_qr should not leave a __pycache__ folder in the repository

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
QR = os.path.join(REPO, "cable-scan-log", "qr")
sys.path.insert(0, os.path.join(REPO, "tools"))
import make_qr  # noqa: E402

ADDRESS = make_qr.ADDRESS
det = cv2.QRCodeDetector()
fails = []


def read(img, what):
    text, _pts, _ = det.detectAndDecode(img)
    ok = text == ADDRESS
    print(("PASS " if ok else "FAIL ") + what + ("" if ok else "  got %r" % text))
    if not ok:
        fails.append(what)


tmp = tempfile.mkdtemp()
try:
    png = cv2.imread(os.path.join(QR, "Cable_Scan_Log_QR.png"), cv2.IMREAD_GRAYSCALE)
    read(png, "PNG")
    h, w = png.shape
    read(cv2.resize(png, (w // 4, h // 4), interpolation=cv2.INTER_AREA), "PNG at a quarter of its size")
    inv = png.copy()
    read(np.pad(inv, 60, constant_values=255), "PNG with extra white around it")

    if shutil.which("pdftoppm"):
        subprocess.check_call(["pdftoppm", "-r", "150", "-png", os.path.join(QR, "Cable_Scan_Log_QR_Sheet.pdf"), os.path.join(tmp, "sheet")])
        page = [f for f in os.listdir(tmp) if f.startswith("sheet")]
        assert len(page) == 1, "the sheet should be one page, got %s" % page
        read(cv2.imread(os.path.join(tmp, page[0]), cv2.IMREAD_GRAYSCALE), "PDF sheet, printed at 150 dpi (one page)")
        text = subprocess.check_output(["pdftotext", os.path.join(QR, "Cable_Scan_Log_QR_Sheet.pdf"), "-"]).decode("utf-8", "replace") if shutil.which("pdftotext") else ""
        if text:
            ok = ADDRESS in text.replace("\n", "")
            print(("PASS " if ok else "FAIL ") + "PDF shows the address as text under the code")
            if not ok:
                fails.append("pdf text")
    else:
        print("SKIP PDF (pdftoppm not installed)")

    conv = shutil.which("magick") or shutil.which("convert")
    if conv:
        out = os.path.join(tmp, "svg.png")
        cmd = ([conv] if os.path.basename(conv) == "magick" else [conv]) + ["-density", "100", "-background", "white", os.path.join(QR, "Cable_Scan_Log_QR.svg"), out]
        try:
            subprocess.check_call(cmd, stderr=subprocess.DEVNULL)
            read(cv2.imread(out, cv2.IMREAD_GRAYSCALE), "SVG drawn by ImageMagick")
        except subprocess.CalledProcessError:
            print("SKIP SVG (ImageMagick could not draw it)")
    else:
        print("SKIP SVG (ImageMagick not installed)")

    # the address in the files must be the address in the docs
    for rel in ("README.md", os.path.join("cable-scan-log", "README.md")):
        with open(os.path.join(REPO, rel), encoding="utf-8") as f:
            ok = ADDRESS in f.read()
        print(("PASS " if ok else "FAIL ") + rel + " shows the same address")
        if not ok:
            fails.append(rel)
finally:
    shutil.rmtree(tmp, ignore_errors=True)

if fails:
    print("\nFAILED:", fails)
    sys.exit(1)
print("\nALL QR TESTS PASSED")
