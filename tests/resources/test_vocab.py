# -*- coding: utf8 -*-
"""
:filename: tests.resources.test_vocab.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Tests of vocab lists.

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
import shutil
from unittest import mock

from sppas.core.config import paths
from sppas.src.utils.fileutils import sppasFileUtils
from sppas.core.coreutils import u

from sppas.src.resources.resourcesexc import FileFormatError
from sppas.src.resources.resourcesexc import FileIOError
from sppas.src.resources.resourcesexc import FileUnicodeError
from sppas.src.resources.vocab import sppasVocabulary

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

TEMP = sppasFileUtils().set_random()

VOCAB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "vocab.txt")
ENG = os.path.join(paths.resources, "vocab", "eng.vocab")
VOCAB_TEST = os.path.join(TEMP, "vocab.txt")

# ---------------------------------------------------------------------------


class TestVocabulary(unittest.TestCase):

    def setUp(self):
        if os.path.exists(TEMP) is False:
            os.mkdir(TEMP)

    def tearDown(self):
        shutil.rmtree(TEMP)

    def test_all(self):
        l = sppasVocabulary(VOCAB, nodump=True)
        self.assertEqual(len(l), 20)
        self.assertTrue(l.is_unk('toto'))
        self.assertFalse(l.is_unk('normale'))
        self.assertFalse(l.is_unk("isn't"))
        self.assertFalse(l.is_unk(u("đ")))
        l.add("être")
        self.assertTrue(l.is_in(u("être")))
        self.assertTrue(u("être") in l)
        #self.assertTrue(l.is_unk("être")) True with Python 2.7 but False with Python 3.

    def test_save(self):
        l = sppasVocabulary(VOCAB, nodump=True)
        l.save(VOCAB_TEST)
        l2 = sppasVocabulary(VOCAB_TEST, nodump=True)
        self.assertEqual(len(l), len(l2))
        for w in l.get_list():
            self.assertTrue(l2.is_in(w))

    def test_eng(self):
        l = sppasVocabulary(ENG, nodump=True)
        self.assertTrue(l.is_unk('tototo'))
        self.assertFalse(l.is_unk(u('home')))

    # -----------------------------------------------------------------------

    def test_add(self):
        """An entry is added once, whatever its whitespace and its case."""
        v = sppasVocabulary()
        self.assertTrue(v.add("  Été\t indien\n"))
        self.assertFalse(v.add("ÉTÉ INDIEN"))
        self.assertTrue(v.add("夾"))
        self.assertTrue(v.add("a"))
        self.assertEqual(["été indien", "夾", "a"], list(v))
        self.assertEqual(["a", "été indien", "夾"], v.get_list())
        self.assertEqual(3, len(v))
        self.assertEqual("", v.get_filename())

    # -----------------------------------------------------------------------

    def test_case_sensitive(self):
        """The case makes different entries."""
        v = sppasVocabulary(case_sensitive=True)
        for entry in ("Le", "le", " LE "):
            self.assertTrue(v.add(entry))
        self.assertFalse(v.add("Le"))
        self.assertEqual(["LE", "Le", "le"], v.get_list())

    # -----------------------------------------------------------------------

    def test_an_entry_is_known_or_not(self):
        """The three ways to ask for it give the same answer."""
        v = sppasVocabulary()
        v.add("été")
        for entry, known in (("été", True), ("ét", False), ("", False)):
            self.assertEqual(known, v.is_in(entry))
            self.assertEqual(known, entry in v)
            self.assertNotEqual(known, v.is_unk(entry))

    # -----------------------------------------------------------------------

    def test_an_entry_is_known_whatever_its_case(self):
        """The case is ignored in the entry which is asked for, as in the ones which are added."""
        v = sppasVocabulary()
        v.add("NORMALE")
        for entry in ("normale", "NORMALE", "Normale"):
            self.assertTrue(v.is_in(entry))
            self.assertTrue(entry in v)
            self.assertFalse(v.is_unk(entry))

        # The whitespace is not ignored.
        self.assertFalse(v.is_in(" normale"))
        self.assertFalse(" normale" in v)
        self.assertTrue(v.is_unk(" normale"))

    # -----------------------------------------------------------------------

    def test_clear_and_copy(self):
        """The copy has the same entries, and it does not change with the vocabulary."""
        v = sppasVocabulary()
        v.add("b")
        v.add("a")
        copied = v.copy()
        self.assertEqual(["b", "a"], list(copied))
        copied.add("C")
        self.assertEqual(["b", "a", "c"], list(copied))
        self.assertEqual(2, len(v))
        v.clear()
        self.assertEqual(0, len(v))
        self.assertEqual(3, len(copied))

    # -----------------------------------------------------------------------

    def test_copy_a_case_sensitive_vocabulary(self):
        """The case of the entries is kept."""
        v = sppasVocabulary(case_sensitive=True)
        v.add("Le")
        v.add("le")
        self.assertEqual(["Le", "le"], list(v.copy()))

# ---------------------------------------------------------------------------


class TestVocabularyFiles(FolderTestCase):
    """The files sppasVocabulary reads and writes."""

    def test_load(self):
        """There is one entry in each line."""
        filename = self.write("\ufeffLe\r\n夾\n  b  c \nLE\nfin")
        v = sppasVocabulary(filename, nodump=True)
        self.assertEqual(["le", "夾", "b c", "fin"], list(v))
        self.assertEqual(filename, v.get_filename())
        self.assertEqual(["test.txt"], os.listdir(self.folder))
        self.assertEqual(["Le", "夾", "b c", "LE", "fin"],
                         list(sppasVocabulary(filename, nodump=True, case_sensitive=True)))
        self.assertEqual(0, len(sppasVocabulary(self.write(""), nodump=True)))

    # -----------------------------------------------------------------------

    def test_an_empty_line(self):
        """It is not an entry."""
        self.assertEqual(["a", "b"], list(sppasVocabulary(self.write("a\n\n  \nb\n"), nodump=True)))

    # -----------------------------------------------------------------------

    def test_load_adds_to_the_vocabulary(self):
        """The entries which are there are kept, and the file is the last one."""
        v = sppasVocabulary(self.write("a\n", "one.vocab"), nodump=True)
        second = self.write("a\nb\n", "two.vocab")
        v.load_from_ascii(second)
        self.assertEqual(["a", "b"], list(v))
        self.assertEqual(second, v.get_filename())

    # -----------------------------------------------------------------------

    def test_a_file_which_is_not_read(self):
        """It is missing, it is not in UTF-8, or one of its lines can't be added."""
        with self.assertRaises(FileIOError) as raised:
            sppasVocabulary(self.path_of("missing.vocab"), nodump=True)
        self.assertIn("missing.vocab", str(raised.exception))
        for content in ("é\n".encode("latin-1"), b"ab\n" * 10000 + "é\n".encode("latin-1")):
            with self.assertRaises(FileUnicodeError) as raised:
                sppasVocabulary(self.write(content), nodump=True)
            self.assertIn("test.txt", str(raised.exception))

        filename = self.write("a\nb\n")
        with mock.patch.object(sppasVocabulary, "add", side_effect=(True, TypeError)):
            with self.assertRaises(FileFormatError) as raised:
                sppasVocabulary(filename, nodump=True)
        self.assertEqual(str(FileFormatError(2, "b\n")), str(raised.exception))

    # -----------------------------------------------------------------------

    def test_saved_then_read_again(self):
        """The entries are sorted, in several writing systems."""
        v = sppasVocabulary()
        for entry in ("夾", "été", "كتب", "গল্‌ফ", "a b"):
            v.add(entry)
        self.assertTrue(v.save(self.path_of("saved.vocab")))
        self.assertEqual("a b\nété\nكتب\nগল্‌ফ\n夾\n", self.read("saved.vocab"))
        self.assertEqual(v.get_list(), list(sppasVocabulary(self.path_of("saved.vocab"), nodump=True)))
        with self.assertLogs(level="INFO") as logs:
            self.assertFalse(v.save(os.path.join(self.folder, "missing", "saved.vocab")))
        self.assertIn("saved.vocab", logs.output[0])

    # -----------------------------------------------------------------------

    def test_a_save_which_fails(self):
        """The file is still the one it was."""
        filename = self.write("a\n")
        v = sppasVocabulary()
        v.add("\ud800")
        self.assertFalse(v.save(filename))
        self.assertEqual("a\n", self.read("test.txt"))

    # -----------------------------------------------------------------------

    def test_dump(self):
        """It has the entries of the file, and it is read in place of it when it is newer."""
        filename = self.write("b\na\n", "test.vocab")
        sppasVocabulary(filename)
        self.assertEqual(["test.dump", "test.vocab"], sorted(os.listdir(self.folder)))
        self.make_older(filename)
        with mock.patch.object(sppasVocabulary, "load_from_ascii", side_effect=AssertionError):
            v = sppasVocabulary(filename)
        self.assertEqual(["b", "a"], list(v))
        self.assertEqual(filename, v.get_filename())

    # -----------------------------------------------------------------------

    @unittest.expectedFailure
    def test_the_dump_of_a_case_sensitive_vocabulary(self):
        """It is not the one of a vocabulary which is not case-sensitive."""
        filename = self.write("Le\nle\n", "test.vocab")
        sppasVocabulary(filename)
        self.make_older(filename)
        self.assertEqual(["Le", "le"], list(sppasVocabulary(filename, case_sensitive=True)))
