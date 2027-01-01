"""Check published archive files and terrain sources outside the offline tests.

Run python3 -m studies.check_archives. A human must check catalogue pages with
bot protection, and must compare the content of drawings with their labels.
"""
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from http.client import HTTPException
import json
from pathlib import Path
import re
import sys
import time
from urllib.parse import urldefrag, urlsplit
from urllib.request import Request, urlopen
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
SIGNATURES = {
    '.jpg': (b'\xff\xd8\xff',),
    '.tif': (b'II*\0', b'MM\0*'),
    '.png': (b'\x89PNG\r\n\x1a\n',),
    '.pdf': (b'%PDF-',),
    '.zip': (b'PK\x03\x04',),
    '.laz': (b'LASF',),
}
GEO_FILES = {
    'www.opengeodata.nrw.de': {'.tif', '.zip'},
    'www.bezreg-koeln.nrw.de': {'.pdf'},
    'prd-tnm.s3.amazonaws.com': {'.xml'},
    'noaa-nos-coastal-lidar-pds.s3.amazonaws.com': {'.laz'},
    'usgs-lidar-public.s3.amazonaws.com': {'.json'},
}
PREFIX = 4096
RECORDS = {
    'https://www.library.ucla.edu/collections/explore/neutra-richard-and-dion-papers/':
        (b'Richard and Dion Neutra Papers',),
    'https://neutra.org/resources/': (b'neutra_archives', b'Lovell', b'Santa Barbara'),
    'https://www.govdata.de/dl-de/zero-2-0': (b'Zero-2.0', b'GovData'),
    'https://apps.nationalmap.gov/downloader/': (b'TNM Downloader', b'The National Map'),
    'https://www.fisheries.noaa.gov/inport/item/55233': (b'LARIAC', b'Los Angeles'),
}


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = set()

    def handle_starttag(self, tag, attrs):
        if tag == 'a' and (url := dict(attrs).get('href')):
            self.urls.add(url)


def source_links():
    links = Links()
    for house in ('kemper', 'lovell'):
        for page in ('index.html', 'en.html'):
            links.feed((ROOT / house / page).read_text(encoding='utf-8'))
    yield from links.urls
    for path in (ROOT / 'studies').glob('*-site.md'):
        yield from re.findall(r'\]\((https://[^)\s]+)\)', path.read_text(encoding='utf-8'))


def manual_maps():
    return sorted({url for url in source_links()
                   if urlsplit(url).hostname in {'openstreetmap.org', 'www.openstreetmap.org'}})


def prefix_only(url):
    parts = urlsplit(url)
    return parts.hostname in GEO_FILES and Path(parts.path).suffix in SIGNATURES


def targets():
    urls = {urldefrag(url).url for url in source_links()}
    for path in (ROOT / 'studies').glob('*.md'):
        urls.update(re.findall(r'https://iiif\.library\.ucla\.edu/[^)\s]+?\.jpg', path.read_text(encoding='utf-8')))
    for url in sorted(urls):
        parts = urlsplit(url)
        if url in RECORDS:
            yield url
        elif parts.scheme == 'https' and Path(parts.path).suffix in GEO_FILES.get(parts.hostname, ()):
            yield url
        elif parts.scheme == 'https' and parts.hostname in {
                'iiif.library.ucla.edu', 'tile.loc.gov', 'neutra-gesellschaft.de'}:
            if Path(parts.path).suffix in SIGNATURES:
                yield url


def validate(url, status, body, content_range=''):
    # A server ignoring Range may return 200. Only read the same bounded prefix.
    if status == 206 and prefix_only(url):
        match = re.fullmatch(rf'bytes 0-{len(body)-1}/(\d+|\*)', content_range or '')
        if not match or (match[1] != '*' and len(body) != min(PREFIX, int(match[1]))):
            raise ValueError('unexpected Content-Range')
    elif status != 200:
        raise ValueError(f'HTTP {status}')
    if url in RECORDS:
        if not re.search(rb'<html\b', body, re.I) or not all(token in body for token in RECORDS[url]):
            raise ValueError('missing collection information')
        return
    suffix = Path(urlsplit(url).path).suffix
    if suffix == '.xml':
        try:
            root = ElementTree.fromstring(body)
        except ElementTree.ParseError as error:
            raise ValueError('invalid XML') from error
        if root.tag != 'metadata' or 'x38y378' not in root.findtext('idinfo/citation/citeinfo/title', ''):
            raise ValueError('missing USGS tile metadata')
        return
    if suffix == '.json':
        index = json.loads(body)
        if not isinstance(index, dict) or not all(index.get(k) for k in ('bounds', 'schema', 'points')):
            raise ValueError('missing EPT index fields')
        return
    if len(body) < 1024 or not body.startswith(SIGNATURES[suffix]):
        raise ValueError(f'expected a {suffix} file')
    if suffix == '.jpg' and not body.rstrip().endswith(b'\xff\xd9'):
        raise ValueError('incomplete JPEG')


def check(url):
    headers = {'User-Agent': 'OpenBrickAtlas-ArchiveLinks/1.0'}
    limit = 16 * 1024 * 1024
    if prefix_only(url):
        limit = PREFIX
        headers.update({'Range': f'bytes=0-{limit-1}', 'Accept-Encoding': 'identity'})
    request = Request(url, headers=headers)
    for attempt in range(3):
        try:
            with urlopen(request, timeout=25) as response:
                body = response.read(limit)
                validate(url, response.status, body, response.headers.get('Content-Range'))
                kind = 'prefix' if prefix_only(url) else 'read'
                return True, f'{len(body):>8} B {kind}  {url}'
        except (HTTPException, OSError, ValueError) as error:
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
    for url in manual_maps():
        print('MANUAL OpenStreetMap', url)
    return int(not urls or failures > 0)


if __name__ == '__main__':
    sys.exit(main())
