"""
:filename: sppas.src.imgdata.tests.test_users.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of what reads the files of sights.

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
import subprocess
import sys
import tempfile
import unittest

from sppas.core.config import paths
from sppas.src.anndata import sppasXRA
from sppas.src.annotations.FaceSights import sppasFaceSightsImageWriter
from sppas.src.annotations.FaceSights.imgsightswriter import sppasImageFaceSightsReader
from sppas.src.annotations.HandPose import sppasHandsSightsImageWriter
from sppas.src.imgdata import sppasImage
from sppas.src.imgdata import sppasImageSightsReader
from sppas.src.imgdata import sppasSights

# ---------------------------------------------------------------------------

SCRIPT = os.path.join(paths.sppas, "scripts", "img_tag_sights.py")

# ---------------------------------------------------------------------------


class TestSightsWriters(unittest.TestCase):
    """The files of the annotations of faces and hands can be read."""

    def setUp(self):
        self.temp = tempfile.mkdtemp()

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def write(self, writer, nb, extension):
        """Write a file with some sights, and return them and the filename."""
        sights = sppasSights(nb)
        for i in range(nb):
            sights.set_sight(i, 10 + (7 * i) % 200, 20 + (11 * i) % 150)
        filename = os.path.join(self.temp, "sights" + extension)
        if extension == ".csv":
            writer.write_csv_coords([sights], filename, "image.png")
        else:
            writer.write_xra_coords([sights], filename, "image.png")
        return sights, filename

    # -----------------------------------------------------------------------

    def test_read(self):
        for writer, nb in ((sppasFaceSightsImageWriter(), 68), (sppasHandsSightsImageWriter(), 21)):
            for extension in (".csv", ".xra"):
                sights, filename = self.write(writer, nb, extension)
                read = sppasImageSightsReader(filename).sights
                self.assertEqual(1, len(read))
                self.assertEqual(sights.get_x(), read[0].get_x())
                self.assertEqual(sights.get_y(), read[0].get_y())
                os.remove(filename)

    # -----------------------------------------------------------------------

    def create_sights(self, nb, with_z):
        """Return sights with scores, and with z values or not."""
        sights = sppasSights(nb)
        for i in range(nb):
            z = None
            if with_z is True:
                z = i - 3
            sights.set_sight(i, 10 + i, 20 + i, z, round(0.5 + (i / 200.), 3))
        return sights

    # -----------------------------------------------------------------------

    def test_scores_and_z(self):
        """The scores are in the XRA file, and the z of the hands."""
        for writer, nb, with_z in ((sppasFaceSightsImageWriter(), 68, False),
                                   (sppasHandsSightsImageWriter(), 21, False),
                                   (sppasHandsSightsImageWriter(), 21, True)):
            sights = self.create_sights(nb, with_z)
            filename = os.path.join(self.temp, "sights.xra")
            writer.write_xra_coords([sights], filename, "image.png")
            read = sppasImageSightsReader(filename).sights
            self.assertEqual(1, len(read))
            self.assertEqual(list(sights), list(read[0]))
            os.remove(filename)

    # -----------------------------------------------------------------------

    def test_missing_z(self):
        """Only some of the sights have a z."""
        sights = self.create_sights(33, True)
        for i in (15, 32):
            sights.set_sight_z(i, None)
        writer = sppasHandsSightsImageWriter()
        for extension, write in ((".csv", writer.write_csv_coords), (".xra", writer.write_xra_coords)):
            filename = os.path.join(self.temp, "body" + extension)
            write([sights], filename, "image.png")
            read = sppasImageSightsReader(filename).sights
            self.assertEqual(1, len(read))
            self.assertEqual(sights.get_x(), read[0].get_x())
            self.assertEqual(sights.get_z(), read[0].get_z())

    # -----------------------------------------------------------------------

    def test_keys_of_hands(self):
        """The key of a sight has the index of the hand, then the one of the sight."""
        hands = [self.create_sights(3, True), self.create_sights(3, True)]
        hands[1].set_sight(1, 100, 200, 300, 0.1)
        filename = os.path.join(self.temp, "hands.xra")
        writer = sppasHandsSightsImageWriter()
        for coords, expected in (
                ([hands], ["0_0_sight00", "0_0_sight01", "0_0_sight02", "0_1_sight00", "0_1_sight01", "0_1_sight02"]),
                (hands, ["0_sight00", "0_sight01", "0_sight02", "1_sight00", "1_sight01", "1_sight02"])):
            writer.write_xra_coords(coords, filename, "image.png")
            xra = sppasXRA()
            xra.read(filename)
            self.assertEqual(["ImgSights0"], [tier.get_name() for tier in xra])
            self.assertEqual(expected, [label.get_key() for label in xra[0][0].get_labels()])
            read = sppasImageSightsReader(filename).sights
            self.assertEqual([list(sights) for sights in hands], [list(sights) for sights in read])
            os.remove(filename)

    # -----------------------------------------------------------------------

    def test_face_reader(self):
        """The CSV file of the sights of faces, with or without scores."""
        writer = sppasFaceSightsImageWriter()
        for img_name in ("image.png", ""):
            with_scores = self.create_sights(68, False)
            some_scores = with_scores.copy()
            some_scores.set_sight_score(4, None)
            without = sppasSights(68)
            for i in range(68):
                without.set_sight(i, 10 + i, 20 + i)
            all_sights = [with_scores, some_scores, without]
            filename = os.path.join(self.temp, "faces.csv")
            writer.write_csv_coords(all_sights, filename, img_name)
            read = sppasImageFaceSightsReader(filename).sights
            self.assertEqual([list(s) for s in all_sights], [list(s) for s in read])
            os.remove(filename)

    # -----------------------------------------------------------------------

    def test_script(self):
        """The script img_tag_sights draws the sights of a CSV or XRA file."""
        for extension in (".csv", ".xra"):
            _, filename = self.write(sppasHandsSightsImageWriter(), 21, extension)
            output = os.path.join(self.temp, "tagged.png")
            result = subprocess.run([sys.executable, SCRIPT, "-s", filename, "-o", output, "--quiet"],
                                    stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
            self.assertEqual(0, result.returncode, result.stderr)
            self.assertGreater(sppasImage(filename=output).width, 100)
            os.remove(output)
