# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_align.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Lexical Reprises automatic annotation.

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

import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from sppas.bin.spklexrep import spklexrep
from sppas.src.anndata.aio.aioutils import serialize_labels
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasInterval

from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.param import sppasParam
from sppas.src.annotations.SelfRepet.datastructs import DataSpeaker
from sppas.src.annotations.SpkLexRep.sppaslexrep import sppasLexRep
from sppas.src.annotations.SpkLexRep.sppaslexrep import LexReprise

# ---------------------------------------------------------------------------


class test_sppasLexReprise(unittest.TestCase):

    def test_eq(self):
        r1 = LexReprise(1, 3)
        r2 = LexReprise(1, 5)
        r3 = LexReprise(1, 3)
        reprises = [r1, r2, r3]

        self.assertEqual(r1, r3)
        self.assertNotEqual(r1, r2)
        self.assertEqual(r1, (1, 3))
        self.assertNotEqual(r1, (1, 4))

        self.assertTrue(r1 in reprises)
        self.assertTrue((1, 3) in reprises)
        self.assertFalse(1 in reprises)

# ---------------------------------------------------------------------------


class TestLexRepPackage(unittest.TestCase):

    def test_import_all(self):
        """Test the names which are exported by the package."""
        names = dict()
        exec("from sppas.src.annotations.SpkLexRep import *", names)
        self.assertIs(sppasLexRep, names["sppasLexRep"])

# ---------------------------------------------------------------------------


class test_sppasLexRep(unittest.TestCase):

    def setUp(self):

        # tiers
        self.tier_spk1 = sppasTier()
        self.tier_spk2 = sppasTier()

        # annotations
        self.content1 = ["bonjour", "ca", "va", "bien", "toi"]
        self.content2 = ["salut", "oui", "ca", "va", "bien"]
        self.loc1 = list()
        for i, c in enumerate(self.content1):
            loc = sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i) + 1.)))
            self.loc1.append(loc)
            self.tier_spk1.create_annotation(loc, sppasLabel(sppasTag(c)))
        for i, c in enumerate(self.content2):
            self.tier_spk2.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i+1))),
                sppasLabel(sppasTag(c)))

    # -----------------------------------------------------------------------

    def test_init(self):
        lex = sppasLexRep()
        self.assertEqual(lex._options["span"], 10)
        self.assertEqual(lex._options["spandur"], 3.)

    # -----------------------------------------------------------------------

    def test_tier_to_list(self):
        content, loc = sppasLexRep.tier_to_list(self.tier_spk1, True)
        self.assertEqual(self.content1, content)
        self.assertEqual(self.loc1, loc)

        content, loc = sppasLexRep.tier_to_list(self.tier_spk2, False)
        self.assertEqual(self.content2, content)
        self.assertEqual(0, len(loc))

    # -----------------------------------------------------------------------

    def test_get_longest(self):
        dataspk1 = DataSpeaker(["oui", "ça", "va", "très", "bien"])
        dataspk2 = DataSpeaker(["toto", "oui", "ça"])
        self.assertEqual(sppasLexRep.get_longest(dataspk1, dataspk2), 1)
        self.assertEqual(sppasLexRep.get_longest(dataspk2, dataspk1), -1)
        self.assertEqual(sppasLexRep.get_longest(dataspk2, dataspk2), 2)

        # no matter if a non-speech event occurs in the middle of the
        # repeated sequence
        dataspk2 = DataSpeaker(["toto", "oui", "#", "ça", "va"])
        self.assertEqual(sppasLexRep.get_longest(dataspk1, dataspk2), 2)

        # no matter if a non-speech event occurs in the middle of the
        # source sequence
        dataspk1 = DataSpeaker(["oui", "#", "ça", "va", "très", "bien"])
        dataspk2 = DataSpeaker(["toto", "oui", "ça"])
        self.assertEqual(sppasLexRep.get_longest(dataspk1, dataspk2), 2)

        # no matter if tokens are not repeated in the same order
        dataspk1 = DataSpeaker(["ça", "#", "oui", "va", "très", "bien"])
        dataspk2 = DataSpeaker(["toto", "oui", "ça"])
        self.assertEqual(sppasLexRep.get_longest(dataspk1, dataspk2), 2)

        # no matter if tokens are not repeated in the same order
        dataspk1 = DataSpeaker(["ça", "va", "bien"])
        dataspk2 = DataSpeaker(["ça", "#", "va"])
        self.assertEqual(sppasLexRep.get_longest(dataspk1, dataspk2), 1)

    # -----------------------------------------------------------------------

    def test_select(self):
        lexvar = sppasLexRep()

        dataspk1 = DataSpeaker(["ça", "va", "très", "bien", "oui"])
        dataspk2 = DataSpeaker(["bonjour", "ça", "va", "très", "bien"])
        self.assertTrue(lexvar.select(4, dataspk1, dataspk2))

        dataspk1 = DataSpeaker(["oui", "oui", "oui", "ça", "va", "très", "bien"])
        dataspk2 = DataSpeaker(["ah", "oui"])
        self.assertTrue(lexvar.select(2, dataspk1, dataspk2))

    # -----------------------------------------------------------------------

    def test_get_longest_selected(self):
        lexvar = sppasLexRep()

        dataspk1 = DataSpeaker(["ça", "va", "très", "bien", "oui"])
        dataspk2 = DataSpeaker(["bonjour", "ça", "va", "très", "bien"])
        self.assertEqual(3, lexvar._get_longest_selected(dataspk1, dataspk2))

        dataspk2 = DataSpeaker(["bonjour", "#", "non", "pas", "vraiment"])
        self.assertEqual(-1, lexvar._get_longest_selected(dataspk1, dataspk2))

        dataspk2 = DataSpeaker(["bien", "#", "oui"])
        self.assertEqual(-1, lexvar._get_longest_selected(dataspk1, dataspk2))

        dataspk2 = DataSpeaker(["ça", "#", "ça", "ça", "ça"])
        self.assertEqual(0, lexvar._get_longest_selected(dataspk1, dataspk2))

        dataspk2 = DataSpeaker(["ça", "#", "va", "xx", "xx"])
        self.assertEqual(1, lexvar._get_longest_selected(dataspk1, dataspk2))

    # -----------------------------------------------------------------------

    def test_add_source(self):
        dataspk = DataSpeaker(["bonjour", "#", "non", "pas", "vraiment", "non"])
        sources = list()
        sppasLexRep._add_source(sources, 1, 3, dataspk)
        self.assertEqual(len(sources), 1)
        self.assertTrue((1, 3) in sources)

        sppasLexRep._add_source(sources, 1, 5, dataspk)
        self.assertEqual(len(sources), 2)
        self.assertTrue((1, 5) in sources)

        sppasLexRep._add_source(sources, 1, 3, dataspk)
        self.assertEqual(len(sources), 2)
        self.assertTrue((1, 3) in sources)

    # -----------------------------------------------------------------------

    def test_detect_all_sources(self):
        dataspk1 = ["bonjour", "moi", "ca", "va", "bien", "#", "et", "toi", "ca", "ok", "#"]
        dataspk2 = ["oui", "toi", "#", "comment", "ca", "#", "va"]
        lexvar = sppasLexRep()
        lexvar.set_span(5)
        lexvar.set_span_duration(10)
        winspk1 = lexvar.windowing(dataspk1)
        winspk2 = lexvar.windowing(dataspk2)

        # in one way
        sources = lexvar._detect_all_sources(winspk1, winspk2)
        self.assertEqual(2, len(sources))

        self.assertTrue((2, 1) in sources)
        self.assertEqual("ca va", serialize_labels(sources[0].get_labels(), " "))

        self.assertTrue((7, 1) in sources)
        self.assertEqual("toi ca", serialize_labels(sources[1].get_labels(), " "))

        # in the other way
        sources = lexvar._detect_all_sources(winspk2, winspk1)
        self.assertEqual(len(sources), 2)

        self.assertTrue((1, 0) in sources)
        self.assertEqual("toi", serialize_labels(sources[0].get_labels(), " "))

        self.assertTrue((4, 2) in sources)
        self.assertEqual("ca # va", serialize_labels(sources[1].get_labels(), " "))

    # -----------------------------------------------------------------------

    def test_sources_identifiers(self):
        content = ["bonjour", "moi", "ca", "va", "bien", "#", "et", "toi", "ca", "va", "#"]
        dataspk = DataSpeaker(content)

        sources = list()
        sppasLexRep._add_source(sources, 1, 3, dataspk)    # moi ca va
        sppasLexRep._add_source(sources, 1, 6, dataspk)    # moi ca va bien # et
        sppasLexRep._add_source(sources, 1, 3, dataspk)    # moi ca va
        sppasLexRep._add_source(sources, 2, 4, dataspk)    # ca va bien
        sppasLexRep._add_source(sources, 8, 10, dataspk)   # ca va bien
        self.assertEqual(len(sources), 4)
        expected_keys = [(1, 3), (1, 6), (2, 4), (8, 10)]
        for expected in expected_keys:
            self.assertTrue(expected in sources)

        # (2,4) and (8,10) should be merged: they are corresponding to the same content

    # -----------------------------------------------------------------------

    def test_create_tier(self):
        sources = list()

        lexvar = sppasLexRep()
        lexvar.set_span(10)
        lexvar._add_source(sources, 1, 2, DataSpeaker(self.content1[1:4]))   # ca va bien

        tier_tok = lexvar.create_tier(sources, self.loc1)
        self.assertEqual(1, len(tier_tok))
        self.assertEqual("ca va bien", serialize_labels(tier_tok[0].get_labels(), " "))

        lexvar._add_source(sources, 4, 0, DataSpeaker(self.content1[4:5]))   # toi
        tier_tok = lexvar.create_tier(sources, self.loc1)
        self.assertEqual(2, len(tier_tok))
        self.assertEqual("ca va bien", serialize_labels(tier_tok[0].get_labels(), " "))
        self.assertEqual("toi", serialize_labels(tier_tok[1].get_labels(), " "))

    # -----------------------------------------------------------------------

    def test_windowing(self):
        lexvar = sppasLexRep()
        lexvar.set_span(5)
        lexvar.set_span_duration(5.)

        # all windows are of the "span" size because there's not time limit
        wins = lexvar.windowing(self.content1, location=None)
        self.assertEqual(len(wins), 5)
        for i, w in enumerate(wins):
            size = min(5, len(wins)-i)
            self.assertEqual(size, len(w))

        wins = lexvar.windowing(self.content1, self.loc1)
        self.assertEqual(len(wins), 5)
        for i, w in enumerate(wins):
            size = min(5, len(wins)-i)
            self.assertEqual(size, len(w))

        lexvar.set_span_duration(2.5)
        wins = lexvar.windowing(self.content1, self.loc1)
        self.assertEqual(len(wins), 5)
        for i, w in enumerate(wins):
            size = min(2, len(wins)-i)
            self.assertEqual(size, len(w))

    # -----------------------------------------------------------------------

    def test_lexrep_detect(self):
        lexvar = sppasLexRep()
        lexvar.set_span(5)
        t1, t2 = lexvar.lexical_variation_detect(self.tier_spk1, self.tier_spk2)
        self.assertEqual(len(t1), 1)
        self.assertEqual(len(t2), 1)
        self.assertEqual(t1.get_name(), "LexRepContent-1")
        self.assertEqual(t2.get_name(), "LexRepContent-2")
        self.assertEqual("ca va bien", serialize_labels(t1[0].get_labels(), " "))
        self.assertEqual("ca va bien", serialize_labels(t2[0].get_labels(), " "))

# ---------------------------------------------------------------------------


class TestRunLexRep(unittest.TestCase):
    """The lexical reprises of two files of a speaker."""

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_lexrep_")
        self.output = os.path.join(self.folder, "result.xra")

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def write(self, name, content):
        """Write a text file, and return its name."""
        filename = os.path.join(self.folder, name)
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        return filename

    # -----------------------------------------------------------------------

    def write_tokens(self, name, text):
        """Write a file with an interval of 0.2 seconds for each token.

        The alternatives of a token are separated by "|".

        :return: (str) Name of the file

        """
        trs = sppasTranscription("trs")
        tier = trs.create_tier("TokensAlign")
        for i, token in enumerate(text.split()):
            tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(i * 0.2), sppasPoint((i + 1) * 0.2))),
                sppasLabel([sppasTag(alternative) for alternative in token.split("|")]))
        filename = os.path.join(self.folder, name)
        sppasTrsRW(filename).write(trs)
        return filename

    # -----------------------------------------------------------------------

    def inputs(self, text1, text2):
        """Return the input files with the given tokens."""
        return [self.write_tokens("file1.xra", text1)], [self.write_tokens("file2.xra", text2)]

    # -----------------------------------------------------------------------

    def contents(self, trs, name):
        """Return the text of each annotation of a tier (list of str)."""
        return [serialize_labels(ann.get_labels(), separator=" ") for ann in trs.find(name)]

    # -----------------------------------------------------------------------

    def annotation(self, **options):
        """Return the annotation, with the given values of its options."""
        parameters = sppasParam(["lexrep.json"])
        for key in options:
            parameters.set_option_value(0, key, options[key])
        lexrep = sppasLexRep()
        lexrep.fix_options(parameters.get_options(0))
        return lexrep

    # -----------------------------------------------------------------------

    def test_symbols(self):
        """Only the symbols of an orthographic transcription are not tokens."""
        lexrep = self.annotation(stopwords="False")
        trs = lexrep.run(self.inputs("the laugh # noise + stops", "the @ laugh noise * here"))
        self.assertEqual(["the laugh noise"], self.contents(trs, "LexRepContent-1"))
        self.assertEqual(["the laugh noise"], self.contents(trs, "LexRepContent-2"))

    # -----------------------------------------------------------------------

    def test_alternatives(self):
        """Each alternative of a token is examined with the next tokens."""
        lexrep = self.annotation(stopwords="False")
        for other in ("ses chats", "ces chats"):
            trs = lexrep.run(self.inputs("ses|ces chats", other))
            self.assertEqual([other], self.contents(trs, "LexRepContent-1"))
            self.assertEqual([other], self.contents(trs, "LexRepContent-2"))

        # An alternative is not followed by another one of the same token
        trs = lexrep.run(self.inputs("ses|ces chats", "ses ces"))
        self.assertEqual(["ses"], self.contents(trs, "LexRepContent-1"))
        self.assertEqual(["ses", "ces"], self.contents(trs, "LexRepContent-2"))

        # Both files have alternatives
        trs = lexrep.run(self.inputs("ses|ces chats noirs", "ces|c'est chats|chat blancs"))
        self.assertEqual(["ces chats"], self.contents(trs, "LexRepContent-1"))
        self.assertEqual(["ces chats"], self.contents(trs, "LexRepContent-2"))

    # -----------------------------------------------------------------------

    def test_relevance_of_alternatives(self):
        """The repeated alternative has to be relevant, not the other ones."""
        lexrep = self.annotation(stopwords="False")
        lexrep.load_resources(self.write("list.stp", "ces\n"), lang="fra")

        trs = lexrep.run(self.inputs("ses|ces chats", "ces chiens"))
        self.assertEqual([], self.contents(trs, "LexRepContent-1"))
        trs = lexrep.run(self.inputs("ses|ces chats", "ses chiens"))
        self.assertEqual(["ses"], self.contents(trs, "LexRepContent-1"))

    # -----------------------------------------------------------------------

    def test_several_labels(self):
        """The reprises of the labels of an annotation are in the same annotation."""
        lexrep = self.annotation(stopwords="False")
        trs = sppasTranscription("trs")
        tier = trs.create_tier("TokensAlign")
        tier.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(0.2))),
            [sppasLabel(sppasTag("bon")), sppasLabel(sppasTag("jour"))])
        filename = os.path.join(self.folder, "labels.xra")
        sppasTrsRW(filename).write(trs)

        # The tokens of the other file are never in the same window
        other = self.write_tokens("other.xra", "bon " + "x " * 20 + "jour")
        trs = lexrep.run(([filename], [other]))
        self.assertEqual(["bon jour"], self.contents(trs, "LexRepContent-1"))
        self.assertEqual(["bon", "jour"], self.contents(trs, "LexRepContent-2"))

    # -----------------------------------------------------------------------

    def test_option_stopwords(self):
        """The stop-words of the speaker are estimated only if the option is enabled."""
        inputs = self.inputs("le le le chat le le dort ici", "le le le chien le le mange bien")

        trs = self.annotation(stopwords="True").run(inputs)
        self.assertEqual(["le le le"], self.contents(trs, "LexRepContent-1")[:1])
        stops = [ann.get_best_tag().get_typed_content() for ann in trs.find("StopWord-1")]
        self.assertEqual([True, True, True, False, True, True, False, False], stops)
        stops = [ann.get_best_tag().get_typed_content() for ann in trs.find("StopWord-2")]
        self.assertEqual([True, True, True, False, True, True, False, False], stops)

        trs = self.annotation(stopwords="False").run(inputs)
        self.assertIsNone(trs.find("StopWord-1"))
        self.assertIsNone(trs.find("StopWord-2"))

    # -----------------------------------------------------------------------

    def test_estimated_stopwords_are_not_relevant(self):
        """A single estimated stop-word is not a lexical reprise."""
        inputs = self.inputs("le chat le dort le ici le", "le chien le mange le bien le")

        trs = self.annotation(stopwords="False").run(inputs)
        self.assertEqual(["le", "le", "le", "le"], self.contents(trs, "LexRepContent-1"))

        trs = self.annotation(stopwords="True").run(inputs)
        self.assertEqual([], self.contents(trs, "LexRepContent-1"))
        self.assertEqual([], self.contents(trs, "LexRepContent-2"))

    # -----------------------------------------------------------------------

    def test_option_alpha(self):
        """The coefficient changes the estimated stop-words."""
        inputs = self.inputs("le chat le dort ici bien", "le chien le mange ici bien")
        expected = {"0.5": [False] * 6, "1.0": [True, False, True, False, False, False]}
        for alpha in expected:
            trs = self.annotation(alpha=alpha).run(inputs)
            stops = [ann.get_best_tag().get_typed_content() for ann in trs.find("StopWord-1")]
            self.assertEqual(expected[alpha], stops)

    # -----------------------------------------------------------------------

    def test_replacements(self):
        """The reprises are searched in the tokens of the replacement list."""
        stop_list = self.write("list.stp", "il\nje\n")
        self.write("list.lem", "dort dormir\ndors dormir\n")
        lexrep = self.annotation(stopwords="False")
        lexrep.load_resources(stop_list, lang="fra")

        trs = lexrep.run(self.inputs("il dort", "je dors"))
        self.assertEqual(["il", "dormir"], self.contents(trs, "TokenStrain-1"))
        self.assertEqual(["je", "dormir"], self.contents(trs, "TokenStrain-2"))
        self.assertEqual(["dormir"], self.contents(trs, "LexRepContent-1"))
        self.assertEqual(["dormir"], self.contents(trs, "LexRepContent-2"))

    # -----------------------------------------------------------------------

    def test_without_reprise(self):
        """No file is created if there is no lexical reprise."""
        for stopwords in ("True", "False"):
            with self.assertRaises(EmptyOutputError):
                self.annotation(stopwords=stopwords).run(self.inputs("a b c d e", "f g h i j"), self.output)
            self.assertFalse(os.path.exists(self.output))

    # -----------------------------------------------------------------------

    def run_program(self, *arguments):
        """Return what the program prints, to annotate the files with the given arguments."""
        printed = io.StringIO()
        file1, file2 = self.inputs("bonjour ça va bien toi", "salut oui ça va bien")
        command = ["spklexrep.py", "-i", file1[0], "-s", file2[0]]
        with patch.object(sys, "argv", command + list(arguments)):
            with contextlib.redirect_stdout(printed):
                spklexrep()
        return printed.getvalue()

    # -----------------------------------------------------------------------

    def test_program_with_output(self):
        """The program creates the output file."""
        self.run_program("-r", self.write("list.stp", "le\n"), "-o", self.output)
        trs = sppasTrsRW(self.output).read()
        self.assertEqual(["ça va bien"], self.contents(trs, "LexRepContent-1"))
        self.assertEqual(["ça va bien"], self.contents(trs, "LexRepContent-2"))

    # -----------------------------------------------------------------------

    def test_program_without_output(self):
        """The program prints all the tokens of a reprise."""
        printed = self.run_program("-r", self.write("list.stp", "le\n"))
        self.assertEqual(2, printed.count("ça va bien"))

    # -----------------------------------------------------------------------

    def test_program_without_stop_list(self):
        """The list of stop-words is required."""
        errors = io.StringIO()
        with contextlib.redirect_stderr(errors):
            with self.assertRaises(SystemExit):
                self.run_program()
        self.assertIn("option -r is required with option -i", errors.getvalue())
