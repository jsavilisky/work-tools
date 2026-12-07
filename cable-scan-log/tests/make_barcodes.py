"""Make barcode test images (and a fake-camera video) for the Cable Scan Log Mobile camera tests.
Bar patterns come from ReportLab's own tables, so they are independent of the tables inside the app.
Run:  python3 make_barcodes.py [output folder]   (default: csl-barcodes in the temp folder)
Needs: numpy, Pillow, reportlab (and ffmpeg for the video).
"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image, ImageFilter
from reportlab.graphics.barcode import code128, code39

P128 = code128._patterns
P39 = code39._patterns


def widths128(segments):
    """segments: list of (set letter, text). Returns list of module widths (bar, space, bar, ...)."""
    start = {'A': 103, 'B': 104, 'C': 105}[segments[0][0]]
    codes = [start]
    cur = segments[0][0]
    for k, (cs, text) in enumerate(segments):
        if k and cs != cur:
            codes.append({'A': 101, 'B': 100, 'C': 99}[cs]); cur = cs
        if cs == 'C':
            assert len(text) % 2 == 0 and text.isdigit()
            codes += [int(text[i:i + 2]) for i in range(0, len(text), 2)]
        else:
            codes += [ord(c) - 32 for c in text]
    chk = (codes[0] + sum(c * i for i, c in enumerate(codes) if i)) % 103
    codes += [chk, 106]
    out = []
    for c in codes:
        out += [ord(ch.lower()) - 96 for ch in P128[c]]
    return out


def widths39(text, ratio=3.0):
    out = []
    for n, ch in enumerate('*' + text + '*'):
        if n:
            out.append(1)  # narrow inter-character gap
        for letter in P39[ch][0]:
            out.append(ratio if letter.isupper() else 1)
    return out


def render(widths, mod, W=1280, H=720, bar_h=0.30, cx=0.5, cy=0.5, angle=0, noise=0, blur=0,
           gradient=None, paper=236, ink=22, quiet=12):
    """Draw the barcode supersampled 4x, shrink, then rotate / light / blur / noise."""
    ss = 4
    total = (sum(widths) + 2 * quiet) * mod
    bw = int(round(total * ss)); bh = int(round(H * bar_h * ss))
    strip = np.full((bh, bw), paper, np.float32)
    x = quiet * mod
    for i, w in enumerate(widths):
        x2 = x + w * mod
        if i % 2 == 0:
            strip[:, int(round(x * ss)):int(round(x2 * ss))] = ink
        x = x2
    img = Image.fromarray(strip.astype(np.uint8)).resize((max(1, int(bw / ss)), max(1, int(bh / ss))), Image.LANCZOS)
    page = Image.new('L', (W, H), paper)
    page.paste(img, (int(W * cx - img.width / 2), int(H * cy - img.height / 2)))
    if angle:
        page = page.rotate(angle, resample=Image.BICUBIC, fillcolor=paper)
    a = np.asarray(page, np.float32)
    if gradient:
        g = np.linspace(gradient[0], gradient[1], W, dtype=np.float32)[None, :]
        a = a * g
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if blur:
        im = im.filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im, np.float32)
    if noise:
        rng = np.random.default_rng(7)
        a = a + rng.normal(0, noise, a.shape)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGB')


def fit(widths, frac, W=1280):
    return frac * W / (sum(widths) + 24)


def main(out):
    os.makedirs(out, exist_ok=True)
    cases = []

    def add(name, text, img):
        img.save(os.path.join(out, name + '.png'))
        cases.append({'name': name, 'expect': text})

    w = widths128([('B', 'CBL-0001')]);              add('c128_cbl', 'CBL-0001', render(w, 3))
    w = widths128([('B', 'SN12345678')]);            add('c128_sn_noise', 'SN12345678', render(w, 2.5, noise=8))
    w = widths128([('C', '0123456789')]);            add('c128_numeric', '0123456789', render(w, 3))
    w = widths128([('B', 'AB'), ('C', '12345678'), ('B', 'CD')]); add('c128_mixed', 'AB12345678CD', render(w, 3))
    w = widths128([('B', 'abc-123_xyz')]);           add('c128_lower', 'abc-123_xyz', render(w, 3))
    w = widths128([('B', 'LONGSERIALNUMBER0123456789')]); add('c128_long', 'LONGSERIALNUMBER0123456789', render(w, fit(w, 0.92)))
    w = widths39('CBL-0001');                        add('c39_cbl', 'CBL-0001', render(w, 3))
    w = widths39('SN-100', 2.2);                     add('c39_ratio22', 'SN-100', render(w, 3))
    w = widths39('A1B2C3D4E5');                      add('c39_noise', 'A1B2C3D4E5', render(w, 2.5, noise=9))
    w = widths128([('B', 'CBL-0001')]);              add('rot_8', 'CBL-0001', render(w, 3, angle=8))
    w = widths128([('B', 'SN12345678')]);            add('rot_m12', 'SN12345678', render(w, 2.6, angle=-12))
    w = widths128([('B', 'CBL-0001')]);              add('rot_180', 'CBL-0001', render(w, 3, angle=180))
    w = widths128([('B', 'CBL-0001')]);              add('rot_90', 'CBL-0001', render(w, 3, angle=90))
    w = widths128([('B', 'CBL-0001')]);              add('rot_270', 'CBL-0001', render(w, 3, angle=270))
    w = widths128([('B', 'CBL-0001')]);              add('light_gradient', 'CBL-0001', render(w, 3, gradient=(0.42, 1.0)))
    w = widths128([('B', 'SN12345678')]);            add('blur_noise', 'SN12345678', render(w, 2.6, blur=1.1, noise=10))
    w = widths128([('B', 'CBL-0001')]);              add('low_contrast', 'CBL-0001', render(w, 3, paper=190, ink=120, noise=4))
    w = widths128([('B', 'CBL-0001')]);              add('small_1_8px', 'CBL-0001', render(w, 1.8))
    w = widths128([('B', 'CBL-0001')]);              add('off_center', 'CBL-0001', render(w, 3, cy=0.42, cx=0.45))
    w = widths39('SN-100');                          add('c39_rot_6', 'SN-100', render(w, 3, angle=6, noise=6))
    # negatives
    rng = np.random.default_rng(3)
    add('neg_blank', None, Image.new('RGB', (1280, 720), (236, 236, 236)))
    add('neg_noise', None, Image.fromarray(np.clip(rng.normal(128, 40, (720, 1280, 3)), 0, 255).astype(np.uint8)))
    stripes = [int(rng.integers(1, 5)) for _ in range(120)]
    add('neg_random_bars', None, render(stripes, 3))
    # broken: Code 128 with the checksum bar pattern swapped -> must NOT decode
    w = widths128([('B', 'CBL-0001')])
    good = list(w); bad = list(w)
    k = len(bad) - 7 - 6  # first element of the checksum symbol
    chk = (104 + sum((ord(c) - 32) * (i + 1) for i, c in enumerate('CBL-0001'))) % 103
    chk_pat = [ord(c.lower()) - 96 for c in P128[(chk + 1) % 103]]  # a valid-looking symbol, but the wrong one
    bad[k:k + 6] = chk_pat
    add('neg_bad_checksum', None, render(bad, 3))
    json.dump(cases, open(os.path.join(out, 'cases.json'), 'w'), indent=1)

    # fake camera clip: 640x480, 15 fps. Four labels shown one after another with a blank gap between,
    # the first label held for the whole time so the app has to take it only once.
    seq = [('CBL-0001', widths128([('B', 'CBL-0001')])), ('SN-100', widths39('SN-100')),
           ('1500', widths128([('C', '1500')])), ('12', widths128([('C', '12')]))]
    fr = os.path.join(out, 'frames'); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    n = 0

    def put(img, count):
        nonlocal n
        for _ in range(count):
            img.save(os.path.join(fr, 'f%04d.png' % n)); n += 1
    blank = Image.new('RGB', (640, 480), (236, 236, 236))
    put(blank, 45)  # 3 s warm-up
    for text, w in seq:
        img = render(w, min(3.0, 0.6 * 640 / (sum(w) + 24)), W=640, H=480, bar_h=0.34, noise=5)
        put(img, 30)   # 2 s in view
        put(blank, 20)  # 1.3 s looking away
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '15', '-i', os.path.join(fr, 'f%04d.png'),
                    '-pix_fmt', 'yuv420p', os.path.join(out, 'labels.y4m')], check=True)
    print('wrote', len(cases), 'images and labels.y4m (%d frames)' % n)


if __name__ == '__main__':
    import tempfile
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(tempfile.gettempdir(), 'csl-barcodes'))
