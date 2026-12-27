# -*- coding: UTF-8 -*-
"""
:filename: sppas.tests.anndata.test_annotation.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test sppasAnnotation() object.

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

from sppas.core.config import symbols
from sppas.src.anndata.ann.annlocation import sppasLocation
from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annotation import sppasAnnotation
from sppas.src.anndata.transcription import sppasTranscription

# ---------------------------------------------------------------------------

SIL_PHON = list(symbols.phone.keys())[list(symbols.phone.values()).index("silence")]
SIL_ORTHO = list(symbols.ortho.keys())[list(symbols.ortho.values()).index("silence")]

# ---------------------------------------------------------------------------


class TestAnnotation(unittest.TestCase):
    """sppasAnnotation() is a container for:

        - a sppasLocation()
        - a list of sppasLabel()

    """
    def setUp(self):
        self.p1 = sppasPoint(1)
        self.p2 = sppasPoint(2)
        self.p3 = sppasPoint(3)
        self.it = sppasInterval(self.p1, self.p2)
        self.annotationI = sppasAnnotation(sppasLocation(self.it),
                                           sppasLabel(
                                               sppasTag(" \t\t  être être   être  \n ")))
        self.annotationP = sppasAnnotation(sppasLocation(self.p1),
                                           sppasLabel(
                                               sppasTag("mark")))

    # -----------------------------------------------------------------------

    def test_hash(self):
        # Copy the annotation, including the id
        copied = self.annotationI.copy()
        # Test when annotation is in dict.
        d = dict()
        d[self.annotationI] = 0
        self.assertTrue(self.annotationI in d)
        self.assertFalse(self.annotationI is copied)
        self.assertTrue(copied in d)   #  &@#ù%^grrr! side effect of __hash__

    # -----------------------------------------------------------------------

    def test_init(self):

        # Initialize without label
        ann = sppasAnnotation(sppasLocation(self.it))
        self.assertEqual(len(ann.get_meta_keys()), 1)
        self.assertTrue(ann.is_meta_key("id"))

    # -----------------------------------------------------------------------

    def test_get_labels(self):
        """Return the list of sppasLabel() instances."""

        # Initialize without label
        ann = sppasAnnotation(sppasLocation(self.it))
        self.assertEqual(len(ann.get_labels()), 0)

        # Initialize with one label
        ann = sppasAnnotation(sppasLocation(self.it),
                              [sppasLabel(sppasTag(''))])
        self.assertEqual(len(ann.get_labels()), 1)

        # Initialize with 2 labels
        ann = sppasAnnotation(sppasLocation(self.it),
                              [sppasLabel(sppasTag('')),
                               sppasLabel(sppasTag('a'))])
        self.assertEqual(len(ann.get_labels()), 2)

    # -----------------------------------------------------------------------

    def test_set_labels(self):
        """Fix a new list of labels for this annotation."""

        # Initialize without label
        ann = sppasAnnotation(sppasLocation(self.it))

        # Do not store None as label!
        ann.set_labels(None)
        self.assertEqual(len(ann.get_labels()), 0)

        ann.set_labels(sppasLabel(sppasTag('')))
        self.assertEqual(len(ann.get_labels()), 1)
        tag, score = ann.get_labels()[0][0]
        self.assertEqual(sppasTag(''), tag)

        ann.set_labels()
        self.assertEqual(len(ann.get_labels()), 0)

        ann.set_labels([sppasLabel(sppasTag('')), sppasLabel(sppasTag(""))])
        self.assertEqual(len(ann.get_labels()), 2)
        tag1, score1 = ann.get_labels()[0][0]  # first tag of the first label
        self.assertEqual(sppasTag(''), tag1)
        tag2, score2 = ann.get_labels()[1][0]  # first tag of the second label
        self.assertEqual(sppasTag(''), tag2)

    # -----------------------------------------------------------------------

    def test_copy(self):
        """Return a full copy of the annotation."""

        a = sppasAnnotation(sppasLocation(self.it), sppasLabel(sppasTag("#")))
        clone = a.copy()
        self.assertTrue(clone == a)
        self.assertEqual(clone, a)

    # -----------------------------------------------------------------------

    def test_is_silence(self):
        self.assertFalse(self.annotationP.get_best_tag().is_silence())
        self.assertFalse(self.annotationI.get_best_tag().is_silence())

        self.annotationI.get_best_tag().set(sppasTag(SIL_ORTHO))
        self.annotationP.get_best_tag().set(sppasTag(SIL_PHON))
        self.assertTrue(self.annotationI.get_best_tag().is_silence())
        self.assertTrue(self.annotationP.get_best_tag().is_silence())

    # -----------------------------------------------------------------------
    # location
    # -----------------------------------------------------------------------

    def test_get_begin(self):
        with self.assertRaises(AttributeError):
            self.annotationP.get_location().get_begin()

    # -----------------------------------------------------------------------

    def test_set_begin(self):
        with self.assertRaises(ValueError):
            self.annotationI.get_location().get_best().set_begin(self.p3)

        with self.assertRaises(AttributeError):
            self.annotationP.get_location().get_best().set_begin(self.p2)

    # -----------------------------------------------------------------------

    def test_get_begin_value(self):
        with self.assertRaises(AttributeError):
            self.annotationP.get_location().get_best().get_begin().get_content()

        with self.assertRaises(ValueError):
            self.annotationI.get_location().get_best().set_begin(sppasPoint(4))

        # *** SHOULD BE FORBIDDEN... but in the long long long "to do" list
        self.annotationI.get_location().get_best().get_begin().set_midpoint(4)

    # -----------------------------------------------------------------------

    def test_get_end(self):
        with self.assertRaises(AttributeError):
            self.annotationP.get_location().get_best().get_end()

    # -----------------------------------------------------------------------

    def test_get_end_value(self):
        with self.assertRaises(AttributeError):
            self.annotationP.get_location().get_best().get_end().set_midpoint()

    # -----------------------------------------------------------------------

    def test_set_end(self):
        with self.assertRaises(ValueError):
            self.annotationI.get_location().get_best().set_end(self.p1)

        with self.assertRaises(AttributeError):
            self.annotationP.get_location().get_best().set_end(self.p2)

    # -----------------------------------------------------------------------

    def test_get_point(self):
        with self.assertRaises(AttributeError):
            self.annotationI.get_location().get_best().get_point()

    # -----------------------------------------------------------------------

    def test_get_point_value(self):
        with self.assertRaises(AttributeError):
            self.annotationI.get_location().get_best().get_point().get_content()

    # -----------------------------------------------------------------------

    def test_set_point(self):
        with self.assertRaises(AttributeError):
            self.annotationI.get_location().get_best().set_point(self.p3)

    # -----------------------------------------------------------------------

    def test_is_point(self):
        self.assertFalse(self.annotationI.get_location().get_best().is_point())
        self.assertTrue(self.annotationP.get_location().get_best().is_point())

    # -----------------------------------------------------------------------

    def test_is_interval(self):
        self.assertTrue(self.annotationI.get_location().get_best().is_interval())
        self.assertFalse(self.annotationP.get_location().get_best().is_interval())

    # -----------------------------------------------------------------------

    def test_contains(self):
        self.assertTrue(self.annotationI.contains_localization(sppasPoint(1)))
        self.assertFalse(self.annotationI.contains_localization(sppasPoint(10)))

    # -----------------------------------------------------------------------

    def test_get_highest_localization(self):
        p1 = sppasPoint(1)
        p2 = sppasPoint(2)
        p3 = sppasPoint(3)
        it = sppasLocation([sppasInterval(p1, p2), sppasInterval(p1, p3)])
        a = sppasAnnotation(it)
        highest = a.get_highest_localization()
        self.assertEqual(highest, p3)
        # get_highest_localization returns a copy so we won't change the point!
        a.get_highest_localization().set(sppasPoint(4.))
        self.assertEqual(a.get_highest_localization(), highest)

    # -----------------------------------------------------------------------

    def test_set_best_localization(self):
        """The localization with the highest score is changed, and only this one."""
        def interval(begin, end):
            return sppasInterval(sppasPoint(begin), sppasPoint(end))

        a = sppasAnnotation(sppasLocation(interval(1, 2)))
        a.set_best_localization(interval(5, 6))
        self.assertEqual(sppasLocation(interval(5, 6)), a.get_location())

        a = sppasAnnotation(sppasLocation([interval(1, 2), interval(1, 3), interval(1, 4)], [0.1, 0.7, 0.2]))
        a.set_best_localization(interval(5, 6))
        expected = sppasLocation([interval(1, 2), interval(5, 6), interval(1, 4)], [0.1, 0.7, 0.2])
        self.assertEqual(expected, a.get_location())
        self.assertEqual(interval(5, 6), a.get_location().get_best())

    # -----------------------------------------------------------------------

    def test_set_best_localization_twice(self):
        """The same localization is not twice: the best score is kept."""
        def interval(begin, end):
            return sppasInterval(sppasPoint(begin), sppasPoint(end))

        a = sppasAnnotation(sppasLocation([interval(1, 2), interval(1, 3), interval(1, 4)], [0.7, 0.1, 0.2]))
        a.set_best_localization(interval(1, 3))
        self.assertEqual([(interval(1, 3), 0.7), (interval(1, 4), 0.2)],
                         [(loc, score) for loc, score in a.get_location()])

        # the best localization is already the given one
        a.set_best_localization(interval(1, 3))
        self.assertEqual(2, len(a.get_location()))

    # -----------------------------------------------------------------------

    def test_set_best_localization_refused(self):
        """The localization is the previous one if the parent refuses the new one."""
        p1, p2, p3 = sppasPoint(1), sppasPoint(2), sppasPoint(3)
        trs = sppasTranscription()
        parent = trs.create_tier("parent")
        child = trs.create_tier("child")
        parent.create_annotation(sppasLocation(sppasInterval(p1, p2)))
        parent.create_annotation(sppasLocation(sppasInterval(p2, p3)))
        location = sppasLocation([sppasInterval(p1, p2), sppasInterval(p1, p3)], [0.8, 0.2])
        a = child.create_annotation(location)
        trs.add_hierarchy_link("TimeAlignment", parent, child)
        with self.assertRaises(ValueError):
            a.set_best_localization(sppasInterval(p1, sppasPoint(9)))
        self.assertEqual(sppasInterval(p1, p2), a.get_location().get_best())

    # -----------------------------------------------------------------------

    def test_set_labels_refused(self):
        """The labels are the previous ones if one of the new ones is refused."""
        a = sppasAnnotation(sppasLocation(self.it), sppasLabel(sppasTag("a")))
        with self.assertRaises(TypeError):
            a.set_labels([sppasLabel(sppasTag("b")), sppasLabel(sppasTag(1, "int"))])
        with self.assertRaises(TypeError):
            a.set_labels("b")
        self.assertEqual([sppasLabel(sppasTag("a"))], a.get_labels())

        # the type of the new labels can be different of the previous one
        a.set_labels(sppasLabel(sppasTag(1, "int")))
        self.assertEqual("int", a.get_label_type())

    # -----------------------------------------------------------------------

    def test_append_label(self):
        """None is not a label: it is not appended."""
        a = sppasAnnotation(sppasLocation(self.it), sppasLabel(sppasTag("a")))
        a.append_label(None)
        self.assertEqual(1, len(a.get_labels()))
        self.assertEqual([sppasTag("a")], a.get_labels_best_tag())
        a.append_label(sppasLabel(sppasTag("b")))
        self.assertEqual(2, len(a.get_labels()))

    # -----------------------------------------------------------------------

    def test_contains_tag(self):
        a = sppasAnnotation(sppasLocation(self.it), sppasLabel(sppasTag("abc")))
        self.assertTrue(a.contains_tag(sppasTag("abc")))
        self.assertFalse(a.contains_tag(sppasTag("abc"), reverse=True))
        self.assertFalse(a.contains_tag(sppasTag("x")))
        self.assertTrue(a.contains_tag(sppasTag("x"), reverse=True))
        self.assertTrue(a.contains_tag(sppasTag("ab"), function="startswith"))
        self.assertFalse(a.contains_tag(sppasTag("ab"), function="startswith", reverse=True))

    # -----------------------------------------------------------------------

    def test_equal_without_tag(self):
        """An annotation with a label without tag is equal to its copy."""
        a = sppasAnnotation(sppasLocation(self.it), sppasLabel(None))
        self.assertTrue(a == a)
        self.assertTrue(a == a.copy())

    # -----------------------------------------------------------------------

    def test_labels_without_tag(self):
        """A label without tag has no type, the other ones have the same type."""
        def labels(*contents):
            result = list()
            for content in contents:
                if content is None:
                    result.append(sppasLabel(None))
                else:
                    result.append(sppasLabel(sppasTag(content, type(content).__name__)))
            return result

        location = sppasLocation(self.it)
        for contents, expected in (((None, 1), "int"), ((1, None), "int"), ((1, None, 2), "int"),
                                   ((None, "a"), "str"), ((None, 1.5), "float"), ((None, True), "bool"),
                                   ((None, None), "")):
            a = sppasAnnotation(location, labels(*contents))
            self.assertEqual(len(contents), len(a.get_labels()))
            self.assertEqual(expected, a.get_label_type())
            a.validate()

        for contents in ((1, "a"), (None, 1, "a"), (1, None, "a"), ("a", None, 1)):
            with self.assertRaises(TypeError):
                sppasAnnotation(location, labels(*contents))
            a = sppasAnnotation(location, labels(*contents[:-1]))
            with self.assertRaises(TypeError):
                a.append_label(labels(contents[-1])[0])
            self.assertEqual(len(contents) - 1, len(a.get_labels()))

    # -----------------------------------------------------------------------

    def test_add_tag_in_label_without_tag(self):
        """The type of the added tag has to be the one of the other labels."""
        a = sppasAnnotation(sppasLocation(self.it), [sppasLabel(sppasTag("a")), sppasLabel(None)])
        with self.assertRaises(TypeError):
            a.add_tag(sppasTag(1, "int"), label_idx=1)
        self.assertFalse(a.get_labels()[1].is_tagged())
        a.add_tag(sppasTag("b"), label_idx=1)
        self.assertEqual("b", a.get_best_tag(1).get_content())

        # it is the only one label, so that any type is accepted
        a = sppasAnnotation(sppasLocation(self.it), sppasLabel(None))
        a.add_tag(sppasTag(1, "int"))
        self.assertEqual("int", a.get_label_type())

    # -----------------------------------------------------------------------

    def test_add_tag_refused(self):
        """An annotation without label is still without label."""
        tier = sppasTranscription().create_tier("tier")
        tier.create_annotation(sppasLocation(self.it), sppasLabel(sppasTag("a")))
        a = tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(10), sppasPoint(11))))
        with self.assertRaises(TypeError):
            a.add_tag(sppasTag(1, "int"))
        self.assertEqual(0, len(a.get_labels()))
        a.add_tag(sppasTag("b"))
        self.assertEqual("b", a.serialize_labels())
