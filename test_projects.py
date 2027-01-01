"""Integrity checks for the two published, bilingual house projects."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import urlsplit

from studies import print_folio, projects

ROOT = Path(__file__).resolve().parent


class Links(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.targets = []
        self.ids = []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in ("href", "src") and value:
                self.targets.append(value)
            if key == "id":
                self.ids.append(value)


class Projects(unittest.TestCase):
    def test_published(self):
        for house in projects.DATA:
            for filename, body in projects.generate(house).items():
                with self.subTest(house=house, filename=filename):
                    actual = (ROOT / house / filename).read_bytes()
                    if filename.endswith((".ldr", ".mpd", ".csv")):
                        actual = actual.replace(b"\r\n", b"\n")
                        body = body.replace(b"\r\n", b"\n")
                    self.assertTrue(actual == body, "Regenerate with python3 -m studies.projects")

    def test_folios(self):
        for house in projects.DATA:
            for en, filename in enumerate(("plaene.pdf", "plans.pdf")):
                with self.subTest(house=house, filename=filename):
                    doc = (ROOT / house / filename).read_bytes()
                    fingerprint = print_folio.fingerprint(house, en).encode("ascii")
                    self.assertTrue(doc.startswith(b"%PDF-") and fingerprint in doc,
                                    "Regenerate with python3 -m studies.print_folio")

    def test_routes(self):
        for house in projects.DATA:
            for lang, filename in (("de", "index.html"), ("en", "en.html")):
                with self.subTest(house=house, lang=lang):
                    path = ROOT / house / filename
                    route = f"{house}/{filename}?lang={lang}"
                    self.assertIn(route, Links(ROOT / filename).targets)
                    page = Links(path)
                    self.assertIn("../" + filename + "?lang=" + lang, page.targets)
                    self.assertEqual(len(page.ids), len(set(page.ids)))
                    for target in page.targets:
                        url = urlsplit(target)
                        if url.netloc:
                            continue
                        if url.path:
                            self.assertTrue((path.parent / url.path).is_file(), target)
                        elif url.fragment:
                            self.assertIn(url.fragment, page.ids, target)
