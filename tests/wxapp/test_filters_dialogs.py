# -*- coding: UTF-8 -*-
"""
:filename: tests.wxapp.test_filters_dialogs.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test what the dialogs of the filters are asking for.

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

import os
import shutil
import unittest

from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTranscription
from sppas.src.utils.fileutils import sppasFileUtils
from sppas.src.wkps import FileRoot
from sppas.src.wkps import sppasCatReference
from sppas.src.wkps import sppasRefAttribute
from sppas.src.wkps import sppasWorkspace
from sppas.ui.wxapp.page_analyze.datalist.trsrisepanel import TrsSummaryPanel
from sppas.ui.wxapp.page_analyze.filters.durfilter import sppasDurFilterDialog
from sppas.ui.wxapp.page_analyze.filters.locfilter import sppasLocFloatPanel
from sppas.ui.wxapp.page_analyze.filters.locfilter import sppasLocIntegerPanel
from sppas.ui.wxapp.page_analyze.filters.nlabfilter import sppasLabelNumberFilterDialog
from sppas.ui.wxapp.page_analyze.filters.relation import ALLEN_RELATIONS
from sppas.ui.wxapp.page_analyze.filters.relation import AllensRelationsTable
from sppas.ui.wxapp.page_files.associate import AssociatePanel
from sppas.ui.wxapp.page_files.associate import sppasRefAttributeFilterDialog
from sppas.ui.wxapp.page_files.associate import sppasStringFilterDialog
from sppas.ui.wxapp.panel_shared.tagchoice import sppasTagBooleanPanel
from sppas.ui.wxapp.panel_shared.tagchoice import sppasTagFloatPanel
from sppas.ui.wxapp.panel_shared.tagchoice import sppasTagIntegerPanel
from sppas.ui.wxapp.panel_shared.tagchoice import sppasTagStringPanel
from sppas.ui.wxapp.panel_shared.tagchoice import sppasTagStringsPanel

# ---------------------------------------------------------------------------

TEMP = sppasFileUtils().set_random()

# ---------------------------------------------------------------------------


class Control:
    """A control of a dialog, with what the user selected or entered."""

    def __init__(self, value, selection=0):
        self.__value = value
        self.__selection = selection

    def GetValue(self):
        return self.__value

    def GetStringSelection(self):
        return self.__value

    def GetSelection(self):
        return self.__selection

# ---------------------------------------------------------------------------


class Dialog:
    """The controls of a dialog, without any window."""

    def __init__(self, choices, index, case_sensitive):
        self.choices = choices
        self.radiobox = Control(choices[index][0], index)
        self.checkbox = Control(case_sensitive)
        self.text = Control("ab")
        self.text_ident = Control("name")
        self.text_value = Control("ab")

    def FindWindow(self, name):
        windows = {"radio_functions": self.radiobox, "check_case": self.checkbox, "text_entry": self.text}
        return windows[name]

# ---------------------------------------------------------------------------


class TestFunctionNames(unittest.TestCase):
    """Test the name of the function given by each dialog."""

    FUNCTIONS = ("exact", "contains", "startswith", "endswith")

    def __names(self, dialog, choices, case_sensitive):
        """Return the name of the function of each of the choices on a string."""
        names = list()
        for index in range(10):
            data = dialog.get_data(Dialog(choices, index, case_sensitive))
            names.append(data[-2])
        return names

    # -----------------------------------------------------------------------

    def test_names(self):
        """Each choice beginning with "not" gives a function prefixed with not_."""
        case_sensitive = list(self.FUNCTIONS) + ["regexp"]
        case_sensitive += ["not_" + name for name in case_sensitive]
        case_insensitive = ["i" + name for name in self.FUNCTIONS] + ["regexp"]
        case_insensitive += ["not_" + name for name in case_insensitive]

        for dialog, choices in ((sppasStringFilterDialog, sppasStringFilterDialog.choices),
                                (sppasRefAttributeFilterDialog, sppasRefAttributeFilterDialog.choices),
                                (sppasTagStringPanel, sppasTagStringPanel.choices),
                                (sppasTagStringsPanel, sppasTagStringPanel.choices)):
            with self.subTest(dialog=dialog.__name__):
                self.assertEqual(case_sensitive, self.__names(dialog, choices, True))
                self.assertEqual(case_insensitive, self.__names(dialog, choices, False))

    # -----------------------------------------------------------------------

    def test_attribute_numbers(self):
        """The functions on numbers are not prefixed."""
        choices = sppasRefAttributeFilterDialog.choices
        for index in range(10, len(choices)):
            data = sppasRefAttributeFilterDialog.get_data(Dialog(choices, index, False))
            self.assertEqual((choices[index][1], "name:ab"), data)

# ---------------------------------------------------------------------------


class RelationsTable:
    """The table of the relations, without any window."""

    def __init__(self, checked):
        self.__checked = checked
        self._optionCtrlList = list()
        for row in ALLEN_RELATIONS:
            if row[0] in checked and checked[row[0]] is not None:
                self._optionCtrlList.append(Control(checked[row[0]]))
            else:
                self._optionCtrlList.append(None)

    def IsItemChecked(self, index, col=0):
        return ALLEN_RELATIONS[index-1][0] in self.__checked

# ---------------------------------------------------------------------------


class TestRelations(unittest.TestCase):
    """Test the relations given by the dialog, with their options."""

    def test_options(self):
        """Each relation is given with its own option, if it has one."""
        table = RelationsTable({"equals": None, "before": 1., "after": 2., "overlappedby": 0.03})
        self.assertEqual((["equals", ("before", {"max_delay": 1.}), ("after", {"max_delay": 2.}),
                           ("overlappedby", {"overlapped_min": 0.03})], []),
                         AllensRelationsTable.get_selected_relations(table))

# ---------------------------------------------------------------------------


class TestFilesFilter(unittest.TestCase):
    """Test the files which are selected by the filters of the page of the files."""

    def setUp(self):
        os.makedirs(TEMP, exist_ok=True)
        self.workspace = sppasWorkspace()
        for name in ("a.wav", "b.wav", "c.wav"):
            filename = os.path.join(TEMP, name)
            with open(filename, "w", encoding="utf-8") as fp:
                fp.write("content")
            self.workspace.add_file(filename)

    # -----------------------------------------------------------------------

    def tearDown(self):
        shutil.rmtree(TEMP)

    # -----------------------------------------------------------------------

    def __names(self, *filters):
        """Return the names of the files selected by the filters."""
        panel = Dialog(sppasStringFilterDialog.choices, 0, True)
        panel._AssociatePanel__data = self.workspace
        data = AssociatePanel._AssociatePanel__process_filter(panel, filters)
        return sorted([fn.get_name() for fn in data])

    # -----------------------------------------------------------------------

    def test_several_values(self):
        """Any of the values with a function, none of them if it is prefixed with not_."""
        self.assertEqual(["a", "b"], self.__names(("name", "exact", "a, b")))
        self.assertEqual(["c"], self.__names(("name", "not_exact", "a, b")))
        self.assertEqual(["b", "c"], self.__names(("name", "not_exact", "a")))
        self.assertEqual(["c"], self.__names(("name", "not_regexp", "a, b")))

    # -----------------------------------------------------------------------

    def test_attributes(self):
        """The attributes with the same name can have different types."""
        for name, value, value_type in (("a", "20", "int"), ("b", "30", "str"), ("c", "50", "int")):
            ref = sppasCatReference("ref_" + name)
            ref.append(sppasRefAttribute("age", value, value_type))
            self.workspace.get_object(FileRoot.root(os.path.join(TEMP, name + ".wav"))).add_ref(ref)

        self.assertEqual(["a", "c"], self.__names(("att", "gt", "age:10")))
        self.assertEqual(["c"], self.__names(("att", "gt", "age:20")))
        self.assertEqual(["a"], self.__names(("att", "exact", "age:20")))
        self.assertEqual(["b", "c"], self.__names(("att", "not_exact", "age:20")))

# ---------------------------------------------------------------------------


class TiersPanel:
    """The panel of the tiers of a file, without any window."""

    def __init__(self, trs):
        self._trs = trs
        self._dirty = False
        self.added = list()

    def FindWindow(self, name):
        return self

    def add(self, tier, index):
        self.added.append(tier)

    def get_nb_checked_tier(self):
        return len([tier for tier in self._trs if tier.get_meta("private_checked") == "True"])

# ---------------------------------------------------------------------------


class TestTiersFilter(unittest.TestCase):
    """Test the tiers which are added by the filters of the page to analyze."""

    def setUp(self):
        self.trs = sppasTranscription()
        for name, tag_type in (("Texts", "str"), ("Numbers", "int")):
            tier = self.trs.create_tier(name)
            tier.set_meta("private_checked", "True")
            for i in range(3):
                tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(i), sppasPoint(i + 1))),
                                       sppasLabel(sppasTag(str(i), tag_type=tag_type)))

    # -----------------------------------------------------------------------

    def __filter(self, *filters):
        """Return the number of annotations of each tier added by the filters."""
        panel = TiersPanel(self.trs)
        nb = TrsSummaryPanel.single_filter(panel, list(filters), match_all=True)
        self.assertEqual(nb, len(panel.added))
        return [len(tier) for tier in panel.added]

    # -----------------------------------------------------------------------

    def test_without_result(self):
        """An empty tier is added if no annotation is matching."""
        no_result = ("tag", "exact", ["x"])
        self.assertEqual([0, 0], self.__filter(no_result))
        self.assertEqual([0, 0], self.__filter(no_result, no_result))

    # -----------------------------------------------------------------------

    def test_several_types(self):
        """Each checked tier is filtered, whatever the type of its tags."""
        self.assertEqual([1, 1], self.__filter(("tag", "exact", ["1"])))
        self.assertEqual([0, 1], self.__filter(("tag", "equal", ["1"])))
        self.assertEqual([0, 2], self.__filter(("tag", "greater", ["0"])))
        self.assertEqual([0, 0], self.__filter(("tag", "bool", ["True"])))

# ---------------------------------------------------------------------------


class NumberDialog:
    """The controls of a dialog to compare a number, without any window."""

    def __init__(self, index, value):
        self.radiobox = Control("", index)
        self.ctrl = Control(value)
        self.text = Control(value)

# ---------------------------------------------------------------------------


class TestDialogsOnTiers(unittest.TestCase):
    """Test the annotations which are kept with what each dialog gives."""

    def setUp(self):
        """Create tiers with intervals from 0 to 1, from 2 to 4 and from 4 to 7."""
        self.trs = sppasTranscription()
        for tag_type, contents in (("str", ("1", "b", "5")), ("int", (1, 2, 5)),
                                   ("float", (1., 2.5, 5.)), ("bool", (True, False, True))):
            tier = self.trs.create_tier(tag_type)
            tier.set_meta("private_checked", "True")
            for i, content in enumerate(contents):
                interval = sppasInterval(sppasPoint(float(2 * i)), sppasPoint(float(3 * i + 1)))
                labels = [sppasLabel(sppasTag(content, tag_type=tag_type)) for j in range(i + 1)]
                tier.create_annotation(sppasLocation(interval), labels)

    # -----------------------------------------------------------------------

    def __kept(self, dialog, index, value):
        """Return the start of the annotations which are kept in each tier.

        :param dialog: (class) The dialog or the panel which gives the filter
        :param index: (int) The rank of the choice which is selected
        :param value: (any) The value which is entered

        """
        panel = TiersPanel(self.trs)
        given = dialog.get_data(NumberDialog(index, value))
        TrsSummaryPanel.single_filter(panel, [given])
        return [[ann.get_lowest_localization().get_midpoint() for ann in tier] for tier in panel.added]

    # -----------------------------------------------------------------------

    def test_locations_and_numbers_of_labels(self):
        """They are the same ones whatever the type of the tags."""
        numbers = ([2.], [0., 4.], [4.], [0.], [2., 4.], [0., 2.])
        for dialog, value, expected in ((sppasDurFilterDialog, 2., numbers),
                                        (sppasLabelNumberFilterDialog, 2, numbers),
                                        (sppasLocFloatPanel, 4., ([4.], [0., 2.])),
                                        (sppasLocIntegerPanel, 4, ([4.], [0., 2.]))):
            for index in range(len(expected)):
                with self.subTest(dialog=dialog.__name__, index=index):
                    self.assertEqual([expected[index]] * 4, self.__kept(dialog, index, value))

    # -----------------------------------------------------------------------

    def test_numbers(self):
        """Only the tiers with numbers have annotations which are kept."""
        for dialog, value, expected in (
                (sppasTagIntegerPanel, "2", (([2.], []), ([4.], [2., 4.]), ([0.], [0.]))),
                (sppasTagFloatPanel, "2.5", (([], [2.]), ([4.], [4.]), ([0., 2.], [0.])))):
            for index in range(len(expected)):
                with self.subTest(dialog=dialog.__name__, index=index):
                    integers, floats = expected[index]
                    self.assertEqual([[], integers, floats, []], self.__kept(dialog, index, value))

    # -----------------------------------------------------------------------

    def test_booleans(self):
        """The first choice is False, and the second one is True."""
        self.assertEqual([[], [], [], [2.]], self.__kept(sppasTagBooleanPanel, 0, None))
        self.assertEqual([[], [], [], [0., 4.]], self.__kept(sppasTagBooleanPanel, 1, None))

# ---------------------------------------------------------------------------


class TestTiersRelationFilter(unittest.TestCase):
    """Test the tiers which are added with the relations of the dialog."""

    def setUp(self):
        self.trs = sppasTranscription()
        self.__create_tier("X", ((0, 1), (2, 4), (5, 6), (9, 10))).set_meta("private_checked", "True")
        self.__create_tier("Y", ((2, 4), (5.5, 7)))
        self.panel = TiersPanel(self.trs)

    # -----------------------------------------------------------------------

    def __create_tier(self, name, bounds):
        tier = self.trs.create_tier(name)
        for start, end in bounds:
            interval = sppasInterval(sppasPoint(float(start)), sppasPoint(float(end)))
            tier.create_annotation(sppasLocation(interval), sppasLabel(sppasTag(name.lower())))
        return tier

    # -----------------------------------------------------------------------

    def __filter(self, checked, **options):
        """Return the start, the end and the text of the annotations of the added tier.

        :param checked: (dict) The relations which are checked in the dialog, and their option

        """
        relations = AllensRelationsTable.get_selected_relations(RelationsTable(checked))
        nb = TrsSummaryPanel.relation_filter(self.panel, relations, "Y", **options)
        self.assertEqual(1, nb)
        return [(ann.get_lowest_localization().get_midpoint(), ann.get_highest_localization().get_midpoint(),
                 ann.get_best_tag().get_content()) for ann in self.panel.added[-1]]

    # -----------------------------------------------------------------------

    def test_relations(self):
        self.assertEqual([(2., 4., "x")], self.__filter({"equals": None}))
        self.assertEqual([(2., 4., "x"), (5., 6., "x")], self.__filter({"equals": None, "overlaps": 0.1}))
        self.assertEqual([(2., 4., "x")], self.__filter({"equals": None, "overlaps": 0.6}))
        self.assertEqual([(5., 6., "x"), (9., 10., "x")], self.__filter({"after": 3.}))
        self.assertEqual([(5., 6., "x")], self.__filter({"after": 1.5}))
        self.assertEqual(list(), self.__filter({"after": 0.5}))

    # -----------------------------------------------------------------------

    def test_every_relation(self):
        """Each relation of the dialog is a function of the filters of a tier."""
        for row in ALLEN_RELATIONS:
            with self.subTest(name=row[0]):
                self.__filter({row[0]: row[3]})

    # -----------------------------------------------------------------------

    def test_options(self):
        """The label is replaced by the relation, and the intervals fit the other tier."""
        checked = {"equals": None, "overlaps": 0.1}
        self.assertEqual([(2., 4., "equals"), (5., 6., "overlaps")], self.__filter(checked, annot_format=True))
        self.assertEqual([(2., 4., "x"), (5.5, 6., "x")],
                         self.__filter(checked, fit_option=True, out_tiername="Fitted"))
        self.assertEqual("Fitted", self.panel.added[-1].get_name())
