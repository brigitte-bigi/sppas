"""
:filename: test_swapp_dispatcher.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Test what the dispatcher of swapp serves.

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
from unittest import mock

from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.swapp_core.swapps import WEB_APPLICATIONS
from sppas.ui.swapp.swapp_core.swapp_dispatcher import swappDispatcher
from sppas.ui.swapp.app_test.app_test import swappTestsWebData
from sppas.ui.swapp.app_test.tests_maker import swappTestsResponseRecipe
from sppas.core.coreutils import sppasKeyError
from sppas.ui.swapp.swapp_core.swapp_app_info import swappWebApplicationInfo
from sppas.ui.swapp.swapp_core.swapp_page_info import swappWebPageInfo
from sppas.ui.swapp.app_setup import swappSetupWebData
from sppas.ui.swapp.app_dashboard import swappDashboardWebData
from sppas.ui.swapp.pages import swappAboutResponseRecipe
from sppas.ui.swapp.pages import swappFeedbackResponseRecipe
from sppas.ui.swapp.pages import swappNotFoundResponseRecipe

# ---------------------------------------------------------------------------


class TestAppInDevelopment(unittest.TestCase):
    """An app the registry declares with show set to False does not work."""

    def setUp(self):
        self.entry = None
        for web_app in WEB_APPLICATIONS:
            if web_app.bakery is swappTestsWebData:
                self.entry = web_app
        self.assertIsNotNone(self.entry)

    def test_not_served_wherever_it_is(self):
        """Locally or online, none of its pages is served, and none is baked at start."""
        for local in (True, False):
            with self.subTest(served_locally=local):
                with mock.patch.object(swapp_settings, "served_locally", local), \
                        mock.patch.object(self.entry, "show", False):
                    dispatcher = swappDispatcher()
                    for page_name in ("test.html", "test_files.html", "test_options.html", "test_filters.html",
                                      "test_process.html"):
                        self.assertFalse(dispatcher.is_page(page_name))
                        self.assertNotIsInstance(dispatcher.bake_response(page_name), swappTestsResponseRecipe)
                    self.assertNotIn("test.html", dispatcher.create_pages())

    def test_served_when_shown(self):
        """The same app, declared with show set to True, is served."""
        with mock.patch.object(swapp_settings, "served_locally", True), \
                mock.patch.object(self.entry, "show", True):
            dispatcher = swappDispatcher()
            self.assertTrue(dispatcher.is_page("test.html"))
            self.assertIsInstance(dispatcher.bake_response("test.html"), swappTestsResponseRecipe)


# ---------------------------------------------------------------------------


class TestPageOfTheMachine(unittest.TestCase):
    """The Journal is a page of the machine: a web service does not serve it."""

    def test_the_journal(self):
        """Online, journal.html is not served; locally, it is."""
        with mock.patch.object(swapp_settings, "served_locally", False):
            self.assertFalse(swappDispatcher().is_page("journal.html"))
        with mock.patch.object(swapp_settings, "served_locally", True):
            self.assertTrue(swappDispatcher().is_page("journal.html"))


# ---------------------------------------------------------------------------


class TestGivenAppsAndPages(unittest.TestCase):
    """The dispatcher serves the apps and the pages it is given, those of SPPAS by default."""

    def setUp(self):
        self.apps = [swappWebApplicationInfo("Setup", swappSetupWebData, True)]
        self.pages = [swappWebPageInfo(swappFeedbackResponseRecipe, True)]
        self.setup_page = swappSetupWebData().get_default_page()
        self.dashboard_page = swappDashboardWebData().get_default_page()

    def test_the_apps_and_the_pages_of_sppas(self):
        with mock.patch.object(swapp_settings, "served_locally", True):
            dispatcher = swappDispatcher()
            for page_name in (self.dashboard_page, self.setup_page,
                              swappAboutResponseRecipe.page(), swappFeedbackResponseRecipe.page()):
                self.assertTrue(dispatcher.is_page(page_name))

    def test_the_given_apps_and_pages(self):
        with mock.patch.object(swapp_settings, "served_locally", True):
            dispatcher = swappDispatcher("Setup", self.apps, self.pages)
            self.assertTrue(dispatcher.is_page(self.setup_page))
            self.assertTrue(dispatcher.is_page(swappFeedbackResponseRecipe.page()))
            self.assertIsInstance(dispatcher.bake_response(swappFeedbackResponseRecipe.page()),
                                  swappFeedbackResponseRecipe)
            # What is not given is not served.
            self.assertFalse(dispatcher.is_page(self.dashboard_page))
            self.assertFalse(dispatcher.is_page(swappAboutResponseRecipe.page()))
            self.assertIsInstance(dispatcher.bake_response(swappAboutResponseRecipe.page()),
                                  swappNotFoundResponseRecipe)
            # The app swapp is entered by is not given: only the page of the
            # served app is baked at start.
            self.assertEqual([self.setup_page], list(dispatcher.create_pages().keys()))

    def test_the_name_of_an_app_not_given(self):
        with self.assertRaises(sppasKeyError):
            swappDispatcher("Dashboard", self.apps, self.pages)


if __name__ == "__main__":
    unittest.main()
