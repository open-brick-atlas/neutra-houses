import unittest
from studies import build


class Studies(unittest.TestCase):
    def test_published(self):
        self.assertEqual((build.HERE/'index.html').read_text(encoding='utf8'),build.render())

    def test_parts(self):
        for generate in (build.kemper, build.lovell):
            cells = {}
            for x,y,z,w,d,h,c,p,roof in generate():
                self.assertEqual(build.PARTS[tuple(sorted((w,d)))][h==3],p)
                self.assertIn(h,(1,3))
                for i in range(x,x+w):
                    for j in range(y,y+d):
                        for k in range(z,z+h):
                            if (i,j,k) in cells:
                                self.fail(f'Overlap at {i,j,k}')
                            cells[i,j,k]=c
            if generate == build.kemper:
                self.assertEqual(cells[32,34,21],build.WATER)
                self.assertEqual(cells[6,23,1],build.WATER)
                self.assertNotIn((67,6,9),cells)
                self.assertEqual([max(k for i,j,k in cells if (i,j)==pt)
                                  for pt in [(34,22),(65,22)]],[35,38])
            else:
                self.assertEqual(sum(k==61 for i,j,k in cells),60*32+20*6)
                self.assertEqual(cells[79,14,45],build.BLACK)
                self.assertTrue(all(cells[65,31,k]==build.GLASS for k in range(23,61)))
                self.assertEqual(cells[22,23,1],build.WATER)
