# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_filters.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the service of the filters.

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

    TE1 to TE18 of the dossier of the filters, and the page which tests the service.

"""

from __future__ import annotations
import json
import re
import unittest
from html.parser import HTMLParser

from sppas.src.analysis.tierfilters import RelationFilterTier
from sppas.src.analysis.tierfilters import SingleFilterTier
from sppas.src.anndata import sppasInterval
from sppas.src.anndata import sppasLabel
from sppas.src.anndata import sppasLocation
from sppas.src.anndata import sppasPoint
from sppas.src.anndata import sppasTag
from sppas.src.anndata import sppasTier
from sppas.src.anndata.ann.annlabel import sppasTagCompare
from sppas.src.anndata.ann.annlocation import sppasDurationCompare
from sppas.src.anndata.ann.annlocation import sppasIntervalCompare
from sppas.src.anndata.ann.annlocation import sppasLocalizationCompare
from sppas.src.filters import sppasListComparator

from sppas.ui.swapp.app_test.tests_model import swappTestsModel
from sppas.ui.swapp.app_test.tests_page_filters import swappTestFiltersResponseRecipe
from sppas.ui.swapp.services.filters.filters_acceptance import swappFilterAcceptance
from sppas.ui.swapp.services.filters.filters_choices import swappFilterChoices
from sppas.ui.swapp.services.filters.filters_criterion import swappFilterCriterion
from sppas.ui.swapp.services.filters.filters_manager import swappFiltersManager
from sppas.ui.swapp.services.filters.filters_relation import swappFilterRelation
from sppas.ui.swapp.services.filters.filters_setting import swappFilterSetting
from sppas.ui.swapp.services.filters.filters_tier import FUNCTIONS
from sppas.ui.swapp.services.filters.filters_tier import LENGTH_SUFFIXES
from sppas.ui.swapp.services.filters.filters_tier import swappFilterTier

# ---------------------------------------------------------------------------

RELATIONS = ["equals", "before", "after", "meets", "metby", "overlaps", "overlappedby",
             "starts", "startedby", "finishes", "finishedby", "during", "contains"]

# ---------------------------------------------------------------------------


def intervals(name: str, *values) -> sppasTier:
    """Give a tier of intervals: the begin, the end and the tag of each one."""
    tier = sppasTier(name)
    for begin, end, content in values:
        labels = list()
        if content is not None:
            tag_type = {str: "str", int: "int", float: "float", bool: "bool"}[type(content)]
            labels.append(sppasLabel(sppasTag(content, tag_type)))
        tier.create_annotation(sppasLocation(sppasInterval(sppasPoint(begin), sppasPoint(end))), labels)
    return tier


def content_of(tier: sppasTier) -> list:
    """Give the begin, the end and the texts of the annotations of a tier."""
    return [(ann.get_lowest_localization().get_midpoint(), ann.get_highest_localization().get_midpoint(),
             [label.get_best().get_content() for label in ann.get_labels()]) for ann in tier]

# ---------------------------------------------------------------------------


class Form(HTMLParser):
    """Read the container of the service, and give what a browser sends of it."""

    def __init__(self, manager: swappFiltersManager):
        super().__init__()
        self.fields = dict()
        self.dialogs = dict()
        self.inputs = dict()
        self.labels = dict()
        self.identifiers = list()
        self.groups = dict()
        self.buttons = list()
        self.references = list()
        self.columns = list()
        self.texts = dict()
        self.__sent = self.fields
        self.__select = None
        self.__open = list()
        self.html = manager.container().serialize()
        self.feed(self.html)

    # -----------------------------------------------------------------------

    def handle_starttag(self, tag, attrs):
        given = dict(attrs)
        if tag != "input":
            self.__open.append((tag, given.get("id")))
        if "id" in given:
            self.identifiers.append(given["id"])
            self.texts[given["id"]] = ""
        for name in ("aria-labelledby", "aria-describedby", "aria-controls"):
            if name in given:
                self.references.extend(given[name].split())
        if tag == "dialog":
            self.__sent = dict()
            self.dialogs[given["id"]] = self.__sent
        elif tag == "input":
            self.inputs[given.get("id", given["name"])] = given
            if given["type"] in ("checkbox", "radio") and "checked" not in given:
                return
            self.__sent[given["name"]] = given["value"]
        elif tag == "select":
            self.inputs[given["id"]] = given
            self.__select = given["name"]
        elif tag == "option" and "selected" in given:
            self.__sent[self.__select] = given["value"]
        elif tag == "label" and "id" in given:
            self.labels[given["for"]] = given["id"]
        elif tag == "fieldset":
            self.groups[given["data-property"]] = "hidden" not in given
        elif tag == "button":
            self.buttons.append(dict(given, text=""))
        elif tag == "th" and given["scope"] == "col":
            self.columns.append("")

    # -----------------------------------------------------------------------

    def handle_data(self, data):
        for tag, identifier in self.__open:
            if identifier is not None:
                self.texts[identifier] += data.strip()
        if len(self.__open) > 0 and self.__open[-1][0] == "button":
            self.buttons[-1]["text"] += data.strip()
        if "thead" in [tag for tag, identifier in self.__open]:
            if len(data.strip()) > 0:
                self.columns[-1] += data.strip()

    # -----------------------------------------------------------------------

    def handle_endtag(self, tag):
        if tag != "input":
            self.__open.pop()

# ---------------------------------------------------------------------------


def dialog_of(name: str) -> str:
    """Give the identifier of the dialog in which a property is set."""
    for sfilter, properties in swappFilterChoices().get_filters().items():
        if name in properties:
            return "filters_dialog_" + sfilter
    return ""


def send(manager: swappFiltersManager, task: str, asked: str = "", unchecked: tuple = (), dialog: str = "",
         **given) -> bool:
    """Send the form a manager shows, once filled in, as the script does."""
    form = Form(manager)
    fields = dict(form.fields)
    fields.update(form.dialogs.get(dialog, dict()))
    fields.update(given)
    for name in unchecked:
        fields.pop(name, None)
    fields[task] = asked
    return manager.consumes(fields)


def add(manager: swappFiltersManager, name: str, comparison: str, value: str, **given) -> bool:
    """Send the dialog of a property, to add a criterion."""
    given["filters_property"] = name
    given["filters_" + name + "_comparison"] = comparison
    given["filters_" + name + "_value"] = value
    return send(manager, "filters_add", dialog=dialog_of(name), **given)


def setting_of(manager: swappFiltersManager) -> dict:
    """Give what is set, as the page carries it."""
    return json.loads(Form(manager).fields["filters_setting"])

# ---------------------------------------------------------------------------


class TestChoices(unittest.TestCase):
    """TE1 and TE2. What can be set, and what sppas has for it."""

    def setUp(self):
        self.choices = swappFilterChoices()

    # -----------------------------------------------------------------------

    def test_te1_what_can_be_set(self):
        """TE1. The properties, the comparisons, the relations and the starting values. T01"""
        filters = self.choices.get_filters()
        self.assertEqual({"tag": ("text", "integer", "float", "boolean"), "loc": ("loc_float", "loc_integer"),
                          "dur": ("duration",), "nlab": ("nb_labels",)}, filters)
        self.assertEqual([name for properties in filters.values() for name in properties],
                         list(self.choices.get_properties()))
        numbers = ["equal", "different", "greater", "lower", "greater_or_equal", "lower_or_equal"]
        for name, comparisons, start in (
                ("text", ["exact", "contains", "starts_with", "ends_with", "regexp"], ("contains", "")),
                ("integer", ["equal", "greater", "lower"], ("greater", "0")),
                ("float", ["equal", "greater", "lower"], ("equal", "0.0")),
                ("boolean", ["is"], ("is", "True")),
                ("nb_labels", numbers, ("equal", "0")),
                ("duration", numbers, ("equal", "0.000")),
                ("loc_float", ["starting_at", "ending_at"], ("ending_at", "0.000")),
                ("loc_integer", ["starting_at", "ending_at"], ("ending_at", "0"))):
            self.assertEqual(comparisons, list(self.choices.get_comparisons(name)))
            self.assertEqual(start, self.choices.get_starting_criterion(name))

        self.assertEqual(RELATIONS, list(self.choices.get_relations()))
        descriptions = [self.choices.get_description(name) for name in RELATIONS]
        self.assertEqual(13, len(set(descriptions)))
        for name in RELATIONS:
            self.assertEqual(4, len(self.choices.get_drawings(name)))
            self.assertGreater(len(self.choices.get_drawings(name)[0]), 0)
            options = list(self.choices.get_options(name))
            if name in ("before", "after"):
                self.assertEqual(["max_delay", "length"], options)
                self.assertEqual(3., float(self.choices.get_options(name)["max_delay"]))
            elif name in ("overlaps", "overlappedby"):
                self.assertEqual(["overlap_min", "percent", "length"], options)
                self.assertEqual(0.03, float(self.choices.get_options(name)["overlap_min"]))
                self.assertFalse(self.choices.get_options(name)["percent"])
            elif name in ("meets", "metby"):
                self.assertEqual(["length"], options)
            else:
                self.assertEqual([], options)

    # -----------------------------------------------------------------------

    def test_te1_a_new_setting(self):
        """TE1. A new setting has the starting values, and no criterion. T01"""
        for system, relations in (("single", []), ("relation", ["equals"])):
            setting = swappFilterSetting(system)
            self.assertEqual("Filtered", setting.tiername)
            self.assertFalse(setting.annot_format)
            self.assertFalse(setting.fit)
            self.assertEqual([], setting.get_criteria())
            self.assertEqual(relations, [relation.name for relation in setting.get_relations()])
        with self.assertRaises(ValueError):
            swappFilterSetting("unknown")

    # -----------------------------------------------------------------------

    def test_te2_sppas_has_every_function(self):
        """TE2. sppas has the function of each comparison, and of each relation. [401] to [404], [406], [409], [413]"""
        comparators = {"tag": sppasTagCompare(), "nlab": sppasListComparator(),
                       "dur": sppasDurationCompare(), "loc": sppasLocalizationCompare()}
        for name in self.choices.get_properties():
            sfilter, functions = FUNCTIONS[name]
            self.assertEqual(list(self.choices.get_comparisons(name)), list(functions))
            for comparison in functions:
                self.assertIn(functions[comparison], comparators[sfilter].get_function_names())
                if name == "text" and comparison != "regexp":
                    self.assertIn("i" + functions[comparison], comparators[sfilter].get_function_names())

        self.assertEqual(list(self.choices.get_lengths()), list(LENGTH_SUFFIXES))
        names = sppasIntervalCompare().get_function_names()
        for name in RELATIONS:
            self.assertIn(name, names)
            if "length" in self.choices.get_options(name):
                for length in LENGTH_SUFFIXES:
                    self.assertIn(name + LENGTH_SUFFIXES[length], names)

    # -----------------------------------------------------------------------

    def test_te2_every_criterion_is_applied(self):
        """TE2. sppas applies every criterion, negated or not, and every relation with every length."""
        tier = intervals("X", (0., 1., "a"), (2., 3., "b"))
        values = {"text": "a", "integer": "1", "float": "1.5", "boolean": "True", "nb_labels": "1",
                  "duration": "1", "loc_float": "1.5", "loc_integer": "1"}
        for name in self.choices.get_properties():
            for comparison in self.choices.get_comparisons(name):
                for negated in (False, True):
                    for case_sensitive in (False, True):
                        setting = swappFilterSetting("single")
                        setting.add_criterion(swappFilterCriterion(name, comparison, [values[name]], negated,
                                                                   case_sensitive))
                        self.assertIsInstance(swappFilterTier(setting).filter_tier(tier), sppasTier)
        for name in RELATIONS:
            for length in self.choices.get_lengths():
                setting = swappFilterSetting("relation")
                setting.choose_relation(swappFilterRelation(name, {"length": length}))
                self.assertIsInstance(swappFilterTier(setting).filter_tier(tier, tier), sppasTier)

# ---------------------------------------------------------------------------


class TestAcceptance(unittest.TestCase):
    """TE3. Which values can be used."""

    def setUp(self):
        self.acceptance = swappFilterAcceptance()

    # -----------------------------------------------------------------------

    def test_te3_criteria(self):
        """TE3. What can't be used is refused, and why is said. [416]"""
        for name, comparison, values, expected in (
                ("text", "exact", ["a"], True),
                ("text", "exact", ["a", "b"], True),
                ("text", "exact", [""], False),
                ("text", "exact", ["a", ""], False),
                ("text", "exact", [], False),
                ("text", "regexp", ["^a,b$"], True),
                ("text", "regexp", ["(a"], False),
                ("text", "regexp", [""], False),
                ("text", "regexp", ["a", "b"], False),
                ("text", "unknown", ["a"], False),
                ("unknown", "exact", ["a"], False),
                ("integer", "equal", ["-1"], True),
                ("integer", "equal", ["1.5"], False),
                ("integer", "equal", ["1", "2"], False),
                ("float", "equal", ["-1.5"], True),
                ("float", "equal", ["one"], False),
                ("float", "equal", ["nan"], False),
                ("boolean", "is", ["False"], True),
                ("boolean", "is", ["maybe"], False),
                ("nb_labels", "equal", ["0"], True),
                ("nb_labels", "equal", ["1.5"], False),
                ("nb_labels", "equal", ["-1"], False),
                ("duration", "greater", ["0.5"], True),
                ("duration", "greater", ["-0.5"], False),
                ("duration", "greater", ["inf"], False),
                ("loc_float", "ending_at", ["2.5"], True),
                ("loc_float", "ending_at", [""], False),
                ("loc_integer", "ending_at", ["2"], True),
                ("loc_integer", "ending_at", ["2.5"], False),
                ("loc_integer", "ending_at", ["-2"], False)):
            criterion = swappFilterCriterion(name, comparison, values)
            self.assertEqual(expected, self.acceptance.accepts(criterion), (name, comparison, values))
            if name != "unknown":
                self.assertGreater(len(self.acceptance.what_is_expected(criterion)), 0)

    # -----------------------------------------------------------------------

    def test_te3_relations(self):
        """TE3. A delay and an overlap are refused too. [416]"""
        for name, options, expected in (
                ("equals", {}, True),
                ("unknown", {}, False),
                ("before", {}, True),
                ("before", {"max_delay": "0.5", "length": "longer"}, True),
                ("before", {"max_delay": "-1"}, False),
                ("before", {"max_delay": ""}, False),
                ("before", {"length": "unknown"}, False),
                ("overlaps", {"overlap_min": "101"}, True),
                ("overlaps", {"overlap_min": "100", "percent": True}, True),
                ("overlaps", {"overlap_min": "101", "percent": True}, False),
                ("overlappedby", {"overlap_min": "a lot"}, False)):
            relation = swappFilterRelation(name, options)
            self.assertEqual(expected, self.acceptance.accepts(relation), (name, options))
        self.assertIn("100", self.acceptance.what_is_expected(swappFilterRelation("overlaps", {"percent": True})))
        self.assertNotIn("100", self.acceptance.what_is_expected(swappFilterRelation("overlaps")))
        self.assertGreater(len(self.acceptance.what_is_expected(swappFilterRelation("before"))), 0)

# ---------------------------------------------------------------------------


class TestCriteria(unittest.TestCase):
    """TE4 to TE6. The criteria, as the page adds and removes them."""

    def setUp(self):
        self.manager = swappFiltersManager("main", "single")

    # -----------------------------------------------------------------------

    def test_te4_several_texts(self):
        """TE4. The texts are separated at the commas, but not a regular expression. [414]"""
        self.assertTrue(add(self.manager, "text", "exact", "  a   b , c,d "))
        self.assertTrue(add(self.manager, "text", "not_regexp", "^a, {1,2}b$"))
        criteria = setting_of(self.manager)["criteria"]
        self.assertEqual(["a b", "c", "d"], criteria[0]["values"])
        self.assertFalse(criteria[0]["negated"])
        self.assertEqual("regexp", criteria[1]["comparison"])
        self.assertEqual(["^a, {1,2}b$"], criteria[1]["values"])
        self.assertTrue(criteria[1]["negated"])

    # -----------------------------------------------------------------------

    def test_te4_case_and_negation(self):
        """TE4. Case and negation are the ones of the boxes. [401], [413]"""
        add(self.manager, "text", "exact", "a", unchecked=("filters_text_case_sensitive",))
        add(self.manager, "loc_float", "ending_at", "1", filters_loc_float_negated="True")
        criteria = setting_of(self.manager)["criteria"]
        self.assertFalse(criteria[0]["case_sensitive"])
        self.assertTrue(criteria[1]["negated"])

    # -----------------------------------------------------------------------

    def test_te4_nothing_to_negate(self):
        """TE4. The contrary of each choice is a choice too: there is no switch. [413]"""
        inputs = Form(self.manager).inputs
        self.assertEqual(["filters_integer_negated", "filters_float_negated", "filters_loc_float_negated",
                          "filters_loc_integer_negated"], [name for name in inputs if name.endswith("_negated")])
        for name, comparison, value in (("duration", "equal", "1"), ("nb_labels", "equal", "1"),
                                        ("boolean", "is", "True")):
            add(self.manager, name, comparison, value, **{"filters_" + name + "_negated": "True"})
        self.assertEqual([False] * 3, [criterion["negated"] for criterion in setting_of(self.manager)["criteria"]])

    # -----------------------------------------------------------------------

    def test_te5_a_refused_criterion(self):
        """TE5. It is not added, and what the user gave stays in the form. T02"""
        add(self.manager, "text", "exact", "a")
        before = setting_of(self.manager)
        add(self.manager, "integer", "lower", "2.5", filters_integer_negated="True", filters_text_value="later",
            filters_tiername="Mine")
        form = Form(self.manager)
        self.assertEqual(before["criteria"], setting_of(self.manager)["criteria"])
        fields = form.dialogs["filters_dialog_tag"]
        self.assertEqual("2.5", fields["filters_integer_value"])
        self.assertEqual("lower", fields["filters_integer_comparison"])
        self.assertEqual("True", fields["filters_integer_negated"])
        self.assertEqual("later", fields["filters_text_value"])
        self.assertEqual("integer", fields["filters_property"])
        self.assertEqual("Mine", form.fields["filters_tiername"])
        self.assertTrue(form.groups["integer"])
        self.assertFalse(form.groups["text"])
        self.assertFalse(self.manager.is_ready())
        self.assertFalse(self.manager.is_canceled())

    # -----------------------------------------------------------------------

    def test_te6_removing_a_criterion(self):
        """TE6. The other ones are in the same order. [415]"""
        for text in ("a", "b", "c", "a"):
            add(self.manager, "text", "exact", text)
        send(self.manager, "filters_remove", filters_selected="1")
        self.assertEqual([["a"], ["c"], ["a"]], [c["values"] for c in setting_of(self.manager)["criteria"]])
        for rank in ("3", "-1", "", "x"):
            send(self.manager, "filters_remove", filters_selected=rank)
            self.assertEqual(3, len(setting_of(self.manager)["criteria"]))
        send(self.manager, "filters_remove")
        self.assertEqual(3, len(setting_of(self.manager)["criteria"]))

# ---------------------------------------------------------------------------


class TestSetting(unittest.TestCase):
    """TE7 and TE8. What is set, from one request to the next."""

    def test_te7_serialized_then_rebuilt(self):
        """TE7. The setting is the same, for each filter system. RO1, RO2"""
        single = swappFilterSetting("single")
        single.match_all = False
        single.tiername = 'The "name" <é>'
        single.annot_format = True
        single.add_criterion(swappFilterCriterion("text", "exact", ["a", "b"], True, False))
        single.add_criterion(swappFilterCriterion("duration", "equal", ["1.5"]))
        relation = swappFilterSetting("relation")
        relation.fit = True
        relation.choose_relation(swappFilterRelation("overlaps", {"overlap_min": "20", "percent": True}))
        relation.choose_relation(swappFilterRelation("before", {"max_delay": "1", "length": "longer"}))
        relation.choose_relation(swappFilterRelation("overlaps", {"overlap_min": "30", "percent": True}))
        self.assertEqual(["equals", "before", "overlaps"], [r.name for r in relation.get_relations()])
        none = swappFilterSetting("relation")
        none.remove_relation("equals")
        for setting in (single, relation, none):
            rebuilt = swappFilterSetting.rebuild(setting.serialize(), setting.system)
            self.assertEqual(setting.serialize(), rebuilt.serialize())

    # -----------------------------------------------------------------------

    def test_te8_what_was_not_given_is_ignored(self):
        """TE8. What can't be read or used is ignored, and nothing is raised."""
        start = swappFilterSetting("single").serialize()
        for data in ("", "{", "3", "[]", None, "{}", swappFilterSetting("relation").serialize()):
            self.assertEqual(start, swappFilterSetting.rebuild(data, "single").serialize())

        good = {"name": "text", "comparison": "exact", "values": ["a"]}
        data = {"system": "single", "tiername": 3, "criteria": [
            3, {}, {"name": "text"}, {"name": "text", "comparison": "exact", "values": "a"}, good,
            {"name": "duration", "comparison": "equal", "values": ["-1"]},
            {"name": ["text"], "comparison": None, "values": [None]}]}
        rebuilt = swappFilterSetting.rebuild(json.dumps(data), "single")
        self.assertEqual(1, len(rebuilt.get_criteria()))
        self.assertEqual("Filtered", rebuilt.tiername)

        data = {"system": "relation", "relations": [
            "equals", {"name": "before"}, {"name": "unknown", "options": {}},
            {"name": "after", "options": {"max_delay": "x"}}, {"name": "meets", "options": {"max_delay": "x"}}]}
        rebuilt = swappFilterSetting.rebuild(json.dumps(data), "relation")
        self.assertEqual(["meets"], [relation.name for relation in rebuilt.get_relations()])

# ---------------------------------------------------------------------------


class TestManager(unittest.TestCase):
    """TE9, TE16 and TE17. What an app holds of the service."""

    def test_te9_no_criterion_is_canceling(self):
        """TE9. Applying without any criterion is canceling. T04"""
        for asked in ("and", "or"):
            manager = swappFiltersManager("main", "single")
            self.assertTrue(send(manager, "filters_apply", asked))
            self.assertTrue(manager.is_canceled())
            self.assertFalse(manager.is_ready())

    # -----------------------------------------------------------------------

    def test_te9_canceling(self):
        """TE9. Nothing that was set remains. T05"""
        manager = swappFiltersManager("main", "single")
        add(manager, "text", "exact", "a", filters_tiername="Mine")
        self.assertTrue(send(manager, "filters_cancel", filters_text_value="b"))
        self.assertTrue(manager.is_canceled())
        self.assertFalse(manager.is_ready())
        self.assertEqual(json.loads(swappFilterSetting("single").serialize()), setting_of(manager))
        self.assertEqual("", Form(manager).dialogs["filters_dialog_tag"]["filters_text_value"])

    # -----------------------------------------------------------------------

    def test_te16_the_events_of_an_app(self):
        """TE16. They are not consumed, and nothing has changed."""
        manager = swappFiltersManager("main", "single")
        add(manager, "text", "exact", "a")
        send(manager, "filters_apply", "and")
        before = Form(manager).html
        for events in ({}, {"event_bake": "help"}, {"filters_tiername": "Other"}, None):
            self.assertFalse(manager.consumes(events))
            self.assertTrue(manager.is_ready())
            self.assertEqual(before, Form(manager).html)

    # -----------------------------------------------------------------------

    def test_te17_the_filters_are_not_ready(self):
        """TE17. Asking for the filtering is then an error of the app."""
        manager = swappFiltersManager("main", "single")
        with self.assertRaises(ValueError):
            manager.get_filter_tier()
        add(manager, "text", "exact", "a")
        with self.assertRaises(ValueError):
            manager.get_filter_tier()
        send(manager, "filters_apply", "and")
        self.assertIsInstance(manager.get_filter_tier(), swappFilterTier)
        with self.assertRaises(TypeError):
            manager.get_filter_tier().filter_tier("tier")

        manager = swappFiltersManager("main", "relation")
        send(manager, "filters_apply")
        self.assertTrue(manager.is_ready())
        with self.assertRaises(TypeError):
            manager.get_filter_tier().filter_tier(intervals("X"))
        with self.assertRaises(TypeError):
            swappFiltersManager(None, "single")
        with self.assertRaises(ValueError):
            swappFiltersManager("main", "unknown")

# ---------------------------------------------------------------------------


class TestFilterTier(unittest.TestCase):
    """TE10 to TE14. The filtered tiers."""

    def setUp(self):
        self.tier = intervals("X", (0., 1., "a"), (1., 3., "b"), (3., 4., "ab"), (5., 8., "A"), (8., 9., None))

    # -----------------------------------------------------------------------

    def apply(self, asked: str, *criteria, **given):
        """Set criteria in the page, and filter the tier."""
        manager = swappFiltersManager("main", "single")
        for name, comparison, value in criteria:
            add(manager, name, comparison, value)
        send(manager, "filters_apply", asked, **given)
        self.assertTrue(manager.is_ready())
        return manager.get_filter_tier().filter_tier(self.tier)

    # -----------------------------------------------------------------------

    def relate(self, tier, other, chosen: tuple, **given):
        """Choose relations in the page, and filter a tier."""
        manager = swappFiltersManager("main", "relation")
        for name in chosen:
            given["filters_" + name + "_chosen"] = "True"
        unchecked = tuple("filters_" + name + "_chosen" for name in RELATIONS if name not in chosen)
        send(manager, "filters_apply", unchecked=unchecked, **given)
        self.assertTrue(manager.is_ready())
        return manager.get_filter_tier().filter_tier(tier, other)

    # -----------------------------------------------------------------------

    def test_te10_the_result_is_the_one_of_sppas(self):
        """TE10. With all the criteria, and with at least one. [405], [411]"""
        given = [("tag", "contains", ["a", "b"]), ("dur", "gt", ["1"])]
        for asked, match_all, expected in (("and", True, [1.]), ("or", False, [0., 1., 3., 5.])):
            result = self.apply(asked, ("text", "contains", "a,b"), ("duration", "greater", "1"),
                                filters_tiername="Mine")
            sppas_result = SingleFilterTier(given, False, match_all).filter_tier(self.tier, "Mine")
            self.assertEqual(content_of(sppas_result), content_of(result))
            self.assertEqual(expected, [content[0] for content in content_of(result)])
            self.assertEqual("Mine", result.get_name())

    # -----------------------------------------------------------------------

    def test_te10_each_property(self):
        """TE10. A criterion on each property. [401] to [404], [413], [414]"""
        for name, comparison, value, expected in (
                ("text", "exact", "a", [0.]),
                ("text", "not_contains", "a, A", [1.]),
                ("text", "regexp", "^[ab]$", [0., 1.]),
                ("nb_labels", "equal", "0", [8.]),
                ("nb_labels", "greater_or_equal", "1", [0., 1., 3., 5.]),
                ("duration", "different", "1", [1., 5.]),
                ("loc_float", "starting_at", "3.0", [3., 5., 8.]),
                ("loc_integer", "ending_at", "3", [0., 1.]),
                ("integer", "greater", "0", []),
                ("boolean", "is", "True", [])):
            result = self.apply("and", (name, comparison, value))
            self.assertEqual(expected, [content[0] for content in content_of(result)], (name, comparison, value))

        self.tier = intervals("N", (0., 1., 3), (1., 2., -2))
        self.assertEqual([1.], [content[0] for content in content_of(self.apply("and", ("float", "lower", "2.5")))])
        self.tier = intervals("B", (0., 1., True), (1., 2., False))
        self.assertEqual([1.], [content[0] for content in content_of(self.apply("and", ("boolean", "is", "False")))])

    # -----------------------------------------------------------------------

    def test_te10_the_relations(self):
        """TE10. The filtered tier is the one of sppas with the same relations. [406], [409]"""
        other = intervals("Y", (0., 1., "s"), (3.5, 6., "s"))
        result = self.relate(self.tier, other, ("equals", "overlaps", "metby"), filters_metby_length="longer")
        sppas_result = RelationFilterTier((["equals", ("overlaps", {"overlap_min": 0.03}), "metby_greater"],
                                           [])).filter_tier(self.tier, other)
        self.assertEqual(content_of(sppas_result), content_of(result))
        self.assertEqual([0., 1., 3.], [content[0] for content in content_of(result)])
        self.assertEqual("Filtered", result.get_name())

    # -----------------------------------------------------------------------

    def test_te11_no_annotation_is_kept(self):
        """TE11. The filtered tier is empty, and the given ones have not changed. T06"""
        other = intervals("Y", (0., 1., "s"))
        before = (content_of(self.tier), content_of(other))
        self.assertEqual(0, len(self.apply("and", ("text", "exact", "z"))))
        self.assertEqual(0, len(self.relate(self.tier, other, ("during",))))
        self.assertEqual(0, len(self.relate(self.tier, other, ())))
        self.apply("and", ("text", "exact", "a"), filters_annot_format="True")
        self.relate(self.tier, other, ("equals",), filters_annot_format="True", filters_fit="True")
        self.assertEqual(before, (content_of(self.tier), content_of(other)))
        self.assertEqual("X", self.tier.get_name())

    # -----------------------------------------------------------------------

    def test_te12_the_labels(self):
        """TE12. They are replaced by the name of the filter only if the user asked for it. [412]"""
        self.assertEqual([(0., 1., ["a"])], content_of(self.apply("and", ("text", "exact", "a"))))
        replaced = content_of(self.apply("and", ("text", "exact", "a"), filters_annot_format="True"))
        self.assertIn("exact", replaced[0][2][0])
        replaced = self.relate(self.tier, self.tier, ("equals",), filters_annot_format="True")
        self.assertEqual(["equals"], content_of(replaced)[0][2])

    # -----------------------------------------------------------------------

    def test_te13_the_own_options_of_each_relation(self):
        """TE13. Two delays, and two overlaps of which one is a percentage. [407], [408]"""
        tier = intervals("X", (0., 1., "a"), (7., 8., "b"))
        other = intervals("Y", (3., 5., "s"))
        for before, after, expected in (("3", "1", [0.]), ("1", "3", [7.]), ("3", "3", [0., 7.])):
            result = self.relate(tier, other, ("before", "after"),
                                 filters_before_max_delay=before, filters_after_max_delay=after)
            self.assertEqual(expected, [content[0] for content in content_of(result)], (before, after))

        tier = intervals("X", (0., 4., "a"), (6., 10., "b"))
        other = intervals("Y", (2., 7., "s"))
        for overlap, overlapped, expected in (("50", "1", [0., 6.]), ("51", "1", [6.]), ("50", "2", [0.])):
            result = self.relate(tier, other, ("overlaps", "overlappedby"),
                                 filters_overlaps_overlap_min=overlap, filters_overlaps_percent="True",
                                 filters_overlappedby_overlap_min=overlapped)
            self.assertEqual(expected, [content[0] for content in content_of(result)], (overlap, overlapped))

    # -----------------------------------------------------------------------

    def test_te14_the_intersection_of_intervals(self):
        """TE14. The localizations are the intersections of two intervals. [410]"""
        other = intervals("Y", (3.5, 6., "s"))
        result = self.relate(self.tier, other, ("overlaps", "overlappedby"), filters_fit="True",
                             filters_tiername="Mine")
        self.assertEqual([(3.5, 4., ["ab"]), (5., 6., ["A"])], content_of(result))
        self.assertEqual("Mine", result.get_name())

# ---------------------------------------------------------------------------


class TestView(unittest.TestCase):
    """TE15. The form, as it is sent."""

    def assert_is_accessible(self, form: Form):
        """Check the labels, and what the form refers to."""
        for identifier in form.inputs:
            if form.inputs[identifier].get("type") != "hidden":
                self.assertIn(identifier, form.labels)
                self.assertGreater(len(form.texts[form.labels[identifier]]), 0, identifier)
        self.assertEqual(len(form.identifiers), len(set(form.identifiers)))
        for reference in form.references:
            self.assertIn(reference, form.identifiers)

    # -----------------------------------------------------------------------

    def test_te15_the_form_of_the_criteria(self):
        """TE15. The buttons, the table and the dialogs are the ones of the page of wxapp."""
        form = Form(swappFiltersManager("main", "single"))
        self.assert_is_accessible(form)
        self.assertEqual(["Label tags", "Location", "Duration", "Nb labels", "Remove",
                          "Cancel", "Apply - OR", "Apply - AND"] + ["Cancel", "Okay"] * 4,
                         [button["text"] for button in form.buttons])
        self.assertEqual(["filters_dialog_tag", "filters_dialog_loc", "filters_dialog_dur", "filters_dialog_nlab"],
                         list(form.dialogs))
        self.assertEqual(list(form.dialogs), [button["aria-controls"] for button in form.buttons[:4]])
        self.assertEqual(["filter name", "function", "value"], form.columns)
        self.assertIn("Add filters to the table, then apply them to create the filtered tier.", form.html)
        self.assertEqual(["text", "loc_float", "duration", "nb_labels"],
                         [name for name in form.groups if form.groups[name] is True])
        for name, texts in (("text", "String"), ("integer", "Integer"), ("float", "Float"), ("boolean", "Boolean"),
                            ("loc_float", "Float"), ("loc_integer", "Integer")):
            self.assertEqual(texts, form.texts["filters_property_" + name + "_label"])

    # -----------------------------------------------------------------------

    def test_te15_the_enter_key(self):
        """TE15. Only the button "Okay" of a dialog submits its form."""
        for system in ("single", "relation"):
            for button in Form(swappFiltersManager("main", system)).buttons:
                expected = "button"
                if button.get("name") == "filters_add":
                    expected = "submit"
                self.assertEqual(expected, button["type"])

    # -----------------------------------------------------------------------

    def test_te15_the_table_of_the_criteria(self):
        """TE15. One row per criterion, which can be selected and is named by its cells. [415]"""
        manager = swappFiltersManager("main", "single")
        add(manager, "text", "not_exact", "a, <b>", unchecked=("filters_text_case_sensitive",))
        add(manager, "duration", "greater", "2")
        form = Form(manager)
        self.assert_is_accessible(form)
        for rank, cells in (("0", ["tag", "not_iexact", "a <b>"]), ("1", ["dur", "gt", "2"])):
            field = form.inputs["filters_selected_" + rank]
            self.assertEqual(("radio", rank), (field["type"], field["value"]))
            self.assertEqual(cells, [form.texts[name] for name in field["aria-labelledby"].split()])
        self.assertNotIn("filters_selected", form.fields)
        self.assertNotIn("<b>", form.html)
        self.assertEqual("0.000", form.dialogs["filters_dialog_dur"]["filters_duration_value"])
        self.assertEqual("text", form.dialogs["filters_dialog_tag"]["filters_property"])
        self.assertEqual(1, form.html.count("data-focus"))

    # -----------------------------------------------------------------------

    def test_te15_the_form_of_the_relations(self):
        """TE15. One box per relation, with its description, beside the drawings. Accessibility"""
        form = Form(swappFiltersManager("main", "relation"))
        self.assert_is_accessible(form)
        boxes = [name for name in form.inputs if name.endswith("_chosen")]
        self.assertEqual(["filters_" + name + "_chosen" for name in RELATIONS], boxes)
        for name in boxes:
            self.assertGreater(len(form.texts[form.inputs[name]["aria-describedby"]]), 0)
        self.assertEqual("Met by", form.texts["filters_metby_chosen_label"])
        self.assertEqual(["Name", "Option", "Description", "X: Interval, Y: Interval", "X: Interval, Y: Point",
                          "X: Point, Y: Interval", "X: Point, Y: Point"], form.columns)
        self.assertNotIn("Add filters to the table", form.html)
        self.assertEqual(["Cancel", "Okay"], [button["text"] for button in form.buttons])
        drawings = [swappFilterChoices().get_drawings(name) for name in RELATIONS]
        self.assertEqual(sum(row.count("") for row in drawings), form.html.count("Non efficient"))
        self.assertEqual(52, form.html.count("Non efficient") + form.html.count("<pre "))

    # -----------------------------------------------------------------------

    def test_te15_the_switches(self):
        """TE15. The time relations are chosen with switches, and everything else with boxes."""
        form = Form(swappFiltersManager("main", "relation"))
        self.assertEqual(["filters_" + name + "_chosen" for name in RELATIONS],
                         [name for name in form.inputs if form.inputs[name].get("role") == "switch"])
        self.assertEqual(13, form.html.count("switch-slider"))
        self.assertNotIn("switch", Form(swappFiltersManager("main", "single")).html)

    # -----------------------------------------------------------------------

    def test_te18_no_intersection_with_points(self):
        """TE18. It can't be asked for when a tier has points, and it is ignored if it is sent. [410]"""
        self.assertNotIn("disabled", Form(swappFiltersManager("main", "relation")).inputs["filters_fit"])
        manager = swappFiltersManager("main", "relation", with_points=True)
        self.assertIn("disabled", Form(manager).inputs["filters_fit"])
        send(manager, "filters_apply", filters_fit="True", filters_contains_chosen="True")
        self.assertTrue(manager.is_ready())
        self.assertFalse(setting_of(manager)["fit"])

        other = sppasTier("Y")
        other.create_annotation(sppasLocation(sppasPoint(0.5)))
        result = manager.get_filter_tier().filter_tier(intervals("X", (0., 1., "a"), (1., 2., "b")), other)
        self.assertEqual([(0., 1., ["a"])], content_of(result))

    # -----------------------------------------------------------------------

    def test_te15_why_a_value_is_refused(self):
        """TE15. It is linked to its field, and what the user gave stays in the form. [416]"""
        manager = swappFiltersManager("main", "single")
        add(manager, "nb_labels", "equal", "1.5")
        form = Form(manager)
        self.assert_is_accessible(form)
        field = form.inputs["filters_nb_labels_value"]
        self.assertEqual("true", field["aria-invalid"])
        self.assertIn("integer", form.texts[field["aria-describedby"]])
        self.assertIn("data-focus", field)

        manager = swappFiltersManager("main", "relation")
        send(manager, "filters_apply", unchecked=("filters_equals_chosen",), filters_before_chosen="True",
             filters_before_max_delay="-1", filters_after_max_delay="7", filters_overlaps_percent="True",
             filters_fit="True")
        self.assertFalse(manager.is_ready())
        self.assertFalse(manager.is_canceled())
        form = Form(manager)
        self.assert_is_accessible(form)
        self.assertEqual("true", form.inputs["filters_before_max_delay"]["aria-invalid"])
        self.assertNotIn("aria-invalid", form.inputs["filters_after_max_delay"])
        self.assertEqual("-1", form.fields["filters_before_max_delay"])
        self.assertEqual("7", form.fields["filters_after_max_delay"])
        self.assertEqual("True", form.fields["filters_overlaps_percent"])
        self.assertEqual("True", form.fields["filters_fit"])
        self.assertIn("filters_before_chosen", form.fields)
        self.assertNotIn("filters_equals_chosen", form.fields)
        self.assertEqual(1, len(re.findall("aria-invalid", form.html)))

# ---------------------------------------------------------------------------


class TestPage(unittest.TestCase):
    """The page which tests the service, as an app which calls it."""

    def answered(self, events: dict) -> dict:
        """Give what the page answers to its script."""
        recipe = swappTestFiltersResponseRecipe()
        recipe.bake(events, {})
        return json.loads(recipe.get_data())

    # -----------------------------------------------------------------------

    def test_the_page_is_declared(self):
        """The app of the tests knows the page."""
        self.assertIn(swappTestFiltersResponseRecipe, swappTestsModel().tests())

    # -----------------------------------------------------------------------

    def test_the_form_which_is_asked(self):
        """The form is the one of the filter system which is chosen."""
        self.assertIn("filters_text_value", swappTestFiltersResponseRecipe().bake({}, {}))
        page = swappTestFiltersResponseRecipe().bake({"test_filters_system": "single",
                                                      "test_filters_chosen": "relation"}, {})
        self.assertIn("filters_equals_chosen", page)
        self.assertNotIn("filters_text_value", page)
        self.assertNotIn("disabled", page[page.index("filters_fit"):page.index("filters_cancel")])
        page = swappTestFiltersResponseRecipe().bake({"test_filters_chosen": "relation_points"}, {})
        self.assertIn("disabled", page[page.index("filters_fit"):page.index("filters_cancel")])
        answered = self.answered({"test_filters_system": "relation_points", "filters_setting": "{}",
                                  "filters_tiername": "Mine", "filters_meets_chosen": "True", "filters_fit": "True",
                                  "filters_apply": ""})
        self.assertIn("Tier Mine: 1 annotations", answered["result"])

    # -----------------------------------------------------------------------

    def test_what_the_script_receives(self):
        """The container as long as the filters are being set, and the result after."""
        fields = {"test_filters_system": "single", "filters_setting": "{}", "filters_tiername": "Mine",
                  "filters_property": "text", "filters_text_comparison": "exact", "filters_text_value": "a"}
        answered = self.answered(dict(fields, filters_add=""))
        self.assertEqual(["filters"], list(answered))
        self.assertIn("filters_selected_0", answered["filters"])

        setting = swappFilterSetting("single")
        setting.add_criterion(swappFilterCriterion("text", "exact", ["a"]))
        fields["filters_setting"] = setting.serialize()
        answered = self.answered(dict(fields, filters_apply="and"))
        self.assertEqual(["result"], list(answered))
        self.assertIn("Mine", answered["result"])
        self.assertEqual(["result"], list(self.answered(dict(fields, filters_cancel=""))))
