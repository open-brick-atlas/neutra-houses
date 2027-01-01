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
    def test_ucla_access(self):
        editions = [ROOT / folder / page for folder in ("", "kemper", "lovell")
                    for page in ("index.html", "en.html")]
        legacy = ROOT / "studies/index.html"
        self.assertIn("https://oac.cdlib.org/findaid/static/ark:/13030/tf7d5nb4js", Links(legacy).targets)
        for path in editions + [legacy]:
            with self.subTest(page=path):
                self.assertIn("https://www.library.ucla.edu/collections/explore/neutra-richard-and-dion-papers/",
                              Links(path).targets)

    def test_house_archive_images(self):
        for house, items in (("kemper", {"zz001ndqv1", "zz00091tkw", "zz00091tqz"}),
                             ("lovell", {"zz001hcnj9%2Fsm04qc2d", "zz001h9cs5", "zz001h920x"})):
            for page in ("index.html", "en.html"):
                with self.subTest(house=house, page=page):
                    links = Links(ROOT / house / page).targets
                    base = "https://iiif.library.ucla.edu/iiif/2/ark%3A%2F21198%2F"
                    self.assertCountEqual([u for u in links if u.startswith(base)],
                                          [base + key + "/full/1600,/0/default.jpg" for key in items])

    def test_lovell_survey_and_inventory(self):
        for page in ("index.html", "en.html"):
            with self.subTest(page=page):
                links = Links(ROOT / "lovell" / page).targets
                self.assertIn("https://www.loc.gov/item/ca0236/", links)
                self.assertIn("https://cdn.calisphere.org/data/13030/b4/c8wd41b4/files/c8wd41b4.pdf#page=2", links)
                self.assertIn("https://www.museum.ucsb.edu/search-collection/#n", links)
                self.assertIn("https://neutra.org/resources/#neutra_archives", links)
                for kind, suffix in (("master", "a.tif"), ("service", "v.jpg")):
                    base = f"https://tile.loc.gov/storage-services/{kind}/pnp/habshaer/ca/ca0200/ca0236/sheet/"
                    self.assertEqual([u for u in links if u.startswith(base)],
                                     [f"{base}{n:05}{suffix}" for n in range(1, 10)])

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
