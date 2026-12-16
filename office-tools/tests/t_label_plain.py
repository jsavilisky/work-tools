"""Label Maker 1.2+ - the "Plain paper" sheet (Letter, you pick labels across and down).
Made-up data only (data/labels.xlsx comes from gen_data.py).  Reads the PDFs back with pypdf and checks page size, the cut-line
rectangles (exact positions), the number of labels on each page, and the start-on-label setting."""
import re, sys, time
from pw import *
from pypdf import PdfReader

fails = []
def check(name, cond, info=''):
    print(('PASS  ' if cond else 'FAIL  ') + name + (('   [' + str(info) + ']') if (info != '' and not cond) else ''))
    if not cond: fails.append(name)

def rects(page, op='S'):
    """rectangles drawn on the page: pdf-lib writes each one as  q .. 1 0 0 1 X Y cm .. 0 0 m 0 H l W H l W 0 l h  S (outline) or f (solid, e.g. barcode bars).
    -> list of (x, y, w, h) in PDF points, y from the bottom; op 'S' = outlines, 'f' = filled"""
    data = page.get_contents().get_data().decode('latin-1'); out = []
    for blk in re.split(r'\bq\n', data):
        m = re.search(r'1 0 0 1 (-?[\d.]+) (-?[\d.]+) cm', blk); l = re.search(r'0 0 m\s+(?:\S+ \S+ l\s+){1}(-?[\d.]+) (-?[\d.]+) l', blk)
        if m and l and re.search(r'\bh\s+' + op + r'\b', blk): out.append((round(float(m.group(1)), 2), round(float(m.group(2)), 2), round(float(l.group(1)), 2), round(float(l.group(2)), 2)))
    return out

def make(pg, out):
    with pg.expect_download() as d: pg.click('#make')
    d.value.save_as(out); time.sleep(0.6)

with sync_playwright() as p:
    b = launch(p); ctx = b.new_context(accept_downloads=True); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(url('Label_Maker_v1.5.html')); pg.wait_for_timeout(700)
    check('Label Maker is version 1.5', 'v1.5' in pg.inner_text('body') or '1.5' in pg.title(), pg.title())
    opts = pg.locator('#preset option').all_inner_texts()
    check('"Plain paper" is in the sheet list', any(o.startswith('Plain paper') for o in opts), opts)
    check('the older sheets are all still there', sum(1 for o in opts if o.startswith('Avery')) == 6 and sum(1 for o in opts if o.startswith('Single label')) == 3 and any(o.startswith('Custom') for o in opts), opts)
    check('outline box starts unticked for a normal sheet', not pg.is_checked('#outlines'))
    check('plain-paper box is hidden for a normal sheet', not pg.is_visible('#plainBox'))

    pg.select_option('#preset', 'plain'); pg.wait_for_timeout(400)
    check('choosing plain paper shows the across/down box', pg.is_visible('#plainBox') and not pg.is_visible('#customBox'))
    check('outlines tick themselves for plain paper', pg.is_checked('#outlines'))
    info = pg.inner_text('#plainInfo')
    check('default (2 across, 5 down, 0.25 in) says each label is 4" x 2.1", 10 per page', '4" wide x 2.1" tall' in info and '10 per page' in info, info)
    check('the page line says 10 per page', '10 per page' in pg.inner_text('#pageInfo'), pg.inner_text('#pageInfo'))

    pg.fill('#p_cols', '3'); pg.fill('#p_rows', '4'); pg.fill('#p_margin', '0.5'); pg.wait_for_timeout(500)
    info = pg.inner_text('#plainInfo')
    check('3 across x 4 down with a 0.5 in edge -> 2.5" x 2.5", 12 per page', '2.5" wide x 2.5" tall' in info and '12 per page' in info, info)

    pg.locator('#dataFile input[type=file]').set_input_files('data/labels.xlsx'); pg.wait_for_timeout(700)
    pg.fill('#ln1', '{Serial}'); pg.fill('#ln2', ''); pg.fill('#ln3', ''); pg.select_option('#layout', 'text'); pg.fill('#qtyN', '7'); pg.wait_for_timeout(500)
    check('35 labels on 3 pages (12 per page)', 'Page 1 of 3' in pg.inner_text('#pageInfo') and '35 label' in pg.inner_text('#pageInfo'), pg.inner_text('#pageInfo'))
    make(pg, 'data/lab_plain_3x4.pdf')
    r = PdfReader('data/lab_plain_3x4.pdf')
    check('PDF has 3 pages', len(r.pages) == 3, len(r.pages))
    check('every page is Letter, upright (612 x 792 pt)', all(abs(float(q.mediabox.width) - 612) < .01 and abs(float(q.mediabox.height) - 792) < .01 for q in r.pages))
    want = sorted((36 + c * 180, 792 - 36 - 180 - rr * 180, 180, 180) for rr in range(4) for c in range(3))
    got = sorted(rects(r.pages[0]))
    check('page 1 has the 12 cut-line boxes exactly where they should be (0.5 in edge, 2.5" x 2.5")', got == want, (got[:3], want[:3]))
    t = [q.extract_text() for q in r.pages]
    check('page 1 holds 12 labels, page 2 holds 12, page 3 holds 11', [len(re.findall(r'CBL-000\d|SN12345678|0123456789|Very-long', x)) for x in t] == [12, 12, 11], [len(re.findall(r'CBL-000\d|SN12345678|0123456789|Very-long', x)) for x in t])
    check('7 copies of the first serial are on page 1', len(re.findall('CBL-0001', t[0])) == 7)
    check('the Letter outline is not printed beyond the labels (12 boxes on a full page, 11 labels but 12 boxes on the last)', len(rects(r.pages[2])) == 12, len(rects(r.pages[2])))

    # start on label 5
    pg.fill('#startAt', '5'); pg.wait_for_timeout(400); make(pg, 'data/lab_plain_start5.pdf')
    r2 = PdfReader('data/lab_plain_start5.pdf'); t2 = r2.pages[0].extract_text()
    check('start on label 5 leaves the first 4 slots empty (8 labels on page 1, 39 slots = 4 pages)', len(re.findall(r'CBL-000\d|SN12345678|0123456789|Very-long', t2)) == 8 and len(r2.pages) == 4, len(r2.pages))
    pg.fill('#startAt', '1')

    # no outlines when the person unticks it
    pg.uncheck('#outlines'); pg.wait_for_timeout(300); make(pg, 'data/lab_plain_noline.pdf')
    r3 = PdfReader('data/lab_plain_noline.pdf')
    check('unticking the outline box prints no boxes', len(rects(r3.pages[0])) == 0, rects(r3.pages[0])[:2])
    pg.select_option('#preset', '5160'); pg.wait_for_timeout(300)
    check('the person\'s own choice (no outlines) is kept when the sheet changes', not pg.is_checked('#outlines'))
    pg.select_option('#preset', 'plain'); pg.wait_for_timeout(300)
    check('...and when going back to plain paper', not pg.is_checked('#outlines'))
    pg.check('#outlines')

    # two copies on one barcode label sheet still works with a real code
    pg.select_option('#layout', 'text_bar'); pg.fill('#codeVal', '{Serial}'); pg.fill('#p_cols', '2'); pg.fill('#p_rows', '6'); pg.fill('#qtyN', '1'); pg.wait_for_timeout(500)
    make(pg, 'data/lab_plain_bar.pdf')
    r4 = PdfReader('data/lab_plain_bar.pdf'); q = r4.pages[0]
    check('2 x 6 with barcodes: 1 page, Letter', len(r4.pages) == 1 and abs(float(q.mediabox.height) - 792) < .01)
    check('barcode bars are drawn (many solid boxes) and the 12 outlines are there', len(rects(q, 'f')) > 40 and len(rects(q)) == 12, (len(rects(q, 'f')), len(rects(q))))

    # bad numbers
    pg.fill('#p_cols', '40'); pg.wait_for_timeout(400)
    check('too many across gives a clear message', 'across' in pg.inner_text('#plainInfo') and 'must be' in pg.inner_text('#plainInfo'), pg.inner_text('#plainInfo'))
    check('...and the preview says so too', 'Plain paper' in pg.inner_text('#preview') or 'across' in pg.inner_text('#preview'), pg.inner_text('#preview')[:100])
    pg.fill('#p_cols', '2'); pg.fill('#p_margin', '4'); pg.wait_for_timeout(400)
    check('a 4 inch edge is refused', 'between 0 and 2' in pg.inner_text('#plainInfo'), pg.inner_text('#plainInfo'))
    pg.fill('#p_margin', '2'); pg.fill('#p_cols', '12'); pg.fill('#p_rows', '30'); pg.wait_for_timeout(400)
    check('12 x 30 on one page makes labels too small and says so', 'smaller than' in pg.inner_text('#plainInfo'), pg.inner_text('#plainInfo'))

    # custom starts from the plain-paper numbers
    pg.fill('#p_cols', '3'); pg.fill('#p_rows', '4'); pg.fill('#p_margin', '0.5'); pg.wait_for_timeout(300)
    pg.select_option('#preset', 'custom'); pg.wait_for_timeout(300)
    v = {k: pg.input_value('#c_' + k) for k in ['cols', 'rows', 'lw', 'lh', 'ml', 'mt']}
    check('"Custom" starts from the plain-paper numbers (3 x 4, 2.5 in, 0.5 in edge)', v['cols'] == '3' and v['rows'] == '4' and float(v['lw']) == 2.5 and float(v['lh']) == 2.5 and float(v['ml']) == 0.5, v)
    check('plain box is hidden again and the custom box is showing', not pg.is_visible('#plainBox') and pg.is_visible('#customBox'))
    check('no script errors', not errs, errs)
    b.close()
sys.exit(1 if fails else 0)
