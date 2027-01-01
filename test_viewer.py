"""Prüft die veröffentlichte Web-App mit WebGL und Canvas auf localhost."""
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread


# The parent runs assertions, the sandboxed documents render with scripting disabled.
# This works with Chrome's --dump-dom as well as the optional Playwright runner.
FALLBACK_TEST = """<!doctype html>
<meta charset="utf-8">
<iframe sandbox="allow-same-origin" width="320" height="640" src="index.html?lang=de"></iframe>
<iframe sandbox="allow-same-origin" width="390" height="844" src="en.html?lang=en"></iframe>
<script>
window.addEventListener('load', () => {
  const root = document.documentElement;
  for (const frame of document.querySelectorAll('iframe')) {
    const doc = frame.contentDocument;
    const visible = selector => [...doc.querySelectorAll(selector)].some(n => n.getClientRects().length);
    const check = (ok, label) => {
      if (!ok) {
        root.dataset.test = 'failed';
        throw Error(frame.src + ' ' + label);
      }
    };
    check(visible('#modell noscript img') && doc.querySelector('#modell noscript img').naturalWidth,
          'missing static drawing');
    check(!visible('#stage, .legend, [data-study], [data-elevation]'), 'inactive viewer control');
    check(visible('#showPlan') && doc.querySelector('#showPlan').href === doc.querySelector('#sheets a').href,
          'missing floor plan');
    check(visible('a[download][href*=".pdf"]') && visible('a[download][href*=".ldr"]'), 'downloads');
    check(doc.documentElement.scrollWidth <= doc.documentElement.clientWidth, 'horizontal overflow');
  }
  root.dataset.test = 'passed';
});
</script>"""


class StaticFiles(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.partition('?')[0] == '/selftest.js':
            self.server.selftest_requested = True
        if self.path != '/_noscript.html':
            return super().do_GET()
        body = FALLBACK_TEST.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def browser():
    # Manche Distributionen installieren den Wrapper ohne die Browser-Binärdatei.
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        path = shutil.which(name)
        if path and subprocess.run([path, "--version"], capture_output=True, timeout=15).returncode == 0:
            return path
    return None


class ViewerTest(unittest.TestCase):
    def test_webgl(self):
        self.exercise("&test=1")

    def test_canvas(self):
        self.exercise("&test=1&canvas=1")

    def test_normal_viewer_skips_selftest(self):
        # A direct plan link loads the viewer even below the fold.
        self.exercise("&view=plan&canvas=1")

    def test_without_javascript(self):
        self.exercise("", fallback=True)

    def exercise(self, query, *, fallback=False):
        selftest = "test=1" in query
        attribute, expected = ("data-test", "passed") if selftest or fallback else ("data-renderer", "canvas")
        chrome = browser()
        if not chrome and os.environ.get("CI"):
            self.fail("Chrome oder Chromium für den WebGL-Test fehlt")
        shell = os.environ.get("CHROME_HEADLESS_SHELL")
        if not chrome and not shell:
            self.skipTest("Lokales Chrome oder CHROME_HEADLESS_SHELL erforderlich")

        handler = partial(StaticFiles, directory=Path(__file__).resolve().parent)
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            base = f"http://127.0.0.1:{server.server_port}/"
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                cases = [("390,844","de"), ("1440,960","en"),
                         ("390,844","en"), ("1440,960","de")]
                if fallback:
                    cases = [("900,960","de+en")]
                elif not selftest:
                    cases = cases[:1]
                for size, language in cases:
                    server.selftest_requested = False
                    page_name = "index" if language == "de" else "en"
                    url = base + ("_noscript.html" if fallback else
                                  f"{page_name}.html?lang={language}{query}")
                    with self.subTest(window=size, language=language), tempfile.TemporaryDirectory() as profile:
                        if not chrome:
                            # Optional local fallback. CI uses the preinstalled Chrome.
                            from playwright.sync_api import sync_playwright
                            width, height = map(int,size.split(','))
                            with sync_playwright() as pw:
                                b=pw.chromium.launch(executable_path=shell,
                                    args=["--enable-unsafe-swiftshader","--use-gl=angle","--use-angle=swiftshader"])
                                page=b.new_page(viewport={"width":width,"height":height})
                                page.goto(url)
                                page.wait_for_selector(f"html[{attribute}]",state="attached",timeout=90000)
                                self.assertEqual(page.locator("html").get_attribute(attribute),expected)
                                b.close()
                            self.assertEqual(server.selftest_requested, selftest)
                            continue
                        result = subprocess.run([
                            chrome, "--headless=new", "--no-sandbox", "--disable-dev-shm-usage",
                            "--enable-unsafe-swiftshader", "--use-gl=angle", "--use-angle=swiftshader",
                            "--no-first-run", "--disable-background-networking", "--no-proxy-server",
                            "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                            f"--user-data-dir={profile}", f"--window-size={size}",
                            "--dump-dom", "--virtual-time-budget=15000", url,
                        ], capture_output=True, text=True, timeout=90)
                        self.assertEqual(result.returncode, 0, result.stderr[-1500:])
                        # Nur das echte Wurzelelement gilt, kein Treffer im Skripttext.
                        root = re.search(r"<html\b[^>]*>", result.stdout)
                        self.assertIn(f' {attribute}="{expected}"', root[0] if root else "",
                                      f"Viewer bei {size} fehlgeschlagen\n{result.stderr[-1500:]}")
                        self.assertEqual(server.selftest_requested, selftest)
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
