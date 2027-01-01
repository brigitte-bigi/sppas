# -*- coding: UTF-8 -*-
"""
:filename: tests.annotations.test_reocc.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of Re-Occurrences automatic annotation.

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

from sppas.bin.reoccurrences import reoccurrences
from sppas.core.coreutils import IndexRangeException
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasTranscription
from sppas.src.anndata import sppasTrsRW
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasAnnotation
from sppas.src.anndata import sppasTier

from sppas.src.annotations.annotationsexc import EmptyInputError
from sppas.src.annotations.annotationsexc import EmptyOutputError
from sppas.src.annotations.ReOccurrences.reoccurrences import ReOccurences
from sppas.src.annotations.ReOccurrences.reoccset import sppasAnnReOccSet
from sppas.src.annotations.ReOccurrences.sppasreocc import sppasReOcc

# ---------------------------------------------------------------------------


class TestReOccurences(unittest.TestCase):
    """Test of the re-occurrences search.

    """

    def setUp(self):
        pass

    # -----------------------------------------------------------------------

    def test_compare_labels(self):
        """Compare two labels.

        Return the number of tags they have in common.

        """
        # Only one tag in the label

        self.assertEqual(1, ReOccurences.compare_labels(
            sppasLabel(sppasTag("a")),
            sppasLabel(sppasTag("a")))
        )

        self.assertEqual(1, ReOccurences.compare_labels(
            sppasLabel(sppasTag(2, "int")),
            sppasLabel(sppasTag(2, "int")))
        )

        self.assertEqual(0, ReOccurences.compare_labels(
            sppasLabel(sppasTag("2", "str")),
            sppasLabel(sppasTag(2, "int")))
        )

        # Several tags in one of the labels

        self.assertEqual(1, ReOccurences.compare_labels(
            sppasLabel([sppasTag("a"), sppasTag("b")]),
            sppasLabel(sppasTag("a")))
        )

        self.assertEqual(1, ReOccurences.compare_labels(
            sppasLabel(sppasTag("a")),
            sppasLabel([sppasTag("a"), sppasTag("b")]))
        )

        self.assertEqual(0, ReOccurences.compare_labels(
            sppasLabel([sppasTag("2"), sppasTag("3")]),
            sppasLabel(sppasTag(2, "int")))
        )

        # Several tags in both labels

        self.assertEqual(0, ReOccurences.compare_labels(
            sppasLabel([sppasTag("a"), sppasTag("b")]),
            sppasLabel([sppasTag("x"), sppasTag("y")]))
                         )

        self.assertEqual(1, ReOccurences.compare_labels(
            sppasLabel([sppasTag("a"), sppasTag("b")]),
            sppasLabel([sppasTag("a"), sppasTag("y")]))
        )

        self.assertEqual(1, ReOccurences.compare_labels(
            sppasLabel([sppasTag("a"), sppasTag("b")]),
            sppasLabel([sppasTag("x"), sppasTag("a")]))
        )

        self.assertEqual(1, ReOccurences.compare_labels(
            sppasLabel([sppasTag("2", "int"), sppasTag("3", "int")]),
            sppasLabel([sppasTag("2", "int"), sppasTag("2", "int")]))
        )

    # -----------------------------------------------------------------------

    def test_eval(self):
        """Return the list of re-occurrences.

        An annotation in anns2 is matching ann1 if all labels of ann1 are
        in ann2. It is not one-to-one: some labels of ann2 could not match
        those of ann1.

        """

        # Annotations have only one label. Labels have only one tag.

        one = sppasLabel(sppasTag("1"))
        two = sppasLabel(sppasTag("2"))
        three = sppasLabel(sppasTag("3"))

        a1 = sppasAnnotation(sppasLocation(sppasPoint(1)), one)
        a1bis = sppasAnnotation(sppasLocation(sppasPoint(1)), one)
        a2 = sppasAnnotation(sppasLocation(sppasPoint(2)), two)
        a3 = sppasAnnotation(sppasLocation(sppasPoint(3)), three)

        reocc = ReOccurences.eval(a1, [a1, a2, a3])
        self.assertEqual(1, len(reocc))
        self.assertEqual(a1, reocc[0])
        reocc = ReOccurences.eval(a1, [a2, a1, a3])
        self.assertEqual(1, len(reocc))
        self.assertEqual(a1, reocc[0])
        reocc = ReOccurences.eval(a1, [a3, a2, a1])
        self.assertEqual(1, len(reocc))
        self.assertEqual(a1, reocc[0])
        reocc = ReOccurences.eval(a1, [a2, a2, a3])
        self.assertEqual(0, len(reocc))
        reocc = ReOccurences.eval(a1, [a1, a2, a3, a1bis, a2])
        self.assertEqual(2, len(reocc))
        self.assertEqual(a1, reocc[0])
        self.assertEqual(a1, reocc[1])

        # Annotations have several labels. Labels have only one tag.

        l1 = [
            sppasLabel(sppasTag("le")),
            sppasLabel(sppasTag("petit")),
            sppasLabel(sppasTag("chat"))
        ]

        l2 = [
            sppasLabel(sppasTag("le")),
            sppasLabel(sppasTag("petit")),
            sppasLabel(sppasTag("chien")),
            sppasLabel(sppasTag("et")),
            sppasLabel(sppasTag("le")),
            sppasLabel(sppasTag("chat")),
        ]

        a1 = sppasAnnotation(sppasLocation(sppasPoint(1)), l1)
        a2 = sppasAnnotation(sppasLocation(sppasPoint(2)), l2)
        reocc = ReOccurences.eval(a1, [a3, a1bis, a3])
        self.assertEqual(0, len(reocc))
        reocc = ReOccurences.eval(a1, [a3, a2])
        self.assertEqual(1, len(reocc))
        self.assertEqual(a2, reocc[0])

        l2 = [
            sppasLabel(sppasTag("le")),
            sppasLabel(sppasTag("petit")),
            sppasLabel(sppasTag("chien")),
        ]
        a2 = sppasAnnotation(sppasLocation(sppasPoint(2)), l2)
        reocc = ReOccurences.eval(a1, [a2, a1bis, a3])
        self.assertEqual(0, len(reocc))

        # Annotations have several labels. Labels have 1 or 2 tags.

        chat_multi = sppasLabel(sppasTag("chat"), score=0.6)
        chat_multi.append(sppasTag("sa"), score=0.4)

        l2 = [
            sppasLabel(sppasTag("le")),
            sppasLabel(sppasTag("petit")),
            sppasLabel(sppasTag("chien")),
            sppasLabel(sppasTag("et")),
            sppasLabel(sppasTag("le")),
            chat_multi
        ]
        a2 = sppasAnnotation(sppasLocation(sppasPoint(2)), l2)
        reocc = ReOccurences.eval(a1, [a3, a2])
        self.assertEqual(1, len(reocc))
        self.assertEqual(a2, reocc[0])

# ---------------------------------------------------------------------------


class TestOccAnnSet(unittest.TestCase):
    """Test the re-occurrence annotation set.

    """

    def test_to_tier(self):
        """Create tiers from a set of annotations.

        """

        one = sppasLabel(sppasTag("1"))
        two = sppasLabel(sppasTag("2"))
        second = sppasLabel(sppasTag("2"))
        a1 = sppasAnnotation(sppasLocation(sppasPoint(1)), one)
        a1bis = sppasAnnotation(sppasLocation(sppasPoint(10)), one)
        a2 = sppasAnnotation(sppasLocation(sppasPoint(2)), two)
        a2bis = sppasAnnotation(sppasLocation(sppasPoint(20)), [two, second])
        a2ter = sppasAnnotation(sppasLocation(sppasPoint(22)), second)

        # The simplest as possible: a single annotation re-occurring only once
        annset = sppasAnnReOccSet()
        annset.append(a1, [a1bis])
        tiers = annset.to_tier()
        self.assertEqual(3, len(tiers))
        for t in tiers:
            self.assertEqual(1, len(t))
        self.assertEqual("S0", tiers[0][0].get_best_tag().get_content())
        self.assertEqual("1", tiers[1][0].get_best_tag().get_content())
        self.assertEqual("R0", tiers[2][0].get_best_tag().get_content())
        self.assertEqual(sppasPoint(1), tiers[0][0].get_lowest_localization())
        self.assertEqual(sppasPoint(1), tiers[1][0].get_lowest_localization())
        self.assertEqual(sppasPoint(10), tiers[2][0].get_lowest_localization())

        annset = sppasAnnReOccSet()
        annset.append(a2, [a2bis])
        tiers = annset.to_tier()
        self.assertEqual(3, len(tiers))
        for t in tiers:
            self.assertEqual(1, len(t))
        self.assertEqual("S0", tiers[0][0].get_best_tag().get_content())
        self.assertEqual("1", tiers[1][0].get_best_tag().get_content())
        self.assertEqual("R0", tiers[2][0].get_best_tag().get_content())
        self.assertEqual(sppasPoint(2), tiers[0][0].get_lowest_localization())
        self.assertEqual(sppasPoint(2), tiers[1][0].get_lowest_localization())
        self.assertEqual(sppasPoint(20), tiers[2][0].get_lowest_localization())

        # Two annotations re-occur only once
        annset = sppasAnnReOccSet()
        annset.append(a1, [a1bis])
        annset.append(a2, [a2bis])

        tiers = annset.to_tier()
        self.assertEqual(3, len(tiers))
        for t in tiers:
            self.assertEqual(2, len(t))

        self.assertEqual("S0", tiers[0][0].get_best_tag().get_content())
        self.assertEqual("1", tiers[1][0].get_best_tag().get_content())
        self.assertEqual("R0", tiers[2][0].get_best_tag().get_content())
        self.assertEqual("S1", tiers[0][1].get_best_tag().get_content())
        self.assertEqual("1", tiers[1][1].get_best_tag().get_content())
        self.assertEqual("R1", tiers[2][1].get_best_tag().get_content())

        self.assertEqual(sppasPoint(1), tiers[0][0].get_lowest_localization())
        self.assertEqual(sppasPoint(1), tiers[1][0].get_lowest_localization())
        self.assertEqual(sppasPoint(10), tiers[2][0].get_lowest_localization())
        self.assertEqual(sppasPoint(2), tiers[0][1].get_lowest_localization())
        self.assertEqual(sppasPoint(2), tiers[1][1].get_lowest_localization())
        self.assertEqual(sppasPoint(20), tiers[2][1].get_lowest_localization())

        # Two annotations re-occur severals
        annset = sppasAnnReOccSet()
        annset.append(a1, [a1bis])
        annset.append(a2, [a2bis, a2ter])

        tiers = annset.to_tier()
        self.assertEqual(3, len(tiers))

        self.assertEqual("S0", tiers[0][0].get_best_tag().get_content())
        self.assertEqual("1", tiers[1][0].get_best_tag().get_content())
        self.assertEqual("R0", tiers[2][0].get_best_tag().get_content())
        self.assertEqual("S1", tiers[0][1].get_best_tag().get_content())
        self.assertEqual("2", tiers[1][1].get_best_tag().get_content())
        self.assertEqual("R1", tiers[2][1].get_best_tag().get_content())
        self.assertEqual("R1", tiers[2][2].get_best_tag().get_content())

    # -----------------------------------------------------------------------

    def test_copy(self):
        """The copy is a set of re-occurrences with the same annotations."""
        a1 = sppasAnnotation(sppasLocation(sppasPoint(1)), sppasLabel(sppasTag("1")))
        a2 = sppasAnnotation(sppasLocation(sppasPoint(10)), sppasLabel(sppasTag("1")))
        annset = sppasAnnReOccSet()
        annset.append(a1, [a2])

        copied = annset.copy()
        self.assertIsInstance(copied, sppasAnnReOccSet)
        self.assertEqual(annset, copied)
        self.assertIs(a2, copied.get_value(a1)[0])
        copied.remove(a1)
        self.assertEqual(1, len(annset))

    # -----------------------------------------------------------------------

    def test_operators(self):
        """The re-occurrences of an annotation which is in both sets are merged."""
        a1 = sppasAnnotation(sppasLocation(sppasPoint(1)), sppasLabel(sppasTag("1")))
        a2 = sppasAnnotation(sppasLocation(sppasPoint(2)), sppasLabel(sppasTag("2")))
        r1 = sppasAnnotation(sppasLocation(sppasPoint(10)), sppasLabel(sppasTag("1")))
        r2 = sppasAnnotation(sppasLocation(sppasPoint(20)), sppasLabel(sppasTag("1")))
        set1 = sppasAnnReOccSet()
        set1.append(a1, [r1])
        set1.append(a2, [r2])
        set2 = sppasAnnReOccSet()
        set2.append(a1, [r2])

        res = set1 & set2
        self.assertIsInstance(res, sppasAnnReOccSet)
        self.assertEqual([a1], list(res))
        self.assertEqual({r1, r2}, set(res.get_value(a1)))
        tiers = res.to_tier()
        self.assertEqual("2", tiers[1][0].get_best_tag().get_content())
        self.assertEqual(2, len(tiers[2]))

        res = set1 | set2
        self.assertIsInstance(res, sppasAnnReOccSet)
        self.assertEqual([a1, a2], list(res))
        self.assertEqual({r1, r2}, set(res.get_value(a1)))
        self.assertEqual([r2], res.get_value(a2))

    # -----------------------------------------------------------------------

    def test_same_reoccurrence(self):
        """An annotation which is the re-occurrence of two others has two labels."""
        a1 = sppasAnnotation(sppasLocation(sppasPoint(1)), sppasLabel(sppasTag("1")))
        a2 = sppasAnnotation(sppasLocation(sppasPoint(2)), sppasLabel(sppasTag("1")))
        r1 = sppasAnnotation(sppasLocation(sppasPoint(10)), sppasLabel(sppasTag("1")))
        annset = sppasAnnReOccSet()
        annset.append(a1, [r1])
        annset.append(a2, [r1])
        tiers = annset.to_tier()
        self.assertEqual(2, len(tiers[0]))
        self.assertEqual(1, len(tiers[2]))
        self.assertEqual(["R0", "R1"], [label.get_best().get_content() for label in tiers[2][0].get_labels()])

    # -----------------------------------------------------------------------

    def test_metadata(self):
        """The metadata of the annotation are copied, except the identifier."""
        a1 = sppasAnnotation(sppasLocation(sppasPoint(1)), sppasLabel(sppasTag("1")))
        a1.set_meta("speaker", "AB")
        annset = sppasAnnReOccSet()
        annset.append(a1, list())
        tiers = annset.to_tier()
        self.assertEqual(0, len(tiers[2]))
        for tier in tiers[:2]:
            self.assertEqual("AB", tier[0].get_meta("speaker"))
            self.assertNotEqual(a1.get_meta("id"), tier[0].get_meta("id"))

# ---------------------------------------------------------------------------


class TestSPPASOcc(unittest.TestCase):
    """Test the SPPAS integration of re-occurrence annotation.

    """

    def test_init(self):
        r = sppasReOcc()
        self.assertEqual(20, r.max_span)

    def test_eval_order(self):
        """The re-occurrences are in the order of the given annotations."""
        anns = [sppasAnnotation(sppasLocation(sppasPoint(i)), sppasLabel(sppasTag("1"))) for i in range(50)]
        self.assertEqual(anns, ReOccurences.eval(anns[0], anns))
        self.assertEqual(anns[::-1], ReOccurences.eval(anns[0], anns[::-1]))
        self.assertEqual(anns, ReOccurences.eval(anns[0], anns + anns))

    # -----------------------------------------------------------------------

    def test_detection(self):
        one = sppasLabel(sppasTag("1"))
        two = sppasLabel(sppasTag("2"))
        second = sppasLabel(sppasTag("2"))
        a1 = sppasAnnotation(sppasLocation(sppasPoint(1)), one)
        a1bis = sppasAnnotation(sppasLocation(sppasPoint(10)), one)
        a2 = sppasAnnotation(sppasLocation(sppasPoint(2)), two)
        a2bis = sppasAnnotation(sppasLocation(sppasPoint(20)), [two, second])
        a2ter = sppasAnnotation(sppasLocation(sppasPoint(22)), second)

        t1 = sppasTier("tier1")
        t2 = sppasTier("tier2")
        t1.append(a1)
        t1.append(a2)
        t2.append(a1bis)
        t2.append(a2bis)
        t2.append(a2ter)

        r = sppasReOcc()
        tiers = r.detection(t1, t2)
        self.assertEqual(3, len(tiers))

        self.assertEqual("S0", tiers[0][0].get_best_tag().get_content())
        self.assertEqual("1", tiers[1][0].get_best_tag().get_content())
        self.assertEqual("R0", tiers[2][0].get_best_tag().get_content())
        self.assertEqual("S1", tiers[0][1].get_best_tag().get_content())
        self.assertEqual("2", tiers[1][1].get_best_tag().get_content())
        self.assertEqual("R1", tiers[2][1].get_best_tag().get_content())
        self.assertEqual("R1", tiers[2][2].get_best_tag().get_content())

# ---------------------------------------------------------------------------


class TestRunReOcc(unittest.TestCase):
    """The re-occurrences of the annotations of two files."""

    def setUp(self):
        self.folder = tempfile.mkdtemp(prefix="test_reocc_")
        self.output = os.path.join(self.folder, "result.xra")

    def tearDown(self):
        shutil.rmtree(self.folder, ignore_errors=True)

    # -----------------------------------------------------------------------

    def write(self, name, annotations):
        """Write a file with a tier of intervals or of points, and return its name.

        :param name: (str) Name of the file
        :param annotations: (list) Times of each annotation, followed by its text
        :return: (str)

        """
        trs = sppasTranscription("trs")
        tier = trs.create_tier("Gesture")
        for annotation in annotations:
            points = [sppasPoint(time) for time in annotation[:-1]]
            localization = points[0]
            if len(points) == 2:
                localization = sppasInterval(points[0], points[1])
            tier.create_annotation(sppasLocation(localization), sppasLabel(sppasTag(annotation[-1])))
        filename = os.path.join(self.folder, name)
        sppasTrsRW(filename).write(trs)
        return filename

    # -----------------------------------------------------------------------

    def run_reocc(self, annotations1, annotations2, output=None):
        """Return the result of the annotation of two files."""
        reocc = sppasReOcc()
        reocc.set_tiername("Gesture")
        return reocc.run([[self.write("file1.xra", annotations1)], [self.write("file2.xra", annotations2)]], output)

    # -----------------------------------------------------------------------

    def test_radius(self):
        """A re-occurrence can start until 40 ms before the end of the source."""
        for begin, expected in ((1.2, 1), (1., 1), (0.97, 1), (0.95, 0), (0.5, 0)):
            trs = self.run_reocc([(0., 1., "nod")], [(begin, 2., "nod")])
            with self.subTest(begin=begin):
                self.assertEqual(expected, len(trs.find("Src")))
                self.assertEqual(expected, len(trs.find("ReOcc")))

    # -----------------------------------------------------------------------

    def test_radius_with_short_annotations(self):
        """The duration of an annotation can be less than the radius."""
        trs = self.run_reocc([(0., 0.03, "nod"), (0.03, 0.06, "smile")], [(1., 1.03, "nod"), (1.03, 1.06, "smile")])
        self.assertEqual(2, len(trs.find("Src")))
        self.assertEqual(2, len(trs.find("ReOcc")))

    # -----------------------------------------------------------------------

    def test_times_are_int(self):
        """There is no radius if the times are not in seconds."""
        trs = self.run_reocc([(0, 10, "nod")], [(9, 20, "nod"), (20, 30, "nod")])
        self.assertEqual(1, len(trs.find("ReOcc")))
        self.assertEqual(20, trs.find("ReOcc")[0].get_lowest_localization().get_midpoint())

    # -----------------------------------------------------------------------

    def test_long_tiers(self):
        """Only the next annotations of the interlocutor are examined."""
        nb = 500
        gestures = ("nod", "smile", "point", "wave", "shrug")
        tier1 = sppasTier("speaker")
        tier2 = sppasTier("interlocutor")
        for i in range(nb):
            for tier in (tier1, tier2):
                tier.create_annotation(
                    sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1)))),
                    sppasLabel(sppasTag(gestures[i % 5])))

        reocc = sppasReOcc()
        reocc.set_span(5)
        original = sppasAnnotation.get_lowest_localization
        with patch.object(sppasAnnotation, "get_lowest_localization", autospec=True, side_effect=original) as examined:
            tiers = reocc.detection(tier1, tier2)
        self.assertLess(examined.call_count, 50 * nb)

        # Each gesture re-occurs 5 annotations later, except the last ones
        self.assertEqual(nb - 5, len(tiers[0]))
        self.assertEqual(nb - 5, len(tiers[2]))
        for source, echo in zip(tiers[0], tiers[2]):
            self.assertEqual(source.get_lowest_localization().get_midpoint() + 5.,
                             echo.get_lowest_localization().get_midpoint())

    # -----------------------------------------------------------------------

    def test_overlapping_annotations(self):
        """A re-occurrence can end after the last annotation of the interlocutor."""
        source = sppasTier("source")
        source.create_annotation(sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
                                 sppasLabel(sppasTag("nod")))
        echo = sppasTier("echo")
        for begin, end, text in ((2.5, 5., "nod"), (3., 4., "smile")):
            echo.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                                   sppasLabel(sppasTag(text)))

        tiers = sppasReOcc().detection(source, echo)
        self.assertEqual(1, len(tiers[0]))
        self.assertEqual(1, len(tiers[2]))
        self.assertEqual(2.5, tiers[2][0].get_lowest_localization().get_midpoint())
        self.assertEqual(5., tiers[2][0].get_highest_localization().get_midpoint())

    # -----------------------------------------------------------------------

    def test_labels_of_overlapping_annotations(self):
        """Each re-occurrence has the label of its own sources."""
        speaker = sppasTier("speaker")
        for begin, end, text in ((0., 1., "smile"), (1., 2., "nod"), (2., 2.5, "smile")):
            speaker.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                                      sppasLabel(sppasTag(text)))
        interlocutor = sppasTier("interlocutor")
        for begin, end, text in ((2.5, 5., "nod"), (3., 4., "smile")):
            interlocutor.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                                           sppasLabel(sppasTag(text)))

        reoccs = list()
        for ann in sppasReOcc().detection(speaker, interlocutor)[2]:
            reoccs.append((ann.get_lowest_localization().get_midpoint(),
                           ann.get_highest_localization().get_midpoint(),
                           [label.get_best().get_content() for label in ann.get_labels()]))
        self.assertEqual([(2.5, 5., ["R1"]), (3., 4., ["R0", "R2"])], reoccs)

    # -----------------------------------------------------------------------

    def test_labels_of_short_annotations(self):
        """An annotation whose duration is twice the radius is added only once."""
        speaker = sppasTier("speaker")
        for begin, end in ((0., 0.1), (0.1, 0.2)):
            speaker.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                                      sppasLabel(sppasTag("nod")))
        interlocutor = sppasTier("interlocutor")
        interlocutor.create_annotation(
            sppasLocation(sppasInterval(sppasPoint(0.23, 0.005), sppasPoint(0.24, 0.005))),
            sppasLabel(sppasTag("nod")))

        tiers = sppasReOcc().detection(speaker, interlocutor)
        self.assertEqual(1, len(tiers[2]))
        self.assertEqual(["R0", "R1"], [label.get_best().get_content() for label in tiers[2][0].get_labels()])

    # -----------------------------------------------------------------------

    def test_empty_tier(self):
        """The error is the one of an empty tier."""
        with self.assertRaises(EmptyInputError):
            self.run_reocc([(0., 1., "nod")], [])

    # -----------------------------------------------------------------------

    def test_empty_tags(self):
        """An empty tag is not the re-occurrence of another one."""
        trs = self.run_reocc([(0., 1., ""), (1., 2., "nod")], [(2., 3., ""), (3., 4., "nod")])
        self.assertEqual(1, len(trs.find("Src")))
        self.assertEqual(1., trs.find("Src")[0].get_lowest_localization().get_midpoint())
        self.assertEqual(3., trs.find("ReOcc")[0].get_lowest_localization().get_midpoint())

        # An empty label is ignored in the comparison of the annotations
        nod = sppasLabel(sppasTag("nod"))
        empty = sppasLabel(sppasTag(""))
        a1 = sppasAnnotation(sppasLocation(sppasPoint(1)), [nod, empty])
        a2 = sppasAnnotation(sppasLocation(sppasPoint(2)), nod)
        a3 = sppasAnnotation(sppasLocation(sppasPoint(3)), empty)
        self.assertEqual([a2], ReOccurences.eval(a1, [a2, a3]))

    # -----------------------------------------------------------------------

    def test_symbols(self):
        """A symbol is neither a source nor a re-occurrence, and it is not counted in the span."""
        reocc = sppasReOcc()
        reocc.set_tiername("Gesture")
        reocc.set_span(2)
        file1 = self.write("file1.xra", [(0., 1., "@"), (1., 2., "nod")])
        file2 = self.write("file2.xra", [(2., 3., "#"), (3., 4., "@"), (4., 5., "smile"), (5., 6., "nod")])
        trs = reocc.run([[file1], [file2]])
        self.assertEqual([1.], [ann.get_lowest_localization().get_midpoint() for ann in trs.find("Src")])
        self.assertEqual([5.], [ann.get_lowest_localization().get_midpoint() for ann in trs.find("ReOcc")])

        # The other annotations are counted in the span
        reocc.set_span(1)
        self.assertEqual(0, len(reocc.run([[file1], [file2]]).find("Src")))

        # All the symbols are ignored
        for symbol in ("#", "+", "*", "@", "dummy"):
            trs = self.run_reocc([(0., 1., symbol)], [(2., 3., symbol)])
            self.assertEqual(0, len(trs.find("Src")))

    # -----------------------------------------------------------------------

    def test_intervals_without_label(self):
        """An interval without label is not counted in the span."""
        source = sppasTier("source")
        source.create_annotation(sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.))),
                                 sppasLabel(sppasTag("nod")))
        echo = sppasTier("echo")
        for i in range(1, 4):
            echo.create_annotation(sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i + 1)))))
        echo.create_annotation(sppasLocation(sppasInterval(sppasPoint(4.), sppasPoint(5.))),
                               sppasLabel(sppasTag("nod")))

        reocc = sppasReOcc()
        reocc.set_span(1)
        tiers = reocc.detection(source, echo)
        self.assertEqual(1, len(tiers[2]))
        self.assertEqual(4., tiers[2][0].get_lowest_localization().get_midpoint())

    # -----------------------------------------------------------------------

    def test_without_reoccurrence(self):
        """No file is created if there is no re-occurrence."""
        with self.assertRaises(EmptyOutputError):
            self.run_reocc([(0., 1., "nod")], [(2., 3., "smile")], self.output)
        self.assertFalse(os.path.exists(self.output))

        self.assertEqual([self.output], self.run_reocc([(0., 1., "nod")], [(2., 3., "nod")], self.output))
        self.assertTrue(os.path.exists(self.output))

    # -----------------------------------------------------------------------

    def test_span(self):
        """The error message indicates the range of the span."""
        for span in (0, 21):
            with self.assertRaises(IndexRangeException) as context:
                sppasReOcc().set_span(span)
            self.assertIn("[1,20]", str(context.exception))

    # -----------------------------------------------------------------------

    def run_program(self, annotations1, annotations2):
        """Return the lines the program prints, to annotate two files."""
        arguments = ["reoccurrences.py", "-i", self.write("file1.xra", annotations1),
                     "-s", self.write("file2.xra", annotations2), "--tiername", "Gesture"]
        printed = io.StringIO()
        with patch.object(sys, "argv", arguments):
            with contextlib.redirect_stdout(printed):
                reoccurrences()
        return printed.getvalue().splitlines()

    # -----------------------------------------------------------------------

    def test_program(self):
        """The program prints the result of intervals and of points."""
        self.assertEqual(["0.0 1.0 S0", "0.0 1.0 1", "2.0 3.0 R0"],
                         self.run_program([(0., 1., "nod")], [(2., 3., "nod")]))
        self.assertEqual(["1.0 S0", "1.0 1", "2.0 R0"],
                         self.run_program([(1., "nod")], [(2., "nod")]))
