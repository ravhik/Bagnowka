"""Kontrola kadrów i albumu bramki 2 pralni W5."""
import ast
import sys
import tempfile
import unittest
from pathlib import Path

import pymupdf as pdf

PT = Path(__file__).resolve().parents[1]/'narzedzia/pt2'
sys.path.insert(0, str(PT))
from pralnia_album import BOOK, DEST, pages, sprawdz_zestaw
from pralnia_funkcja import Pralnia


class KadryPralni(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.p = Pralnia()
        cls.rows = pages(cls.p)
        mod = ast.parse((PT/'render_pralnia_w5.py').read_text('utf8'))
        cls.cameras = next(ast.literal_eval(s.value) for s in mod.body
                           if isinstance(s, ast.Assign) and getattr(s.targets[0], 'id', '') == 'KADRY')

    def test_tryby_i_kadry(self):
        names = {row[0] for row in self.rows}
        self.assertEqual({row[0] for row in self.cameras.values()}, names)
        self.assertEqual({row[5] for row in self.cameras.values()},
                         {'wejscie','detal','serwis','prasowanie','agd','przekroj'})
        for name, pos, _, lens, hour, mode, _, _ in self.cameras.values():
            with self.subTest(name=name):
                x,y,z = pos
                self.assertTrue(1250 <= z <= 1550 and 18 <= lens <= 28)
                self.assertTrue(self.p.s < y < self.p.n)
                self.assertIn(hour, ('dzien', 'wieczor'))
                self.assertTrue(x > self.p.e if mode == 'przekroj' else self.p.w < x < self.p.e)

    def test_id_kadru_nie_jest_id_gniazda(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            for key, row in self.cameras.items():
                (path/f'W5_{key if key!="c" else "GN54"}_{row[0]}.png').touch()
            with self.assertRaisesRegex(ValueError, 'Kadr c'):
                sprawdz_zestaw(path, self.rows, 1920)

    def test_album_i_pliki(self):
        sprawdz_zestaw(DEST,self.rows,1920)
        with pdf.open(DEST/BOOK) as doc:
            self.assertEqual(len(doc),len(self.rows))
            for i, row in enumerate(self.rows):
                page = doc[i]
                self.assertIn(row[2][0],page.get_text().replace('\xa0',' '))
                self.assertEqual(len(page.get_images()),1)
                xref, mask = page.get_images()[0][:2]
                pix = pdf.Pixmap(doc,xref)
                if mask:
                    pix = pdf.Pixmap(pix,pdf.Pixmap(doc,mask))
                source = pdf.Pixmap(str(next(DEST.glob('W5_*_'+row[0]+'.png'))))
                self.assertEqual((pix.width,pix.height),(source.width,source.height))
                # W albumie nie wolno podmienić, rozciągnąć ani skompresować stratnie ujęcia.
                self.assertEqual(pix.digest,source.digest)
                rect = page.get_image_rects(page.get_images()[0][0])[0]
                self.assertLess(abs(rect.width/rect.height-pix.width/pix.height),.002)


if __name__ == '__main__':
    unittest.main()
