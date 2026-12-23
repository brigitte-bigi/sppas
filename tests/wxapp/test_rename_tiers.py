# -*- coding: UTF-8 -*-
"""
:filename: tests.wxapp.test_rename_tiers.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test the name given to the checked tiers of the page Analyze.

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

from sppas.src.anndata import sppasTranscription
from sppas.ui.wxapp.page_analyze.datalist.trsrisepanel import TrsSummaryPanel

# ---------------------------------------------------------------------------


class TiersList:
    """The list of the tiers of a file, without any window."""

    def __init__(self):
        self.updated = list()

    def update_item(self, tier):
        self.updated.append(tier.get_name())

# ---------------------------------------------------------------------------


class FilePanel:
    """The panel of a file, without any window."""

    def __init__(self, *names):
        self._trs = sppasTranscription()
        self._dirty = False
        self.tiers_list = TiersList()
        for name in names:
            self._trs.create_tier(name)

    def FindWindow(self, name):
        windows = {"tiers_listctrl": self.tiers_list}
        return windows[name]

    def check(self, *indexes):
        for i in indexes:
            self._trs[i].set_meta("private_checked", "True")

    def get_names(self):
        return [tier.get_name() for tier in self._trs]

# ---------------------------------------------------------------------------


class TestRenameTiers(unittest.TestCase):
    """Test the names given to the checked tiers of a file."""

    def test_name_of_another_tier(self):
        """A digit is appended if the name is the one of another tier."""
        panel = FilePanel("a", "b")
        panel.check(1)
        TrsSummaryPanel.rename_tier(panel, "a")
        self.assertEqual(panel.get_names(), ["a", "a(2)"])
        self.assertEqual(panel.tiers_list.updated, ["a(2)"])
        self.assertTrue(panel._dirty)

    # -----------------------------------------------------------------------

    def test_several_checked_tiers(self):
        """The digit is appended to the given name, for each tier."""
        panel = FilePanel("a", "b", "c", "d")
        panel.check(0, 1, 2)
        TrsSummaryPanel.rename_tier(panel, "x")
        self.assertEqual(panel.get_names(), ["x", "x(2)", "x(3)", "d"])

    # -----------------------------------------------------------------------

    def test_own_name(self):
        """Nothing changes if the name is the one of the tier."""
        panel = FilePanel("a", "b")
        panel.check(0)
        TrsSummaryPanel.rename_tier(panel, "a")
        self.assertEqual(panel.get_names(), ["a", "b"])
        self.assertEqual(panel.tiers_list.updated, [])
        self.assertFalse(panel._dirty)
