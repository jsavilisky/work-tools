"""Runs every smoke test in order.  Usage:  python3 run_all.py

These drive each program in headless Chrome with sample data (see gen_data.py) and print what they find; they are smoke tests, not
unit tests with assertions - read the output.  The one exception is t_labels_verify.py, which fails if a barcode/QR does not scan back.
Needs: python3, playwright (+ a Chrome/Chromium), openpyxl, reportlab, opencv-python, numpy, pypdf, poppler (pdftoppm).
"""
import os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
steps = ['gen_data.py', 't_listcompare.py', 't_audit.py', 't_cleanup.py', 't_cleanup2.py', 't_cleanup_split.py', 't_merge.py', 't_pdf.py', 't_progress_save.py', 't_refresh.py', 't_labels.py', 't_labels_verify.py', 't_label_plain.py', 't_timeavg.py', 't_round2.py']
bad = []
for s in steps:
    print('\n' + '=' * 20, s)
    r = subprocess.run([sys.executable, s])
    if r.returncode: bad.append(s)
print('\nDONE -', 'all steps ran' if not bad else 'problems in: ' + ', '.join(bad))
sys.exit(1 if bad else 0)
