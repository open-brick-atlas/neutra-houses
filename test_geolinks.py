"""Offline checks for site note discovery and the bounded terrain probes."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from urllib.parse import urlsplit

from studies import check_archives as audit


class GeoLinks(TestCase):
    def test_selected_sources(self):
        urls = list(audit.targets())
        self.assertEqual(len(set(urls)), len(urls))
        files = [u for u in urls if urlsplit(u).hostname in audit.GEO_FILES]
        self.assertCountEqual([Path(urlsplit(u).path).suffix for u in files],
                              ['.tif', '.tif', '.zip', '.zip', '.pdf', '.xml', '.xml', '.json', '.laz'])
        self.assertTrue(set(audit.RECORDS).issubset(urls))
        self.assertFalse(any('openstreetmap.org' in u for u in urls))
        self.assertEqual(sum('/#map=' in u for u in audit.manual_maps()), 2)
        self.assertIn('https://www.openstreetmap.org/way/426658941', audit.manual_maps())

    @patch.object(audit, 'urlopen')
    def test_bounded_probe(self, fetch):
        response = fetch.return_value.__enter__.return_value
        for url in filter(audit.prefix_only, audit.targets()):
            ext = Path(urlsplit(url).path).suffix
            for status in (200, 206):
                with self.subTest(url=url, status=status):
                    response.status = status
                    response.headers = {'Content-Range': 'bytes 0-4095/9000'} if status == 206 else {}
                    response.read.return_value = audit.SIGNATURES[ext][0].ljust(4096, b'.')
                    self.assertTrue(audit.check(url)[0])
                    request = fetch.call_args.args[0]
                    self.assertEqual(request.get_header('Range'), 'bytes=0-4095')
                    response.read.assert_called_with(4096)
                    with self.assertRaises(ValueError):
                        audit.validate(url, status, b'<html>'.ljust(4096), 'bytes 0-4095/9000')
                    with self.assertRaises(ValueError):
                        audit.validate(url, 206, response.read.return_value, 'bytes 4096-8191/9000')
        self.assertEqual(fetch.call_count, 6 * 2)

    def test_complete_metadata(self):
        valid = {
            '.json': b'{"bounds":[1,2],"schema":[{}],"points":100}',
            '.xml': (b'<metadata><idinfo><citation><citeinfo><title>USGS x38y378</title>'
                     b'</citeinfo></citation></idinfo></metadata>'),
        }
        for url in audit.targets():
            ext = Path(urlsplit(url).path).suffix
            if ext in valid:
                self.assertFalse(audit.prefix_only(url))
                audit.validate(url, 200, valid[ext])
                for status, body in [(206, valid[ext]), (200, b'<html/>'), (200, b'{}'),
                                     (200, valid[ext][:-5])]:
                    with self.subTest(url=url, status=status), self.assertRaises(ValueError):
                        audit.validate(url, status, body)

    def test_html_requires_content(self):
        for url, tokens in audit.RECORDS.items():
            body = b' '.join(tokens)
            audit.validate(url, 200, b'<html lang="en">' + body + b'</html>')
            for wrong in (b'<html>Access denied</html>', body):
                with self.assertRaises(ValueError):
                    audit.validate(url, 200, wrong)
