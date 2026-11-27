"""Renders the label PDFs made by t_labels.py and scans them back.

Code 128 is decoded with dec128.py, which checks every bar pattern against the table inside ReportLab (an independent source)
and verifies the checksum.  QR codes are decoded with OpenCV.  Needs: pdftoppm (poppler), opencv-python, reportlab, numpy.
"""
import os, subprocess, sys
import cv2
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from dec128 import decode_image

def render(stem):
    subprocess.run(['pdftoppm', '-r', '300', '-png', f'data/{stem}.pdf', f'data/{stem}'], check=True)

fails = []
def check(name, cond):
    print(('PASS  ' if cond else 'FAIL  ') + name)
    if not cond: fails.append(name)

for s in ['lab_5160_bar', 'lab_5163_qr', 'lab_single', 'lab_barfull']: render(s)

want_bar = {'CBL-0001', 'CBL-0002', 'SN12345678', '0123456789'}
check('Code 128 on 5160 sheet decodes to the expected serials', decode_image('data/lab_5160_bar-1.png') >= want_bar)
check('Code 128 on the "barcode only" sheet (outlines, start at label 5) decodes', decode_image('data/lab_barfull-1.png') >= want_bar)
single = set()
for pg in range(1, 7):
    f = f'data/lab_single-{pg}.png'
    if os.path.exists(f): single |= decode_image(f)
check('Code 128 on single-label pages decodes', {'CBL-0001', 'CBL-0002', 'SN12345678', '0123456789'} <= single)

ok, info, _, _ = cv2.QRCodeDetector().detectAndDecodeMulti(cv2.imread('data/lab_5163_qr-1.png'))
want_qr = {f'https://example.com/asset/{s}?loc={l}' for s, l in [('CBL-0001', 'Rack 14 / U22'), ('CBL-0002', 'Rack 14 / U23'), ('SN12345678', 'Case 3'), ('0123456789', 'Truck 2'),
                                                              ('Very-long-asset-tag-ABCDEFGHIJ-0001', 'Warehouse north bay 4 shelf 12')]}
check('QR codes on the 5163 sheet decode to the expected URLs', ok and want_qr <= set(info))
sys.exit(1 if fails else 0)
