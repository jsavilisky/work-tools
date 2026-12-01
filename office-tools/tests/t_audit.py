import time, openpyxl
from pw import *
def run(pg, **o):
    for k,v in o.items():
        el=pg.locator('#'+k)
        if k in ('lookIn','matchType'): el.select_option(v)
        elif k=='reqTypes': el.fill(v)
        else:
            if el.is_checked()!=v: el.click()
with sync_playwright() as p:
    b=launch(p); ctx=b.new_context(accept_downloads=True); pg=ctx.new_page()
    errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(url('List_Compare_v2.0.html'))
    pg.get_by_role('button', name='Check a folder against a list (Expected vs Actual)').click()  # second tab
    pg.locator('#srcList input[type=file]').set_input_files('data/clean.xlsx'); pg.wait_for_timeout(500)
    pg.locator('#folderSlot input[type=file]').set_input_files('data/folder'); pg.wait_for_timeout(300)
    print(pg.inner_text('#folderInfo'))
    for label,opts in [('whole/file, pdf required',dict(reqTypes='pdf',oMulti=True)),('whole/path',dict(lookIn='path')),('contains',dict(lookIn='file',matchType='contains')),('equals',dict(matchType='equals')),('starts',dict(matchType='starts'))]:
        run(pg, **opts); pg.click('#aRun'); pg.wait_for_timeout(600)
        print('==',label); print(pg.locator('#aStats').inner_text().replace('\n',' '))
        pg.locator('#aRtabs button',has_text='OK (').first.click()
        print('OK rows:', [r.split('\t')[:5] for r in pg.locator('#aResTable tbody tr').all_inner_texts()][:8])
    # final: download from whole/path with pdf required
    run(pg, matchType='whole', lookIn='path', reqTypes='pdf'); pg.click('#aRun'); pg.wait_for_timeout(600)
    pg.locator('#aRtabs button',has_text='Unmatched').click(); print('unmatched:', pg.locator('#aResTable tbody tr').all_inner_texts())
    with pg.expect_download() as d1: pg.click('#aDlBtn')
    d1.value.save_as('data/out_audit.xlsx'); time.sleep(1.2); print('errors:', errs); b.close()
wb=openpyxl.load_workbook('data/out_audit.xlsx')
for ws in wb: print(ws.title, ws.max_row, [[c.value for c in r] for r in ws.iter_rows(max_row=4)][:4])
