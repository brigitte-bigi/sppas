# -*- coding:utf-8 -*-
"""
:filename: tests.resources.test_dict.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Tests of pronunciation dictionary, mapping and unigram.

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
import stat
import tempfile
import warnings
from unittest import mock

from sppas.core.config import paths
from sppas.core.config import symbols
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.core.coreutils import u

from sppas.src.resources.dictpron import sppasDictPron
from sppas.src.resources.dictrepl import sppasDictRepl
from sppas.src.resources.dumpfile import sppasDumpFile
from sppas.src.resources.mapping import sppasMapping
from sppas.src.resources.resourcesexc import FileFormatError
from sppas.src.resources.resourcesexc import FileIOError
from sppas.src.resources.resourcesexc import FileUnicodeError
from sppas.src.resources.resourcesexc import PositiveValueError
from sppas.src.resources.unigram import sppasUnigram
from sppas.src.resources.wordstrain import sppasWordStrain

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

DICT_TEST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         "data", "dict.txt")
DICT_TEST_OK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "data", "dict_ok.txt")
STRAIN_TEST = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "data", "vocab.lem")

# ---------------------------------------------------------------------------


class TestDictPron(unittest.TestCase):
    """Test of sppasDictPron class."""

    def test_init(self):
        d = sppasDictPron()
        self.assertEqual(len(d), 0)

    # -----------------------------------------------------------------------

    def test_add(self):
        # simple and normal situation
        d = sppasDictPron()
        d.add_pron("a", "a")
        d.add_pron("A", "a")
        self.assertEqual(len(d), 1)

        # unicode
        d = sppasDictPron()
        d.add_pron("é", "e")
        d.add_pron("É", "e")
        d.add_pron(u("É"), "e")
        self.assertEqual(len(d), 1)
        self.assertTrue("É" in d)
        self.assertTrue(u("É") in d)

    # -----------------------------------------------------------------------

    def test_the_entries_are_sorted(self):
        """Whatever their order in the file or in its dump, and after each change."""
        expected = ["bol", "petit", "vil", "été"]
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "unsorted.dict")
            with open(filename, "w", encoding="utf-8") as fd:
                fd.write("vil [vil] v i l\nbol [bol] b O l\nété [été] e t e\npetit [petit] p @ t i\n"
                         "vil(2) [vil] v i\n")
            d = sppasDictPron(filename, nodump=True)
            self.assertEqual(expected, list(d))
            self.assertEqual("v-i-l|v-i", d.get("vil"))

            # A dump which is not sorted, and the one which is written.
            dump = sppasDumpFile(filename)
            dump.save_as_dump({"vil": "v-i-l", "été": "e-t-e", "bol": "b-O-l", "petit": "p-t-i"})
            with mock.patch.object(sppasDictPron, "load", side_effect=AssertionError):
                self.assertEqual(expected, list(sppasDictPron(filename)))
            os.remove(dump.get_dump_filename())
            sppasDictPron(filename)
            self.assertEqual(expected, list(dump.load_from_dump()))

            # The file which is saved has the order of the dictionary.
            d.add_pron("pot", "p o")
            d.save_as_ascii(filename)
            self.assertEqual(list(d), list(sppasDictPron(filename, nodump=True)))

        # At the first place, between two entries, and at the last place.
        d.add_pron("arc", "a R k")
        self.assertEqual(["arc", "bol", "petit", "pot", "vil", "été"], list(d))
        d.add_pron("île", "i l")
        self.assertEqual(["arc", "bol", "petit", "pot", "vil", "été", "île"], list(d))

        # A token which is there keeps its place.
        d.add_pron("bol", "b o l")
        d.replace_pron("vil", "v i", "v i l @")
        d.remove("petit")
        self.assertEqual(["arc", "bol", "pot", "vil", "été", "île"], list(d))

    # -----------------------------------------------------------------------

    def test_many_additions_sort_once(self):
        """The entries are sorted when their order is asked for, and not at each addition."""
        d = sppasDictPron()
        with mock.patch("sppas.src.resources.dictpron.sorted", create=True, side_effect=sorted) as sort:
            for i in range(100, 0, -1):
                d.add_pron("t{:03d}".format(i), "t")
                self.assertEqual("t", d.get("t{:03d}".format(i)))
            self.assertEqual(0, sort.call_count)
            self.assertEqual(["t{:03d}".format(i) for i in range(1, 101)], list(d))
            self.assertEqual(100, len(list(d)))
            self.assertEqual(1, sort.call_count)

    # -----------------------------------------------------------------------

    def test_remove(self):
        """Remove an entry, whatever its case, and nothing else."""
        d = sppasDictPron()
        d.add_pron("petit", "p @ t i")
        d.add_pron("petit", "p t i")
        d.add_pron("été", "e t e")
        d.remove(" PETIT ")
        self.assertEqual(["été"], list(d))
        with self.assertRaises(sppasKeyError):
            d.remove("petit")
        d.remove("Été")
        self.assertEqual(0, len(d))

    # -----------------------------------------------------------------------

    def test_remove_pron(self):
        """Remove a pronunciation; the token goes with the last one."""
        d = sppasDictPron()
        for pron in ("p @ t i", "p t i", "p @ t i t"):
            d.add_pron("petit", pron)
        d.remove_pron("Petit", "p-t-i")
        self.assertEqual("p-@-t-i|p-@-t-i-t", d.get_pron("petit"))
        d.remove_pron("petit", " p @ t i ")
        self.assertEqual("p-@-t-i-t", d.get_pron("petit"))

        # Neither a part of a pronunciation, nor the one of another token.
        for token, pron in (("petit", "p-@-t-i"), ("petit", ""), ("vol", "v-O-l")):
            with self.assertRaises(sppasKeyError):
                d.remove_pron(token, pron)
        self.assertEqual("p-@-t-i-t", d.get_pron("petit"))

        d.remove_pron("petit", "p-@-t-i-t")
        self.assertFalse("petit" in d)
        self.assertEqual(0, len(d))

    # -----------------------------------------------------------------------

    def test_replace_pron(self):
        """Replace a pronunciation, which keeps its rank among the variants."""
        d = sppasDictPron()
        for pron in ("p @ t i", "p t i", "p @ t i t"):
            d.add_pron("petit", pron)
        d.replace_pron("Petit", "p-t-i", "p t i t")
        self.assertEqual("p-@-t-i|p-t-i-t|p-@-t-i-t", d.get_pron("petit"))

        for token, pron in (("petit", "p-t-i"), ("vol", "v-O-l")):
            with self.assertRaises(sppasKeyError):
                d.replace_pron(token, pron, "a")
        for new_pron in ("p-@-t-i", "p-t-i-t", "", "  "):
            with self.assertRaises(sppasValueError):
                d.replace_pron("petit", "p-t-i-t", new_pron)
        self.assertEqual("p-@-t-i|p-t-i-t|p-@-t-i-t", d.get_pron("petit"))

    # -----------------------------------------------------------------------

    def test_is_unk(self):
        d = sppasDictPron(DICT_TEST, nodump=True)
        self.assertTrue(d.is_unk('azerty'))
        self.assertFalse(d.is_unk('ab'))
        self.assertFalse(d.is_unk(u('être')))
        self.assertFalse(d.is_unk('être'))

    # -----------------------------------------------------------------------

    def test_is_pron_of(self):
        d = sppasDictPron(DICT_TEST, nodump=True)
        self.assertTrue(d.is_pron_of("abc", "a-b-c"))

    # -----------------------------------------------------------------------

    def test_get_pron(self):
        d = sppasDictPron(DICT_TEST, nodump=True)
        self.assertEqual(d.get_pron(u('sil')), "s-i-l")
        # An unknown token: any acoustic model has "sil", but not always "dummy".
        self.assertEqual(d.get_pron(u('azerty')), "sil")
        self.assertEqual(d.get_pron(u('abc')), "a-b-c|a-c")
        self.assertEqual(d.get_pron(u('toto')), "t-o-t-o")
        self.assertEqual(d.get_pron(u('titi')), "t-i-t-i")
        self.assertEqual(d.get_pron(u('tata')), "t-a-t-a")
        self.assertEqual(d.get_pron(u('tutu')), "t-u-t-u")
        self.assertEqual(d.get_pron(u('tyty')), "t-y-t-y")
        self.assertEqual(d.get_pron(u('tete')), "t-e-t-e")

    # -----------------------------------------------------------------------

    def test_load_save(self):
        """Load/Save an HTK-ASCII pronunciation dictionary."""

        d = sppasDictPron(DICT_TEST_OK, nodump=True)
        d.save_as_ascii(DICT_TEST + ".copy")
        d2 = sppasDictPron(DICT_TEST + ".copy", nodump=True)
        for token in d:
            self.assertEqual(d.get_pron(token), d2.get_pron(token))
        os.remove(DICT_TEST + ".copy")

    # -----------------------------------------------------------------------

    def test_load_xml(self):
        """An XML file is not a dictionary: it is refused, and no dump is created."""
        with tempfile.TemporaryDirectory() as folder:
            filename = os.path.join(folder, "lexicon.dict")
            with open(filename, "w", encoding="utf-8") as fd:
                fd.write('<?xml version="1.0" encoding="UTF-8"?>\n<lexicon version="1.0" alphabet="ipa">\n'
                         '<lexeme><grapheme>bol</grapheme><phoneme>b</phoneme></lexeme>\n</lexicon>\n')
            for nodump in (True, False):
                with self.assertRaises(FileFormatError) as error:
                    sppasDictPron(filename, nodump=nodump)
                self.assertIn("<?xml", str(error.exception))
            self.assertEqual(["lexicon.dict"], os.listdir(folder))

# ---------------------------------------------------------------------------


class TestDictPronFiles(unittest.TestCase):
    """The files sppasDictPron reads and writes, in several writing systems."""

    DATA = os.path.dirname(DICT_TEST)

    # The tokens of the files in tests/data, without the lines which have an error.
    EXPECTED = {
        "dict_ben.txt": {
            "laugh": "laugh", "noise": "noise", "#": "sil",
            "\u0997\u09b2\u09cd\u200c\u09ab": "g-O-l-f",
            "\u0997\u09b2\u09cd\u200c\u09ab\u09be\u09b0": "g-O-l-f-a-r",
            "\u09ac\u09c8\u099a\u09bf\u09a4\u09cd\u09b0\u200d\u09cd\u09af\u09c7": "b-o-i-c-i-t-r-e",
            "\u09b0\u200d\u09cd\u09af\u09be\u09ae\u09a8": "r-{-m-o-n",
            "nutrition": "n-i-u-t`-r-i-S-@-n", "nx": "e-n-e-k-s", "obak": "O-b-a-k",
            "উত্তর": "u-t-t-O-r|u-t-t-o-r"
        },
        "dict_yue.txt": {
            "#": "sil|s-i:-l", "夾": "k-6-p|k-a:-p|k-i:-p", "夾住": "k-a:-p-ts-y:",
            "爛銅爛鐵": "l-a:-n-t_h-U-N-l-a:-n-t_h-i:-t"
        },
        "dict_jpn.txt": {
            "#": "sil", "×": "b-a-i|b-a-ts-u|k-a-k-e-r-u", "ドリーム": "d-o-r-i:-m-u", "ドル": "d-o-r-u",
            "ドル売り": "d-o-r-u-u-r-i", "ドル安": "d-o-r-u-y-a-s-u", "耐え": "t-a-e", "耐える": "t-a-e-r-u",
            "耐久": "t-a-i-ky-u:"
        },
        "dict_ara.txt": {
            "#": "sil", "كِتَاب": "k-i-t-a:-b", "كتب": "k-a-t-a-b-a|k-u-t-u-b", "مَدْرَسَة": "m-a-d-r-a-s-a",
            "الشمس": "a-S-S-a-m-s", "قـلب": "q-a-l-b", "لا": "l-a:", "؟": "sil"
        }
    }

    # -----------------------------------------------------------------------

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    # -----------------------------------------------------------------------

    def write(self, content, name="test.dict"):
        """Write a file in the temporary folder, and return its name."""
        filename = os.path.join(self.folder, name)
        with open(filename, "wb") as fd:
            fd.write(content if isinstance(content, bytes) is True else content.encode("utf-8"))
        return filename

    # -----------------------------------------------------------------------

    @staticmethod
    def read(filename):
        """Return the entries of a file, and the warnings of its reading."""
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            d = sppasDictPron(filename, nodump=True)
        return {token: d.get(token) for token in d}, [str(w.message) for w in caught]

    # -----------------------------------------------------------------------
    # What is read and written
    # -----------------------------------------------------------------------

    def test_writing_systems(self):
        """Bengali, Cantonese, Japanese and Arabic: each token has its pronunciations, in their order."""
        for name in ("dict_jpn.txt", "dict_ara.txt"):
            self.assertEqual((self.EXPECTED[name], []), self.read(os.path.join(self.DATA, name)))

        for name in ("dict_ben.txt", "dict_yue.txt"):
            entries = self.read(os.path.join(self.DATA, name))[0]
            for token in self.EXPECTED[name]:
                if token != "夾":
                    self.assertEqual(self.EXPECTED[name][token], entries[token])

    # -----------------------------------------------------------------------

    def test_a_token_is_found_as_it_is_written(self):
        """The joiners, the vowel marks and the compositions make different tokens; the case does not."""
        d = sppasDictPron(os.path.join(self.DATA, "dict_ben.txt"), nodump=True)
        self.assertTrue("\u0997\u09b2\u09cd\u200c\u09ab" in d)
        self.assertFalse("\u0997\u09b2\u09cd\u09ab" in d)
        d = sppasDictPron(os.path.join(self.DATA, "dict_ara.txt"), nodump=True)
        self.assertTrue(" كِتَاب " in d)
        self.assertFalse("كتاب" in d)
        d = sppasDictPron(os.path.join(self.DATA, "dict_yue.txt"), nodump=True)
        self.assertEqual("k-a:-p-ts-y:", d.get_pron("\u3000夾住"))

        entries = {"\u00e9t\u00e9": "e-t-e", "e\u0301te\u0301": "e-t-E", "οδος": "o-D-o-s", "i\u0307i": "i-i",
                   "stra\u00dfe": "S-t"}
        filename = self.write("\u00c9T\u00c9 [] e t e\nE\u0301TE\u0301 [] e t E\nΟΔΟΣ [] o D o s\n\u0130I [] i i\n"
                              "Stra\u00dfe [] S t\n")
        self.assertEqual((entries, []), self.read(filename))

    # -----------------------------------------------------------------------

    def test_saved_then_read_again(self):
        """Nothing is lost, nor changed."""
        for name in self.EXPECTED:
            d = sppasDictPron(os.path.join(self.DATA, name), nodump=True)
            filename = os.path.join(self.folder, name)
            self.assertTrue(d.save_as_ascii(filename))
            again = sppasDictPron(filename, nodump=True)
            self.assertEqual([(token, d.get(token)) for token in d], [(token, again.get(token)) for token in again])

    # -----------------------------------------------------------------------

    def test_lines(self):
        """The brackets, the number of a variant and the ends of line are the ones HTK and its users write."""
        content = "\ufeffvil [vil] v i l\r\n\r\n  bol\t[x y]\tb  O l \nabc a b c\n   \nVIL(2) [] v i\n" \
                  "vil(3) [vil] v i l\ntata [ t a\ntutu ] t u\ntyty [tyty t y\n" \
                  "vol [] v\u00a0O\u3000l\rpot(2) [] p o\n( [] noise\nchewing(4 [] S w i\nx(y)z [] x\n<s> [] sil\n+ [] sp\nfin [] f e~"
        expected = {"vil": "v-i-l|v-i", "bol": "b-O-l", "abc": "a-b-c", "tata": "t-a", "tutu": "t-u",
                    "tyty": "t-y", "vol": "v-O-l", "pot": "p-o", "(": "noise", "chewing(4": "S-w-i", "x": "x",
                    "<s>": "sil", "+": "sp", "fin": "f-e~"}
        self.assertEqual((expected, []), self.read(self.write(content)))
        self.assertEqual((dict(), []), self.read(self.write("")))

    # -----------------------------------------------------------------------

    def test_any_whitespace(self):
        """The tokens and the pronunciations of a file are cleaned like the ones which are added."""
        spaces = [chr(i) for i in range(0x3001) if chr(i).isspace() is True and chr(i) not in "\n\r"]
        self.assertGreater(len(spaces), 20)
        for space in spaces:
            for token in ("a" + space + "b", space + "a" + space, space + "\ufeffa"):
                pron = space + "k" + space + space + "l" + space
                d = sppasDictPron()
                d.add_pron(token, pron)
                self.assertEqual("k-l", d.get(token))
                self.assertEqual(({sppasDictPron.format_token(token): "k-l"}, []),
                                 self.read(self.write(token + "[]" + pron + "\n")))

    # -----------------------------------------------------------------------

    def test_several_files_in_one_dictionary(self):
        """Loading a file adds its entries to the ones which are there."""
        d = sppasDictPron(self.write("vil [] v i l\n", "one.dict"), nodump=True)
        second = self.write("vil [] v i\nvil [] v i l\nbol [] b O l\n", "two.dict")
        d.load(second)
        self.assertEqual(["bol", "vil"], list(d))
        self.assertEqual("v-i-l|v-i", d.get("vil"))
        self.assertEqual(second, d.get_filename())

    # -----------------------------------------------------------------------

    def test_dump(self):
        """The dump has the same entries as the file, in the same order."""
        for name in ("dict_jpn.txt", "dict_ara.txt"):
            with open(os.path.join(self.DATA, name), "rb") as fd:
                filename = self.write(fd.read(), name)
            first = sppasDictPron(filename)
            os.utime(filename, (0, 0))
            with mock.patch.object(sppasDictPron, "load", side_effect=AssertionError):
                second = sppasDictPron(filename)
            self.assertEqual(self.EXPECTED[name], {token: second.get(token) for token in second})
            self.assertEqual(list(first), list(second))

    # -----------------------------------------------------------------------

    def test_save_options(self):
        """The number of a variant and the token between the brackets are written, or not."""
        d = sppasDictPron()
        for token, pron in (("夾", "k 6 p"), ("夾", "k a: p"), ("كتب", "k a t a b a")):
            d.add_pron(token, pron)
        filename = os.path.join(self.folder, "saved.dict")
        for options, expected in (
                ((True, True), "كتب [كتب] k a t a b a\n夾 [夾] k 6 p\n夾(2) [夾] k a: p\n"),
                ((False, True), "كتب [كتب] k a t a b a\n夾 [夾] k 6 p\n夾 [夾] k a: p\n"),
                ((True, False), "كتب [] k a t a b a\n夾 [] k 6 p\n夾(2) [] k a: p\n")):
            self.assertTrue(d.save_as_ascii(filename, *options))
            with open(filename, "rb") as fd:
                self.assertEqual(expected.encode("utf-8"), fd.read())
            self.assertEqual(["saved.dict"], os.listdir(self.folder))
        self.assertFalse(d.save_as_ascii(os.path.join(self.folder, "missing", "saved.dict")))

    # -----------------------------------------------------------------------

    @unittest.skipIf(os.name == "nt", "The permissions and the links are the ones of POSIX")
    def test_save_keeps_the_file(self):
        """The permissions of a file which is replaced, and the link to it, are kept."""
        filename = self.write("a [] a\n")
        os.chmod(filename, 0o664)
        link = os.path.join(self.folder, "link.dict")
        os.symlink(filename, link)
        d = sppasDictPron()
        d.add_pron("b", "b")
        self.assertTrue(d.save_as_ascii(link))
        self.assertTrue(os.path.islink(link))
        self.assertEqual(0o664, stat.S_IMODE(os.stat(filename).st_mode))
        self.assertEqual(({"b": "b"}, []), self.read(filename))

    # -----------------------------------------------------------------------

    def test_map_phones(self):
        """The phonemes are mapped in each variant, and the dictionary does not change."""
        table = sppasMapping()
        table.add("tS", "ts`")
        table.add("aa", "a:")
        d = sppasDictPron()
        for token, pron in (("夾", "k a: p"), ("夾", "ts` a"), ("a", "a")):
            d.add_pron(token, pron)
        mapped = d.map_phones(table)
        self.assertEqual([("a", "a"), ("夾", "k-aa-p|tS-a")], [(token, mapped.get(token)) for token in mapped])
        self.assertEqual("k-a:-p|ts`-a", d.get("夾"))

    # -----------------------------------------------------------------------

    def test_a_file_which_is_not_read(self):
        """It does not exist, or it is not in UTF-8."""
        with self.assertRaises(FileIOError):
            sppasDictPron(os.path.join(self.folder, "missing.dict"), nodump=True)
        with self.assertRaises(FileUnicodeError):
            sppasDictPron(self.write("été [] e t e\n".encode("latin-1")), nodump=True)

    # -----------------------------------------------------------------------
    # The errors
    # -----------------------------------------------------------------------

    def test_an_encoding_error_anywhere(self):
        """It is the same error at the beginning of a file and far from it."""
        filename = self.write(b"ab [ab] a b\n" * 5000 + "été [] e t e\n".encode("latin-1"))
        with self.assertRaises(FileUnicodeError):
            sppasDictPron(filename, nodump=True)

    # -----------------------------------------------------------------------

    def test_a_line_with_an_error(self):
        """It is ignored: it is logged with its number, a warning is raised, and the other lines are read."""
        filename = self.write("ab [ab] a b\nabc\nx\nabd [abd]\n\n[] o\nab(2) []\n夾 [ ]\ncd [cd] c d\n(2) [] c\n"
                              "tyty [tyty\ntutu ]\n")
        with self.assertLogs(level="WARNING") as logs:
            entries, caught = self.read(filename)
        self.assertEqual({"ab": "a-b", "cd": "c-d"}, entries)

        self.assertEqual(9, len(logs.output))
        numbers = (2, 3, 4, 6, 7, 8, 10, 11, 12)
        lines = ("abc", "x", "abd [abd]", "[] o", "ab(2) []", "夾 [ ]", "(2) [] c", "tyty [tyty", "tutu ]")
        for number, line, message in zip(numbers, lines, logs.output):
            self.assertTrue(message.startswith("WARNING:"))
            self.assertIn(filename, message)
            self.assertIn(str(FileFormatError(number, line)), message)

        self.assertEqual(1, len(caught))
        self.assertIn(filename, caught[0])
        self.assertIn("9", caught[0].replace(filename, ""))

    # -----------------------------------------------------------------------

    def test_what_an_unknown_token_gets(self):
        """The one which is given, the default one, or the stamp the dictionary contains."""
        d = sppasDictPron()
        self.assertEqual("", d.get_filename())
        self.assertEqual(symbols.unk, d.get("夾"))
        self.assertEqual("?", d.get("夾", "?"))
        self.assertFalse(d.is_pron_of("夾", "k-6-p"))
        self.assertEqual(("sil", "sil"), (d.get_unkstamp(), d.get_pron("夾")))
        d.add_pron(symbols.unk, "d u")
        self.assertEqual((symbols.unk, symbols.unk), (d.get_unkstamp(), d.get_pron("夾")))

    # -----------------------------------------------------------------------

    def test_what_the_errors_say(self):
        """The token, the pronunciation or the file which is refused is named."""
        d = sppasDictPron()
        d.add_pron("a", "b")
        for operation, given, said in (
                (d.remove, ("夾",), ("夾", "dictionary")),
                (d.remove_pron, ("夾", "b"), ("夾", "dictionary")),
                (d.remove_pron, ("a", "k-6"), ("k-6", "'a'")),
                (d.replace_pron, ("a", "k-6", "c"), ("k-6", "'a'")),
                (d.replace_pron, ("a", "b", " b "), (" b ", "pronunciation"))):
            with self.assertRaises((sppasKeyError, sppasValueError)) as raised:
                operation(*given)
            for text in said:
                self.assertIn(text, str(raised.exception))

        for name, content, error in (("latin.dict", "é [] e\n".encode("latin-1"), FileUnicodeError),
                                     ("one.dict", "<?xml version='1.0'?>", FileFormatError)):
            with self.assertRaises(error) as raised:
                sppasDictPron(self.write(content, name), nodump=True)
            if error is FileFormatError:
                self.assertEqual(str(FileFormatError(1, content)), str(raised.exception))
            else:
                self.assertIn(name, str(raised.exception))
        with self.assertRaises(FileIOError) as raised:
            sppasDictPron(os.path.join(self.folder, "missing.dict"), nodump=True)
        self.assertIn("missing.dict", str(raised.exception))

    # -----------------------------------------------------------------------

    def test_the_first_brackets_are_the_columns(self):
        """The other ones belong to the pronunciation, and so for the number of a variant."""
        filename = self.write("a [b] c [d] e\nf(2)(3) [] g\nh [] i\nh(2) [] j\n")
        self.assertEqual(({"a": "c-[d]-e", "f": "g", "h": "i|j"}, []), self.read(filename))

    # -----------------------------------------------------------------------

    def test_the_default_values_of_a_save(self):
        """The number of a variant is written, and so is the token between the brackets."""
        d = sppasDictPron()
        d.add_pron("a", "b")
        d.add_pron("a", "c")
        filename = os.path.join(self.folder, "saved.dict")
        self.assertTrue(d.save_as_ascii(filename))
        with open(filename, "rb") as fd:
            self.assertEqual(b"a [a] b\na(2) [a] c\n", fd.read())

    # -----------------------------------------------------------------------

    def test_the_name_of_a_file_which_has_a_dump(self):
        """It is the one of the file, even if it is the dump which is read."""
        filename = self.write("a [] b\n")
        sppasDictPron(filename)
        os.utime(filename, (0, 0))
        with mock.patch.object(sppasDictPron, "load", side_effect=AssertionError):
            self.assertEqual(filename, sppasDictPron(filename).get_filename())

    # -----------------------------------------------------------------------

    def test_map_phones_which_contain_a_default_delimiter(self):
        """Only "-" and "|" separate the phonemes to map."""
        table = sppasMapping()
        table.add("aa", "a+")
        d = sppasDictPron()
        d.add_pron("a", "a+ b")
        self.assertEqual("aa-b", d.map_phones(table).get("a"))

    # -----------------------------------------------------------------------

    def test_the_errors_of_the_resources(self):
        """The Bengali line has no token, and the Cantonese one has no pronunciation."""
        for name, number in (("dict_ben.txt", 10), ("dict_yue.txt", 3)):
            with self.assertLogs(level="WARNING") as logs:
                entries, caught = self.read(os.path.join(self.DATA, name))
            self.assertEqual(self.EXPECTED[name], entries)
            self.assertEqual(1, len(logs.output))
            self.assertIn(str(number), logs.output[0])
            self.assertEqual(1, len(caught))

    # -----------------------------------------------------------------------

    def test_add_an_empty_pronunciation(self):
        """It is not a variant of the ones the token has, nor does it stay beside the ones it gets."""
        d = sppasDictPron()
        d.add_pron("夾", "k 6 p")
        d.add_pron("夾", " ")
        self.assertEqual("k-6-p", d.get("夾"))
        d.add_pron("a", "")
        self.assertEqual("", d.get("a"))
        d.add_pron("a", "a")
        self.assertEqual("a", d.get("a"))

    # -----------------------------------------------------------------------

    def test_map_phones_keeps_the_direction_of_the_table(self):
        """The table of the caller is the one it was."""
        d = sppasDictPron()
        d.add_pron("a", "a")
        for reverse in (True, False):
            table = sppasMapping()
            table.add("aa", "a")
            table.set_reverse(reverse)
            self.assertEqual("aa", d.map_phones(table).get("a"))
            self.assertEqual(reverse, table.get_reverse())

    # -----------------------------------------------------------------------

    def test_a_save_which_fails(self):
        """The file is still the one it was, nothing else is written, and the error is logged."""
        filename = self.write("a [] a\n")
        d = sppasDictPron()
        d.add_pron("a", "b")
        d.add_pron("b", "\ud800")
        with self.assertLogs(level="ERROR") as logs:
            self.assertFalse(d.save_as_ascii(filename))
        self.assertIn(filename, logs.output[0])
        with open(filename, "rb") as fd:
            self.assertEqual(b"a [] a\n", fd.read())
        self.assertEqual(["test.dict"], os.listdir(self.folder))

# ---------------------------------------------------------------------------


class TestUnigram(unittest.TestCase):
    """Test of sppasUnigram."""

    def test_unigram(self):
        gram = sppasUnigram()
        gram.add('a')
        self.assertEqual(len(gram), 1)
        self.assertEqual(gram.get_count('a'), 1)
        gram.add('a')
        self.assertEqual(len(gram), 1)
        self.assertEqual(gram.get_count('a'), 2)
        gram.add('  a \t', 3)
        self.assertEqual(len(gram), 1)
        self.assertEqual(gram.get_count('a'), 5)
        with self.assertRaises(ValueError):
            gram.add('b', 0)

    # -----------------------------------------------------------------------

    def test_counts(self):
        """The tokens are case-sensitive, and their counts are summed."""
        gram = sppasUnigram()
        self.assertEqual(0, gram.get_sum())
        for token, count in (("b", 2), ("B", 3), ("b", "4"), ("é  è", 1)):
            gram.add(token, count)
        self.assertEqual(10, gram.get_sum())
        self.assertEqual(["b", "B", "é è"], gram.get_tokens())
        self.assertEqual([6, 3, 1], [gram.get_count(token) for token in gram.get_tokens()])
        self.assertEqual(6, gram.get_count(" b\n"))
        self.assertEqual(0, gram.get_count("a"))
        self.assertTrue(" é è" in gram)
        self.assertFalse("a" in gram)

    # -----------------------------------------------------------------------

    def test_a_count_is_positive(self):
        """Otherwise, nothing changes."""
        gram = sppasUnigram()
        gram.add("a", 2)
        for count in (0, -1):
            with self.assertRaises(PositiveValueError) as raised:
                gram.add("a", count)
            self.assertIn(str(count), str(raised.exception))
        with self.assertRaises(ValueError):
            gram.add("a", "b")
        self.assertEqual((2, 2, 1), (gram.get_count("a"), gram.get_sum(), len(gram)))

# ---------------------------------------------------------------------------


class TestUnigramFiles(FolderTestCase):
    """The files sppasUnigram reads and writes."""

    def test_load(self):
        """The columns are the token and its count; a line without a count is ignored."""
        filename = self.write("\ufeffb 2\r\n\n  夾\t 3  x\nalone\nb 1\nB\u30004")
        gram = sppasUnigram(filename)
        self.assertEqual([("b", 3), ("夾", 3), ("B", 4)],
                         [(token, gram.get_count(token)) for token in gram.get_tokens()])
        self.assertEqual(10, gram.get_sum())
        self.assertEqual(["test.txt"], os.listdir(self.folder))

    # -----------------------------------------------------------------------

    def test_a_line_with_an_error(self):
        """It is ignored, and the other lines are read."""
        filename = self.write("a 1\nb x\nc 0\nd 2\nalone\n")
        with self.assertLogs(level="WARNING") as logs:
            with self.assertWarnsRegex(UserWarning, "3 ignored"):
                gram = sppasUnigram(filename)
        self.assertEqual(["a", "d"], list(gram.get_tokens()))
        self.assertEqual(3, gram.get_sum())
        self.assertEqual([str(FileFormatError(number, line)) in output for number, line, output in zip(
            (2, 3, 5), ("b x", "c 0", "alone"), logs.output)], [True, True, True])

    # -----------------------------------------------------------------------

    def test_an_encoding_error(self):
        """It is the error of the package."""
        with self.assertRaises(FileUnicodeError):
            sppasUnigram(self.write("é 1\n".encode("latin-1")))

    # -----------------------------------------------------------------------

    def test_a_missing_file(self):
        """It is the error of the package."""
        with self.assertRaises(FileIOError):
            sppasUnigram(self.path_of("missing.txt"))

    # -----------------------------------------------------------------------

    def test_saved_then_read_again(self):
        """The tokens are sorted, and their counts are the same ones."""
        gram = sppasUnigram()
        for token, count in (("夾", 3), ("été", 12), ("b", 1), ("B", 2)):
            gram.add(token, count)
        self.assertTrue(gram.save_as_ascii(self.path_of("saved.txt")))
        self.assertEqual("B 2\nb 1\nété 12\n夾 3\n", self.read("saved.txt"))
        self.assertEqual(18, sppasUnigram(self.path_of("saved.txt")).get_sum())
        with self.assertLogs(level="INFO") as logs:
            self.assertFalse(gram.save_as_ascii(os.path.join(self.folder, "missing", "saved.txt")))
        self.assertIn("saved.txt", logs.output[0])

    # -----------------------------------------------------------------------

    def test_a_save_which_fails(self):
        """The file is still the one it was."""
        filename = self.write("a 1\n")
        gram = sppasUnigram()
        gram.add("\ud800")
        self.assertFalse(gram.save_as_ascii(filename))
        self.assertEqual("a 1\n", self.read("test.txt"))

    # -----------------------------------------------------------------------

    def test_dump(self):
        """It has the tokens and the counts of the file, and it is read in place of it."""
        filename = self.write("b 2\na 3\n")
        sppasUnigram(filename, nodump=False)
        self.make_older(filename)
        with mock.patch.object(sppasUnigram, "load_from_ascii", side_effect=AssertionError):
            gram = sppasUnigram(filename, nodump=False)
        self.assertEqual([("b", 2), ("a", 3)], [(token, gram.get_count(token)) for token in gram.get_tokens()])

    # -----------------------------------------------------------------------

    def test_the_sum_of_a_dump(self):
        """It is the one of the file."""
        filename = self.write("b 2\na 3\n")
        self.assertEqual(5, sppasUnigram(filename, nodump=False).get_sum())
        self.make_older(filename)
        self.assertEqual(5, sppasUnigram(filename, nodump=False).get_sum())

# ---------------------------------------------------------------------------


class TestDictRepl(unittest.TestCase):
    """Test of sppasDictRepl."""

    def setUp(self):
        self.replfile = os.path.join(paths.resources, "repl", "fra.repl")

    # -----------------------------------------------------------------------

    def test_init_with_dict(self):
        dict1 = sppasDictRepl(self.replfile, nodump=True)
        dict2 = sppasDictRepl()
        self.assertEqual(len(dict2), 0)

    # -----------------------------------------------------------------------

    def test_is_empty(self):
        d = sppasDictRepl()
        self.assertTrue(d.is_empty())
        d.add("key1", "v1")
        self.assertFalse(d.is_empty())

    # -----------------------------------------------------------------------

    def test_getters(self):
        d = sppasDictRepl()
        d.add("key1", "v1")
        self.assertEqual("v1", d.get("key1"))
        self.assertEqual("unk", d.get("key2", "unk"))
        self.assertEqual("", d.get("key2"))

        self.assertTrue(d.is_key("key1"))
        self.assertFalse(d.is_key("v1"))
        self.assertTrue("key1" in d)
        self.assertFalse("v1" in d)

        self.assertTrue(d.is_value("v1"))
        self.assertTrue(d.is_value_of("key1", "v1"))
        self.assertFalse(d.is_value("v2"))
        self.assertFalse(d.is_value_of("key1", "v2"))

    # -----------------------------------------------------------------------

    def test_unicode_getters(self):
        d = sppasDictRepl()
        d.add("keyé", "éé")
        self.assertEqual("éé", d.get("keyé"))
        self.assertEqual("unk", d.get("key2", "unk"))
        self.assertEqual("", d.get("key2"))

        self.assertTrue(d.is_key("keyé"))
        self.assertFalse(d.is_key("éé"))
        self.assertTrue("keyé" in d)
        self.assertFalse("éé" in d)

        self.assertTrue(d.is_value("éé"))
        self.assertTrue(d.is_value_of("keyé", "éé"))
        self.assertFalse(d.is_value("v2"))
        self.assertFalse(d.is_value_of("keyé", "v2"))

    # -----------------------------------------------------------------------

    def test_add(self):
        d = sppasDictRepl()
        d.add("key1", "v1")
        d.add("key1", "v2")
        d.add("key2", "v2")

        self.assertEqual(d.get("key1"), "v1|v2")
        self.assertTrue(d.is_value("v1"))
        self.assertTrue(d.is_value("v2"))
        self.assertTrue(d.is_value_of("key1", "v1"))
        self.assertTrue(d.is_value_of("key1", "v2"))
        self.assertFalse(d.is_value("v1|v2"))
        self.assertTrue(d.is_value_of("key2", "v2"))
        self.assertFalse(d.is_value_of("key2", "v1"))

        # unicode
        d.add("  éé \t ", "ee")
        d.add("ÉÉ", "ee")
        self.assertTrue("éé" in d)
        self.assertTrue(u("éé") in d)

    # -----------------------------------------------------------------------

    def test_remove(self):
        d = sppasDictRepl()
        d.add("key1", "v1")
        d.remove('key1')
        self.assertEqual(len(d), 0)

    # -----------------------------------------------------------------------

    def test_reversed(self):
        d = sppasDictRepl()
        d.add("key1", "v1")
        d.add("key1", "v2")
        d.add("key2", "v2")

        self.assertTrue(d.replace_reversed("v1"), "key1")
        self.assertTrue(d.replace_reversed("v2"), "key1|key2")
        self.assertEqual(d.replace_reversed("v0"), "")

    # -----------------------------------------------------------------------

    def test_format(self):
        """The whitespace is cleaned in the keys and the values, and the case is kept."""
        d = sppasDictRepl()
        d.add(" \ufeffa \t b\n", "\r\n V  1 ")
        self.assertEqual(["a b"], list(d))
        self.assertEqual("V 1", d.get("  a   b "))
        self.assertEqual("V 1", d.replace("a b"))
        self.assertEqual("", d.get("A b"))
        self.assertTrue(d.is_value(" V  1"))
        self.assertFalse(d.is_value("v 1"))
        self.assertFalse(d.is_unk(" a b "))
        self.assertTrue(d.is_unk("A b"))

    # -----------------------------------------------------------------------

    def test_a_value_is_a_whole_one(self):
        """Neither a part of a value, nor several ones."""
        d = sppasDictRepl()
        for value in ("un", "deux", "trois"):
            d.add("key", value)
        for value in ("un", "deux", "trois"):
            self.assertTrue(d.is_value(value))
            self.assertTrue(d.is_value_of("key", value))
        for value in ("u", "eux", "un|deux", ""):
            self.assertFalse(d.is_value(value))
            self.assertFalse(d.is_value_of("key", value))
        self.assertFalse(d.is_value_of("missing", "un"))

    # -----------------------------------------------------------------------

    def test_a_missing_key_has_no_value(self):
        """Not even an empty one."""
        self.assertFalse(sppasDictRepl().is_value_of("missing", ""))

    # -----------------------------------------------------------------------

    def test_add_a_value_again(self):
        """The key keeps all its values, each one once."""
        d = sppasDictRepl()
        for value in ("v1", "v2", "v1"):
            d.add("key", value)
        self.assertEqual("v1|v2", d.get("key"))

    # -----------------------------------------------------------------------

    def test_pop(self):
        """Only a key is removed, and a missing one changes nothing."""
        d = sppasDictRepl()
        d.add("key1", "v1")
        d.add("v1", "v2")
        d.pop("v2")
        self.assertEqual(["key1", "v1"], list(d))
        d.pop(" v1 ")
        self.assertEqual(["key1"], list(d))

    # -----------------------------------------------------------------------

    def test_remove_a_key_or_a_value(self):
        """Each entry whose key, or one of whose values, is the given one is removed."""
        d = sppasDictRepl()
        for key, value in (("a", "x"), ("b", "a"), ("c", "y"), ("c", "a"), ("d", "z"), ("e", "aa")):
            d.add(key, value)
        d.remove("missing")
        self.assertEqual(["a", "b", "c", "d", "e"], list(d))
        d.remove(" a ")
        self.assertEqual(["d", "e"], list(d))

    # -----------------------------------------------------------------------

    def test_the_keys_of_a_value(self):
        """All of them, in the order of the dictionary."""
        d = sppasDictRepl()
        for key, value in (("key1", "v1"), ("key1", "v2"), ("key2", "v2"), ("key3", "v22")):
            d.add(key, value)
        self.assertEqual("key1", d.replace_reversed("v1"))
        self.assertEqual("key1|key2", d.replace_reversed(" v2 "))

    # -----------------------------------------------------------------------

    def test_overloads(self):
        """The dictionary is read like the one of python."""
        d = sppasDictRepl()
        d.add("b", "2")
        d.add("1", "3")
        self.assertEqual(2, len(d))
        self.assertEqual(["b", "1"], list(d))
        self.assertEqual("2", d[" b "])
        self.assertEqual("3", d[1])
        with self.assertRaises(KeyError):
            d["missing"]
        self.assertEqual("{'b': '2', '1': '3'}", str(d))

# ---------------------------------------------------------------------------


class TestDictReplFiles(FolderTestCase):
    """The files sppasDictRepl reads and writes."""

    def test_load(self):
        """The first column is the key, and each other one is a value; the other lines are ignored."""
        filename = self.write("\ufeff1 un\r\n\r\n  2\tdeux   two \nalone\n1 one\n%\u3000percent\nkm km/h")
        d = sppasDictRepl(filename, nodump=True)
        self.assertEqual(filename, d.get_filename())
        self.assertEqual([("1", "un|one"), ("2", "deux|two"), ("%", "percent"), ("km", "km/h")],
                         [(key, d.get(key)) for key in d])
        self.assertEqual(["test.txt"], os.listdir(self.folder))

        self.assertEqual("", sppasDictRepl().get_filename())
        self.assertTrue(sppasDictRepl(self.write(""), nodump=True).is_empty())

    # -----------------------------------------------------------------------

    def test_a_line_which_is_there_twice(self):
        """Its values are added only once."""
        d = sppasDictRepl(self.write("2 deux two\n2 deux two\n"), nodump=True)
        self.assertEqual("deux|two", d.get("2"))

    # -----------------------------------------------------------------------

    def test_load_adds_to_the_dictionary(self):
        """The entries which are there are kept, and the file is the last one."""
        d = sppasDictRepl(self.write("a 1\n", "one.repl"), nodump=True)
        second = self.write("a 2\nb 3\n", "two.repl")
        d.load_from_ascii(second)
        self.assertEqual([("a", "1|2"), ("b", "3")], [(key, d.get(key)) for key in d])
        self.assertEqual(second, d.get_filename())

    # -----------------------------------------------------------------------

    def test_an_encoding_error(self):
        """The file is not in UTF-8, at its beginning or far from it."""
        for content in ("é e\n".encode("latin-1"), b"ab a\n" * 5000 + "é e\n".encode("latin-1")):
            with self.assertRaises(FileUnicodeError) as raised:
                sppasDictRepl(self.write(content), nodump=True)
            self.assertIn("test.txt", str(raised.exception))

    # -----------------------------------------------------------------------

    def test_a_missing_file(self):
        """It is the error of the package."""
        with self.assertRaises(FileIOError):
            sppasDictRepl(self.path_of("missing.repl"), nodump=True)

    # -----------------------------------------------------------------------

    def test_saved_then_read_again(self):
        """The keys are sorted, with one line for each value, in several writing systems."""
        d = sppasDictRepl()
        for key, value in (("夾", "k"), ("été", "e"), ("كتب", "b"), ("গল্‌ফ", "g"), ("été", "E")):
            d.add(key, value)
        self.assertTrue(d.save_as_ascii(self.path_of("saved.repl")))
        self.assertEqual("été e\nété E\nكتب b\nগল্‌ফ g\n夾 k\n", self.read("saved.repl"))
        again = sppasDictRepl(self.path_of("saved.repl"), nodump=True)
        self.assertEqual({key: d.get(key) for key in d}, {key: again.get(key) for key in again})

    # -----------------------------------------------------------------------

    def test_a_file_which_is_not_written(self):
        """The error is logged."""
        with self.assertLogs(level="INFO") as logs:
            self.assertFalse(sppasDictRepl().save_as_ascii(os.path.join(self.folder, "missing", "saved.repl")))
        self.assertIn("saved.repl", logs.output[0])

    # -----------------------------------------------------------------------

    def test_a_save_which_fails(self):
        """The file is still the one it was."""
        filename = self.write("a 1\n")
        d = sppasDictRepl()
        d.add("b", "\ud800")
        self.assertFalse(d.save_as_ascii(filename))
        self.assertEqual("a 1\n", self.read("test.txt"))

    # -----------------------------------------------------------------------

    def test_dump(self):
        """It has the same entries as the file, and it is read in place of it when it is newer."""
        filename = self.write("b 1 2\na 3\n", "test.repl")
        first = sppasDictRepl(filename)
        self.assertEqual(["test.dump", "test.repl"], sorted(os.listdir(self.folder)))
        self.make_older(filename)
        with mock.patch.object(sppasDictRepl, "load_from_ascii", side_effect=AssertionError):
            second = sppasDictRepl(filename)
        self.assertEqual("{'b': '1|2', 'a': '3'}", str(second))
        self.assertEqual(str(first), str(second))
        self.assertEqual(filename, second.get_filename())

        # The dump is not used if it is not wanted, nor if the file is newer.
        sppasDumpFile(filename).save_as_dump({"a": "dump"})
        self.make_older(filename)
        self.assertEqual("3", sppasDictRepl(filename, nodump=True).get("a"))
        self.assertEqual("dump", sppasDictRepl(filename).get("a"))
        self.make_older(self.path_of("test.dump"))
        self.assertEqual("3", sppasDictRepl(self.write("a 3\n", "test.repl")).get("a"))

# ---------------------------------------------------------------------------


class TestMapping(unittest.TestCase):
    """Test of sppasMapping."""

    def setUp(self):
        self.replfile = os.path.join(paths.resources,
                                     "models",
                                     "models-fra",
                                     "monophones.repl")

    # -----------------------------------------------------------------------

    def test_init_with_dict(self):
        dict1 = sppasMapping(self.replfile)

        dict1.set_keep_miss(True)
        dict1.set_reverse(False)
        self.assertEqual("#", dict1.map_entry("sil"))
        self.assertEqual("@", dict1.map_entry("@"))
        self.assertEqual("+", dict1.map_entry("sp"))
        self.assertEqual("9", dict1.map_entry("oe"))

        dict1.set_keep_miss(True)
        dict1.set_reverse(True)
        self.assertEqual("@", dict1.map_entry("@"))
        self.assertEqual("sp", dict1.map_entry("+"))
        self.assertEqual("oe", dict1.map_entry("9"))

        dict1.set_keep_miss(True)
        dict1.set_reverse(False)
        self.assertEqual("toto", dict1.map_entry("toto"))
        dict1.set_keep_miss(False)
        self.assertEqual("", dict1.map_entry("toto"))

    # -----------------------------------------------------------------------

    def test_init_without_dict(self):
        dict2 = sppasMapping()
        dict2.set_keep_miss(True)
        dict2.set_reverse(False)
        dict2.add('+', "sp")
        self.assertEqual(len(dict2), 1)
        self.assertEqual("sp", dict2.map_entry("+"))

        dict2.add('+', "+")
        self.assertEqual(len(dict2), 1)
        self.assertEqual("sp|+", dict2.map_entry("+"))
        self.assertEqual("toto", dict2.map_entry("toto"))
        dict2.set_keep_miss(False)
        self.assertEqual("", dict2.map_entry("toto"))

        dict2.set_reverse(True)
        self.assertEqual("+", dict2.map_entry("+"))
        self.assertEqual("+", dict2.map_entry("sp"))
        self.assertEqual("", dict2.map_entry("a"))

    # -----------------------------------------------------------------------

    def test_map(self):
        dict1 = sppasMapping(self.replfile)
        dict1.set_keep_miss(True)
        self.assertEqual("a", dict1.map_entry("a"))
        self.assertEqual("9", dict1.map_entry("oe"))
        self.assertEqual("@", dict1.map_entry("@"))

        self.assertEqual("a-9+@", dict1.map("a-oe+@"))
        self.assertEqual("l|l.2|l.e k.O~.b.l.2|k.O~.b.l",
                         dict1.map("l|l.eu|l.e k.ooo~.b.l.eu|k.ooo~.b.l"))

        dict1.set_reverse(True)
        self.assertEqual("l|l.eu|l.e k.ooo~.b.l.eu|k.ooo~.b.l",
                         dict1.map("l|l.2|l.e k.O~.b.l.2|k.O~.b.l"))

        self.assertEqual("l|l-eu|l-e k-ooo~-b-l-eu|k-ooo~-b-l",
                         dict1.map("l|l-2|l-e k-O~-b-l-2|k-O~-b-l"))

        self.assertEqual("m-aaa-g-aaa-z-uuu~-z|m-aaa-g-aaa-z-uuu~",
                         dict1.map("m-A/-g-A/-z-U~/-z|m-A/-g-A/-z-U~/",
                                   delimiters=(" ", "|", "-")))

        dict1.set_reverse(False)
        self.assertEqual("a", dict1.map("a", delimiters=()))
        self.assertEqual("9", dict1.map("oe", delimiters=()))
        self.assertEqual("a9@", dict1.map("aoe@", delimiters=()))
        self.assertEqual(".", dict1.map(".", delimiters=()))
        self.assertEqual(" ", dict1.map(" ", delimiters=()))
        self.assertEqual("-", dict1.map("-", delimiters=()))
        self.assertEqual("9 ", dict1.map("oe ", delimiters=()))
        self.assertEqual("a-9@", dict1.map("a-oe@", delimiters=()))
        self.assertEqual("ll2 kO~.bl9", dict1.map("lleu kooo~.bloe",
                                                  delimiters=()))

        self.assertEqual("m-A/-g-A/-z-U~/-z|m-A/-g-A/-z-U~/",
                         dict1.map("m-aaa-g-aaa-z-uuu~-z|m-aaa-g-aaa-z-uuu~",
                                   delimiters=(" ", "|", "-")))

    # -----------------------------------------------------------------------

    def test_is_key(self):
        d = sppasMapping()
        d.add("a", " & ")
        self.assertTrue(" a " in d)
        self.assertFalse(" A " in d)
        self.assertFalse(d.is_key("a "))
        self.assertFalse(d.is_key("A"))

    # -----------------------------------------------------------------------

    def test_map_with_delim(self):
        d = sppasMapping()
        d.add("60", "soixante")
        d.add("70", "septante")
        d.add("70", "soixante-dix")
        self.assertEqual("soixante", d.map_entry("60"))
        self.assertEqual("septante|soixante-dix", d.map("70"))
        self.assertEqual("septante|soixante-dix;septante|soixante-dix",
                         d.map("70;70"))

    # -----------------------------------------------------------------------

    def test_options(self):
        """Their default values, and the ones which are given."""
        d = sppasMapping()
        self.assertFalse(d.get_reverse())
        self.assertEqual("", d.get_miss_symbol())
        d.set_reverse(True)
        self.assertTrue(d.get_reverse())
        d.set_miss_symbol(0)
        self.assertEqual("0", d.get_miss_symbol())

    # -----------------------------------------------------------------------

    def test_an_empty_table_changes_nothing(self):
        """Even if the missing entries are not kept."""
        d = sppasMapping()
        d.set_keep_miss(False)
        d.set_miss_symbol("?")
        self.assertEqual("a", d.map_entry("a"))
        self.assertEqual("a.b", d.map("a.b"))
        self.assertEqual("ab", d.map("ab", delimiters=()))

    # -----------------------------------------------------------------------

    @staticmethod
    def create():
        """Return a table where "ab" is not "a" then "b", and where two keys have the same value."""
        d = sppasMapping()
        for key, value in (("a", "A"), ("b", "B"), ("ab", "C"), ("e", "E"), ("é", "E")):
            d.add(key, value)
        d.set_miss_symbol("?")
        return d

    # -----------------------------------------------------------------------

    def test_missing_entries(self):
        """They are kept, or replaced by the symbol, in both directions."""
        d = TestMapping.create()
        self.assertEqual("A.x.B", d.map("a.x.b"))
        d.set_keep_miss(False)
        self.assertEqual("A.?.B", d.map("a.x.b"))
        self.assertEqual("?", d.map_entry("A"))
        d.set_reverse(True)
        self.assertEqual("a.?.e|é", d.map("A.a.E"))
        self.assertEqual("?", d.map_entry("a"))

    # -----------------------------------------------------------------------

    def test_delimiters(self):
        """They are kept, without the whitespace after them, and each default one is a delimiter."""
        d = TestMapping.create()
        for delimiter in (";", ",", "\n", " ", ".", "|", "+", "-"):
            self.assertEqual("A" + delimiter + "B", d.map("a" + delimiter + "b"))
        self.assertEqual("A,B", d.map("a,   b"))
        self.assertEqual("a_b", d.map("a_b"))
        self.assertEqual("A_b.a", d.map("a_b.a", delimiters=("_",)))
        self.assertEqual("A/./B", d.map("a.b", separator="/"))

    # -----------------------------------------------------------------------

    def test_nothing_is_missing_beside_a_delimiter(self):
        """There is no entry before the first delimiter, after the last one, or between two of them."""
        d = TestMapping.create()
        d.set_keep_miss(False)
        self.assertEqual(".A..B.", d.map(".a..b."))

    # -----------------------------------------------------------------------

    def test_the_longest_matching(self):
        """Without delimiters, the longest key is mapped; the options are the same ones after."""
        d = TestMapping.create()
        for keep_miss, expected in ((True, ("A", "C", "AC", "Cx", "xC", "CA", "xyA", "")),
                                    (False, ("A", "C", "AC", "C?", "?C", "CA", "??A", ""))):
            d.set_keep_miss(keep_miss)
            for text, mapped in zip(("a", "ab", "aab", "abx", "xab", "aba", "xya", ""), expected):
                self.assertEqual(mapped, d.map(text, delimiters=()))
            self.assertEqual("?", d.get_miss_symbol())
        self.assertEqual("?_C_A", d.map("xaba", delimiters=(), separator="_"))
        d.set_reverse(True)
        self.assertEqual("aaba", d.map("ACA", delimiters=()))

    # -----------------------------------------------------------------------

    def test_any_value_can_be_mapped(self):
        """The longest matching has no reserved value."""
        d = sppasMapping()
        d.add("xy", "UNKNOWN")
        self.assertEqual("UNKNOWN", d.map("xy", delimiters=()))

        # Neither has the reversed mapping, with a key of only one character.
        d.add("x", "AB")
        d.set_reverse(True)
        self.assertEqual("xxyx", d.map("ABUNKNOWNAB", delimiters=()))

# ---------------------------------------------------------------------------


class TestMappingFiles(FolderTestCase):
    """The files sppasMapping reads."""

    def test_load(self):
        """The table is the one of the file; the missing entries are kept, and there is no dump."""
        filename = self.write("sil #\nsp +\noe 9\noe 2\n", "monophones.repl")
        table = sppasMapping(filename)
        self.assertEqual(filename, table.get_filename())
        self.assertEqual("#", table.map_entry("sil"))
        self.assertEqual("a-9|2-+", table.map("a-oe-sp"))
        table.set_reverse(True)
        self.assertEqual("a.oe.sil", table.map("a.2.#"))
        self.assertEqual(["monophones.repl"], os.listdir(self.folder))

        # A dump which is there is not read.
        sppasDumpFile(filename).save_as_dump({"sil": "dump"})
        self.make_older(filename)
        self.assertEqual("#", sppasMapping(filename).map_entry("sil"))

# ---------------------------------------------------------------------------


class TestWordStrain(unittest.TestCase):
    """Test of sppasWordStrain."""

    def test_init_without_dict(self):
        dict1 = sppasWordStrain()
        self.assertEqual(0, len(dict1))
        self.assertTrue(dict1.is_empty())

    # -----------------------------------------------------------------------

    def test_init_with_dict(self):
        dict1 = sppasWordStrain(STRAIN_TEST)
        self.assertEqual(5, len(dict1))
        self.assertEqual("il", dict1.get("tu"))
        self.assertEqual("lui", dict1.get("te"))

# ---------------------------------------------------------------------------


class TestWordStrainFiles(FolderTestCase):
    """The files sppasWordStrain reads."""

    @staticmethod
    def entries_of(strain):
        """Return the entries (dict)."""
        return {key: strain.get(key) for key in strain}

    # -----------------------------------------------------------------------

    def test_two_columns(self):
        """The word and what replaces it."""
        filename = self.write("Tu il\ntu elle\ntu il\n\nalone\n")
        strain = sppasWordStrain(filename)
        self.assertEqual(["Tu", "tu"], list(strain))
        self.assertEqual("il", strain.get("Tu"))
        self.assertEqual(filename, strain.get_filename())
        self.assertEqual(["test.txt"], os.listdir(self.folder))

    # -----------------------------------------------------------------------

    def test_three_columns(self):
        """The most frequent replacement is kept, or the first one, and the words are in lower case."""
        strain = sppasWordStrain(self.write(
            "Tu 319 taire\r\n\ntu\t7048   il\ntu 20 elle\nalone\nte 9 lui\nTE 9 le\nles 10 le la\n"))
        self.assertEqual({"tu": "il", "te": "lui", "les": "le|la"},
                         TestWordStrainFiles.entries_of(strain))

    # -----------------------------------------------------------------------

    def test_the_mark_of_the_encoding(self):
        """It is not a part of the first word."""
        strain = sppasWordStrain(self.write("\ufefftu 319 taire\ntu 7048 il\n"))
        self.assertEqual({"tu": "il"}, TestWordStrainFiles.entries_of(strain))

    # -----------------------------------------------------------------------

    def test_the_name_of_a_file_with_three_columns(self):
        """It is given, like the one of a file with two columns."""
        filename = self.write("tu 319 taire\n")
        self.assertEqual(filename, sppasWordStrain(filename).get_filename())

    # -----------------------------------------------------------------------

    def test_a_file_which_starts_with_an_empty_line(self):
        """Its columns are the ones of its lines which are not empty."""
        strain = sppasWordStrain(self.write("\ntu 319 taire\n"))
        self.assertEqual({"tu": "taire"}, TestWordStrainFiles.entries_of(strain))

    # -----------------------------------------------------------------------

    def test_a_word_without_replacement(self):
        """It is ignored: it is not replaced by an empty string."""
        strain = sppasWordStrain(self.write("tu 319 taire\nte 10\n"))
        self.assertEqual({"tu": "taire"}, TestWordStrainFiles.entries_of(strain))

    # -----------------------------------------------------------------------

    def test_a_line_with_an_error(self):
        """It is ignored, and the other lines are read."""
        filename = self.write("tu 319 taire\nte x lui\nle 10 la\n")
        with self.assertLogs(level="WARNING") as logs:
            with self.assertWarnsRegex(UserWarning, "1 ignored"):
                strain = sppasWordStrain(filename)
        self.assertIn(str(FileFormatError(2, "te x lui")), logs.output[0])
        self.assertEqual({"tu": "taire", "le": "la"}, TestWordStrainFiles.entries_of(strain))

    # -----------------------------------------------------------------------

    def test_load_replaces_the_substitutions(self):
        """The ones which are there are not kept."""
        strain = sppasWordStrain(self.write("tu 319 taire\nte 10 lui\n"))
        strain.load(self.write("tu 1 il\n"))
        self.assertEqual({"tu": "il"}, TestWordStrainFiles.entries_of(strain))

    # -----------------------------------------------------------------------

    def test_load_nothing(self):
        """The substitutions which are there are kept."""
        strain = sppasWordStrain(self.write("tu 319 taire\n"))
        strain.load(None)
        self.assertEqual({"tu": "taire"}, TestWordStrainFiles.entries_of(strain))

    # -----------------------------------------------------------------------

    def test_an_encoding_error(self):
        """The file is not in UTF-8, at its beginning or far from it."""
        for content in ("é 1 e\n".encode("latin-1"), b"ab 1 a\n" * 5000 + "é 1 e\n".encode("latin-1")):
            with self.assertRaises(FileUnicodeError) as raised:
                sppasWordStrain(self.write(content))
            self.assertIn("test.txt", str(raised.exception))

    # -----------------------------------------------------------------------

    def test_a_missing_file(self):
        """It is the error of the package."""
        with self.assertRaises(FileIOError):
            sppasWordStrain(self.path_of("missing.txt"))

        # The substitutions which are there are kept.
        strain = sppasWordStrain(self.write("tu 319 taire\n"))
        with self.assertRaises(FileIOError):
            strain.load(self.path_of("missing.txt"))
        self.assertEqual({"tu": "taire"}, TestWordStrainFiles.entries_of(strain))
