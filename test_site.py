"""Cross-check the static editions, photographs and published figures."""
from html.parser import HTMLParser
import hashlib
import json
import re
import unittest
from urllib.parse import urlsplit

from test_cytron import ROOT, read
from website import english, versioned


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed(read(path))
        self.close()

    def handle_starttag(self, name, attrs):
        self.tags.append((name, dict(attrs)))

    def values(self, name):
        return [a[name] for _, a in self.tags if name in a]


class Website(unittest.TestCase):
    def test_translation_round_trip(self):
        class Catalogue(dict):
            def __getitem__(self, key):
                used.add(key)
                return super().__getitem__(key)

        used = set()
        table = Catalogue(json.loads(read('english_site.json')))
        self.assertTrue(english(table) == read('en.html'), 'Regenerate with python3 website.py')
        self.assertEqual(used, set(table))

    def test_navigation_and_resources(self):
        for de, en in [('index.html', 'en.html'), ('massstab.html', 'scale.html')]:
            versions = Page(de), Page(en)
            self.assertEqual(versions[0].values('id'), versions[1].values('id'))
            self.assertEqual(versions[0].values('data-view'), versions[1].values('data-view'))
            alternatives = []
            for name, lang, page in zip((de, en), ('de', 'en'), versions):
                with self.subTest(page=name):
                    self.assertIn(('html', {'lang':lang}), page.tags)
                    ids = page.values('id')
                    self.assertEqual(len(ids), len(set(ids)))
                    options = {a['hreflang']:a['href'] for tag, a in page.tags
                               if tag == 'link' and a.get('rel') == 'alternate'}
                    self.assertEqual(set(options), {'de', 'en', 'x-default'})
                    self.assertTrue(options['en'].endswith('/' + en))
                    self.assertTrue(options['de'].endswith('?lang=de'))
                    alternatives.append(options)
                    self.assertEqual([a['data-lang'] for tag,a in page.tags
                                      if 'data-lang' in a and a.get('aria-current')=='page'], [lang])
                    for link in page.values('href') + page.values('src'):
                        url = urlsplit(link)
                        if url.netloc:
                            continue
                        if url.path:
                            self.assertTrue((ROOT / url.path).is_file(), link)
                        if url.fragment:
                            target = Page(url.path) if url.path else page
                            self.assertIn(url.fragment, target.values('id'), link)
                    for icon in ('favicon.svg','favicon-32.png','apple-touch-icon.png'):
                        self.assertIn(icon, [urlsplit(href).path for href in page.values('href')])
                    self.assertTrue(any(a.get('property')=='og:image' and
                                        a['content'].endswith('/cytron-share.jpg') for _,a in page.tags))
            self.assertEqual(*alternatives)
        for asset in ('favicon.ico', 'cytron-share.jpg', 'perspektive-small.webp'):
            self.assertGreater((ROOT / asset).stat().st_size, 100)

    def test_published_versions(self):
        for file in ('index.html', 'en.html', 'massstab.html', 'scale.html'):
            with self.subTest(page=file):
                html = read(file)
                self.assertTrue(html == versioned(html), 'Refresh versions with python3 website.py')
                assets = ['atlas.css', 'language.js']
                if file in ('index.html','en.html'):
                    assets.extend(['viewer.js','selftest.js','plaene.js','cytron.json','cytron.csv','cytron.mpd'])
                    self.assertIn('data-selftest="./selftest.js?v=', html)
                    self.assertIn('id="modelFile" href="cytron.json?v=', html)
                else:
                    assets.extend(['scale.css', 'scale.js'])
                for name in assets:
                    stamp = hashlib.sha256((ROOT/name).read_bytes()).hexdigest()[:12]
                    self.assertIn(name + '?v=' + stamp, html)
        self.assertIn("fetch($('#modelFile').href)", read('viewer.js'))

    def test_dimensions_and_counts(self):
        report = json.loads(read('cytron.json'))['report']
        for path, doc, decimal, group in [('index.html','README.md',',','.'),
                                          ('en.html','README.en.md','.',',')]:
            html, text = read(path), read(doc)
            for record in [report, report['modules']['house'], report['modules']['roof'],
                           report['cabinet']]:
                self.assertIn(format(record['parts'], ',').replace(',', group), text)
            self.assertIn(str(report['cabinet']['parts']), html)
            self.assertIn('858', html)
            self.assertIn(f'{858 * 0.4 ** 2:.2f}'.replace('.', decimal), html)
            for name in ['cytron-schrank.ldr','cytron-schrank.csv','schrank.md']:
                self.assertIn(name, html)
                self.assertIn(name, text)
            self.assertEqual(len(set(re.findall(r'cytron-a0[1-7](?:-en)?\.svg', html))), 7)

    def test_photo_references_and_proportions(self):
        photos = json.loads(read('fotopunkte.json'))['cabinet']
        for file in ('index.html','en.html','schrank.md','cytron-a07.svg','cytron-a07-en.svg'):
            document = read(file)
            for photo in photos.values():
                self.assertIn(photo['source'], document)
            self.assertIn('.pdf#page=35', document)

        wide, close = photos['dining_wide'], photos['dining_close']
        top, bottom, counter, _ = wide['top_underside_counter_doors_y']
        floor = wide['estimated_floor_y']
        courses = 15 / (floor - top)
        self.assertEqual([round(courses * (floor - v)) for v in (counter, bottom)], [5, 7])
        left, right = wide['upper_edges_x']
        self.assertAlmostEqual((right-left) * courses * .4, 3.69, places=2)
        top, bottom, counter = close['top_underside_counter_y']
        courses = 8 / (bottom-top)
        x = close['upper_edges_x']
        width = x[-1] - x[0]
        self.assertAlmostEqual(width * courses * .4, 3.94, places=2)
        for a,b in zip(x,x[1:]):
            self.assertAlmostEqual((b-a) / width, 1/3, delta=.015)
        left, right = close['visible_opening_x']
        self.assertAlmostEqual((right-left) * 4 / width, 1.40, places=2)
        self.assertAlmostEqual((counter-bottom) * courses, 2.46, places=2)
