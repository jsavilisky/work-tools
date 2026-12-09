import time, openpyxl
from pw import *
with sync_playwright() as p:
    b=launch(p); ctx=b.new_context(accept_downloads=True); pg=ctx.new_page()
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(url('Excel_Cleanup_v1.1.html'))
    pg.locator('#loadSlot input[type=file]').set_input_files('data/clean.xlsx'); pg.wait_for_timeout(600)
    print(pg.inner_text('#loadInfo'), '|', pg.inner_text('#sheetList').replace('\n',' '))
    pg.select_option('#opCase','title'); pg.check('#opNum'); pg.check('#opBlankRows'); pg.check('#opDedup'); pg.fill('#dupCols','A')
    pg.check('#opFind'); pg.fill('#findTxt','note => Note\nextra =>')
    pg.check('#opPad'); pg.fill('#padN','8')
    pg.check('#opSplit'); pg.fill('#splitCol','C'); pg.select_option('#splitDelim',','); 
    pg.check('#opCombine'); pg.fill('#combCols','A, B'); pg.fill('#combSep',' | ')
    pg.click('#run'); pg.wait_for_timeout(800)
    print(pg.locator('#stats').inner_text().replace('\n',' '))
    print(pg.locator('#chgTable tbody tr').all_inner_texts()[:6])
    with pg.expect_download() as d1: pg.click('#dlBtn')
    d1.value.save_as('data/out_cleanup.xlsx'); 
    with pg.expect_download() as d2: pass
    print('errors:', errs); b.close()
