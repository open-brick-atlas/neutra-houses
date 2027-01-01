"""Optional Chromium round trip, including standalone PDF export. Run as a module."""
from pathlib import Path
import os
import sys

from playwright.sync_api import sync_playwright
from . import build, validation


def check(dest):
    dest.mkdir(parents=True,exist_ok=True)
    uri=(build.HERE/'index.html').as_uri()
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROME_HEADLESS_SHELL'),
                                   args=['--enable-unsafe-swiftshader'])
        page=browser.new_page(locale='de-DE', viewport={'width':1360,'height':940})
        errors=[]
        page.on('pageerror',lambda err: errors.append(str(err)))
        page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
        page.goto(uri)
        assert page.evaluate('!!renderer')
        for name in ('kemper','lovell'):
            page.click('#a' if name=='kemper' else '#b')
            page.wait_for_function('document.querySelector("h1").textContent.includes("'+name.title()+'")')
            terrain=[]
            parts=getattr(build,name)(terrain=terrain)
            page.click('#terrain')
            assert str(len(parts)-len(terrain)) in page.inner_text('output')
            page.click('#terrain')
            assert str(len(parts)) in page.inner_text('output')
            page.locator("canvas").screenshot(path=dest/f"{name}-studs.png")
            page.click("#stud")
            page.locator("canvas").screenshot(path=dest/f"{name}.png")
            page.click("#stud")
            page.click('#roof')
            assert str(sum(1 for p in parts if not p[8])) in page.inner_text('output')
            page.click('#plan')
            for ext in ('csv','ldr','svg'):
                with page.expect_download() as job:
                    page.click('#'+ext)
                job.value.save_as(dest/f'{name}.{ext}')
            validation.verify_exports(parts,(dest/f'{name}.ldr').read_text(),(dest/f'{name}.csv').read_text())
            assert (dest/f'{name}.ldr').read_bytes()==validation.ldraw(parts,name).encode()
            assert (dest/f'{name}.csv').read_bytes()==validation.inventory(parts).encode()
            for lang in ('de','en'):
                for i in range(6):
                    page.locator('#sheets button').nth(i).click()
                    assert page.locator('#plate svg').count()==1
                page.pdf(path=dest/f'{name}-{lang}.pdf',print_background=True,prefer_css_page_size=True)
                page.click('#lang')
            page.click('#reset')
        page.set_viewport_size({'width':375,'height':812})
        page.goto(uri+'?canvas&lang=en&house=lovell')
        assert page.evaluate('!!ctx && !renderer && en && n===1')
        assert page.evaluate('document.body.scrollWidth')==375
        page.screenshot(path=dest/'mobile.png')
        page.click('#expand')
        assert page.evaluate('document.body.scrollWidth')==375
        # The current selection must override the Lovell landing URL on reload.
        page.click('#a')
        page.wait_for_function("location.hash==='#kemper' && n===0")
        page.reload()
        assert page.inner_text('h1')=='Haus Kemper'
        assert str(len(build.kemper())) in page.inner_text('output')
        assert page.locator('#cytron').get_attribute('href').endswith('en.html?lang=en')
        page.click('#b')
        page.wait_for_function("n===1")
        page.go_back()
        page.wait_for_function("n===0")
        assert not errors,errors
        browser.close()


if __name__=='__main__':
    check(Path(sys.argv[1]))
