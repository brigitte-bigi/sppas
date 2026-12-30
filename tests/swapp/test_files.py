# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_files.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the provision of files, and of giving them back.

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

    TE1 to TE22 of the dossier "Providing files, and giving them back".
    TE1 to TE15 need nothing at all. TE16 and TE17 need the deposit API,
    TE18 and TE19 a disk, TE20 to TE22 the domain of the workspaces.
    TE29 and TE30 run with the deposit API absent.

"""

from __future__ import annotations
import unittest
import html
import io
import os
import shutil
import tempfile
import time
from unittest import mock

from whakerpy.htmlmaker import HTMLTree

from sppas.core.coreutils import sppasTypeError
from sppas.src.wkps import sppasWorkspace
from sppas.src.wkps import States
from sppas.src.wkps import FileRoot
from sppas.src.wkps import sppasCatReference

from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.services.deposit.deposit_folder import swappSpaceFolder
from sppas.ui.swapp.services.deposit.deposit_settings import swappDepositSettings
from sppas.ui.swapp.services.deposit.deposit_space import swappDepositSpace

from sppas.ui.swapp.services.files.files_acceptance import swappDepositAcceptance
from sppas.ui.swapp.services.files.files_acceptance import MSG_HIDDEN_FILE
from sppas.ui.swapp.services.files.files_feeding import swappDataFiles
from sppas.ui.swapp.services.files.files_deposit import swappFilesDeposit
from sppas.ui.swapp.services.files.files_workspace import swappWorkspaceFiles
from sppas.ui.swapp.services.files.files_handing import swappAppExchange
from sppas.ui.swapp.services.files.files_chooser import swappFileChooser
from sppas.ui.swapp.services.files.files_chooser import MSG_NO_CHOOSER
from sppas.ui.swapp.services.files.files_provision import swappFileProvision
from sppas.ui.swapp.services.files.files_provision import MSG_NO_DEPOSIT_FOLDER
from sppas.ui.swapp.services.files.files_delivery import swappResultDelivery
from sppas.ui.swapp.services.files.files_record import swappFilesRecord
from sppas.ui.swapp.services.files.files_view import swappDepositView
from sppas.ui.swapp.services.files.files_controller import MSG_ACCEPTED_HERE
from sppas.ui.swapp.services.files.files_controller import MSG_FAILED
from sppas.ui.swapp.services.files.files_controller import MSG_NOT_READ
from sppas.ui.swapp.services.files.files_view import MSG_TREATED
from sppas.ui.swapp.services.files.files_view import MSG_ONE_EXPECTED
from sppas.ui.swapp.services.files.files_manager import swappFilesManager
from sppas.ui.swapp.services.files.files_manager import MSG_NO_WINDOW
from sppas.ui.swapp.services.files.files_view import MSG_ADDED
from sppas.ui.swapp.services.files.files_view import MSG_REFUSED
from sppas.ui.swapp.services.files.files_view import MSG_DEPOSITED
from sppas.ui.swapp.services.files.files_view import MSG_GIVE_AGAIN
from sppas.ui.swapp.services.files.files_manager import swappFilesManager
from sppas.ui.swapp.services.files.files_record import TASKS
from sppas.ui.swapp.services.files.files_record import TASK_ONE_FILE
from sppas.ui.swapp.services.files.files_controller import swappFilesController

from tests.swapp.page_requests import swappPageFields
from tests.swapp.page_requests import files_request
from tests.swapp.page_requests import file_request

# ---------------------------------------------------------------------------

# What is deposited is limited online: the tests are the ones of a server.
ONLINE = mock.patch.object(swapp_settings, "served_locally", False)

# ---------------------------------------------------------------------------


def setUpModule():
    """Have SPPAS served by a server, as long as a test does not say otherwise."""
    ONLINE.start()


def tearDownModule():
    """Give the settings of swapp back as they were."""
    ONLINE.stop()

# ---------------------------------------------------------------------------


def files_of(workspace):
    """Give every file of a workspace, whatever its state.

    The three levels are walked because a workspace gives its files by
    state and not as a whole: what is handed has to be seen entirely, the
    promise being that it holds the checked files *and them only*.

    """
    return [fn for fp in workspace.get_paths() for fr in fp for fn in fr]

# ---------------------------------------------------------------------------


def text_of(view):
    """Give what a view built, as it will be sent.

    The one line to change the day a view gives back its tree otherwise.

    """
    return view.serialize()

# ---------------------------------------------------------------------------


def sending_control(view):
    """Give the control which sends, as the view wrote it.

    :param view: (swappDepositView) A view which was populated
    :return: (str) The opening tag of the button, or an empty string

    """
    for line in text_of(view).split("\n"):
        if 'name="send"' in line:
            return line
    return ""

# ---------------------------------------------------------------------------


class TestDepositAcceptance(unittest.TestCase):
    """TE1 to TE7. It reads nothing: no deposit folder, no API, no workspace."""

    def setUp(self):
        self.acceptance = swappDepositAcceptance()

    # -----------------------------------------------------------------------

    def test_te1_what_is_accepted_is_said_before_anything_is_given(self):
        """TE1. It depends on no file and on no deposit: the same answer is
        given before anything has been fed and after. B7, B8

        """
        said = self.acceptance.what_is_accepted()
        self.assertTrue(len(said) > 0)

        deposit = swappDataFiles()
        deposit.feed("a.wav", 1024)
        self.assertEqual(said, self.acceptance.what_is_accepted())

    # -----------------------------------------------------------------------

    def test_te2_a_name_already_taken(self):
        """TE2. The first of the name stays and the second is refused, and the
        reason is given with the refusal. C12

        """
        deposit = swappDataFiles()
        deposit.feed("a.wav", 1024)

        accepted, reason = self.acceptance.accepts("a.wav", deposit)
        self.assertFalse(accepted)
        self.assertTrue(len(reason) > 0)

        accepted, reason = self.acceptance.accepts("b.wav", deposit)
        self.assertTrue(accepted)
        self.assertEqual("", reason)

    # -----------------------------------------------------------------------

    def test_te60_a_name_which_begins_with_a_dot(self):
        """TE60. It is refused when the file is added, with its reason. C16"""
        for name in (".session", ".a.wav", " .a.wav"):
            self.assertEqual((False, MSG_HIDDEN_FILE), self.acceptance.accepts(name, swappDataFiles()))
        self.assertEqual((True, ""), self.acceptance.accepts("a.b.wav", swappDataFiles()))

    # -----------------------------------------------------------------------

    def test_te4_a_size(self):
        """TE4. Beyond what the machine accepts is refused; one under it
        passes. The bound is the deposit API's, and is relayed. C4

        """
        bound = self.acceptance.what_is_accepted()["size"]
        self.assertTrue(self.acceptance.accepts_size(bound - 1))
        self.assertTrue(self.acceptance.accepts_size(bound))
        self.assertFalse(self.acceptance.accepts_size(bound + 1))

    # -----------------------------------------------------------------------

    def test_te5_a_volume(self):
        """TE5. Beyond the volume of one deposit is refused; one under it
        passes. C4

        """
        bound = self.acceptance.what_is_accepted()["volume"]
        self.assertTrue(self.acceptance.accepts_volume(bound - 1))
        self.assertTrue(self.acceptance.accepts_volume(bound))
        self.assertFalse(self.acceptance.accepts_volume(bound + 1))

    # -----------------------------------------------------------------------

    def test_te6_a_count_of_deposits(self):
        """TE6. Refused beyond the number of deposits, and the refusal says
        when to come back. Neither the bound nor the hour is invented here. C4

        """
        accepted, when = self.acceptance.accepts_one_more_deposit()
        if accepted is False:
            self.assertTrue(when > 0.)
        else:
            self.assertEqual(0., when)

    # -----------------------------------------------------------------------

    def test_te7_a_content_which_says_an_executable(self):
        """TE7. Read on the bytes and not on the name: the only check of this
        class which needs a content. T01

        """
        self.assertFalse(self.acceptance.accepts_content(b"MZ\x90\x00"))
        self.assertFalse(self.acceptance.accepts_content(b"\x7fELF\x02\x01"))
        self.assertFalse(self.acceptance.accepts_content(b"#!/bin/sh\necho"))
        self.assertTrue(self.acceptance.accepts_content(b"RIFF\x00\x00\x00\x00WAVE"))

# ---------------------------------------------------------------------------


class TestDeposit(unittest.TestCase):
    """TE8 to TE11. What is fed, before anything has traveled."""

    def setUp(self):
        self.deposit = swappDataFiles()

    # -----------------------------------------------------------------------

    def test_te8_a_file_fed_in_raises_the_volume(self):
        """TE8. By its size, and by nothing else. T08"""
        self.assertEqual(0, self.deposit.volume())

        self.deposit.feed("a.wav", 1024)
        self.assertEqual(1024, self.deposit.volume())

        self.deposit.feed("b.wav", 512)
        self.assertEqual(1536, self.deposit.volume())

    # -----------------------------------------------------------------------

    def test_te9_a_file_taken_back_lowers_it(self):
        """TE9. And taking back what was never fed does nothing wrong. T09"""
        self.deposit.feed("a.wav", 1024)
        self.deposit.feed("b.wav", 512)

        self.deposit.take_back("a.wav")
        self.assertEqual(512, self.deposit.volume())

        self.deposit.take_back("never_fed.wav")
        self.assertEqual(512, self.deposit.volume())

        self.deposit.take_back("b.wav")
        self.assertEqual(0, self.deposit.volume())

    # -----------------------------------------------------------------------

    def test_te10_what_is_to_be_given_keeps_its_order(self):
        """TE10. The order it was fed in, and not another. T08"""
        for name in ("c.wav", "a.wav", "b.TextGrid"):
            self.deposit.feed(name, 10)

        self.assertEqual(["c.wav", "a.wav", "b.TextGrid"],
                         [f.name for f in self.deposit.files])

    # -----------------------------------------------------------------------

    def test_te11_nothing_of_a_content_travels_while_she_feeds(self):
        """TE11. What is held is a name and a size. A test which found a
        content here would have found RO8 broken.

        """
        self.deposit.feed("a.wav", 1024)

        for fed in self.deposit.files:
            self.assertEqual("", fed.content)

# ---------------------------------------------------------------------------


class TestViews(unittest.TestCase):
    """TE12 and TE13. A view is given a state and builds a tree."""

    def setUp(self):
        # The identifier an app gives: the node of its page the container is
        # built under. It is read from a tree of its own, and written nowhere
        # here -- append_child() refuses a node which was built under another
        # parent, and a value copied is a value which will differ from itself.
        self.parent = HTMLTree("test_files").body_main.identifier

    # -----------------------------------------------------------------------

    def test_te12_a_view_shows_what_the_state_says(self):
        """TE12. What that state said, and nothing more: no refusal it
        invented, no total it counted. D1

        """
        record = swappFilesRecord()
        record.reachable = False
        record.fed = [("a.wav", 1024), ("b.TextGrid", 512)]

        view = swappDepositView(self.parent)
        view.populate_tree_content(record)
        shown = text_of(view)

        self.assertIn("a.wav", shown)
        self.assertIn("b.TextGrid", shown)
        self.assertNotIn("refus", shown.lower())

    # -----------------------------------------------------------------------

    def test_te13_a_state_which_says_nothing(self):
        """TE13. Gives a tree which says nothing. A view which counted a total
        or invented a refusal is caught here. D1

        """
        record = swappFilesRecord()
        record.reachable = False

        view = swappDepositView(self.parent)
        view.populate_tree_content(record)
        shown = text_of(view)
        self.assertNotIn("a.wav", shown)
        self.assertNotIn("refus", shown.lower())

    # -----------------------------------------------------------------------

    def test_te23_the_same_state_gives_the_same_tree(self):
        """TE23. No clock is read and no order shifts: a view is called with
        everything it needs and asks for nothing. D1

        """
        record = swappFilesRecord()
        record.reachable = False
        record.fed = [("a.wav", 1024), ("b.TextGrid", 512)]
        record.to_be_shown = {"accepted": "1536 of 100 bytes accepted here."}

        first = swappDepositView(self.parent)
        first.populate_tree_content(record)
        second = swappDepositView(self.parent)
        second.populate_tree_content(record)

        self.assertEqual(text_of(first), text_of(second))

    # -----------------------------------------------------------------------

    def test_te24_a_refusal_is_marked_on_the_file_it_refuses(self):
        """TE24. On that file and on no other, with the reason it came with.
        A file which was refused stays in the list. C12

        """
        record = swappFilesRecord()
        record.reachable = False
        record.fed = [("a.wav", 1024)]
        record.to_be_shown = {"refused": {"b.exe": "SPPAS does not read this kind of file."}}

        view = swappDepositView(self.parent)
        view.populate_tree_content(record)
        shown = text_of(view)

        self.assertIn("a.wav", shown)
        self.assertIn("b.exe", shown)
        self.assertIn("does not read", shown)
        self.assertEqual(1, shown.count("does not read"))
        # What marks a refusal: the icon which says it, and its reason. One
        # file was refused, the other one was not.
        self.assertEqual(1, shown.count(MSG_REFUSED))
        self.assertEqual(1, shown.count("file-status-error\" data-icon=\"no\""))

    # -----------------------------------------------------------------------

    def test_te25_no_folder_no_control_which_sends(self):
        """TE25. Not one which is built and disabled: one which is not there.
        And what she fed stands as it was.

        """
        record = swappFilesRecord()
        record.reachable = False
        record.fed = [("a.wav", 1024)]

        view = swappDepositView(self.parent)
        view.populate_tree_content(record)
        self.assertIn("cta-button", text_of(view))

        record.to_be_shown = {"no_deposit_folder": "4 min 32 s"}
        refused = swappDepositView(self.parent)
        refused.populate_tree_content(record)
        shown = text_of(refused)

        self.assertNotIn("cta-button", shown)
        self.assertIn("a.wav", shown)

    # -----------------------------------------------------------------------

    def test_te26_a_view_never_writes_what_it_was_not_given(self):
        """TE26. No path, no deposit folder, no name of a folder, nothing of the
        machine: what the person may see was chosen before the view was
        called. B6

        """
        record = swappFilesRecord()
        record.reachable = False
        record.feed("a-phon.TextGrid", 10)
        record.treated = ["a-phon.TextGrid"]

        view = swappDepositView(self.parent)
        view.populate_tree_content(record)
        shown = text_of(view)

        self.assertIn("a-phon.TextGrid", shown)
        self.assertIn(MSG_TREATED, shown)
        self.assertNotIn(tempfile.gettempdir(), shown)

    # -----------------------------------------------------------------------

    def test_te27_where_the_files_stand_already(self):
        """TE27. The view is told which case it is in and reads nothing else:
        the files are listed by their path, no bound is shown and no file
        carries a mark of validity. C5, C6

        """
        wkp = sppasWorkspace()
        root = tempfile.mkdtemp(prefix="test_files_")
        path = os.path.join(root, "a.wav")
        with open(path, "w") as fp:
            fp.write("")
        wkp.add_file(path)

        record = swappFilesRecord()
        record.reachable = True
        record.workspace = wkp
        record.to_be_shown = {"accepted": "1536 of 100 bytes accepted here."}

        view = swappDepositView(self.parent)
        view.populate_tree_content(record)
        shown = text_of(view)
        shutil.rmtree(root, ignore_errors=True)

        self.assertIn(path, shown)
        self.assertNotIn("aria-invalid", shown)
        self.assertNotIn("of 100 bytes", shown)
        self.assertNotIn("type=\"file\"", shown)

    # -----------------------------------------------------------------------

    def test_te27bis_nothing_designated_yet(self):
        """TE27. The same case, before she has designated anything: the list
        is empty and the view shows the same control. C6

        """
        record = swappFilesRecord()
        record.reachable = True

        view = swappDepositView(self.parent)
        view.populate_tree_content(record)
        shown = text_of(view)

        self.assertIn("files_browse", shown)
        self.assertNotIn("type=\"file\"", shown)

    # -----------------------------------------------------------------------

    def test_te32_a_file_added_is_not_a_file_deposited(self):
        """TE32. A file she designated is added: nothing of it traveled.
        It is deposited once the deposit it belongs to was sent. B17

        """
        record = swappFilesRecord()
        record.reachable = False
        record.fed = [("a.wav", 1024), ("b.TextGrid", 512)]

        view = swappDepositView(self.parent)
        view.populate_tree_content(record)
        shown = text_of(view)
        self.assertIn(MSG_ADDED, shown)
        self.assertNotIn(MSG_DEPOSITED, shown)

        record.deposited = ["a.wav"]
        view.populate_tree_content(record)
        shown = text_of(view)
        self.assertIn(MSG_ADDED, shown)
        self.assertIn(MSG_DEPOSITED, shown)

    # -----------------------------------------------------------------------

    def test_te33_nothing_added_nothing_to_send(self):
        """TE33. The control which sends does not answer when there is
        nothing to send: no file at all, or every one of them deposited. B14

        """
        record = swappFilesRecord()
        record.reachable = False
        view = swappDepositView(self.parent)

        # She gave nothing.
        view.populate_tree_content(record)
        self.assertIn("disabled", sending_control(view))

        # She gave two files, and sent neither.
        record.fed = [("a.wav", 1024), ("b.TextGrid", 512)]
        view.populate_tree_content(record)
        self.assertNotIn("disabled", sending_control(view))

        # One of them traveled, the other did not.
        record.deposited = ["a.wav"]
        view.populate_tree_content(record)
        self.assertNotIn("disabled", sending_control(view))

        # Both traveled.
        record.deposited = ["a.wav", "b.TextGrid"]
        view.populate_tree_content(record)
        self.assertIn("disabled", sending_control(view))

    # -----------------------------------------------------------------------

    def test_te34_a_refused_file_is_not_what_sending_waits_for(self):
        """TE34. A file which was refused is neither added nor deposited:
        it is said, and it does not keep the control which sends awake. B16

        """
        record = swappFilesRecord()
        record.reachable = False
        record.fed = [("a.wav", 1024)]
        record.deposited = ["a.wav"]
        record.to_be_shown = {"refused": {"b.exe": "Not a file of annotations."}}

        view = swappDepositView(self.parent)
        view.populate_tree_content(record)
        shown = text_of(view)

        self.assertIn("b.exe", shown)
        self.assertIn("disabled", sending_control(view))

# ---------------------------------------------------------------------------


class TestInternalCall(unittest.TestCase):
    """TE38. An app speaks to this service without sending the page."""

    def setUp(self):
        self.parent = HTMLTree("test_files").body_main.identifier
        self.settings = swappDepositSettings()
        self.settings.space = tempfile.mkdtemp(prefix="test_files_")
        self.files_deposit = swappFilesDeposit(swappDepositSpace(self.settings))

    def tearDown(self):
        shutil.rmtree(self.settings.space, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_te38_what_a_caller_does_not_send_is_not_erased(self):
        """TE38. An app says it has finished, and sends nothing of the page:
        where the deposit stands, what she gave and what traveled are what
        the page last transmitted, and not nothing. T12

        """
        manager = swappFilesManager(self.parent, deposit=self.files_deposit, reachable=False)
        # What the page sent before: the file designated, then sent.
        manager.populate_view()
        manager.consumes(files_request(manager.container().serialize(), "designate",
                                       {"name": "a.wav", "size": "5"}))
        manager.populate_view()
        manager.consumes(file_request(manager.container().serialize(), "send", {"name": "a.wav"}, b"12345"))

        record = manager.files_for_app() and None
        before = manager._swappFilesManager__controller.record
        folder, fed, deposited = before.deposit_folder, list(before.fed), list(before.deposited)
        self.assertTrue(len(folder) > 0)
        self.assertEqual(["a.wav"], deposited)

        # What an app says when it has finished: no field of the page.
        manager.consumes({"task": "finished"})

        after = manager._swappFilesManager__controller.record
        self.assertEqual(folder, after.deposit_folder)
        self.assertEqual(fed, after.fed)
        self.assertEqual(deposited, after.deposited)

# ---------------------------------------------------------------------------


class TestNoWindow(unittest.TestCase):
    """TE37. The machine cannot open the window which chooses files."""

    def setUp(self):
        self.parent = HTMLTree("test_files").body_main.identifier

    # -----------------------------------------------------------------------

    def test_te37_no_window_no_designation_but_a_deposit(self):
        """TE37. Designating a file of the machine opens a window, and that
        window is tkinter. Without it the deposit is the way in, exactly as
        on a web service, and the person is told why. T07

        """
        with mock.patch("sppas.ui.swapp.services.files.files_manager.cfg.feature_installed",
                        side_effect=lambda name: False if name == "tkinter" else True):
            manager = swappFilesManager(self.parent, reachable=True)
            manager.populate_view()
            shown = manager.container().serialize()

        # The way in of a deposit: a field of files, and the reason it is
        # there. Nothing asks the server to designate a file of the machine.
        self.assertIn('type="file"', shown)
        self.assertIn(MSG_NO_WINDOW, shown)
        self.assertNotIn('name="designate"', shown)

    # -----------------------------------------------------------------------

    def test_te37ter_it_is_said_at_every_request(self):
        """TE37. The page says why once, whatever is asked, beside what failed, and after starting over. T07"""
        with mock.patch("sppas.ui.swapp.services.files.files_manager.cfg.feature_installed",
                        side_effect=lambda name: name != "tkinter"):
            manager = swappFilesManager(self.parent, reachable=True)

        for events in (dict(), {"event": "of_the_app"}, {"task": "take_back_all"}, {"task": "one_file"}):
            manager.consumes(events)
            self.assertEqual(1, TestPageRequests.container(manager).count(MSG_NO_WINDOW))

        with mock.patch.object(swappFileProvision, "finished", side_effect=OSError("not read")):
            manager.consumes({"task": "finished"})
        shown = TestPageRequests.container(manager)
        self.assertEqual(1, shown.count(MSG_NO_WINDOW))
        self.assertEqual(1, shown.count(MSG_FAILED))

        manager.start_over()
        self.assertEqual(1, TestPageRequests.container(manager).count(MSG_NO_WINDOW))

    # -----------------------------------------------------------------------

    def test_te37bis_the_window_is_there(self):
        """TE37. With tkinter, nothing changes: she designates her files
        where they stand, and nothing is said.

        """
        manager = swappFilesManager(self.parent, reachable=True)
        manager.populate_view()
        shown = manager.container().serialize()

        self.assertIn('name="designate"', shown)
        self.assertNotIn('type="file"', shown)
        self.assertNotIn(MSG_NO_WINDOW, shown)

# ---------------------------------------------------------------------------


class TestAppExchange(unittest.TestCase):
    """TE14 and TE15. The door, and it is tested."""

    def setUp(self):
        self.wkp = sppasWorkspace()
        self.root = tempfile.mkdtemp(prefix="test_files_")
        self.names = list()
        for name in ("a.wav", "b.wav", "c.wav"):
            path = os.path.join(self.root, name)
            with open(path, "w") as fp:
                fp.write("")
            self.wkp.add_file(path)
            self.names.append(path)

        # Two of the three are to be treated.
        self.wkp.set_object_state(States().CHECKED, self.wkp.get_object(self.names[0]))
        self.wkp.set_object_state(States().CHECKED, self.wkp.get_object(self.names[1]))

        self.workspace = swappWorkspaceFiles(self.wkp)
        self.exchange = swappAppExchange(self.workspace)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_te14_what_is_handed_holds_the_checked_files_and_them_only(self):
        """TE14. The one it is given is made for it. B1, RO9"""
        handed = self.exchange.for_app()

        given = sorted(f.get_id() for f in files_of(handed))
        self.assertEqual(sorted(self.names[:2]), given)

    # -----------------------------------------------------------------------

    def test_te73_what_is_handed_holds_the_references(self):
        """TE73. They are the ones of the workspace, on the same roots, and they are copies. B1, RO9"""
        speaker = sppasCatReference("speaker1")
        speaker.set_type("SPEAKER")
        speaker.add("age", "42", "int")
        speaker.set_state(States().CHECKED)
        self.wkp.add_ref(speaker)
        self.wkp.add_ref(sppasCatReference("not_associated"))
        self.wkp.get_parent(self.wkp.get_object(self.names[0])).add_ref(speaker)

        # What an app is given, once the page has transmitted the workspace.
        manager = swappFilesManager("test", self.workspace, reachable=True)
        manager.populate_view()
        manager.consumes(files_request(manager.container().serialize(), "ready", dict()))

        for handed in (self.exchange.for_app(), manager.files_for_app()):
            self.assertEqual(sorted(self.names[:2]), sorted(f.get_id() for f in files_of(handed)))
            self.assertEqual(["speaker1", "not_associated"], [r.get_id() for r in handed.get_refs()])

            given = handed.get_refs()[0]
            self.assertIsNot(speaker, given)
            self.assertEqual("SPEAKER", given.get_type())
            self.assertEqual(42, given.att("age").get_typed_value())
            self.assertEqual(States().CHECKED, given.get_state())

            self.assertEqual([FileRoot.root(self.names[0])],
                             [r.get_id() for r in handed.get_fileroot_with_ref(given)])
            self.assertIs(given, handed.get_fileroot_with_ref(given)[0].get_references()[0])

            handed.remove_refs(States().CHECKED)
            self.assertEqual(2, len(self.wkp.get_refs()))
            self.assertEqual(1, len(self.wkp.get_fileroot_with_ref(speaker)))

    # -----------------------------------------------------------------------

    def test_te15_the_workspace_of_the_person_does_not_move(self):
        """TE15. Everything in what was handed is changed, emptied and added
        to, and the workspace of the person has not moved. It is what every
        other promise of this domain rests on. RO9

        """
        before = sorted(f.get_id() for f in files_of(self.wkp))
        states_before = [self.wkp.get_object(n).get_state() for n in self.names]

        handed = self.exchange.for_app()
        self.assertIsNot(self.wkp, handed)

        for one in list(files_of(handed)):
            handed.set_object_state(States().UNUSED, one)
        other = os.path.join(self.root, "made_by_the_app.wav")
        with open(other, "w") as fp:
            fp.write("")
        handed.add_file(other)
        handed.remove_file(self.names[0])

        after = sorted(f.get_id() for f in files_of(self.wkp))
        self.assertEqual(before, after)
        self.assertEqual(states_before,
                         [self.wkp.get_object(n).get_state() for n in self.names])

# ---------------------------------------------------------------------------


class TestFileChooser(unittest.TestCase):
    """TE28. The way in of the files which stand already."""

    def setUp(self):
        self.wkp = sppasWorkspace()
        self.root = tempfile.mkdtemp(prefix="test_files_")
        self.names = list()
        for name in ("a.wav", "b.wav"):
            path = os.path.join(self.root, name)
            with open(path, "w") as fp:
                fp.write("")
            self.names.append(path)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    @staticmethod
    def a_chooser(answer):
        """Give a chooser which answers what a dialog would answer."""
        class _Dialog(object):
            def ask_file(self, **kwargs):
                return answer

        return swappFileChooser(_Dialog())

    # -----------------------------------------------------------------------

    def test_te28_what_a_dialog_answers_is_read_and_never_guessed(self):
        """TE28. One name, several of them, nothing, or something which is no
        name: only names are kept, and nothing is raised.

        """
        self.assertEqual([self.names[0]],
                         swappFileChooser.validate_chosen(self.names[0]))
        self.assertEqual(self.names,
                         swappFileChooser.validate_chosen(list(self.names)))
        self.assertEqual(list(), swappFileChooser.validate_chosen(None))
        self.assertEqual(list(), swappFileChooser.validate_chosen(""))
        self.assertEqual(list(), swappFileChooser.validate_chosen(12))

    # -----------------------------------------------------------------------

    def test_te28ter_a_closed_dialog_is_not_an_error(self):
        """TE28. Nothing is said of a dialog which was closed, whatever it answers then."""
        for answer in (None, "", list()):
            chooser = TestFileChooser.a_chooser(answer)
            self.assertEqual(list(), chooser.ask_for_files())
            self.assertEqual("", chooser.why_nothing())
        chooser = TestFileChooser.a_chooser("Error: no window")
        self.assertEqual(list(), chooser.ask_for_files())
        self.assertEqual(MSG_NO_CHOOSER, chooser.why_nothing())

    # -----------------------------------------------------------------------

    def test_te28bis_what_she_chose_is_known_and_checked(self):
        """TE28. The files join the workspace as they stand: nothing is
        copied and nothing is asked of the deposit API. A person who chose
        nothing adds nothing.

        """
        provision = swappFileProvision(swappWorkspaceFiles(self.wkp),
                                       chooser=TestFileChooser.a_chooser(list(self.names)))

        self.assertEqual(self.names, provision.ask_for_files())
        self.assertEqual(sorted(self.names),
                         sorted(f.get_id() for f in files_of(provision.files_for_app())))

        nothing = swappFileProvision(swappWorkspaceFiles(sppasWorkspace()),
                                     chooser=TestFileChooser.a_chooser(""))
        self.assertEqual(list(), nothing.ask_for_files())
        self.assertEqual(list(), files_of(nothing.files_for_app()))

# ---------------------------------------------------------------------------


class TestLocalUse(unittest.TestCase):
    """TE29 and TE30. Where the files stand already, and nothing else."""

    def setUp(self):
        self.parent = HTMLTree("test_files").body_main.identifier
        self.root = tempfile.mkdtemp(prefix="test_files_")
        self.path = os.path.join(self.root, "a.wav")
        with open(self.path, "w") as fp:
            fp.write("")

        # The deposit API is absent: an error is raised as soon as it is built.
        self.absent = mock.patch(
            "sppas.ui.swapp.services.files.files_deposit.swappDepositSpace",
            side_effect=RuntimeError("The deposit API is absent."))
        self.absent.start()

        # The window of the machine answers the file the person chose in it.
        answered = self.path

        class _Window(object):
            def ask_file(self, **kwargs):
                return [answered]

        self.window = mock.patch("sppas.ui.swapp.services.files.files_chooser.FileChooserMixin", _Window)
        self.window.start()

    def tearDown(self):
        self.window.stop()
        self.absent.stop()
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    @staticmethod
    def press(manager, name, value):
        """Press a button of the container, as the page sends it.

        :param manager: (swappFilesManager) What an app holds of the service
        :param name: (str) Name of the button, which is its task
        :param value: (str) Value of the button
        :return: (dict) The events of the request

        """
        manager.populate_view()
        return files_request(manager.container().serialize(), name, {name: value})

    # -----------------------------------------------------------------------

    @staticmethod
    def answer(manager, events):
        """Offer the events of one request, and give what the container shows.

        :param manager: (swappFilesManager) What an app holds of the service
        :param events: (dict) The events of one request
        :return: (tuple) Whether they were consumed, and the HTML of the container

        """
        consumed = manager.consumes(events)
        manager.populate_view()

        return consumed, manager.container().serialize()

    # -----------------------------------------------------------------------

    def test_te29_no_deposit_api_where_the_files_stand_already(self):
        """TE29. The service is built and answers every task, and nothing of
        the deposit API is built, asked or announced. C15

        """
        manager = swappFilesManager(self.parent, reachable=True)

        # The page presses its buttons; an app says the workspace is ready, then that it has finished.
        requests = ((True, "designate", ""),
                    (True, "take_back", self.path),
                    (True, "designate", ""),
                    (False, "ready", ""),
                    (False, "finished", ""))
        for by_the_page, task, value in requests:
            events = {task: value}
            if by_the_page is True:
                events = TestLocalUse.press(manager, task, value)
            consumed, shown = TestLocalUse.answer(manager, events)
            self.assertTrue(consumed)
            self.assertNotIn(MSG_FAILED, shown)

    # -----------------------------------------------------------------------

    def test_te30_ready(self):
        """TE30. ready sends nothing and asks nothing of the deposit API;
        is_ready() answers true after it, and false after any other task. E7

        """
        manager = swappFilesManager(self.parent, reachable=True)

        manager.consumes(TestLocalUse.press(manager, "designate", ""))
        self.assertFalse(manager.is_ready())

        self.assertTrue(manager.consumes(TestLocalUse.press(manager, "ready", "")))
        self.assertTrue(manager.is_ready())
        handed = list()
        for handed_file in files_of(manager.files_for_app()):
            handed.append(handed_file.get_id())
        self.assertEqual([self.path], handed)

        manager.consumes(TestLocalUse.press(manager, "take_back", self.path))
        self.assertFalse(manager.is_ready())

    # -----------------------------------------------------------------------

    def test_te31_start_over(self):
        """TE31. The deposit is shown again, and no file is handed afterward:
        the files are known to a new workspace, holding none.

        """
        manager = swappFilesManager(self.parent, reachable=True)
        manager.consumes(TestLocalUse.press(manager, "designate", ""))
        manager.release([self.path])
        manager.populate_view()
        self.assertIn(MSG_TREATED, manager.container().serialize())

        manager.start_over()
        manager.populate_view()
        self.assertNotIn(MSG_TREATED, manager.container().serialize())
        self.assertEqual(list(), files_of(manager.files_for_app()))

# ---------------------------------------------------------------------------


class TestFilesDeposit(unittest.TestCase):
    """TE16 and TE17. The only class which calls the deposit API."""

    def setUp(self):
        self.settings = swappDepositSettings()
        self.settings.space = tempfile.mkdtemp(prefix="test_files_")
        self.api = swappDepositSpace(self.settings)
        self.files_deposit = swappFilesDeposit(self.api)

    def tearDown(self):
        shutil.rmtree(self.settings.space, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_te16_a_folder_a_copy_and_an_address(self):
        """TE16. A deposit folder asked for and obtained, a copy put there under the
        name it was given, an address which leads to it. T01, T05

        """
        given = self.files_deposit.ask_for_deposit_folder()
        self.assertTrue(len(given) > 0)

        self.assertTrue(self.files_deposit.put(given, "a.wav", b"12345"))

        address = self.files_deposit.address_of(given, "a.wav")
        self.assertTrue(len(address) > 0)
        self.assertEqual(b"12345", self.api.serve(address))

    # -----------------------------------------------------------------------

    def test_te35_a_file_taken_back_is_gone_from_the_folder(self):
        """TE35. Taking back a deposited file erases the copy which was made
        of it: the list and the deposit folder lose it together, and giving the same
        file again gives it added. T09

        """
        workspace = swappWorkspaceFiles(sppasWorkspace())
        provision = swappFileProvision(workspace, reachable=False, deposit=self.files_deposit)

        feeding = swappDataFiles()
        feeding.feed("a.wav", 5)
        feeding.feed("b.wav", 5)
        refused = provision.send(feeding, {"a.wav": b"12345", "b.wav": b"67890"})
        self.assertEqual(dict(), refused)

        folder = feeding.deposit_folder
        self.assertTrue(len(self.files_deposit.path_of(folder, "a.wav")) > 0)

        provision.take_out(["a.wav"], folder)

        # The copy is gone, the other one stays, and so does the deposit folder.
        self.assertEqual("", self.files_deposit.path_of(folder, "a.wav"))
        self.assertTrue(len(self.files_deposit.path_of(folder, "b.wav")) > 0)
        self.assertEqual(["b.wav"],
                         [os.path.basename(f.get_id())
                          for f in files_of(provision.files_for_app())])

    # -----------------------------------------------------------------------

    def test_te35bis_taking_back_what_was_only_added(self):
        """TE35. A file which was never sent has nothing in a deposit folder: taking
        it back leaves the deposit folder alone, and does nothing wrong. T09

        """
        workspace = swappWorkspaceFiles(sppasWorkspace())
        provision = swappFileProvision(workspace, reachable=False, deposit=self.files_deposit)

        feeding = swappDataFiles()
        feeding.feed("a.wav", 5)
        provision.send(feeding, {"a.wav": b"12345"})
        folder = feeding.deposit_folder

        # "c.wav" was added and never sent: nothing of it is in the deposit folder.
        provision.take_out(["c.wav"], folder)

        self.assertTrue(len(self.files_deposit.path_of(folder, "a.wav")) > 0)

    # -----------------------------------------------------------------------

    def test_te36_one_archive_for_every_produced_file(self):
        """TE36. Ten files are got back in one gesture: the archive is written
        in the deposit folder, holds the produced files under their own names, and is
        reached by an address of the same kind as theirs. T05

        """
        import zipfile

        workspace = swappWorkspaceFiles(sppasWorkspace())
        provision = swappFileProvision(workspace, reachable=False, deposit=self.files_deposit)

        feeding = swappDataFiles()
        feeding.feed("a.wav", 5)
        feeding.feed("b.wav", 5)
        provision.send(feeding, {"a.wav": b"12345", "b.wav": b"67890"})
        folder = feeding.deposit_folder

        produced = [self.files_deposit.path_of(folder, "a.wav"),
                    self.files_deposit.path_of(folder, "b.wav")]
        address = provision.address_of_all(folder, produced)

        self.assertTrue(len(address) > 0)
        self.assertEqual(address, provision.address_of(folder, "sppas-results.zip"))

        kept = provision.serve(address)
        with zipfile.ZipFile(io.BytesIO(kept)) as archive:
            self.assertEqual(["a.wav", "b.wav"], sorted(archive.namelist()))
            self.assertEqual(b"12345", archive.read("a.wav"))

    # -----------------------------------------------------------------------

    def test_te36bis_nothing_produced_nothing_archived(self):
        """TE36. No produced file, no deposit folder, or names which stand nowhere:
        no archive is made and no address is given. T05

        """
        workspace = swappWorkspaceFiles(sppasWorkspace())
        provision = swappFileProvision(workspace, reachable=False, deposit=self.files_deposit)

        feeding = swappDataFiles()
        feeding.feed("a.wav", 5)
        provision.send(feeding, {"a.wav": b"12345"})
        folder = feeding.deposit_folder

        self.assertEqual("", provision.address_of_all(folder, list()))
        self.assertEqual("", provision.address_of_all("", ["/nowhere/a.wav"]))
        self.assertEqual("", provision.address_of_all(folder, ["/nowhere/a.wav"]))

    # -----------------------------------------------------------------------

    def test_te17_a_refusal_is_relayed_as_it_was_given(self):
        """TE17. With its hour, and nothing of it invented here. The bounds are
        the API's, and this class says what that API said. F13, D2

        """
        said = self.files_deposit.what_is_accepted()
        self.assertEqual(self.api.what_is_accepted(),
                         (said["size"], said["volume"], said["deposits"]))

        while True:
            given = self.files_deposit.ask_for_deposit_folder()
            if len(given) == 0:
                break

        refused, when = self.files_deposit.when_there_will_be_room()
        self.assertTrue(refused)
        self.assertGreater(when, 0.)

# ---------------------------------------------------------------------------


class TestResultDelivery(unittest.TestCase):
    """TE18 and TE19. What an address reaches, and what it does not."""

    def setUp(self):
        self.settings = swappDepositSettings()
        self.settings.space = tempfile.mkdtemp(prefix="test_files_")
        self.api = swappDepositSpace(self.settings)
        self.files_deposit = swappFilesDeposit(self.api)
        self.delivery = swappResultDelivery(self.files_deposit)

        self.given = self.files_deposit.ask_for_deposit_folder()
        self.files_deposit.put(self.given, "a-phon.TextGrid", b"produced")

    def tearDown(self):
        shutil.rmtree(self.settings.space, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_te18_an_address_reaches_its_file(self):
        """TE18. Its file, and nothing else of the machine. B13"""
        address = self.delivery.address_of(self.given, "a-phon.TextGrid")
        self.assertEqual(b"produced", self.delivery.serve(address))

    # -----------------------------------------------------------------------

    def test_te19_nothing_at_all(self):
        """TE19. When the file is out of date, and when the address names none.
        The two give one answer. B13

        """
        for address in (
                self.delivery.address_of(self.given, "never_produced.TextGrid"),
                self.delivery.address_of("no_such_folder", "a-phon.TextGrid"),
                self.delivery.address_of(self.given, "../../etc/passwd"),
                ""):
            self.assertEqual(b"", self.delivery.serve(address))

# ---------------------------------------------------------------------------


class TestWorkspaceFiles(unittest.TestCase):
    """TE20 to TE22. The only class which speaks to the domain of the
    workspaces, and the only tests which need it.

    """

    def setUp(self):
        self.wkp = sppasWorkspace()
        self.root = tempfile.mkdtemp(prefix="test_files_")
        self.names = list()
        for name in ("a.wav", "b.wav"):
            path = os.path.join(self.root, name)
            with open(path, "w") as fp:
                fp.write("")
            self.names.append(path)

        self.workspace = swappWorkspaceFiles(self.wkp)
        self.workspace.make_known(self.names)
        self.workspace.check(self.names)
        self.exchange = swappAppExchange(self.workspace)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_te20_locking_a_file_takes_it_out_of_what_is_handed(self):
        """TE20. Handed twice around a lock: the second does not hold it. A
        locked file is no longer checked. T10

        """
        first = self.exchange.for_app()
        self.assertEqual(2, len(list(files_of(first))))

        self.workspace.lock([self.names[0]])

        second = self.exchange.for_app()
        given = [f.get_id() for f in files_of(second)]
        self.assertEqual([self.names[1]], given)

    # -----------------------------------------------------------------------

    def test_te21_releasing_puts_it_back(self):
        """TE21. Among what is handed, and in the state it had. T11, T12"""
        self.workspace.lock([self.names[0]])
        self.workspace.release([self.names[0]])

        handed = self.exchange.for_app()
        given = sorted(f.get_id() for f in files_of(handed))
        self.assertEqual(sorted(self.names), given)

    # -----------------------------------------------------------------------

    def test_te22_writing_what_was_produced_unchecks_nothing(self):
        """TE22. What was checked before is checked after: a produced file is
        added and checked, and it takes nothing away. T04

        """
        made = os.path.join(self.root, "a-phon.TextGrid")
        with open(made, "w") as fp:
            fp.write("")

        self.workspace.write_produced([made])

        self.assertEqual(States().CHECKED,
                         self.wkp.get_object(self.names[0]).get_state())
        self.assertEqual(States().CHECKED,
                         self.wkp.get_object(self.names[1]).get_state())
        self.assertEqual(States().CHECKED,
                         self.wkp.get_object(made).get_state())

# ---------------------------------------------------------------------------


class TestPageRequests(unittest.TestCase):
    """TE39 to TE54. The tasks, sent as the page sends them.

    Every request is built as swapp_files.js builds it: the hidden fields of
    the container the server answered, then the task under "task", then what
    the task carries -- the name and the value of the button which was
    pressed, or the name and the size of a file, and the file itself.

    """

    def setUp(self):
        self.parent = HTMLTree("test_files").body_main.identifier
        self.root = tempfile.mkdtemp(prefix="test_files_")
        self.settings = swappDepositSettings()
        self.settings.space = tempfile.mkdtemp(prefix="test_files_")
        self.paths = list()
        for name in ("a.wav", "b.wav"):
            path = os.path.join(self.root, name)
            with open(path, "w") as fp:
                fp.write("")
            self.paths.append(path)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)
        shutil.rmtree(self.settings.space, ignore_errors=True)

    # -----------------------------------------------------------------------

    def online(self) -> swappFilesManager:
        """Return the service where the files have to be brought."""
        return swappFilesManager(self.parent, deposit=swappFilesDeposit(swappDepositSpace(self.settings)),
                                 reachable=False)

    # -----------------------------------------------------------------------

    def local(self) -> swappFilesManager:
        """Return the service where the files stand already, the two files designated."""
        return swappFilesManager(self.parent, swappWorkspaceFiles(swappWorkspaceFiles.make_workspace(self.paths)),
                                 reachable=True)

    # -----------------------------------------------------------------------

    @staticmethod
    def container(manager) -> str:
        """Return the container, as the server answers it."""
        manager.populate_view()
        return manager.container().serialize()

    # -----------------------------------------------------------------------

    @staticmethod
    def designate(manager, name: str, size: int) -> None:
        """Designate a file as #onFilesDesignated() sends it."""
        manager.consumes(files_request(TestPageRequests.container(manager), "designate",
                                       {"name": name, "size": str(size)}))

    # -----------------------------------------------------------------------

    @staticmethod
    def press(manager, name: str, value: str) -> None:
        """Press a button of the container, as #onFormSubmitted() sends it."""
        manager.consumes(files_request(TestPageRequests.container(manager), name, {name: value}))

    # -----------------------------------------------------------------------

    @staticmethod
    def listed(manager) -> list:
        """Return the names of the files the container lists."""
        names = list()
        for line in TestPageRequests.container(manager).split("\n"):
            if "dropzone-name" in line:
                names.append(line)
        return names

    # -----------------------------------------------------------------------

    def test_te39_taking_every_file_back(self):
        """TE39. Each file she gave which can be is taken back, as one at a time; a file an app treated stays,
        and what an app produced stays in the workspace. T09

        """
        manager = self.online()
        TestPageRequests.designate(manager, "a.wav", 5)
        TestPageRequests.designate(manager, "b.wav", 5)
        self.assertEqual(2, len(TestPageRequests.listed(manager)))
        TestPageRequests.press(manager, "take_back_all", "")
        self.assertEqual(0, len(TestPageRequests.listed(manager)))
        self.assertIn('name="take_back_all" value="" disabled', TestPageRequests.container(manager))

        produced = os.path.join(self.root, "a-token.xra")
        with open(produced, "w") as fp:
            fp.write("")
        manager = self.local()
        batch = manager.files_for_app()
        batch.add_file(produced)
        manager.produced(batch)
        manager.release([self.paths[0]])
        TestPageRequests.press(manager, "take_back_all", "")
        listed = TestPageRequests.listed(manager)
        self.assertEqual(1, len(listed))
        self.assertIn("a.wav", listed[0])
        known = sorted(f.get_id() for f in files_of(manager.files_for_app()))
        self.assertEqual(sorted([self.paths[0], produced]), known)

    # -----------------------------------------------------------------------

    def test_te40_designating_as_the_page_sends_it(self):
        """TE40. The task alone, and the name and the size: one file, then another. T08"""
        manager = self.online()
        TestPageRequests.designate(manager, "a.wav", 5)
        TestPageRequests.designate(manager, "b.wav", 5)
        record = manager._swappFilesManager__controller.record
        self.assertEqual([("a.wav", 5), ("b.wav", 5)], [(n, s) for n, s in record.fed])

    # -----------------------------------------------------------------------

    def test_te41_sending_as_the_page_sends_it(self):
        """TE41. The task alone, the name, and the file as it is: each file is deposited. T01, T02"""
        manager = self.online()
        TestPageRequests.designate(manager, "a.wav", 5)
        TestPageRequests.designate(manager, "b.wav", 5)
        for name in ("a.wav", "b.wav"):
            manager.consumes(file_request(TestPageRequests.container(manager), "send", {"name": name}, b"12345"))
        record = manager._swappFilesManager__controller.record
        self.assertEqual(["a.wav", "b.wav"], record.deposited)
        self.assertEqual(2, len(files_of(manager.files_for_app())))

    # -----------------------------------------------------------------------

    def test_te42_taking_one_file_back_as_the_page_sends_it(self):
        """TE42. The button of a card takes that file back, and no other. T09"""
        manager = self.online()
        TestPageRequests.designate(manager, "a.wav", 5)
        TestPageRequests.designate(manager, "b.wav", 5)
        TestPageRequests.press(manager, "take_back", "a.wav")
        record = manager._swappFilesManager__controller.record
        self.assertEqual(["b.wav"], [n for n, s in record.fed])

        manager = self.local()
        TestPageRequests.press(manager, "take_back", self.paths[0])
        self.assertEqual([self.paths[1]], [f.get_id() for f in files_of(manager.files_for_app())])

    # -----------------------------------------------------------------------

    def test_te43_every_request_is_read_as_the_task_it_asks(self):
        """TE43. No entry of the record carries the name of a task, and what the page sends is read as its task."""
        record = swappFilesRecord()
        record.treated = ["/a/treated.wav"]
        record.produced = ["/a/produced.xra"]
        for name in record.serialize():
            self.assertNotIn(name, TASKS)

        manager = self.online()
        TestPageRequests.designate(manager, "a.wav", 5)
        container = TestPageRequests.container(manager)
        requests = (("designate", {"name": "b.wav", "size": "5"}),
                    ("send", {"name": "a.wav"}),
                    ("take_back", {"take_back": "a.wav"}),
                    ("take_back_all", {"take_back_all": ""}),
                    ("ready", {"ready": ""}),
                    ("give_up", dict()))
        for task, carried in requests:
            with self.subTest(task=task):
                self.assertEqual(task, swappFilesController.task_of(files_request(container, task, carried)))
        for task, carried in (("send", {"name": "a.wav"}), (TASK_ONE_FILE, {"name": "a.wav", "size": "5"})):
            with self.subTest(task=task, file="a.wav"):
                self.assertEqual(task, swappFilesController.task_of(file_request(container, task, carried, b"12345")))

    # -----------------------------------------------------------------------

    def test_te44_what_was_produced(self):
        """TE44. Known and checked, declared workspace or not; out of the list where none is declared. T04"""
        produced = os.path.join(self.root, "a-token.xra")
        with open(produced, "w") as fp:
            fp.write("")
        for declared in (False, True):
            with self.subTest(declared=declared):
                name = ""
                if declared is True:
                    name = "declared"
                workspace = swappWorkspaceFiles(swappWorkspaceFiles.make_workspace(list(self.paths)), name)
                manager = swappFilesManager(self.parent, workspace, reachable=True, has_workspace=declared)
                batch = manager.files_for_app()
                batch.add_file(produced)
                manager.produced(batch)
                checked = manager.files_for_app().get_filename_from_state(States().CHECKED)
                self.assertIn(produced, [f.get_id() for f in checked])
                if declared is False:
                    listed = TestPageRequests.listed(manager)
                    self.assertEqual(2, len(listed))
                    for line in listed:
                        self.assertNotIn("a-token.xra", line)

    # -----------------------------------------------------------------------

    def test_te45_designating_where_the_files_stand_already(self):
        """TE45. The control which designates, pressed as the page sends it, adds what the window answered. T02"""
        answered = list(self.paths)

        class _Window(object):
            def ask_file(self, **kwargs):
                return answered

        with mock.patch("sppas.ui.swapp.services.files.files_chooser.FileChooserMixin", _Window):
            manager = swappFilesManager(self.parent, swappWorkspaceFiles(), reachable=True)
            container = TestPageRequests.container(manager)
            manager.consumes(files_request(container, "designate", {"designate": ""}))
            self.assertEqual(sorted(self.paths), sorted(f.get_id() for f in files_of(manager.files_for_app())))
            self.assertEqual(2, len(TestPageRequests.listed(manager)))

    # -----------------------------------------------------------------------

    def test_te46_a_file_taken_back_is_not_deposited(self):
        """TE46. A file taken back before sending is neither written nor deposited, even if its content comes. T09"""
        manager = self.online()
        for name in ("a.wav", "b.wav", "c.wav", "d.wav"):
            TestPageRequests.designate(manager, name, 5)
        TestPageRequests.press(manager, "take_back", "b.wav")
        for name in ("a.wav", "b.wav", "c.wav", "d.wav"):
            manager.consumes(file_request(TestPageRequests.container(manager), "send", {"name": name}, b"12345"))
        record = manager._swappFilesManager__controller.record
        self.assertEqual(["a.wav", "c.wav", "d.wav"], record.deposited)
        self.assertEqual(3, len(files_of(manager.files_for_app())))

    # -----------------------------------------------------------------------

    @staticmethod
    def handed(manager) -> list:
        """Return the names of the checked files of what an app is handed."""
        return [f.get_id() for f in manager.files_for_app().get_filename_from_state(States().CHECKED)]

    # -----------------------------------------------------------------------

    def test_te47_te48_one_file_where_the_files_stand_already(self):
        """TE47, TE48. The window is opened for one file; choosing again replaces what was given before. B18, T09"""
        asked = list()

        class _Window(object):
            answered = ""

            def ask_file(self, **kwargs):
                asked.append(kwargs)
                return _Window.answered

        with mock.patch("sppas.ui.swapp.services.files.files_chooser.FileChooserMixin", _Window):
            manager = swappFilesManager(self.parent, swappWorkspaceFiles(), reachable=True)
            _Window.answered = self.paths[0]
            manager.consumes({"task": TASK_ONE_FILE})
            self.assertEqual(1, len(asked))
            self.assertFalse(asked[0]["multiple"])
            self.assertEqual([self.paths[0]], TestPageRequests.handed(manager))

            # The record is carried back by the page, then she chooses again, the file being treated.
            manager.release([self.paths[0]])
            manager.consumes(swappPageFields(TestPageRequests.container(manager)).hidden())
            _Window.answered = self.paths[1]
            manager.consumes({"task": TASK_ONE_FILE})
            self.assertEqual([self.paths[1]], [f.get_id() for f in files_of(manager.files_for_app())])

            # The window is closed: there is no file any longer, and nothing to say.
            _Window.answered = ""
            manager.consumes({"task": TASK_ONE_FILE})
            self.assertEqual(list(), files_of(manager.files_for_app()))
            self.assertNotIn("<p", TestPageRequests.container(manager))

    # -----------------------------------------------------------------------

    def test_te47bis_a_declared_workspace_is_not_asked_for_one_file(self):
        """TE47. The window is not opened, and the workspace does not move. B18"""
        workspace = swappWorkspaceFiles(swappWorkspaceFiles.make_workspace(list(self.paths)), "declared")
        manager = swappFilesManager(self.parent, workspace, reachable=True, has_workspace=True)
        with mock.patch("sppas.ui.swapp.services.files.files_chooser.FileChooserMixin") as window:
            manager.consumes({"task": TASK_ONE_FILE})
            window.return_value.ask_file.assert_not_called()
        self.assertEqual(2, len(files_of(manager.files_for_app())))

    # -----------------------------------------------------------------------

    def test_te71_an_app_knows_why_it_has_no_file(self):
        """TE71. The reason when the file chooser could not be opened; nothing when closed, or a file chosen. B18"""
        class _Window(object):
            answered = None

            def ask_file(self, **kwargs):
                if _Window.answered is None:
                    raise OSError("no window")
                return _Window.answered

        with mock.patch("sppas.ui.swapp.services.files.files_chooser.FileChooserMixin", _Window):
            manager = swappFilesManager(self.parent, swappWorkspaceFiles(), reachable=True)
            self.assertEqual("", manager.why_no_file())

            manager.consumes({"task": TASK_ONE_FILE})
            self.assertEqual(MSG_NO_CHOOSER, manager.why_no_file())
            self.assertEqual(list(), TestPageRequests.handed(manager))

            _Window.answered = self.paths[0]
            manager.consumes({"task": TASK_ONE_FILE})
            self.assertEqual("", manager.why_no_file())
            self.assertEqual([self.paths[0]], TestPageRequests.handed(manager))

            _Window.answered = ""
            manager.consumes({"task": TASK_ONE_FILE})
            self.assertEqual("", manager.why_no_file())
            self.assertEqual(list(), TestPageRequests.handed(manager))

            # The file which was chosen cannot be read: it is said to the app, which is not handed the one before.
            _Window.answered = self.paths[0]
            manager.consumes({"task": TASK_ONE_FILE})
            _Window.answered = self.paths[1]
            with mock.patch.object(swappWorkspaceFiles, "make_known", side_effect=OSError("not read")):
                manager.consumes({"task": TASK_ONE_FILE})
            self.assertEqual(MSG_NOT_READ, manager.why_no_file())
            self.assertEqual(list(), TestPageRequests.handed(manager))
            self.assertNotIn(MSG_NOT_READ, TestPageRequests.container(manager))

            # Nothing is said any longer in the request which follows.
            manager.consumes(swappPageFields(TestPageRequests.container(manager)).hidden())
            self.assertEqual("", manager.why_no_file())

    # -----------------------------------------------------------------------

    def test_te72_an_app_knows_there_is_no_window(self):
        """TE72. The explanation when one file is asked for; nothing once it was brought, nor on a web service. B18"""
        with mock.patch("sppas.ui.swapp.services.files.files_manager.cfg.feature_installed",
                        side_effect=lambda name: name != "tkinter"):
            manager = swappFilesManager(self.parent, deposit=swappFilesDeposit(swappDepositSpace(self.settings)),
                                        reachable=True)
        manager.consumes(dict())
        self.assertEqual("", manager.why_no_file())
        manager.consumes({"task": TASK_ONE_FILE})
        self.assertEqual(MSG_NO_WINDOW, manager.why_no_file())

        manager.consumes(file_request(TestPageRequests.container(manager), TASK_ONE_FILE,
                                      {"name": "a.wav", "size": "5"}, b"12345"))
        self.assertEqual("", manager.why_no_file())
        self.assertEqual(1, len(TestPageRequests.handed(manager)))

        manager = self.online()
        manager.consumes({"task": TASK_ONE_FILE})
        self.assertEqual("", manager.why_no_file())

    # -----------------------------------------------------------------------

    def test_te49_the_container_when_one_file_is_asked_for(self):
        """TE49. One control for one file where it has to be brought; nothing but the record where it stands."""
        manager = self.online()
        manager.consumes({"task": TASK_ONE_FILE})
        container = TestPageRequests.container(manager)
        self.assertEqual(1, container.count('type="file"'))
        self.assertNotIn("multiple", container)
        self.assertIn('<p id="files_one_expected" hidden>', container)
        for absent in ("dropzone-name", 'name="take_back"', 'name="take_back_all"', 'name="send"'):
            self.assertNotIn(absent, container)

        class _Closed(object):
            def ask_file(self, **kwargs):
                return list()

        with mock.patch("sppas.ui.swapp.services.files.files_chooser.FileChooserMixin", _Closed):
            manager = swappFilesManager(self.parent, swappWorkspaceFiles(), reachable=True)
            manager.consumes({"task": TASK_ONE_FILE})
            container = TestPageRequests.container(manager)
        self.assertIn(" hidden>", container.strip().split("\n")[0])
        self.assertNotIn("<button", container)
        self.assertNotIn("dropzone", container)
        self.assertEqual("True", swappPageFields(container).hidden()["single_file"])

        # The window which could not be opened is said to the app, and not in the container.
        class _Broken(object):
            def ask_file(self, **kwargs):
                raise OSError("no window")

        with mock.patch("sppas.ui.swapp.services.files.files_chooser.FileChooserMixin", _Broken):
            manager = swappFilesManager(self.parent, swappWorkspaceFiles(), reachable=True)
            manager.consumes({"task": TASK_ONE_FILE})
            container = TestPageRequests.container(manager)
        self.assertIn(" hidden>", container.strip().split("\n")[0])
        self.assertNotIn(MSG_NO_CHOOSER, container)
        self.assertEqual(MSG_NO_CHOOSER, manager.why_no_file())

        # Neither is what fails afterward.
        with mock.patch.object(swappFileProvision, "finished", side_effect=OSError("not read")):
            manager.consumes({"task": "finished"})
        container = TestPageRequests.container(manager)
        self.assertIn(" hidden>", container.strip().split("\n")[0])
        self.assertNotIn("<p", container)

    # -----------------------------------------------------------------------

    def test_te50_one_file_which_has_to_be_brought(self):
        """TE50. The request which carries its content is the one in which the app is handed it. B18, RO4"""
        manager = self.online()
        manager.consumes({"task": TASK_ONE_FILE})
        self.assertEqual(list(), TestPageRequests.handed(manager))

        for name in ("a.wav", "b.wav"):
            manager.consumes(file_request(TestPageRequests.container(manager), TASK_ONE_FILE,
                                          {"name": name, "size": "5"}, b"12345"))
            given = TestPageRequests.handed(manager)
            self.assertEqual([name], [os.path.basename(one) for one in given])
            with open(given[0], "r") as fp:
                self.assertEqual("12345", fp.read())
            # Nothing is left which waits to be sent.
            record = manager._swappFilesManager__controller.record
            self.assertEqual([name], record.deposited)

        # A file which is refused is not left either.
        manager.consumes(file_request(TestPageRequests.container(manager), TASK_ONE_FILE,
                                      {"name": "c.exe", "size": "5"}, b"MZ\x90\x00\x03"))
        self.assertEqual(list(), TestPageRequests.handed(manager))
        self.assertEqual(list(), manager._swappFilesManager__controller.record.fed)

    # -----------------------------------------------------------------------

    def test_te51_several_files_when_one_is_asked_for(self):
        """TE51. Nothing is deposited, none is handed, and the page says that one file is expected. B18"""
        manager = self.online()
        manager.consumes({"task": TASK_ONE_FILE})
        posted = files_request(TestPageRequests.container(manager), TASK_ONE_FILE, dict())
        manager.consumes(posted)
        self.assertEqual(list(), TestPageRequests.handed(manager))
        self.assertEqual(list(), manager._swappFilesManager__controller.record.deposited)
        self.assertEqual(2, TestPageRequests.container(manager).count(MSG_ONE_EXPECTED))

    # -----------------------------------------------------------------------

    def bring(self, task: str, name: str, content: bytes) -> swappFilesManager:
        """Return the service online, once the page brought the given file with the given task."""
        manager = self.online()
        if task == TASK_ONE_FILE:
            manager.consumes({"task": TASK_ONE_FILE})
        else:
            TestPageRequests.designate(manager, name, len(content))
        manager.consumes(file_request(TestPageRequests.container(manager), task,
                                      {"name": name, "size": str(len(content))}, content))
        return manager

    # -----------------------------------------------------------------------

    def test_te52_a_file_is_written_as_it_is(self):
        """TE52. What is deposited is the file, byte for byte, an empty one included. T01"""
        contents = (b"RIFF\x00\xff\xfe\r\n\r\n\x80\n", "\u00e9t\u00e9\r\n\r\nfin\n".encode("utf-8"),
                    "\u00e9t\u00e9".encode("utf-16"), b"MTIzNDU=", b"")
        for task in ("send", TASK_ONE_FILE):
            for content in contents:
                with self.subTest(task=task, content=content):
                    manager = self.bring(task, "a.txt", content)
                    given = TestPageRequests.handed(manager)
                    self.assertEqual(["a.txt"], [os.path.basename(one) for one in given])
                    with open(given[0], "rb") as fp:
                        self.assertEqual(content, fp.read())
                    self.assertNotIn("failed", manager._swappFilesManager__controller.record.to_be_shown)

    # -----------------------------------------------------------------------

    def test_te53_the_content_is_not_carried_back(self):
        """TE53. No hidden field of the container holds the content of a file which was brought. RO8"""
        for task in ("send", TASK_ONE_FILE):
            with self.subTest(task=task):
                manager = self.bring(task, "a.txt", b"a content which is not carried back")
                fields = swappPageFields(TestPageRequests.container(manager)).hidden()
                self.assertNotIn("upload_file", fields)
                for name in fields:
                    self.assertNotIn("a content which", fields[name])

    # -----------------------------------------------------------------------

    def test_te54_a_file_which_cannot_be_read(self):
        """TE54. What is said to be a file and holds no content deposits nothing, and nothing is raised. T01"""
        for uploaded in ("a.wav", dict(), {"file_content": 5}, {"file_content": None}):
            with self.subTest(uploaded=uploaded):
                manager = self.online()
                TestPageRequests.designate(manager, "a.wav", 5)
                manager.consumes(files_request(TestPageRequests.container(manager), "send",
                                               {"name": "a.wav", "upload_file": uploaded}))
                self.assertEqual(list(), manager._swappFilesManager__controller.record.deposited)
                self.assertEqual(list(), TestPageRequests.handed(manager))

    # -----------------------------------------------------------------------

    def test_te60_bis_a_name_which_begins_with_a_dot(self):
        """TE60. The page says why, and nothing travels: no deposit folder is asked for. C16"""
        manager = self.online()
        TestPageRequests.designate(manager, ".a.wav", 5)
        self.assertEqual({".a.wav": MSG_HIDDEN_FILE},
                         manager._swappFilesManager__controller.record.to_be_shown["refused"])
        self.assertEqual(list(), manager._swappFilesManager__controller.record.fed)
        self.assertIn(MSG_HIDDEN_FILE, html.unescape(TestPageRequests.container(manager)))
        self.assertEqual(list(), os.listdir(self.settings.space))

    # -----------------------------------------------------------------------

    def test_te61_the_deposit_folder_of_an_app(self):
        """TE61. What the person sends stands beside what the app wrote, and the space holds one folder."""
        api = swappDepositSpace(self.settings)
        folder, _ = api.ask_for_deposit_folder()
        self.assertEqual((True, ""), api.put(folder, "app.txt", b"of the app"))

        manager = self.online()
        manager.consumes(dict())
        manager.set_deposit_folder(folder)
        page = TestPageRequests.container(manager)

        # Each request is answered by a new service: the record alone carries the folder.
        for name in ("a.wav", "b.wav"):
            manager = self.online()
            manager.consumes(files_request(page, "designate", {"name": name, "size": "5"}))
            page = TestPageRequests.container(manager)
            manager = self.online()
            manager.consumes(file_request(page, "send", {"name": name, "size": "5"}, b"12345"))
            page = TestPageRequests.container(manager)

        self.assertEqual([folder], os.listdir(self.settings.space))
        for name in ("app.txt", "a.wav", "b.wav"):
            self.assertTrue(len(api.path_of(folder, name)) > 0)
        given = TestPageRequests.handed(manager)
        self.assertEqual(["a.wav", "b.wav"], sorted(os.path.basename(one) for one in given))

    # -----------------------------------------------------------------------

    def test_te61_bis_a_deposit_folder_which_is_not_set(self):
        """TE61. One which is out of date is as none: another one is asked for. Locally none is of any use."""
        old = "deposit_1_0123abcd"
        manager = self.online()
        manager.consumes(dict())
        manager.set_deposit_folder(old)
        self.assertEqual("", manager._swappFilesManager__controller.record.deposit_folder)
        TestPageRequests.designate(manager, "a.wav", 5)
        manager.consumes(file_request(TestPageRequests.container(manager), "send",
                                      {"name": "a.wav", "size": "5"}, b"12345"))
        self.assertEqual(["a.wav"], manager._swappFilesManager__controller.record.deposited)
        self.assertNotIn(old, os.listdir(self.settings.space))

        folder, _ = swappDepositSpace(self.settings).ask_for_deposit_folder()
        manager = self.local()
        manager.consumes(dict())
        manager.set_deposit_folder(folder)
        self.assertEqual("", manager._swappFilesManager__controller.record.deposit_folder)
        with self.assertRaises(sppasTypeError):
            manager.set_deposit_folder(5)

    # -----------------------------------------------------------------------

    def record_of(self, manager) -> swappFilesRecord:
        """Return the record the given service holds."""
        return manager._swappFilesManager__controller.record

    # -----------------------------------------------------------------------

    def runs_out(self, page: str) -> str:
        """Have the deposit folder the page carries run out, and return its name."""
        folder = swappPageFields(page).hidden()["deposit_folder"]
        self.assertTrue(len(folder) > 0)
        swappSpaceFolder(self.settings).set_last_use(folder, time.time() - self.settings.duration - 1.)
        return folder

    # -----------------------------------------------------------------------

    def a_page(self) -> str:
        """Return the container once a.wav and b.wav were sent, and c.wav was added.

        The app treated a.wav, and produced a.xra with it.

        """
        manager = self.online()
        for name in ("a.wav", "b.wav", "c.wav"):
            TestPageRequests.designate(manager, name, 5)
        for name in ("a.wav", "b.wav"):
            manager.consumes(file_request(TestPageRequests.container(manager), "send", {"name": name}, b"12345"))
        given = [one for one in TestPageRequests.handed(manager) if one.endswith("a.wav")]
        workspace = manager.files_for_app()
        produced = os.path.join(os.path.dirname(given[0]), "a.xra")
        with open(produced, "w") as fp:
            fp.write("produced")
        workspace.add_file(produced)
        manager.lock(given)
        manager.produced(workspace)
        manager.release(given)
        page = TestPageRequests.container(manager)
        self.assertEqual(3, len(self.record_of(manager).fed))
        self.assertEqual(1, len(self.record_of(manager).treated))
        self.assertEqual([produced], self.record_of(manager).produced)
        return page

    # -----------------------------------------------------------------------

    def test_te62_the_deposit_folder_has_run_out(self):
        """TE62. What was deposited is lost, what was only added still is, and the app is handed none. T13, C17"""
        for task in ("give_up", ""):
            with self.subTest(task=task):
                page = self.a_page()
                self.runs_out(page)
                manager = self.online()
                events = files_request(page, task, dict())
                if len(task) == 0:
                    events.pop("task")
                self.assertEqual(len(task) > 0, manager.consumes(events))

                record = self.record_of(manager)
                self.assertEqual(["a.wav", "b.wav"], record.lost)
                self.assertEqual([("c.wav", 5)], record.fed)
                for names in (record.deposited, record.treated, record.produced, TestPageRequests.handed(manager)):
                    self.assertEqual(list(), names)
                self.assertEqual("", record.deposit_folder)
                self.assertEqual(0., manager.time_left())

                # The page says it, and carries it to the next request.
                page = TestPageRequests.container(manager)
                self.assertEqual(2, page.count(MSG_GIVE_AGAIN))
                self.assertEqual(3, len(TestPageRequests.listed(manager)))
                self.assertEqual(4, len([line for line in page.split("\n")
                                         if 'name="take_back' in line and "disabled" not in line]))
                manager = self.online()
                manager.consumes(files_request(page, "give_up", dict()))
                self.assertEqual(["a.wav", "b.wav"], self.record_of(manager).lost)

        # Nothing changes when the folder is in its duration.
        page = self.a_page()
        manager = self.online()
        self.assertTrue(manager.consumes(files_request(page, "give_up", dict())))
        self.assertEqual(list(), self.record_of(manager).lost)
        self.assertEqual(["a.wav", "b.wav"], self.record_of(manager).deposited)
        self.assertEqual(1, len(self.record_of(manager).treated))
        self.assertGreater(manager.time_left(), 0.)

    # -----------------------------------------------------------------------

    def test_te63_sending_when_the_deposit_folder_has_run_out(self):
        """TE63. What is sent stands in another folder, and nothing is refused. T01, B20"""
        page = self.a_page()
        old = self.runs_out(page)
        manager = self.online()
        manager.consumes(file_request(page, "send", {"name": "c.wav"}, b"12345"))
        record = self.record_of(manager)
        self.assertNotIn("refused", record.to_be_shown)
        self.assertEqual(["c.wav"], record.deposited)
        self.assertEqual(["c.wav"], [os.path.basename(one) for one in TestPageRequests.handed(manager)])
        self.assertNotEqual(old, record.deposit_folder)
        self.assertEqual([record.deposit_folder], os.listdir(self.settings.space))
        self.assertEqual(record.deposit_folder,
                         swappPageFields(TestPageRequests.container(manager)).hidden()["deposit_folder"])

        # With no room, the refusal says when to come back.
        page = TestPageRequests.container(manager)
        self.runs_out(page)
        self.settings.max_folders = 1
        swappDepositSpace(self.settings).ask_for_deposit_folder()
        manager = self.online()
        manager.consumes(files_request(page, "designate", {"name": "d.wav", "size": "5"}))
        manager.consumes(file_request(TestPageRequests.container(manager), "send", {"name": "d.wav"}, b"12345"))
        said = self.record_of(manager).to_be_shown["no_deposit_folder"]
        self.assertTrue(said.startswith(MSG_NO_DEPOSIT_FOLDER))
        self.assertIn(str(int(self.settings.duration // 60)), said)
        self.assertEqual(list(), self.record_of(manager).deposited)

    # -----------------------------------------------------------------------

    def test_te64_a_lost_file_is_given_again(self):
        """TE64. It is added, once in the list, then deposited; or it is taken back, treated or not. B20, C12"""
        page = self.a_page()
        self.runs_out(page)
        manager = self.online()
        manager.consumes(files_request(page, "give_up", dict()))
        page_after = TestPageRequests.container(manager)
        manager.consumes(files_request(page_after, "designate", {"name": "a.wav", "size": "5"}))
        record = self.record_of(manager)
        self.assertNotIn("refused", record.to_be_shown)
        self.assertEqual(["b.wav"], record.lost)
        self.assertEqual([("c.wav", 5), ("a.wav", 5)], record.fed)
        self.assertEqual(3, len(TestPageRequests.listed(manager)))
        manager.consumes(file_request(TestPageRequests.container(manager), "send", {"name": "a.wav"}, b"12345"))
        self.assertEqual(["a.wav"], self.record_of(manager).deposited)
        self.assertNotIn(MSG_TREATED, TestPageRequests.container(manager))

        TestPageRequests.press(manager, "take_back", "b.wav")
        self.assertEqual(list(), self.record_of(manager).lost)
        self.assertEqual(2, len(TestPageRequests.listed(manager)))

        manager = self.online()
        manager.consumes(files_request(page, "take_back", {"take_back": "a.wav"}))
        self.assertEqual(["b.wav"], self.record_of(manager).lost)
        TestPageRequests.press(manager, "take_back_all", "")
        self.assertEqual(list(), TestPageRequests.listed(manager))

        # A file which is refused is still lost, and the page says why it is refused.
        manager = self.online()
        manager.consumes(files_request(page, "designate", {"name": "a.wav", "size": str(self.settings.file_size + 1)}))
        self.assertEqual(["a.wav", "b.wav"], self.record_of(manager).lost)
        self.assertEqual(3, len(TestPageRequests.listed(manager)))
        self.assertEqual(1, TestPageRequests.container(manager).count(MSG_GIVE_AGAIN))

    # -----------------------------------------------------------------------

    def test_te65_a_lost_file_counts_in_no_volume(self):
        """TE65. What may still be sent is what a new deposit folder takes. C4"""
        self.settings.folder_volume = 15
        page = self.a_page()
        manager = self.online()
        manager.consumes(files_request(page, "designate", {"name": "d.wav", "size": "10"}))
        self.assertIn("d.wav", self.record_of(manager).to_be_shown["refused"])

        self.runs_out(page)
        manager = self.online()
        manager.consumes(files_request(page, "designate", {"name": "d.wav", "size": "10"}))
        self.assertNotIn("refused", self.record_of(manager).to_be_shown)
        self.assertEqual([("c.wav", 5), ("d.wav", 10)], self.record_of(manager).fed)

    # -----------------------------------------------------------------------

    def test_te69_served_locally_no_file_is_too_big(self):
        """TE69. Without the selection window, the files are brought on the machine of the person: none is
        refused for its size or for the volume, and no limit is said. C4

        """
        sizes = (str(self.settings.file_size + 1), str(self.settings.folder_volume + 1))
        for local in (True, False):
            with self.subTest(served_locally=local), \
                    mock.patch.object(swapp_settings, "served_locally", local):
                settings = swappDepositSettings()
                settings.space = self.settings.space
                deposit = swappFilesDeposit(swappDepositSpace(settings))
                self.assertEqual({int}, {type(value) for value in deposit.what_is_accepted().values()})
                manager = swappFilesManager(self.parent, deposit=deposit, reachable=False)
                page = TestPageRequests.container(manager)
                for name, size in zip(("a.wav", "b.wav"), sizes):
                    manager.consumes(files_request(page, "designate", {"name": name, "size": size}))
                    page = TestPageRequests.container(manager)
                self.assertEqual(local is False, "refused" in self.record_of(manager).to_be_shown)
                self.assertEqual(local is False, MSG_ACCEPTED_HERE.split("{:d}")[-1] in page)
                self.assertEqual(local is False, str(self.settings.file_size) in page)
                if local is True:
                    self.assertEqual(2, len(self.record_of(manager).fed))
                    content = b"x" * int(sizes[0])
                    manager.consumes(file_request(page, "send", {"name": "a.wav"}, content))
                    self.assertEqual(["a.wav"], self.record_of(manager).deposited)
                    self.assertEqual(["a.wav"], [os.path.basename(one) for one in TestPageRequests.handed(manager)])

    # -----------------------------------------------------------------------

    def test_te70_served_locally_no_file_is_lost(self):
        """TE70. Without the selection window, a page left open finds its files again, and no end is said.
        Once SPPAS was started again, they are in the trash: they are said to be lost.

        """
        trash = tempfile.mkdtemp(prefix="test_files_trash_")
        self.addCleanup(shutil.rmtree, trash, ignore_errors=True)
        with mock.patch.object(swapp_settings, "served_locally", True), \
                mock.patch("sppas.core.coreutils.trash.paths", mock.Mock(trash=trash)):
            settings = swappDepositSettings()
            settings.space = self.settings.space
            space = swappDepositSpace(settings)

            def a_service():
                return swappFilesManager(self.parent, deposit=swappFilesDeposit(space), reachable=False)

            manager = a_service()
            page = TestPageRequests.container(manager)
            manager.consumes(files_request(page, "designate", {"name": "a.wav", "size": "4"}))
            page = TestPageRequests.container(manager)
            manager.consumes(file_request(page, "send", {"name": "a.wav"}, b"RIFF"))
            page = TestPageRequests.container(manager)
            self.assertNotIn("<dialog", page)
            self.assertNotIn("data-deposit-folder", page)
            folder = swappPageFields(page).hidden()["deposit_folder"]
            swappSpaceFolder(settings).set_last_use(folder, time.time() - 24. * self.settings.duration)

            manager = a_service()
            manager.consumes(files_request(page, "", dict()))
            self.assertEqual(["a.wav"], [os.path.basename(one) for one in TestPageRequests.handed(manager)])
            self.assertIsInstance(manager.time_left(), float)

            space.put_into_trash()
            manager = a_service()
            manager.consumes(files_request(page, "", dict()))
            self.assertEqual(["a.wav"], self.record_of(manager).lost)
            self.assertIn(MSG_GIVE_AGAIN, TestPageRequests.container(manager))

    # -----------------------------------------------------------------------

    def test_te66_until_when_the_files_stay(self):
        """TE66. What the deposit API shows stands in the page, and showing it is not a use. The contracts"""
        manager = self.online()
        self.assertEqual(0., manager.time_left())
        for shown in (TestPageRequests.container(manager), manager.carried(self.parent).serialize()):
            self.assertEqual(1, shown.count("data-deposit-folder"))
            self.assertIn('data-deposit-folder=""', shown)

        manager = self.online()
        manager.consumes(files_request(self.a_page(), "give_up", dict()))
        folder = self.record_of(manager).deposit_folder
        used = time.time() - 60.
        swappSpaceFolder(self.settings).set_last_use(folder, used)
        for shown in (TestPageRequests.container(manager), manager.carried(self.parent).serialize()):
            self.assertEqual(1, shown.count('data-deposit-folder="' + folder + '"'))
            self.assertEqual(folder, swappPageFields(shown).hidden()["deposit_folder"])
        self.assertAlmostEqual(self.settings.duration - 60., manager.time_left(), delta=2.)
        self.assertEqual(used, swappSpaceFolder(self.settings).last_use(folder))

        manager = self.local()
        self.assertEqual(0., manager.time_left())
        for shown in (TestPageRequests.container(manager), manager.carried(self.parent).serialize()):
            self.assertNotIn("data-deposit-folder", shown)

    # -----------------------------------------------------------------------

    def test_te67_the_deposit_folder_of_an_app_has_run_out(self):
        """TE67. What the person sends stands in another one, or in the new one the app gives."""
        api = swappDepositSpace(self.settings)
        for given_again in (False, True):
            with self.subTest(given_again=given_again):
                old, _ = api.ask_for_deposit_folder()
                manager = self.online()
                manager.consumes(dict())
                manager.set_deposit_folder(old)
                TestPageRequests.designate(manager, "a.wav", 5)
                page = TestPageRequests.container(manager)
                self.assertEqual(old, self.runs_out(page))

                manager = self.online()
                manager.consumes(files_request(page, "designate", {"name": "b.wav", "size": "5"}))
                new = ""
                if given_again is True:
                    new, _ = api.ask_for_deposit_folder()
                    manager.set_deposit_folder(new)
                page = TestPageRequests.container(manager)
                manager.consumes(file_request(page, "send", {"name": "a.wav"}, b"12345"))
                folder = self.record_of(manager).deposit_folder
                self.assertEqual(["a.wav"], self.record_of(manager).deposited)
                self.assertNotIn(folder, ("", old))
                if given_again is True:
                    self.assertEqual(new, folder)

    # -----------------------------------------------------------------------

    def test_te68_the_one_file_which_was_asked_for_is_lost(self):
        """TE68. The app is handed none, and the container says it and chooses one again. B18, B20"""
        manager = self.bring(TASK_ONE_FILE, "a.wav", b"12345")
        self.assertEqual(1, len(TestPageRequests.handed(manager)))
        page = TestPageRequests.container(manager)
        self.runs_out(page)

        manager = self.online()
        manager.consumes(files_request(page, "give_up", dict()))
        self.assertEqual(list(), TestPageRequests.handed(manager))
        for asked_again in (False, True):
            if asked_again is True:
                manager.consumes({"task": TASK_ONE_FILE})
            page = TestPageRequests.container(manager)
            self.assertIn("a.wav \u2014 " + MSG_GIVE_AGAIN, page)
            self.assertIn('id="files_input"', page)

        manager.consumes(file_request(page, TASK_ONE_FILE, {"name": "b.wav", "size": "5"}, b"12345"))
        self.assertEqual(["b.wav"], [os.path.basename(one) for one in TestPageRequests.handed(manager)])
        self.assertEqual(list(), self.record_of(manager).lost)
        self.assertNotIn(MSG_GIVE_AGAIN, TestPageRequests.container(manager))

# ---------------------------------------------------------------------------


if __name__ == "__main__":
    unittest.main()
