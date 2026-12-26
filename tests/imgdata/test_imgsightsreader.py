"""
:filename: sppas.src.imgdata.tests.test_imgsightsreader.py
:author:   Florian Lopitaux
:contact:  contact@sppas.org
:summary:  Tests of the image sights reader class.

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

    Copyright (C) 2011-2026  Brigitte Bigi, CNRS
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
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasExtensionReadError
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasXRA

from sppas.src.imgdata import sppasSights
from sppas.src.imgdata import sppasImageSightsReader

# ---------------------------------------------------------------------------

XRA_FILE = os.path.join(paths.resources, "cuedspeech", "brigitte_1-hands.xra")
CSV_FILE = os.path.join(paths.resources, "cuedspeech", "brigitte_1-hands.csv")

# ---------------------------------------------------------------------------


class TestImageSightsReader(unittest.TestCase):

    # ---------------------------------------------------------------------------
    # Exceptions
    # ---------------------------------------------------------------------------

    def test_init_exceptions(self):
        # input file parameter wrong type case
        with self.assertRaises(sppasTypeError):
            sppasImageSightsReader(4)

        # csv separator parameter wrong type case
        with self.assertRaises(sppasTypeError):
            sppasImageSightsReader(CSV_FILE, csv_separator=4)

        # input file doesn't exist
        with self.assertRaises(sppasIOError):
            sppasImageSightsReader("ghost_file.xra")

        # input file wrong file extension case
        with self.assertRaises(sppasExtensionReadError):
            sppasImageSightsReader(os.path.join(paths.demo, "demo.mp4"))

    # ---------------------------------------------------------------------------
    # XRA file
    # ---------------------------------------------------------------------------

    def test_load_xra_file(self):
        image_sights = sppasImageSightsReader(XRA_FILE)

        self.assertNotEqual(0, len(image_sights.sights))

        for current_sight in image_sights.sights:
            self.assertIsInstance(current_sight, sppasSights)

    # ---------------------------------------------------------------------------
    # CSV file
    # ---------------------------------------------------------------------------

    def test_load_csv_file(self):
        image_sights = sppasImageSightsReader(CSV_FILE)

        self.assertNotEqual(0, len(image_sights.sights))

        for current_sight in image_sights.sights:
            self.assertIsInstance(current_sight, sppasSights)

# ---------------------------------------------------------------------------


class TestSightsFiles(unittest.TestCase):
    """Read files with the format of the writers of sights."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def read_csv(self, content, separator=";"):
        """Return the sights of a CSV file with the given content."""
        filename = os.path.join(self.temp, "sights.csv")
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return sppasImageSightsReader(filename, separator).sights

    # -----------------------------------------------------------------------

    def read_xra(self, *keys):
        """Return the sights of an XRA file with the given keys of labels."""
        trs = sppasXRA("Sights")
        tier = trs.create_tier("Tier")
        labels = list()
        for i, key in enumerate(keys):
            label = sppasLabel(sppasTag((10 + i, 20 + i), tag_type="point"), 0.5)
            label.set_key(key)
            labels.append(label)
        tier.create_annotation(sppasLocation(sppasPoint(1)), labels)
        filename = os.path.join(self.temp, "sights.xra")
        trs.write(filename)
        return sppasImageSightsReader(filename).sights

    # -----------------------------------------------------------------------

    def test_csv(self):
        sights = self.read_csv("1;1;1;2;10;11;20;21;été.png;\n1;0.5;1;1;5;6;\n")
        self.assertEqual(["sppasSights[(10,20), (11,21)]", "sppasSights[(5,6)]"], [str(s) for s in sights])

    # -----------------------------------------------------------------------

    def test_csv_z(self):
        sights = self.read_csv("1,1,1,2,10,11,20,21,30,31,a.png,\n", ",")
        self.assertEqual("sppasSights[(10,20,30), (11,21,31)]", str(sights[0]))
        # one of the sights has no z
        for content, expected in (("none;-31", [None, -31]), ("30;none", [30, None])):
            sights = self.read_csv("1;1;1;2;10;11;20;21;" + content + ";a.png;\n")
            self.assertEqual(expected, sights[0].get_z())
        # the columns are the scores, and one is missing
        sights = self.read_csv("1;1;1;2;10;11;20;21;none;0.6;a.png;\n")
        self.assertIsNone(sights[0].get_z())
        # the columns are the scores
        sights = self.read_csv("1;1;1;2;10;11;20;21;0.5;0.6;a.png;\n")
        self.assertEqual("sppasSights[(10,20), (11,21)]", str(sights[0]))
        # a single sight: the next column is the image name
        sights = self.read_csv("1;1;1;1;10;20;a.png;\n")
        self.assertEqual("sppasSights[(10,20)]", str(sights[0]))

    # -----------------------------------------------------------------------

    def test_csv_no_sights(self):
        self.assertEqual([], self.read_csv(""))
        self.assertEqual([], self.read_csv("\n1;1\n1;1;0;2;10;11;20;21;a.png;\n"))

    # -----------------------------------------------------------------------

    def test_csv_wrong_values(self):
        for content in ("1;1;1;a;10;20", "1;1;1;1;a;20", "1;1;1;1;10;a", "1;1;1;2;10;11;20"):
            with self.assertRaises(sppasTypeError):
                self.read_csv(content)

    # -----------------------------------------------------------------------

    def test_xra(self):
        """The formats of the keys are the ones of the writers."""
        for keys in (("sight 1", "sight 0"), ("0_sight01", "0_sight00"), ("1_0_sight01", "1_0_sight00")):
            sights = self.read_xra(*keys)
            self.assertEqual(1, len(sights))
            self.assertEqual([11, 10], sights[0].get_x())
            self.assertEqual([21, 20], sights[0].get_y())
            self.assertEqual([0.5, 0.5], sights[0].get_score())

    # -----------------------------------------------------------------------

    def test_xra_several_objects(self):
        """There is one sppasSights for each hand or face of an annotation."""
        for key in ("{:d}_sight{:02d}", "0_{:d}_sight{:02d}", "id{:03d}_sight{:02d}"):
            sights = self.read_xra(key.format(1, 0), key.format(1, 1), key.format(1, 2),
                                   key.format(2, 1), key.format(2, 0))
            self.assertEqual([[10, 11, 12], [14, 13]], [s.get_x() for s in sights])
            self.assertEqual([[20, 21, 22], [24, 23]], [s.get_y() for s in sights])

        # the sight with a wrong key is ignored
        sights = self.read_xra("0_sight00", "0_sight01", "wrong", "1_sight00")
        self.assertEqual([[10, 11], [13]], [s.get_x() for s in sights])

        # without sights, or with wrong keys only
        self.assertEqual([[0, 0]], [s.get_x() for s in self.read_xra("a", "b")])

    # -----------------------------------------------------------------------

    def test_xra_many_sights(self):
        """The index can have more than 2 digits, like the ones of a face mesh."""
        sights = self.read_xra(*["sight{:d}".format(i) for i in range(120)])
        self.assertEqual(list(range(10, 130)), sights[0].get_x())

    # -----------------------------------------------------------------------

    def test_xra_wrong_keys(self):
        """The sight is ignored if its key is not valid."""
        for key in (None, "sight", "sight2"):
            sights = self.read_xra("sight0", key)
            self.assertEqual([10, 0], sights[0].get_x())
