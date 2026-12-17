"""Round 4: Excel Cleanup - Find and replace by pattern (simple # and @ patterns, Advanced options, regular expressions).  All data is made up."""
import csv, io, os, sys
from pw import *

fails = []
def check(name, cond, info=''):
    print(('PASS  ' if cond else 'FAIL  ') + name + (('   [' + str(info) + ']') if (info != '' and not cond) else ''))
    if not cond: fails.append(name)

D = 'data'; os.makedirs(D, exist_ok=True)
SRC = D + '/pattern_in.csv'
ROWS = [['Cable', 'Note'], ['R131C0026', 'first'], ['r132c0027', 'lower case'], ['R133C0028_test', 'inside longer text'], ['R134C00299', 'stuck to a 5th digit'], ['ZR135C0030', 'stuck to a letter'],
        ['SN-AB1234', 'dash'], ['Cost #5', 'real hash'], ['R12C0026', 'too short'], ['none here', 'no match']]
with open(SRC, 'w', newline='', encoding='utf-8') as f: csv.writer(f).writerows(ROWS)

def cleaned(pg, rules, case=False, adv=False, whole=False, rx=False):
    pg.goto(url('Excel_Cleanup_v1.8.html')); pg.wait_for_timeout(300)
    pg.locator('#loadSlot input[type=file]').set_input_files(SRC); pg.wait_for_timeout(500)
    pg.uncheck('#opOdd'); pg.uncheck('#opTrim')
    pg.check('#opPat'); pg.fill('#patTxt', rules)
    if case: pg.check('#patCase')
    if adv:
        pg.check('#patAdv')
        if whole: pg.check('#patWhole')
        if rx: pg.check('#patRx')
    pg.click('#run'); pg.wait_for_timeout(600)
    if pg.locator('#errbar').is_visible(): return None, pg.inner_text('#errbar')
    pg.select_option('#outFmt', 'csv')
    with pg.expect_download() as d: pg.click('#dlBtn')
    path = D + '/pattern_out.csv'; d.value.save_as(path); pg.wait_for_timeout(500)
    return list(csv.reader(open(path, encoding='utf-8-sig', newline=''))), ''

with sync_playwright() as p:
    b = launch(p); ctx = b.new_context(accept_downloads=True, viewport={'width': 1300, 'height': 900}); pg = ctx.new_page()
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' and '404' not in m.text else None)
    pg.on('dialog', lambda d: d.accept())

    # ---- the section opens like Find and replace does, and it is off by default
    pg.goto(url('Excel_Cleanup_v1.8.html')); pg.wait_for_timeout(300)
    check('the pattern section is closed to start with', pg.locator('#patBox').is_hidden() and not pg.locator('#opPat').is_checked())
    pg.check('#opPat'); check('ticking "Find and replace by pattern" opens the section', pg.locator('#patBox').is_visible())
    check('the instructions sit above the rules box and show the example', pg.locator('#patHelp').is_visible() and 'R###C#### => R###-C####' in pg.inner_text('#patHelp')
          and pg.evaluate("document.querySelector('#patHelp').getBoundingClientRect().bottom <= document.querySelector('#patTxt').getBoundingClientRect().top"))
    check('the Advanced options are hidden until ticked, with the legend inside', pg.locator('#patAdvBox').is_hidden() and pg.locator('#patLegend').is_hidden())
    pg.check('#patAdv'); check('ticking Advanced options opens them', pg.locator('#patAdvBox').is_visible() and pg.locator('#patLegend').is_visible() and pg.locator('#patWhole').is_visible() and pg.locator('#patRx').is_visible())
    lg = pg.inner_text('#patLegend')
    check('the legend lists the simple commands', all(x in lg for x in ('any one digit', 'any one letter', 'any amount of text')), lg[:200])
    check('the legend lists the regular expression commands', all(x in lg for x in ('\\d', '[A-Z]', '{3}', '$1', 'start and the end')), lg[:300])
    
    # ---- the example from the request
    out, err = cleaned(pg, 'R###C#### => R###-C####')
    col = [r[0] for r in out] if out else []
    check('R131C0026 becomes R131-C0026', out and col[1] == 'R131-C0026', (out, err))
    check('it also finds the ID in lower case and writes the letters as typed on the right', col[2] == 'R132-C0027', col)
    check('it finds the ID inside longer text', col[3] == 'R133-C0028_test', col)
    check('anywhere in the text: a 5th digit or a letter next to the ID does not stop it', col[4] == 'R134-C00299' and col[5] == 'ZR135-C0030', col)
    check('shapes that do not fit are left alone', col[8] == 'R12C0026' and col[9] == 'none here' and col[7] == 'Cost #5' and col[6] == 'SN-AB1234', col)
    check('the other column is untouched', [r[1] for r in out] == [r[1] for r in ROWS])
    # ---- match case
    out, _ = cleaned(pg, 'R###C#### => R###-C####', case=True); col = [r[0] for r in out]
    check('Match upper/lower case exactly leaves r132c0027 alone', col[1] == 'R131-C0026' and col[2] == 'r132c0027', col)
    # ---- the typo in the request: the counts must match
    out, err = cleaned(pg, 'R###C#### => R###-C###')
    check('too few # on the right is stopped with a plain message, nothing is changed', out is None and 'Find has 7 #' in err and 'Replace has only 6' in err and 'Pattern rule 1' in err, err)
    out, err = cleaned(pg, 'R###C### => R###-C####')
    check('too many # on the right is stopped too, and says how to type a real #', out is None and 'not enough digits' in err and '\\#' in err, err)
    out, err = cleaned(pg, 'R###C####')
    check('a rule with no => is explained', out is None and 'needs "=>"' in err and 'Pattern rule 1' in err, err)
    # ---- more than one rule, letters, a real # and no wildcards on the right
    out, _ = cleaned(pg, 'SN-@@#### => SN@@####\nCost \\#@ => Cost no. @\nR###C#### => R###-C####'); col = [r[0] for r in out]
    check('several rules run in order, and \\# is a real #', col[6] == 'SN-AB1234'.replace('SN-', 'SN') and col[7] == 'Cost #5' and col[1] == 'R131-C0026', col)
    out, _ = cleaned(pg, 'Cost \\## => Cost no. #'); col = [r[0] for r in out]
    check('\\# finds a real # and # after it is a digit', col[7] == 'Cost no. 5', col)
    out, _ = cleaned(pg, '### => X'); col = [r[0] for r in out]
    check('the right side with no # or @ is plain text (each run of 3 digits replaced)', col[1] == 'RXCX6' and col[8] == 'R12CX6', col)
    out, _ = cleaned(pg, 'R*C#### => R*-C####'); col = [r[0] for r in out]
    check('* stands for any amount of text', col[1] == 'R131-C0026' and col[3] == 'R133-C0028_test', col)
    # ---- advanced: only a complete ID
    out, _ = cleaned(pg, 'R###C#### => R###-C####', adv=True, whole=True); col = [r[0] for r in out]
    check('Advanced: only a complete ID skips an ID stuck to more digits or letters', col[1] == 'R131-C0026' and col[3] == 'R133-C0028_test' and col[4] == 'R134C00299' and col[5] == 'ZR135C0030', col)
    out, _ = cleaned(pg, 'R###C#### => R###-C####', adv=False, whole=True); col = [r[0] for r in out]
    check('a hidden Advanced option is not applied when Advanced options is not ticked', col[4] == 'R134-C00299', col)
    # ---- advanced: regular expressions
    out, err = cleaned(pg, '(R\\d{3})(C\\d{4}) => $1-$2', adv=True, rx=True); col = [r[0] for r in out] if out else []
    check('Advanced: a regular expression with $1 and $2 does the same job', out and col[1] == 'R131-C0026' and col[3] == 'R133-C0028_test', (col, err))
    out, err = cleaned(pg, '^ => X-', adv=True, rx=True); col = [r[0] for r in out] if out else []
    check('Advanced: ^ adds text to the start (find and add)', out and col[1] == 'X-R131C0026' and col[9] == 'X-none here', (col, err))
    out, err = cleaned(pg, '(R[ => x', adv=True, rx=True)
    check('Advanced: a broken regular expression is explained, not a crash', out is None and 'not a valid regular expression' in err and 'Pattern rule 1' in err, err)
    # ---- with # and @ in regular expression mode they are plain characters
    out, _ = cleaned(pg, 'Cost # => Cost no. ', adv=True, rx=True); col = [r[0] for r in out]
    check('in regular expression mode # is just a #', col[7] == 'Cost no.5', col)
    # ---- the log and the changes list name the rule
    pg.goto(url('Excel_Cleanup_v1.8.html')); pg.wait_for_timeout(300)
    pg.locator('#loadSlot input[type=file]').set_input_files(SRC); pg.wait_for_timeout(500)
    pg.check('#opPat'); pg.fill('#patTxt', 'R###C#### => R###-C####'); pg.click('#run'); pg.wait_for_timeout(600)
    st = pg.inner_text('#stats')
    check('the results list says "pattern replace"', 'pattern replace' in st, st[:300])
    errs = [e for e in errs if not e.startswith('Error: Pattern rule')]
    check('no page errors (apart from the messages the tests asked for)', not errs, errs[:3])
    b.close()
print('\nALL PASS' if not fails else '\nFAILED: ' + str(len(fails))); sys.exit(1 if fails else 0)
