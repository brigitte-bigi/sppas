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
import subprocess
import sys
import tempfile
import unittest

from sppas.core.config import paths
from sppas.src.annotations.FaceSights import sppasFaceSightsImageWriter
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
