# -*- coding: UTF-8 -*-
"""
:filename: tests.wkps.test_wio_readwrite.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the reader/writer of any format of workspace.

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
import sppas

import unittest
from unittest import mock
from sppas.core.config import sg
from sppas.core.coreutils import IOExtensionError, sppasTypeError
from sppas.src.wkps.wio.basewkpio import sppasBaseWkpIO
from sppas.src.wkps.wio.wkpreadwrite import sppasWkpRW, WkpFormatProperty
from sppas.src.wkps.wio.wjson import sppasWJSON
from sppas.src.wkps.fileref import sppasCatReference, sppasRefAttribute
from sppas.src.wkps.workspace import sppasWorkspace

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class testSppasWkpRW(unittest.TestCase):

    def setUp(self):
        self.rw = sppasWkpRW(os.path.join(DATA, 'save.wjson'))
        self.wkp = sppasWJSON()
        self.r1 = sppasCatReference("ref1")
        self.r1.append(sppasRefAttribute('initials', 'AB'))
        self.r1.append(sppasRefAttribute('sex', 'F'))
        self.att = sppasRefAttribute("att")
        self.file = os.path.join(DATA, '0001.txt')

    # -------------------------------------------------------------------------

    def test_extensions(self):
        a = self.rw.extensions()
        self.assertEqual(len(a), len(sppasWkpRW.WORKSPACE_TYPES))

    # -------------------------------------------------------------------------

    def test_read(self):
        # WJSON
        ws = self.rw.read()
        self.assertEqual(type(ws), sppasWJSON)

        # save.wjson contains 2 paths: samples-eng with 5 file roots
        # and samples-fra with 14 file roots.
        paths = ws.get_paths()
        self.assertEqual(2, len(paths))
        self.assertEqual(5, len(paths[0]))
        self.assertEqual(14, len(paths[1]))

    # -------------------------------------------------------------------------

    def test_create_wkp_from_extension(self):
        self.assertEqual(type(self.rw.create_wkp_from_extension("test.wjson")), sppasWJSON)

    # -------------------------------------------------------------------------

    def test_write(self):
        self.assertEqual(type(self.rw.read()), type(self.wkp))

# ---------------------------------------------------------------------------


class TestReadWriteFiles(FolderTestCase):
    """A workspace is written then read with the format of its extension."""

    def test_write_and_read(self):
        wkp = sppasWorkspace("corpus")
        wkp.add_file(self.write("content", "a.wav"))
        wkp.add_ref(sppasCatReference("spk1"))
        for name in ("corpus.wjson", "corpus2.WJSON"):
            rw = sppasWkpRW(self.path_of(name))
            self.assertIsInstance(rw.write(wkp), sppasWJSON)
            read = rw.read()
            self.assertEqual("corpus", read.id)
            self.assertEqual(wkp.paths, read.paths)
            self.assertEqual(wkp.refs, read.refs)

    # -----------------------------------------------------------------------

    def test_unknown_extension(self):
        for name in ("corpus.txt", "corpus"):
            with self.assertRaises(IOExtensionError):
                sppasWkpRW(self.path_of(name)).read()
            with self.assertRaises(IOExtensionError):
                sppasWkpRW(self.path_of(name)).write(sppasWorkspace())

    # -----------------------------------------------------------------------

    def test_default_extension(self):
        self.assertEqual("wjson", sppasWkpRW.default_extension())
        self.assertIn(sppasWkpRW.default_extension(), sppasWkpRW.extensions())

# ---------------------------------------------------------------------------


class TestBaseWkpIO(unittest.TestCase):
    """The base class of the readers and writers."""

    def test_base(self):
        wkp = sppasBaseWkpIO()
        self.assertEqual(36, len(wkp.id))
        self.assertEqual("corpus", sppasBaseWkpIO("corpus").id)
        self.assertEqual("und", wkp.software)
        self.assertIsNone(wkp.default_extension)
        self.assertFalse(sppasBaseWkpIO.detect("name"))
        for method in (wkp.read, wkp.write):
            with self.assertRaises(NotImplementedError):
                method("name")

    # -----------------------------------------------------------------------

    def test_set(self):
        wkp = sppasBaseWkpIO()
        with self.assertRaises(sppasTypeError):
            wkp.set("corpus")
        other = sppasWorkspace("corpus")
        other.add_ref(sppasCatReference("corpus"))
        wkp.set(other)
        self.assertEqual("corpus", wkp.id)
        self.assertEqual(other.refs, wkp.refs)

# ---------------------------------------------------------------------------


class TestWkpFormatProperty(unittest.TestCase):
    """The properties of a format."""

    def test_properties(self):
        for extension in ("wjson", ".wjson", "WJSON"):
            fmt = WkpFormatProperty(extension)
            self.assertEqual(".wjson", fmt.get_extension().lower())
            self.assertEqual(sg.__name__, fmt.get_software())
            self.assertTrue(fmt.get_reader())
            self.assertTrue(fmt.get_writer())
        self.assertEqual("WkpFormatProperty() of extension .wjson", "{:s}".format(WkpFormatProperty("wjson")))

    # -----------------------------------------------------------------------

    def test_format_which_is_neither_read_nor_written(self):
        with mock.patch.dict(sppasWkpRW.WORKSPACE_TYPES, {"base": sppasBaseWkpIO}):
            fmt = WkpFormatProperty("base")
        self.assertFalse(fmt.get_reader())
        self.assertFalse(fmt.get_writer())
        self.assertEqual("und", fmt.get_software())
