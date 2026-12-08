r"""Make the QR code for the phone app's fixed address.  Version 1.0

Run from the repository folder:  py tools\make_qr.py        (needs the reportlab and Pillow packages)
Change ADDRESS below only if the app's web address changes, then run it again and commit the new files.

Writes to cable-scan-log/qr/:
  Cable_Scan_Log_QR.png          the code, large and sharp, to put in an email, a slide or a sign
  Cable_Scan_Log_QR.svg          the same as a vector picture (prints sharp at any size)
  Cable_Scan_Log_QR_Sheet.pdf    one printable page: the code, the address and how to add the app to the Home screen

If OpenCV (cv2) is installed it also reads the PNG back, and a rough copy of it, and stops if the address does not come back exactly.
"""
import os
import sys

from reportlab.graphics.barcode import qrencoder
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

ADDRESS = "https://jsavilisky.github.io/work-tools/cable-scan-log/programs/mobile/"
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "cable-scan-log", "qr")
QUIET = 4      # blank border, in modules (the QR standard asks for 4)
PIXELS = 24    # PNG pixels per module


def matrix(text):
    """The QR code as a list of rows of True (dark) / False. Error correction Q (about 25% of the code can be damaged)."""
    qr = qrencoder.QRCode(None, qrencoder.QRErrorCorrectLevel.Q)
    qr.addData(text)
    qr.make()
    n = qr.getModuleCount()
    return [[bool(qr.isDark(r, c)) for c in range(n)] for r in range(n)]


def write_png(m, path):
    from PIL import Image
    n = len(m)
    size = (n + 2 * QUIET) * PIXELS
    img = Image.new("L", (size, size), 255)
    px = img.load()
    for r in range(n):
        for c in range(n):
            if m[r][c]:
                x0, y0 = (c + QUIET) * PIXELS, (r + QUIET) * PIXELS
                for y in range(y0, y0 + PIXELS):
                    for x in range(x0, x0 + PIXELS):
                        px[x, y] = 0
    img.convert("1").save(path, optimize=True)


def write_svg(m, path):
    n = len(m)
    total = n + 2 * QUIET
    parts = []
    for r in range(n):
        c = 0
        while c < n:
            if m[r][c]:
                start = c
                while c < n and m[r][c]:
                    c += 1
                parts.append("M%d %dh%dv1h-%dz" % (start + QUIET, r + QUIET, c - start, c - start))
            else:
                c += 1
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" shape-rendering="crispEdges">'
           '<title>QR code: %s</title><rect width="%d" height="%d" fill="#fff"/><path d="%s" fill="#000"/></svg>\n'
           % (total, total, total * 10, total * 10, ADDRESS, total, total, "".join(parts)))
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg)


def write_sheet(m, path):
    """One US-letter page. The code is drawn as squares, not a picture, so it stays sharp in any viewer or printer."""
    w, h = letter
    c = canvas.Canvas(path, pagesize=letter)
    c.setTitle("Cable Scan Log - QR code and how to add it to your phone")
    c.setAuthor("Cable Scan Log")
    c.setFont("Helvetica-Bold", 30)
    c.drawCentredString(w / 2, h - 0.95 * inch, "Cable Scan Log")
    c.setFont("Helvetica", 15)
    c.drawCentredString(w / 2, h - 1.35 * inch, "Point your phone's camera at this code")
    n = len(m)
    side = 4.6 * inch
    cell = side / (n + 2 * QUIET)
    x0 = (w - side) / 2
    y0 = h - 1.6 * inch - side
    c.setFillColorRGB(1, 1, 1)
    c.rect(x0, y0, side, side, stroke=0, fill=1)
    c.setFillColorRGB(0, 0, 0)
    for r in range(n):
        col = 0
        while col < n:
            if m[r][col]:
                start = col
                while col < n and m[r][col]:
                    col += 1
                c.rect(x0 + (start + QUIET) * cell, y0 + side - (r + QUIET + 1) * cell, (col - start) * cell, cell, stroke=0, fill=1)
            else:
                col += 1
    y = y0 - 0.32 * inch
    c.setFont("Helvetica", 9)
    for line in simpleSplit(ADDRESS, "Helvetica", 9, w - 2 * inch):
        c.drawCentredString(w / 2, y, line)
        y -= 12
    y -= 0.22 * inch
    left = 1.05 * inch
    width = w - 2 * left

    def block(title, lines, y):
        c.setFont("Helvetica-Bold", 13)
        c.drawString(left, y, title)
        y -= 17
        c.setFont("Helvetica", 11.5)
        for text in lines:
            wrapped = simpleSplit(text, "Helvetica", 11.5, width - 16)
            for k, ln in enumerate(wrapped):
                c.drawString(left + (0 if k == 0 else 16), y, ln)
                y -= 14.5
        return y - 7

    y = block("iPhone or iPad", [
        "1.  Open the Camera app, point it at the code, and tap the link that appears. It opens in Safari.",
        "2.  Tap the Share button, then Add to Home Screen.",
        "3.  Open Cable Scan Log from your Home screen. Enter your name once. In Settings, type the email address to send to."], y)
    y = block("Android", [
        "1.  Point the camera at the code and tap the link. It opens in Chrome.",
        "2.  Tap the three dots menu, then Install app (or Add to Home screen).",
        "3.  Open Cable Scan Log from your Home screen. Enter your name once. In Settings, type the email address to send to."], y)
    c.setFont("Helvetica-Oblique", 10.5)
    note = ("Do this before your first scan, and open the app once with a signal so it works with no signal afterwards. "
            "This address does not change when the app is updated, so you will not need a new code.")
    for ln in simpleSplit(note, "Helvetica-Oblique", 10.5, width):
        c.drawString(left, y, ln)
        y -= 13.5
    c.showPage()
    c.save()


def check_png(path):
    """Read the code back with OpenCV, as printed and as a poor copy (small, blurred, tilted, noisy). Returns a message, or stops."""
    try:
        import cv2
        import numpy as np
    except ImportError:
        return "not read back (OpenCV is not installed)"
    det = cv2.QRCodeDetector()
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    text, _pts, _ = det.detectAndDecode(img)
    if text != ADDRESS:
        sys.exit("The PNG did not read back as the address (got %r)" % text)
    small = cv2.resize(img, (330, 330), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (3, 3), 0)
    rot = cv2.getRotationMatrix2D((165, 165), 12, 0.8)
    rough = cv2.warpAffine(small, rot, (330, 330), borderValue=255)
    rng = np.random.default_rng(1)
    rough = np.clip(rough.astype(np.int16) + rng.normal(0, 12, rough.shape), 0, 255).astype(np.uint8)
    text2, _pts, _ = det.detectAndDecode(rough)
    if text2 != ADDRESS:
        sys.exit("A rough copy of the PNG did not read back (got %r)" % text2)
    return "read back exactly, also from a small, blurred, tilted, noisy copy"


def main():
    m = matrix(ADDRESS)
    os.makedirs(OUT, exist_ok=True)
    png = os.path.join(OUT, "Cable_Scan_Log_QR.png")
    write_png(m, png)
    write_svg(m, os.path.join(OUT, "Cable_Scan_Log_QR.svg"))
    write_sheet(m, os.path.join(OUT, "Cable_Scan_Log_QR_Sheet.pdf"))
    print("QR code for", ADDRESS)
    print("  %d x %d modules, written to %s" % (len(m), len(m), OUT))
    print("  " + check_png(png))


if __name__ == "__main__":
    main()
