"""Browser test for the tools page (index.html).  Run from anywhere:  python tools/t_index.py [screenshot folder]

It serves the repository the way GitHub Pages does (under /work-tools/), then checks that
  - every program has "Open in browser" and "Download" side by side, and the open links use a new tab
  - the phone app's fixed address is in step with its newest page, and every program carries the current shared look
  - every "Open in browser" address is permanent (no version number in it) and serves a page identical to the newest versioned file
  - every link on the page resolves, and every zip is a good zip
  - clicking "Open in browser" really opens a new tab, and the program loads there with no script errors
  - the page holds together at desktop and phone width, in light and dark
Needs Python Playwright with Chromium.
"""
import http.server
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import zipfile
import io

from playwright.sync_api import sync_playwright

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_index  # the same list of programs the page is built from
import make_downloads  # keeps the phone app's fixed address in step
SHOTS = sys.argv[1] if len(sys.argv) > 1 else None
fails, passes = [], 0


def check(ok, what):
    global passes
    if ok:
        passes += 1
    else:
        fails.append(what)
        print("FAIL:", what)


def serve():
    root = tempfile.mkdtemp()
    os.symlink(REPO, os.path.join(root, "work-tools"))

    class Quiet(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=root, **k)

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Quiet)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, root


def main():
    srv, root = serve()
    base = "http://127.0.0.1:%d/work-tools/" % srv.server_address[1]
    if SHOTS:
        os.makedirs(SHOTS, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=2, accept_downloads=True)
        pg = ctx.new_page()
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and not (m.location.get("url") or "").endswith("favicon.ico") else None)
        pg.goto(base)
        check(pg.title() == "Work Tools", "page title")
        check(not errs, "tools page has no script errors: %s" % errs)

        tables = pg.locator("table")
        check(tables.count() == 2, "two tables (programs, full sets)")
        prog_rows = tables.nth(0).locator("tbody tr")
        set_rows = tables.nth(1).locator("tbody tr")
        check(prog_rows.count() == 12, "12 program rows, got %d" % prog_rows.count())
        check(set_rows.count() == 2, "2 full-set rows")
        heads = [t.strip() for t in tables.nth(0).locator("thead th").all_inner_texts()]
        check(heads == ["Program", "Open or download", "What it does"], "three columns: %s" % heads)

        # layout: name left of the buttons, the buttons beside each other, description right of them
        for i in range(prog_rows.count()):
            row = prog_rows.nth(i)
            name = row.locator("td.name .ver").locator("xpath=..").locator("a").first.inner_text().split("\n")[0].strip()
            op, dl = row.locator("a.btn.open"), row.locator("a.btn.dl")
            check(op.get_attribute("target") == "_blank" and "noopener" in (op.get_attribute("rel") or ""), name + ": open link uses a new tab")
            check(row.locator("td.name a").get_attribute("target") == "_blank", name + ": name link uses a new tab")
            check(dl.get_attribute("download") is not None, name + ": download link downloads")
            bo, bd = op.bounding_box(), dl.bounding_box()
            check(abs(bo["y"] - bd["y"]) < 4 and bd["x"] > bo["x"], name + ": Download is beside Open in browser")
            bn, bs = row.locator("td.name").bounding_box(), row.locator("td.desc").bounding_box()
            check(bn["x"] < bo["x"] < bs["x"], name + ": name, then the buttons, then the description")
            check(len(row.locator("td.desc").inner_text().strip()) > 20, name + ": has a description")

        # the phone's fixed address carries the newest app, and every program has the shared look
        try:
            make_downloads.fixed_address(check_only=True)
            check(True, "phone app: the fixed address and sw.js match the newest page")
        except SystemExit as e:
            check(False, "phone app: " + str(e))
        look = subprocess.run([sys.executable, os.path.join(REPO, "tools", "brand.py"), "check"], capture_output=True, text=True)
        check(look.returncode == 0, "every program has the current shared look (tools/brand.py check): " + look.stdout[-300:])

        # permanent addresses: no version number, and the page served there is the newest versioned file, byte for byte
        tools, _sets, _problems = make_index.resolve()
        check(len(tools) == 12, "12 programs known to make_index, got %d" % len(tools))
        for r in tools:
            check(not re.search(r"_v\d", r["web"]) and r["web"].endswith("/"), r["name"] + ": open address has no version number: " + r["web"])
            row_href = pg.locator('a.btn.open[href="%s"]' % r["web"])
            check(row_href.count() == 1, r["name"] + ": the page links to " + r["web"])
            served = ctx.request.get(base + r["web"])
            check(served.status == 200, r["name"] + ": " + r["web"] + " is served: %s" % served.status)
            if r["copy"]:
                with open(os.path.join(REPO, r["copy"][0]), "rb") as f:
                    check(served.body() == f.read(), r["name"] + ": the permanent page is identical to " + os.path.basename(r["copy"][0]))
        check(not make_index.copy_problems(tools), "make_index finds every permanent copy up to date")

        # every link resolves; zips are good zips
        hrefs = pg.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
        seen = set()
        for h in hrefs:
            if h in seen or not h.startswith(base):
                continue
            seen.add(h)
            r = ctx.request.get(h)
            check(r.status == 200, "%s -> %s" % (h.replace(base, ""), r.status))
            if h.endswith(".zip") and r.status == 200:
                z = zipfile.ZipFile(io.BytesIO(r.body()))
                check(z.testzip() is None and len(z.namelist()) >= 1, "good zip: " + h.replace(base, ""))
        for img in pg.eval_on_selector_all("img", "els => els.map(e => [e.currentSrc, e.naturalWidth])"):
            check(img[1] > 0, "image loads: " + img[0])

        # a click really opens a new tab, and the program runs there
        for i in range(prog_rows.count()):
            row = prog_rows.nth(i)
            name = row.locator("td.name a").first.inner_text().split("\n")[0].replace("(opens in a new tab)", "").strip()
            target = row.locator("a.btn.open") if i % 2 == 0 else row.locator("td.name a")  # alternate: button, then name
            with ctx.expect_page() as popup:
                target.click()
            tab = popup.value
            terr = []
            tab.on("pageerror", lambda e, terr=terr: terr.append(str(e)))
            tab.on("console", lambda m, terr=terr: terr.append(m.text) if m.type == "error" and not (m.location.get("url") or "").endswith("favicon.ico") else None)
            tab.wait_for_load_state("load")
            tab.wait_for_timeout(700)
            check(tab != pg and len(ctx.pages) == 2, name + ": opened in a new tab")
            check(len(tab.inner_text("body").strip()) > 50, name + ": the program shows something")
            check(not terr, name + ": no script errors when opened over the web: %s" % terr[:2])
            check(not re.search(r"_v\d", tab.url), name + ": the tab's address has no version number: " + tab.url)
            if name == "Cable Scan Log":
                st = tab.evaluate("fetch('mobile/templates/index.json').then(r => r.status)")
                check(st == 200, "Cable Scan Log: its template list is found beside the permanent address (mobile/templates/): %s" % st)
            if SHOTS and name in ("OTDR Trace Tools", "Cable Scan Log Mobile"):
                tab.screenshot(path=os.path.join(SHOTS, "tab_" + re.sub(r"\W+", "_", name) + ".png"))
            tab.close()
            check(len(ctx.pages) == 1, name + ": back to one tab")

        # a download starts and is a zip
        with pg.expect_download() as d:
            prog_rows.nth(1).locator("a.btn.dl").click()
        check(d.value.suggested_filename.lower().endswith(".zip"), "download gives a zip: " + d.value.suggested_filename)

        if SHOTS:
            pg.screenshot(path=os.path.join(SHOTS, "desktop_light.png"), full_page=True)
        pg.close()

        # phone width, light and dark; nothing runs off the side
        for scheme in ("light", "dark"):
            c2 = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, color_scheme=scheme, is_mobile=True, has_touch=True)
            m = c2.new_page()
            m.goto(base)
            sw = m.evaluate("document.documentElement.scrollWidth")
            check(sw <= 392, "phone %s: no sideways scroll (width %d)" % (scheme, sw))
            small = m.eval_on_selector_all("a.btn", "els => els.filter(e => e.getBoundingClientRect().height < 40).length")
            check(small == 0, "phone %s: buttons are big enough to tap" % scheme)
            if SHOTS:
                m.screenshot(path=os.path.join(SHOTS, "phone_%s.png" % scheme), full_page=True)
            c2.close()
        c3 = b.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=2, color_scheme="dark")
        d3 = c3.new_page()
        d3.goto(base)
        if SHOTS:
            d3.screenshot(path=os.path.join(SHOTS, "desktop_dark.png"), full_page=True)
        b.close()
    srv.shutdown()
    shutil.rmtree(root, ignore_errors=True)
    print("%d checks passed, %d failed" % (passes, len(fails)))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
