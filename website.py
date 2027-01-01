"""Generate the English edition and refresh content versions for GitHub Pages."""
import hashlib
import json
from html import escape, unescape
from pathlib import Path
import re

ROOT = Path(__file__).parent
# Static template, one text node per translatable passage. Exclude script and style bodies.
TOKENS = re.compile(r'<(?:script|style)\b[^>]*>.*?</(?:script|style)>|<[^>]*>|[^<]+', re.S)
ATTR = re.compile(r'((?:alt|aria-label|title|data-description)=")([^"]+)(")')
ASSET = re.compile(r'\b(cytron-a0[1-7]|ost-(?:foto|alt|neu))\.svg')
VIEWS = {'regal':'shelf','kamin':'fireplace','wohnecke':'corner','schrank':'cabinet',
         'kueche':'kitchen','ost':'east','west':'west'}


# GitHub Pages may cache the model, drawings and viewer for different lengths
# of time. Keep public paths stable and refresh only links to changed files.
RESOURCE = re.compile(
    r"""((?:src|href)="|data-selftest="\./|import\('\./)([\w.-]+\.(?:css|js|json|pdf|svg|ldr|mpd|csv))"""
    r"""(?:\?v=[0-9a-f]+)?(?=["'])"""
)


def versioned(html):
    def link(match):
        prefix, name = match.groups()
        digest = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()[:12]
        return f'{prefix}{name}?v={digest}'

    return RESOURCE.sub(link, html)


def english(table):
    def phrase(raw):
        key = unescape(raw).strip()
        if not re.search('[a-zA-ZäöüÄÖÜß]',key):
            return raw
        return unescape(raw).replace(key,escape(table[key],quote=True))

    def convert(match):
        tag = match[0]
        if not tag.startswith('<'):
            return phrase(tag)
        if tag.startswith(('<script','<style')):
            return tag
        if tag == '<html lang="de">':
            return '<html lang="en">'
        if tag.startswith('<meta') and ('"description"' in tag or '"og:description"' in tag):
            return re.sub('content="([^"]+)"',lambda m:'content="'+phrase(m[1])+'"',tag)
        if 'data-lang="de"' in tag:
            return tag.replace(' aria-current="page"', '')
        if 'data-lang="en"' in tag:
            return tag.replace('href="en.html"', 'href="en.html" aria-current="page"')
        tag = ATTR.sub(lambda m:m[1]+phrase(m[2])+m[3],tag)
        if any(f'href="{house}/index.html?' in tag for house in ('kemper','lovell')):
            tag = tag.replace('/index.html?lang=de"', '/en.html?lang=en"')
        tag = ASSET.sub(r'\1-en.svg',tag)
        tag = tag.replace('Cytron-House-Plaene-A3.pdf','Cytron-House-Plans-A3.pdf')
        tag = tag.replace('href="massstab.html"','href="scale.html"')
        return re.sub(r'\?ansicht=([a-z]+)',lambda m:'?view='+VIEWS[m[1]],tag)

    return versioned(TOKENS.sub(convert,(ROOT/'index.html').read_text(encoding='utf-8')))


if __name__ == '__main__':
    for name in ('index.html', 'massstab.html', 'scale.html'):
        page = ROOT / name
        page.write_bytes(versioned(page.read_text(encoding='utf-8')).encode())
    words = json.loads((ROOT/'english_site.json').read_text(encoding='utf-8'))
    (ROOT/'en.html').write_bytes(english(words).encode())
