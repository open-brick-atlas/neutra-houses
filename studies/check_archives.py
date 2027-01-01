"""Check the published archive files separately from the offline model tests.

Run python3 -m studies.check_archives. A human must check catalogue pages with
bot protection, and must compare the content of drawings with their labels.
"""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
import time
from urllib.parse import urldefrag, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SIGNATURES = {
    '.jpg': (b'\xff\xd8\xff',),
    '.tif': (b'II*\0', b'MM\0*'),
    '.png': (b'\x89PNG\r\n\x1a\n',),
    '.pdf': (b'%PDF-',),
}
RECORDS = {
    'https://www.library.ucla.edu/collections/explore/neutra-richard-and-dion-papers/':
        (b'Richard and Dion Neutra Papers',),
    'https://neutra.org/resources/': (b'neutra_archives', b'Lovell', b'Santa Barbara'),
}


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        if tag == 'a' and (url := dict(attrs).get('href')):
            self.urls.add(urldefrag(url).url)


def targets():
    links = Links()
    for house in ('kemper', 'lovell'):
        for page in ('index.html', 'en.html'):
            links.feed((ROOT / house / page).read_text(encoding='utf-8'))
    for path in (ROOT / 'studies').glob('*.md'):
        links.urls.update(re.findall(r'https://iiif\.library\.ucla\.edu/[^)\s]+?\.jpg', path.read_text(encoding='utf-8')))
    for url in sorted(links.urls):
        parts = urlsplit(url)
        if url in RECORDS:
            yield url
        elif parts.scheme == 'https' and parts.hostname in {
                'iiif.library.ucla.edu', 'tile.loc.gov', 'neutra-gesellschaft.de'}:
            if Path(parts.path).suffix in SIGNATURES:
                yield url


def validate(url, status, body):
    if status != 200:
        raise ValueError(f'HTTP {status}')
    if url in RECORDS:
        if not all(token in body for token in RECORDS[url]):
            raise ValueError('missing collection information')
        return
    suffix = Path(urlsplit(url).path).suffix
    if len(body) < 1024 or not body.startswith(SIGNATURES[suffix]):
        raise ValueError(f'expected a {suffix} file')
    if suffix == '.jpg' and not body.rstrip().endswith(b'\xff\xd9'):
        raise ValueError('incomplete JPEG')


def check(url):
    request = Request(url, headers={'User-Agent': 'OpenBrickAtlas-ArchiveLinks/1.0'})
    for attempt in range(3):
        try:
            with urlopen(request, timeout=25) as response:
                body = response.read(16 * 1024 * 1024)
                validate(url, response.status, body)
                return True, f'{len(body):>8} B  {url}'
        except (OSError, ValueError) as error:
            if attempt == 2:
                return False, f'{url}  {error}'
            time.sleep(3 * (attempt + 1))


def main():
    urls = list(targets())
    failures = 0
    with ThreadPoolExecutor(max_workers=3) as pool:
        for ok, message in pool.map(check, urls):
            failures += not ok
            print('OK' if ok else 'ERROR', message, flush=True)
    print(f'{len(urls)-failures}/{len(urls)} checked files and collection pages passed.')
    print('Manual review required for UCLA catalogue, OAC, Calisphere and loc.gov catalogue pages.')
    return int(not urls or failures > 0)


if __name__ == '__main__':
    sys.exit(main())
