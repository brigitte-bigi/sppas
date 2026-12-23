# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_swapp_deposit.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unit tests of what a page holds of the deposit space.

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

    TE30, TE32, TE34, TE36, TE48 and TE49 of the dossier "A deposit folder for
    files which have to travel": the container shown to a person, what the page
    asks, and what SPPAS does when it starts.

"""

from __future__ import annotations
import json
import os
import re
import shutil
import socket
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock
from unittest.mock import patch

from whakerpy.htmlmaker import HTMLTree

from sppas.core.coreutils import sppasTypeError
from sppas.ui.swapp import main_app
from sppas.ui.swapp.main_app import sppasWebApp
from sppas.ui.swapp.main_comm import swappCommServer
from sppas.ui.swapp.services.deposit import deposit_manager
from sppas.ui.swapp.services.deposit.deposit_folder import swappSpaceFolder
from sppas.ui.swapp.services.deposit.deposit_manager import swappDepositManager
from sppas.ui.swapp.services.deposit.deposit_settings import swappDepositSettings
from sppas.ui.swapp.services.deposit.deposit_space import swappDepositSpace
from sppas.ui.swapp.services.deposit.deposit_view import swappDurationView
from sppas.ui.swapp.services.deposit.deposit_view import MSG_CLOSE
from sppas.ui.swapp.services.deposit.deposit_view import MSG_DELETED
from sppas.ui.swapp.services.deposit.deposit_view import MSG_KEEP
from sppas.ui.swapp.swapp_base.swapp_response import swappBaseResponse
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from tests.swapp.page_requests import swappPageFields

# ---------------------------------------------------------------------------

MINUTE = 60.

# The files of a person go online: the tests are the ones of a server.
ONLINE = patch.object(swapp_settings, "served_locally", False)

# ---------------------------------------------------------------------------


def setUpModule():
    """Have SPPAS served by a server, as long as a test does not say otherwise."""
    ONLINE.start()


def tearDownModule():
    """Give the settings of swapp back as they were."""
    ONLINE.stop()

# ---------------------------------------------------------------------------


class DepositSpaceForTests(swappDepositSpace):
    """The deposit space the base of the responses creates, in the folder of a test."""

    settings = None

    def __init__(self):
        super(DepositSpaceForTests, self).__init__(DepositSpaceForTests.settings)

# ---------------------------------------------------------------------------


class ResponseForTests(swappBaseResponse):
    """The response of an app, which notes what it is asked."""

    def __init__(self):
        self.asked = list()
        super(ResponseForTests, self).__init__(name=None)

    def _process_events(self, events, **kwargs) -> bool:
        self.asked.append(events)
        return True

# ---------------------------------------------------------------------------


class TestDurationView(unittest.TestCase):
    """TE30. What the view builds, of a folder and of numbers."""

    def setUp(self):
        self.view = swappDurationView(HTMLTree("test_deposit").body_main.identifier, 30. * MINUTE, 5. * MINUTE)

    # -----------------------------------------------------------------------

    def shown(self, *args) -> str:
        """Return the container built with the given values."""
        self.view.populate_tree_content(*args)
        return self.view.node.serialize()

    # -----------------------------------------------------------------------

    def test_te30_with_no_deposit_folder(self):
        """TE30. How long files stay after their last use, and no warning."""
        shown = self.shown()
        self.assertEqual(1, shown.count("<p"))
        self.assertIn("30", shown)
        self.assertNotIn("<dialog", shown)
        self.assertNotIn("<p hidden", shown)
        self.assertIn('data-deposit-folder=""', shown)

    # -----------------------------------------------------------------------

    def test_te30_with_a_deposit_folder(self):
        """TE30. The values as they were given, the three sentences, and the warning with its two controls. C15"""
        shown = self.shown("deposit_1_0123abcd", 1234.5)
        for value in ('data-deposit-folder="deposit_1_0123abcd"', 'data-time-left="1234.5"',
                      'data-warned-before="300.0"', 'role="status"', 'role="alertdialog"'):
            self.assertEqual(1, shown.count(value), value)

        # One sentence is shown, and the others are hidden.
        status = shown[shown.find('role="status"'):shown.find("<dialog")]
        sentences = re.findall(r"<p\b[^>]*>", status)
        self.assertEqual(3, len(sentences))
        self.assertEqual([False, True, True], ["hidden" in one for one in sentences])
        self.assertIn(MSG_DELETED, status)

        # The dialog is closed, a sentence names it, and the first control is the one which keeps the files.
        dialog = shown[shown.find("<dialog"):shown.find("</dialog>")]
        self.assertNotIn("open", re.findall(r"<dialog\b[^>]*>", dialog)[0])
        named = re.findall(r'aria-labelledby="([^"]*)"', dialog)[0]
        self.assertEqual(1, shown.count(' id="' + named + '"'))
        controls = re.findall(r"<button\b[^>]*>", dialog)
        self.assertEqual(2, len(controls))
        self.assertLess(dialog.find(MSG_KEEP), dialog.find(MSG_CLOSE))
        for control in controls:
            self.assertIn('type="button"', control)

        # It adds nothing to what the form it stands in sends.
        self.assertNotIn("<form", shown)
        fields = swappPageFields("<form id=\"app\">" + shown + "</form>")
        self.assertEqual(dict(), fields.fields_of("app"))
        self.assertEqual(dict(), fields.hidden())

    # -----------------------------------------------------------------------

    def test_te30_built_again(self):
        """TE30. The same values give the same container, and nothing is left of what was given before."""
        without = self.shown()
        first = self.shown("deposit_1_0123abcd", 1234.5)
        self.assertEqual(first, self.shown("deposit_1_0123abcd", 1234.5))
        self.assertNotIn("0123abcd", self.shown("deposit_2_ffffffff", 5.))
        self.assertEqual(without, self.shown())

    # -----------------------------------------------------------------------

    def test_te30_what_is_given_is_not_written_as_html(self):
        """TE30. A name which is not the one of a folder writes nothing in the page."""
        shown = self.shown('"><script>', 5.)
        self.assertNotIn("<script", shown)
        with self.assertRaises(sppasTypeError):
            self.shown(5, 5.)
        with self.assertRaises(sppasTypeError):
            self.shown("deposit_1_0123abcd", "5")

# ---------------------------------------------------------------------------


class TestDepositManager(unittest.TestCase):
    """TE32, TE34 and TE36. What the page asks, and what is answered."""

    def setUp(self):
        self.settings = swappDepositSettings()
        self.settings.space = tempfile.mkdtemp(prefix="test_deposit_")
        self.space = swappDepositSpace(self.settings)
        self.space_folder = swappSpaceFolder(self.settings)
        self.manager = swappDepositManager(HTMLTree("test_deposit").body_main.identifier, self.space)
        self.folder, _ = self.space.ask_for_deposit_folder()

        DepositSpaceForTests.settings = self.settings
        self.patcher = patch.object(deposit_manager, "swappDepositSpace", DepositSpaceForTests)
        self.patcher.start()

    def tearDown(self):
        self.patcher.stop()
        shutil.rmtree(self.settings.space, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_te32_the_container_is_not_a_use(self):
        """TE32. The folder runs out at its hour, however many times the page is shown. C12"""
        before = time.time() - 10. * MINUTE
        self.space_folder.set_last_use(self.folder, before)
        for i in range(5):
            shown = self.manager.container(self.folder).serialize()
            left = float(re.findall(r'data-time-left="([^"]*)"', shown)[0])
            self.assertAlmostEqual(self.settings.duration - 10. * MINUTE, left, delta=2.)
        self.assertEqual(before, self.space_folder.last_use(self.folder))

    # -----------------------------------------------------------------------

    def test_te34_what_the_page_sends_is_answered(self):
        """TE34. The time which is left, then the whole duration once the folder was kept."""
        before = time.time() - 10. * MINUTE
        self.space_folder.set_last_use(self.folder, before)

        answered = self.manager.answer({"task": "deposit_time_left", "deposit_folder": self.folder})
        self.assertEqual(["time_left"], list(answered))
        self.assertAlmostEqual(self.settings.duration - 10. * MINUTE, answered["time_left"], delta=2.)
        self.assertEqual(before, self.space_folder.last_use(self.folder))

        answered = self.manager.answer({"task": "deposit_keep", "deposit_folder": self.folder})
        self.assertAlmostEqual(self.settings.duration, answered["time_left"], delta=2.)

    # -----------------------------------------------------------------------

    def test_te34bis_a_folder_which_has_nothing_left(self):
        """TE34. Zero when it is out of date, is absent, or is anything else than a name."""
        self.space_folder.set_last_use(self.folder, time.time() - self.settings.duration - MINUTE)
        for task in ("deposit_keep", "deposit_time_left"):
            for folder in (self.folder, "", "..", "/etc", 5, None, list(), dict()):
                with self.subTest(task=task, folder=folder):
                    self.assertEqual({"time_left": 0.}, self.manager.answer({"task": task, "deposit_folder": folder}))
            self.assertEqual({"time_left": 0.}, self.manager.answer({"task": task}))

    # -----------------------------------------------------------------------

    def test_te34ter_a_request_which_is_not_for_this_domain(self):
        """TE34. It carries neither task: it is not answered, and nothing is done."""
        for events in (dict(), {"task": "send"}, {"task": 5}, {"task": list()}, {"deposit_folder": self.folder}, None):
            with self.subTest(events=events):
                self.assertFalse(swappDepositManager.is_a_task(events))
                self.assertEqual(dict(), self.manager.answer(events))

    # -----------------------------------------------------------------------

    def test_te36_the_app_is_asked_nothing(self):
        """TE36. The page of an app sends the two requests: they are answered before the app. RO11"""
        self.space_folder.set_last_use(self.folder, time.time() - 10. * MINUTE)
        left = {"deposit_time_left": self.settings.duration - 10. * MINUTE, "deposit_keep": self.settings.duration}
        for task in ("deposit_time_left", "deposit_keep"):
            with self.subTest(task=task):
                response = ResponseForTests()
                response.bake({"task": task, "deposit_folder": self.folder}, {"Accept": "application/json"})
                self.assertEqual(200, response.status.code)
                self.assertAlmostEqual(left[task], json.loads(response.get_data())["time_left"], delta=2.)
                self.assertEqual(list(), response.asked)

        response = ResponseForTests()
        response.bake({"task": "send"}, {"Accept": "application/json"})
        self.assertEqual(1, len(response.asked))
        self.assertEqual([self.folder], os.listdir(self.settings.space))

    # -----------------------------------------------------------------------

    def test_te48_served_locally_no_end_is_shown(self):
        """TE48. The container is there, and holds nothing: no sentence, no warning, no folder to follow."""
        for local in (True, False):
            for folder in ("", self.folder):
                with self.subTest(served_locally=local, folder=folder), \
                        patch.object(swapp_settings, "served_locally", local):
                    manager = swappDepositManager(HTMLTree("test_deposit").body_main.identifier)
                    shown = manager.container(folder).serialize()
                    self.assertIn("deposit-duration", shown)
                    self.assertEqual(local is False, "<p" in shown)
                    self.assertEqual(local is False, "data-deposit-folder" in shown)
                    self.assertEqual(local is False and len(folder) > 0, "<dialog" in shown)

# ---------------------------------------------------------------------------


class TestStartOfSPPAS(unittest.TestCase):
    """TE49. What SPPAS does of the deposit folders of the run before, when it starts."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="test_deposit_")
        self.trash = os.path.join(self.root, "trash")
        os.mkdir(self.trash)

        # A port nobody listens to: no other SPPAS is running.
        with socket.socket() as free:
            free.bind(("127.0.0.1", 0))
            self.port = free.getsockname()[1]

        self.patchers = [
            patch.object(tempfile, "tempdir", self.root),
            patch("sppas.core.coreutils.trash.paths", Mock(trash=self.trash)),
            patch.object(swapp_settings, "served_locally", True),
            patch.object(swapp_settings, "hport", swapp_settings.hport),
            patch.object(swapp_settings, "shost", "127.0.0.1"),
            patch.object(swapp_settings, "sport", self.port),
            patch.object(sppasWebApp, "swappServer"),
            patch.object(main_app, "swappCommServer"),
            patch.object(main_app, "swappTraceHandler"),
            patch.object(main_app, "swapp_notify"),
            patch.object(main_app.logging, "getLogger")
        ]
        for patcher in self.patchers:
            patcher.start()

        self.folder, _ = swappDepositSpace().ask_for_deposit_folder()
        swappDepositSpace().put(self.folder, "a.txt", b"not saved")

    def tearDown(self):
        for patcher in reversed(self.patchers):
            patcher.stop()
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_te49_the_folders_go_to_the_trash(self):
        """TE49. They are there before the app is given its pages, and a new folder can be asked for."""
        stood = list()
        sppasWebApp.swappServer.return_value.create_pages.side_effect = \
            lambda name: stood.append(swappDepositSpace().is_in_duration(self.folder))

        sppasWebApp()

        self.assertEqual([False], stood)
        moved = os.path.join(self.trash, os.listdir(self.trash)[0], self.folder, "a.txt")
        with open(moved, "rb") as fd:
            self.assertEqual(b"not saved", fd.read())
        folder, _ = swappDepositSpace().ask_for_deposit_folder()
        sppasWebApp()
        self.assertFalse(swappDepositSpace().is_in_duration(folder))

    # -----------------------------------------------------------------------

    def test_te49bis_another_sppas_is_running(self):
        """TE49. The folders are the ones its pages work on: they stay."""
        other = swappCommServer("127.0.0.1", self.port)
        listening = threading.Thread(target=other.start, daemon=True)
        listening.start()
        self.assertTrue(other.wait_ready())
        try:
            sppasWebApp()
        finally:
            other.shutdown()
            listening.join(timeout=5.)

        self.assertTrue(swappDepositSpace().is_in_duration(self.folder))
        self.assertEqual(list(), os.listdir(self.trash))

    # -----------------------------------------------------------------------

    def test_te49ter_the_folders_cannot_be_moved(self):
        """TE49. It is said in the log, SPPAS starts, and the folders stay."""
        with patch("sppas.core.coreutils.trash.shutil.move", side_effect=PermissionError("denied")), \
                patch.object(main_app.logging, "error") as said:
            sppasWebApp()
        self.assertEqual(1, said.call_count)
        self.assertEqual(1, sppasWebApp.swappServer.return_value.create_pages.call_count)
        self.assertTrue(swappDepositSpace().is_in_duration(self.folder))

# ---------------------------------------------------------------------------


if __name__ == "__main__":
    unittest.main()
