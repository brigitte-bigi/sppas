# -*- coding: utf8 -*-
"""
:filename: tests.resources.test_resourcefile.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test of the reading and the writing of the file of a resource.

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
from unittest import mock

from sppas.src.resources.resourcefile import sppasResourceFile

from .folder_case import FolderTestCase

# ---------------------------------------------------------------------------


class TestResourceFile(FolderTestCase):
    """The file of a resource."""

    def test_read_lines(self):
        """The mark of the encoding is not in the lines, whatever their number."""
        for content, lines in (("", []), ("\ufeffé", ["é"]), ("\ufeffa\r\n\n夾\n", ["a\r\n", "\n", "夾\n"])):
            self.assertEqual(lines, sppasResourceFile(self.write(content)).read_lines())

    # -----------------------------------------------------------------------

    def test_write(self):
        """The content is replaced, and there is no other file in the folder."""
        filename = self.write("former")
        sppasResourceFile(filename).write_text("é夾\n")
        self.assertEqual("é夾\n", self.read("test.txt"))
        sppasResourceFile(filename).write(b"ab")
        self.assertEqual("ab", self.read("test.txt"))
        self.assertEqual(["test.txt"], os.listdir(self.folder))

    # -----------------------------------------------------------------------

    def test_a_write_which_fails(self):
        """The file is still the one it was, and there is no other file in the folder."""
        resource = sppasResourceFile(self.write("former"))
        with mock.patch("os.replace", side_effect=PermissionError):
            with self.assertRaises(PermissionError):
                resource.write(b"ab")
        with self.assertRaises(UnicodeEncodeError):
            resource.write_text("\ud800")
        self.assertEqual("former", self.read("test.txt"))
        self.assertEqual(["test.txt"], os.listdir(self.folder))
