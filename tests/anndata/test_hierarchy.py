# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.anndata.test_hierarchy.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test sppasHoerarchy() class.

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

from sppas.src.anndata.anndataexc import HierarchyAlignmentError
from sppas.src.anndata.anndataexc import TrsInvalidTierError
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlocation import sppasLocation

from sppas.src.anndata.ann.annotation import sppasAnnotation
from sppas.src.anndata.tier import sppasTier
from sppas.src.anndata.transcription import sppasTranscription

# ---------------------------------------------------------------------------


class TestHierarchy(unittest.TestCase):

    def test_add_hierarchy_link(self):
        trs = sppasTranscription()
        ref_tier = trs.create_tier('reftier')
        sub_tier = trs.create_tier('subtier')
        out_tier = sppasTier('Out')

        ref_tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(1.),
                                                               sppasPoint(1.5))))
        ref_tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(1.5),
                                                               sppasPoint(2.))))
        ref_tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(2.),
                                                               sppasPoint(2.5))))
        ref_tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(2.5),
                                                               sppasPoint(3.))))

        sub_tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(1.),
                                                               sppasPoint(2.))))
        sub_tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(2.),
                                                               sppasPoint(3.))))

        out_tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(1.),
                                                               sppasPoint(2.1))))

        # Errors:
        with self.assertRaises(TypeError):
            trs.add_hierarchy_link("Toto", ref_tier, sub_tier)
        with self.assertRaises(Exception):
            trs.add_hierarchy_link("TimeAlignment", ref_tier, ref_tier)
        with self.assertRaises(Exception):
            trs.add_hierarchy_link("TimeAlignment", ref_tier, out_tier)
        with self.assertRaises(Exception):
            trs.add_hierarchy_link("TimeAssociation", ref_tier, out_tier)

        trs.append(out_tier)
        with self.assertRaises(Exception):
            trs.add_hierarchy_link("TimeAlignment", ref_tier, out_tier)
        with self.assertRaises(Exception):
            trs.add_hierarchy_link("TimeAssociation", ref_tier, out_tier)

        # Normal:
        trs.add_hierarchy_link("TimeAlignment", ref_tier, sub_tier)

        # Modification of parent's/children:
        ref_tier[3].get_highest_localization().set(sppasPoint(4.))
        self.assertEqual(ref_tier[3].get_highest_localization(), sppasPoint(3.))

        # we can't modify a parent if it's invalidate the hierarchy
        with self.assertRaises(Exception):
            ref_tier[3].set_best_localization(sppasInterval(sppasPoint(2.5),
                                                            sppasPoint(4.)))
        self.assertEqual(ref_tier[3].get_highest_localization(), sppasPoint(3.))

        # we can't modify a child if it's invalidate the hierarchy
        with self.assertRaises(Exception):
            sub_tier[1].set_best_localization(sppasInterval(sppasPoint(2.),
                                                            sppasPoint(4.)))

    # -----------------------------------------------------------------------

    def test_append_annotation_if_hierarchy(self):
        trs = sppasTranscription()
        ref_tier = trs.create_tier('reftier')
        sub_tier = trs.create_tier('subtier')

        trs.add_hierarchy_link("TimeAlignment", ref_tier, sub_tier)

        with self.assertRaises(Exception):
            sub_tier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(2.)))))

        ref_tier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(1.5)))))
        ref_tier.append(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.5), sppasPoint(2.)))))
        self.assertEqual(len(ref_tier), 2)

        self.assertTrue(sub_tier.is_empty())
        sub_tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(2.))))
        self.assertEqual(len(sub_tier), 1)

    # -----------------------------------------------------------------------

    def test_add(self):
        trs = sppasTranscription()
        reftier = trs.create_tier('reftier')
        subtier = trs.create_tier('subtier')

        trs.add_hierarchy_link("TimeAlignment", reftier, subtier)

        reftier.add(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(1.5)))))
        reftier.add(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.5), sppasPoint(2.)))))
        self.assertTrue(len(reftier), 2)

        subtier.add(sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(2.)))))
        self.assertEqual(len(subtier), 1)

    # -----------------------------------------------------------------------

    def test_trs(self):
        trs = sppasTranscription("test")
        phonemes = trs.create_tier('phonemes')
        tokens = trs.create_tier('tokens')
        syntax = trs.create_tier('syntax')

        for i in range(0, 11):
            ann = phonemes.create_annotation(
                   sppasLocation(sppasInterval(sppasPoint(i * 0.1),
                                               sppasPoint(i * 0.1 + 0.1))),
                   sppasLabel(sppasTag("phon %d" % i))
            )
        for i in range(0, 5):
            ann = syntax.create_annotation(
                   sppasLocation(sppasInterval(sppasPoint(i * 0.2),
                                               sppasPoint(i * 0.2 + 0.2))),
                   sppasLabel(sppasTag("syntax label"))
            )
            ann = tokens.create_annotation(
                   sppasLocation(sppasInterval(sppasPoint(i * 0.2),
                                               sppasPoint(i * 0.2 + 0.2))),
                   sppasLabel(sppasTag("token label"))
            )

        self.assertTrue(phonemes.is_superset(tokens))
        self.assertTrue(tokens.is_superset(syntax))

        self.assertTrue(phonemes.is_superset(tokens))
        self.assertTrue(tokens.is_superset(syntax))

        trs.add_hierarchy_link("TimeAlignment", phonemes, tokens)
        trs.add_hierarchy_link("TimeAssociation", tokens, syntax)

# ---------------------------------------------------------------------------


class TestHierarchyModifications(unittest.TestCase):
    """A modification which is refused changes nothing."""

    def create_trs(self, *tiers):
        """Return a transcription: each tier is aligned with the previous one."""
        trs = sppasTranscription("trs")
        for i, bounds in enumerate(tiers):
            tier = trs.create_tier("tier{:d}".format(i))
            for value in bounds:
                tier.add(self.create_ann(value))
            if i > 0:
                trs.add_hierarchy_link("TimeAlignment", trs[i-1], tier)
        return trs

    # -----------------------------------------------------------------------

    @staticmethod
    def create_ann(value):
        """Return an annotation at an interval, or at a point if a number."""
        if isinstance(value, tuple):
            return sppasAnnotation(sppasLocation(sppasInterval(sppasPoint(value[0]), sppasPoint(value[1]))))
        return sppasAnnotation(sppasLocation(sppasPoint(value)))

    # -----------------------------------------------------------------------

    @staticmethod
    def bounds(tier):
        """Return the midpoints of the bounds of the annotations."""
        return [(ann.get_lowest_localization().get_midpoint(),
                 ann.get_highest_localization().get_midpoint()) for ann in tier]

    # -----------------------------------------------------------------------

    def test_remove(self):
        for begin in (0, 1, 2):
            trs = self.create_trs(((0, 1), (1, 2), (2, 3)), ((0, 3),))
            annotations = list(trs[0])
            with self.assertRaises(HierarchyAlignmentError):
                trs[0].remove(sppasPoint(begin), sppasPoint(3))
            self.assertEqual(3, len(trs[0]))
            for i in range(3):
                self.assertIs(annotations[i], trs[0][i])
        self.assertEqual(1, trs[0].remove(sppasPoint(1), sppasPoint(2)))
        self.assertEqual([(0, 1), (2, 3)], self.bounds(trs[0]))

    # -----------------------------------------------------------------------

    def test_pop(self):
        for index in (-1, 2, 0):
            trs = self.create_trs(((0, 1), (1, 2), (2, 3)), ((0, 3),))
            annotations = list(trs[0])
            with self.assertRaises(HierarchyAlignmentError):
                trs[0].pop(index)
            self.assertEqual(3, len(trs[0]))
            for i in range(3):
                self.assertIs(annotations[i], trs[0][i])

    # -----------------------------------------------------------------------

    def test_remove_unlabelled(self):
        """Only the annotation which is not required by the child is removed."""
        trs = self.create_trs(((0, 1), (1, 2), (2, 3)), ((0, 3),))
        self.assertEqual(1, trs[0].remove_unlabelled())
        self.assertEqual([(0, 1), (2, 3)], self.bounds(trs[0]))
        trs[0].validate()

    # -----------------------------------------------------------------------

    def test_same_annotations(self):
        """Tiers with the same annotations can be linked."""
        trs = self.create_trs(((0, 1),), ((0, 1),), ((0, 1),))
        self.assertIs(trs[0], trs.get_hierarchy().get_parent(trs[1]))
        self.assertIs(trs[1], trs.get_hierarchy().get_parent(trs[2]))

        # a hierarchy is a tree
        for parent, child in ((0, 0), (2, 0), (1, 0)):
            with self.assertRaises(ValueError):
                trs.add_hierarchy_link("TimeAlignment", trs[parent], trs[child])

        # a tier of another transcription
        for other in (sppasTier("empty"), self.create_trs(((0, 1),))[0]):
            with self.assertRaises(TrsInvalidTierError):
                trs.add_hierarchy_link("TimeAlignment", trs[0], other)
            with self.assertRaises(TrsInvalidTierError):
                trs.add_hierarchy_link("TimeAlignment", other, trs[0])

    # -----------------------------------------------------------------------

    def test_parent_and_child(self):
        """A tier is validated with its parent and with its children."""
        trs = self.create_trs(((0, 1), (1, 2)), ((0, 1), (1, 2)), ((0, 1), (1, 2)))
        with self.assertRaises(HierarchyAlignmentError):
            trs[1].merge(0, 1)
        with self.assertRaises(HierarchyAlignmentError):
            trs[1].pop(0)
        with self.assertRaises(HierarchyAlignmentError):
            trs[1][1].set_best_localization(sppasInterval(sppasPoint(0), sppasPoint(1)))
        self.assertEqual([(0, 1), (1, 2)], self.bounds(trs[1]))
        # the last tier has no child
        self.assertTrue(trs[2].merge(0, 1))
        self.assertEqual([(0, 2)], self.bounds(trs[2]))
        self.assertTrue(trs[1].merge(0, 1))

    # -----------------------------------------------------------------------

    def test_points_aligned_with_intervals(self):
        """The bounds of the intervals are available for the points."""
        trs = self.create_trs(((0, 1), (1, 2), (4, 5)), (0,))
        for point in (5, 1, 2, 4):
            trs[1].add(self.create_ann(point))
        self.assertEqual([0, 1, 2, 4, 5], trs[1].get_midpoint_points())
        for point in (0.5, 3, 6):
            with self.assertRaises((TypeError, ValueError)):
                trs[1].add(self.create_ann(point))
        self.assertEqual(5, len(trs[1]))

    # -----------------------------------------------------------------------

    def test_split(self):
        """All the annotations of a parent can be split."""
        for index in (0, 1):
            trs = self.create_trs(((0, 2), (2, 4)), ((0, 4),))
            ann = trs[0].split(index)
            self.assertIs(ann, trs[0][index + 1])
            self.assertEqual(3, len(trs[0]))
            trs[0].validate()

        # a child can be split only at a time of its parent
        trs = self.create_trs(((0, 2), (2, 4)), ((0, 4),))
        with self.assertRaises(HierarchyAlignmentError):
            trs[1].split(0, 1)
        self.assertEqual([(0, 4)], self.bounds(trs[1]))
        trs[1].split(0, 2)
        self.assertEqual([(0, 2), (2, 4)], self.bounds(trs[1]))
