# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_nodes.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the reusable HTML nodes of swapp.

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

from sppas.ui.swapp.app_wkps.page_files.col_wkps import swappWkpsNode
from sppas.ui.swapp.nodes import swappActionButton
from sppas.ui.swapp.nodes import swappActionsPanel
from sppas.ui.swapp.nodes import swappAppsList
from sppas.ui.swapp.nodes import swappConfirmDialog
from sppas.ui.swapp.nodes import swappDialog
from sppas.ui.swapp.nodes import swappErrorDialog
from sppas.ui.swapp.nodes import swappFooter
from sppas.ui.swapp.nodes import swappHeader
from sppas.ui.swapp.nodes import swappHTMLModalDialog
from sppas.ui.swapp.nodes import swappInformationDialog
from sppas.ui.swapp.nodes import swappLink
from sppas.ui.swapp.nodes import swappMessageParagraph
from sppas.ui.swapp.nodes import swappPanelItem
from sppas.ui.swapp.nodes import swappPanelsList
from sppas.ui.swapp.nodes import swappProgressBar
from sppas.ui.swapp.nodes import swappStatusIcon
from sppas.ui.swapp.nodes import swappSwitchLabel
from sppas.ui.swapp.nodes import swappToggleSection
from sppas.ui.swapp.nodes import swappWarnDialog
from sppas.ui.swapp.nodes import swappYesNoDialog
from sppas.ui.swapp.nodes.feedback.exit_dialog import swappExitWaitDialog
from sppas.ui.swapp.nodes.layout.hfooter import MSG_SCROLL_TOP
from sppas.ui.swapp.nodes.layout.hheader import MSG_SKIP
from whakerpy.htmlmaker import HTMLNode

# ---------------------------------------------------------------------------


class TestDialogs(unittest.TestCase):

    def test_the_roles(self):
        for role in swappDialog.ROLES:
            with self.subTest(role=role):
                dialog = swappDialog("parent", "the_dialog", role)
                self.assertEqual("dialog", dialog.tag)
                self.assertEqual("the_dialog", dialog.get_attribute_value("id"))
                self.assertEqual("alertdialog", dialog.get_attribute_value("role"))
                names = dialog.get_attribute_value("class").split()
                self.assertEqual("hidden-alert", names[0])
                if role == "alert":
                    self.assertEqual(1, len(names))
                else:
                    self.assertEqual([role], names[1:])

    # -----------------------------------------------------------------------

    def test_an_unknown_role(self):
        with self.assertRaises(ValueError):
            swappDialog("parent", "the_dialog", "information")

    # -----------------------------------------------------------------------

    def test_the_messages(self):
        expected = ((swappInformationDialog, "info", 1), (swappWarnDialog, "warning", 1),
                    (swappErrorDialog, "error", 1), (swappYesNoDialog, "question", 2),
                    (swappConfirmDialog, "question", 2))
        for dialog_class, role, nb_buttons in expected:
            with self.subTest(dialog=dialog_class.__name__):
                dialog = dialog_class("parent", "What is said.")
                self.assertIsInstance(dialog, swappDialog)
                self.assertEqual("hidden-alert " + role, dialog.get_attribute_value("class"))
                self.assertEqual(nb_buttons, dialog.action_node.children_size())
                html = dialog.serialize()
                self.assertIn("What is said.", html)
                self.assertNotIn("<main", html)
                self.assertNotIn("sp-modal", html)
                # What names and what describes the dialog are in it.
                for key in ("aria-labelledby", "aria-describedby"):
                    self.assertEqual(1, html.count(' id="' + dialog.get_attribute_value(key) + '"'))
                # Each button closes the dialog, with the manager of Whakerexa.
                self.assertEqual(nb_buttons, html.count("Wexa.dialog.close('" + dialog.identifier + "');"))

    # -----------------------------------------------------------------------

    def test_two_dialogs_of_a_page(self):
        """No identifier is written twice in a page with two dialogs."""
        html = swappConfirmDialog("parent", "One").serialize() + swappConfirmDialog("parent", "Two").serialize()
        identifiers = [part.split('"')[0] for part in html.split(' id="')[1:]]
        self.assertEqual(len(identifiers), len(set(identifiers)))

    # -----------------------------------------------------------------------

    def test_the_actions(self):
        dialog = swappHTMLModalDialog("parent", "the_dialog")
        for name in ("okay", "yes", "no", "save"):
            self.assertEqual("submit", dialog.add_action(name).get_attribute_value("type"))
        for name in ("cancel", "close"):
            self.assertEqual("button", dialog.add_action(name).get_attribute_value("type"))
        with self.assertRaises(ValueError):
            dialog.add_action("unknown")

    # -----------------------------------------------------------------------

    def test_the_exit_dialog(self):
        dialog = swappExitWaitDialog("parent")
        self.assertIsInstance(dialog, swappDialog)
        self.assertEqual("exit_dialog", dialog.get_attribute_value("id"))
        self.assertEqual("hidden-alert info", dialog.get_attribute_value("class"))
        self.assertNotIn("<button", dialog.serialize())

    # -----------------------------------------------------------------------

    def test_the_dialog_of_the_workspaces(self):
        """The new name of a workspace is sent with the form of the dialog, which its button opens."""
        html = swappWkpsNode(HTMLNode(None, "body_main", "main")).serialize()
        dialog_id = html.split('<dialog id="')[1].split('"')[0]
        self.assertIn("Wexa.dialog.open('" + dialog_id + "', true);", html)
        self.assertIn('<form id="' + dialog_id + '_action" method="POST">', html)
        field = html.split('name="wkps_rename"')[1].split("/>")[0]
        self.assertIn('form="' + dialog_id + '_action"', field)

# ---------------------------------------------------------------------------


class TestProgressBar(unittest.TestCase):

    def test_close(self):
        progress = swappProgressBar("parent")
        progress.set_header("The header")
        progress.update(50, "The text")
        html = progress.get_node().serialize()
        self.assertLess(html.index("progress_header"), html.index("percent_progress"))
        self.assertLess(html.index("percent_progress"), html.index("progress_text"))
        progress.close()
        html = progress.get_node().serialize()
        self.assertNotIn("progress_header", html)
        self.assertNotIn("progress_text", html)
        self.assertIn('value="50"', html)

    # -----------------------------------------------------------------------

    def test_a_new_progress_has_no_header(self):
        progress = swappProgressBar("parent")
        progress.set_header("The header")
        progress.set_new()
        self.assertEqual("", progress.get_header())
        self.assertNotIn("The header", progress.get_node().serialize())
        progress.set_header("Another one")
        self.assertIn("Another one", progress.get_node().serialize())

# ---------------------------------------------------------------------------


class TestLayout(unittest.TestCase):

    def test_the_link_to_the_content(self):
        html = swappHeader("parent", "The title").serialize()
        self.assertIn('aria-label="' + MSG_SKIP + '"', html)

    # -----------------------------------------------------------------------

    def test_the_link_to_the_top(self):
        footer = swappFooter("parent")
        footer.append_sppas_splash()
        footer.append_scroll_top()
        html = footer.serialize()
        self.assertIn('aria-label="' + MSG_SCROLL_TOP + '"', html)
        self.assertNotIn('class=""', html)

# ---------------------------------------------------------------------------


class TestAppsList(unittest.TestCase):

    def test_the_list(self):
        apps = swappAppsList("parent")
        apps.create_app_card("convert", "Convert", "", "What it does", link="convert.html")
        self.assertEqual("ul", apps.tag)
        self.assertEqual("cards-panel apps-panel", apps.get_attribute_value("class"))
        self.assertEqual("card app", apps.get_child("convert_article").get_attribute_value("class"))

    # -----------------------------------------------------------------------

    def test_the_role_of_the_launch_button(self):
        apps = swappAppsList("parent")
        apps.create_app_card("convert", "Convert", "", "What it does", link="convert.html")
        button = apps.serialize().split("<button")[1].split(">")[0]
        self.assertIn('data-href="convert.html"', button)
        self.assertIn('role="button"', button)

# ---------------------------------------------------------------------------


class TestActionButton(unittest.TestCase):

    def test_the_default_button(self):
        button = swappActionButton("parent", None, "Save")
        self.assertEqual("button", button.tag)
        self.assertEqual("button", button.get_attribute_value("type"))
        self.assertEqual("action-button", button.get_attribute_value("class"))
        self.assertIn("Save", button.serialize())
        # Without identifier, nothing more is sent with the form.
        self.assertFalse(button.has_attribute("id"))
        self.assertFalse(button.has_attribute("name"))

    # -----------------------------------------------------------------------

    def test_its_own_attributes(self):
        given = {"type": "submit", "class": "width_full", "disabled": None}
        button = swappActionButton("parent", "the_button", "Save", given)
        self.assertEqual("the_button", button.get_attribute_value("id"))
        self.assertEqual("submit", button.get_attribute_value("type"))
        self.assertEqual("action-button width_full", button.get_attribute_value("class"))
        self.assertTrue(button.has_attribute("disabled"))
        self.assertEqual({"type": "submit", "class": "width_full", "disabled": None}, given)
        # What is given to a button is not kept for the next one.
        self.assertEqual("action-button", swappActionButton("parent", None).get_attribute_value("class"))

# ---------------------------------------------------------------------------


class TestStatusIcon(unittest.TestCase):

    def test_the_status(self):
        for status in swappStatusIcon.STATUS_ICONS:
            with self.subTest(status=status):
                icon = swappStatusIcon("parent", None, status, "the word")
                self.assertEqual("span", icon.tag)
                self.assertEqual("img", icon.get_attribute_value("role"))
                self.assertEqual("the word", icon.get_attribute_value("aria-label"))
                self.assertEqual(swappStatusIcon.STATUS_ICONS[status], icon.get_attribute_value("data-icon"))
                self.assertEqual(status in swappStatusIcon.STATUS_CLASSES, icon.has_attribute("class"))

    # -----------------------------------------------------------------------

    def test_a_class_of_its_own(self):
        icon = swappStatusIcon("parent", None, "ok", "the word", {"class": "file-status"})
        self.assertEqual("file-status file-status-ok", icon.get_attribute_value("class"))

    # -----------------------------------------------------------------------

    def test_an_unknown_status(self):
        with self.assertRaises(ValueError):
            swappStatusIcon("parent", None, "unknown", "the word")

# ---------------------------------------------------------------------------


class TestMessageParagraph(unittest.TestCase):

    def test_a_status(self):
        message = swappMessageParagraph("parent", "the_status", "Saved.", attributes={"aria-live": "polite"})
        self.assertEqual("p", message.tag)
        self.assertEqual("the_status", message.get_attribute_value("id"))
        self.assertEqual("status-message", message.get_attribute_value("class"))
        self.assertEqual("polite", message.get_attribute_value("aria-live"))
        self.assertIn("Saved.", message.serialize())

    # -----------------------------------------------------------------------

    def test_what_is_missing(self):
        message = swappMessageParagraph("parent", None, "No file.", missing=True, attributes={"class": "hidden"})
        self.assertEqual("missing hidden", message.get_attribute_value("class"))
        self.assertFalse(message.has_attribute("id"))

# ---------------------------------------------------------------------------


class TestSwitchLabel(unittest.TestCase):

    def test_the_switch(self):
        switch = swappSwitchLabel("parent", "the_field", attributes={"form": "the_form"})
        self.assertEqual("label", switch.tag)
        self.assertEqual("switch", switch.get_attribute_value("class"))
        self.assertEqual("the_field", switch.get_attribute_value("for"))
        checkbox = switch.get_child("the_field")
        self.assertEqual("checkbox", checkbox.get_attribute_value("type"))
        self.assertEqual("switch", checkbox.get_attribute_value("role"))
        self.assertEqual("the_field", checkbox.get_attribute_value("name"))
        self.assertEqual("the_form", checkbox.get_attribute_value("form"))
        self.assertFalse(checkbox.has_attribute("checked"))
        self.assertIn("switch-slider", switch.serialize())

    # -----------------------------------------------------------------------

    def test_the_switch_is_on(self):
        switch = swappSwitchLabel("parent", "the_field", checked=True)
        self.assertTrue(switch.get_child("the_field").has_attribute("checked"))

    # -----------------------------------------------------------------------

    def test_the_label_which_names_it(self):
        parent = HTMLNode(None, "parent", "p")
        switch = swappSwitchLabel(parent.identifier, "the_field")
        parent.append_child(switch)
        label = switch.get_text_label("What it is about")
        parent.append_child(label)
        self.assertEqual("the_field", label.get_attribute_value("for"))
        self.assertNotIn("What it is about", switch.serialize())
        self.assertIn("What it is about", parent.serialize())

# ---------------------------------------------------------------------------


class TestPanelsList(unittest.TestCase):

    def test_the_list(self):
        panels = swappPanelsList("parent", "the_list", {"class": "center", "aria-label": "The items"})
        self.assertEqual("ul", panels.tag)
        self.assertEqual("the_list", panels.get_attribute_value("id"))
        self.assertEqual("panels-list center", panels.get_attribute_value("class"))
        self.assertEqual("The items", panels.get_attribute_value("aria-label"))
        self.assertFalse(swappPanelsList("parent", None).has_attribute("id"))

    # -----------------------------------------------------------------------

    def test_the_columns_of_an_item(self):
        panels = swappPanelsList("parent", None)
        item = swappPanelItem(panels.identifier)
        panels.append_child(item)
        self.assertEqual("li", item.tag)
        for width in swappPanelItem.WIDTHS:
            column = item.append_column(width)
            self.assertEqual("flex-item width_{:d}".format(width), column.get_attribute_value("class"))
        # The columns are all in the only child of the item.
        self.assertEqual(1, item.children_size())
        self.assertEqual(len(swappPanelItem.WIDTHS), panels.serialize().count("flex-item"))
        with self.assertRaises(ValueError):
            item.append_column(33)

    # -----------------------------------------------------------------------

    def test_the_name_of_an_item(self):
        item = swappPanelItem("parent")
        column = item.append_column(25)
        label = item.append_name(column, "the_field", "The name", True, {"form": "the_form"})
        self.assertEqual("the_field", label.get_attribute_value("for"))
        content = column.serialize()
        self.assertIn('<p class="panels-name">', content)
        self.assertIn('form="the_form"', content)
        self.assertIn("checked", content)
        # The switch is written before the name.
        self.assertLess(content.index('class="switch"'), content.index("The name"))

# ---------------------------------------------------------------------------


class TestActionsPanel(unittest.TestCase):

    def test_the_panel(self):
        panel = swappActionsPanel("parent", "the_actions")
        self.assertEqual("section", panel.tag)
        self.assertEqual("the_actions", panel.get_attribute_value("id"))
        self.assertEqual("actions-panel", panel.get_attribute_value("class"))
        self.assertFalse(swappActionsPanel("parent").has_attribute("id"))

    # -----------------------------------------------------------------------

    def test_the_actions(self):
        panel = swappActionsPanel("parent")
        cancel = panel.append_action(None, "Cancel", {"data-icon": "cancel"})
        okay = panel.append_action("the_okay", "Okay", {"type": "submit", "class": "success-button"})
        self.assertEqual("button", cancel.get_attribute_value("type"))
        self.assertEqual("submit", okay.get_attribute_value("type"))
        self.assertEqual("action-button success-button", okay.get_attribute_value("class"))
        written = panel.serialize()
        self.assertEqual(2, written.count("<button"))
        self.assertLess(written.find("Cancel"), written.find("Okay"))

# ---------------------------------------------------------------------------


class TestToggleSection(unittest.TestCase):

    def test_the_group(self):
        group = swappToggleSection("parent", "the_group", "the_field", "What it is about", {"class": "center"})
        self.assertEqual("section", group.tag)
        self.assertEqual("the_group", group.get_attribute_value("id"))
        self.assertEqual("toggle-group center", group.get_attribute_value("class"))
        self.assertEqual("radiogroup", group.get_attribute_value("role"))
        self.assertEqual("What it is about", group.get_attribute_value("aria-label"))

    # -----------------------------------------------------------------------

    def test_the_choices(self):
        group = swappToggleSection("parent", None, "the_field", "What it is about")
        left = group.append_choice("view_left", "left", "Left", attributes={"form": "the_form"})
        right = group.append_choice("view_right", "right", "Right", checked=True)
        self.assertEqual("menuitem", left.get_attribute_value("class"))
        self.assertEqual("view_left", left.get_attribute_value("for"))
        radio = left.get_child("view_left")
        self.assertEqual("radio", radio.get_attribute_value("type"))
        self.assertEqual("the_field", radio.get_attribute_value("name"))
        self.assertEqual("left", radio.get_attribute_value("value"))
        self.assertEqual("the_form", radio.get_attribute_value("form"))
        self.assertFalse(radio.has_attribute("checked"))
        self.assertTrue(right.get_child("view_right").has_attribute("checked"))
        self.assertIn("Right", right.serialize())
        self.assertEqual(2, group.children_size())

# ---------------------------------------------------------------------------


class TestLink(unittest.TestCase):

    def test_without_role(self):
        link = swappLink("parent", "the_link", "index.html", "The document")
        self.assertEqual("a", link.tag)
        self.assertEqual("the_link", link.get_attribute_value("id"))
        self.assertEqual("index.html", link.get_attribute_value("href"))
        self.assertFalse(link.has_attribute("class"))
        self.assertFalse(link.has_attribute("download"))
        self.assertIn("The document", link.serialize())

    # -----------------------------------------------------------------------

    def test_the_roles(self):
        for role in swappLink.ROLES:
            with self.subTest(role=role):
                link = swappLink("parent", None, "somewhere", "The text", role)
                # Any screen reader announces a link: no role is written.
                self.assertFalse(link.has_attribute("role"))
                self.assertFalse(link.has_attribute("id"))
                self.assertEqual(role == "download", link.has_attribute("download"))
                if role != "download":
                    self.assertEqual(role + "-link", link.get_attribute_value("class"))

    # -----------------------------------------------------------------------

    def test_its_own_attributes(self):
        link = swappLink("parent", None, "/a.xra", "a.xra", "download", {"download": "a.xra"})
        self.assertEqual("a.xra", link.get_attribute_value("download"))
        link = swappLink("parent", None, "/", "SPPAS", "external", {"target": "_blank", "class": "details"})
        self.assertEqual("external-link details", link.get_attribute_value("class"))
        self.assertEqual("_blank", link.get_attribute_value("target"))

    # -----------------------------------------------------------------------

    def test_an_unknown_role(self):
        with self.assertRaises(ValueError):
            swappLink("parent", None, "somewhere", "The text", "unknown")
