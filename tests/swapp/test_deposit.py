# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_deposit.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the deposit folders, for files which have to travel.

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

    TE1 to TE51 of the dossier "A deposit folder for files which have to travel".
    TE9 is in test_deposit_middleware.py, TE36 in test_swapp_deposit.py, with
    TE48 and TE49.

"""

from __future__ import annotations
import unittest
import json
import os
import shutil
import tempfile
import threading
import time
from unittest import mock

from sppas.core.coreutils import sppasValueError
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings
from sppas.ui.swapp.services.deposit.deposit_settings import swappDepositSettings
from sppas.ui.swapp.services.deposit.deposit_acceptance import swappSpaceAcceptance
from sppas.ui.swapp.services.deposit.deposit_folder import swappDepositFolder
from sppas.ui.swapp.services.deposit.deposit_folder import swappSpaceFolder
from sppas.ui.swapp.services.deposit.deposit_address import swappFileAddress
from sppas.ui.swapp.services.deposit.deposit_space import swappDepositSpace
from sppas.ui.swapp.services.deposit.deposit_space import MSG_HIDDEN_FILE
from sppas.ui.swapp.services.deposit.deposit_space import MSG_NAME_TAKEN
from sppas.ui.swapp.services.deposit.deposit_space import MSG_OUT_OF_DATE
from sppas.ui.swapp.services.deposit.deposit_space import MSG_SIZE
from sppas.ui.swapp.services.deposit.deposit_space import MSG_VOLUME

# ---------------------------------------------------------------------------

MINUTE = 60.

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


class TestSpaceAcceptance(unittest.TestCase):
    """TE1 to TE4. It reads no disk: nothing is installed here."""

    def setUp(self):
        self.settings = swappDepositSettings()
        self.acceptance = swappSpaceAcceptance(self.settings)

    # -----------------------------------------------------------------------

    def test_te1_the_values_are_read_from_the_settings(self):
        """TE1. The four values are said as the one file which holds them says
        them. Change that file and the answers change: no value of this domain
        is written anywhere else. C9

        """
        size, volume, folders = self.acceptance.what_is_accepted()
        self.assertEqual(self.settings.file_size, size)
        self.assertEqual(self.settings.folder_volume, volume)
        self.assertEqual(self.settings.max_folders, folders)

        other = swappDepositSettings()
        other.file_size = self.settings.file_size // 2
        self.assertEqual(other.file_size,
                         swappSpaceAcceptance(other).what_is_accepted()[0])

    # -----------------------------------------------------------------------

    def test_te2_a_size(self):
        """TE2. Beyond what one file may be is refused; one under it passes. C4"""
        bound = self.settings.file_size
        self.assertTrue(self.acceptance.accepts_size(bound - 1))
        self.assertTrue(self.acceptance.accepts_size(bound))
        self.assertFalse(self.acceptance.accepts_size(bound + 1))
        self.assertTrue(self.acceptance.accepts_size(0))

    # -----------------------------------------------------------------------

    def test_te2bis_a_request_stays_under_what_the_server_takes(self):
        """TE2. The largest file leaves room for the fields of the page in a request of 10 MB. C4"""
        request, fields = 10000000, 200000
        self.assertTrue(self.acceptance.accepts_size(request - fields))
        self.assertFalse(self.acceptance.accepts_size(request - fields + 1))

    # -----------------------------------------------------------------------

    def test_te3_a_volume(self):
        """TE3. Beyond what one folder may hold is refused; one under passes. C5"""
        bound = self.settings.folder_volume
        self.assertTrue(self.acceptance.accepts_volume(bound - 1))
        self.assertTrue(self.acceptance.accepts_volume(bound))
        self.assertFalse(self.acceptance.accepts_volume(bound + 1))

    # -----------------------------------------------------------------------

    def test_te4_a_number_of_folders(self):
        """TE4. At and beyond the number of folders is refused; one under
        passes. The number is counted after the forgetting, and this class is
        not what counts it. C6

        """
        bound = self.settings.max_folders
        self.assertTrue(self.acceptance.accepts_one_more_folder(bound - 1))
        self.assertFalse(self.acceptance.accepts_one_more_folder(bound))
        self.assertFalse(self.acceptance.accepts_one_more_folder(bound + 1))

# ---------------------------------------------------------------------------


class TestDepositFolder(unittest.TestCase):
    """TE5 and TE6. No folder is ever made here, and no clock is faked."""

    def setUp(self):
        self.settings = swappDepositSettings()

    # -----------------------------------------------------------------------

    def test_te5_the_moment_is_read_from_the_name(self):
        """TE5. A deposit folder of any age is a name written by the test: the moment is
        carried by the name and is read from nothing else. The minute on either
        side of the bound is where the two are separated. C1

        """
        duration = self.settings.duration

        young = swappDepositFolder(swappDepositFolder.a_name_for(time.time() - MINUTE), self.settings)
        self.assertTrue(young.is_in_duration(0.))
        self.assertAlmostEqual(time.time() - MINUTE, young.moment(), delta=1.)

        edge = swappDepositFolder(swappDepositFolder.a_name_for(time.time() - duration + MINUTE), self.settings)
        self.assertTrue(edge.is_in_duration(0.))

        old = swappDepositFolder(swappDepositFolder.a_name_for(time.time() - duration - MINUTE), self.settings)
        self.assertFalse(old.is_in_duration(0.))

    # -----------------------------------------------------------------------

    def test_te5ter_the_last_use_is_what_counts(self):
        """TE5. A minute on either side of the duration after the last use,
        whatever the name says and whatever duration is set. C1

        """
        for duration in (10. * MINUTE, 30. * MINUTE, 120. * MINUTE):
            self.settings.duration = duration
            for made in (time.time() - 5. * duration, time.time() - duration - 2. * MINUTE):
                with self.subTest(duration=duration, made=made):
                    folder = swappDepositFolder(swappDepositFolder.a_name_for(made), self.settings)
                    self.assertTrue(folder.is_in_duration(time.time() - duration + MINUTE))
                    self.assertFalse(folder.is_in_duration(time.time() - duration - MINUTE))
                    self.assertFalse(folder.is_in_duration(0.))

    # -----------------------------------------------------------------------

    def test_te6_a_name_this_domain_never_made(self):
        """TE6. It carries no moment, and it is not in its duration. C1"""
        for name in ("", "..", "a_folder", "1234", "/etc"):
            folder = swappDepositFolder(name, self.settings)
            self.assertEqual(0., folder.moment())
            self.assertFalse(folder.is_in_duration(0.))
            self.assertFalse(folder.is_in_duration(time.time()))

    # -----------------------------------------------------------------------

    def test_te29_how_long_a_folder_has_left(self):
        """TE29. It follows from the last use and from the duration, whatever
        duration is set. It is zero once it ran out, never less, and zero for a
        name this domain never made. C1, R8

        """
        for duration in (10. * MINUTE, 30. * MINUTE, 120. * MINUTE):
            self.settings.duration = duration
            with self.subTest(duration=duration):
                now = time.time()
                folder = swappDepositFolder(swappDepositFolder.a_name_for(now - 5. * duration), self.settings)
                self.assertAlmostEqual(duration, folder.time_left(now), delta=2.)
                self.assertAlmostEqual(MINUTE, folder.time_left(now - duration + MINUTE), delta=2.)
                self.assertEqual(0., folder.time_left(now - duration - MINUTE))
                self.assertEqual(0., folder.time_left(0.))
                young = swappDepositFolder(swappDepositFolder.a_name_for(now - MINUTE), self.settings)
                self.assertAlmostEqual(duration - MINUTE, young.time_left(0.), delta=2.)
                self.assertEqual(0., swappDepositFolder("a_folder", self.settings).time_left(now))

    # -----------------------------------------------------------------------

    def test_te31_how_long_before_the_end_a_person_is_warned(self):
        """TE31. It is brought down when the duration is made shorter, and it
        never exceeds half of it. It is not set under twenty seconds. D5, C14

        """
        self.assertLessEqual(self.settings.warned_before, self.settings.duration / 2.)
        for duration in (60. * MINUTE, 4. * MINUTE, 2. * MINUTE):
            self.settings.duration = duration
            self.assertLessEqual(self.settings.warned_before, duration / 2.)
        self.assertEqual(MINUTE, self.settings.warned_before)

        self.settings.warned_before = 20.
        self.assertEqual(20., self.settings.warned_before)
        for before in (19., 61.):
            with self.assertRaises(sppasValueError):
                self.settings.warned_before = before

    # -----------------------------------------------------------------------

    def test_te5bis_two_names_made_at_one_moment_differ(self):
        """TE5. What the name carries besides the moment is drawn: two folders
        made in one second are two names.

        """
        moment = time.time()
        self.assertNotEqual(swappDepositFolder.a_name_for(moment), swappDepositFolder.a_name_for(moment))

# ---------------------------------------------------------------------------


class TestFileAddress(unittest.TestCase):
    """TE7 to TE9. It touches no disk: nothing is written here either."""

    def setUp(self):
        self.settings = swappDepositSettings()
        self.address = swappFileAddress(self.settings)
        self.deposit_folder = swappDepositFolder.a_name_for(time.time())

    # -----------------------------------------------------------------------

    def test_te7_an_address_names_a_folder_and_a_name(self):
        """TE7. What it is made of is what is read back from it. C10"""
        address = self.address.address_of(self.deposit_folder, "a.wav")
        self.assertTrue(len(address) > 0)
        self.assertEqual((self.deposit_folder, "a.wav"),
                         self.address.what_it_names(address))

    # -----------------------------------------------------------------------

    def test_te8_an_address_names_nothing_else_of_the_machine(self):
        """TE8. A name which climbs out of the space, a path of the machine, a
        folder which is not one: each of them names nothing, and none of them is
        read as a file to give. C10

        """
        for folder, name in (
                (self.deposit_folder, "../../etc/passwd"),
                (self.deposit_folder, "/etc/passwd"),
                (self.deposit_folder, ".."),
                ("..", "a.wav"),
                ("/etc", "passwd"),
                ("", "a.wav"),
                (self.deposit_folder, "")):
            self.assertEqual(("", ""), self.address.what_it_names(
                self.address.address_of(folder, name)))

        for address in ("", "/etc/passwd", "..", self.deposit_folder,
                        self.deposit_folder + "/../../etc/passwd"):
            self.assertEqual(("", ""), self.address.what_it_names(address))

    # -----------------------------------------------------------------------

    def test_te9_what_authorizes_never_outlives_a_folder(self):
        """TE9. Making an address is a use of the folder, which lives its whole
        duration from there: what authorizes the address never lasts longer,
        whatever duration is set. C3

        """
        self.assertLessEqual(self.address.signature_life(), self.settings.duration)

        for duration in (5. * MINUTE, 60. * MINUTE, 10. * MINUTE):
            self.settings.duration = duration
            self.assertLessEqual(self.address.signature_life(), duration)

        self.settings.signature_life = self.settings.duration
        with self.assertRaises(sppasValueError):
            self.settings.signature_life = self.settings.duration + 1.
        self.assertEqual(self.settings.duration, self.address.signature_life())

# ---------------------------------------------------------------------------


class TestSpaceFolder(unittest.TestCase):
    """TE10 to TE15. On a space of its own, deleted with the test."""

    def setUp(self):
        self.settings = swappDepositSettings()
        self.settings.space = tempfile.mkdtemp(prefix="test_deposit_")
        self.space_folder = swappSpaceFolder(self.settings)

    def tearDown(self):
        shutil.rmtree(self.settings.space, ignore_errors=True)

    # -----------------------------------------------------------------------

    def test_te10_what_is_made_stands_in_the_listing(self):
        """TE10. A deposit folder stands in the listing of the space; a file stands in
        the listing of its folder. The two tables, seen on a disk.

        """
        self.assertEqual(list(), self.space_folder.folders())

        name = self.space_folder.make_deposit_folder(swappDepositFolder.a_name_for(time.time()))
        self.assertTrue(len(name) > 0)
        self.assertEqual([name], self.space_folder.folders())
        self.assertEqual(list(), self.space_folder.files(name))

        self.space_folder.make_a_file(name, "a.wav", b"12345")
        self.assertEqual(["a.wav"], self.space_folder.files(name))

    # -----------------------------------------------------------------------

    def test_te11_the_volume_of_a_folder(self):
        """TE11. The sum of the sizes it holds; zero when it holds nothing,
        and zero when the folder is not there. C5

        """
        self.assertEqual(0, self.space_folder.volume("no_such_folder"))

        name = self.space_folder.make_deposit_folder(swappDepositFolder.a_name_for(time.time()))
        self.assertEqual(0, self.space_folder.volume(name))

        self.space_folder.make_a_file(name, "a.wav", b"12345")
        self.assertEqual(5, self.space_folder.volume(name))
        self.space_folder.make_a_file(name, "b.wav", b"123")
        self.assertEqual(8, self.space_folder.volume(name))

    # -----------------------------------------------------------------------

    def test_te12_a_file_is_read_back_as_it_was_written(self):
        """TE12. Byte for byte, and under the name it was given. Nothing here
        judges what the bytes say. C7

        """
        name = self.space_folder.make_deposit_folder(swappDepositFolder.a_name_for(time.time()))
        content = bytes(range(256)) * 8
        self.space_folder.make_a_file(name, "a.bin", content)

        self.assertEqual(content, self.space_folder.read(name, "a.bin"))
        self.assertEqual(b"", self.space_folder.read(name, "b.bin"))
        self.assertEqual(b"", self.space_folder.read("no_such_folder", "a.bin"))

    # -----------------------------------------------------------------------

    def test_te13_deleting_a_folder_deletes_what_it_held(self):
        """TE13. Not one file left, not one folder: the cascade of the logical
        level, seen on a disk. R1, T06

        """
        name = self.space_folder.make_deposit_folder(swappDepositFolder.a_name_for(time.time()))
        self.space_folder.make_a_file(name, "a.wav", b"12345")
        self.space_folder.make_a_file(name, "b.wav", b"12345")

        self.space_folder.delete(name)

        self.assertEqual(list(), self.space_folder.folders())
        self.assertEqual(list(), self.space_folder.files(name))
        self.assertFalse(os.path.exists(os.path.join(self.settings.space, name)))

        # Deleting what is not there does nothing wrong.
        self.space_folder.delete(name)
        self.space_folder.delete("no_such_folder")

    # -----------------------------------------------------------------------

    def test_te14_a_file_whose_name_is_taken(self):
        """TE14. The making is refused by the name itself, and what stood there
        is what it was: not the bytes of the second, not a mixture. C8

        """
        name = self.space_folder.make_deposit_folder(swappDepositFolder.a_name_for(time.time()))
        self.assertTrue(self.space_folder.make_a_file(name, "a.wav", b"first"))

        self.assertFalse(self.space_folder.make_a_file(name, "a.wav", b"second-and-longer"))

        self.assertEqual(b"first", self.space_folder.read(name, "a.wav"))
        self.assertEqual(["a.wav"], self.space_folder.files(name))

    # -----------------------------------------------------------------------

    def test_te15_a_folder_whose_name_is_taken(self):
        """TE15. Nothing is made, and the folder which was there is untouched. C8"""
        name = self.space_folder.make_deposit_folder(swappDepositFolder.a_name_for(time.time()))
        self.space_folder.make_a_file(name, "a.wav", b"first")

        self.assertEqual("", self.space_folder.make_deposit_folder(name))

        self.assertEqual([name], self.space_folder.folders())
        self.assertEqual(["a.wav"], self.space_folder.files(name))
        self.assertEqual(b"first", self.space_folder.read(name, "a.wav"))

# ---------------------------------------------------------------------------


class TestDepositSpace(unittest.TestCase):
    """TE16 to TE19, TE23 to TE28, TE32, TE33, TE35, TE37 to TE43, TE45 to TE47, TE50, TE51. The façade."""

    def setUp(self):
        self.settings = swappDepositSettings()
        self.settings.space = tempfile.mkdtemp(prefix="test_deposit_")
        self.space = swappDepositSpace(self.settings)
        self.space_folder = swappSpaceFolder(self.settings)

    def tearDown(self):
        shutil.rmtree(self.settings.space, ignore_errors=True)

    # -----------------------------------------------------------------------

    def a_folder(self, made, used):
        """Make on the disk a deposit folder made and used the given seconds ago."""
        name = self.space_folder.make_deposit_folder(swappDepositFolder.a_name_for(time.time() - made))
        self.space_folder.set_last_use(name, time.time() - used)
        return name

    # -----------------------------------------------------------------------

    def an_old_folder(self):
        """Make on the disk a deposit folder which has outlived its duration."""
        duration = self.settings.duration
        return self.a_folder(duration + 2. * MINUTE, duration + MINUTE)

    # -----------------------------------------------------------------------

    def test_te16_the_judging_comes_before_the_writing(self):
        """TE16. A file beyond the size is refused and nothing appears in the
        folder. A file written and then removed would be the tasks reversed.

        """
        folder, when = self.space.ask_for_deposit_folder()
        self.assertTrue(len(folder) > 0)
        self.assertEqual(0., when)

        too_big = b"x" * (self.settings.file_size + 1)
        given, reason = self.space.put(folder, "a.wav", too_big)

        self.assertFalse(given)
        self.assertTrue(len(reason) > 0)
        self.assertEqual(list(), self.space_folder.files(folder))
        self.assertEqual(0, self.space_folder.volume(folder))

    # -----------------------------------------------------------------------

    def test_te17_a_folder_which_is_out_of_date(self):
        """TE17. It takes nothing, gives no address and serves nothing, whether
        or not it has been swept. The reading is what holds C1, not the
        sweeping.

        """
        address = swappFileAddress(self.settings)

        folder = self.an_old_folder()
        given, reason = self.space.put(folder, "a.wav", b"12345")
        self.assertFalse(given)
        self.assertTrue(len(reason) > 0)

        for answer in (lambda name: self.space.address_of(name, "a.wav"),
                       lambda name: self.space.path_of(name, "a.wav"),
                       lambda name: self.space.serve(address.address_of(name, "a.wav")),
                       lambda name: self.space.remove(name, "a.wav"),
                       lambda name: self.space.is_in_duration(name)):
            folder = self.an_old_folder()
            self.space_folder.make_a_file(folder, "a.wav", b"12345")
            self.assertFalse(answer(folder))

    # -----------------------------------------------------------------------

    def test_te17bis_a_folder_which_was_deleted_from_outside(self):
        """TE17. A folder deleted before its hour by something else than this
        domain takes nothing, and the reason is not that a name is taken.

        """
        folder, _when = self.space.ask_for_deposit_folder()
        self.assertEqual((True, ""), self.space.put(folder, "a.wav", b"12345"))
        self.assertEqual((False, MSG_NAME_TAKEN), self.space.put(folder, "a.wav", b"12345"))

        shutil.rmtree(os.path.join(self.settings.space, folder))

        self.assertEqual((False, MSG_OUT_OF_DATE), self.space.put(folder, "a.wav", b"12345"))
        self.assertFalse(self.space.is_in_duration(folder))
        self.assertEqual("", self.space.address_of(folder, "a.wav"))
        self.assertEqual("", self.space.path_of(folder, "a.wav"))
        self.assertFalse(self.space.remove(folder, "a.wav"))
        self.assertEqual(list(), self.space_folder.folders())

    # -----------------------------------------------------------------------

    def test_te23_a_file_taken_out_of_a_folder(self):
        """TE23. It stands there no more, the folder stays, and the other
        files of the folder are untouched. T07

        """
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "a.wav", b"12345")
        self.space.put(folder, "b.wav", b"67890")

        self.assertTrue(self.space.remove(folder, "a.wav"))

        self.assertEqual(["b.wav"], self.space_folder.files(folder))
        self.assertIn(folder, self.space_folder.folders())
        self.assertEqual(b"67890", self.space_folder.read(folder, "b.wav"))

    # -----------------------------------------------------------------------

    def test_te23bis_taking_out_what_is_not_there(self):
        """TE23. Does nothing wrong and says so: a caller which tried twice
        is not an error. An old folder takes nothing out either. T07

        """
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "a.wav", b"12345")

        self.assertFalse(self.space.remove(folder, "never_given.wav"))
        self.assertTrue(self.space.remove(folder, "a.wav"))
        self.assertFalse(self.space.remove(folder, "a.wav"))
        self.assertIn(folder, self.space_folder.folders())

        old = self.an_old_folder()
        self.assertFalse(self.space.remove(old, "a.wav"))

    # -----------------------------------------------------------------------

    def test_te18_what_is_out_of_date_goes_without_being_asked(self):
        """TE18. A folder which outlived its duration is gone from the listing
        after any operation at all, nobody having asked for it. C2, RO2

        """
        old = self.an_old_folder()
        self.assertEqual([old], self.space_folder.folders())

        self.space.what_is_accepted()

        self.assertEqual(list(), self.space_folder.folders())

    # -----------------------------------------------------------------------

    def test_te18bis_a_folder_in_its_duration_stays(self):
        """TE18. What the sweep does not reach is what is still in its duration."""
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "a.wav", b"12345")

        self.space.what_is_accepted()

        self.assertEqual([folder], self.space_folder.folders())
        self.assertEqual(["a.wav"], self.space_folder.files(folder))

    # -----------------------------------------------------------------------

    def test_te19_an_address_serves_nothing_else_of_the_machine(self):
        """TE19. The test this design rests on. A door which is not tested is a
        consigne. C10

        """
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "a.wav", b"12345")
        self.assertEqual(b"12345", self.space.serve(
            self.space.address_of(folder, "a.wav")))

        beside = os.path.join(os.path.dirname(self.settings.space), "beside.txt")
        with open(beside, "wb") as fp:
            fp.write(b"not of a deposit folder")

        for address in (
                self.space.address_of(folder, "../beside.txt"),
                self.space.address_of(folder, "/etc/passwd"),
                self.space.address_of("..", "beside.txt"),
                self.space.address_of(self.an_old_folder(), "a.wav"),
                "/etc/passwd",
                "../beside.txt",
                ""):
            self.assertEqual(b"", self.space.serve(address))

        os.remove(beside)

    # -----------------------------------------------------------------------

    def test_te24_a_folder_which_is_used_stays(self):
        """TE24. It was made twice the duration ago and used since: it stands,
        and it answers. C1, R7

        """
        duration = self.settings.duration
        for answered in ("put", "address_of", "serve", "listing"):
            with self.subTest(answered=answered):
                folder = self.a_folder(2. * duration, duration - MINUTE)
                self.space_folder.make_a_file(folder, "a.wav", b"12345")

                if answered == "put":
                    self.assertEqual((True, ""), self.space.put(folder, "b.wav", b"67890"))
                elif answered == "address_of":
                    self.assertTrue(len(self.space.address_of(folder, "a.wav")) > 0)
                elif answered == "serve":
                    address = swappFileAddress(self.settings).address_of(folder, "a.wav")
                    self.assertEqual(b"12345", self.space.serve(address))
                else:
                    self.space.what_is_accepted()

                self.assertIn(folder, self.space_folder.folders())

    # -----------------------------------------------------------------------

    def test_te25_what_is_answered_is_a_use(self):
        """TE25. The last use is then now; what is refused leaves it as it was,
        and so does what is asked of another folder. R7

        """
        address = swappFileAddress(self.settings)
        folder, _ = self.space.ask_for_deposit_folder()
        self.assertAlmostEqual(time.time(), self.space_folder.last_use(folder), delta=2.)
        other, _ = self.space.ask_for_deposit_folder()
        self.space.put(other, "a.wav", b"12345")
        self.space.put(folder, "a.wav", b"12345")

        before = time.time() - 10. * MINUTE
        answered = (lambda: self.space.put(folder, "b.wav", b"12345")[0],
                    lambda: self.space.address_of(folder, "a.wav"),
                    lambda: self.space.path_of(folder, "a.wav"),
                    lambda: self.space.serve(address.address_of(folder, "a.wav")),
                    lambda: self.space.put(folder, "b.wav", b"6789", overwrite=True)[0],
                    lambda: self.space.keep(folder),
                    lambda: self.space.remove(folder, "b.wav"))
        for i, what in enumerate(answered):
            with self.subTest(answered=i):
                self.space_folder.set_last_use(folder, before)
                self.space_folder.set_last_use(other, before)
                self.assertTrue(what())
                self.assertAlmostEqual(time.time(), self.space_folder.last_use(folder), delta=2.)
                self.assertEqual(before, self.space_folder.last_use(other))

        refused = (lambda: self.space.put(folder, "a.wav", b"12345")[0],
                   lambda: self.space.put(folder, ".a", b"12345")[0],
                   lambda: self.space.put(folder, "c.wav", b"x" * (self.settings.file_size + 1))[0],
                   lambda: self.space.address_of(folder, "c.wav"),
                   lambda: self.space.path_of(folder, "c.wav"),
                   lambda: self.space.serve(address.address_of(folder, "c.wav")),
                   lambda: self.space.remove(folder, "c.wav"))
        for i, what in enumerate(refused):
            with self.subTest(refused=i):
                self.space_folder.set_last_use(folder, before)
                self.assertFalse(what())
                self.assertEqual(before, self.space_folder.last_use(folder))

        # The forgetting is not a use: it would otherwise keep every folder.
        self.space.what_is_accepted()
        self.assertEqual(before, self.space_folder.last_use(folder))

    # -----------------------------------------------------------------------

    def test_te32_a_question_is_not_a_use(self):
        """TE32. However many times it is asked, the folder runs out at its hour. C12"""
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "a.wav", b"12345")
        self.space.put(folder, "a.wav", b"67890", overwrite=True)
        before = time.time() - 10. * MINUTE
        self.space_folder.set_last_use(folder, before)

        for i in range(20):
            self.assertGreater(self.space.time_left(folder), 0.)
            self.assertTrue(self.space.is_in_duration(folder))
            self.assertEqual("a.backup.wav", self.space.backup_of(folder, "a.wav"))
            self.assertEqual("", self.space.backup_of(folder, "b.wav"))
        self.assertEqual(before, self.space_folder.last_use(folder))

    # -----------------------------------------------------------------------

    def test_te33_a_folder_is_kept(self):
        """TE33. Its last use is now, twenty times in a row. What is out of date
        is not kept, and is not made again. T10, C14

        """
        duration = self.settings.duration
        folder = self.a_folder(2. * duration, duration - MINUTE)
        for i in range(20):
            self.space_folder.set_last_use(folder, time.time() - duration + MINUTE)
            self.assertTrue(self.space.keep(folder))
            self.assertAlmostEqual(duration, self.space.time_left(folder), delta=2.)

        old = self.an_old_folder()
        self.assertFalse(self.space.keep(old))
        self.assertEqual([folder], self.space_folder.folders())
        for name in (old, "", "..", "never_made"):
            self.assertFalse(self.space.keep(name))
            self.assertEqual(0., self.space.time_left(name))

    # -----------------------------------------------------------------------

    def test_te35_what_is_answered_is_never_more_than_what_is_left(self):
        """TE35. The time which is answered, added to the instant before it was
        asked, is never later than the end of the folder. C13

        """
        folder, _ = self.space.ask_for_deposit_folder()
        end = self.space_folder.last_use(folder) + self.space.duration()
        for i in range(20):
            asked = time.time()
            self.assertLessEqual(asked + self.space.time_left(folder), end + 0.001)

    # -----------------------------------------------------------------------

    def test_te37_a_file_is_written_over(self):
        """TE37. Its name holds the new bytes, and its backup the old ones. The
        backup is a file like any other. Nothing of it when it is not asked
        for. R9, C16, RO12

        """
        cases = (("record-01.wav", "record-01.backup.wav"),
                 ("a.tar.gz", "a.tar.backup.gz"),
                 ("README", "README.backup"))
        first, second = bytes(range(256)), b"second\r\n\x00\xff"
        for name, backup in cases:
            with self.subTest(name=name):
                folder, _ = self.space.ask_for_deposit_folder()
                self.assertEqual((True, ""), self.space.put(folder, name, first))
                self.assertEqual((False, MSG_NAME_TAKEN), self.space.put(folder, name, second))
                self.assertEqual("", self.space.backup_of(folder, name))
                self.assertEqual([name], self.space_folder.files(folder))

                self.assertEqual((True, ""), self.space.put(folder, name, second, overwrite=True))

                self.assertEqual(backup, self.space.backup_of(folder, name))
                self.assertEqual(second, self.space_folder.read(folder, name))
                self.assertEqual(first, self.space_folder.read(folder, backup))
                self.assertEqual(sorted([name, backup]), self.space_folder.files(folder))
                self.assertEqual(len(first) + len(second), self.space_folder.volume(folder))
                self.assertEqual(first, self.space.serve(self.space.address_of(folder, backup)))
                self.assertEqual(second, self.space.serve(self.space.address_of(folder, name)))

                # Nothing which is hidden stays in the folder, but the file of the last use.
                self.assertEqual(sorted([name, backup, ".session"]),
                                 sorted(os.listdir(os.path.join(self.settings.space, folder))))

    # -----------------------------------------------------------------------

    def test_te38_a_file_has_one_backup(self):
        """TE38. It is the most recent, and the folder holds two files. C16"""
        folder, _ = self.space.ask_for_deposit_folder()
        for content in (b"1", b"22", b"333"):
            self.assertEqual((True, ""), self.space.put(folder, "a.wav", content, overwrite=True))
        self.assertEqual(["a.backup.wav", "a.wav"], self.space_folder.files(folder))
        self.assertEqual(b"333", self.space_folder.read(folder, "a.wav"))
        self.assertEqual(b"22", self.space_folder.read(folder, self.space.backup_of(folder, "a.wav")))

    # -----------------------------------------------------------------------

    def test_te39_a_writing_over_which_is_refused(self):
        """TE39. The file and its backup are what they were. The volume counts
        the file, and not the backup which goes. T03, C5

        """
        self.settings.file_size = 60
        self.settings.folder_volume = 100
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "a.wav", b"1" * 50)
        self.space.put(folder, "a.wav", b"2" * 40, overwrite=True)

        for content, reason in ((b"3" * 61, MSG_SIZE), (b"3" * 60, "")):
            self.assertEqual((len(reason) == 0, reason), self.space.put(folder, "a.wav", content, overwrite=True))
        self.assertEqual(b"2" * 40, self.space_folder.read(folder, "a.backup.wav"))

        self.assertEqual((False, MSG_VOLUME), self.space.put(folder, "a.wav", b"4" * 41, overwrite=True))
        self.assertEqual(b"3" * 60, self.space_folder.read(folder, "a.wav"))
        self.assertEqual(b"2" * 40, self.space_folder.read(folder, "a.backup.wav"))
        self.assertEqual([".session", "a.backup.wav", "a.wav"],
                         sorted(os.listdir(os.path.join(self.settings.space, folder))))

    # -----------------------------------------------------------------------

    def test_te40_a_file_which_bears_the_name_of_the_backup(self):
        """TE40. It is no backup: it is untouched, and the backup has another name. C16"""
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "a.backup.wav", b"of the person")
        self.space.put(folder, "a.wav", b"1")
        for content, backup in ((b"2", b"1"), (b"3", b"2")):
            self.assertEqual((True, ""), self.space.put(folder, "a.wav", content, overwrite=True))
            self.assertEqual("a.backup-2.wav", self.space.backup_of(folder, "a.wav"))
            self.assertEqual(backup, self.space_folder.read(folder, "a.backup-2.wav"))
            self.assertEqual(b"of the person", self.space_folder.read(folder, "a.backup.wav"))

    # -----------------------------------------------------------------------

    def test_te40bis_a_backup_which_is_written_over(self):
        """TE40. What the caller puts under the name of a backup is its own: it is
        the backup of nothing, and it is not deleted for one. C16

        """
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "a.wav", b"1")
        self.space.put(folder, "a.wav", b"2", overwrite=True)
        self.space.put(folder, "a.backup.wav", b"of the caller", overwrite=True)
        self.assertEqual("", self.space.backup_of(folder, "a.wav"))

        self.space.put(folder, "a.wav", b"3", overwrite=True)
        self.assertEqual(b"of the caller", self.space_folder.read(folder, "a.backup.wav"))
        self.assertEqual(b"2", self.space_folder.read(folder, self.space.backup_of(folder, "a.wav")))

        # As when the backup was taken out, and the name given to another file.
        self.space.remove(folder, "a.backup.wav")
        self.space.put(folder, "a.backup.wav", b"of the person")
        self.space.put(folder, "a.wav", b"4", overwrite=True)
        self.assertEqual(b"of the person", self.space_folder.read(folder, "a.backup.wav"))

    # -----------------------------------------------------------------------

    def test_te41_writing_over_what_does_not_stand(self):
        """TE41. The file is put, and it has no backup. The refusals are the same ones. T03"""
        folder, _ = self.space.ask_for_deposit_folder()
        self.assertEqual((True, ""), self.space.put(folder, "a.wav", b"1", overwrite=True))
        self.assertEqual("", self.space.backup_of(folder, "a.wav"))
        self.assertEqual(["a.wav"], self.space_folder.files(folder))

        self.assertEqual((False, MSG_HIDDEN_FILE), self.space.put(folder, ".session", b"1", overwrite=True))
        self.assertEqual((False, MSG_OUT_OF_DATE), self.space.put(self.an_old_folder(), "a.wav", b"1", overwrite=True))
        for name in ("", "..", "../a.wav", "/etc/passwd"):
            self.assertFalse(self.space.put(folder, name, b"1", overwrite=True)[0])
        self.assertEqual(["a.wav"], self.space_folder.files(folder))

    # -----------------------------------------------------------------------

    def test_te42_the_backup_is_known_after_a_use(self):
        """TE42. The last use is written without losing the name of the backup. The physical level"""
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "a.wav", b"1")
        self.space.put(folder, "a.wav", b"2", overwrite=True)
        uses = (lambda: self.space.put(folder, "b.wav", b"1"),
                lambda: self.space.address_of(folder, "a.wav"),
                lambda: self.space.path_of(folder, "a.wav"),
                lambda: self.space.serve(swappFileAddress.PREFIX + folder + "/a.wav"),
                lambda: self.space.keep(folder),
                lambda: self.space.remove(folder, "b.wav"))
        for use in uses:
            self.assertTrue(use())
            self.assertEqual("a.backup.wav", self.space.backup_of(folder, "a.wav"))

        # What the hidden file holds may be anything: nothing is raised.
        session = os.path.join(self.settings.space, folder, ".session")
        for written in ('{"backups": 5}', '{"backups": {"a.wav": 5}}', '{"backups": {"a.wav": "../x"}}', "["):
            with open(session, "w") as fp:
                fp.write(written)
            self.assertEqual("", self.space.backup_of(folder, "a.wav"))

    # -----------------------------------------------------------------------

    def test_te43_the_file_or_its_backup_is_taken_out(self):
        """TE43. A file whose backup was taken out has none; the backup of a file
        which was taken out stays, and is the backup of nothing. R2, T11

        """
        folder, _ = self.space.ask_for_deposit_folder()
        for name in ("a.wav", "b.wav"):
            self.space.put(folder, name, b"1")
            self.space.put(folder, name, b"2", overwrite=True)

        self.assertTrue(self.space.remove(folder, "a.backup.wav"))
        self.assertEqual("", self.space.backup_of(folder, "a.wav"))
        self.assertEqual("b.backup.wav", self.space.backup_of(folder, "b.wav"))

        self.assertTrue(self.space.remove(folder, "b.wav"))
        self.assertEqual("", self.space.backup_of(folder, "b.wav"))
        self.assertEqual(["a.wav", "b.backup.wav"], self.space_folder.files(folder))
        self.space.put(folder, "b.wav", b"3")
        self.assertEqual("", self.space.backup_of(folder, "b.wav"))

    # -----------------------------------------------------------------------

    def test_te45_served_locally_no_file_is_too_big(self):
        """TE45. Neither the size of a file nor the volume of a folder is refused. D2, D3"""
        size = self.settings.file_size + 1
        volume = self.settings.folder_volume + 1
        for local in (True, False):
            with self.subTest(served_locally=local), \
                    mock.patch.object(swapp_settings, "served_locally", local):
                settings = swappDepositSettings()
                settings.space = self.settings.space
                acceptance = swappSpaceAcceptance(settings)
                self.assertEqual([int, int, int], [type(value) for value in acceptance.what_is_accepted()])
                self.assertEqual(local, acceptance.accepts_size(size))
                self.assertEqual(local, acceptance.accepts_volume(volume))
                self.assertEqual(local, acceptance.accepts_size(1024 ** 4))

                space = swappDepositSpace(settings)
                self.assertEqual([int, int, int], [type(value) for value in space.what_is_accepted()])
                folder, _ = space.ask_for_deposit_folder()
                self.assertEqual(local, space.put(folder, "a.wav", b"x" * size)[0])
                self.assertEqual(local, space.put(folder, "a.wav", b"y" * size, overwrite=True)[0])

    # -----------------------------------------------------------------------

    def test_te46_served_locally_no_folder_goes(self):
        """TE46. None is deleted, however long ago it was used, and none is refused for their number. C1, C6"""
        ago = 30. * 24. * 60. * MINUTE
        for local in (True, False):
            with self.subTest(served_locally=local), \
                    mock.patch.object(swapp_settings, "served_locally", local):
                settings = swappDepositSettings()
                settings.space = os.path.join(self.settings.space, str(local))
                space = swappDepositSpace(settings)
                folder, _ = space.ask_for_deposit_folder()
                space.put(folder, "a.wav", b"not saved")
                swappSpaceFolder(settings).set_last_use(folder, time.time() - ago)

                # Another page asks for a folder, then the first one goes on.
                given = [space.ask_for_deposit_folder()[0] for _i in range(self.settings.max_folders + 5)]
                self.assertEqual(local, "" not in given)
                self.assertEqual(local, space.is_in_duration(folder))
                self.assertEqual(local, len(space.path_of(folder, "a.wav")) > 0)
                self.assertEqual(local, space.put(folder, "a.wav", b"saved", overwrite=True)[0])

    # -----------------------------------------------------------------------

    def test_te46bis_what_is_answered_is_the_same_everywhere(self):
        """TE46. The times are numbers of seconds an hour can be made of. The space is not the one of a server."""
        spaces = list()
        for local in (True, False):
            with self.subTest(served_locally=local), \
                    mock.patch.object(swapp_settings, "served_locally", local):
                settings = swappDepositSettings()
                spaces.append(settings.space)
                settings.space = os.path.join(self.settings.space, str(local))
                space = swappDepositSpace(settings)
                folder, when = space.ask_for_deposit_folder()
                self.assertEqual(0., when)
                for seconds in (space.duration(), space.warned_before(), space.time_left(folder)):
                    self.assertIsInstance(seconds, float)
                    self.assertGreaterEqual(time.localtime(time.time() + seconds).tm_year, time.localtime().tm_year)
                self.assertAlmostEqual(space.duration(), space.time_left(folder), delta=2.)
        self.assertNotEqual(spaces[0], spaces[1])

    # -----------------------------------------------------------------------

    def test_te47_the_folders_are_put_into_the_trash(self):
        """TE47. Each one is there with its name and all it holds, the ones which ran out too. T12"""
        trash = tempfile.mkdtemp(prefix="test_deposit_trash_")
        self.addCleanup(shutil.rmtree, trash, ignore_errors=True)
        with mock.patch("sppas.core.coreutils.trash.paths", mock.Mock(trash=trash)):
            # Nothing is put there when there is no folder, or no space.
            self.space.put_into_trash()
            shutil.rmtree(self.settings.space)
            self.space.put_into_trash()
            self.assertEqual(list(), os.listdir(trash))

            folder, _ = self.space.ask_for_deposit_folder()
            self.space.put(folder, "a.wav", b"first")
            self.space.put(folder, "a.wav", b"second", overwrite=True)
            backup = self.space.backup_of(folder, "a.wav")
            old = self.an_old_folder()
            self.space_folder.make_a_file(old, "b.wav", b"old")

            self.space.put_into_trash()

        self.assertEqual(1, len(os.listdir(trash)))
        moved = os.path.join(trash, os.listdir(trash)[0])
        self.assertEqual(sorted((folder, old)), sorted(os.listdir(moved)))
        for where, name, content in ((folder, "a.wav", b"second"), (folder, backup, b"first"), (old, "b.wav", b"old")):
            with open(os.path.join(moved, where, name), "rb") as fd:
                self.assertEqual(content, fd.read())

        # The space is empty, and a folder can be asked for.
        self.assertEqual(list(), self.space_folder.folders())
        self.assertFalse(self.space.is_in_duration(folder))
        self.assertGreater(len(self.space.ask_for_deposit_folder()[0]), 0)

    # -----------------------------------------------------------------------

    def a_local_space(self):
        """Return the settings of a space served locally, and the space."""
        with mock.patch.object(swapp_settings, "served_locally", True):
            settings = swappDepositSettings()
        settings.space = self.settings.space
        return settings, swappDepositSpace(settings)

    # -----------------------------------------------------------------------

    def test_te50_what_was_left_is_found_again(self):
        """TE50. Served locally, the folders which hold the file are given, the last used first. T13, B6"""
        settings, space = self.a_local_space()
        self.assertEqual(list(), space.deposit_folders_with("work.json"))

        # Two pages of an app, and a folder which holds no such file.
        folders = [space.ask_for_deposit_folder()[0] for _i in range(3)]
        self.assertEqual(list(), space.deposit_folders_with("work.json"))
        space.put(folders[0], "work.json", b"first")
        space.put(folders[1], "work.json", b"second")
        space.put(folders[2], "a.wav", b"third")
        for ago, folder in enumerate(folders):
            self.space_folder.set_last_use(folder, time.time() - (3. - ago) * MINUTE)

        # Both pages were left. Another request does not know the name of any folder.
        _, space = self.a_local_space()
        found = space.deposit_folders_with("work.json")
        self.assertEqual([folders[1], folders[0]], found)
        with open(space.path_of(found[1], "work.json"), "rb") as fd:
            self.assertEqual(b"first", fd.read())

        # That reading is a use of the folder: it comes first.
        self.assertEqual([folders[0], folders[1]], space.deposit_folders_with("work.json"))

        # A folder which does not hold the file any more is not given.
        space.remove(folders[0], "work.json")
        self.assertEqual([folders[1]], space.deposit_folders_with("work.json"))

        # SPPAS is started again: the folders are in its trash.
        trash = tempfile.mkdtemp(prefix="test_deposit_trash_")
        self.addCleanup(shutil.rmtree, trash, ignore_errors=True)
        with mock.patch("sppas.core.coreutils.trash.paths", mock.Mock(trash=trash)):
            space.put_into_trash()
        self.assertEqual(list(), space.deposit_folders_with("work.json"))

    # -----------------------------------------------------------------------

    def test_te50bis_what_is_not_given(self):
        """TE50. Neither a folder which ran out, nor any for a name which is hidden or is no name. C1, C11"""
        settings, space = self.a_local_space()
        settings.duration = 10. * MINUTE
        lives = self.a_folder(20. * MINUTE, MINUTE)
        ran_out = self.a_folder(20. * MINUTE, 11. * MINUTE)
        for folder in (lives, ran_out):
            self.space_folder.make_a_file(folder, "work.json", b"{}")

        self.assertEqual([lives], space.deposit_folders_with("work.json"))
        for name in (".session", "", ".", "..", "../work.json", "WORK", None, 3):
            with self.subTest(name=name):
                self.assertEqual(list(), space.deposit_folders_with(name))

    # -----------------------------------------------------------------------

    def test_te50ter_finding_is_not_a_use(self):
        """TE50. The last uses are as they were; with none known, the folder is of the moment its name carries. C12"""
        _, space = self.a_local_space()
        older = self.a_folder(20. * MINUTE, 5. * MINUTE)
        unknown = self.a_folder(2. * MINUTE, 0.)
        for folder in (older, unknown):
            self.space_folder.make_a_file(folder, "work.json", b"{}")
        os.remove(os.path.join(self.settings.space, unknown, ".session"))
        before = [self.space_folder.last_use(folder) for folder in (older, unknown)]

        for _i in range(3):
            self.assertEqual([unknown, older], space.deposit_folders_with("work.json"))

        self.assertEqual(before, [self.space_folder.last_use(folder) for folder in (older, unknown)])

    # -----------------------------------------------------------------------

    def test_te51_online_no_folder_is_given_back(self):
        """TE51. The space is shared: a folder is the one of whoever holds its name. C19"""
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "work.json", b"of somebody")
        self.assertTrue(self.space.is_in_duration(folder))
        for name in ("work.json", "a.wav", "", folder):
            with self.subTest(name=name):
                self.assertEqual(list(), self.space.deposit_folders_with(name))

        # The same folder, on the machine of the person.
        _, space = self.a_local_space()
        self.assertEqual([folder], space.deposit_folders_with("work.json"))

    # -----------------------------------------------------------------------

    def test_te26_a_last_use_which_cannot_be_read(self):
        """TE26. Nothing is raised: the folder is of the moment its name carries. C1"""
        duration = self.settings.duration
        written = (None, b"", b"{", b"\xff\xfe\x00", b"[]", b"5", b"{}", b'{"last_use": "now"}',
                   b'{"last_use": null}', b'{"last_use": true}', b'{"last_use": NaN}', b'{"last_use": Infinity}')
        for content in written:
            with self.subTest(content=content):
                young = self.a_folder(MINUTE, 0.)
                old = self.a_folder(duration + MINUTE, 0.)
                for folder in (young, old):
                    session = os.path.join(self.settings.space, folder, ".session")
                    os.remove(session)
                    if content is not None:
                        with open(session, "wb") as fp:
                            fp.write(content)
                    self.assertEqual(0., self.space_folder.last_use(folder))

                self.space.what_is_accepted()

                self.assertEqual([young], self.space_folder.folders())
                self.space_folder.delete(young)

        # Nothing is made again of a folder which is gone.
        self.space_folder.set_last_use(young, time.time())
        self.assertEqual(list(), self.space_folder.folders())

    # -----------------------------------------------------------------------

    def test_te27_a_name_which_begins_with_a_dot(self):
        """TE27. It is the one of a hidden file: it is refused with its reason, and
        the one this domain writes is given to nobody. C11

        """
        folder, _ = self.space.ask_for_deposit_folder()
        for name in (".session", ".a", ".a.wav"):
            self.assertEqual((False, MSG_HIDDEN_FILE), self.space.put(folder, name, b"12345"))

        self.assertEqual([".session"], os.listdir(os.path.join(self.settings.space, folder)))
        with open(os.path.join(self.settings.space, folder, ".session"), "r") as fp:
            self.assertEqual(["last_use"], list(json.load(fp)))

        self.assertEqual(list(), self.space_folder.files(folder))
        self.assertEqual(0, self.space_folder.volume(folder))
        self.assertEqual("", self.space_folder.filename_of(folder, ".session"))
        self.assertEqual("", self.space.address_of(folder, ".session"))
        self.assertEqual("", self.space.path_of(folder, ".session"))
        self.assertEqual(b"", self.space.serve(swappFileAddress.PREFIX + folder + "/.session"))
        self.assertFalse(self.space.remove(folder, ".session"))
        self.assertGreater(self.space_folder.last_use(folder), 0.)

    # -----------------------------------------------------------------------

    def test_te28_when_there_will_be_room(self):
        """TE28. The hour is the one of the folder used the longest ago, and not
        of the one which was made first. T02

        """
        self.settings.max_folders = 2
        duration = self.settings.duration
        self.a_folder(2. * duration, MINUTE)
        self.a_folder(20. * MINUTE, 15. * MINUTE)

        name, when = self.space.ask_for_deposit_folder()

        self.assertEqual("", name)
        self.assertAlmostEqual(duration - 15. * MINUTE, when, delta=2.)

# ---------------------------------------------------------------------------


class TestTwoAtOnce(unittest.TestCase):
    """TE20 to TE22, and TE44. What one request cannot show."""

    def setUp(self):
        self.settings = swappDepositSettings()
        self.settings.space = tempfile.mkdtemp(prefix="test_deposit_")
        self.space = swappDepositSpace(self.settings)
        self.space_folder = swappSpaceFolder(self.settings)

    def tearDown(self):
        shutil.rmtree(self.settings.space, ignore_errors=True)

    # -----------------------------------------------------------------------

    @staticmethod
    def together(first, second):
        """Run two things at one instant, and give back what each answered."""
        answers = dict()
        start = threading.Barrier(2)

        def run(key, what):
            start.wait()
            answers[key] = what()

        threads = (threading.Thread(target=run, args=("first", first)),
                   threading.Thread(target=run, args=("second", second)))
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

        return answers["first"], answers["second"]

    # -----------------------------------------------------------------------

    def test_te20_two_files_of_one_name_at_one_instant(self):
        """TE20. One stands and one is refused, and the one which stands is
        whole and is one of the two -- never a mixture. Which of them wins is
        not checked: nothing promises it. C8

        """
        folder, _ = self.space.ask_for_deposit_folder()

        for turn in range(20):
            name = "a%d.wav" % turn
            first = b"1" * 4096
            second = b"2" * 8192

            answers = self.together(lambda: self.space.put(folder, name, first),
                                    lambda: self.space.put(folder, name, second))

            given = [ok for ok, _ in answers]
            self.assertEqual(1, given.count(True))
            self.assertEqual(1, given.count(False))
            self.assertIn(self.space_folder.read(folder, name), (first, second))

    # -----------------------------------------------------------------------

    def test_te21_two_folders_when_there_is_room_for_one(self):
        """TE21. Both may be given, and the space may then hold one folder over
        its number. The test says that this is what happens: demanding
        exactness here would be a test written against the design. C6

        """
        self.settings.max_folders = 3
        while len(self.space_folder.folders()) < self.settings.max_folders - 1:
            self.space_folder.make_deposit_folder(swappDepositFolder.a_name_for(time.time()))

        answers = self.together(self.space.ask_for_deposit_folder,
                                self.space.ask_for_deposit_folder)

        for name, when in answers:
            self.assertTrue(len(name) > 0 or when > 0.)

        self.assertLessEqual(len(self.space_folder.folders()), self.settings.max_folders + 1)

        # The bound is verified again, on what is counted now.
        name, when = self.space.ask_for_deposit_folder()
        self.assertEqual("", name)
        self.assertGreater(when, 0.)

    # -----------------------------------------------------------------------

    def test_te22_served_while_another_request_sweeps(self):
        """TE22. The bytes, whole, or nothing at all -- never half a file. What
        was opened is read to its end. T05

        """
        content = b"x" * 1024 * 512

        for turn in range(20):
            folder, _ = self.space.ask_for_deposit_folder()
            self.space.put(folder, "a.wav", content)
            address = self.space.address_of(folder, "a.wav")

            answers = self.together(lambda: self.space.serve(address),
                                    lambda: self.space_folder.delete(folder))

            self.assertIn(answers[0], (content, b""))
            # What was deleted is not made again by the request which used it.
            self.assertEqual(list(), self.space_folder.folders())

    # -----------------------------------------------------------------------

    def test_te44_served_while_another_request_writes_over(self):
        """TE44. What the file was or what it becomes, whole, and never nothing. C17"""
        contents = [bytes([i]) * 1024 * 256 for i in range(1, 31)]
        folder, _ = self.space.ask_for_deposit_folder()
        self.space.put(folder, "a.wav", contents[0])
        address = self.space.address_of(folder, "a.wav")

        def write_over():
            return [self.space.put(folder, "a.wav", content, overwrite=True) for content in contents[1:]]

        def serve():
            return [self.space.serve(address) for i in range(100)]

        written, served = self.together(write_over, serve)

        self.assertEqual([(True, "")] * 29, written)
        for content in served:
            self.assertIn(content, contents)
        self.assertEqual(contents[-1], self.space_folder.read(folder, "a.wav"))
        self.assertEqual(contents[-2], self.space_folder.read(folder, "a.backup.wav"))

# ---------------------------------------------------------------------------


if __name__ == "__main__":
    unittest.main()
