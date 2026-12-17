# -*- coding: UTF-8 -*-
"""
:filename: tests.config.test_support.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the check of an update of SPPAS.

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
import io
import json
from unittest.mock import patch

from sppas.core.support import sppasSupportUpdate

# ---------------------------------------------------------------------------


class TestSupportUpdate(unittest.TestCase):
    """The answer of PyPI is simulated: nothing is requested on the network."""

    def setUp(self):
        releases = dict()
        for release in ("5.0.0rc2", "5.0.0", "5.0.4", "5.0.5", "5.1.0", "5.1.2", "5.2.0"):
            releases[release] = list()
        pypi = {"info": {"version": "5.2.0"}, "releases": releases}
        self.__answer = json.dumps(pypi).encode("utf-8")

    # -----------------------------------------------------------------------

    def __get_update_infos(self, installed):
        """Return the update information when the given version is installed."""
        with patch("sppas.core.support.version", return_value=installed):
            with patch("urllib.request.urlopen", return_value=io.BytesIO(self.__answer)):
                return sppasSupportUpdate.get_update_infos()

    # -----------------------------------------------------------------------

    def test_update_in_the_installed_series(self):
        infos = self.__get_update_infos("5.0.4")
        self.assertEqual(infos['installed'], "5.0.4")
        self.assertEqual(infos['latest'], "5.0.5")
        self.assertIs(infos['update'], True)
        self.assertEqual(infos['error'], "")

    # -----------------------------------------------------------------------

    def test_a_newer_series_is_not_an_update(self):
        infos = self.__get_update_infos("5.0.5")
        self.assertEqual(infos['latest'], "5.0.5")
        self.assertIs(infos['update'], False)

        infos = self.__get_update_infos("5.1.2")
        self.assertEqual(infos['latest'], "5.1.2")
        self.assertIs(infos['update'], False)

    # -----------------------------------------------------------------------

    def test_update_in_another_series(self):
        infos = self.__get_update_infos("5.1.0")
        self.assertEqual(infos['latest'], "5.1.2")
        self.assertIs(infos['update'], True)

    # -----------------------------------------------------------------------

    def test_series_not_on_pypi(self):
        infos = self.__get_update_infos("5.3.0")
        self.assertIsNone(infos['latest'])
        self.assertIs(infos['update'], False)
        self.assertEqual(infos['error'], "")
