# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_lexmetric.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Lexical Metrics automatic annotation.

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
import json
import os
import sys
import unittest
from unittest.mock import patch

from sppas.bin.lexmetric import lexmetric
from sppas.core.config import paths
from sppas.src.anndata import sppasCtrlVocab
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasTier
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag

from sppas.src.annotations import sppasLexMetric
from sppas.src.annotations import sppasParam
from sppas.src.annotations.annotationsexc import EmptyInputError
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.LexMetric.occrank import OccRank
from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------


class TestOccRank(unittest.TestCase):
    """Test of the class OccRank

    """

    def test_create(self):
        """... Test initialize."""
        with self.assertRaises(TypeError):
             OccRank(tier="toto")

    def test_alt(self):
        """... Test get and set of the option alt."""
        ocrk = OccRank(sppasTier("test"))
        self.assertTrue(ocrk.get_use_alt())

        ocrk.set_use_alt(False)
        self.assertFalse(ocrk.get_use_alt())

    def test_occ(self):
        """... Test estimation of occurrences."""
        ocrk = OccRank(sppasTier("test"), alt=True)
        occ_tier = ocrk.occ()
        self.assertEqual(0, len(occ_tier))

        # Test a tier without / with one or more labels.
        tier = sppasTier("")
        tier.create_annotation(sppasLocation(sppasPoint(1)))
        tier.create_annotation(sppasLocation(sppasPoint(2)), [])
        tier.create_annotation(sppasLocation(sppasPoint(3)), sppasLabel(sppasTag("a")))
        tier.create_annotation(sppasLocation(sppasPoint(4)),
                               [sppasLabel(sppasTag("a")), sppasLabel(sppasTag("b"))])

        ocrk = OccRank(tier, alt=True)
        occ_tier = ocrk.occ()
        self.assertEqual(2, len(occ_tier))
        # sppasPoint(3)=a
        self.assertEqual(2, occ_tier[0].get_best_tag().get_typed_content())
        # sppasPoint(4), label1=a
        self.assertEqual(2, occ_tier[1].get_best_tag(0).get_typed_content())
        # sppasPoint(4), label2=b
        self.assertEqual(1, occ_tier[1].get_best_tag(1).get_typed_content())

        # Test a tier with one or more labels, with alternative tags.
        tier.create_annotation(sppasLocation(sppasPoint(5)),
                               sppasLabel([sppasTag("a"), sppasTag("c")], [0.2, 0.8]))
        tier.create_annotation(sppasLocation(sppasPoint(6)),
                               [sppasLabel([sppasTag("c"), sppasTag("a")], [0.8, 0.2])])

        ocrk = OccRank(tier, alt=True)
        occ_tier = ocrk.occ()
        self.assertEqual(4, len(occ_tier))
        # sppasPoint(3)=a
        self.assertEqual(4, occ_tier[0].get_best_tag().get_typed_content())
        # sppasPoint(4), label1=a
        self.assertEqual(4, occ_tier[1].get_best_tag(0).get_typed_content())
        # sppasPoint(4), label2=b
        self.assertEqual(1, occ_tier[1].get_best_tag(1).get_typed_content())
        # sppasPoint(5), label=tag1=a
        self.assertEqual(4, occ_tier[2].get_labels()[0][0][0].get_typed_content())
        # sppasPoint(5), label=tag2=c
        self.assertEqual(2, occ_tier[2].get_labels()[0][1][0].get_typed_content())
        # sppasPoint(6), label=tag1=c
        self.assertEqual(2, occ_tier[3].get_labels()[0][0][0].get_typed_content())
        # sppasPoint(5), label=tag2=a
        self.assertEqual(4, occ_tier[3].get_labels()[0][1][0].get_typed_content())

        ocrk.set_use_alt(False)
        occ_tier = ocrk.occ()
        self.assertEqual(4, len(occ_tier))
        # sppasPoint(3)=a
        self.assertEqual(2, occ_tier[0].get_best_tag().get_typed_content())
        # sppasPoint(4), label1=a
        self.assertEqual(2, occ_tier[1].get_best_tag(0).get_typed_content())
        # sppasPoint(4), label2=b
        self.assertEqual(1, occ_tier[1].get_best_tag(1).get_typed_content())
        # sppasPoint(5), label=c
        self.assertEqual(2, occ_tier[2].get_best_tag().get_typed_content())
        # sppasPoint(6), label=c
        self.assertEqual(2, occ_tier[3].get_best_tag().get_typed_content())

    def test_rank(self):
        """... Test estimation of rank."""
        ocrk = OccRank(sppasTier("test"), alt=True)
        occ_tier = ocrk.occ()
        self.assertEqual(0, len(occ_tier))

        # Test a tier without / with one or more labels.
        tier = sppasTier("")
        tier.create_annotation(sppasLocation(sppasPoint(1)))
        tier.create_annotation(sppasLocation(sppasPoint(2)), [])
        tier.create_annotation(sppasLocation(sppasPoint(3)), sppasLabel(sppasTag("a")))
        tier.create_annotation(sppasLocation(sppasPoint(4)),
                               [sppasLabel(sppasTag("a")), sppasLabel(sppasTag("b"))])
        tier.create_annotation(sppasLocation(sppasPoint(5)),
                               sppasLabel([sppasTag("a"), sppasTag("c")], [0.2, 0.8]))
        tier.create_annotation(sppasLocation(sppasPoint(6)),
                               [sppasLabel([sppasTag("c"), sppasTag("a")], [0.8, 0.2])])

        ocrk = OccRank(tier, alt=True)
        rank_tier = ocrk.rank()
        self.assertEqual(4, len(rank_tier))
        # sppasPoint(3)=a
        self.assertEqual(1, rank_tier[0].get_best_tag().get_typed_content())
        # sppasPoint(4), label1=a
        self.assertEqual(2, rank_tier[1].get_best_tag(0).get_typed_content())
        # sppasPoint(4), label2=b
        self.assertEqual(1, rank_tier[1].get_best_tag(1).get_typed_content())
        # sppasPoint(5), label=tag1=a
        self.assertEqual(3, rank_tier[2].get_labels()[0][0][0].get_typed_content())
        # sppasPoint(5), label=tag2=c
        self.assertEqual(1, rank_tier[2].get_labels()[0][1][0].get_typed_content())
        # sppasPoint(6), label=tag1=c
        self.assertEqual(2, rank_tier[3].get_labels()[0][0][0].get_typed_content())
        # sppasPoint(5), label=tag2=a
        self.assertEqual(4, rank_tier[3].get_labels()[0][1][0].get_typed_content())

        ocrk.set_use_alt(False)
        rank_tier = ocrk.rank()
        self.assertEqual(4, len(rank_tier))
        # sppasPoint(3)=a
        self.assertEqual(1, rank_tier[0].get_best_tag().get_typed_content())
        # sppasPoint(4), label1=a
        self.assertEqual(2, rank_tier[1].get_best_tag(0).get_typed_content())
        # sppasPoint(4), label2=b
        self.assertEqual(1, rank_tier[1].get_best_tag(1).get_typed_content())
        # sppasPoint(5), label=c
        self.assertEqual(1, rank_tier[2].get_best_tag().get_typed_content())
        # sppasPoint(6), label=c
        self.assertEqual(2, rank_tier[3].get_best_tag().get_typed_content())

    def test_label_without_tag(self):
        """... Test with a label without tag, followed by one with a tag."""
        tier = sppasTier("")
        tier.create_annotation(sppasLocation(sppasPoint(1)), [sppasLabel(None), sppasLabel(sppasTag("a"))])
        for alt in (True, False):
            ocrk = OccRank(tier, alt=alt)
            for result in (ocrk.occ(), ocrk.rank()):
                self.assertEqual(2, len(result[0].get_labels()))
                self.assertFalse(result[0].get_labels()[0].is_tagged())
                self.assertEqual(1, result[0].get_best_tag(1).get_typed_content())

    def test_empty_tag(self):
        """... Test with an empty text, which is not an item."""
        tier = sppasTier("")
        for i, text in enumerate(("a", "", "", "a")):
            tier.create_annotation(sppasLocation(sppasPoint(i)), sppasLabel(sppasTag(text)))
        tier.create_annotation(sppasLocation(sppasPoint(4)), [sppasLabel(sppasTag("")), sppasLabel(sppasTag("a"))])
        for alt in (True, False):
            with self.subTest(alt=alt):
                ocrk = OccRank(tier, alt=alt)
                for result, expected in ((ocrk.occ(), [3, 3, 3]), (ocrk.rank(), [1, 2, 3])):
                    self.assertEqual([0, 3, 4], [ann.get_lowest_localization().get_midpoint() for ann in result])
                    values = [ann.get_labels()[-1].get_best().get_typed_content() for ann in result]
                    self.assertEqual(expected, values)
                    self.assertFalse(result[2].get_labels()[0].is_tagged())

    def test_symbols(self):
        """... Test with the symbols of an orthographic transcription, which are not items."""
        tier = sppasTier("")
        for i, text in enumerate(("noise", "#", "+", "noise", "*", "#")):
            tier.create_annotation(sppasLocation(sppasPoint(i)), sppasLabel(sppasTag(text)))
        for alt in (True, False):
            with self.subTest(alt=alt):
                ocrk = OccRank(tier, alt=alt)
                for result, expected in ((ocrk.occ(), [2, 2]), (ocrk.rank(), [1, 2])):
                    self.assertEqual([0, 3], [ann.get_lowest_localization().get_midpoint() for ann in result])
                    self.assertEqual(expected, [ann.get_best_tag().get_typed_content() for ann in result])

# ---------------------------------------------------------------------------


class TestLexMetricPackage(unittest.TestCase):

    def test_import_all(self):
        """... Test the names which are exported by the package."""
        names = dict()
        exec("from sppas.src.annotations.LexMetric import *", names)
        self.assertIs(sppasLexMetric, names["sppasLexMetric"])

# ---------------------------------------------------------------------------


class TestLexMetricRun(FolderTestCase):
    """Test the annotation of a file."""

    TOKENS = ("the", "cat", "#", "the", "*", "dog")

    def create_annotation(self, **options):
        """Return the annotation with the given options, and the default ones."""
        parameters = sppasParam(["lexmetric.json"])
        index = parameters.activate_annotation("lexmetric")
        for key in options:
            parameters.set_option_value(index, key, options[key])
        ann = sppasLexMetric()
        ann.fix_options(parameters.get_options(index))
        return ann

    # -----------------------------------------------------------------------

    def write_tier(self, all_labels, vocab=False):
        """Write a file with the tier to be annotated.

        :param all_labels: (list) Text, sppasLabel, list of sppasLabel or None, for each interval
        :param vocab: (bool) The texts are the ones of a controlled vocabulary

        """
        trs = sppasTranscription("tokens")
        tier = trs.create_tier("TokensAlign")
        if vocab is True:
            tags = sppasCtrlVocab("tokens")
            for text in set(all_labels):
                tags.add(sppasTag(text))
            trs.add_ctrl_vocab(tags)
            tier.set_ctrl_vocab(tags)
        for i, labels in enumerate(all_labels):
            if isinstance(labels, str) is True:
                labels = sppasLabel(sppasTag(labels))
            location = sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i + 1)))
            if labels is None:
                tier.create_annotation(location)
            else:
                tier.create_annotation(location, labels)
        sppasTrsRW(self.path_of("speaker-palign.xra")).write(trs)
        return [self.path_of("speaker-palign.xra")]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_segments(trs, name="LM-OccAnnInSegments"):
        """Return the begin, the end and the value of each segment."""
        return [(ann.get_lowest_localization().get_midpoint(), ann.get_highest_localization().get_midpoint(),
                 ann.get_best_tag().get_typed_content()) for ann in trs.find(name)]

    # -----------------------------------------------------------------------

    def test_alt(self):
        """The alternative tags are ignored if the option is disabled."""
        inputs = self.write_tier([sppasLabel([sppasTag("the"), sppasTag("cat")], [0.8, 0.2]), "cat", "cat"])
        for alt, nb_tags, expected in ((True, 2, 3), (False, 1, 2)):
            with self.subTest(alt=alt):
                tier = self.create_annotation(alt=alt).run(inputs).find("LM-Occ-TokensAlign")
                self.assertEqual(nb_tags, len(tier[0].get_labels()[0]))
                self.assertEqual(expected, tier[1].get_best_tag().get_typed_content())

    # -----------------------------------------------------------------------

    def test_without_separator(self):
        """Each annotation with a label is a segment."""
        for vocab in (False, True):
            with self.subTest(vocab=vocab):
                trs = self.create_annotation(separators="").run(self.write_tier(self.TOKENS, vocab))
                expected = [(i, i + 1, 1) for i in range(len(self.TOKENS))]
                self.assertEqual(expected, self.get_segments(trs))
                self.assertEqual(expected, self.get_segments(trs, "LM-OccLabInSegments"))
        labels = [sppasLabel(sppasTag("the")), sppasLabel(sppasTag("")), sppasLabel(sppasTag("cat"))]
        trs = self.create_annotation(separators="").run(self.write_tier([labels, None, "", "dog"]))
        self.assertEqual([(0, 1, 1), (3, 4, 1)], self.get_segments(trs))
        self.assertEqual([(0, 1, 2), (3, 4, 1)], self.get_segments(trs, "LM-OccLabInSegments"))

    # -----------------------------------------------------------------------

    def test_nothing_to_annotate(self):
        """No file is created with an empty tier, nor without any label."""
        output = self.path_of("speaker-lexm")
        for all_labels, error in (([], EmptyInputError), ([None, None], EmptyOutputError), ([""], EmptyOutputError)):
            with self.subTest(all_labels=all_labels):
                with self.assertRaises(error):
                    self.create_annotation().run(self.write_tier(all_labels), output)
                self.assertEqual(["speaker-palign.xra"], os.listdir(self.folder))

    # -----------------------------------------------------------------------

    def test_separators(self):
        """The separators are the ones of the option."""
        ann = self.create_annotation(separators=" #  X ")
        self.assertEqual("# X", ann.get_option("separators"))
        self.assertEqual([(0, 2, 2), (3, 6, 3)], self.get_segments(ann.run(self.write_tier(self.TOKENS))))

    # -----------------------------------------------------------------------

    def test_separators_of_numbers(self):
        """A separator is compared to the text of a label, whatever its type."""
        for tag_type, values, separator in (("int", (1, 1, 2, 1), "2"), ("float", (1.5, 1.5, 2.5, 1.5), "2.5"),
                                            ("bool", (True, True, False, True), "False")):
            with self.subTest(tag_type=tag_type):
                inputs = self.write_tier([sppasLabel(sppasTag(value, tag_type)) for value in values])
                trs = self.create_annotation(separators=separator).run(inputs)
                self.assertEqual([(0, 2, 2), (3, 4, 1)], self.get_segments(trs))

    # -----------------------------------------------------------------------

    def test_tier_of_points(self):
        """There's no segment in a tier with points."""
        trs = sppasTranscription("tokens")
        tier = trs.create_tier("TokensAlign")
        for i, text in enumerate(self.TOKENS):
            tier.create_annotation(sppasLocation(sppasPoint(i)), sppasLabel(sppasTag(text)))
        filename = self.path_of("speaker-palign.xra")
        sppasTrsRW(filename).write(trs)
        for separators in ("#", ""):
            with self.subTest(separators=separators):
                result = self.create_annotation(separators=separators).run([filename])
                self.assertEqual(["LM-Occ-TokensAlign", "LM-Rank-TokensAlign"], [t.get_name() for t in result])
                self.assertEqual(4, len(result[0]))

    # -----------------------------------------------------------------------

    def test_script(self):
        """The result is either saved in a file or printed."""
        inputs = self.write_tier([sppasLabel([sppasTag("the"), sppasTag("cat")], [0.8, 0.2]), "#", "cat"])
        arguments = ["lexmetric.py", "-i", inputs[0], "--alt", "False"]
        with patch.object(sys, "argv", arguments + ["-o", self.path_of("speaker-lexm")]):
            lexmetric()
        trs = sppasTrsRW(self.path_of("speaker-lexm.xra")).read()
        self.assertEqual([(0, 1, 1), (2, 3, 1)], self.get_segments(trs, "LM-Occ-TokensAlign"))

        printed = io.StringIO()
        with patch.object(sys, "argv", arguments), contextlib.redirect_stdout(printed):
            lexmetric()
        self.assertEqual(["LM-Occ-TokensAlign", "0 1 1", "2 3 1"], printed.getvalue().splitlines()[:3])

    # -----------------------------------------------------------------------

    def test_default_separators(self):
        """The default separators are the ones of the configuration file."""
        with open(os.path.join(paths.etc, "lexmetric.json"), encoding="utf-8") as fd:
            values = [opt["value"] for opt in json.load(fd)["options"] if opt["id"] == "separators"]
        ann = sppasLexMetric()
        self.assertEqual(values[0], ann.get_option("separators"))
        self.assertEqual([(0, 2, 2), (3, 4, 1), (5, 6, 1)],
                         self.get_segments(ann.run(self.write_tier(self.TOKENS))))
