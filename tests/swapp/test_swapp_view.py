# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_swapp_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the base view of swapp.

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

import re
import unittest
from unittest import mock

from whakerpy.htmlmaker import HTMLTree

from sppas.core.config import get_language
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.swapp_base.swapp_view import swappBaseView
from sppas.ui.swapp.swapp_base.swapp_view import JS_BOOT_PAGE
from sppas.ui.swapp.swapp_base.swapp_head import swappHeadNode
from sppas.ui.swapp.pages.cite_view import swappCiteView
from sppas.ui.swapp.nodes.inputs.hcheckbox import swappHTMLCheckboxNode
from sppas.ui.swapp.panels.annot_param import swappAnnotParamDialog
from sppas.ui.swapp.app_analyze.analyze_view import swappAnalyzeView
from sppas.ui.swapp.app_annotate.annotate_maker import swappAnnotateResponseRecipe
from sppas.ui.swapp.app_annotate.annotate_view import swappAnnotateView
from sppas.ui.swapp.app_convert.convert_view import swappConvertView
from sppas.ui.swapp.app_plugins.plugins_view import swappPluginsView
from sppas.ui.swapp.app_setup.setup_view import swappSetupView
from sppas.ui.swapp.app_tailorphon.tailorphon_view import swappTailorphonView
from sppas.ui.swapp.pages.configuration_maker import swappConfigurationResponseRecipe
from sppas.ui.swapp.pages.feedback_maker import swappFeedbackResponseRecipe
from sppas.ui.swapp.pages.trace_maker import swappTraceResponseRecipe

# ---------------------------------------------------------------------------


def create_tree():
    """Return a tree whose head is the one swappBaseResponse.create() gives."""
    tree = HTMLTree("test_view")
    tree.head = swappHeadNode(tree.identifier, title="Title")
    return tree

# ---------------------------------------------------------------------------


class swappReadingView(swappBaseView):
    """A view which reads, while the page is populated, what its constructor received."""

    def __init__(self, tree, title, *args, **kwargs):
        self.read_in_head = None
        self.read_in_nav = None
        super(swappReadingView, self).__init__(tree, title, *args, **kwargs)

    def _populate_head_css(self, *args, **kwargs):
        self.read_in_head = self._kwargs.get("record")

    def _populate_body_nav(self, *args, **kwargs):
        self.read_in_nav = self._args

# ---------------------------------------------------------------------------


class swappOtherIdentityView(swappBaseView):
    """A view whose page is the one of another application."""

    def _populate_head_swapp_identity(self):
        self._htree.head.link(rel="logo icon", href="other.ico")

# ---------------------------------------------------------------------------


class swappRecordLanguageView(swappBaseView):
    """A view whose language is the one of the record its constructor received."""

    def _language(self):
        return self._kwargs["record"]["lang"]

# ---------------------------------------------------------------------------


class TestBaseView(unittest.TestCase):

    def test_what_is_received_is_kept(self):
        view = swappBaseView(create_tree(), "Title", "first", record={"lang": "fr"})
        self.assertEqual(view._args, ("first",))
        self.assertEqual(view._kwargs, {"record": {"lang": "fr"}})

    # -----------------------------------------------------------------------

    def test_nothing_else_is_received(self):
        view = swappBaseView(create_tree(), "Title")
        self.assertEqual(view._args, tuple())
        self.assertEqual(view._kwargs, dict())

    # -----------------------------------------------------------------------

    def test_what_is_received_is_read_while_populating(self):
        record = {"lang": "fr"}
        view = swappReadingView(create_tree(), "Title", "first", record=record)
        self.assertIs(view.read_in_head, record)
        self.assertEqual(view.read_in_nav, ("first",))

    # -----------------------------------------------------------------------

    def test_the_language_of_the_configuration(self):
        tree = create_tree()
        view = swappBaseView(tree, "Title")
        language = get_language().split('_')[0]
        self.assertEqual(view._language(), language)
        self.assertIn('<html lang="' + language + '">', tree.serialize())

    # -----------------------------------------------------------------------

    def test_the_language_of_a_view(self):
        tree = create_tree()
        with mock.patch("sppas.ui.swapp.swapp_base.swapp_view.get_language", return_value="en_US"):
            swappRecordLanguageView(tree, "Title", record={"lang": "fr"})
        self.assertIn('<html lang="fr">', tree.serialize())

    # -----------------------------------------------------------------------

    def test_a_link_has_no_closing_tag(self):
        tree = create_tree()
        swappBaseView(tree, "Title")
        html = tree.serialize()
        self.assertNotIn("</link>", html)
        self.assertIn('href="' + swapp_settings.css + 'main_swapp_theme.css" type="text/css" />', html)
        self.assertIn('href="' + swapp_settings.wexa_statics + 'css/print.css" type="text/css" media="print" />', html)

    # -----------------------------------------------------------------------

    def test_the_mobile_checkbox_has_no_closing_tag(self):
        # The checkbox is in the header of the views which append the
        # responsive menu button, like the one of the page How to cite.
        tree = create_tree()
        swappCiteView(tree)
        html = tree.serialize()
        self.assertNotIn("</input>", html)
        self.assertIn('<input type="checkbox" id="mobile" role="button" aria-label="Menu" '
                      'aria-haspopup="true" aria-expanded="false" />', html)

# ---------------------------------------------------------------------------


class TestEmptyElements(unittest.TestCase):
    """An input and a br have no closing tag."""

    def test_the_inputs_of_the_served_pages(self):
        # Each page is served on the machine of the person, where all its
        # inputs are shown.
        expected = ((swappAnnotateResponseRecipe, 'name="annotate_panel_view"'),
                    (swappConfigurationResponseRecipe, 'name="configuration_log_level"'),
                    (swappConfigurationResponseRecipe, 'type="checkbox"'),
                    (swappFeedbackResponseRecipe, 'name="feedback_report"'),
                    (swappTraceResponseRecipe, 'name="trace_panel_view"'))
        for recipe_class, attribute in expected:
            with self.subTest(page=recipe_class.__name__, attribute=attribute):
                with mock.patch.object(swapp_settings, "served_locally", True):
                    html = recipe_class().bake({})
                self.assertIn(attribute, html)
                self.assertNotIn("</input>", html)

    # -----------------------------------------------------------------------

    def test_the_checkbox_node(self):
        html = swappHTMLCheckboxNode("parent", "test", "text").serialize()
        self.assertIn('<input id="test_input" type="checkbox" name="test_input" value="text"', html)
        self.assertNotIn("</input>", html)

    # -----------------------------------------------------------------------

    def test_the_break_of_the_options_dialog(self):
        dialog = swappAnnotParamDialog("phonetize", "parent")
        dialog.bake()
        html = dialog.serialize()
        self.assertIn("<br />", html)
        self.assertNotIn("</br>", html)

    # -----------------------------------------------------------------------

    def test_the_inputs_of_the_options_dialog(self):
        # Phonetize has options with a checkbox and options with a text,
        # Search IPUs has options with a number.
        expected = (("phonetize", 'type="checkbox"'),
                    ("phonetize", 'type="text"'),
                    ("searchipus", 'type="number"'))
        for annotation, attribute in expected:
            with self.subTest(annotation=annotation, attribute=attribute):
                dialog = swappAnnotParamDialog(annotation, "parent")
                dialog.bake()
                html = dialog.serialize()
                self.assertIn(attribute, html)
                self.assertNotIn("</input>", html)

# ---------------------------------------------------------------------------


class TestBootPage(unittest.TestCase):
    """The script starting each page registers a key only when the page holds its button."""

    def test_a_key_is_registered_only_with_its_button(self):
        expected = {"Help": "link-help_button",
                    "Journal": "link-trace_button",
                    "Dashboard": "link-home_button",
                    "Contrast": "btn-contrast",
                    "Enhanced colors": "btn-enhanced",
                    "Color": "btn-dark",
                    "No animation": "btn-motionless",
                    "Theme": "btn-css-theme",
                    "Close": "close-tab_button"}
        # The button the condition looks for, the label of the key, and the
        # button its action clicks.
        conditional = re.findall(
            r"if \(document\.getElementById\('([^']+)'\) !== null\) \{\s*"
            r"window\.keyboard\.register\(\{keys: \[[^\]]*\], label: '([^']+)',\s*"
            r"action: \(\) => document\.getElementById\('([^']+)'\)",
            JS_BOOT_PAGE)
        self.assertEqual(len(conditional), JS_BOOT_PAGE.count("window.keyboard.register("))
        registered = dict()
        for condition, label, clicked in conditional:
            self.assertEqual(condition, clicked)
            registered[label] = condition
        self.assertEqual(expected, registered)


# ---------------------------------------------------------------------------


class TestSetupStylesheet(unittest.TestCase):
    """The stylesheet of the Setup is in the page of the Setup only."""

    def test_the_page_of_the_setup(self):
        tree = create_tree()
        swappSetupView(tree)
        self.assertIn(swapp_settings.css + 'app_setup.css"', tree.head.serialize())

    # -----------------------------------------------------------------------

    def test_the_base_view(self):
        tree = create_tree()
        swappBaseView(tree, "Title")
        self.assertNotIn("app_setup.css", tree.head.serialize())

    # -----------------------------------------------------------------------

    def test_the_other_applications(self):
        for view in (swappAnnotateView, swappConvertView, swappPluginsView):
            tree = create_tree()
            view(tree, "form_id")
            self.assertNotIn("app_setup.css", tree.head.serialize(), view.__name__)
        for view in (swappTailorphonView, swappAnalyzeView):
            tree = create_tree()
            view(tree)
            self.assertNotIn("app_setup.css", tree.head.serialize(), view.__name__)

# ---------------------------------------------------------------------------


class TestHeadIdentity(unittest.TestCase):
    """What identifies SPPAS in the head is replaced by a view which extends the base one."""

    def test_the_identity_of_sppas(self):
        tree = create_tree()
        swappBaseView(tree, "Title")
        head = tree.head.serialize()
        self.assertIn(swapp_settings.icons + 'sppas5.ico"', head)
        self.assertIn(swapp_settings.css + 'main_swapp_identity.css"', head)
        self.assertIn('id="wexa-theme" rel="stylesheet" href="' + swapp_settings.css + 'main_swapp_theme.css"', head)
        self.assertIn('src="' + swapp_settings.js + 'sppas.js" type="module"', head)
        # The font and the colors of SPPAS override the CSS of swapp.
        self.assertLess(head.index("main_swapp.css"), head.index("main_swapp_identity.css"))

    # -----------------------------------------------------------------------

    def test_the_identity_of_another_application(self):
        tree = create_tree()
        swappOtherIdentityView(tree, "Title")
        head = tree.head.serialize()
        self.assertIn('other.ico"', head)
        for name in ("sppas5.ico", "main_swapp_identity.css", "sppas.js"):
            self.assertNotIn(name, head)
        # The theme of SPPAS stays declared to the loader by the head node,
        # and the link of the theme is not in the head.
        self.assertNotIn('id="wexa-theme"', head)
        # What the applications of swapp share is kept.
        self.assertIn(swapp_settings.css + 'main_swapp.css"', head)
        self.assertIn("window.bootPage", head)
