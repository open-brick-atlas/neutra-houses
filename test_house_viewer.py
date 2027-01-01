"""Run both house sites in a real browser, including their Canvas fallback."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re
import subprocess
import tempfile
from threading import Thread
import unittest

from test_viewer import browser


# Same-origin frames exercise unmodified project pages in one browser launch.
# Explicit lang parameters take precedence over a previously saved language.
HARNESS = """<!doctype html>
<html><head><meta charset="utf-8"><title>House tests</title></head>
<body>
<iframe width="390" height="844" src="/kemper/index.html?lang=de&amp;canvas=1"></iframe>
<iframe width="1200" height="850" src="/kemper/en.html?lang=en"></iframe>
<iframe width="1200" height="850" src="/lovell/index.html?lang=de"></iframe>
<iframe width="390" height="844" src="/lovell/en.html?lang=en&amp;canvas=1"></iframe>
<iframe sandbox="allow-same-origin" width="320" height="700" src="/kemper/index.html?lang=de"></iframe>
<iframe sandbox="allow-same-origin" width="390" height="844" src="/lovell/en.html?lang=en"></iframe>
<script>
window.addEventListener('load', () => {
  const result = document.documentElement.dataset;
  let page = '';
  try {
    for (const frame of document.querySelectorAll('iframe')) {
      const expected = new URL(frame.src);
      page = expected.pathname;
      const doc = frame.contentDocument;
      const root = doc.documentElement;
      const one = selector => doc.querySelector(selector);
      const all = selector => [...doc.querySelectorAll(selector)];
      const check = (ok, label) => { if (!ok) throw Error(label); };
      check(root.lang === expected.searchParams.get('lang'), 'wrong language');
      check(root.scrollWidth <= root.clientWidth, 'horizontal overflow');
      check(one('#massvergleich table').scrollWidth <= root.clientWidth, 'comparison width');
      check(all('#massvergleich tbody tr').length === (page.startsWith('/lovell/') ? 5 : 7),
            'measured dimensions');
      if (page.startsWith('/lovell/')) {
        const survey = one('#quellen details#habs');
        survey.querySelector('summary').click();
        check(survey.open && all('#habs tr').length === 9, 'survey sheet selector');
        check(all('#habs a[aria-label]').length === 18, 'survey sheet links');
        check(root.scrollWidth <= root.clientWidth, 'survey table overflow');
        survey.open = false;
      }
      if (frame.hasAttribute('sandbox')) {
        const image = one('#modell noscript img');
        check(image && image.naturalWidth && image.clientWidth, 'static plan');
        check(!one('#stage').getClientRects().length, 'inactive viewer');
        check(one('a[download][href*=".pdf"]') && one('a[download][href*=".ldr"]'), 'downloads');
        continue;
      }
      const engine = expected.searchParams.has('canvas') ? 'canvas' : 'webgl';
      check(root.dataset.renderer === engine, 'expected ' + engine + ', got ' + root.dataset.renderer);
      const surface = one('canvas#stage, #stage canvas');
      check(surface && surface.width > 0 && surface.height > 0 && surface.clientWidth > 0,
            'missing canvas');

      for (const id of ['gardenModel','gardenArt']) {
        const link = one('#'+id);
        link.click();
        check(one('.garden img').src === link.href && one('.garden img').alt === link.dataset.alt &&
              link.getAttribute('aria-current') === 'true','garden comparison '+id);
      }
      const sheets = all('#sheets a');
      check(sheets.length === 10 && new Set(sheets.map(a => a.href)).size === 10, 'ten sheets');
      for (const sheet of sheets) {
        sheet.click();
        check(all('#sheets a[aria-current]:not([aria-current="false"])').length === 1 &&
              sheet.hasAttribute('aria-current') && sheet.getAttribute('aria-current') !== 'false',
              'selected sheet ' + sheet.href);
        check(one('#sheet').src === sheet.href, 'preview ' + sheet.href);
      }
      one('#openSheet').click();
      check(one('#lightbox').open, 'open drawing');
      one('#closeBox').click();
      check(!one('#lightbox').open, 'close drawing');

      const roof = one('#roof');
      const closed = roof.getAttribute('aria-pressed');
      check(['true','false'].includes(closed), 'roof state');
      roof.click();
      check(roof.getAttribute('aria-pressed') !== closed, 'toggle roof');
      roof.click();
      check(roof.getAttribute('aria-pressed') === closed, 'restore roof');
      if (engine === 'webgl') {
        one('#studs').click();
        one('#studs').click();
      }

      const total = () => parseInt(one('#count').textContent.replace(/[.,]/g, ''), 10);
      const full = total();
      check(full > 2000, 'full model');
      for (const id of ['inside', 'plants']) {
        one('#'+id).click();
        check(total() < full, id + ' is still visible');
        one('#'+id).click();
        check(total() === full, 'restore ' + id);
      }
      const terrain = +one('#gelaende').dataset.count;
      one('#terrain').click();
      check(terrain > 0 && total() === full - terrain, 'hide terrain');
      one('[data-view="base"]').click();
      const plinth = total();
      one('#showTerrain').click();
      check(total() === plinth + terrain && one('[data-view="terrain"]').getAttribute('aria-pressed') === 'true', 'terrain and base');
      one('#cut').value = 3;
      one('#cut').dispatchEvent(new frame.contentWindow.Event('input'));
      check(total() === plinth, 'cut terrain');
      one('[data-view="garden"]').click();
      check(total() === full, 'restore full assembly');
      one('[data-view="base"]').click();
      check(one('#cut').max === '3' && total() < full, 'base');
      one('[data-roof="deck"]').click();
      const start = total();
      const course = one('#course');
      check(start && course.value === '1' && +course.max > 1, 'first roof course');
      course.value = course.max;
      course.dispatchEvent(new frame.contentWindow.Event('input'));
      const deck = total();
      check(deck > start, 'roof courses');
      one('#pads').click();
      check(total() + deck === full, 'supports without roof');
      one('#home').click();
      const details = all('.fitting');
      check(details.length === 3, 'three interior details');
      for (const detail of details) {
        const link = detail.querySelector('a[data-focus]');
        link.click();
        const slider = one('#step');
        const count = () => one('#count').textContent.trim();
        check(Number(slider.max) >= 6, 'step range ' + link.dataset.focus);
        slider.value = '1';
        slider.dispatchEvent(new frame.contentWindow.Event('input', {bubbles:true}));
        const first = count();
        one('#next').click();
        check(slider.value === '2', 'next step ' + link.dataset.focus);
        check(first && count() && first !== count(), 'parts count ' + link.dataset.focus);
        slider.value = slider.max;
        slider.dispatchEvent(new frame.contentWindow.Event('input', {bubbles:true}));
        check(count() !== first, 'final step ' + link.dataset.focus);
        one('#context').click();
        check(one('#context').getAttribute('aria-pressed') === 'true', 'context');
        check(frame.contentWindow.location.search.includes('context=1'), 'context URL');
        one('#home').click();
      }
    }
    result.test = 'passed';
  } catch (error) {
    result.detail = page + ' ' + error.message;
    result.test = 'failed';
  }
});
</script></body></html>"""


class HouseFiles(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path != '/_houses.html':
            return super().do_GET()
        body = HARNESS.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class HouseViewer(unittest.TestCase):
    def test_house_pages(self):
        chrome = browser()
        shell = os.environ.get('CHROME_HEADLESS_SHELL')
        if not chrome:
            if os.environ.get('CI'):
                self.fail('Chrome or Chromium is required in CI')
            if not shell:
                self.skipTest('Set CHROME_HEADLESS_SHELL to run with local Playwright')
        handler = partial(HouseFiles, directory=Path(__file__).resolve().parent)
        with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
            url = f'http://127.0.0.1:{server.server_port}/_houses.html'
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                args = ['--enable-unsafe-swiftshader', '--use-gl=angle', '--use-angle=swiftshader',
                        '--no-proxy-server', '--disable-background-networking',
                        '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1']
                if chrome:
                    with tempfile.TemporaryDirectory() as profile:
                        run = subprocess.run([
                            chrome, '--headless=new', '--no-sandbox', '--disable-dev-shm-usage',
                            *args, '--no-first-run', f'--user-data-dir={profile}',
                            '--dump-dom', '--virtual-time-budget=15000', url,
                        ], capture_output=True, text=True, timeout=90)
                    self.assertEqual(run.returncode, 0, run.stderr[-1200:])
                    root = re.search(r'<html\b[^>]*>', run.stdout)
                    self.assertIn(' data-test="passed"', root[0] if root else '', run.stdout[:500])
                else:
                    from playwright.sync_api import sync_playwright
                    with sync_playwright() as pw:
                        b = pw.chromium.launch(executable_path=shell, args=args)
                        page = b.new_page()
                        page.goto(url, timeout=90000)
                        # The load handler sets both attributes synchronously. Read
                        # them together without waiting for four frames to repaint.
                        result = page.evaluate('({...document.documentElement.dataset})')
                        self.assertEqual(result.get('test'), 'passed', result.get('detail'))
                        b.close()
            finally:
                server.shutdown()
                thread.join()


if __name__ == '__main__':
    unittest.main()
