"""Checks for the Refresh button in the five office programs (always the newest build).
List Compare: each tab has its own Refresh and resets only itself, and asks before it stops a running job.
The other four have one screen: Refresh starts the program over (and asks first if it is working).
Run:  python3 t_refresh.py   (after gen_data.py has made data/ and t_progress_save.py has made data/ids_big.xlsx)"""
import os, sys
from pw import *
fails = []
def check(name, ok, extra=''):
    print(('PASS ' if ok else 'FAIL ') + name + ((' | ' + str(extra)[:500]) if (extra and not ok) else ''))
    if not ok: fails.append(name)
if not os.path.exists('data/ids_big.xlsx'):
    import openpyxl
    wb = openpyxl.Workbook(write_only=True); ws = wb.create_sheet('Data'); ws.append(['ID', 'Note'])
    for i in range(1, 150001): ws.append([f'CBL-{i:06d}', ''])
    wb.save('data/ids_big.xlsx')
with sync_playwright() as p:
    b = launch(p); ctx = b.new_context(accept_downloads=True); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)

    # ---------------- List Compare
    pg.goto(url('List_Compare.html'))
    heads = pg.eval_on_selector_all('.tt-panelhead h2', 'a=>a.map(x=>x.textContent)')
    check('List Compare: both tabs have a title and a Refresh button', heads == ['Compare two lists', 'Check a folder against a list'] and pg.locator('.tt-refresh').count() == 2, heads)
    pg.fill('#srcA textarea', 'a\nb\nc'); pg.fill('#srcB textarea', 'b\nc\nd'); pg.click('#run'); pg.wait_for_timeout(500)
    check('Lists: compared, results are showing', pg.is_visible('#resCard'))
    pg.get_by_role('button', name='Check a folder against a list (Expected vs Actual)').click()
    pg.fill('#aOutName', 'Mine.xlsx')
    pg.get_by_role('button', name='Compare two lists').first.click()
    pg.click('#tabLists .tt-refresh'); pg.wait_for_timeout(300)
    check('Lists after Refresh: both boxes empty and results hidden', pg.input_value('#srcA textarea') == '' and pg.input_value('#srcB textarea') == '' and not pg.is_visible('#resCard'))
    check('Lists after Refresh: still works (compare again)', (pg.fill('#srcA textarea', 'x\ny') or pg.fill('#srcB textarea', 'y') or pg.click('#run') or True) and (pg.wait_for_timeout(400) or pg.is_visible('#resCard')))
    pg.get_by_role('button', name='Check a folder against a list (Expected vs Actual)').click()
    check('Audit (the other tab) was not touched by the Lists Refresh', pg.input_value('#aOutName') == 'Mine.xlsx', pg.input_value('#aOutName'))
    # a working Audit asks first
    pg.locator('#srcList input[type=file]').set_input_files('data/ids_big.xlsx'); pg.wait_for_timeout(2500)
    pg.locator('#folderSlot input[type=file]').set_input_files('data/folder'); pg.wait_for_timeout(300)
    pg.click('#aRun'); pg.wait_for_selector('#prog .pg:not([hidden])')
    pg.click('#tabAudit .tt-refresh'); pg.wait_for_selector('.tt-ask')
    check('Audit: Refresh while it runs asks first', 'Stop' in pg.inner_text('.tt-ask h3'))
    pg.keyboard.press('Escape'); pg.wait_for_timeout(300)
    check('Esc closes the question; the job keeps going', not pg.query_selector('.tt-ask') and pg.is_visible('#prog .pg'))
    pg.click('#tabAudit .tt-refresh'); pg.wait_for_selector('.tt-ask'); pg.click('.tt-ask .o')
    pg.wait_for_function("()=>!document.querySelector('.tt-ask')"); pg.wait_for_timeout(500)
    check('Stop and refresh: the progress bar is gone, the tab is back to its start', not pg.is_visible('#prog .pg') and pg.input_value('#aOutName') == 'Mine.xlsx' and not pg.is_visible('#aResCard'))   # a remembered file name is a setting: Refresh keeps it
    pg.wait_for_timeout(1500)
    check('Stop and refresh: it stayed stopped (no results appeared later)', not pg.is_visible('#aResCard') and not pg.is_visible('#prog .pg'))
    pg.get_by_role('button', name='Compare two lists').first.click()
    check('Lists (the other tab) kept its results through the Audit refresh', pg.input_value('#srcA textarea') == 'x\ny' and pg.is_visible('#resCard'))

    # ---------------- the four one-screen programs
    for name, title in [('Excel_Cleanup', 'Clean up a sheet'), ('Workbook_Merge_and_Split', 'Merge or split workbooks'), ('PDF_Merge_and_Split', 'Merge or split PDFs'), ('Label_Maker', 'Make labels')]:
        pg2 = ctx.new_page(); e2 = []; pg2.on('pageerror', lambda e: e2.append(str(e))); pg2.goto(url(name + '.html')); pg2.wait_for_timeout(400)
        check(f'{name}: screen title "{title}" and one Refresh button', pg2.inner_text('#ttHead h2') == title and pg2.locator('.tt-refresh').count() == 1)
        pg2.evaluate('window.__m=1'); pg2.click('.tt-refresh'); pg2.wait_for_timeout(500)
        check(f'{name}: idle Refresh starts the program over, with no question', pg2.evaluate('window.__m') is None and not pg2.query_selector('.tt-ask'))
        pg2.evaluate("()=>{const p=Progress.all[0];p.el.hidden=false;p.stopBtn.addEventListener('click',()=>setTimeout(()=>p.el.hidden=true,100));window.__m=1}")
        pg2.click('.tt-refresh'); pg2.wait_for_selector('.tt-ask'); pg2.click('.tt-ask .c'); pg2.wait_for_timeout(200)
        check(f'{name}: Refresh while working asks; Cancel keeps everything', pg2.evaluate('window.__m') == 1)
        pg2.click('.tt-refresh'); pg2.wait_for_selector('.tt-ask'); pg2.click('.tt-ask .o'); pg2.wait_for_timeout(1200)
        check(f'{name}: Stop and refresh starts the program over', pg2.evaluate('window.__m') is None and not pg2.query_selector('.tt-ask'))
        check(f'{name}: no page errors', not e2, e2); pg2.close()
    check('no page errors', not errs, errs); b.close()
print('\nFAILED: ' + ', '.join(fails) if fails else '\nALL PASSED'); sys.exit(1 if fails else 0)
