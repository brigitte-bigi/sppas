# -*- coding: UTF-8 -*-
"""
:filename: tests.structs.test_lang.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the resources of a language.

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

import unittest
import os.path

from sppas.core.config import paths

from sppas.src.structs.lang import sppasLangResource
from sppas.src.structs.structsexc import LangTypeError, LangNameError, LangPathError
from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------


class TestLang(unittest.TestCase):

    def setUp(self):
        self.lr = sppasLangResource()

    def test_constant(self):
        self.assertEqual(2, len(sppasLangResource.RESOURCES_TYPES))

    def test_set(self):
        self.assertEqual(self.lr.get_lang(), "")

        with self.assertRaises(LangPathError):
            self.lr.set("file", "wrongpath")

        with self.assertRaises(LangTypeError):
            self.lr.set("wrongtype", "vocab")

        self.lr.set("file", "vocab")
        langlist = self.lr.get_langlist()
        self.assertEqual(0, len(langlist))

        # Tokenization:
        self.lr.set("file", "vocab", "", ".vocab")
        self.assertEqual(os.path.join(paths.resources, "vocab"), self.lr.get_langresource())
        self.lr.set_lang("fra")
        self.assertEqual("fra", self.lr.get_lang())
        self.assertEqual(os.path.join(paths.resources, "vocab", "fra.vocab"), self.lr.get_langresource())
        with self.assertRaises(LangNameError):
            self.lr.set_lang("wrong")

        # Syllabification:
        self.lr.set("file", "syll", "syllConfig-", ".txt")
        self.lr.set_lang("fra")
        self.assertEqual(os.path.join(paths.resources, "syll", "syllConfig-fra.txt"), self.lr.get_langresource())
        with self.assertRaises(LangNameError):
            self.lr.set_lang("wrong")

        # Alignment
        self.lr.set("directory", "models", "models-")
        self.lr.set_lang("fra")
        self.assertEqual(os.path.join(paths.resources, "models", "models-fra"), self.lr.get_langresource())
        with self.assertRaises(LangNameError):
            self.lr.set_lang("wrong")

        # other...
        self.lr.set("directory", "models", "models-", ".txt")
        self.lr.set_lang("fra")
        self.assertEqual(os.path.join(paths.resources, "models", "models-fra"), self.lr.get_langresource())
        with self.assertRaises(LangNameError):
            self.lr.set_lang("wrong")

        # other
        if os.path.exists(os.path.join(paths.resources, "faces")) is True:
            self.lr.set("file", "faces", rname="haarcascade", rext=".png", rlang=False)
            with self.assertRaises(LangNameError):
                self.lr.set_lang("wrong")
            self.lr.set_lang("und")
            self.assertEqual(os.path.join(paths.resources, "faces", "haarcascade"), self.lr.get_langresource())
            self.assertEqual(".png", self.lr.get_resourceext())

    def test_set_cued(self):
        if os.path.exists(os.path.join(paths.resources, "cuedspeech")):
            self.lr.set("file", "cuedspeech", "cueConfig-", ".txt")
            self.assertEqual({"eng", "fra"}, set(self.lr.get_langlist()))
            self.lr.set_lang("fra")
            self.assertEqual(os.path.join(paths.resources, "cuedspeech", "cueConfig-fra.txt"),
                             self.lr.get_langresource())
            with self.assertRaises(LangNameError):
                self.lr.set_lang("wrong")

# ---------------------------------------------------------------------------


class TestLangFolder(FolderTestCase):
    """The languages of the resources of a temporary folder."""

    def setUp(self):
        super(TestLangFolder, self).setUp()
        self.addCleanup(paths.set_resources, paths.resources)
        paths.set_resources(self.folder)
        for name in (
                "vocab/fra.vocab", "vocab/eng.vocab", "vocab/readme.txt", "vocab/old/spa.vocab",
                "syll/syllConfig-fra.txt", "syll/syllConfig-pol.txt", "syll/syllConfig-x-syllConfig-y.txt",
                "syll/readme.txt", "models/models-fra/hmmdefs", "models/models-ita/hmmdefs", "models/other/hmmdefs",
                "models/models-spa.zip"):
            filename = os.path.join(self.folder, *name.split("/"))
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            with open(filename, "w", encoding="utf-8"):
                pass
        self.lr = sppasLangResource()

    # -----------------------------------------------------------------------

    def test_file(self):
        """The languages are the ones of the files of the folder, and not of its sub-folders."""
        self.lr.set("file", "vocab", "", ".vocab")
        self.assertEqual({"fra", "eng"}, set(self.lr.get_langlist()))
        self.assertEqual(2, len(self.lr.get_langlist()))
        self.assertEqual("file", self.lr.get_resourcetype())
        self.assertEqual(".vocab", self.lr.get_resourceext())
        self.assertTrue(self.lr.is_lang_resource())
        for lang in self.lr.get_langlist():
            self.lr.set_lang(lang)
            self.assertTrue(os.path.isfile(self.lr.get_langresource()))

        # Without the extension, the languages are unknown.
        self.lr.set("file", "vocab")
        self.assertEqual([], self.lr.get_langlist())
        self.assertEqual("", self.lr.get_resourceext())
        self.assertEqual(os.path.join(self.folder, "vocab"), self.lr.get_langresource())

    # -----------------------------------------------------------------------

    def test_filename(self):
        """The language is what follows the name of the resource."""
        self.lr.set("file", "syll", "syllConfig-", ".txt")
        self.assertEqual({"fra", "pol", "x-syllConfig-y"}, set(self.lr.get_langlist()))
        for lang in self.lr.get_langlist():
            self.lr.set_lang(lang)
            self.assertTrue(os.path.isfile(self.lr.get_langresource()))

    # -----------------------------------------------------------------------

    def test_directory(self):
        """The languages are the ones of the folders: a file is ignored."""
        self.lr.set("directory", "models", "models-", ".txt")
        self.assertEqual({"fra", "ita"}, set(self.lr.get_langlist()))
        self.assertEqual("", self.lr.get_resourceext())
        for lang in self.lr.get_langlist():
            self.lr.set_lang(lang)
            self.assertTrue(os.path.isdir(self.lr.get_langresource()))
        with self.assertRaises(LangNameError):
            self.lr.set_lang("spa.zip")

        # Without the name, the languages are unknown.
        self.lr.set("directory", "models")
        self.assertEqual([], self.lr.get_langlist())

    # -----------------------------------------------------------------------

    def test_not_a_language(self):
        """The resource does not depend on the language."""
        self.lr.set("file", "syll", "readme.txt", "", False)
        self.assertFalse(self.lr.is_lang_resource())
        self.assertEqual([], self.lr.get_langlist())
        expected = os.path.join(self.folder, "syll", "readme.txt")
        self.assertEqual(expected, self.lr.get_langresource())
        self.lr.set_lang("fra", forced=True)
        self.assertEqual(expected, self.lr.get_langresource())

    # -----------------------------------------------------------------------

    def test_set_lang(self):
        self.lr.set("file", "vocab", "", ".vocab")
        self.lr.set_lang("fra")
        with self.assertRaises(LangNameError) as raised:
            self.lr.set_lang("ita")
        self.assertIn("ita", str(raised.exception))
        self.assertEqual("fra", self.lr.get_lang())
        self.lr.set_lang("ita", forced=True)
        self.assertEqual("ita", self.lr.get_lang())
        self.assertEqual(os.path.join(self.folder, "vocab"), self.lr.get_langresource())
        for lang in ("und", "UND"):
            self.lr.set_lang(lang)
            self.assertEqual("und", self.lr.get_lang())
        self.lr.set_lang(None)
        self.assertEqual("", self.lr.get_lang())

    # -----------------------------------------------------------------------

    def check_default(self, lr):
        """Check if nothing is set."""
        self.assertEqual("", lr.get_lang())
        self.assertEqual([], lr.get_langlist())
        self.assertEqual("", lr.get_langresource())
        self.assertEqual("", lr.get_resourcetype())
        self.assertEqual("", lr.get_resourceext())
        self.assertTrue(lr.is_lang_resource())

    # -----------------------------------------------------------------------

    def test_reset(self):
        self.check_default(self.lr)
        self.lr.set("file", "syll", "readme", ".txt", False)
        self.lr.set_lang("fra", forced=True)
        self.lr.reset()
        self.check_default(self.lr)

    # -----------------------------------------------------------------------

    def test_errors(self):
        """Everything is reset if the type or the path is a wrong one."""
        for error_class, args in ((LangTypeError, ("wrong", "vocab")), (LangPathError, ("file", "wrong"))):
            self.lr.set("file", "vocab", "", ".vocab")
            self.lr.set_lang("fra")
            with self.assertRaises(error_class) as raised:
                self.lr.set(*args)
            self.assertIn("wrong", str(raised.exception))
            self.check_default(self.lr)

    # -----------------------------------------------------------------------

    def test_short_name(self):
        """The name of the resource can be a single character."""
        os.mkdir(os.path.join(self.folder, "models", "-pol"))
        self.lr.set("directory", "models", "-")
        self.assertEqual(["pol"], self.lr.get_langlist())
        self.lr.set_lang("pol")
        self.assertEqual(os.path.join(self.folder, "models", "-pol"), self.lr.get_langresource())
