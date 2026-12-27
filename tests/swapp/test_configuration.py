# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_configuration.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the page Configuration of swapp, on the machine of the person and on the web service.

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
from html.parser import HTMLParser

from sppas.core.config import cfg
from sppas.core.config import lgs
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.pages import configuration_view
from sppas.ui.swapp.pages.configuration_maker import swappConfigurationResponseRecipe

# ---------------------------------------------------------------------------

# The post of the Save button, with the level Debug chosen.
SAVE_DEBUG = {"event_bake": "handle_configuration_save",
              "configuration_log_level": "10"}

# ---------------------------------------------------------------------------


class swappSectionReader(HTMLParser):
    """Read the titles of a page, and the attributes of its fields."""

    def __init__(self, page: str):
        """Read the given page.

        :param page: (str) The HTML of a page

        """
        super(swappSectionReader, self).__init__(convert_charrefs=True)
        self.titles = list()
        self.fields = dict()
        self.__sections = list()
        self.__title = ""
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        _attributes = dict(attrs)
        if tag == "section":
            self.__sections.append(_attributes.get("id", ""))
        elif tag in ("h2", "h3"):
            self.__title = tag
        elif tag == "input" and "id" in _attributes:
            self.fields[_attributes["id"]] = _attributes

    def handle_endtag(self, tag):
        if tag == "section":
            self.__sections.pop()
        elif tag == self.__title:
            self.__title = ""

    def handle_data(self, data):
        if self.__title != "" and len(self.__sections) > 0:
            self.titles.append((self.__title, tuple(self.__sections), data.strip()))

# ---------------------------------------------------------------------------


class TestLogLevel(unittest.TestCase):
    """The level of the log is changed on the machine of the person only."""

    def test_the_journal_on_the_machine(self):
        """The levels of the Journal can be chosen."""
        with mock.patch.object(swapp_settings, "served_locally", True):
            page = swappConfigurationResponseRecipe().bake({})
        fields = swappSectionReader(page).fields
        for level in ("10", "20", "30"):
            self.assertNotIn("disabled", fields["configuration_log_" + level])

    # -----------------------------------------------------------------------

    def test_the_journal_on_the_web_service(self):
        """The levels of the Journal can be chosen: the button which saves is the one disabled."""
        with mock.patch.object(swapp_settings, "served_locally", False):
            page = swappConfigurationResponseRecipe().bake({})
        fields = swappSectionReader(page).fields
        for level in ("10", "20", "30"):
            self.assertNotIn("disabled", fields["configuration_log_" + level])

    # -----------------------------------------------------------------------

    def test_the_choice_of_the_level(self):
        """Each level is a radio button with its own label, and only the current one is checked."""
        for current in (10, 20, 30):
            with mock.patch.object(type(cfg), "log_level", current):
                page = swappConfigurationResponseRecipe().bake({})
            fields = swappSectionReader(page).fields
            for level in (10, 20, 30):
                field = fields["configuration_log_" + str(level)]
                self.assertEqual("radio", field["type"])
                self.assertEqual("configuration_log_level", field["name"])
                self.assertEqual(str(level), field["value"])
                self.assertEqual(level == current, "checked" in field)
                self.assertIn('<label for="configuration_log_' + str(level) + '">', page)
        self.assertIn('role="radiogroup" aria-labelledby="configuration_journal_title"', page)
        self.assertIn('<h3 id="configuration_journal_title">', page)

    # -----------------------------------------------------------------------

    def test_a_level_posted_on_the_machine(self):
        """The level posted is the one of the configuration and of the log."""
        with mock.patch.object(swapp_settings, "served_locally", True), \
                mock.patch.object(cfg, "set_interoperability"), \
                mock.patch.object(cfg, "save"), \
                mock.patch.object(cfg, "set_log_level") as cfg_level, \
                mock.patch.object(lgs, "set_log_level") as lgs_level:
            swappConfigurationResponseRecipe().bake(dict(SAVE_DEBUG))
        cfg_level.assert_called_once_with(10)
        lgs_level.assert_called_once_with(10)

    # -----------------------------------------------------------------------

    def test_a_level_posted_on_the_web_service(self):
        """A level posted anyway changes neither the configuration nor the log."""
        with mock.patch.object(swapp_settings, "served_locally", False), \
                mock.patch.object(cfg, "set_interoperability"), \
                mock.patch.object(cfg, "save"), \
                mock.patch.object(cfg, "set_log_level") as cfg_level, \
                mock.patch.object(lgs, "set_log_level") as lgs_level:
            swappConfigurationResponseRecipe().bake(dict(SAVE_DEBUG))
        cfg_level.assert_not_called()
        lgs_level.assert_not_called()


# ---------------------------------------------------------------------------


class TestConfigurationSections(unittest.TestCase):
    """The settings of the user are a section, which holds a section for each family."""

    def test_the_titles_of_the_sections(self):
        """The settings of the user have a title of level 2, and each family has one of level 3."""
        page = swappConfigurationResponseRecipe().bake({})
        settings = "configuration_settings"
        expected = [
            ("h2", (settings,), configuration_view.MSG_SETTINGS),
            ("h3", (settings, "configuration_files"), configuration_view.MSG_FILES),
            ("h3", (settings, "configuration_journal"), configuration_view.MSG_JOURNAL),
            ("h3", (settings, "configuration_process"), configuration_view.MSG_PROCESS),
            ("h2", ("configuration_elsewhere",), configuration_view.MSG_ELSEWHERE)
        ]
        titles = [title for title in swappSectionReader(page).titles if title[1][0].startswith("configuration_")]
        self.assertEqual(expected, titles)
        self.assertNotIn("<fieldset", page)

# ---------------------------------------------------------------------------


class TestConfigurationOnline(unittest.TestCase):
    """Served by the web service, the configuration cannot be saved."""

    def test_the_save_button_on_the_web_service(self):
        """Online, the button which saves is disabled, and the page says why; on the machine, it is not."""
        with mock.patch.object(swapp_settings, "served_locally", False):
            page = swappConfigurationResponseRecipe().bake({})
        self.assertIsNotNone(re.search(r'<button[^>]*value="handle_configuration_save"[^>]*disabled', page))
        self.assertIn("SPPAS online does not allow the configuration to be customized.", page)

        with mock.patch.object(swapp_settings, "served_locally", True):
            page = swappConfigurationResponseRecipe().bake({})
        self.assertIsNone(re.search(r'<button[^>]*value="handle_configuration_save"[^>]*disabled', page))
        self.assertNotIn("SPPAS online does not allow the configuration to be customized.", page)

    def test_nothing_is_saved_on_the_web_service(self):
        """A save posted anyway changes nothing of the configuration, and writes nothing."""
        with mock.patch.object(swapp_settings, "served_locally", False), \
                mock.patch.object(cfg, "set_interoperability") as interoperability, \
                mock.patch.object(cfg, "save") as save, \
                mock.patch.object(cfg, "set_log_level"), \
                mock.patch.object(lgs, "set_log_level"):
            swappConfigurationResponseRecipe().bake(dict(SAVE_DEBUG))
        interoperability.assert_not_called()
        save.assert_not_called()


if __name__ == "__main__":
    unittest.main()
