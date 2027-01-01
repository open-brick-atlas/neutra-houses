"""Garden views, terrain sheets and viewer selections must share the same parts."""
import json
from pathlib import Path
import unittest
from xml.etree import ElementTree

from studies import build, garden, terrain_sheet

ROOT = Path(__file__).parent


class Garden(unittest.TestCase):
    def test_published_site(self):
        for name in ('kemper','lovell'):
            with self.subTest(house=name):
                folder=ROOT/name
                terrain=[]
                parts=getattr(build,name)(terrain=terrain)
                model=json.loads((folder/'model.json').read_text(encoding='utf8'))
                indices=model['terrain']
                self.assertEqual(len(indices),len(set(indices)))
                self.assertTrue(all(0 <= i < len(parts) for i in indices))
                self.assertCountEqual([tuple(model['parts'][i]) for i in indices],
                                      [tuple(p) for p in terrain])
                self.assertEqual(garden.manifest(name,parts),
                                 json.loads((folder/'garden.json').read_text(encoding='utf8')),
                                 'Review the illustration and regenerate the model view using studies.garden')
                for target in ['modell.webp','garten.webp']:
                    data=(folder/target).read_bytes()
                    self.assertEqual(data[8:12],b'WEBP')
                top=max(terrain_sheet.heights(terrain).values())*.16
                for en in (False,True):
                    sheet=folder/('g01-en.svg' if en else 'g01.svg')
                    root=ElementTree.fromstring(sheet.read_bytes())
                    label=' '.join(root.itertext())
                    self.assertIn('G–01',label)
                    self.assertIn('Model north' if en else 'Modellnord',label)
                    self.assertIn(f'{top:.2f} m'.replace('.', '.' if en else ','),label)
