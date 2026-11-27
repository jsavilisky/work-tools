import time, openpyxl
from pw import *
with sync_playwright() as p:
    b=launch(p); ctx=b.new_context(accept_downloads=True); pg=ctx.new_page(); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(url('Excel_Cleanup_v1.0.html'))
    pg.locator('#loadSlot input[type=file]').set_input_files('data/A.xlsx'); pg.wait_for_timeout(500)
    pg.locator('#sheetList input').nth(1).uncheck()
    pg.check('#opNum'); pg.check('#numZeros')
    pg.click('#run'); pg.wait_for_timeout(500)
    print(pg.locator('#stats').inner_text().replace('\n',' '))
    with pg.expect_download() as d: pg.click('#dlBtn')
    d.value.save_as('data/out_cleanup2.xlsx'); time.sleep(0.8)
    pg.select_option('#outFmt','csv')
    with pg.expect_download() as d: pg.click('#dlBtn')
    d.value.save_as('data/out_cleanup2.csv'); time.sleep(0.8)
    print(errs); b.close()
wb=openpyxl.load_workbook('data/out_cleanup2.xlsx')
for ws in wb:
    print(ws.title)
    for r in ws.iter_rows():
        print('  ',[(c.value, c.number_format) if c.is_date else c.value for c in r])
print(open('data/out_cleanup2.csv',encoding='utf-8-sig').read())
