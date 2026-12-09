import sys, time, openpyxl
from pw import *
with sync_playwright() as p:
    b=launch(p); ctx=b.new_context(accept_downloads=True); pg=ctx.new_page()
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(url('List_Compare_v2.1.html'))
    # List A from file (Serial col A, header on)
    srcA=pg.locator('#srcA')
    srcA.locator('input[type=file]').set_input_files('data/A.xlsx')
    pg.wait_for_timeout(500)
    # switch tab to file for A
    srcA.get_by_role('button',name='From an Excel / CSV file').click()
    # recheck: file loaded before tab switch -- loaded anyway
    pg.locator('#srcB').get_by_role('button',name='From an Excel / CSV file').click()
    pg.locator('#srcB input[type=file]').nth(0).set_input_files('data/B.csv')
    pg.wait_for_timeout(500)
    print('A info:', srcA.locator('.muted').first.inner_text())
    pg.click('#oSeps'); pg.click('#oZeros')
    pg.click('#run'); pg.wait_for_timeout(500)
    print('stats:', pg.locator('#stats').inner_text().replace('\n',' | '))
    for t in ['Only in A','Only in B','In both','Duplicates in A','Duplicates in B']:
        pg.locator('#rtabs button', has_text=t).click()
        print(t, '=>', pg.locator('#resTable tbody tr').all_inner_texts())
    with pg.expect_download() as d1:
        pg.click('#dlBtn')
    dl=d1.value; dl.save_as('data/out_listcompare.xlsx'); print('dl:', dl.suggested_filename)
    time.sleep(1.2)
    print('errors:', errs)
    b.close()
wb=openpyxl.load_workbook('data/out_listcompare.xlsx')
for ws in wb: print(ws.title, [[c.value for c in r] for r in ws.iter_rows(max_row=6)])
