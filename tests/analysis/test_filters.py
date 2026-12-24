# -*- coding:utf-8 -*-
"""
:filename: sppas.tests.analysis.test_filters.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the filter system.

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
import time

from sppas.core.config import paths
from sppas.core.coreutils import sppasValueError
from sppas.core.coreutils import u
from sppas.src.anndata.aio.readwrite import sppasTrsRW
from sppas.src.anndata.tier import sppasTier
from sppas.src.anndata.ann.annlocation import sppasLocation
from sppas.src.anndata.ann.annlocation import sppasInterval
from sppas.src.anndata.ann.annlocation import sppasPoint
from sppas.src.anndata.ann.annlabel import sppasTag
from sppas.src.anndata.ann.annlabel import sppasLabel
from sppas.src.anndata.ann.annotation import sppasAnnotation

from sppas.src.anndata.ann.annset import sppasAnnSet
from sppas.src.filters import sppasFilteredSet
from sppas.src.analysis.tierfilters import sppasTierFilters
from sppas.src.analysis.tierfilters import SingleFilterTier
from sppas.src.analysis.tierfilters import RelationFilterTier

# ---------------------------------------------------------------------------

DATA = os.path.join(paths.tests, "data")

# ---------------------------------------------------------------------------


class TestSetFilter(unittest.TestCase):
    """Test filter result."""

    def setUp(self):
        self.p1 = sppasPoint(1)
        self.p2 = sppasPoint(2)
        self.p4 = sppasPoint(4)
        self.p9 = sppasPoint(9)
        self.it1 = sppasInterval(self.p1, self.p2)
        self.it2 = sppasInterval(self.p2, self.p4)
        self.it3 = sppasInterval(self.p4, self.p9)
        self.a1 = sppasAnnotation(sppasLocation(self.it1),
                                  sppasLabel(
                                      sppasTag(" \t\t  être    être  \n ")))
        self.a2 = sppasAnnotation(sppasLocation(self.it2),
                                  sppasLabel([sppasTag("toto"),
                                              sppasTag("titi")]))
        self.a3 = sppasAnnotation(sppasLocation(self.it3),
                                  [sppasLabel(sppasTag("tata")),
                                   sppasLabel(sppasTag("titi"))])

    # -----------------------------------------------------------------------

    def test_append(self):
        """Append an annotation and values."""

        d = sppasAnnSet()
        self.assertEqual(0, len(d))

        d.append(self.a1, ['contains = t'])
        self.assertEqual(1, len(d))
        self.assertEqual(1, len(d.get_value(self.a1)))

        # do not append the same value
        d.append(self.a1, ['contains = t'])
        self.assertEqual(1, len(d))
        self.assertEqual(1, len(d.get_value(self.a1)))

        d.append(self.a1, ['contains = o'])
        self.assertEqual(1, len(d))
        self.assertEqual(2, len(d.get_value(self.a1)))

    # -----------------------------------------------------------------------

    def test_copy(self):
        """Test the copy of a data set."""

        d = sppasAnnSet()
        d.append(self.a1, ['contains = t', 'contains = o'])
        d.append(self.a2, ['exact = titi'])

        dc = d.copy()
        self.assertEqual(len(d), len(dc))
        for ann in d:
            self.assertEqual(d.get_value(ann), dc.get_value(ann))

    # -----------------------------------------------------------------------

    def test_or(self):
        """Test logical "or" between two data sets."""

        d1 = sppasAnnSet()
        d2 = sppasAnnSet()

        d1.append(self.a1, ['contains = t'])
        d2.append(self.a1, ['contains = t'])

        res = d1 | d2
        self.assertEqual(1, len(res))
        self.assertEqual(1, len(res.get_value(self.a1)))

        d2.append(self.a1, ['contains = o'])
        res = d1 | d2
        self.assertEqual(1, len(res))
        self.assertEqual(2, len(res.get_value(self.a1)))

        d2.append(self.a2, ['exact = toto'])
        res = d1 | d2
        self.assertEqual(2, len(res))
        self.assertEqual(1, len(res.get_value(self.a2)))

        d2.append(self.a2, ['exact = toto', 'istartswith = T'])
        res = d1 | d2
        self.assertEqual(2, len(res))
        self.assertEqual(2, len(res.get_value(self.a2)))

        d1.append(self.a3, ['istartswith = t'])
        res = d1 | d2
        self.assertEqual(3, len(res))
        self.assertEqual(2, len(res.get_value(self.a1)))
        self.assertEqual(2, len(res.get_value(self.a2)))
        self.assertEqual(1, len(res.get_value(self.a3)))

    # -----------------------------------------------------------------------

    def test_and(self):
        """Test logical "and" between two data sets."""

        d1 = sppasAnnSet()
        d2 = sppasAnnSet()

        d1.append(self.a1, ['contains = t'])
        d2.append(self.a1, ['contains = o'])

        res = d1 & d2
        self.assertEqual(1, len(res))
        self.assertEqual(2, len(res.get_value(self.a1)))

        # nothing changed. a2 is only in d1.
        d1.append(self.a2, ['exact = toto'])
        res = d1 & d2
        self.assertEqual(1, len(res))
        self.assertEqual(2, len(res.get_value(self.a1)))

        # ok. add a2 in d2 too...
        d2.append(self.a2, ['exact = toto'])
        res = d1 & d2
        self.assertEqual(2, len(res))
        self.assertEqual(2, len(res.get_value(self.a1)))
        self.assertEqual(1, len(res.get_value(self.a2)))

    # -----------------------------------------------------------------------

    def test_to_tier(self):
        """Create a tier from the data set."""

        d = sppasAnnSet()
        d.append(self.a3, ['contains = t'])
        d.append(self.a1, ['contains = t'])
        d.append(self.a2, ['contains = t', 'exact = toto', ])

        # with default parameters
        t = d.to_tier()
        self.assertEqual("AnnSet", t.get_name())
        self.assertEqual(3, len(t))

        self.assertEqual(self.a1, t[0])
        self.assertEqual(self.a2, t[1])
        self.assertEqual(self.a3, t[2])

        # with parameters
        t = d.to_tier(name="Filter", annot_value=True)
        self.assertEqual("Filter", t.get_name())
        self.assertEqual(3, len(t))

        self.assertEqual(self.a1.get_location(), t[0].get_location())
        self.assertEqual(self.a2.get_location(), t[1].get_location())
        self.assertEqual(self.a3.get_location(), t[2].get_location())

        self.assertEqual(sppasTag('contains = t'), t[0].get_labels()[0].get_best())
        self.assertEqual(sppasTag('contains = t'), t[2].get_labels()[0].get_best())
        self.assertEqual(sppasTag('contains = t'), t[1].get_labels()[0].get_best())
        self.assertEqual(sppasTag('exact = toto'), t[1].get_labels()[1].get_best())

    # -----------------------------------------------------------------------

    def test_types(self):
        """The sets which are returned have the type of the initial one."""

        d1 = sppasAnnSet()
        d1.append(self.a1, ['contains = t'])
        d2 = sppasAnnSet()
        d2.append(self.a1, ['contains = o'])
        self.assertIsInstance(d1.copy(), sppasAnnSet)
        self.assertIsInstance(d1 | d2, sppasAnnSet)
        self.assertIsInstance(d1 & d2, sppasAnnSet)

    # -----------------------------------------------------------------------

    def test_to_tier_metadata(self):
        """The metadata are copied in the tier, except the identifier."""

        self.a1.set_meta("speaker", "AB")
        d = sppasAnnSet()
        d.append(self.a1, ['contains = t'])
        tier = d.to_tier()
        self.assertEqual("AB", tier[0].get_meta("speaker"))
        self.assertNotEqual(self.a1.get_meta("id"), tier[0].get_meta("id"))
        self.assertIsNot(self.a1, tier[0])

# ---------------------------------------------------------------------------


class TestFiltersTier(unittest.TestCase):
    """Test filters on a single tier."""

    def setUp(self):
        parser = sppasTrsRW(os.path.join(DATA, "grenelle.antx"))
        self.trs = parser.read(heuristic=False)

    # -----------------------------------------------------------------------

    def test_tag(self):
        """Test tag is matching str.

        """
        tier = self.trs.find('P-Phonemes')

        with self.assertRaises(KeyError):
            f = sppasTierFilters(tier)
            f.tag(function="value")

        start_time = time.time()
        f = sppasTierFilters(tier)
        d1 = f.tag(startswith=u("l"))
        d2 = f.tag(endswith=u("l"))
        res = d1 | d2
        end_time = time.time()
        # print("  - elapsed time: {:f} seconds".format(end_time - start_time))
        # print("  - res size = {:d}".format(len(res)))

        start_time = time.time()
        f = sppasTierFilters(tier)
        res = f.tag(startswith=u("l"), endswith=u("l"), logic_bool="and")
        end_time = time.time()
        # print("  - elapsed time: {:f} seconds".format(end_time - start_time))
        # print("  - res size = {:d}".format(len(res)))

        start_time = time.time()
        f = sppasTierFilters(tier)
        res = f.tag(startswith=u("l"), endswith=u("l"), logic_bool="or")
        end_time = time.time()
        # print("  - elapsed time: {:f} seconds".format(end_time - start_time))
        # print("  - res size = {:d}".format(len(res)))

    # -----------------------------------------------------------------------

    def test_not_tag(self):
        """Test tag is not matching str.

        """
        tier = self.trs.find('P-Phonemes')
        f = sppasTierFilters(tier)
        l = f.tag(exact=u("l"))
        not_l = f.tag(not_exact=u('l'))
        self.assertEqual(len(tier), len(l)+len(not_l))

    # -----------------------------------------------------------------------

    def test_dur(self):
        """Test localization duration.

        """
        tier = self.trs.find('P-Phonemes')
        f = sppasTierFilters(tier)

        # phonemes during 30ms
        res = f.dur(eq=0.03)
        self.assertEqual(2, len(res))

        # phonemes during more than 200ms
        res = f.dur(ge=0.2)

    # -----------------------------------------------------------------------

    def test_nlab(self):
        """Test number of labels.

        """
        parser = sppasTrsRW(os.path.join(DATA, "F_F_B003-P8-token.xra"))
        trs = parser.read(heuristic=False)
        tier = trs.find("Tokens")  # 5 ipus, 5 silences, 1 empty annotation
        f = sppasTierFilters(tier)

        res = f.nlab(leq=1)
        self.assertEqual(5, len(res))
        res = f.nlab(leq=0)
        self.assertEqual(1, len(res))
        res = f.nlab(lgt=1)
        self.assertEqual(5, len(res))

        res = f.nlab(lge=13, lle=15)
        self.assertEqual(3, len(res))

    # -----------------------------------------------------------------------

    def test_loc(self):
        """Test localization range.

        """
        tier = self.trs.find('P-Phonemes')
        f = sppasTierFilters(tier)

        # the first 10 phonemes
        res = f.loc(rangeto=0.858)
        self.assertEqual(10, len(res))

        # the last 9 phonemes
        res = f.loc(rangefrom=241.977)
        self.assertEqual(9, len(res))

        # phonemes ranging from .. seconds of speech to .. seconds
        res1 = f.loc(rangefrom=219.177) & f.loc(rangeto=sppasPoint(221.369, 0.002))
        self.assertEqual(34, len(res1))

        res2 = f.loc(rangefrom=219.177,
                     rangeto=sppasPoint(221.369, 0.002),
                     logic_bool="and")
        self.assertEqual(34, len(res2))

        self.assertEqual(res1, res2)

    # -----------------------------------------------------------------------

    def test_combined(self):
        """Test both tag and duration.

        """
        tier = self.trs.find('P-Phonemes')
        f = sppasTierFilters(tier)

        # silences or pauses during more than 200ms
        res1 = (f.tag(exact=u("#")) | f.tag(exact=u("+"))) & f.dur(ge=0.2)
        res2 = f.dur(ge=0.2) & (f.tag(exact=u("#")) | f.tag(exact=u("+")))
        res3 = f.dur(ge=0.2) & (f.tag(exact=u("+")) | f.tag(exact=u("#")))

        self.assertEqual(len(res1), len(res2))
        self.assertEqual(len(res1), len(res3))

# ---------------------------------------------------------------------------


class TestFiltersResults(unittest.TestCase):
    """Test the annotations and the values given by the filters of a tier."""

    def setUp(self):
        self.tier = sppasTier("Words")
        self.__add(0, 1, ["pa"])
        self.__add(1, 3, ["pata"])
        self.__add(3, 6, ["pa", "ta"])
        self.__add(6, 10, ["Ta"])
        self.__add(10, 15, list())
        self.filters = sppasTierFilters(self.tier)

    # -----------------------------------------------------------------------

    def __add(self, begin, end, contents):
        """Add an annotation in the tier, with a label for each content."""
        self.tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                                    [sppasLabel(sppasTag(content)) for content in contents])

    # -----------------------------------------------------------------------

    def __indexes(self, data):
        """Return the indexes in the tier of the annotations of a set."""
        self.assertIsInstance(data, sppasAnnSet)
        return [i for i, ann in enumerate(self.tier) if ann in data]

    # -----------------------------------------------------------------------

    def test_init(self):
        """Only a tier can be filtered."""
        self.assertIs(self.tier, self.filters._obj)
        for obj in (None, "tier", [self.tier]):
            with self.assertRaises(TypeError):
                sppasTierFilters(obj)

    # -----------------------------------------------------------------------

    def test_tag(self):
        self.assertEqual([0, 2], self.__indexes(self.filters.tag(exact="pa")))
        self.assertEqual([0, 1, 2], self.__indexes(self.filters.tag(startswith="p")))
        self.assertEqual([2], self.__indexes(self.filters.tag(startswith="t")))
        self.assertEqual([2, 3], self.__indexes(self.filters.tag(istartswith="t")))
        self.assertEqual([1], self.__indexes(self.filters.tag(regexp="^p.+t")))

        # a regular expression is searched anywhere in the tag
        self.assertEqual([1, 2], self.__indexes(self.filters.tag(regexp="ta")))
        self.assertEqual([2], self.__indexes(self.filters.tag(regexp="^ta")))

    # -----------------------------------------------------------------------

    def test_tag_logic_bool(self):
        """The predicate is between the functions, for a same label."""
        self.assertEqual([1], self.__indexes(self.filters.tag(startswith="pa", endswith="ta")))
        self.assertEqual([1], self.__indexes(self.filters.tag(startswith="pa", endswith="ta", logic_bool="and")))
        self.assertEqual([0, 1, 2],
                         self.__indexes(self.filters.tag(startswith="pa", endswith="ta", logic_bool="or")))

        # the operator between two sets does not require the same label
        self.assertEqual([1, 2],
                         self.__indexes(self.filters.tag(startswith="pa") & self.filters.tag(endswith="ta")))

        with self.assertRaises(ValueError):
            self.filters.tag(startswith="pa", logic_bool="xor")

    # -----------------------------------------------------------------------

    def test_tag_logic_bool_label(self):
        """At least one label is matching, or all of them."""
        self.assertEqual([0, 2], self.__indexes(self.filters.tag(exact="pa", logic_bool_label="any")))
        self.assertEqual([0], self.__indexes(self.filters.tag(exact="pa", logic_bool_label="all")))
        self.assertEqual([1, 2, 3], self.__indexes(self.filters.tag(not_exact="pa")))
        self.assertEqual([1, 3], self.__indexes(self.filters.tag(not_exact="pa", logic_bool_label="all")))

        with self.assertRaises(ValueError):
            self.filters.tag(exact="pa", logic_bool_label="and")

        # a predicate can't be reversed
        for name in ("not_logic_bool", "not_logic_bool_label"):
            with self.assertRaises(KeyError):
                self.filters.tag(**{"exact": "pa", name: "any"})

    # -----------------------------------------------------------------------

    def test_dur(self):
        self.assertEqual([1], self.__indexes(self.filters.dur(eq=2)))
        self.assertEqual([0, 2, 3, 4], self.__indexes(self.filters.dur(ne=2)))
        self.assertEqual([0, 2, 3, 4], self.__indexes(self.filters.dur(not_eq=2)))
        self.assertEqual([1, 2, 3], self.__indexes(self.filters.dur(ge=2, le=4)))
        self.assertEqual([0, 4], self.__indexes(self.filters.dur(lt=2, gt=4, logic_bool="or")))
        with self.assertRaises(KeyError):
            self.filters.dur(exact=2)
        with self.assertRaises(TypeError):
            self.filters.dur(eq="two")

    # -----------------------------------------------------------------------

    def test_loc(self):
        self.assertEqual([2, 3, 4], self.__indexes(self.filters.loc(rangefrom=3)))
        self.assertEqual([0, 1], self.__indexes(self.filters.loc(not_rangefrom=3)))
        self.assertEqual([2, 3], self.__indexes(self.filters.loc(rangefrom=3, rangeto=10)))
        self.assertEqual([0, 4], self.__indexes(self.filters.loc(rangefrom=10, rangeto=1, logic_bool="or")))
        with self.assertRaises(KeyError):
            self.filters.loc(eq=2)

    # -----------------------------------------------------------------------

    def test_nlab(self):
        self.assertEqual([4], self.__indexes(self.filters.nlab(leq=0)))
        self.assertEqual([0, 1, 2, 3], self.__indexes(self.filters.nlab(not_leq=0)))
        self.assertEqual([0, 1, 3], self.__indexes(self.filters.nlab(lge=1, llt=2)))
        self.assertEqual([2, 4], self.__indexes(self.filters.nlab(leq=0, lgt=1, logic_bool="or")))
        with self.assertRaises(KeyError):
            self.filters.nlab(eq=2)

    # -----------------------------------------------------------------------

    def test_values(self):
        """The values say which functions were applied."""
        res = self.filters.tag(startswith="pa", endswith="ta", logic_bool="or")
        for ann in res:
            self.assertEqual(["startswith = pa", "endswith = ta"], res.get_value(ann))

        res = self.filters.tag(startswith="pata") & self.filters.dur(ge=2) & self.filters.loc(rangefrom=1)
        self.assertEqual([1], self.__indexes(res))
        self.assertEqual({"startswith = pata", "ge = 2", "rangefrom = 1"}, set(res.get_value(self.tier[1])))

        res = self.filters.nlab(leq=0) | self.filters.nlab(lgt=1)
        self.assertEqual(["lgt = 1"], res.get_value(self.tier[2]))
        self.assertEqual(["leq = 0"], res.get_value(self.tier[4]))

    # -----------------------------------------------------------------------

    def test_no_result(self):
        self.assertEqual(0, len(self.filters.tag(exact="x")))
        self.assertEqual(0, len(self.filters.tag(exact="x") & self.filters.dur(ge=0)))
        self.assertEqual(5, len(self.filters.tag(exact="x") | self.filters.dur(ge=0)))
        self.assertEqual(0, len(sppasTierFilters(sppasTier("Empty")).dur(ge=0)))

    # -----------------------------------------------------------------------

    def test_cast_data(self):
        """A string is converted into the type the filter expects."""
        self.assertEqual("3", sppasTierFilters.cast_data(self.tier, "tag", "3"))
        self.assertEqual(3., sppasTierFilters.cast_data(self.tier, "dur", "3"))
        self.assertIsInstance(sppasTierFilters.cast_data(self.tier, "dur", "3"), float)
        self.assertEqual(3, sppasTierFilters.cast_data(self.tier, "loc", "3"))
        self.assertIsInstance(sppasTierFilters.cast_data(self.tier, "loc", "3"), int)
        self.assertEqual("3", sppasTierFilters.cast_data(self.tier, "nlab", "3"))

        location = sppasLocation(sppasInterval(sppasPoint(0.), sppasPoint(1.)))
        for tag_type, expected in (("int", 3), ("float", 3.)):
            tier = sppasTier("Numbers")
            tier.create_annotation(location.copy(), sppasLabel(sppasTag(3, tag_type=tag_type)))
            value = sppasTierFilters.cast_data(tier, "tag", "3")
            self.assertEqual(expected, value)
            self.assertIsInstance(value, type(expected))
            self.assertEqual(1, len(sppasTierFilters(tier).tag(equal=value)))
            self.assertIsInstance(sppasTierFilters.cast_data(tier, "loc", "3"), float)

    # -----------------------------------------------------------------------

    def test_bool(self):
        """The annotations with the given boolean are selected."""
        tier = sppasTier("Booleans")
        for i, content in enumerate((True, False, True)):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i + 1))),
                                   sppasLabel(sppasTag(content, tag_type="bool")))
        for value in ("True", "true", True):
            self.assertIs(True, sppasTierFilters.cast_data(tier, "tag", value))
            res = SingleFilterTier([("tag", "bool", [value])]).filter_tier(tier)
            self.assertEqual([0, 2], self.__begins(res))
        for value in ("False", "false", False):
            self.assertIs(False, sppasTierFilters.cast_data(tier, "tag", value))
            res = SingleFilterTier([("tag", "bool", [value])]).filter_tier(tier)
            self.assertEqual([1], self.__begins(res))

    # -----------------------------------------------------------------------

    def __begins(self, tier):
        """Return the time value at which each annotation of a tier starts."""
        return [ann.get_lowest_localization().get_midpoint() for ann in tier]

    # -----------------------------------------------------------------------

    def test_single_filter_tier(self):
        """Several filters, with several values, are applied to a tier."""
        # any of the values
        ft = SingleFilterTier([("tag", "exact", ["pata", "Ta"])])
        res = ft.filter_tier(self.tier)
        self.assertEqual("Filtered", res.get_name())
        self.assertEqual([1, 6], self.__begins(res))

        # all the filters, or any of them
        filters = [("tag", "startswith", ["p"]), ("dur", "ge", ["2"]), ("nlab", "leq", ["1"])]
        res = SingleFilterTier(filters, match_all=True).filter_tier(self.tier, "Result")
        self.assertEqual("Result", res.get_name())
        self.assertEqual([1], self.__begins(res))
        res = SingleFilterTier(filters, match_all=False).filter_tier(self.tier)
        self.assertEqual([0, 1, 3, 6, 10], self.__begins(res))

        # localization
        res = SingleFilterTier([("loc", "rangefrom", ["6"])]).filter_tier(self.tier)
        self.assertEqual([6, 10], self.__begins(res))

    # -----------------------------------------------------------------------

    def test_single_filter_tier_not(self):
        """With several values, a function prefixed with not_ excludes all of them."""
        res = SingleFilterTier([("tag", "exact", ["pata", "Ta"])]).filter_tier(self.tier)
        self.assertEqual([1, 6], self.__begins(res))
        res = SingleFilterTier([("tag", "not_exact", ["pata", "Ta"])]).filter_tier(self.tier)
        self.assertEqual([0, 3], self.__begins(res))
        res = SingleFilterTier([("nlab", "not_leq", ["0", "2"])]).filter_tier(self.tier)
        self.assertEqual([0, 1, 6], self.__begins(res))

    # -----------------------------------------------------------------------

    def test_single_filter_tier_not_equal(self):
        """With several values, the functions ne and lne exclude all of them."""
        # the durations are 1, 2, 3 for the first annotations
        res = SingleFilterTier([("dur", "ne", ["1"])]).filter_tier(self.tier)
        self.assertEqual([1, 3, 6, 10], self.__begins(res))
        res = SingleFilterTier([("dur", "ne", ["1", "2"])]).filter_tier(self.tier)
        self.assertEqual([3, 6, 10], self.__begins(res))
        res = SingleFilterTier([("nlab", "lne", ["0", "2"])]).filter_tier(self.tier)
        self.assertEqual([0, 1, 6], self.__begins(res))

    # -----------------------------------------------------------------------

    def test_single_filter_tier_text_of_numbers(self):
        """The functions on texts compare the text of the tags, whatever their type."""
        for tag_type, contents in (("int", (1, 2, 12)), ("float", (1.5, 2.5, 12.5))):
            tier = sppasTier("Numbers")
            for i, content in enumerate(contents):
                tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i + 1))),
                                       sppasLabel(sppasTag(content, tag_type=tag_type)))
            first, second = str(contents[0]), str(contents[1])
            for name, values, expected in (("exact", [first], [0]), ("exact", [first, second], [0, 1]),
                                           ("not_exact", [first, second], [2]), ("startswith", ["1"], [0, 2]),
                                           ("icontains", ["2"], [1, 2]), ("regexp", ["^1"], [0, 2]),
                                           ("not_regexp", ["^1"], [1]), ("not_exact", ["a"], [0, 1, 2])):
                res = SingleFilterTier([("tag", name, values)]).filter_tier(tier)
                self.assertEqual(expected, self.__begins(res), (tag_type, name, values))
            res = SingleFilterTier([("tag", "exact", ["a"])]).filter_tier(tier)
            self.assertEqual(list(), self.__begins(res))

            # the functions on numbers still compare numbers
            res = SingleFilterTier([("tag", "not_greater", ["2.5"])]).filter_tier(tier)
            self.assertEqual([0, 1], self.__begins(res))

    # -----------------------------------------------------------------------

    def test_single_filter_tier_numbers(self):
        """A number is not truncated if the content or the localization is an integer."""
        tier = sppasTier("Numbers")
        for i in range(4):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i + 1))),
                                   sppasLabel(sppasTag(i, tag_type="int")))
        for name, value, expected in (("equal", 2.5, []), ("equal", "2.5", []), ("equal", "2.0", [2]),
                                      ("equal", 2, [2]), ("greater", "1.5", [2, 3]), ("lower", 1.5, [0, 1])):
            res = SingleFilterTier([("tag", name, [value])]).filter_tier(tier)
            self.assertEqual(expected, self.__begins(res), (name, value))
        for name, value, expected in (("rangefrom", 1.5, [2, 3]), ("rangefrom", "1.5", [2, 3]),
                                      ("rangefrom", "1", [1, 2, 3]), ("rangeto", "2.5", [0, 1])):
            res = SingleFilterTier([("loc", name, [value])]).filter_tier(tier)
            self.assertEqual(expected, self.__begins(res), (name, value))
        for name, values, expected in (("equal", ["1", "3.0"], [1, 3]), ("equal", [0, 2.5], [0]),
                                       ("not_equal", ["1", "3"], [0, 2]), ("not_greater", ["2", "0.5"], [0])):
            res = SingleFilterTier([("tag", name, values)]).filter_tier(tier)
            self.assertEqual(expected, self.__begins(res), (name, values))
        with self.assertRaises(ValueError):
            SingleFilterTier([("tag", "equal", ["two"])]).filter_tier(tier)

    # -----------------------------------------------------------------------

    def test_strings_representing_numbers(self):
        """A number can be given to a filter in a string."""
        self.assertEqual([1], self.__indexes(self.filters.dur(eq="2")))
        self.assertEqual([3, 4], self.__indexes(self.filters.dur(gt="3.5")))
        self.assertEqual([2, 3, 4], self.__indexes(self.filters.loc(rangefrom="3")))
        self.assertEqual([0, 1], self.__indexes(self.filters.loc(rangeto="3")))

    # -----------------------------------------------------------------------

    def test_single_filter_tier_without_result(self):
        """The tier is empty if no annotation is matching, whatever the number of filters."""
        no_result = ("tag", "exact", ["x"])
        for filters in ([no_result], [no_result, no_result], [no_result, ("tag", "exact", ["pa"]), no_result]):
            res = SingleFilterTier(filters).filter_tier(self.tier, "Result")
            self.assertIsInstance(res, sppasTier)
            self.assertEqual("Result", res.get_name())
            self.assertEqual(0, len(res))
        res = SingleFilterTier([no_result, no_result], match_all=False).filter_tier(self.tier)
        self.assertEqual(list(), self.__begins(res))

        # nothing can be selected in an empty tier
        for single_filter in (("tag", "exact", ["pa"]), ("loc", "rangefrom", ["1"]), ("dur", "ge", ["0"])):
            res = SingleFilterTier([single_filter]).filter_tier(sppasTier("Empty"))
            self.assertEqual(list(), self.__begins(res))

    # -----------------------------------------------------------------------

    def test_numbers_and_texts(self):
        """The functions on numbers do not select the tags which are not numbers."""
        for name in ("equal", "greater", "lower"):
            for prefix in ("", "not_"):
                self.assertEqual(list(), self.__indexes(self.filters.tag(**{prefix + name: 1})))
                res = SingleFilterTier([("tag", prefix + name, ["1"])]).filter_tier(self.tier)
                self.assertEqual(list(), self.__begins(res), prefix + name)

        # the other functions are still applied
        expected = self.__indexes(self.filters.tag(exact="pata"))
        self.assertGreater(len(expected), 0)
        self.assertEqual(expected, self.__indexes(self.filters.tag(exact="pata", equal=1, logic_bool="or")))
        self.assertEqual(list(), self.__indexes(self.filters.tag(exact="pata", equal=1, logic_bool="and")))

        # a boolean is not a number
        tier = sppasTier("Booleans")
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(0), sppasPoint(1))),
                               sppasLabel(sppasTag(True, tag_type="bool")))
        res = SingleFilterTier([("tag", "equal", ["1"])]).filter_tier(tier)
        self.assertEqual(list(), self.__begins(res))

    # -----------------------------------------------------------------------

    def test_booleans_and_others(self):
        """The function on booleans does not select the tags which are not booleans."""
        numbers = sppasTier("Numbers")
        numbers.create_annotation(sppasLocation(sppasInterval(sppasPoint(0), sppasPoint(1))),
                                  sppasLabel(sppasTag(1, tag_type="int")))
        for tier in (self.tier, numbers):
            for name in ("bool", "not_bool"):
                for value in ("True", "False"):
                    res = SingleFilterTier([("tag", name, [value])]).filter_tier(tier)
                    self.assertEqual(list(), self.__begins(res), (name, value))
        self.assertEqual(list(), self.__indexes(self.filters.tag(bool=True)))

        # the other functions are still applied
        self.assertEqual(self.__indexes(self.filters.tag(exact="pata")),
                         self.__indexes(self.filters.tag(exact="pata", bool=True, logic_bool="or")))

    # -----------------------------------------------------------------------

    def test_labels_without_tag(self):
        """A label without tag does not match, like an annotation without label."""
        tier = sppasTier("Untagged")
        for i, labels in enumerate(([sppasLabel(None)], [sppasLabel(None), sppasLabel(sppasTag("pa"))],
                                    [sppasLabel(sppasTag("pa"))])):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i + 1))), labels)
        for name, value in (("exact", "pa"), ("not_exact", "ta")):
            res = SingleFilterTier([("tag", name, [value])]).filter_tier(tier)
            self.assertEqual([1, 2], self.__begins(res))
            res = sppasTierFilters(tier).tag(**{name: value, "logic_bool_label": "all"})
            self.assertEqual([2], self.__begins(res.to_tier()))
        res = SingleFilterTier([("nlab", "leq", ["1"])]).filter_tier(tier)
        self.assertEqual([0, 2], self.__begins(res))

    # -----------------------------------------------------------------------

    def test_names_of_filters(self):
        """The names of the filters are the ones of the methods to be used."""
        self.assertEqual(("tag", "loc", "dur", "nlab"), SingleFilterTier.functions)
        self.assertEqual(("rel",), RelationFilterTier.functions)
        for name in SingleFilterTier.functions + RelationFilterTier.functions:
            self.assertTrue(callable(getattr(self.filters, name)))

        # a filter which does not exist is refused before any other one is applied
        for name in ("rel", "r", "cast_data"):
            with self.assertRaises(ValueError) as e:
                SingleFilterTier([("tag", "exact", ["pa"]), (name, "exact", ["pa"])]).filter_tier(self.tier)
            self.assertIn(name, str(e.exception))

    # -----------------------------------------------------------------------

    def test_invalid_regexp(self):
        with self.assertRaises(sppasValueError):
            self.filters.tag(regexp="(")

    # -----------------------------------------------------------------------

    def test_single_filter_tier_nlab(self):
        """The number of labels is compared with a number which is not truncated."""
        for name, value, expected in (("llt", "1.5", [0, 1, 6, 10]), ("lge", "1.5", [3]), ("leq", "2.0", [3])):
            res = SingleFilterTier([("nlab", name, [value])]).filter_tier(self.tier)
            self.assertEqual(expected, self.__begins(res))

    # -----------------------------------------------------------------------

    def test_filtered_set_without_values(self):
        """The annotations are combined with a set which has no values."""
        selected = sppasFilteredSet()
        selected.append(self.tier[2])
        selected.append(self.tier[3])
        res = self.filters.tag(exact="pa") & selected
        self.assertEqual([2], self.__indexes(res))
        self.assertEqual(["exact = pa"], res.get_value(self.tier[2]))
        res = self.filters.tag(exact="pa") | selected
        self.assertEqual([0, 2, 3], self.__indexes(res))
        self.assertEqual(list(), res.get_value(self.tier[3]))

    # -----------------------------------------------------------------------

    def test_single_filter_tier_labels(self):
        """The labels are the ones of the annotation, or the values of the filters."""
        filters = [("tag", "exact", ["pata"]), ("dur", "eq", ["2"])]
        res = SingleFilterTier(filters, annot_format=False).filter_tier(self.tier)
        self.assertEqual(["pata"], [label.get_best().get_content() for label in res[0].get_labels()])
        res = SingleFilterTier(filters, annot_format=True).filter_tier(self.tier)
        self.assertEqual({"exact = pata", "eq = 2.0"},
                         set([label.get_best().get_content() for label in res[0].get_labels()]))

        # a function which is prefixed with not_ is also a value
        res = SingleFilterTier([("tag", "not_startswith", ["p"])], annot_format=True).filter_tier(self.tier)
        self.assertEqual([3, 6], self.__begins(res))
        for ann in res:
            self.assertEqual("not_startswith = p", ann.get_best_tag().get_content())

    # -----------------------------------------------------------------------

    def test_single_filter_tier_errors(self):
        with self.assertRaises(ValueError):
            SingleFilterTier([("rel", "equals", ["1"])]).filter_tier(self.tier)
        with self.assertRaises(ValueError) as e:
            SingleFilterTier([("tag", "exact", [])]).filter_tier(self.tier)
        self.assertIn("filter tag", str(e.exception))
        with self.assertRaises(KeyError):
            SingleFilterTier([("tag", "eq", ["pa"])]).filter_tier(self.tier)

        # no filter, or two filters without any common annotation
        self.assertIsNone(SingleFilterTier(list()).filter_tier(self.tier))
        filters = [("tag", "exact", ["pa"]), ("tag", "exact", ["Ta"])]
        self.assertEqual(list(), self.__begins(SingleFilterTier(filters).filter_tier(self.tier)))

# ---------------------------------------------------------------------------


class TestFilterRelationTier(unittest.TestCase):
    """Test relations.

    Example:
    ========

        tier1:      0-----------3-------5-------7-------9---10---11
        tier2:      0---1---2---3-------5-----------8------------11

    Relations:
    ----------

    tier1                     tier2
    interval    relation      interval

    [0,3]       started by    [0,1]
    [0,3]       contains      [1,2]
    [0,3]       finished by   [2,3]
    [0,3]       meets         [3,5]
    [0,3]       before        [5,8], [8,11]

    [3,5]       after         [0,1], [1,2]
    [3,5]       met by        [2,3]
    [3,5]       equals        [3,5]
    [3,5]       meets         [5,8]
    [3,5]       before        [8,11]

    [5,7]       after         [0,1], [1,2], [2,3]
    [5,7]       met by        [3,5]
    [5,7]       starts        [5,8]
    [5,7]       before        [8,11]

    [7,9]       after         [0,1], [1,2], [2,3], [3,5]
    [7,9]       overlapped by [5,8]
    [7,9]       overlaps      [8,11]

    [9,10]      after         [0,1], [1,2], [2,3], [3,5], [5,8]
    [9,10]      during        [8,11]

    [10,11]     after         [0,1], [1,2], [2,3], [3,5], [5,8]
    [10,11]     finishes      [8,11]

    """

    def setUp(self):
        self.tier = sppasTier("Tier")
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(0), sppasPoint(3))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(3), sppasPoint(5))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(5), sppasPoint(7))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(7), sppasPoint(9))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(9), sppasPoint(10))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(10), sppasPoint(11))))

        self.rtier = sppasTier("RelationTier")
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(0), sppasPoint(1))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(1), sppasPoint(2))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(2), sppasPoint(3))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(3), sppasPoint(5))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(5), sppasPoint(8))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(8), sppasPoint(11))))

    def test_one_relation(self):

        f = sppasTierFilters(self.tier)

        # 'equals': [3,5]
        res = f.rel(self.rtier, "equals")
        self.assertEqual(1, len(res))
        ann = [a for a in res][0]
        self.assertEqual(self.tier[1], ann)
        values = res.get_value(ann)
        self.assertEqual(1, len(values))
        self.assertEqual("equals", values[0])

        # 'contains': [0,3]
        res = f.rel(self.rtier, "contains")
        self.assertEqual(1, len(res))
        ann = [a for a in res][0]
        self.assertEqual(self.tier[0], ann)
        values = res.get_value(ann)
        self.assertEqual(1, len(values))
        self.assertEqual("contains", values[0])

        # 'during': [9,10]
        res = f.rel(self.rtier, "during")
        self.assertEqual(1, len(res))
        ann = [a for a in res][0]
        self.assertEqual(self.tier[4], ann)
        values = res.get_value(ann)
        self.assertEqual(1, len(values))
        self.assertEqual("during", values[0])

        # 'starts': [5,7]
        res = f.rel(self.rtier, "starts")
        self.assertEqual(1, len(res))
        ann = [a for a in res][0]
        self.assertEqual(self.tier[2], ann)
        values = res.get_value(ann)
        self.assertEqual(1, len(values))
        self.assertEqual("starts", values[0])

        # 'startedby': [0,3]
        res = f.rel(self.rtier, "startedby")
        self.assertEqual(1, len(res))
        ann = [a for a in res][0]
        self.assertEqual(self.tier[0], ann)
        values = res.get_value(ann)
        self.assertEqual(1, len(values))
        self.assertEqual("startedby", values[0])

        # 'finishedby': [0,3]
        res = f.rel(self.rtier, "finishedby")
        self.assertEqual(1, len(res))
        ann = [a for a in res][0]
        self.assertEqual(self.tier[0], ann)
        values = res.get_value(ann)
        self.assertEqual(1, len(values))
        self.assertEqual("finishedby", values[0])

        # 'finishes': [10,11]
        res = f.rel(self.rtier, "finishes")
        self.assertEqual(1, len(res))
        ann = [a for a in res][0]
        self.assertEqual(self.tier[5], ann)
        values = res.get_value(ann)
        self.assertEqual(1, len(values))
        self.assertEqual("finishes", values[0])

        # 'meets': [0,3]; [3,5]
        res = f.rel(self.rtier, "meets")
        self.assertEqual(2, len(res))
        self.assertTrue(self.tier[0] in res)
        self.assertTrue(self.tier[1] in res)
        values = res.get_value(self.tier[0])
        self.assertEqual(1, len(values))
        self.assertEqual("meets", values[0])
        values = res.get_value(self.tier[1])
        self.assertEqual(1, len(values))
        self.assertEqual("meets", values[0])

        # 'metby': [3,5]; [5,7]
        res = f.rel(self.rtier, "metby")
        self.assertEqual(2, len(res))
        self.assertTrue(self.tier[1] in res)
        self.assertTrue(self.tier[2] in res)
        values = res.get_value(self.tier[1])
        self.assertEqual(1, len(values))
        self.assertEqual("metby", values[0])
        values = res.get_value(self.tier[2])
        self.assertEqual(1, len(values))
        self.assertEqual("metby", values[0])

        # 'overlaps': [7,9]
        res = f.rel(self.rtier, "overlaps")
        self.assertEqual(1, len(res))
        ann = [a for a in res][0]
        self.assertEqual(self.tier[3], ann)
        values = res.get_value(ann)
        self.assertEqual(1, len(values))
        self.assertEqual("overlaps", values[0])

        # 'overlappedby': [7,9]
        res = f.rel(self.rtier, "overlappedby")
        self.assertEqual(1, len(res))
        ann = [a for a in res][0]
        self.assertEqual(self.tier[3], ann)
        values = res.get_value(ann)
        self.assertEqual(1, len(values))
        self.assertEqual("overlappedby", values[0])

        # 'after': all except the first interval
        res = f.rel(self.rtier, "after")
        self.assertEqual(5, len(res))
        self.assertFalse(self.tier[0] in res)
        self.assertTrue(self.tier[1] in res)
        self.assertTrue(self.tier[2] in res)
        self.assertTrue(self.tier[3] in res)
        self.assertTrue(self.tier[4] in res)
        self.assertTrue(self.tier[5] in res)

        # 'before': [0,3], [3,5], [5,7]
        res = f.rel(self.rtier, "before")
        self.assertEqual(3, len(res))
        self.assertTrue(self.tier[0] in res)
        self.assertTrue(self.tier[1] in res)
        self.assertTrue(self.tier[2] in res)
        self.assertFalse(self.tier[3] in res)
        self.assertFalse(self.tier[4] in res)
        self.assertFalse(self.tier[5] in res)

        # 'before_equal': [0,3]
        res = f.rel(self.rtier, "before_equal")
        self.assertEqual(1, len(res))
        self.assertTrue(self.tier[0] in res)

        # 'before_greater':
        res = f.rel(self.rtier, "before_greater")
        self.assertEqual(0, len(res))

        # before_lower: [3,5], [5,7]
        res = f.rel(self.rtier, "before_lower")
        self.assertEqual(2, len(res))
        self.assertTrue(self.tier[1] in res)
        self.assertTrue(self.tier[2] in res)

        with self.assertRaises(KeyError):
            f.rel(self.rtier, "relation")

    # -----------------------------------------------------------------------

    def test_several_relations(self):

        f = sppasTierFilters(self.tier)
        res = f.rel(self.rtier, "overlaps", "overlappedby")
        self.assertEqual(1, len(res))
        ann = [a for a in res][0]
        self.assertEqual(self.tier[3], ann)
        values = res.get_value(ann)
        self.assertTrue(2, len(values))
        self.assertTrue("overlaps" in values)
        self.assertTrue("overlappedby" in values)

        f = sppasTierFilters(self.tier)
        res = f.rel(self.rtier, "overlaps", "overlappedby", overlap_min=1, overlapped_min=1)
        self.assertEqual(1, len(res))
        values = res.get_value(ann)
        self.assertTrue(2, len(values))

        f = sppasTierFilters(self.tier)
        res = f.rel(self.rtier, "overlaps", "overlappedby", overlap_min=2, overlapped_min=2)
        self.assertEqual(0, len(res))

        f = sppasTierFilters(self.tier)
        res = f.rel(self.rtier, "overlaps", "overlappedby",
                    overlap_min=50, overlapped_min=50, percent=True)
        self.assertEqual(1, len(res))

        # Add tests with after/before for a better testing of options and results
        # after/before: max_delay
        self.assertEqual([self.tier[0], self.tier[2]], list(f.rel(self.rtier, "before", max_delay=3)))
        self.assertEqual(0, len(f.rel(self.rtier, "before", max_delay=1)))
        self.assertEqual(5, len(f.rel(self.rtier, "after", max_delay=3)))
        self.assertEqual([self.tier[1], self.tier[4]], list(f.rel(self.rtier, "after", max_delay=2)))

    # -----------------------------------------------------------------------

    def test_not_relation(self):
        """The annotations without the relation with any of the other tier."""
        f = sppasTierFilters(self.tier)
        self.assertEqual([self.tier[1]], list(f.rel(self.rtier, "equals")))
        res = f.rel(self.rtier, "not_equals")
        self.assertEqual([self.tier[i] for i in (0, 2, 3, 4, 5)], list(res))
        self.assertEqual(["not_equals"], res.get_value(self.tier[0]))

        # any of the relations
        res = f.rel(self.rtier, "equals", "not_equals")
        self.assertEqual(len(self.tier), len(res))
        self.assertEqual(["equals"], res.get_value(self.tier[1]))

        # nothing is in relation with an empty tier
        self.assertEqual(0, len(f.rel(sppasTier("Empty"), "equals")))
        self.assertEqual(len(self.tier), len(f.rel(sppasTier("Empty"), "not_equals")))
        with self.assertRaises(KeyError):
            f.rel(self.rtier, "not_unknown")

        res = RelationFilterTier((["not_equals"], []), annot_format=True).filter_tier(self.tier, self.rtier)
        self.assertEqual(5, len(res))
        self.assertEqual("not_equals", res[0].get_best_tag().get_content())

    # -----------------------------------------------------------------------

    def test_relations_order(self):
        """The names of the relations are in the order they were asked."""
        f = sppasTierFilters(self.tier)
        names = ["before", "contains", "finishedby", "meets", "startedby", "not_equals"]
        for asked in (names, names[::-1]):
            res = f.rel(self.rtier, *asked)
            self.assertEqual(asked, res.get_value(self.tier[0]))
            res = RelationFilterTier((asked, []), annot_format=True).filter_tier(self.tier, self.rtier)
            self.assertEqual(asked, [label.get_best().get_content() for label in res[0].get_labels()])

        # a relation which is asked twice is given once
        res = f.rel(self.rtier, "before", "before")
        self.assertEqual(["before"], res.get_value(self.tier[0]))

    # -----------------------------------------------------------------------

    def test_max_delay(self):
        """The delay is an option of all the relations before and after."""
        f = sppasTierFilters(self.tier)
        for name, delay, expected in (
                ("before_equal", 3, [0]), ("before_equal", 2, []),
                ("before_lower", 2, [2]), ("before_lower", 4, [1, 2]),
                ("before_greater", 9, []),
                ("after_equal", 3, [3]), ("after_equal", 2, []),
                ("after_greater", 2, [1]), ("after_greater", 3, [1, 2]),
                ("after_lower", 2, [4]), ("after_lower", 3, [4, 5])):
            res = f.rel(self.rtier, name, max_delay=delay)
            self.assertEqual([self.tier[i] for i in expected], list(res), (name, delay))

        # with the option of another relation
        res = f.rel(self.rtier, "before_equal", "overlaps", max_delay=3, overlap_min=1)
        self.assertEqual([self.tier[0], self.tier[3]], list(res))

    # -----------------------------------------------------------------------

    def test_options_of_relations(self):
        """Each relation can have its own options."""
        f = sppasTierFilters(self.tier)
        for before, after, expected in ((1, 2, [1, 4]), (3, 1, [0, 2]), (3, 2, [0, 1, 2, 4])):
            res = f.rel(self.rtier, ("before", {"max_delay": before}), ("after", {"max_delay": after}))
            self.assertEqual([self.tier[i] for i in expected], list(res), (before, after))

        # a percentage for a relation, and a duration for the other one
        for overlap, overlapped, expected in ((50, 1, ["overlaps", "overlappedby"]), (51, 1, ["overlappedby"]),
                                              (50, 2, ["overlaps"])):
            res = f.rel(self.rtier, ("overlaps", {"overlap_min": overlap, "percent": True}),
                        ("overlappedby", {"overlapped_min": overlapped}))
            self.assertEqual(expected, res.get_value(self.tier[3]), (overlap, overlapped))

        # the options which are not given with a relation are the ones of all of them
        res = f.rel(self.rtier, "before", ("after", {"max_delay": 2}), max_delay=1)
        self.assertEqual([self.tier[1], self.tier[4]], list(res))
        res = f.rel(self.rtier, ("before", dict()), max_delay=3)
        self.assertEqual([self.tier[0], self.tier[2]], list(res))

        # a relation prefixed with "not_"
        res = f.rel(self.rtier, ("not_before", {"max_delay": 3}))
        self.assertEqual([self.tier[i] for i in (1, 3, 4, 5)], list(res))
        with self.assertRaises(KeyError):
            f.rel(self.rtier, ("unknown", {"max_delay": 3}))

    # -----------------------------------------------------------------------

    def test_combined_relations(self):
        f = sppasTierFilters(self.tier)
        res1 = f.rel(self.rtier, "overlaps", "overlappedby")
        res2 = f.rel(self.rtier, "overlaps") | f.rel(self.rtier, "overlappedby")
        self.assertEqual(res1, res2)

# ---------------------------------------------------------------------------


class TestFilterTier(unittest.TestCase):
    """Test filters on a single tier."""

    def setUp(self):
        parser = sppasTrsRW(os.path.join(DATA, "grenelle.antx"))
        self.trs = parser.read(heuristic=False)

        self.tier = sppasTier("Tier")
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(0), sppasPoint(3))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(3), sppasPoint(5))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(5), sppasPoint(7))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(7), sppasPoint(9))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(9), sppasPoint(10))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(10), sppasPoint(11))))

        self.rtier = sppasTier("RelationTier")
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(0), sppasPoint(1))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(1), sppasPoint(2))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(2), sppasPoint(3))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(3), sppasPoint(5))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(5), sppasPoint(8))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(8), sppasPoint(11))))

    # -----------------------------------------------------------------------

    def test_tag(self):
        """Test tag is matching str."""
        tier = self.trs.find('P-Phonemes')

        f = sppasTierFilters(tier)
        l = f.tag(exact=u("l"))
        not_l = f.tag(not_exact=u('l'))

        ft = SingleFilterTier([("tag", "exact", ["l"])], match_all=True, annot_format=False)
        nft = SingleFilterTier([("tag", "not_exact", ["l"])], match_all=True, annot_format=False)
        self.assertEqual(len(ft.filter_tier(tier)), len(l))
        self.assertEqual(len(nft.filter_tier(tier)), len(not_l))

    # -----------------------------------------------------------------------

    def test_rel(self):
        tier = self.trs.find('P-Phonemes')
        tier_y = self.trs.find('P-Phonemes')

        ft = RelationFilterTier((["overlaps"], []), annot_format=False)
        self.assertEqual(len(ft.filter_tier(tier, tier_y)), 0)

        ft = RelationFilterTier((["equals"], []), annot_format=False)
        self.assertEqual(len(ft.filter_tier(tier, tier_y)), len(tier))

        # tier_y = self.trs.find('P-Syllables')
        # ft = RelationFilterTier((["starts"], []), annot_format=False)
        # self.assertEqual(len(ft.filter_tier(tier, tier_y)), len(tier_y))

# ---------------------------------------------------------------------------


class TestRelationFilterTier(unittest.TestCase):

    def setUp(self):
        parser = sppasTrsRW(os.path.join(DATA, "relfit.xra"))
        self.trs = parser.read(heuristic=False)

        self.tier = sppasTier("Tier")
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(0), sppasPoint(3))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(3), sppasPoint(5))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(5), sppasPoint(7))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(7), sppasPoint(9))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(9), sppasPoint(10))))
        self.tier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(10), sppasPoint(11))))

        self.rtier = sppasTier("RelationTier")
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(0), sppasPoint(1))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(1), sppasPoint(2))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(2), sppasPoint(3))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(3), sppasPoint(5))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(5), sppasPoint(8))))
        self.rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(8), sppasPoint(11))))

    # -----------------------------------------------------------------------

    def test_options_of_relations(self):
        """Each relation is filtered with its own options."""
        relations = [("before", {"max_delay": 1}), ("after", {"max_delay": 2})]
        res = RelationFilterTier((relations, []), annot_format=True).filter_tier(self.tier, self.rtier)
        self.assertEqual([3, 9], [ann.get_lowest_localization().get_midpoint() for ann in res])
        self.assertEqual(["after", "after"], [ann.get_best_tag().get_content() for ann in res])

    # -----------------------------------------------------------------------

    def test_names_and_labels(self):
        """The name of the tier is the given one.

        The labels are the ones of the annotations by default.

        """
        tier = sppasTier("Words")
        for begin, end in ((0, 3), (3, 5)):
            tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))),
                                   sppasLabel(sppasTag("w{:d}".format(begin))))
        for fit in (True, False):
            ft = RelationFilterTier((["equals"], []), fit=fit)
            res = ft.filter_tier(tier, self.rtier)
            self.assertEqual("Filtered", res.get_name())
            self.assertEqual(["w3"], [ann.get_best_tag().get_content() for ann in res])
            self.assertEqual("Result", ft.filter_tier(tier, self.rtier, "Result").get_name())
        res = SingleFilterTier([("dur", "eq", ["2"])]).filter_tier(tier)
        self.assertEqual(["w3"], [ann.get_best_tag().get_content() for ann in res])

    # -----------------------------------------------------------------------

    def test_options_of_all_relations(self):
        """The options of the list are the ones of all the relations."""
        for options, expected in (([], [0, 3, 5]), ([("max_delay", 3)], [0, 5]), ([("max_delay", 1)], [])):
            res = RelationFilterTier((["before"], options)).filter_tier(self.tier, self.rtier)
            self.assertEqual(expected, [ann.get_lowest_localization().get_midpoint() for ann in res])
        for overlap, overlapped, expected in ((1, 1, ["overlaps", "overlappedby"]), (2, 1, ["overlappedby"]),
                                              (1, 2, ["overlaps"])):
            options = [("overlap_min", overlap), ("overlapped_min", overlapped)]
            ft = RelationFilterTier((["overlaps", "overlappedby"], options), annot_format=True)
            res = ft.filter_tier(self.tier, self.rtier)
            self.assertEqual([expected], [[label.get_best().get_content() for label in ann.get_labels()]
                                          for ann in res])

    # -----------------------------------------------------------------------

    def test_fit1(self):
        ft = RelationFilterTier((["overlappedby"], []), fit=False)
        # [7,9] is overlapped by [5,8] => result is [7,9]
        res1 = ft.filter_tier(self.tier, self.rtier)
        self.assertEqual(1, len(res1))
        self.assertEqual(7, res1[0].get_lowest_localization())
        self.assertEqual(9, res1[0].get_highest_localization())

        ft = RelationFilterTier((["overlappedby"], []), fit=True)
        # [7,9] is overlapped by [5,8] => result is [7,8] and [8,9]
        res2 = ft.filter_tier(self.tier, self.rtier)
        self.assertEqual(2, len(res2))
        self.assertEqual(7, res2[0].get_lowest_localization())
        self.assertEqual(8, res2[0].get_highest_localization())
        self.assertEqual(8, res2[1].get_lowest_localization())
        self.assertEqual(9, res2[1].get_highest_localization())

        rtier = sppasTier("RelationTier")
        rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(3), sppasPoint(5))))
        rtier.create_annotation(sppasLocation(
            sppasInterval(sppasPoint(5), sppasPoint(8))))
        res3 = ft.filter_tier(self.tier, rtier)
        self.assertEqual(1, len(res3))
        self.assertEqual(7, res3[0].get_lowest_localization())
        self.assertEqual(8, res3[0].get_highest_localization())

    # -----------------------------------------------------------------------

    def test_fit2(self):
        # a test with data of the real life
        stier = self.trs.find("Sourire")
        ttier = self.trs.find("Transitions")

        relations = ["equals", "overlaps", "overlappedby", "starts", "startedby", "finishes", "finishedby",
                     "contains", "during"]
        ft1 = RelationFilterTier((relations, [("overlap_min", 0.04)]), annot_format=True, fit=False)
        res1 = ft1.filter_tier(stier, ttier)
        self.assertEqual(15, len(res1))

        ft2 = RelationFilterTier((relations, [("overlap_min", 0.04)]), fit=True)
        res2 = ft2.filter_tier(stier, ttier)
        self.assertEqual(15, len(res2))
        # for ann in res2:
        #    print(ann)

        fit_tier = stier.fit(ttier)
        self.assertEqual(15, len(fit_tier))
