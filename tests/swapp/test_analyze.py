# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_analyze.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Tests of the Analyze application of swapp.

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

from sppas.ui.swapp.app_analyze import swappAnalyzeResponseRecipe
from sppas.ui.swapp.app_analyze import swappAnalyzeWebData
from sppas.ui.swapp.app_analyze.analyze_controller import swappAnalyzeController
from sppas.ui.swapp.app_analyze.analyze_view import MSG_CONSTRUCTION
from sppas.ui.swapp.swapp_base.swapp_help import HELP_TASK
from sppas.ui.swapp.swapp_base.swapp_help_button import HELP_BUTTON_ID
from sppas.ui.swapp.swapp_core.swapp_dispatcher import swappDispatcher
from sppas.ui.swapp.swapp_core.swapps import WEB_APPLICATIONS
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from tests.swapp.page_requests import swappPageFields
from tests.swapp.page_requests import main_of

# ---------------------------------------------------------------------------


class TestAnalyze(unittest.TestCase):
    """The page of Analyze and its help, as the local server serves them."""

    def setUp(self):
        """The entry of Analyze in the registry of the applications."""
        declared = [app for app in WEB_APPLICATIONS if app.bakery is swappAnalyzeWebData]
        self.assertEqual(1, len(declared))
        self.entry = declared[0]

    # -----------------------------------------------------------------------

    def test_the_page_then_its_help(self):
        """The page says it is under construction, and its Help button shows the whole document."""
        with mock.patch.object(swapp_settings, "served_locally", True), \
                mock.patch.object(self.entry, "show", True):
            dispatcher = swappDispatcher()
            self.assertTrue(dispatcher.is_page("analyze.html"))
            recipe = dispatcher.bake_response("analyze.html")
            self.assertIsInstance(recipe, swappAnalyzeResponseRecipe)

            page = recipe.bake({})
            self.assertEqual(200, recipe.status.code)
            self.assertIn(MSG_CONSTRUCTION, main_of(page))

            events = swappPageFields(page).submitted("event_bake", HELP_TASK, HELP_BUTTON_ID)
            helped = main_of(recipe.bake(events))
            self.assertEqual(200, recipe.status.code)
            self.assertNotIn(MSG_CONSTRUCTION, helped)
            self.assertIn("Annex: Mockup of the interface", helped)
            self.assertIn("What the mockup settles, and what it does not", helped)

    # -----------------------------------------------------------------------

    def test_the_image_of_the_card(self):
        """The card of the Dashboard shows the image of Analyze."""
        with mock.patch.object(swapp_settings, "served_locally", True), \
                mock.patch.object(self.entry, "show", True):
            dispatcher = swappDispatcher()
            dashboard = dispatcher.bake_response(dispatcher.get_default_page()).bake({})
            self.assertIn("app_analyze.png", dashboard)

    # -----------------------------------------------------------------------

    def test_unknown_events(self):
        """Events which are not known are answered by the status 205, and by the page."""
        recipe = swappAnalyzeResponseRecipe()
        page = recipe.bake({"event_bake": "unknown"})
        self.assertEqual(205, recipe.status.code)
        self.assertIn(MSG_CONSTRUCTION, main_of(page))

    # -----------------------------------------------------------------------

    def test_the_controller_is_given_a_view(self):
        """Anything else than the view of Analyze is refused."""
        with self.assertRaises(TypeError):
            swappAnalyzeController("view")


if __name__ == "__main__":
    unittest.main()
