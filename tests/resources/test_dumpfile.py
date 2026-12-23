# -*- coding: utf8 -*-
"""
:filename: tests.resources.test_dumpfile.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test of dumping dictionaries.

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
import unittest

from sppas.src.resources.dumpfile import sppasDumpFile
from sppas.src.resources.resourcesexc import DumpExtensionError

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------


class TestDumpFile(unittest.TestCase):

    def test_extension(self):
        dp = sppasDumpFile("E://data/toto.txt")
        self.assertEqual(dp.get_dump_extension(), sppasDumpFile.DUMP_FILENAME_EXT)
        dp.set_dump_extension(".DUMP")
        self.assertEqual(dp.get_dump_extension(), ".DUMP")
        dp.set_dump_extension("DUMP")
        self.assertEqual(dp.get_dump_extension(), ".DUMP")
        dp.set_dump_extension()
        self.assertEqual(dp.get_dump_extension(), sppasDumpFile.DUMP_FILENAME_EXT)
        with self.assertRaises(DumpExtensionError):
            dp.set_dump_extension(".txt")
        with self.assertRaises(DumpExtensionError):
            dp.set_dump_extension(".TXT")
        with self.assertRaises(DumpExtensionError):
            dp.set_dump_extension("TXT")

    def test_filename(self):
        dp = sppasDumpFile("E://data/toto.txt")
        self.assertEqual(dp.get_dump_filename(), "E://data/toto.dump")
        self.assertFalse(dp.has_dump())

    def test_the_extension_of_the_constructor(self):
        """It is the default one if it is empty, and it is not the one of the file."""
        self.assertEqual("toto.bin", sppasDumpFile("toto.txt", "bin").get_dump_filename())
        self.assertEqual("toto.bin", sppasDumpFile("toto.txt", ".bin").get_dump_filename())
        for extension in ("", "."):
            self.assertEqual("toto.dump", sppasDumpFile("toto.txt", extension).get_dump_filename())
        for filename, extension in (("toto.txt", "txt"), ("toto.dump", ""), ("toto.DUMP", "")):
            with self.assertRaises(DumpExtensionError):
                sppasDumpFile(filename, extension)

    def test_an_extension_which_is_refused(self):
        """The extension is still the one it was."""
        dp = sppasDumpFile("toto.txt", "bin")
        with self.assertRaises(DumpExtensionError) as raised:
            dp.set_dump_extension("txt")
        self.assertIn(".txt", str(raised.exception))
        self.assertEqual(".bin", dp.get_dump_extension())

    def test_set_filename(self):
        """The name of the dump follows the one of the file."""
        dp = sppasDumpFile("toto.txt", "bin")
        for filename, expected in (("titi.txt", "titi.bin"), ("titi", "titi.bin"), ("a.b/titi", "a.b/titi.bin"),
                                   ("a.b.txt", "a.b.bin")):
            dp.set_filename(filename)
            self.assertEqual(expected, dp.get_dump_filename())

    @unittest.expectedFailure
    def test_set_the_filename_of_a_dump(self):
        """The dump would be written in place of the file."""
        with self.assertRaises(DumpExtensionError):
            sppasDumpFile("toto.txt").set_filename("toto.dump")

# ---------------------------------------------------------------------------


class TestDumpFileData(FolderTestCase):
    """What is written in a dump file, and read in it."""

    DATA = {"夾": "k-6-p", "été": ["e", 1], "a": None}

    def setUp(self):
        super().setUp()
        self.filename = self.write("content")
        self.dump = sppasDumpFile(self.filename)

    def test_save_then_load(self):
        """The data are the same ones, in the same order."""
        self.assertFalse(self.dump.has_dump())
        self.assertIsNone(self.dump.load_from_dump())

        self.assertTrue(self.dump.save_as_dump(TestDumpFileData.DATA))
        self.make_older(self.filename)
        self.assertTrue(self.dump.has_dump())
        loaded = self.dump.load_from_dump()
        self.assertEqual(TestDumpFileData.DATA, loaded)
        self.assertEqual(list(TestDumpFileData.DATA), list(loaded))
        self.assertEqual(["test.dump", "test.txt"], sorted(os.listdir(self.folder)))
        self.assertEqual("content", self.read("test.txt"))

    def test_a_dump_which_is_not_newer(self):
        """It is not loaded, and it is not removed."""
        self.dump.save_as_dump(TestDumpFileData.DATA)
        for date in (100, 200):
            os.utime(self.filename, (200, 200))
            os.utime(self.path_of("test.dump"), (date, date))
            self.assertFalse(self.dump.has_dump())
            self.assertIsNone(self.dump.load_from_dump())
        self.assertTrue(os.path.exists(self.path_of("test.dump")))

        os.utime(self.path_of("test.dump"), (201, 201))
        self.assertTrue(self.dump.has_dump())
        self.assertEqual(TestDumpFileData.DATA, self.dump.load_from_dump())

    def test_a_folder_is_not_a_dump(self):
        """Even if it has the name of the dump."""
        os.mkdir(self.path_of("test.dump"))
        self.make_older(self.filename)
        self.assertFalse(self.dump.has_dump())
        self.assertFalse(self.dump.save_as_dump(TestDumpFileData.DATA))

    def test_a_dump_which_is_not_readable(self):
        """It is removed, and the file stays."""
        self.make_older(self.filename)
        for content in ("", "not a dump"):
            self.write(content, "test.dump")
            with self.assertLogs(level="INFO") as logs:
                self.assertIsNone(self.dump.load_from_dump())
            self.assertEqual(1, len(logs.output))
            self.assertEqual(["test.txt"], os.listdir(self.folder))

    @unittest.expectedFailure
    def test_a_file_which_is_missing(self):
        """Its dump is not up-to-date."""
        self.dump.save_as_dump(TestDumpFileData.DATA)
        os.remove(self.filename)
        self.assertFalse(self.dump.has_dump())

    def test_a_dump_which_is_not_written(self):
        """The error is logged."""
        dump = sppasDumpFile(os.path.join(self.folder, "missing", "test.txt"))
        with self.assertLogs(level="INFO") as logs:
            self.assertFalse(dump.save_as_dump(TestDumpFileData.DATA))
        self.assertIn("test.dump", logs.output[0])
        self.assertFalse(self.dump.save_as_dump(lambda: None))

    @unittest.expectedFailure
    def test_a_save_which_fails(self):
        """The dump is still the one it was."""
        self.dump.save_as_dump(TestDumpFileData.DATA)
        self.make_older(self.filename)
        self.assertFalse(self.dump.save_as_dump(lambda: None))
        self.assertEqual(TestDumpFileData.DATA, self.dump.load_from_dump())
