"""Offline regression tests for the two studies and the scheduled link check."""
from unittest import TestCase

from studies import build, check_archives, measure


class ArchiveAudit(TestCase):
    def test_selected_dimensions(self):
        for name, count in (('kemper',7), ('lovell',5)):
            parts = getattr(build,name)(terrain=False)
            rows = list(measure.comparison(parts,name))
            self.assertEqual(len(rows),count)
            for i, (label,target,before,after) in enumerate(rows):
                with self.subTest(house=name, feature=label[1]):
                    horizontal = i < (2 if name=='kemper' else 1)
                    self.assertLessEqual(abs(after-target),.2 if horizontal else .08)
                    self.assertLessEqual(abs(after-target),abs(before-target)+1e-8)

    def test_link_selection(self):
        links = set(check_archives.targets())
        self.assertEqual(sum('/ca0236/sheet/' in url for url in links),18)
        self.assertEqual(sum('Grundrsiss-' in url for url in links),2)
        self.assertFalse(any('digital.library.ucla.edu' in url or 'oac.cdlib.org' in url for url in links))
        self.assertTrue(any('zz001hcnj9%2Fsm04qc2d' in url for url in links))

    def test_false_success(self):
        url = 'https://iiif.library.ucla.edu/example.jpg'
        for status,body in ((200,b'<html>'*1024),(202,b''),(200,b'\xff\xd8\xff'+b'.'*2048)):
            with self.assertRaises(ValueError):
                check_archives.validate(url,status,body)
        for link in check_archives.RECORDS:
            with self.assertRaises(ValueError):
                check_archives.validate(link,200,b'Page not found.')
