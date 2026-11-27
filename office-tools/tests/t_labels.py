import time
from pw import *
def go(pg, preset, layout, out, extra=None, qty=True):
    pg.select_option('#preset', preset); pg.select_option('#layout', layout)
    if extra: extra(pg)
    pg.wait_for_timeout(500)
    with pg.expect_download() as d: pg.click('#make')
    d.value.save_as(out); time.sleep(0.8)
with sync_playwright() as p:
    b=launch(p); ctx=b.new_context(accept_downloads=True); pg=ctx.new_page(); errs=[]
    pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None)
    pg.goto(url('Label_Maker_v1.0.html')); pg.wait_for_timeout(600)
    pg.locator('#dataFile input[type=file]').set_input_files('data/labels.xlsx'); pg.wait_for_timeout(600)
    print(pg.inner_text('#dataInfo')); print(pg.locator('#chips .chip').all_inner_texts())
    pg.fill('#ln1','{Serial}'); pg.fill('#ln2','{Description}'); pg.fill('#ln3','{Location}'); pg.fill('#codeVal','{Serial}')
    pg.select_option('#qtyCol', index=4)
    go(pg,'5160','text_bar','data/lab_5160_bar.pdf')
    print(pg.inner_text('#pageInfo')); print(pg.inner_text('#warnings')[:400])
    go(pg,'5163','qr_left','data/lab_5163_qr.pdf', lambda pg: pg.fill('#codeVal','https://example.com/asset/{Serial}?loc={Location}'))
    go(pg,'s_30252','text_bar','data/lab_single.pdf', lambda pg: pg.fill('#codeVal','{Serial}'))
    go(pg,'5160','bar','data/lab_barfull.pdf', lambda pg: (pg.fill('#codeVal','{Serial}'), pg.set_checked('#outlines',True), pg.fill('#startAt','5')))
    print('errors:', errs); b.close()
