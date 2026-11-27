import time, openpyxl, zipfile
from pw import *
with sync_playwright() as p:
    b=launch(p); ctx=b.new_context(accept_downloads=True); pg=ctx.new_page()
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(url('Workbook_Merge_and_Split_v1.0.html'))
    pg.locator('#mDropFiles input[type=file]').set_input_files(['data/m1.xlsx','data/m2.xlsx','data/m3.xlsx','data/m4.csv','data/bad.xlsx'])
    pg.wait_for_timeout(300); print(pg.inner_text('#mCount'))
    pg.click('#mRun'); pg.wait_for_timeout(800)
    print(pg.locator('#mStats').inner_text().replace('\n',' '))
    print(pg.locator('#mTable tbody tr').all_inner_texts())
    with pg.expect_download() as d: pg.click('#mDl')
    d.value.save_as('data/out_merge.xlsx'); time.sleep(0.8)
    # split
    pg.get_by_role('button',name='Split a workbook').click()
    pg.locator('#sSrc input[type=file]').set_input_files('data/out_merge.xlsx'); pg.wait_for_timeout(500)
    pg.locator('#sSrc select').nth(1).select_option(index=2)  # column C? headers: Source file(A), Source sheet(B), Cable(C), Tech(D)...
    print('split col options:', pg.locator('#sSrc select').nth(1).inner_text().replace('\n',' | '))
    pg.locator('#sSrc input.letter').fill('D'); pg.wait_for_timeout(200)
    pg.click('#sRun'); pg.wait_for_timeout(800)
    print(pg.locator('#sStats').inner_text().replace('\n',' ')); print(pg.locator('#sTable tbody tr').all_inner_texts())
    with pg.expect_download() as d: pg.click('#sDl')
    d.value.save_as('data/out_split.zip'); time.sleep(0.8)
    # by N rows to sheets
    pg.check('#sByN'); pg.fill('#sN','4'); pg.select_option('#sOutMode','sheets'); pg.click('#sRun'); pg.wait_for_timeout(800)
    with pg.expect_download() as d: pg.click('#sDl')
    d.value.save_as('data/out_split_sheets.xlsx'); time.sleep(0.5)
    print('errors:', errs); b.close()
wb=openpyxl.load_workbook('data/out_merge.xlsx')
for ws in wb:
    print(ws.title, ws.max_row, ws.max_column)
    for r in ws.iter_rows(values_only=True): print('  ',r)
z=zipfile.ZipFile('data/out_split.zip'); print(z.namelist())
wb=openpyxl.load_workbook('data/out_split_sheets.xlsx'); print([ (ws.title, ws.max_row) for ws in wb])
