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


class StaticFiles(SimpleHTTPRequestHandler):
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
        self.exercise("")

    def test_canvas(self):
        self.exercise("&canvas=1")

    def exercise(self, query):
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
                for size, language in (("390,844","de"), ("1440,960","en"),
                                       ("390,844","en"), ("1440,960","de")):
                    page_name = "index" if language == "de" else "en"
                    url = f"{base}{page_name}.html?lang={language}&test=1{query}"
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
                                page.wait_for_selector("html[data-test]",state="attached",timeout=90000)
                                self.assertEqual(page.locator("html").get_attribute("data-test"),"passed")
                                b.close()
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
                        self.assertIn(' data-test="passed"', root[0] if root else "",
                                      f"Viewer-Selbsttest bei {size} fehlgeschlagen\n{result.stderr[-1500:]}")
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
