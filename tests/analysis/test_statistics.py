# -*- coding:utf-8 -*-
"""
:filename: sppas.tests.analysis.test_statistics.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the descriptive stats estimators.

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

from sppas.src.anndata import sppasAnnotation
from sppas.src.anndata import sppasLabel, sppasTag
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTier
from sppas.src.calculus.calculusexc import InsideIntervalError
from sppas.src.calculus.infotheory.utilit import MAX_NGRAM

from sppas.src.analysis.tierstats import sppasTierStats

# ---------------------------------------------------------------------------


class TestStatistics(unittest.TestCase):
    """Estimate descriptive statistics of annotations of a tier."""

    def setUp(self):
        self.x = sppasAnnotation(
            sppasLocation(sppasInterval(sppasPoint(1., 0.),
                                        sppasPoint(2., 0.01))),
            sppasLabel(sppasTag('toto')))
        self.y = sppasAnnotation(
            sppasLocation(sppasInterval(sppasPoint(3., 0.01),
                                        sppasPoint(4., 0.01))),
            sppasLabel(sppasTag('titi')))
        self.a = sppasAnnotation(
            sppasLocation(sppasInterval(sppasPoint(5., 0.01),
                                        sppasPoint(6.5, 0.005))),
            sppasLabel(sppasTag('toto')))
        self.b = sppasAnnotation(
            sppasLocation(sppasInterval(sppasPoint(6.5, 0.005),
                                        sppasPoint(9.5, 0.))),
            sppasLabel(sppasTag('toto')))
        self.tier = sppasTier()
        self.tier.append(self.x)
        self.tier.append(self.y)
        self.tier.append(self.a)
        self.tier.append(self.b)

    # -----------------------------------------------------------------------

    def test_TierStats(self):
        t = sppasTierStats(self.tier)
        ds = t.ds()

        occurrences = ds.len()
        self.assertEqual(3, occurrences['toto'])
        self.assertEqual(1, occurrences['titi'])

        total = ds.total()
        self.assertEqual(5.5, total['toto'])
        self.assertEqual(1.0, total['titi'])

        mean = ds.mean()
        self.assertEqual(1.833, round(mean['toto'], 3))
        self.assertEqual(1.0, mean['titi'])

        median = ds.median()
        self.assertEqual(1.5, median['toto'])
        self.assertEqual(1.0, median['titi'])

        variance = ds.variance()
        self.assertEqual(0.722, round(variance['toto'], 3))

        stdev = ds.stdev()
        self.assertEqual(0.85, round(stdev['toto'], 2))

        coefvariation = ds.coefvariation()
        self.assertEqual(46.355, round(coefvariation['toto'], 3))

    # -----------------------------------------------------------------------

    def test_ngrams(self):
        """A tier of as many labels as n has one n-gram, and a shorter one has none."""
        self.assertEqual({'toto titi': 1, 'titi toto': 1, 'toto toto': 1}, sppasTierStats(self.tier, 2).ds().len())
        self.assertEqual({'toto titi toto toto': 1}, sppasTierStats(self.tier, 4).ds().len())
        self.assertEqual({'toto titi toto toto': 6.5}, sppasTierStats(self.tier, 4).ds().total())
        self.assertEqual(dict(), sppasTierStats(self.tier, 5).ds().len())

        # A tier of a single annotation.
        tier = sppasTier()
        tier.append(self.x)
        self.assertEqual({'toto': 1}, sppasTierStats(tier).ds().len())
        self.assertEqual(dict(), sppasTierStats(tier, 2).ds().len())
        self.assertEqual({'toto': 4, 'titi': 1}, sppasTierStats([self.tier, tier]).ds().len())

        # A tier without annotation.
        self.assertEqual(dict(), sppasTierStats(sppasTier()).ds().len())

# ---------------------------------------------------------------------------


class TestStatisticsOptions(unittest.TestCase):
    """The durations and the tags, with each value of the options."""

    def setUp(self):
        self.tier = sppasTier("Tags")
        self.__add(1., 2., [["a", "b"]])
        self.__add(2., 4., [["c"]])
        self.__add(4., 7., [["a"]])
        self.__add(7., 11., [["c"], ["d", "e"]])

    # -----------------------------------------------------------------------

    def __add(self, begin, end, contents):
        """Add an annotation, with a label for each list of alternative tags."""
        labels = list()
        for tags in contents:
            scores = [1. / (i + 1.) for i in range(len(tags))]
            labels.append(sppasLabel([sppasTag(tag) for tag in tags], scores))
        location = sppasLocation(sppasInterval(sppasPoint(begin, 0.01), sppasPoint(end, 0.01)))
        self.tier.create_annotation(location, labels)

    # -----------------------------------------------------------------------

    def __assert_durations(self, expected, stats):
        """Compare the number of durations of each tag, and their sum."""
        ds = stats.ds()
        self.assertEqual(expected.keys(), ds.len().keys())
        self.assertEqual({key: len(expected[key]) for key in expected}, ds.len())
        for key in expected:
            self.assertAlmostEqual(sum(expected[key]), ds.total()[key], msg=key)
            self.assertAlmostEqual(min(expected[key]), ds.min()[key], msg=key)
            self.assertAlmostEqual(max(expected[key]), ds.max()[key], msg=key)

    # -----------------------------------------------------------------------

    def test_options(self):
        stats = sppasTierStats(self.tier)
        self.assertIs(self.tier, stats.get_tier())
        self.assertEqual(1, stats.get_ngram())
        self.assertEqual(0, stats.get_with_radius())
        self.assertIs(False, stats.get_with_alt())

        stats = sppasTierStats([self.tier], "2", "-1", True)
        self.assertEqual([self.tier], stats.get_tier())
        self.assertEqual(2, stats.get_ngram())
        self.assertEqual(-1, stats.get_with_radius())
        self.assertIs(True, stats.get_with_alt())

        stats.set_ngram(MAX_NGRAM)
        self.assertEqual(MAX_NGRAM, stats.get_ngram())
        for wrong in (0, -1, MAX_NGRAM + 1):
            with self.assertRaises(InsideIntervalError) as e:
                stats.set_ngram(wrong)
            self.assertIn("Value {:d} is out of range: expected value in range [1,{:d}]"
                          "".format(wrong, MAX_NGRAM), str(e.exception))
            with self.assertRaises(InsideIntervalError):
                sppasTierStats(self.tier, wrong)
        self.assertEqual(MAX_NGRAM, stats.get_ngram())

    # -----------------------------------------------------------------------

    def test_radius(self):
        """The radius values are added if negative, and deducted if positive."""
        stats = sppasTierStats(self.tier)
        self.__assert_durations({"a": [1., 3.], "c": [2., 0.], "d": [0.]}, stats)
        for radius in (-1, -5):
            stats.set_with_radius(radius)
            self.__assert_durations({"a": [1.02, 3.02], "c": [2.02, 0.], "d": [0.]}, stats)
        for radius in (1, 5):
            stats.set_with_radius(radius)
            self.__assert_durations({"a": [0.98, 2.98], "c": [1.98, 0.], "d": [0.]}, stats)
        stats.set_with_radius(0)
        self.__assert_durations({"a": [1., 3.], "c": [2., 0.], "d": [0.]}, stats)

    # -----------------------------------------------------------------------

    def test_radius_of_points(self):
        """A duration is never negative."""
        tier = sppasTier("Points")
        tier.create_annotation(sppasLocation(sppasPoint(1., 0.01)), sppasLabel(sppasTag("a")))
        for radius, expected in ((0, 0.), (1, 0.), (-1, 0.02)):
            self.__assert_durations({"a": [expected]}, sppasTierStats(tier, with_radius=radius))

    # -----------------------------------------------------------------------

    def test_alternative_tags(self):
        stats = sppasTierStats(self.tier, with_alt=True)
        expected = {"a": [1., 3.], "b": [1.], "c": [2., 0.], "d": [0.], "e": [0.]}
        self.__assert_durations(expected, stats)
        self.assertEqual(["a", "b", "c", "d", "e"], list(stats.ds().len()))
        stats.set_withalt(False)
        self.__assert_durations({"a": [1., 3.], "c": [2., 0.], "d": [0.]}, stats)

    # -----------------------------------------------------------------------

    def test_alternative_tags_ngrams(self):
        """The alternative tags of a label do not follow each other."""
        stats = sppasTierStats(self.tier, 2)
        self.__assert_durations({"a c": [3., 3.], "c a": [5.], "c d": [0.]}, stats)
        stats.set_withalt(True)
        expected = {"a c": [3., 3.], "b c": [3.], "c a": [5.], "c d": [0.], "c e": [0.]}
        self.__assert_durations(expected, stats)
        stats.set_ngram(5)
        expected = {"a c a c d": [6.], "a c a c e": [6.], "b c a c d": [6.], "b c a c e": [6.]}
        self.__assert_durations(expected, stats)
        stats.set_ngram(6)
        self.__assert_durations(dict(), stats)

    # -----------------------------------------------------------------------

    def test_without_tag(self):
        """The labels without tag, and the annotations without label, are ignored."""
        tier = sppasTier("Untagged")
        location = sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.)))
        tier.create_annotation(location, sppasLabel(None))
        location = sppasLocation(sppasInterval(sppasPoint(1.), sppasPoint(3.)))
        tier.create_annotation(location, sppasLabel(sppasTag("a")))
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(3.), sppasPoint(6.))))
        for with_alt in (True, False):
            self.__assert_durations({"a": [2.]}, sppasTierStats(tier, with_alt=with_alt))
            self.__assert_durations(dict(), sppasTierStats(tier, 2, with_alt=with_alt))

    # -----------------------------------------------------------------------

    def test_numbers(self):
        tier = sppasTier("Numbers")
        for i in range(3):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i + 1))),
                                   sppasLabel(sppasTag(i % 2, tag_type="int")))
        self.__assert_durations({"0": [1., 1.], "1": [1.]}, sppasTierStats(tier))
        self.__assert_durations({"0 1": [2.], "1 0": [2.]}, sppasTierStats(tier, 2))

    # -----------------------------------------------------------------------

    def test_tiers(self):
        """There is no n-gram between two tiers, and no statistic without tier."""
        self.__assert_durations({"a": [1., 3.] * 2, "c": [2., 0.] * 2, "d": [0.] * 2},
                                sppasTierStats([self.tier, self.tier]))
        self.__assert_durations({"a c a c d": [6., 6.]}, sppasTierStats([self.tier, self.tier], 5))
        self.__assert_durations(dict(), sppasTierStats([self.tier, self.tier], 6))
        self.__assert_durations(dict(), sppasTierStats())
        self.__assert_durations(dict(), sppasTierStats(list()))

    # -----------------------------------------------------------------------

    def test_tuple_to_dict(self):
        items = [(("a", 1.), ("b", 2.)), (("c", 1.),), (("a", 2.), ("b", 3.))]
        self.assertEqual({"a b": [3., 5.], "c": [1.]}, sppasTierStats.tuple_to_dict(items))
        self.assertEqual(dict(), sppasTierStats.tuple_to_dict(tuple()))
