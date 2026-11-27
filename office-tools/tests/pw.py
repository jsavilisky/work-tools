"""Shared helpers for the browser smoke tests.

Environment variables:
  CHROME_PATH  path to a Chrome/Chromium executable (default: Playwright's own browser, or /usr/bin/google-chrome if present)
"""
import os
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PROGRAMS = os.path.abspath(os.path.join(HERE, '..', 'programs'))
os.chdir(HERE)  # test scripts use paths relative to the tests folder (data/...)


def url(name):
    return 'file://' + os.path.join(PROGRAMS, name)


def launch(p):
    path = os.environ.get('CHROME_PATH') or ('/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    kw = {'args': ['--no-sandbox']}
    if path:
        kw['executable_path'] = path
    return p.chromium.launch(**kw)
