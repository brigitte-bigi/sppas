"""
:filename: sppas.src.imgdata.tests.test_extensions.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the file extensions of the images.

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

from sppas.src.imgdata import image_extensions
from sppas.src.imgdata import sppasImage
from sppas.ui.filesext import FileAnnotIcon
from sppas.ui.swapp.services.files.files_acceptance import swappDepositAcceptance

# ---------------------------------------------------------------------------


class TestImageExtensions(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.mkdtemp()

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(self.temp)

    # -----------------------------------------------------------------------

    def test_format(self):
        for extension in image_extensions:
            self.assertTrue(extension.startswith("."), extension)
        self.assertEqual(len(image_extensions), len(set(image_extensions)))

    # -----------------------------------------------------------------------

    def test_write_read(self):
        img = sppasImage(0).blank_image(40, 30)
        for extension in (".png", ".jpg", ".bmp", ".ppm", ".tiff", ".webp"):
            self.assertTrue(extension in image_extensions)
            filename = os.path.join(self.temp, "image" + extension)
            img.write(filename)
            self.assertEqual((40, 30), sppasImage(filename=filename).size())

    # -----------------------------------------------------------------------

    def test_interfaces(self):
        """The interfaces accept the images SPPAS reads, and show their icon."""
        accepted = swappDepositAcceptance.extensions()
        icons = FileAnnotIcon()
        for extension in image_extensions:
            self.assertTrue(extension.lower() in accepted, extension)
            self.assertEqual("image", icons.get_icon_name(extension))
