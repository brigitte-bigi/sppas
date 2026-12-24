# -*- coding: UTF-8 -*-
"""
:filename: tests.wxapp.test_statsview.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Test of the view of the statistics of the tiers.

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

import csv

from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.ui.wxapp.page_analyze.statsview import BaseStatPanel
from sppas.ui.wxapp.page_analyze.statsview import DetailedPanel
from sppas.ui.wxapp.page_analyze.statsview import SummaryPanel
from sppas.ui.wxapp.page_analyze.statsview import sppasStatsViewDialog
from sppas.ui.wxapp.page_analyze.statsview import writecsv

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------


class ListInMemory:
    """The list of a page, without any window.

    Like in the one of wx, the rows stay when the columns are deleted.

    """

    def __init__(self):
        self.columns = list()
        self.rows = list()

    def InsertColumn(self, index, name):
        self.columns.insert(index, name)
        for row in self.rows:
            row.insert(index, "")

    def SetColumnWidth(self, index, width):
        pass

    def DeleteAllColumns(self):
        self.columns = list()
        self.rows = [list() for row in self.rows]

    def DeleteAllItems(self):
        self.rows = list()

    def InsertItem(self, index, text):
        index = min(index, len(self.rows))
        self.rows.insert(index, [text] + [""] * (len(self.columns) - 1))
        return index

    def SetItem(self, index, column, text):
        self.rows[index][column] = text

    def Refresh(self):
        pass

# ---------------------------------------------------------------------------


class Page:
    """A page of the dialog, without any window."""

    AppendRow = BaseStatPanel.AppendRow

    def __init__(self, name):
        self.__name = name
        self.statctrl = ListInMemory()
        self.rowdata = list()
        self.cols = tuple()

    def GetName(self):
        return self.__name

    def Layout(self):
        pass

# ---------------------------------------------------------------------------


class PageSummary(Page):
    """The page with the statistics of all the tiers together."""

    ShowStats = SummaryPanel.ShowStats
    _SummaryPanel__get_ts = SummaryPanel._SummaryPanel__get_ts

    def __init__(self, name):
        super().__init__(name)
        for i in range(6):
            self.statctrl.InsertColumn(i, str(i))

# ---------------------------------------------------------------------------


class PageDetailed(Page):
    """A page with a statistic of each tier."""

    ShowStats = DetailedPanel.ShowStats

# ---------------------------------------------------------------------------


class Selection:
    """The event of an option, with what the user selected."""

    def __init__(self, index):
        self.__index = index

    def GetEventObject(self):
        return self

    def GetSelection(self):
        return self.__index

# ---------------------------------------------------------------------------


class StatsView:
    """The dialog with its pages, without any window."""

    load_data = sppasStatsViewDialog.load_data
    process_ngram = sppasStatsViewDialog._process_ngram
    process_alt = sppasStatsViewDialog._process_alt
    process_radius = sppasStatsViewDialog._process_radius
    _sppasStatsViewDialog__show_stats = sppasStatsViewDialog._sppasStatsViewDialog__show_stats

    def __init__(self, tiers):
        self.ngram = 1
        self.withradius = 0
        self.withalt = False
        self._data = dict()
        self.load_data(tiers)
        self.pages = [PageSummary("summary")]
        for name in ("occurrences", "total", "mean", "median", "stdev"):
            self.pages.append(PageDetailed(name))
        self._sppasStatsViewDialog__show_stats()

    def FindWindow(self, name):
        return self

    def GetPageCount(self):
        return len(self.pages)

    def GetPage(self, index):
        return self.pages[index]

    def Refresh(self):
        pass

    def shown(self, name):
        """Return the rows which are shown by a page."""
        for page in self.pages:
            if page.GetName() == name:
                return page.statctrl.rows

# ---------------------------------------------------------------------------


class TestStatsView(FolderTestCase):
    """Test the statistics which are shown for the tiers of some files."""

    def setUp(self):
        super().setUp()
        first = self.create_tier((("a", 1, 2), ("b", 3, 5), ("a", 6, 9)))
        second = self.create_tier((("a", 1, 2), ("c", 3, 5)))
        self.view = StatsView({"first.xra": [first], "second.xra": [second]})

    # -----------------------------------------------------------------------

    @staticmethod
    def create_tier(content):
        """Return a tier. The second tag of each label is an alternative one."""
        tier = sppasTier("Tokens")
        for text, start, end in content:
            interval = sppasInterval(sppasPoint(float(start), 0.1), sppasPoint(float(end), 0.1))
            tier.create_annotation(sppasLocation(interval),
                                   sppasLabel([sppasTag(text), sppasTag("z")], [0.8, 0.2]))
        return tier

    # -----------------------------------------------------------------------

    def test_at_first(self):
        self.assertEqual([["a", "3", "5.0", "1.6667", "1.0", "0.9428"],
                          ["b", "1", "2.0", "2.0", "2.0", "0.0"],
                          ["c", "1", "2.0", "2.0", "2.0", "0.0"]], self.view.shown("summary"))
        self.assertEqual([["a", "2", "1"], ["b", "1", "0"], ["c", "0", "1"]], self.view.shown("occurrences"))
        self.assertEqual([["a", "4.0", "1.0"], ["b", "2.0", "0"], ["c", "0", "2.0"]], self.view.shown("total"))
        self.assertEqual([["a", "2.0", "1.0"], ["b", "2.0", "0"], ["c", "0", "2.0"]], self.view.shown("mean"))
        self.assertEqual([["a", "2.0", "1.0"], ["b", "2.0", "0"], ["c", "0", "2.0"]], self.view.shown("median"))
        self.assertEqual([["a", "1.0", "0.0"], ["b", "0.0", "0"], ["c", "0", "0.0"]], self.view.shown("stdev"))
        self.assertEqual(("Tags", "first.xra:Tokens", "second.xra:Tokens"), self.view.pages[1].cols)

    # -----------------------------------------------------------------------

    def test_radius(self):
        """The choices are the midpoint only, then the radius added, then deducted."""
        for index, expected in ((1, "4.4"), (2, "3.6"), (0, "4.0")):
            with self.subTest(index=index):
                self.view.process_radius(Selection(index))
                self.assertEqual(expected, self.view.shown("total")[0][1])

    # -----------------------------------------------------------------------

    def test_ngram(self):
        self.view.process_ngram(Selection(1))
        self.assertEqual([["a b", "1", "0"], ["a c", "0", "1"], ["b a", "1", "0"]], self.view.shown("occurrences"))
        self.assertEqual(["a b", "b a", "a c"], [row[0] for row in self.view.shown("summary")])

    # -----------------------------------------------------------------------

    def test_alternative_tags(self):
        self.view.process_alt(Selection(1))
        self.assertEqual([["a", "2", "1"], ["b", "1", "0"], ["c", "0", "1"], ["z", "3", "2"]],
                         self.view.shown("occurrences"))

    # -----------------------------------------------------------------------

    def test_an_option_is_changed_then_restored(self):
        """The rows which were shown before are not shown any more."""
        expected = {page.GetName(): [list(row) for row in page.statctrl.rows] for page in self.view.pages}
        self.view.process_ngram(Selection(1))
        self.view.process_ngram(Selection(0))
        for name in expected:
            with self.subTest(name=name):
                self.assertEqual(expected[name], self.view.shown(name))

    # -----------------------------------------------------------------------

    def test_no_tier(self):
        view = StatsView(dict())
        for page in view.pages:
            self.assertEqual(list(), page.statctrl.rows)

    # -----------------------------------------------------------------------

    def test_writecsv(self):
        """What is written is read again, even with a separator or a quote in a tag."""
        rows = [("Label", "Occurrences"), ("a;b", 1), ('say "a"', 2.5)]
        filename = self.path_of("stats.csv")
        writecsv(filename, rows, separator=";", encoding="utf-8")
        with open(filename, "r", encoding="utf-8", newline="") as fd:
            self.assertEqual([["Label", "Occurrences"], ["a;b", "1"], ['say "a"', "2.5"]],
                             list(csv.reader(fd, delimiter=";")))
