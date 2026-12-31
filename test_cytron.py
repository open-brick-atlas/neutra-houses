"""Regression gates for study 01. Reference values are independent of exports."""
import json
import unittest

from pathlib import Path
from audit import check
from cytron import CAT, inventory, outputs, rect, region
from raster import projiziere

ROOT = Path(__file__).resolve().parent


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


class House(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(read('cytron.json'))
        cls.parts = cls.doc['parts']

    def test_exact_rebuild(self):
        for name, content in outputs().items():
            with self.subTest(name=name):
                self.assertEqual((ROOT/name).read_bytes(), content.encode(),
                                 f"{name} veraltet. python3 cytron.py ausführen")

    def test_bill_and_contacts(self):
        report = check(self.parts, read('cytron.csv'))
        for key, value in report.items():
            self.assertEqual(value, self.doc['report'][key])
        self.assertEqual(report['components'], 1)
        # Only the 20 roof plates resting on tiles lack clutch from below.
        self.assertEqual(report['hanging'], 20)
        self.assertEqual(report['hanging'], self.doc['report']['modules']['interface']['resting_only'])
        # Re-evaluate these budgets explicitly for new design stages.
        self.assertLessEqual(report['single_stud'], 56)
        # See regal.md, kamin.md and schrank.md. Separate budgets keep unused interior margins from
        # hiding regressions in the rest of the house.
        rest = [p for p in self.parts if p['group'] != 'shelf']
        fixed = check(rest, inventory(rest))
        shell = [p for p in rest if p['group'] != 'cabinet']
        base = check(shell, inventory(shell))
        self.assertLessEqual(base['parts'], 1607)
        self.assertLessEqual(base['coincident_joints'], 1005)
        self.assertLessEqual(fixed['coincident_joints']-base['coincident_joints'], 17)
        self.assertLessEqual(fixed['coincident_joints'], 1022)
        self.assertLessEqual(report['coincident_joints']-fixed['coincident_joints'], 51)
        self.assertLessEqual(fixed['parts'], 1645)
        self.assertLessEqual(report['parts'], 1691)

    def test_omitted_inventory_line(self):
        rows = read('cytron.csv').splitlines()
        # Remove every 1x8 plate as in the missing-part class of failures.
        self.assertTrue(any(r.startswith('3460,') for r in rows))
        with self.assertRaisesRegex(ValueError, '3460'):
            check(self.parts, '\n'.join(r for r in rows if not r.startswith('3460,')))

    def test_catalogue_and_envelope(self):
        for p in self.parts:
            self.assertIn(p['rotation'],range(4))
            w,d,h,top = CAT[p['id']]
            if p['rotation']%2: w,d=d,w
            self.assertEqual((w,d,h,top),tuple(p[k] for k in ('w','d','h','top')))
            self.assertTrue(-6 <= p['x'] < p['x']+w <= 50)
            self.assertTrue(-8 <= p['y'] < p['y']+d <= 64)
            self.assertTrue(0 <= p['z'] < p['z']+h <= 48)

    def test_ldraw_instances(self):
        lines = [s.split() for s in read('cytron.ldr').splitlines() if not s.startswith('0 ')]
        self.assertEqual(len(lines),len(self.parts))
        for t,p in zip(lines,self.parts):
            self.assertEqual((len(t),t[0],int(t[1]),t[-1]),(15,'1',p['color'],p['id']+'.dat'))
            x,y,z = map(int,t[2:5])
            self.assertEqual((x/20-p['w']/2,z/20-p['d']/2,-y/8-p['h']),(p['x'],p['y'],p['z']))
            a,b,c,d,e,f,g,h,i=map(int,t[5:14])
            self.assertEqual((b,d,e,f,h),(0,0,1,0,0))
            self.assertEqual((a*i-c*g,a*a+g*g,c*c+i*i,a*c+g*i),(1,1,1,0))
            self.assertEqual([(1,0),(0,1),(-1,0),(0,-1)][p['rotation']],(a,g))

    def test_ldraw_panel_faces(self):
        # Local face normals in the official LDraw files are opposite.
        # The third matrix column maps local +Z into the plan's X,Y axes.
        signs = {'59349': -1, '4215b': 1, '87552': 1}
        lines = [s.split() for s in read('cytron.ldr').splitlines() if s.startswith('1 ')]
        actual = []
        for p,t in zip(self.parts, lines, strict=True):
            if p['id'] in signs:
                sign = signs[p['id']]
                self.assertEqual(t[1], '47')
                actual.append((p['id'], p['x'], p['y'], sign*int(t[7]), sign*int(t[13])))
        expected = [('59349',11,1,1,0), ('4215b',11,31,1,0)]
        for part, y, xs, direction in [
                ('59349',0,[0,6],-1), ('59349',19,[12,18,24],-1),
                ('4215b',19,[30,34,38],-1), ('87552',30,[12,14,16,18,20,22,24],1),
                ('4215b',36,[0,4,8],1)]:
            expected.extend((part,x,y,0,direction) for x in xs)
        self.assertCountEqual(actual, expected)

    def test_trace_and_scale(self):
        # LA CHC application p. 54, field 10. Axes follow the orientation of p. 47.
        self.assertEqual(self.doc['scale'],50)
        self.assertEqual([projiziere(n,50,k)[1] for n,k in zip([677,804,126],'xyz')],[43,51,20])
        floor = region([(p['x'],p['y'],p['w'],p['d']) for p in self.parts if p['group']=='floor'])
        self.assertEqual(floor,rect(0,0,12,37)|rect(12,19,17,12)|rect(29,19,14,15))
        self.assertEqual(len(floor),858)
        # Separate plausibility check against Building 1 on p. 79, no carport.
        self.assertLess(abs(len(floor)*.4**2/(1480*.3048**2)-1),.01)
        walls = [p for p in self.parts if p['group']=='walls']
        for k,size,expected in [('x','w',43),('y','d',51)]:
            self.assertEqual(min(p[k] for p in walls),0)
            self.assertEqual(max(p[k]+p[size] for p in walls),expected)
        roof = [p for p in self.parts if p['group']=='roof']
        self.assertEqual(max(p['z']+p['h'] for p in roof)-min(p['z'] for p in walls),20)

    def test_characteristic_openings(self):
        # Check openings independently of the generator, also through the carport.
        wall = {(x,y):p for p in self.parts if p['z']<=15<p['z']+p['h']
                for x,y in rect(p['x'],p['y'],p['w'],p['d'])}
        for x in range(12,42): self.assertEqual(wall[x,19]['color'],47)
        for x in range(12,26): self.assertEqual(wall[x,30]['color'],47)
        for x in range(30,42):
            for y in range(34,51): self.assertNotIn((x,y),wall)
        for y in (19,20): self.assertNotIn((11,y),wall)
        self.assertEqual({p['x'] for p in self.parts if p['group']=='beams' and p['y']==15 and p['z']==19},
                         {18,23,28,33,38})

    def test_skylight_clearance(self):
        openings = {(3,15), (3,22), (36,23)}
        self.assertEqual({(p['x'],p['y']) for p in self.parts if p['group']=='lights'}, openings)
        # Every vertical ray through each 2x2 opening must encounter exactly
        # the transparent bridge plate, round plate and tile above the walls.
        for x,y in openings:
            for u,v in rect(x,y,2,2):
                column = [(z,p['id'],p['color']) for p in self.parts
                          if p['x'] <= u < p['x']+p['w'] and p['y'] <= v < p['y']+p['d']
                          for z in range(max(19,p['z']),p['z']+p['h'])]
                self.assertEqual(sorted(column), [(22,'3022',47),(23,'4032a',47),(24,'14769',47)],
                                 f'Oberlicht bei {(u,v)}')

    def test_foundation_bond(self):
        base=[p for p in self.parts if p['group']=='base']
        result=check(base,inventory(base))
        self.assertEqual(result,self.doc['report']['bond'])
        self.assertEqual(result['contacts'],2*56*72)
        self.assertEqual(result['coincident_joints'],0)
        self.assertLessEqual(result['parts'],116)
        self.assertGreater(result['bridged_joints'],0)
        self.assertGreater(self.doc['report']['aligned']['coincident_joints'],0)
        self.assertEqual(result['single_stud_below'],0)

    def test_assets_and_views(self):
        html=read('index.html')
        for v in ['garden','entry','plan','base','front','east','shelf','hearth','cabinet']:
            self.assertIn(f'data-view="{v}"',html)
        for path in ['atlas.css','viewer.js','three.module.min.js','three-license.md',
                     'cytron.csv','cytron.ldr','cytron.json','massstab.html']:
            self.assertTrue((ROOT/path).stat().st_size>100)
            self.assertIn(path,html+read('viewer.js')+read('README.md'))


if __name__=='__main__':
    unittest.main()
