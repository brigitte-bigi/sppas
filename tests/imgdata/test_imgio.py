"""
:filename: sppas.src.imgdata.tests.test_imgio.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the coords reader/writer.

.. _This file is part of SPPAS: https://sppas.org/
..
    -------------------------------------------------------------------------

     ######   ########   ########      ###      ######
    ##    ##  ##     ##  ##     ##    ## ##    ##    ##     the automatic
    ##        ##     ##  ##     ##   ##   ##   ##            annotation
     ######   ########   ########   ##     ##   ######        and
          ##  ##         ##         #########        ##        analysis
    ##    ##  ##         ##         ##     ##  ##    ##         of speech
     ######   ##         ##         ##     ##   ######

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
    Laboratoire Parole et Langage, Aix-en-Provence, France

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU Affero General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU Affero General Public License for more details.

    You should have received a copy of the GNU Affero General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.

    This banner notice must not be removed.

    -------------------------------------------------------------------------

"""

import os
import shutil
import tempfile
import unittest

from sppas.core.config import paths
from sppas.src.anndata import sppasXRA
from sppas.src.imgdata import sppasCoords
from sppas.src.imgdata import sppasImage
from sppas.src.imgdata import sppasCoordsReader
from sppas.src.imgdata import sppasCoordsImageWriter

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# a JPG image has no transparency, so shape is 3
IMAGE = os.path.join(DATA, "BrigitteBigiSlovenie2016.jpg")

# ---------------------------------------------------------------------------


class TestCoordsReaderWriter(unittest.TestCase):

    def tearDown(self):
        if os.path.exists("test.csv"):
            os.remove("test.csv")
        if os.path.exists("test.xra"):
            os.remove("test.xra")

    def test_write_param(self):
        img = sppasImage(filename=IMAGE)
        c = sppasCoords(10, 20, 640, 480, 0.6)
        w = sppasCoordsImageWriter()
        with self.assertRaises(TypeError):
            w.write(IMAGE, [c], "yyy")
        with self.assertRaises(TypeError):
            w.write(img, "coords", "yyy")

        # disable all outputs
        w.set_options(csv=False, xra=False, tag=False, crop=False, width=None, height=None)
        # Appropriate parameters
        w.write(img, [c], "any.jpg")

    def test_write_csv(self):
        img = sppasImage(filename=IMAGE)
        c1 = sppasCoords(10, 20, 640, 480, 0.6)
        w = sppasCoordsImageWriter()
        w.set_options(csv=True, xra=False, tag=False, crop=False, width=None, height=None)

        # Create a CSV file and write one coords
        w.write(img, [c1], "test.jpg")
        self.assertTrue(os.path.exists("test.csv"))
        with open("test.csv", "r") as f:
            lines = f.readlines()
        self.assertEqual(1, len(lines))
        tab = lines[0].split(w.get_csv_sep())
        self.assertEqual(8, len(tab))
        self.assertEqual(0.6, float(tab[1]))
        self.assertEqual("10", tab[2])
        self.assertEqual("20", tab[3])
        self.assertEqual("640", tab[4])
        self.assertEqual("480", tab[5])
        self.assertEqual("test.jpg", tab[6])

        # Append a new line into the same file
        c2 = sppasCoords(15, 25, 640, 480, 0.66)
        w.write(img, [c2], "test.jpg")
        with open("test.csv", "r") as f:
            lines = f.readlines()
        self.assertEqual(2, len(lines))
        tab = lines[1].split(w.get_csv_sep())
        self.assertEqual(8, len(tab))
        self.assertEqual(0.66, float(tab[1]))
        self.assertEqual("15", tab[2])
        self.assertEqual("25", tab[3])
        self.assertEqual("640", tab[4])
        self.assertEqual("480", tab[5])
        self.assertEqual("test.jpg", tab[6])

    def test_write_xra(self):
        img = sppasImage(filename=IMAGE)
        c1 = sppasCoords(10, 20, 640, 480, 0.6)
        w = sppasCoordsImageWriter()
        w.set_options(csv=False, xra=True, tag=False, crop=False, width=None, height=None)

        # Create an XRA file and write one coords
        w.write(img, [c1], "test.jpg")
        self.assertTrue(os.path.exists("test.xra"))

        # Append a new coord into the same file
        c2 = sppasCoords(15, 25, 640, 480, 0.66)
        w.write(img, [c2], "test.jpg")

        # Read content and check it
        xra = sppasXRA("test")
        xra.read("test.xra")
        self.assertEqual(len(xra), 1)     # one tier
        self.assertEqual(len(xra[0]), 2)  # 2 annotations in the tier
        t1 = xra[0][0].get_labels()[0].get_best()  # sppasTag
        p1 = t1.get_typed_content()                # sppasFuzzyRect
        self.assertEqual(p1.get_midpoint(), (10, 20, 640, 480))
        s1 = xra[0][0].get_labels()[0].get_score(t1)
        self.assertEqual(s1, 0.6)
        t2 = xra[0][1].get_labels()[0].get_best()
        p2 = t2.get_typed_content()  # sppasFuzzyRect
        self.assertEqual(p2.get_midpoint(), (15, 25, 640, 480))
        s1 = xra[0][1].get_labels()[0].get_score(t2)
        self.assertEqual(s1, 0.66)

    def test_write_read_csv(self):
        img = sppasImage(filename=IMAGE)
        c1 = sppasCoords(10, 20, 640, 480, 0.6)
        c2 = sppasCoords(15, 25, 640, 480, 0.66)

        w = sppasCoordsImageWriter()
        w.set_options(csv=True, xra=False, tag=False, crop=False, width=None, height=None)
        w.write(img, [c1], "test.jpg")
        w.write(img, [c2], "test.jpg")
        w.write(img, [c1, c2], "test")
        self.assertTrue(os.path.exists("test.csv"))
        reader = sppasCoordsReader("test.csv")
        self.assertEqual(len(reader.coords), 4)
        self.assertEqual(len(reader.names), 4)
        self.assertEqual(reader.coords[0], c1)
        self.assertEqual(reader.coords[1], c2)
        self.assertEqual(reader.coords[2], c1)
        self.assertEqual(reader.coords[3], c2)

    def test_write_read_xra(self):
        img = sppasImage(filename=IMAGE)
        c1 = sppasCoords(10, 20, 640, 480, 0.6)
        c2 = sppasCoords(15, 25, 640, 480, 0.66)

        w = sppasCoordsImageWriter()
        w.set_options(csv=False, xra=True, tag=False, crop=False, width=None, height=None)
        w.write(img, [c1], "test.jpg")
        w.write(img, [c2], "test.jpg")
        w.write(img, [c1, c2], "test")
        self.assertTrue(os.path.exists("test.xra"))
        reader = sppasCoordsReader("test.xra")
        self.assertEqual(len(reader.coords), 4)
        self.assertEqual(len(reader.names), 4)
        self.assertEqual(reader.coords[0], c1)
        self.assertEqual(reader.coords[1], c2)
        self.assertEqual(reader.coords[2], c1)
        self.assertEqual(reader.coords[3], c2)

# ---------------------------------------------------------------------------


class TestCoordsFiles(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.c1 = sppasCoords(1, 2, 30, 40, 0.5)
        self.c2 = sppasCoords(5, 6, 7, 8)
        self.c3 = sppasCoords(9, 10, 11, 12, 1.)
        self.img = sppasImage(0).blank_image(100, 80)

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def get_path(self, name):
        return os.path.join(self.temp, name)

    # -----------------------------------------------------------------------

    def read_csv(self, content):
        """Return the reader of a CSV file with the given content."""
        with open(self.get_path("read.csv"), "w", encoding="utf-8") as f:
            f.write(content)
        return sppasCoordsReader(self.get_path("read.csv"))

    # -----------------------------------------------------------------------

    def test_csv_nested_coords(self):
        """One line for each of the coords, with its image name."""
        filename = self.get_path("coords.csv")
        w = sppasCoordsImageWriter()
        w.write_csv_coords([self.c1, [self.c2, self.c3]], filename, "été.jpg")
        with open(filename, "r", encoding="utf-8") as f:
            self.assertEqual(["1;0.500000;1;2;30;40;été.jpg;", "1;0.000000;5;6;7;8;été.jpg;",
                              "2;1.000000;9;10;11;12;été.jpg;"], f.read().splitlines())
        reader = sppasCoordsReader(filename)
        self.assertEqual([self.c1, self.c2, self.c3], reader.coords)
        self.assertEqual(["été.jpg"] * 3, reader.names)

    # -----------------------------------------------------------------------

    def test_csv_names(self):
        """The names and the coords have the same index."""
        reader = self.read_csv("1;0.5;1;2;3;4;a.jpg;\n\nnothing\n2;0.6;5;6;7;8\n3;0.7;5;6;7;8;;\n4;1;5;6;7;8;b.jpg\n")
        self.assertEqual(["a.jpg", "2", "3", "b.jpg"], reader.names)
        self.assertEqual(4, len(reader.coords))
        self.assertEqual([0.5, 0.6, 0.7, 1.], [c.get_confidence() for c in reader.coords])
        self.assertEqual([], self.read_csv("").coords)

    # -----------------------------------------------------------------------

    def test_xra_nested_coords(self):
        filename = self.get_path("coords.xra")
        w = sppasCoordsImageWriter()
        w.write_xra_coords([[self.c1, self.c2], self.c3, (1, 2, 3, 4)], filename, "a.jpg")
        reader = sppasCoordsReader(filename)
        self.assertEqual([self.c1, self.c2, self.c3, (1, 2, 3, 4)], reader.coords)
        self.assertEqual(["a.jpg"] * 4, reader.names)

    # -----------------------------------------------------------------------

    def test_xra_several_tiers(self):
        """The coords are the ones of the default tier of the writer."""
        filename = self.get_path("coords.xra")
        sppasCoordsImageWriter().write_xra_coords([self.c1], filename, "a.jpg")
        trs = sppasXRA("ImageCoordinates")
        trs.read(filename)
        trs.create_tier("Other")
        trs.write(filename)
        self.assertEqual([self.c1], sppasCoordsReader(filename).coords)

    # -----------------------------------------------------------------------

    def test_extension(self):
        filename = self.get_path("coords.txt")
        with open(filename, "w") as f:
            f.write("a")
        with self.assertRaises(Exception) as e:
            sppasCoordsReader(filename)
        self.assertTrue("expected .csv or .xra. Got .txt instead." in str(e.exception))

    # -----------------------------------------------------------------------

    def test_cropped_images(self):
        w = sppasCoordsImageWriter()
        w.set_options(crop=True, width=None, height=None)
        files = w.write_cropped_img(self.img, [[self.c1, self.c2], self.c3], self.get_path("a-face.png"), "-face")
        self.assertEqual([self.get_path("a_{:d}-face.png".format(i)) for i in (1, 2, 3)], files)
        self.assertEqual([(30, 40), (7, 8), (11, 12)], [sppasImage(filename=f).size() for f in files])

# ---------------------------------------------------------------------------


class TestCoordsColors(unittest.TestCase):

    def test_number(self):
        for nb in (0, 1, 10, 100):
            colors = sppasCoordsImageWriter.gen_colors(nb)
            for k in "rgb":
                self.assertEqual(nb, len(colors[k]))
                self.assertTrue(all([0 <= c < 256 for c in colors[k]]))

    # -----------------------------------------------------------------------

    def test_distinct(self):
        """The first colors are always distinct ones."""
        for i in range(20):
            colors = sppasCoordsImageWriter.gen_colors(8)
            for k in "rgb":
                values = sorted(colors[k])
                self.assertGreaterEqual(min([b - a for a, b in zip(values, values[1:])]), 15)

    # -----------------------------------------------------------------------

    def test_tag_many_coords(self):
        """There are as many colors as coords, and the first ones are not changed."""
        img = sppasImage(0).blank_image(600, 100)
        w = sppasCoordsImageWriter()
        before = {k: list(w.get_colors()[k]) for k in "rgb"}
        self.assertEqual(10, len(before["r"]))
        for nb in (11, 25, 60):
            coords = [sppasCoords(i * 9, 10, 5, 5) for i in range(nb)]
            tagged = w.tag_image(img, coords)
            colors = w.get_colors()
            for k in "rgb":
                self.assertEqual(before[k], colors[k][:10])
                self.assertGreaterEqual(len(colors[k]), nb)
            for i in range(nb):
                expected = [colors["r"][i], colors["g"][i], colors["b"][i]]
                self.assertEqual(sorted(expected), sorted(tagged[10, i * 9].tolist()[:3]))

# ---------------------------------------------------------------------------


class TestWriterOptions(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.mkdtemp()
        self.img = sppasImage(0).blank_image(100, 80, white=True)
        self.coords = [sppasCoords(10, 20, 40, 30, 0.5), sppasCoords(60, 20, 20, 30)]

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def test_default(self):
        options = sppasCoordsImageWriter().options
        self.assertEqual((False, True, False, False), (options.get_csv_output(), options.get_xra_output(),
                                                       options.get_tag_output(), options.get_crop_output()))
        self.assertEqual((0, 0), options.get_size())

    # -----------------------------------------------------------------------

    def test_set_options(self):
        w = sppasCoordsImageWriter()
        w.set_options(csv=True, xra=False, tag=True, crop=True, width=50, height=40)
        for i in range(2):
            self.assertEqual((True, False, True, True), (w.options.get_csv_output(), w.options.get_xra_output(),
                                                         w.options.get_tag_output(), w.options.get_crop_output()))
            self.assertEqual((50, 40), (w.get_width(), w.get_height()))
            # nothing is changed
            w.set_options()

    # -----------------------------------------------------------------------

    def test_write_all(self):
        """The names of the created files are returned."""
        w = sppasCoordsImageWriter()
        w.set_options(csv=True, xra=True, tag=True, crop=True, width=None, height=None)
        self.assertTrue(w.set_xra_tiername("Faces"))
        self.assertFalse(w.set_xra_tiername("Other"))
        files = w.write(self.img, self.coords, os.path.join(self.temp, "a-face.png"), "-face")
        self.assertEqual(["a-face.csv", "a-face.png", "a-face.xra", "a_1-face.png", "a_2-face.png"],
                         sorted([os.path.basename(f) for f in files]))
        self.assertEqual(sorted([os.path.basename(f) for f in files]), sorted(os.listdir(self.temp)))
        sizes = [sppasImage(filename=os.path.join(self.temp, f)).size()
                 for f in ("a-face.png", "a_1-face.png", "a_2-face.png")]
        self.assertEqual([(100, 80), (40, 30), (20, 30)], sizes)
        self.assertFalse(sppasImage(filename=os.path.join(self.temp, "a-face.png")) == self.img)

        trs = sppasXRA("ImageCoordinates")
        trs.read(os.path.join(self.temp, "a-face.xra"))
        self.assertEqual("Faces", trs[0].get_name())
        reader = sppasCoordsReader(os.path.join(self.temp, "a-face.xra"))
        self.assertEqual([0.5, 0.], [c.get_confidence() for c in reader.coords])

    # -----------------------------------------------------------------------

    def test_write_resized(self):
        w = sppasCoordsImageWriter()
        w.set_options(csv=False, xra=False, tag=True, crop=True, width=50, height=20)
        files = w.write(self.img, self.coords, os.path.join(self.temp, "a.png"))
        # Only the cropped images are resized, not the tagged one
        self.assertEqual([(100, 80), (50, 20), (50, 20)], [sppasImage(filename=f).size() for f in files])

    # -----------------------------------------------------------------------

    def test_tag(self):
        """The given colors are used, and None is ignored."""
        w = sppasCoordsImageWriter()
        coords = [None, self.coords[1]]
        img = w.tag_image(self.img, coords, [(1, 2, 3), (4, 5, 6)])
        self.assertEqual([4, 5, 6], img[20, 65].tolist()[:3])
        self.assertEqual([255, 255, 255], img[20, 15].tolist()[:3])
        self.assertTrue(w.tag_image(self.img, None) == self.img)
