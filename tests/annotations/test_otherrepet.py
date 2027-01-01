# -*- coding: utf8 -*-
"""
:filename: tests.annotations.test_otherrepet.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Other-Repetitions automatic annotation.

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

import os
import unittest

from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata.aio.aioutils import serialize_labels
from sppas.src.annotations.annotationsexc import EmptyInputError
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.SelfRepet.datastructs import DataSpeaker
from sppas.src.annotations.OtherRepet.rules import OtherRules
from sppas.src.annotations.OtherRepet.detectrepet import OtherRepetition
from sppas.src.annotations.OtherRepet.sppasrepet import sppasOtherRepet

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------


class TestOtherRules(unittest.TestCase):

    def test_rule_strict(self):
        r = OtherRules(['euh'])
        d1 = DataSpeaker(["tok1", "tok2", "tok3", "euh", "ok"])
        d2 = DataSpeaker(["bla", "tok1", "tok2"])
        d3 = DataSpeaker(["bla", "tok1", "tok2", "tok3"])
        d4 = DataSpeaker(["tok1", "euh", "tok2", "tok3"])
        self.assertFalse(r.rule_strict(0, 1, d1, d2))
        self.assertFalse(r.rule_strict(0, 2, d1, d2))
        self.assertTrue(r.rule_strict(0, 2, d1, d3))
        self.assertFalse(r.rule_strict(0, 2, d1, d4))

        # A part of a word is not a word
        d1 = DataSpeaker(["il", "a", "un"])
        self.assertFalse(r.rule_strict(0, 2, d1, DataSpeaker(["avril", "a", "une"])))
        self.assertFalse(r.rule_strict(0, 2, d1, DataSpeaker(["il", "a", "une"])))
        self.assertTrue(r.rule_strict(0, 2, d1, DataSpeaker(["il", "a", "un"])))

    def test_find_echos(self):
        r = OtherRepetition(['euh'])
        d1 = DataSpeaker(["tok1", "tok2", "tok3", "euh", "ok"])
        d2 = DataSpeaker(["bla", "tok1", "tok2", "euh", "oui", "tok1"])
        r.detect(d1, d2)
        self.assertEqual(r.get_source(), (0, 1))
        d1 = DataSpeaker(["a", "x1", "x2", "x3", "euh", "ok"])
        d2 = DataSpeaker(["x2", "blabla", "x3", "x2", "x1", "yep", "oui", "x2", "ya", "x1"])
        r.detect(d1, d2)
        self.assertEqual((1, 3), r.get_source())
        self.assertEqual([0, 2, 3, 4, 7, 9], r.get_all_echos())
        self.assertEqual([(2, 4)], r.get_echos())

    # -----------------------------------------------------------------------

    def test_detect_never_skips_a_word(self):
        """A word which is not in the source is never in an echo."""
        r = OtherRepetition()
        r.detect(DataSpeaker(["chat", "noir"]), DataSpeaker(["chat", "très", "noir"]))
        self.assertEqual((0, 1), r.get_source())
        self.assertEqual([(0, 0), (2, 2)], r.get_echos())

    # -----------------------------------------------------------------------

    def test_detect_skips_a_symbol(self):
        """A symbol, like a silence, a pause or a laugh, can be in an echo."""
        r = OtherRepetition()
        for symbol in ("#", "+", "*", "@", "dummy"):
            r.detect(DataSpeaker(["chat", "noir"]), DataSpeaker(["chat", symbol, "noir"]))
            self.assertEqual([(0, 2)], r.get_echos())

    # -----------------------------------------------------------------------

    def test_detect_included_part(self):
        """A part of the echo which is included in another one is ignored."""
        r = OtherRepetition()
        r.detect(DataSpeaker(["noir", "chat", "noir"]), DataSpeaker(["chat", "+", "noir"]))
        self.assertEqual((0, 2), r.get_source())
        self.assertEqual([(0, 2)], r.get_echos())

# ---------------------------------------------------------------------------


class TestOtherRepetRun(FolderTestCase):
    """The detection of the other-repetitions of two files."""

    def setUp(self):
        super(TestOtherRepetRun, self).setUp()
        self.repet = sppasOtherRepet()
        self.output = self.path_of("speakers-orepet.xra")

    # -----------------------------------------------------------------------

    def write_tokens(self, speaker, text, start=0., duration=1.):
        """Write a file with a tier of time-aligned tokens, and return its name.

        :param speaker: (str) Name of the speaker
        :param text: (str) Tokens, separated by a whitespace
        :param start: (float) Beginning of the first token
        :param duration: (float) Duration of each token
        :return: (str)

        """
        trs = sppasTranscription(speaker)
        tier = trs.create_tier("TokensAlign")
        for i, token in enumerate(text.split()):
            begin = round(start + i * duration, 3)
            end = round(start + (i + 1) * duration, 3)
            tier.create_annotation(
                sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                sppasLabel(sppasTag(token)))
        filename = self.path_of(speaker + "-palign.xra")
        sppasTrsRW(filename).write(trs)
        return filename

    # -----------------------------------------------------------------------

    def detect(self, source, echo):
        """Return the result which is saved into a file.

        :param source: (str) Tokens of the main speaker
        :param echo: (str) Tokens of the echoing speaker
        :return: (sppasTranscription)

        """
        inputs = ([self.write_tokens("source", source)], [self.write_tokens("echo", echo)])
        self.assertEqual([self.output], self.repet.run(inputs, self.output))
        return sppasTrsRW(self.output).read()

    # -----------------------------------------------------------------------

    @staticmethod
    def contents(tier):
        """Return the content of each annotation of a tier (list of str)."""
        return [serialize_labels(ann.get_labels(), separator=" ") for ann in tier]

    # -----------------------------------------------------------------------

    @staticmethod
    def stops(trs):
        """Return if each token of the source is a stop-word (list of bool)."""
        return [ann.get_best_tag().get_typed_content() for ann in trs.find("StopWord")]

    # -----------------------------------------------------------------------

    def test_run(self):
        """A strict echo, then an echo with an inserted word."""
        self.repet.set_alpha(0.)
        trs = self.detect("le chat noir # bon #", "# # # un chat noir #")
        self.assertEqual(["chat noir"], self.contents(trs.find("OR-SrcStrain")))
        self.assertEqual(["strict"], self.contents(trs.find("OR-SrcType")))
        self.assertEqual(["R1"], self.contents(trs.find("OR-Echo")))

        trs = self.detect("le chat noir # bon #", "# # # chat très noir #")
        self.assertEqual(["chat noir"], self.contents(trs.find("OR-SrcStrain")))
        self.assertEqual(["split:2"], self.contents(trs.find("OR-SrcType")))
        self.assertEqual(["R1", "R1"], self.contents(trs.find("OR-Echo")))

    # -----------------------------------------------------------------------

    def test_strict_repetition_of_stopwords(self):
        """A source with only stop-words is accepted only if its words are strictly repeated."""
        self.write("il\na\nun\n", "fra.stp")
        self.repet.load_resources(self.path_of("fra.vocab"), "fra")
        self.repet.set_use_stopwords(False)

        trs = self.detect("il a un #", "# # il a un #")
        self.assertEqual(["il a un"], self.contents(trs.find("OR-SrcStrain")))

        with self.assertRaises(EmptyOutputError):
            self.detect("il a un #", "# # a bon un bon il bon avril a une #")

    # -----------------------------------------------------------------------

    def test_last_token(self):
        """The last token of the main speaker can be a source, without a silence after it."""
        self.repet.set_alpha(0.)
        trs = self.detect("# oui # chat", "# # # # chat #")
        self.assertEqual(["chat"], self.contents(trs.find("OR-SrcStrain")))
        self.assertEqual(["R1"], self.contents(trs.find("OR-Echo")))

    # -----------------------------------------------------------------------

    def test_same_echo_of_two_sources(self):
        """The label is added to the same echo, even if another one overlaps it."""
        self.repet.set_alpha(0.)
        trs = self.detect("chat noir # noir # noir # # #", "a b c d e f chat noir #")
        self.assertEqual(["chat noir", "noir", "noir"], self.contents(trs.find("OR-SrcStrain")))
        self.assertEqual(["R1", "R2 R3"], self.contents(trs.find("OR-Echo")))

        # The key of each label is the identifier of its source
        sources = [ann.get_meta("id") for ann in trs.find("OR-Source")]
        keys = [label.get_key() for ann in trs.find("OR-Echo") for label in ann.get_labels()]
        self.assertEqual(sources, keys)

    # -----------------------------------------------------------------------

    def test_option_stopwords(self):
        """The stop-words of the echoing speaker are used only if the option is enabled."""
        source = "le # ours # #"
        echo = "# le le le le lion un ours chat #"

        # "le" is a stop-word of the echoing speaker: it is not a source
        trs = self.detect(source, echo)
        self.assertEqual(["ours"], self.contents(trs.find("OR-SrcStrain")))
        self.assertEqual([True, False], self.stops(trs))

        self.repet.set_use_stopwords(False)
        trs = self.detect(source, echo)
        self.assertEqual(["le", "ours"], self.contents(trs.find("OR-SrcStrain")))
        self.assertIsNone(trs.find("StopWord"))

        # No minimum number of tokens is required
        trs = self.detect("chat #", "# chat #")
        self.assertEqual(["chat"], self.contents(trs.find("OR-SrcStrain")))

    # -----------------------------------------------------------------------

    def test_run_without_repetition(self):
        """No file is created if there is no other-repetition."""
        self.repet.set_alpha(0.)
        with self.assertRaises(EmptyOutputError):
            self.detect("le chat #", "# un ours #")
        self.assertFalse(os.path.exists(self.output))

    # -----------------------------------------------------------------------

    def test_minimum_of_silences(self):
        """At least 5% of the intervals are silences: they delimit the IPUs."""
        self.repet.set_alpha(0.)
        words = " ".join(["mot{:d}".format(i) for i in range(18)])

        # 1 silence for 19 words
        tokens = "# {:s} chat".format(words)
        trs = self.detect(tokens, tokens)
        self.assertEqual(1, len(trs.find("OR-Source")))

        # 1 silence for 20 words, for each speaker
        with self.assertRaises(ValueError):
            self.detect(tokens + " noir", tokens)
        with self.assertRaises(ValueError):
            self.detect(tokens, tokens + " noir")

        # The other symbols do not delimit the IPUs
        for symbol in ("+", "*", "@", "dummy"):
            with self.assertRaises(ValueError):
                self.detect(tokens.replace("#", symbol), tokens)
            with self.assertRaises(ValueError):
                self.detect(tokens, tokens.replace("#", symbol))

    # -----------------------------------------------------------------------

    def test_radius(self):
        """An echo can start until 40 ms before the beginning of the source."""
        self.repet.set_alpha(0.)
        source = self.write_tokens("source", "chat noir #", start=1.)
        for start, expected in ((1.2, ["chat noir"]), (1., ["chat noir"]), (0.97, ["chat noir"]), (0.95, [])):
            echo = self.write_tokens("echo", "chat noir #", start=start)
            trs = self.repet.run(([source], [echo]))
            with self.subTest(start=start):
                self.assertEqual(expected, self.contents(trs.find("OR-SrcStrain")))

    # -----------------------------------------------------------------------

    def test_radius_with_short_tokens(self):
        """The duration of a token can be less than the radius."""
        self.repet.set_alpha(0.)
        source = self.write_tokens("source", "chat noir #", start=1., duration=0.03)
        echo = self.write_tokens("echo", "chat noir #", start=2., duration=0.03)
        trs = self.repet.run(([source], [echo]))
        self.assertEqual(["chat noir"], self.contents(trs.find("OR-SrcStrain")))

    # -----------------------------------------------------------------------

    def test_run_with_empty_tier(self):
        """The error is the one of an empty tier, for each speaker."""
        with self.assertRaises(EmptyInputError):
            self.detect("", "# un ours #")
        with self.assertRaises(EmptyInputError):
            self.detect("le chat #", "")
