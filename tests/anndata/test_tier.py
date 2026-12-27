# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.anndata.tests.test_tier.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test sppasTier() class.

.. _This file is part of SPPAS: <https://sppas.org/>
..
    ---------------------------------------------------------------------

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

    ---------------------------------------------------------------------

"""

import unittest
import random

from sppas.src.anndata.anndataexc import AnnDataTypeError
from sppas.src.anndata.anndataexc import AnnDataIndexError
from sppas.src.anndata.anndataexc import IntervalBoundsError
from sppas.src.anndata.anndataexc import CtrlVocabContainsError
from sppas.src.anndata.anndataexc import TierAddError
from sppas.src.anndata.ann.annlocation import sppasLocation
from sppas.src.anndata.ann.annlocation import sppasDisjoint
from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annotation import sppasAnnotation
from sppas.src.anndata.tier import sppasTier
from sppas.src.anndata.media import sppasMedia
from sppas.src.anndata.ctrlvocab import sppasCtrlVocab
from sppas.src.anndata.transcription import sppasTranscription

# ---------------------------------------------------------------------------


class TestTier(unittest.TestCase):
    """Test a sppasTier.

    A Tier is made of:

        - a name (used to identify the tier),
        - a set of metadata,
        - an array of annotations,
        - a controlled vocabulary (optional),
        - a media (optional),
        - a parent (optional).

    """
    def setUp(self):
        pass

    # -----------------------------------------------------------------------

    def test_metadata(self):
        """sppasTier() is a child of sppasMetadata."""

        tierP = sppasTier()
        tierI = sppasTier()

        # A GUID is assigned to each sppasMetadata() object.
        self.assertEqual(len(tierP.get_meta_keys()), 1)
        self.assertEqual(len(tierI.get_meta_keys()), 1)
        self.assertTrue(tierP.is_meta_key('id'))
        self.assertTrue(tierI.is_meta_key('id'))

        tierP.set_meta("key", "value")
        tierI.set_meta('key', "value")
        self.assertEqual(tierI.get_meta('key'), tierP.get_meta('key'))
        self.assertFalse(tierI.is_meta_key('toto'))
        self.assertEqual(tierI.get_meta('toto'), '')

    # -----------------------------------------------------------------------

    def test_name(self):
        """The identifier name of the tier."""

        tierP = sppasTier()
        # The default name is the metadata GUID.
        self.assertEqual(len(tierP.get_name()), 36)

        tierP.set_name('test')
        self.assertEqual(tierP.get_name(), 'test')

        tierP.set_name('    \r\t\ntest    \r\t\n')
        self.assertEqual(tierP.get_name(), 'test')
        tierP = sppasTier('    \r\t\ntest    \r\t\n')
        self.assertEqual(tierP.get_name(), 'test')

    # -----------------------------------------------------------------------

    def test_empty_name(self):
        """The name of a tier is never an empty string."""
        self.assertEqual(sppasTier("").get_name(), "NONAME")

        tier = sppasTier("test")
        self.assertEqual(tier.set_name(""), "NONAME")
        self.assertEqual(tier.get_name(), "NONAME")

        tier.set_name("test")
        self.assertEqual(tier.set_name("  \r\t\n "), "NONAME")
        self.assertEqual(tier.get_name(), "NONAME")

    # -----------------------------------------------------------------------

    def test_media(self):
        """The media of a tier."""

        m = sppasMedia("toto.wav")
        tierP = sppasTier()
        tierP.set_media(m)
        tierI = sppasTier(media=m)
        self.assertEqual(tierI.get_media(), tierP.get_media())
        with self.assertRaises(AnnDataTypeError):
            tierI = sppasTier(media="media")

    # -----------------------------------------------------------------------

    def test_ctrl_vocab(self):
        """The controlled vocabulary of a tier."""

        voc = sppasCtrlVocab("Verbal Strategies")
        self.assertTrue(voc.add(sppasTag("definition")))
        self.assertTrue(voc.add(sppasTag("example")))
        self.assertTrue(voc.add(sppasTag("comparison")))
        self.assertTrue(voc.add(sppasTag("gap filling with sound")))
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))),
                             sppasLabel(sppasTag("definition")))
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(6), sppasPoint(7))),
                             sppasLabel(sppasTag("gap filling with sound")))
        a3 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(7), sppasPoint(9))),
                             sppasLabel(sppasTag("biz")))

        # assign a ctrl_vocab after appending annotations
        tiercv = sppasTier()
        tiercv.set_ctrl_vocab(voc)
        tiercv.append(a1)
        tiercv.append(a2)
        with self.assertRaises(ValueError):
            tiercv.append(a3)
        with self.assertRaises(CtrlVocabContainsError):
            # ctrl_vocab does not contains "error"
            tiercv[0].add_tag(sppasTag("error"))

        # assign a ctrl_vocab before appending annotations
        tiercv = sppasTier(ctrl_vocab=voc)
        tiercv.append(a1)
        tiercv.append(a2)
        with self.assertRaises(ValueError):
            tiercv.append(a3)
        with self.assertRaises(ValueError):
            tiercv.add(a3)
        with self.assertRaises(CtrlVocabContainsError):
            # ctrl_vocab does not contains "error"
            tiercv[0].add_tag(sppasTag("error"))

    # -----------------------------------------------------------------------

    def test_create_ctrl_vocab(self):
        """The controlled vocabulary of a tier."""

        tier_cv = sppasTier("toto")
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))),
                             sppasLabel(sppasTag("A")))
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(6), sppasPoint(7))),
                             sppasLabel(tag=[sppasTag("B"), sppasTag("C")]))
        tier_cv.append(a1)
        tier_cv.append(a2)
        tier_cv.create_ctrl_vocab()
        ctrl = tier_cv.get_ctrl_vocab()
        self.assertIsNotNone(ctrl)
        self.assertEqual(ctrl.get_name(), tier_cv.get_name())
        self.assertEqual(len(ctrl), 3)
        self.assertTrue(ctrl.contains(sppasTag("A")))
        self.assertTrue(ctrl.contains(sppasTag("B")))
        self.assertTrue(ctrl.contains(sppasTag("C")))
        self.assertFalse(ctrl.contains(sppasTag("error")))

        with self.assertRaises(CtrlVocabContainsError):
            tier_cv[0].add_tag(sppasTag("error"))
        with self.assertRaises(CtrlVocabContainsError):
            tier_cv[0].add_tag(sppasTag("error"))

    # -----------------------------------------------------------------------

    def test_ann_is_empty(self):
        tier = sppasTier()
        self.assertTrue(tier.is_empty())
        tier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3)))))
        self.assertFalse(tier.is_empty())

    # -----------------------------------------------------------------------

    def test_type(self):
        tier = sppasTier()
        self.assertFalse(tier.is_point())
        self.assertFalse(tier.is_interval())
        self.assertFalse(tier.is_disjoint())
        tierP = sppasTier()
        tierP.append(sppasAnnotation(sppasLocation(sppasPoint(1))))
        self.assertTrue(tierP.is_point())
        self.assertFalse(tierP.is_interval())
        self.assertFalse(tierP.is_disjoint())
        with self.assertRaises(AnnDataTypeError):
            tierP.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(2)))))
        tierI = sppasTier()
        tierI.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(2)))))
        self.assertFalse(tierI.is_point())
        self.assertTrue(tierI.is_interval())
        self.assertFalse(tierI.is_disjoint())
        tierD = sppasTier()
        tierD.append(sppasAnnotation(sppasLocation(sppasDisjoint([sppasInterval(sppasPoint(1), sppasPoint(2))]))))
        self.assertFalse(tierD.is_point())
        self.assertFalse(tierD.is_interval())
        self.assertTrue(tierD.is_disjoint())

    # -----------------------------------------------------------------------

    def test_append(self):
        # Without radius value
        tier = sppasTier()
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(3), sppasPoint(9))))
        a3 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(7), sppasPoint(11))))
        a4 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(9), sppasPoint(11))))
        tier.append(a1)
        self.assertEqual(len(tier), 1)
        tier.append(a2)
        self.assertEqual(len(tier), 2)
        with self.assertRaises(ValueError):
            tier.append(a3)
        self.assertEqual(len(tier), 2)
        tier.append(a4)
        # With radius value
        tier = sppasTier()
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1, 1), sppasPoint(3, 1))))
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(2, 1), sppasPoint(9, 1))))
        tier.append(a1)
        tier.append(a2)

    # -----------------------------------------------------------------------

    def test_intervals_index(self):
        tier = sppasTier()
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(3), sppasPoint(9))))
        a3 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(3), sppasPoint(11))))
        a4 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(11), sppasPoint(12))))
        a5 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(11), sppasPoint(15))))
        a6 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(11), sppasPoint(20))))
        a7 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(15), sppasPoint(20))))
        tier.append(a1)
        tier.append(a2)
        tier.add(a3)
        tier.add(a4)
        tier.add(a5)
        tier.add(a6)
        tier.add(a7)
        self.assertEqual(0, tier.lindex(sppasPoint(1)))
        self.assertEqual(1, tier.lindex(sppasPoint(3)))
        self.assertEqual(3, tier.lindex(sppasPoint(11)))
        self.assertEqual(-1, tier.lindex(sppasPoint(0)))
        self.assertEqual(-1, tier.lindex(sppasPoint(9)))
        self.assertEqual(-1, tier.lindex(sppasPoint(12)))
        self.assertEqual(0, tier.rindex(sppasPoint(3)))
        self.assertEqual(3, tier.rindex(sppasPoint(12)))
        self.assertEqual(4, tier.rindex(sppasPoint(15)))
        self.assertEqual(6, tier.rindex(sppasPoint(20)))
        tier.pop(4)
        self.assertEqual(0, tier.mindex(sppasPoint(2), bound=-1))
        self.assertEqual(0, tier.mindex(sppasPoint(2)))
        self.assertEqual(0, tier.mindex(sppasPoint(2), bound=1))
        self.assertEqual(0, tier.mindex(sppasPoint(1), bound=-1))
        self.assertEqual(-1, tier.mindex(sppasPoint(1), bound=0))
        self.assertEqual(-1, tier.mindex(sppasPoint(1), bound=1))
        self.assertEqual(1, tier.mindex(sppasPoint(3), bound=-1))
        self.assertEqual(-1, tier.mindex(sppasPoint(3), bound=0))
        self.assertEqual(0, tier.mindex(sppasPoint(3), bound=1))

    # -----------------------------------------------------------------------

    def test_remove(self):
        tier = sppasTier()
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(3), sppasPoint(9))))
        a3 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(7), sppasPoint(11))))
        a4 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(9), sppasPoint(11))))
        tier.append(a1)
        nb = tier.remove(sppasPoint(1), sppasPoint(3))
        self.assertEqual(nb, 1)
        self.assertEqual(len(tier), 0)
        tier.append(a1)
        tier.append(a2)
        nb = tier.remove(sppasPoint(1), sppasPoint(3))
        self.assertEqual(nb, 1)
        self.assertEqual(len(tier), 1)
        nb = tier.remove(sppasPoint(3), sppasPoint(9))
        self.assertEqual(nb, 1)
        self.assertEqual(len(tier), 0)
        tier.append(a1)
        tier.append(a2)
        nb = tier.remove(sppasPoint(1), sppasPoint(9))
        self.assertEqual(nb, 2)
        self.assertEqual(len(tier), 0)
        tier.append(a1)
        tier.append(a2)
        tier.add(a3)
        nb = tier.remove(sppasPoint(10), sppasPoint(10))
        self.assertEqual(nb, 0)
        self.assertEqual(len(tier), 3)

    # -----------------------------------------------------------------------

    def test_add_interval(self):
        tier = sppasTier()
        localizations = [sppasInterval(sppasPoint(1.), sppasPoint(2.)),
                         sppasInterval(sppasPoint(1.5), sppasPoint(2.)),
                         sppasInterval(sppasPoint(1.8), sppasPoint(2.)),
                         sppasInterval(sppasPoint(1.8), sppasPoint(2.5)),
                         sppasInterval(sppasPoint(2.), sppasPoint(2.3)),
                         sppasInterval(sppasPoint(2.), sppasPoint(2.5)),
                         sppasInterval(sppasPoint(2.), sppasPoint(3.)),
                         sppasInterval(sppasPoint(2.4), sppasPoint(4.)),
                         sppasInterval(sppasPoint(2.5), sppasPoint(3.))
                         ]
        annotations = [sppasAnnotation(sppasLocation(t)) for t in localizations]
        for i, a in enumerate(annotations):
            tier.add(a)
            self.assertEqual(len(tier), i+1)

        tier_random = sppasTier()
        random.shuffle(annotations)
        for i, a in enumerate(annotations):
            tier_random.add(a)
            self.assertEqual(len(tier_random), i+1)
        self.assertEqual(len(tier), len(tier_random))
        for a, ar in zip(tier, tier_random):
            self.assertTrue(a is ar)

        tier = sppasTier('add')
        tier.create_annotation(sppasLocation(sppasInterval(
                                                sppasPoint(11.15, 0.02),
                                                sppasPoint(11.47, 0.02))))
        tier.create_annotation(sppasLocation(sppasInterval(
                                                sppasPoint(11.47, 0.02),
                                                sppasPoint(11.94, 0.02))))
        with self.assertRaises(TierAddError):
            tier.create_annotation(sppasLocation(sppasInterval(
                                                    sppasPoint(11.47, 0.02),
                                                    sppasPoint(11.94, 0.02))))

    # -----------------------------------------------------------------------

    def test_add_point(self):
        tier = sppasTier()
        localizations = [sppasPoint(1.),
                         sppasPoint(1.5),
                         sppasPoint(1.8, radius=0.2),
                         sppasPoint(2.),
                         sppasPoint(2.4, radius=0.2),
                         sppasPoint(2.5),
                         ]
        annotations = [sppasAnnotation(sppasLocation(t)) for t in localizations]
        for i, a in enumerate(annotations):
            tier.add(a)
            self.assertEqual(len(tier), i+1)
        with self.assertRaises(TierAddError):
            tier.add(sppasAnnotation(sppasLocation(localizations[0])))

    # -----------------------------------------------------------------------

    def test_pop(self):
        tier = sppasTier()
        a1 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(3), sppasPoint(9))))
        tier.append(a1)
        tier.pop()
        self.assertEqual(len(tier), 0)
        tier.append(a1)
        tier.append(a2)
        tier.pop(0)
        a = tier.find(sppasPoint(0), sppasPoint(3))
        self.assertEqual(len(a), 0)
        a = tier.find(sppasPoint(2), sppasPoint(7))
        self.assertEqual(len(a), 1)

    # -----------------------------------------------------------------------

    def test_split(self):
        # PointTier not supported
        tier = sppasTier()
        a = sppasAnnotation(sppasLocation(sppasPoint(1)))
        tier.append(a)
        self.assertTrue(tier.is_point())
        with self.assertRaises(AnnDataTypeError):
            tier.split(0)
        del tier

        # Bad index
        tier = sppasTier("test")
        a = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(2))))
        tier.append(a)
        self.assertTrue(tier.is_interval())
        with self.assertRaises(AnnDataIndexError):
            tier.split(6)

        # Normal situation (everything is ok, it should work!)
        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(3), sppasPoint(9))))
        tier.append(a2)
        a = tier.split(1)
        self.assertEqual(3, a2.get_lowest_localization())
        self.assertEqual(6, a2.get_highest_localization())
        self.assertEqual(6, a.get_lowest_localization())
        self.assertEqual(9, a.get_highest_localization())

        # Normal situation, but not enough location duration to be split
        with self.assertRaises(IntervalBoundsError):
            tier.split(0)

        # Split with "from" value: split at this time value instead of middle
        a3 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(10), sppasPoint(15))))
        idx = tier.add(a3)
        with self.assertRaises(ValueError):
            a = tier.split(idx, 7)
        with self.assertRaises(ValueError):
            a = tier.split(idx, 10)
        a = tier.split(idx, 13)
        self.assertEqual(10, a3.get_lowest_localization())
        self.assertEqual(13, a3.get_highest_localization())
        self.assertEqual(13, a.get_lowest_localization())
        self.assertEqual(15, a.get_highest_localization())

        # Split with "from-to" values
        a4 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(20), sppasPoint(30))))
        idx = tier.add(a4)
        with self.assertRaises(ValueError):
            a = tier.split(idx, 25, 45)
        with self.assertRaises(ValueError):
            a = tier.split(idx, 25, 18)
        # ... "to" can't be before "from", nor before the middle
        with self.assertRaises(IntervalBoundsError):
            tier.split(idx, 26, 24)
        with self.assertRaises(IntervalBoundsError):
            tier.split(idx, to_time=22)
        self.assertEqual(30, a4.get_highest_localization())
        a = tier.split(idx, 24, 26)
        self.assertEqual(20, a4.get_lowest_localization())
        self.assertEqual(24, a4.get_highest_localization())
        self.assertEqual(26, a.get_lowest_localization())
        self.assertEqual(30, a.get_highest_localization())

    # -----------------------------------------------------------------------

    def test_merge(self):
        # PointTier not supported
        tier = sppasTier()
        a = sppasAnnotation(sppasLocation(sppasPoint(1)))
        tier.append(a)
        self.assertTrue(tier.is_point())
        with self.assertRaises(AnnDataTypeError):
            tier.split(0)
        del tier

        # Bad index
        tier = sppasTier("test")
        a = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(2))))
        tier.append(a)
        self.assertTrue(tier.is_interval())
        with self.assertRaises(AnnDataIndexError):
            tier.split(6)

        # no next ann
        self.assertFalse(tier.merge(0, direction=1))

        a2 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(3), sppasPoint(9))))
        tier.append(a2)

        # bad direction
        self.assertFalse(tier.merge(0, direction=0))
        self.assertFalse(tier.merge(0, direction=-1))

        # Normal situation (everything is ok, it should work!)
        merged = tier.merge(0, direction=1)
        self.assertTrue(merged)
        self.assertEqual(1, tier[0].get_lowest_localization())
        self.assertEqual(9, tier[0].get_highest_localization())

        # Test merge in the other direction
        a3 = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(7), sppasPoint(10))))
        tier.add(a3)
        merged = tier.merge(1, direction=-1)
        self.assertTrue(merged)
        self.assertEqual(1, tier[0].get_lowest_localization())
        self.assertEqual(10, tier[0].get_highest_localization())

    # -----------------------------------------------------------------------

    def test_find_interval(self):
        tier = sppasTier()
        for i in range(0, 5):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i+1))))

        annotations = tier.find(sppasPoint(0), sppasPoint(5), overlaps=False, radius_overlaps=False)
        self.assertEqual(len(tier), len(annotations))
        for x, y in zip(tier, annotations):
            self.assertTrue(x is y)

        annotations = tier.find(sppasPoint(0), sppasPoint(5), overlaps=False)
        self.assertEqual(len(annotations), len(tier))
        for x, y in zip(tier, annotations):
            self.assertTrue(x is y)

        annotations = tier.find(sppasPoint(0.5), sppasPoint(5), overlaps=True)
        self.assertEqual(len(annotations), len(tier))
        for x, y in zip(tier, annotations):
            self.assertTrue(x is y)

        annotations = tier.find(sppasPoint(0.5), sppasPoint(5), overlaps=False)
        self.assertEqual(len(annotations), len(tier)-1)

        annotations = tier.find(sppasPoint(0.5), sppasPoint(5.5))
        self.assertEqual(len(annotations), len(tier))
        for x, y in zip(tier, annotations):
            self.assertTrue(x is y)

        annotations = tier.find(sppasPoint(0.5), sppasPoint(4.5), overlaps=False)
        self.assertEqual(len(annotations), len(tier)-2)

        annotations = tier.find(sppasPoint(3.5), sppasPoint(4.5))
        self.assertEqual(len(annotations), 2)
        self.assertTrue(annotations[0] is tier[-2])
        self.assertTrue(annotations[1] is tier[-1])

        annotations = tier.find(sppasPoint(3.5), sppasPoint(3.8))
        self.assertEqual(len(annotations), 1)

        annotations = tier.find(sppasPoint(3.5), sppasPoint(3.8), overlaps=False)
        self.assertEqual(annotations, [])

        annotations = tier.find(sppasPoint(3), sppasPoint(4))
        self.assertTrue(annotations[0] is tier[-2])

        annotations = tier.find(sppasPoint(3), sppasPoint(4), overlaps=False)
        self.assertTrue(annotations[0] is tier[-2])

        annotations = tier.find(sppasPoint(6), sppasPoint(7), overlaps=True)
        self.assertEqual(annotations, [])

        annotations = tier.find(sppasPoint(6), sppasPoint(7), overlaps=False)
        self.assertEqual(annotations, [])

        t1 = sppasTier("test-with-overlapping-radius")
        t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(2.4, 0.4))))
        t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(6.6, 0.6), sppasPoint(8.))))
        annotations = t1.find(sppasPoint(2.49), sppasPoint(6.49), overlaps=False)
        self.assertEqual(annotations, [])
        annotations = t1.find(sppasPoint(2.49), sppasPoint(6.49), overlaps=True)
        self.assertEqual(annotations, [])

    # -----------------------------------------------------------------------

    def test_find_overlapped_intervals(self):
        tier = sppasTier("IntervalsTier")
        localizations = [sppasInterval(sppasPoint(1.), sppasPoint(2.)),    # 0
                         sppasInterval(sppasPoint(1.5), sppasPoint(2.)),   # 1
                         sppasInterval(sppasPoint(1.8), sppasPoint(2.)),   # 2
                         sppasInterval(sppasPoint(1.8), sppasPoint(2.5)),  # 3
                         sppasInterval(sppasPoint(2.), sppasPoint(2.3)),   # 4
                         sppasInterval(sppasPoint(2.), sppasPoint(2.5)),   # 5
                         sppasInterval(sppasPoint(2.), sppasPoint(3.)),    # 6
                         sppasInterval(sppasPoint(2.4), sppasPoint(4.)),   # 7
                         sppasInterval(sppasPoint(2.5), sppasPoint(3.))    # 8
                         ]
        annotations = [sppasAnnotation(sppasLocation(t), sppasLabel(sppasTag(i), "int")) for i, t in enumerate(localizations)]
        for i, a in enumerate(annotations):
            tier.add(a)
            self.assertEqual(len(tier), i + 1)

        anns = tier.find(sppasPoint(1.0), sppasPoint(1.5), overlaps=True)
        self.assertEqual(1, len(anns))  # 0
        anns = tier.find(sppasPoint(1.5), sppasPoint(1.8), overlaps=True)
        self.assertEqual(2, len(anns))  # 0 1
        anns = tier.find(sppasPoint(1.8), sppasPoint(2.0), overlaps=True)
        self.assertEqual(4, len(anns))  # 0 1 2 3
        anns = tier.find(sppasPoint(2.0), sppasPoint(2.3), overlaps=False)
        self.assertEqual(1, len(anns))  # 4
        anns = tier.find(sppasPoint(2.0), sppasPoint(2.3), overlaps=True)
        #for a in anns:
        #    print(a)
        self.assertEqual(4, len(anns))  # 3 4 5 6
        anns = tier.find(sppasPoint(2.3), sppasPoint(2.4), overlaps=True)
        self.assertEqual(3, len(anns))  # 3 5 6
        anns = tier.find(sppasPoint(2.4), sppasPoint(2.5), overlaps=True)
        self.assertEqual(4, len(anns))  # 3 5 6 7
        anns = tier.find(sppasPoint(2.5), sppasPoint(3.0), overlaps=True)
        self.assertEqual(3, len(anns))  # 6 7 8
        anns = tier.find(sppasPoint(2.5), sppasPoint(3.0), overlaps=True, radius_overlaps=True)
        self.assertEqual(5, len(anns))  # 3 5 6 7 8
        anns = tier.find(sppasPoint(3.0), sppasPoint(4.0), overlaps=True)
        self.assertEqual(1, len(anns))  # 7

    # -----------------------------------------------------------------------

    def test_find_overlapped_intervals_radius(self):
        tier = sppasTier("IntervalsTier")
        localizations = [sppasInterval(sppasPoint(1.), sppasPoint(2.)),    # 0
                         sppasInterval(sppasPoint(1.5), sppasPoint(2.)),   # 1
                         sppasInterval(sppasPoint(1.8), sppasPoint(2.)),   # 2
                         sppasInterval(sppasPoint(1.8), sppasPoint(2.5)),  # 3
                         sppasInterval(sppasPoint(2.), sppasPoint(2.3)),   # 4
                         sppasInterval(sppasPoint(2.), sppasPoint(2.5, 0.2)),   # 5
                         sppasInterval(sppasPoint(2.), sppasPoint(3.)),    # 6
                         sppasInterval(sppasPoint(2.4), sppasPoint(4.)),   # 7
                         sppasInterval(sppasPoint(2.5), sppasPoint(3.))    # 8
                         ]
        annotations = [sppasAnnotation(sppasLocation(t), sppasLabel(sppasTag(i), "int")) for i, t in enumerate(localizations)]
        for i, a in enumerate(annotations):
            tier.add(a)
            self.assertEqual(len(tier), i + 1)

        anns = tier.find(sppasPoint(2.5), sppasPoint(3.0), overlaps=True)
        self.assertEqual(3, len(anns))  # 6 7 8
        anns = tier.find(sppasPoint(2.5), sppasPoint(3.0), overlaps=True, radius_overlaps=True)
        self.assertEqual(5, len(anns))  # 3 5 6 7 8

        t2 = sppasTier("test2-with-overlapping-radius")
        a0 = t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.4))))
        a1 = t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(1.4), sppasPoint(2.4, 0.4))))
        a2 = t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(2.4, 0.4), sppasPoint(6.1, 0.))))
        a3 = t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(6.6, 0.6), sppasPoint(8.))))
        a4 = t2.create_annotation(sppasLocation(sppasInterval(sppasPoint(8.), sppasPoint(10.))))
        annotations = t2.find(sppasPoint(2.49), sppasPoint(6.49), overlaps=False, radius_overlaps=True)
        self.assertEqual(annotations, [a2])
        annotations = t2.find(sppasPoint(2.49), sppasPoint(6.49), overlaps=True, radius_overlaps=True)
        self.assertEqual(3, len(annotations))
        self.assertEqual(annotations, [a1, a2, a3])

        t1 = sppasTier("test1-with-overlapping-radius")
        a1 = t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(2.4, 0.4))))
        a2 = t1.create_annotation(sppasLocation(sppasInterval(sppasPoint(6.6, 0.6), sppasPoint(8.))))
        annotations = t1.find(sppasPoint(2.49), sppasPoint(6.49), overlaps=False, radius_overlaps=True)
        self.assertEqual(annotations, [])
        annotations = t1.find(sppasPoint(2.49), sppasPoint(6.49), overlaps=True, radius_overlaps=True)
        self.assertEqual(2, len(annotations))
        self.assertEqual(annotations, [a1, a2])

    # -----------------------------------------------------------------------

    def test_find_point(self):
        tier = sppasTier("PointsTier")
        for i in range(5):
            tier.create_annotation(sppasLocation(sppasPoint(i)))

        # annotations = tier.find(sppasPoint(0), sppasPoint(5))
        # self.assertEqual(len(annotations), len(tier))
        # for x, y in zip(tier, annotations):
        #     self.assertTrue(x is y)

        annotations = tier.find(sppasPoint(0.5), sppasPoint(5))
        self.assertEqual(len(annotations), 4)
        self.assertTrue(annotations[0].contains_localization(sppasPoint(1)))
        self.assertTrue(annotations[1].contains_localization(sppasPoint(2)))
        self.assertTrue(annotations[2].contains_localization(sppasPoint(3)))
        self.assertTrue(annotations[3].contains_localization(sppasPoint(4)))

        annotations = tier.find(sppasPoint(0.5), sppasPoint(2.5))
        self.assertEqual(len(annotations), 2)
        self.assertTrue(annotations[0].contains_localization(sppasPoint(1)))
        self.assertTrue(annotations[1].contains_localization(sppasPoint(2)))

        annotations = tier.find(sppasPoint(0.5), sppasPoint(0.8))
        self.assertEqual(len(annotations), 0)

        annotations = tier.find(sppasPoint(6), sppasPoint(10))
        self.assertEqual(len(annotations), 0)

        annotations = tier.find(sppasPoint(0), sppasPoint(4), overlaps=False)
        self.assertEqual(len(annotations), len(tier))
        for x, y in zip(tier, annotations):
            self.assertTrue(x is y)

        annotations = tier.find(sppasPoint(0), sppasPoint(5), overlaps=False)
        self.assertEqual(len(annotations), 5)

        annotations = tier.find(sppasPoint(0.5), sppasPoint(5), overlaps=False)
        self.assertEqual(len(annotations), 4)

        annotations = tier.find(sppasPoint(0.5), sppasPoint(2.5), overlaps=False)
        self.assertEqual(len(annotations), 2)

        annotations = tier.find(sppasPoint(0.5), sppasPoint(0.8), overlaps=False)
        self.assertEqual(len(annotations), 0)

        annotations = tier.find(sppasPoint(6), sppasPoint(10), overlaps=False)
        self.assertEqual(len(annotations), 0)

    # -----------------------------------------------------------------------

    def test_rindex(self):
        tier = sppasTier()
        for i in range(1, 11):
            a = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i+1))))
            tier.append(a)
        for a in tier:
            index = tier.rindex(a.get_highest_localization())
            self.assertEqual(tier[index].get_highest_localization(), a.get_highest_localization())
        self.assertEqual(tier.rindex(sppasPoint(5.5)), -1)
        self.assertEqual(tier.rindex(sppasPoint(0)), -1)
        self.assertEqual(tier.rindex(sppasPoint(1000)), -1)

        tier = sppasTier()
        self.assertEqual(tier.rindex(sppasPoint(2)), -1)
        tier.add(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(2)))))
        self.assertEqual(tier.rindex(sppasPoint(2)), 0)

    # -----------------------------------------------------------------------

    def test_lindex(self):
        tier = sppasTier()
        for i in range(1, 11):
            a = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i+1))))
            tier.append(a)
        for a in tier:
            index = tier.lindex(a.get_lowest_localization())
            self.assertEqual(tier[index].get_lowest_localization(), a.get_lowest_localization())
        self.assertEqual(tier.lindex(sppasPoint(5.5)), -1)
        self.assertEqual(tier.lindex(sppasPoint(0)), -1)
        self.assertEqual(tier.lindex(sppasPoint(1000)), -1)

        tier = sppasTier()
        tier.add(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(2)))))
        tier.add(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3)))))
        tier.add(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(4)))))
        self.assertEqual(tier.lindex(sppasPoint(1)), 0)

    # -----------------------------------------------------------------------

    def test_mindex(self):
        # frames
        tier = sppasTier()
        for i in range(1, 11):
            a = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i+1))))
            tier.append(a)
        for a in tier:
            index = tier.mindex(a.get_lowest_localization(), sppasPoint(0))
            self.assertEqual(index, -1)
        for a in tier:
            index = tier.mindex(a.get_highest_localization(), sppasPoint(0))
            self.assertEqual(index, -1)
        # times
        tier = sppasTier()
        for i in range(1, 11):
            a = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(float(i)), sppasPoint(float(i)+1.))))
            tier.append(a)
        for i, a in enumerate(tier):
            time = sppasPoint((a.get_lowest_localization().get_midpoint() + a.get_highest_localization().get_midpoint()) / 2.)
            index = tier.mindex(time, 0)
            self.assertEqual(index, i)

    # -----------------------------------------------------------------------

    def test_index(self):
        tier = sppasTier()
        self.assertEqual(tier.index(sppasPoint(2)), -1)
        tier.add(sppasAnnotation(sppasLocation(sppasPoint(2))))
        self.assertEqual(tier.index(sppasPoint(2)), 0)

    # -----------------------------------------------------------------------

    def test_equal_annotation(self):
        tier = sppasTier()
        a = sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1), sppasPoint(3))))
        tier.append(a)
        self.assertTrue(tier[0] is a)
        self.assertEqual(tier[0], a)

    # -----------------------------------------------------------------------

    def test_near(self):
        # IntervalTier
        tier = sppasTier()
        tier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(0.1), sppasPoint(1.)))))
        tier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(3.), sppasPoint(4.)))))

        index = tier.near(sppasPoint(0), direction=1)
        self.assertEqual(index, 0)
        index = tier.near(sppasPoint(0), direction=0)
        self.assertEqual(index, 0)

        index = tier.near(sppasPoint(0.5), direction=1)
        self.assertEqual(index, 1)
        index = tier.near(sppasPoint(0.5), direction=0)
        self.assertEqual(index, 0)

        index = tier.near(sppasPoint(1), direction=0)
        self.assertEqual(index, 0)
        index = tier.near(sppasPoint(1.), direction=-1)
        self.assertEqual(index, 0)
        index = tier.near(sppasPoint(1), direction=1)
        self.assertEqual(index, 1)

        index = tier.near(sppasPoint(2), direction=1)
        self.assertEqual(index, 1)
        index = tier.near(sppasPoint(2), direction=-1)
        self.assertEqual(index, 0)
        index = tier.near(sppasPoint(2), direction=0)
        # same distance between both annotations, both should be ok!
        self.assertEqual(index, 0)
        # self.assertEqual(index, 1)

        index = tier.near(sppasPoint(2.5), direction=0)
        self.assertEqual(index, 1)

        # PointTier
        tier = sppasTier()
        tier.append(sppasAnnotation(sppasLocation(sppasPoint(1.))))
        tier.append(sppasAnnotation(sppasLocation(sppasPoint(2.))))

        index = tier.near(sppasPoint(1.2), direction=1)
        self.assertEqual(index, 1)

        index = tier.near(sppasPoint(1.4), direction=-1)
        self.assertEqual(index, 0)
        index = tier.near(sppasPoint(1.4), direction=0)
        self.assertEqual(index, 0)
        index = tier.near(sppasPoint(1.4), direction=1)
        self.assertEqual(index, 1)

        index = tier.near(sppasPoint(1.7), direction=0)
        self.assertEqual(index, 1)
        index = tier.near(sppasPoint(1.7), direction=-1)
        self.assertEqual(index, 0)
        index = tier.near(sppasPoint(1.7), direction=1)
        self.assertEqual(index, 1)

    # -----------------------------------------------------------------------

    def test_start_end_points(self):
        tier = sppasTier()
        self.assertEqual(tier.get_first_point(), None)
        self.assertEqual(tier.get_last_point(), None)
        a = sppasAnnotation(sppasLocation(sppasPoint(2.4)))
        tier.append(a)
        self.assertEqual(tier.get_first_point(), 2.4)
        a = sppasAnnotation(sppasLocation(sppasPoint(3.)))
        tier.add(a)
        self.assertEqual(tier.get_last_point(), 3.)

    # -----------------------------------------------------------------------

    def test_start_end_intervals(self):
        tier = sppasTier()
        tier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(2.)))))
        tier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(4.), sppasPoint(5.)))))
        self.assertEqual(tier.get_first_point(), 1.)
        self.assertEqual(tier.get_last_point(), 5.)

    # -----------------------------------------------------------------------

    def test_get_all_points(self):
        tier = sppasTier()
        self.assertEqual(tier.get_all_points(), [])
        a = sppasAnnotation(sppasLocation(sppasPoint(2.4)))
        tier.append(a)
        self.assertEqual(tier.get_all_points(), [sppasPoint(2.4)])
        a = sppasAnnotation(sppasLocation(sppasPoint(3.)))
        tier.append(a)
        self.assertEqual(tier.get_all_points(), [sppasPoint(2.4), sppasPoint(3.)])
        # with alternative localizations
        tier = sppasTier()
        l = sppasLocation(sppasPoint(2.4), score=0.5)
        l.append(sppasPoint(3.), score=0.5)
        tier.append(sppasAnnotation(l))
        self.assertEqual(tier.get_all_points(), [sppasPoint(2.4), sppasPoint(3.)])

    # -----------------------------------------------------------------------

    def test_has_point(self):
        tier = sppasTier()
        a0 = sppasAnnotation(sppasLocation(sppasPoint(2.4)))
        tier.append(a0)
        a1 = sppasAnnotation(sppasLocation(sppasPoint(3.)))
        tier.append(a1)
        self.assertTrue(tier.has_point(sppasPoint(2.4)))
        self.assertTrue(tier.has_point(sppasPoint(3.)))
        self.assertFalse(tier.has_point(sppasPoint(3.4)))

        tier = sppasTier()
        l = sppasLocation(sppasPoint(2.4), score=0.5)
        l.append(sppasPoint(3.), score=0.5)
        tier.append(sppasAnnotation(l))
        self.assertTrue(tier.has_point(sppasPoint(2.4)))
        self.assertTrue(tier.has_point(sppasPoint(3.)))
        self.assertFalse(tier.has_point(sppasPoint(3.4)))

    # -----------------------------------------------------------------------

    def test_is_superset(self):
        tier = sppasTier()
        a0 = sppasAnnotation(sppasLocation(sppasPoint(2.4)))
        tier.append(a0)
        a1 = sppasAnnotation(sppasLocation(sppasPoint(3.)))
        tier.append(a1)
        other = sppasTier()
        other.append(sppasAnnotation(sppasLocation(sppasPoint(2.4))))
        self.assertTrue(tier.is_superset(other))
        self.assertFalse(other.is_superset(tier))
        other.append(sppasAnnotation(sppasLocation(sppasPoint(3.))))
        self.assertTrue(tier.is_superset(other))
        self.assertTrue(other.is_superset(tier))

        reftier = sppasTier()
        subtier = sppasTier()
        self.assertTrue(reftier.is_superset(subtier))
        self.assertTrue(subtier.is_superset(reftier))
        reftier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(1.5)))))
        reftier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.5), sppasPoint(2.)))))
        reftier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(2.), sppasPoint(2.5)))))
        reftier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(2.5), sppasPoint(3.)))))
        self.assertTrue(reftier.is_superset(subtier))
        self.assertFalse(subtier.is_superset(reftier))
        subtier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(2.)))))
        subtier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(2.), sppasPoint(3.)))))
        self.assertTrue(reftier.is_superset(subtier))
        self.assertFalse(subtier.is_superset(reftier))

    # -----------------------------------------------------------------------

    def test_export_to_intervals(self):
        # Input is an Interval Tier
        tier = sppasTier()
        localizations = [sppasInterval(sppasPoint(1.), sppasPoint(2.)),
                         sppasInterval(sppasPoint(1.5), sppasPoint(2.)),
                         sppasInterval(sppasPoint(2.4), sppasPoint(4.)),
                         sppasInterval(sppasPoint(4.), sppasPoint(4.3)),
                         sppasInterval(sppasPoint(4.3), sppasPoint(4.5)),
                         sppasInterval(sppasPoint(5.), sppasPoint(8.)),
                         ]
        annotations = [sppasAnnotation(sppasLocation(t), sppasLabel(sppasTag(i))) for i, t in enumerate(localizations)]
        for i, a in enumerate(annotations):
            tier.add(a)

        intervals = tier.export_to_intervals(separators=list())
        self.assertEqual(3, len(intervals))
        self.assertEqual(sppasInterval(sppasPoint(1.), sppasPoint(2.)),
                         intervals[0].get_location().get_best())
        self.assertEqual(sppasInterval(sppasPoint(2.4), sppasPoint(4.5)),
                         intervals[1].get_location().get_best())
        self.assertEqual(sppasInterval(sppasPoint(5.0), sppasPoint(8.0)),
                         intervals[2].get_location().get_best())

        # Input is a Point Tier: it does not work.
        tier = sppasTier()
        localizations = [sppasPoint(1.),
                         sppasPoint(2.),   # no label
                         sppasPoint(2.1),
                         sppasPoint(2.4),
                         sppasPoint(4.),   # no label
                         sppasPoint(4.3),
                         sppasPoint(6.1),
                         sppasPoint(8.)    # no label
                         ]

        for loc in localizations:
            m = loc.get_midpoint()
            if m % 2 != 0:
                tier.create_annotation(sppasLocation(loc), sppasLabel(sppasTag(m)))
            else:
                tier.create_annotation(sppasLocation(loc))

        intervals = tier.export_to_intervals(separators=list())
        self.assertEqual(0, len(intervals))

    # -----------------------------------------------------------------------

    def test_parent(self):
        # creating a sppas transcription and adding media and ctrl vocab
        trs = sppasTranscription()
        m = sppasMedia("allo.wav")
        ctrl = sppasCtrlVocab("toto")
        trs.add_media(m)
        trs.add_ctrl_vocab(ctrl)

        # sppasTier with the sppasTranscription as a parent
        tier = sppasTier()
        tier.set_parent(trs)

        parent = tier.get_parent()

        self.assertEqual(parent.get_media_from_id(m.get_id()), m)
        self.assertEqual(parent.get_ctrl_vocab_from_name("toto"), ctrl)

    # -----------------------------------------------------------------------

    def test_copy(self):
        # creating a sppas transcription and adding media and ctrl vocab
        trs = sppasTranscription()
        m = sppasMedia("allo.wav")
        ctrl = sppasCtrlVocab("toto")
        trs.add_media(m)
        trs.add_ctrl_vocab(ctrl)

        # sppasTier with the sppasTranscription as a parent
        tier = sppasTier()
        tier.set_parent(trs)

        # adding annotations to the tier
        a0 = sppasAnnotation(sppasLocation(sppasPoint(2.4)))
        tier.append(a0)

        tier_copy = tier.copy()

        self.assertEqual(tier.get_id(), tier_copy.get_id())
        self.assertEqual(tier.get_parent(), tier_copy.get_parent())
        self.assertEqual(tier.get_meta_keys(), tier_copy.get_meta_keys())

    # -----------------------------------------------------------------------

    def test_copy_ctrl_vocab(self):
        """The controlled vocabulary is shared by a tier and its copy."""
        vocab = sppasCtrlVocab("V")
        vocab.add(sppasTag("a"), "The tag a")
        tier = sppasTier("tier", ctrl_vocab=vocab)
        tier.create_annotation(sppasLocation(sppasPoint(1)), sppasLabel(sppasTag("a")))

        tier_copy = tier.copy()
        self.assertIs(tier_copy.get_ctrl_vocab(), vocab)
        tier_copy.get_ctrl_vocab().add(sppasTag("b"))
        self.assertTrue(tier.get_ctrl_vocab().contains(sppasTag("b")))

        # A tier without vocabulary
        self.assertIsNone(sppasTier("tier").copy().get_ctrl_vocab())

    # -----------------------------------------------------------------------

    def test_ctrl_vocab_missing_tags(self):
        """Tags of the tier can be missing from its vocabulary, and added later."""
        tier = sppasTier("tier")
        tier.create_annotation(sppasLocation(sppasPoint(1)), sppasLabel(sppasTag("a")))
        empty = sppasCtrlVocab("empty")
        tier.set_ctrl_vocab(empty)

        # The tier can be copied.
        tier_copy = tier.copy()
        self.assertEqual(len(tier_copy), 1)
        self.assertEqual(tier_copy.get_ctrl_vocab(), empty)
        self.assertIs(tier.get_ctrl_vocab(), empty)

        # The vocabulary can be replaced, and dissociated.
        vocab = sppasCtrlVocab("V")
        vocab.add(sppasTag("a"))
        tier.set_ctrl_vocab(vocab)
        self.assertIs(tier.get_ctrl_vocab(), vocab)
        tier.set_ctrl_vocab(None)
        self.assertIsNone(tier.get_ctrl_vocab())

        # A label with a missing tag still can't be added.
        tier.set_ctrl_vocab(empty)
        with self.assertRaises(CtrlVocabContainsError):
            tier.create_annotation(sppasLocation(sppasPoint(2)), sppasLabel(sppasTag("b")))

    # -----------------------------------------------------------------------

    def test_get_ann_index(self):
        tier1 = sppasTier("t1")
        loc1 = [sppasInterval(sppasPoint(0.), sppasPoint(0.5)),
                sppasInterval(sppasPoint(1.5), sppasPoint(2.5)),
                sppasInterval(sppasPoint(2.5), sppasPoint(3.5)),
                sppasInterval(sppasPoint(5.5), sppasPoint(6.5)),
                sppasInterval(sppasPoint(7.5), sppasPoint(8.5)),
                sppasInterval(sppasPoint(10.), sppasPoint(11.)),
                sppasInterval(sppasPoint(13.), sppasPoint(14.))
                ]
        for i, loc in enumerate(loc1):
            tier1.create_annotation(sppasLocation(loc), sppasLabel(sppasTag("x"+str(i))))

        self.assertEqual(-1, tier1.get_annotation_index(
            sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(0), sppasPoint(1))))))

        a = tier1[3]
        self.assertEqual(3, tier1.get_annotation_index(a))

    # -----------------------------------------------------------------------

    def test_fit(self):
        tier1 = sppasTier("t1")
        loc1 = [sppasInterval(sppasPoint(0.), sppasPoint(0.5)),
                sppasInterval(sppasPoint(1.5), sppasPoint(2.5)),
                sppasInterval(sppasPoint(2.5), sppasPoint(3.5)),
                sppasInterval(sppasPoint(5.5), sppasPoint(6.5)),
                sppasInterval(sppasPoint(7.5), sppasPoint(8.5)),
                sppasInterval(sppasPoint(10.), sppasPoint(11.)),
                sppasInterval(sppasPoint(13.), sppasPoint(14.))
                ]
        for i, loc in enumerate(loc1):
            tier1.create_annotation(sppasLocation(loc), sppasLabel(sppasTag("x"+str(i))))

        tier2 = sppasTier("t2")
        loc2 = [sppasInterval(sppasPoint(2.), sppasPoint(3.)),
                sppasInterval(sppasPoint(5.), sppasPoint(9.)),
                sppasInterval(sppasPoint(10.5), sppasPoint(11.5)),
                sppasInterval(sppasPoint(12.), sppasPoint(13.))
                ]
        for i, loc in enumerate(loc2):
            tier2.create_annotation(sppasLocation(loc), sppasLabel(sppasTag("y"+str(i))))

        # Example:
        #          0   1   2   3   4   5   6   7   8   9  10  11  12  13  14
        # tier1:   |a|   |_b_|_c_|       |_d_|   |_e_|     |_f_|       |g|
        # tier2:           |_w_|       |_______x_______|     |_y_| |_z_|

        # tier1.fit(tier2) result is:
        #                  |b|c|         |_d_|   |_e_|       |f|

        # tier2.fit(tier1) result is:
        #                  |w|w|         |_x_|   |_x_|       |y|

        tx = tier1.fit(tier2)
        self.assertEqual(5, len(tx))
        self.assertEqual(sppasPoint(2.), tx[0].get_lowest_localization())
        self.assertEqual(sppasPoint(2.5), tx[0].get_highest_localization())
        self.assertEqual(sppasPoint(2.5), tx[1].get_lowest_localization())
        self.assertEqual(sppasPoint(3.), tx[1].get_highest_localization())
        self.assertEqual(sppasPoint(5.5), tx[2].get_lowest_localization())
        self.assertEqual(sppasPoint(6.5), tx[2].get_highest_localization())
        self.assertEqual(sppasPoint(7.5), tx[3].get_lowest_localization())
        self.assertEqual(sppasPoint(8.5), tx[3].get_highest_localization())
        self.assertEqual(sppasPoint(10.5), tx[4].get_lowest_localization())
        self.assertEqual(sppasPoint(11.), tx[4].get_highest_localization())

        ty = tier2.fit(tier1)
        self.assertEqual(5, len(tx))  # initially, tier2 contains 4 intervals
        self.assertEqual(sppasPoint(2.), ty[0].get_lowest_localization())
        self.assertEqual(sppasPoint(2.5), ty[0].get_highest_localization())
        self.assertEqual(sppasPoint(2.5), ty[1].get_lowest_localization())
        self.assertEqual(sppasPoint(3.), ty[1].get_highest_localization())
        self.assertEqual(sppasPoint(5.5), ty[2].get_lowest_localization())
        self.assertEqual(sppasPoint(6.5), ty[2].get_highest_localization())
        self.assertEqual(sppasPoint(7.5), ty[3].get_lowest_localization())
        self.assertEqual(sppasPoint(8.5), ty[3].get_highest_localization())
        self.assertEqual(sppasPoint(10.5), ty[4].get_lowest_localization())
        self.assertEqual(sppasPoint(11.), ty[4].get_highest_localization())

    # -----------------------------------------------------------------------

    def test_split_disjoint(self):
        """If a disjoint can't be split, its intervals are not changed."""
        for radius in (None, 0.01):
            first = sppasInterval(sppasPoint(1., radius), sppasPoint(3., radius))
            second = sppasInterval(sppasPoint(4., radius), sppasPoint(9., radius))
            tier = sppasTier("Disjoint")
            tier.create_annotation(sppasLocation(sppasDisjoint([first, second])))
            for from_time in (None, 2., 7.):
                with self.assertRaises((TypeError, ValueError)):
                    tier.split(0, from_time)
                self.assertEqual(1, len(tier))
                self.assertEqual(3., tier[0].get_location().get_best().get_interval(0).get_end().get_midpoint())
                self.assertEqual(9., tier[0].get_location().get_best().get_end().get_midpoint())

# ---------------------------------------------------------------------------


class TestTierCorrections(unittest.TestCase):
    """Order, search and modifications of the annotations of a tier."""

    @staticmethod
    def create_tier(*bounds):
        """Return a tier with the given intervals, or points if numbers."""
        tier = sppasTier("tier")
        for value in bounds:
            if isinstance(value, tuple):
                localization = sppasInterval(sppasPoint(value[0]), sppasPoint(value[1]))
            else:
                localization = sppasPoint(value)
            tier.add(sppasAnnotation(sppasLocation(localization)))
        return tier

    # -----------------------------------------------------------------------

    @staticmethod
    def bounds(tier):
        """Return the midpoints of the bounds of the annotations."""
        return [(ann.get_lowest_localization().get_midpoint(),
                 ann.get_highest_localization().get_midpoint()) for ann in tier]

    # -----------------------------------------------------------------------

    def test_add_points_any_order(self):
        """The points are sorted, whatever the order they are added."""
        for points in ((1., 2., 3., 4., 2.5), (1., 2., 3., 0.5), (3., 2., 1.), (2., 3., 1., 4.)):
            tier = self.create_tier(*points)
            self.assertEqual(sorted(points), tier.get_midpoint_points())
            for i, point in enumerate(sorted(points)):
                self.assertEqual(i, tier.index(sppasPoint(point)))

        # the returned value is the index of the new annotation
        tier = self.create_tier(1., 2., 3.)
        self.assertEqual(1, tier.add(sppasAnnotation(sppasLocation(sppasPoint(1.5)))))
        self.assertEqual(4, tier.add(sppasAnnotation(sppasLocation(sppasPoint(9.)))))
        with self.assertRaises(TierAddError):
            tier.add(sppasAnnotation(sppasLocation(sppasPoint(2.))))

        # with a radius, two points can overlap
        tier = sppasTier("radius")
        for point in (1., 2., 3., 1.95):
            tier.add(sppasAnnotation(sppasLocation(sppasPoint(point, 0.1))))
        self.assertEqual([1., 1.95, 2., 3.], tier.get_midpoint_points())

    # -----------------------------------------------------------------------

    def test_search_nested(self):
        """An annotation can be inside another one."""
        tier = self.create_tier((0, 10), (2, 5), (3, 4), (12, 15))
        self.assertEqual([0, 1, 2, 3], [tier.get_annotation_index(ann) for ann in tier])
        self.assertEqual([0, 1, 2, 3], [tier.rindex(sppasPoint(end)) for end in (10, 5, 4, 15)])
        self.assertEqual(-1, tier.rindex(sppasPoint(6)))
        self.assertEqual([0], tier.find(sppasPoint(6), sppasPoint(8), indexes=True))
        self.assertEqual([0, 1], tier.find(sppasPoint(4), sppasPoint(8), indexes=True))
        self.assertEqual([0, 1, 2], tier.find(sppasPoint(4), sppasPoint(8), indexes=True, radius_overlaps=True))
        self.assertEqual([1, 2], tier.find(sppasPoint(2), sppasPoint(9), overlaps=False, indexes=True))

        # the last annotation is inside the first one
        tier = self.create_tier((1, 7), (3, 5))
        self.assertEqual([0], tier.find(sppasPoint(6), sppasPoint(8), indexes=True))
        self.assertEqual([0, 1], tier.find(None, None, indexes=True))
        self.assertEqual([], tier.find(sppasPoint(8), sppasPoint(9), indexes=True))

        # a moment must be a point
        with self.assertRaises(TypeError):
            tier.find("x", sppasPoint(0))

    # -----------------------------------------------------------------------

    def test_merge_nested(self):
        """The end is the highest one."""
        for idx, direction in ((0, 1), (1, -1)):
            tier = self.create_tier((0, 10), (2, 5))
            self.assertTrue(tier.merge(idx, direction))
            self.assertEqual([(0, 10)], self.bounds(tier))

        # there's nothing after the last annotation, nor before the first one
        for bounds in (((1, 2), (3, 4), (5, 6)), ((0, 10), (2, 5)), ((0, 1),)):
            tier = self.create_tier(*bounds)
            with self.assertRaises(AnnDataIndexError):
                tier.merge(-1, 1)
            with self.assertRaises(IndexError):
                tier.merge(-len(bounds), -1)
            self.assertEqual(list(bounds), self.bounds(tier))

        # a valid negative index
        tier = self.create_tier((1, 2), (3, 4), (5, 6))
        self.assertTrue(tier.merge(-1, -1))
        self.assertEqual([(1, 2), (3, 6)], self.bounds(tier))

    # -----------------------------------------------------------------------

    def test_near_any_moment(self):
        """The nearest annotation in the 3 directions."""
        tier = self.create_tier((2, 4), (4, 7))
        self.assertEqual([-1, 1, 1], [tier.near(sppasPoint(7), d) for d in (1, 0, -1)])
        tier = self.create_tier((0, 1), (2, 3), (3, 4), (6, 7))
        self.assertEqual([3, 2, 2], [tier.near(sppasPoint(4), d) for d in (1, 0, -1)])
        self.assertEqual([3, 2, 2], [tier.near(sppasPoint(5), d) for d in (1, 0, -1)])
        self.assertEqual([-1, 3, 3], [tier.near(sppasPoint(9), d) for d in (1, 0, -1)])
        self.assertEqual([1, 0, 0], [tier.near(sppasPoint(1), d) for d in (1, 0, -1)])
        # points
        tier = self.create_tier(0, 1, 7)
        self.assertEqual([2, 1, 1], [tier.near(sppasPoint(3), d) for d in (1, 0, -1)])
        self.assertEqual([2, 2, 1], [tier.near(sppasPoint(6), d) for d in (1, 0, -1)])
        self.assertEqual([0, 0, -1], [tier.near(sppasPoint(-1), d) for d in (1, 0, -1)])
        # nested
        tier = self.create_tier((0, 8), (1, 3), (12, 13))
        self.assertEqual([2, 0, 0], [tier.near(sppasPoint(9), d) for d in (1, 0, -1)])
        self.assertEqual([2, 0, 1], [tier.near(sppasPoint(6), d) for d in (1, 0, -1)])

    # -----------------------------------------------------------------------

    def test_create_before_first(self):
        """The type of the begin is the one of the times, not of the labels."""
        for begin, end, zero in ((1, 2, 0), (1., 2., 0.)):
            for tag in (sppasTag("a"), sppasTag(3, "int"), sppasTag(3., "float"), None):
                tier = sppasTier("tier")
                location = sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end)))
                tier.create_annotation(location, [sppasLabel(tag)])
                ann = tier.create_annotation_before(0)
                self.assertIs(tier[0], ann)
                self.assertEqual([(zero, begin), (begin, end)], self.bounds(tier))
                self.assertIs(type(zero), type(ann.get_lowest_localization().get_midpoint()))

    # -----------------------------------------------------------------------

    def test_types_of_labels(self):
        """All the labels of a tier have the same type."""
        tags = (sppasTag("a"), sppasTag(1, "int"), sppasTag(1., "float"), sppasTag(True, "bool"),
                sppasTag((1, 2), "point"), sppasTag((1, 2, 3, 4), "rect"))
        for first in tags:
            for second in tags:
                tier = self.create_tier((0, 1), (1, 2))
                tier[0].set_labels([sppasLabel(first)])
                if first.get_type() == second.get_type():
                    tier[1].set_labels([sppasLabel(second)])
                    self.assertTrue(tier[1].is_labelled())
                else:
                    with self.assertRaises(AnnDataTypeError):
                        tier[1].set_labels([sppasLabel(second)])
                    self.assertFalse(tier[1].is_labelled())
