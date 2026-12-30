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
import glob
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
        check(prog_rows.count() == 10, "10 program rows, got %d" % prog_rows.count())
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
        check(len(tools) == 10, "10 programs known to make_index, got %d" % len(tools))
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

        # the programs that a combined page has taken over are not on the page, but their old addresses still open the newest version
        unlisted = make_index.resolve_unlisted()
        check(len(unlisted) == 12, "12 programs are kept at their old address without being listed, got %d" % len(unlisted))
        page_html = pg.content()
        for u in unlisted:
            check(pg.locator('a[href="%s"]' % u["web"]).count() == 0, u["name"] + ": is not listed on the page")
            check(not re.search(r"_v\d", u["web"]) and u["web"].endswith("/"), u["name"] + ": old address has no version number: " + u["web"])
            served = ctx.request.get(base + u["web"])
            check(served.status == 200, u["name"] + ": the old address " + u["web"] + " is still served: %s" % served.status)
            with open(os.path.join(REPO, u["copy"][0]), "rb") as f:
                check(served.body() == f.read(), u["name"] + ": the old address is identical to " + os.path.basename(u["copy"][0]))
        check(not make_index.copy_problems(unlisted), "make_index finds every old address up to date")
        for gone in ("File-Toolkit-AllInOne", "OTDR_Trace_Tools_v", "Trace_to_PDF_v", "EXFO_Exchange_Job_Builder_v", "List_Compare_v", "Excel_Cleanup_v",
                     "Workbook_Merge_and_Split_v", "PDF_Merge_and_Split_v", "Label_Maker_v", "Date_Folder_Creator_v", "Duplicate_Finder_v"):
            check(gone not in page_html, "the page no longer links to a download of " + gone)
        names_on_page = [t.strip() for t in pg.eval_on_selector_all("table:first-of-type tbody tr td.name a", "els => els.map(e => e.childNodes[0].textContent)")]
        check(names_on_page == ["Work Tools", "Work Tools Fast", "EXFO Tools", "Folder Tools", "File Tools", "Test Times by Fiber Count", "Bid Tools", "Bid Tools, first version",
                                "Cable Scan Log", "Cable Scan Log Mobile"], "the ten rows, in order: %s" % names_on_page)
        # Test Times is listed on its own again (and is also a tab of Bid Tools); Job Bid is only a tab of Bid Tools
        check("Job_Bid_Calculator_v" not in page_html and "open/job-bid-calculator/" not in page_html, "the page does not list or link Job Bid on its own")
        check("Test_Times_by_Fiber_Count_v" in page_html and "open/test-times/" in page_html, "the page lists Test Times on its own, with its download")
        check(ctx.request.get(base + "open/work-tools/").status == 200 and 'href="open/work-tools/"' in page_html, "open/work-tools/ is served and linked (Work Tools)")
        with open(max(glob.glob(os.path.join(REPO, "hubs", "programs", "Work_Tools_v*.html")), key=lambda q: tuple(int(x) for x in re.search(r"_v([\d.]+)\.html$", q).group(1).split("."))), "rb") as f:
            check(ctx.request.get(base + "open/work-tools/").body() == f.read(), "the Work Tools address is identical to the newest hubs/programs/Work_Tools file")
        check(any(x.startswith("Work_Tools_v") for x in os.listdir(os.path.join(REPO, "downloads", "single"))), "a Work Tools zip is in downloads/single")
        check(ctx.request.get(base + "open/work-tools-fast/").status == 200 and 'href="open/work-tools-fast/"' in page_html, "open/work-tools-fast/ is served and linked (Work Tools Fast)")
        with open(max(glob.glob(os.path.join(REPO, "hubs", "programs", "Work_Tools_Fast_v*.html")), key=lambda q: tuple(int(x) for x in re.search(r"_v([\d.]+)\.html$", q).group(1).split("."))), "rb") as f:
            check(ctx.request.get(base + "open/work-tools-fast/").body() == f.read(), "the Work Tools Fast address is identical to the newest hubs/programs/Work_Tools_Fast file")
        check(any(x.startswith("Work_Tools_Fast_v") for x in os.listdir(os.path.join(REPO, "downloads", "single"))), "a Work Tools Fast zip is in downloads/single")
        check(ctx.request.get(base + "open/bid-tools/").status == 200, "open/bid-tools/ is served")
        # Bid Tools 1.0 stays as it was, beside the newest one: its own address, its own zip, its own page file
        check(ctx.request.get(base + "open/bid-tools-1-0/").status == 200 and 'href="open/bid-tools-1-0/"' in page_html, "open/bid-tools-1-0/ is served and linked (Bid Tools, first version)")
        with open(os.path.join(REPO, "hubs", "programs", "Bid_Tools_v1.0.html"), "rb") as f:
            check(ctx.request.get(base + "open/bid-tools-1-0/").body() == f.read(), "the first-version address is identical to hubs/programs/Bid_Tools_v1.0.html")
        check(ctx.request.get(base + "open/bid-tools-1-0/").body() != ctx.request.get(base + "open/bid-tools/").body(), "the two Bid Tools addresses hold different versions")
        check(ctx.request.get(base + "open/test-times/").status == 200, "open/test-times/ is served")
        # Job Bid Calculator 1.0 is retired: not on the page, no address, no zip, and its file is in retired/
        check("Job_Bid_Calculator_v1.0" not in page_html and "job-bid-calculator-1-0" not in page_html, "the page does not link to Job Bid Calculator 1.0")
        check(ctx.request.get(base + "open/job-bid-calculator-1-0/").status == 404, "open/job-bid-calculator-1-0/ is gone (404)")
        check(not os.path.exists(os.path.join(REPO, "downloads", "single", "Job_Bid_Calculator_v1.0.zip")), "no Job Bid Calculator 1.0 zip is left in downloads/single")
        check(os.path.isfile(os.path.join(REPO, "retired", "bid-calculator", "Job_Bid_Calculator_v1.0.html")), "Job Bid Calculator 1.0 is in retired/bid-calculator")
        check(not os.path.exists(os.path.join(REPO, "bid-calculator", "Job_Bid_Calculator_v1.0.html")), "Job Bid Calculator 1.0 is no longer in bid-calculator/")
        check(not [x for x in os.listdir(os.path.join(REPO, "downloads")) if x.startswith("File-Toolkit-AllInOne")], "no File-Toolkit-AllInOne zip is left in downloads")
        single = os.listdir(os.path.join(REPO, "downloads", "single"))
        for gone in ("OTDR_Trace_Tools_v", "Trace_to_PDF_v", "EXFO_Exchange_Job_Builder_v", "List_Compare_v", "Excel_Cleanup_v",
                     "Workbook_Merge_and_Split_v", "PDF_Merge_and_Split_v", "Label_Maker_v", "Date_Folder_Creator_v", "Duplicate_Finder_v",
                     "Job_Bid_Calculator_v"):
            check(not [x for x in single if x.startswith(gone)], "no single zip of " + gone.rstrip("_v") + " is left in downloads/single")
        check(sorted(x for x in single if x.startswith("Bid_Tools_v")) == ["Bid_Tools_v1.0.zip", "Bid_Tools_v1.1.zip"], "two Bid Tools zips in downloads/single (1.0 kept as it was, and the newest): %s" % [x for x in single if x.startswith("Bid_Tools_v")])
        check(len([x for x in single if x.startswith("Test_Times_by_Fiber_Count_v")]) == 1, "one Test Times by Fiber Count zip in downloads/single")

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
