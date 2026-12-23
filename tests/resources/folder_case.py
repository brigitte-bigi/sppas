# -*- coding: utf8 -*-
"""
:filename: tests.resources.folder_case.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The temporary folder of the tests which read and write files.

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
import tempfile
import unittest

# ---------------------------------------------------------------------------


class FolderTestCase(unittest.TestCase):
    """A test which reads and writes its files in a temporary folder."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    # -----------------------------------------------------------------------

    def path_of(self, name):
        """Return the name of a file of the temporary folder, with its path."""
        return os.path.join(self.folder, name)

    # -----------------------------------------------------------------------

    def write(self, content, name="test.txt"):
        """Write a file in the temporary folder, and return its name with its path.

        :param content: (str|bytes) A text is written in UTF-8
        :param name: (str) The name of the file

        """
        if isinstance(content, str) is True:
            content = content.encode("utf-8")
        with open(self.path_of(name), "wb") as fd:
            fd.write(content)

        return self.path_of(name)

    # -----------------------------------------------------------------------

    def read(self, name):
        """Return the content of a file of the temporary folder (str)."""
        with open(self.path_of(name), "rb") as fd:
            return fd.read().decode("utf-8")

    # -----------------------------------------------------------------------

    @staticmethod
    def make_older(filename):
        """Give a file a date which is before the one of any other file."""
        os.utime(filename, (0, 0))
