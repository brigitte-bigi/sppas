# -*- coding: UTF-8 -*-
"""
:filename: tests.resources.test_hand.py
:author:   Florian Lopitaux
:contact:  contact@sppas.org
:summary:  Unit tests class of the sppasHandResource class.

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

import os
import unittest
from unittest import mock

from sppas.core.coreutils import NegativeValueError
from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import sppasEnableFeatureError
from sppas.core.coreutils import sppasIOError

from sppas.src.resources.hand import NB_SHAPES
from sppas.src.resources.hand import sppasHandResource

from tests.resources.folder_case import FolderTestCase

# ----------------------------------------------------------------------------


class TestHandResource(unittest.TestCase):

    def setUp(self):
        self.__handResource = sppasHandResource()

    # ----------------------------------------------------------------------------
    # Test Getters
    # ----------------------------------------------------------------------------

    def test_identifiers_getter(self):
        # not yet loaded
        self.assertEqual(list(), self.__handResource.get_hand_sets_identifiers())

        self.__handResource.load_hand_set("cartoonhandcue")
        self.assertEqual(["cartoonhandcue"], self.__handResource.get_hand_sets_identifiers())

        self.__handResource.load_hand_set("brigitte")
        self.assertEqual(["cartoonhandcue", "brigitte"], self.__handResource.get_hand_sets_identifiers())

    # ----------------------------------------------------------------------------

    def test_images_getter(self):
        # test get images for hands set not loaded
        self.assertIsNone(self.__handResource.get_hand_images("brigitte"))

        self.__handResource.load_hand_set("brigitte")

        self.assertIsNone(self.__handResource.get_hand_images("cartoonhandcue"))

        # test get images for hands set loaded
        images = self.__handResource.get_hand_images("brigitte")
        self.assertIsNotNone(images)
        self.assertEqual(9, len(images))

        for img_path in images:
            self.assertTrue(os.path.exists(img_path))

    # ----------------------------------------------------------------------------

    def test_sights_list_getter(self):
        # test get sights for hands set not loaded
        self.assertIsNone(self.__handResource.get_hands_sights("brigitte"))

        self.__handResource.load_hand_set("brigitte")

        self.assertIsNone(self.__handResource.get_hands_sights("cartoonhandcue"))

        # test get images for hands set loaded
        sights = self.__handResource.get_hands_sights("brigitte")
        self.assertIsNotNone(sights)
        self.assertEqual(9, len(sights))

        for current_sights_path in sights:
            self.assertTrue(os.path.exists(current_sights_path))

    # ----------------------------------------------------------------------------

    def test_hand_shape_getter(self):
        # tests wrong index value
        with self.assertRaises(NegativeValueError):
            self.__handResource.get_shape("brigitte", -8)

        with self.assertRaises(IndexRangeException):
            self.__handResource.get_shape("brigitte", 1000)

        # test get hand shape for hands set not loaded
        self.assertIsNone(self.__handResource.get_sights("brigitte", 3))
        self.__handResource.load_hand_set("brigitte")
        self.assertIsNone(self.__handResource.get_shape("cartoonhandcue", 3))

        # test get hand shape for hands set loaded
        hand_shape = self.__handResource.get_shape("brigitte", 3)
        self.assertIsNotNone(hand_shape)
        self.assertTrue(os.path.exists(hand_shape))

    # ----------------------------------------------------------------------------

    def test_sights_getter(self):
        # tests wrong index value
        with self.assertRaises(NegativeValueError):
            self.__handResource.get_shape("brigitte", -1)

        with self.assertRaises(IndexRangeException):
            self.__handResource.get_shape("brigitte", 10)

        # test get shape sights for hands set not loaded
        self.assertIsNone(self.__handResource.get_sights("brigitte", 2))
        self.__handResource.load_hand_set("brigitte")
        self.assertIsNone(self.__handResource.get_shape("cartoonhandcue", 2))

        # test get shape sights for hands set loaded
        shape_sights = self.__handResource.get_shape("brigitte", 2)
        self.assertIsNotNone(shape_sights)
        self.assertTrue(os.path.exists(shape_sights))

    # ----------------------------------------------------------------------------
    # Test Public Methods
    # ----------------------------------------------------------------------------

    def test_clear_method(self):
        # we load resources
        self.__handResource.automatic_loading()
        self.assertNotEqual(0, len(self.__handResource))

        # we clear them
        self.__handResource.clear_hands_resources()
        self.assertEqual(0, len(self.__handResource))

    # ----------------------------------------------------------------------------

    def test_automatic_loading_method(self):
        self.assertEqual(0, len(self.__handResource))

        self.__handResource.automatic_loading()

        self.assertEqual(1, len(self.__handResource))
        self.assertEqual(["brigitte"], self.__handResource.get_hand_sets_identifiers())

        self.assertEqual(9, len(self.__handResource.get_hand_images("brigitte")))
        self.assertEqual(9, len(self.__handResource.get_hands_sights("brigitte")))

    # ----------------------------------------------------------------------------

    def test_load_hand_set_method(self):
        self.assertIsNone(self.__handResource.get_hand_images("brigitte"))

        self.__handResource.load_hand_set("brigitte")

        self.assertEqual(1, len(self.__handResource))
        self.assertEqual(["brigitte"], self.__handResource.get_hand_sets_identifiers())
        self.assertEqual(9, len(self.__handResource.get_hand_images("brigitte")))
        self.assertEqual(9, len(self.__handResource.get_hands_sights("brigitte")))

    # ----------------------------------------------------------------------------

    def test_len_method(self):
        # 0 because we don't yet loaded resources
        self.assertEqual(0, len(self.__handResource))

        # load one hands set, so len = 1
        self.__handResource.load_hand_set("brigitte")
        self.assertEqual(1, len(self.__handResource))

        # load another hands set, so len = 2
        self.__handResource.load_hand_set("laurent")
        self.assertEqual(2, len(self.__handResource))

        # clear and automatic load after, so len = 2 (only 2 hands sets in the resource/cuedspeech folder)
        self.__handResource.clear_hands_resources()
        self.__handResource.automatic_loading()
        self.assertEqual(2, len(self.__handResource))

# ----------------------------------------------------------------------------


class TestHandFiles(FolderTestCase):
    """The hands sets sppasHandResource loads, in a temporary folder of resources."""

    def setUp(self):
        super().setUp()
        patcher = mock.patch("sppas.src.resources.hand.paths", mock.Mock(resources=self.folder))
        patcher.start()
        self.addCleanup(patcher.stop)
        os.mkdir(self.path_of("cuedspeech"))
        self.hands = sppasHandResource()

    # ----------------------------------------------------------------------------

    def path_of_hand(self, name):
        """Return the name of a file of a hands set, with its path."""
        return self.path_of(os.path.join("cuedspeech", name))

    # ----------------------------------------------------------------------------

    def create(self, prefix, postfix="-hands", image=".png", sights=".xra"):
        """Create the files of a hands set; return the names of its images, and the ones of its sights."""
        images = list()
        annotations = list()
        for i in range(NB_SHAPES):
            images.append(self.path_of_hand("{:s}_{:d}{:s}".format(prefix, i, image)))
            annotations.append(self.path_of_hand("{:s}_{:d}{:s}{:s}".format(prefix, i, postfix, sights)))
        for filename in images + annotations:
            self.write("", filename)

        return images, annotations

    # ----------------------------------------------------------------------------

    def test_load(self):
        """Each shape has its image and its sights, in the order of the shapes."""
        images, sights = self.create("one")
        other_images, other_sights = self.create("two", "-sights", ".jpg", ".csv")
        self.hands.load_hand_set("one")
        self.hands.load_hand_set("two", "-sights")
        self.assertEqual(["one", "two"], self.hands.get_hand_sets_identifiers())
        self.assertEqual(2, len(self.hands))
        self.assertEqual(images, self.hands.get_hand_images("one"))
        self.assertEqual(sights, self.hands.get_hands_sights("one"))
        for i in range(NB_SHAPES):
            self.assertEqual(images[i], self.hands.get_shape("one", i))
            self.assertEqual(sights[i], self.hands.get_sights("one", i))
            self.assertEqual(other_images[i], self.hands.get_shape("two", i))
            self.assertEqual(other_sights[i], self.hands.get_sights("two", i))

        # Loaded again, the set is there once.
        self.hands.load_hand_set("one")
        self.assertEqual(2, len(self.hands))

    # ----------------------------------------------------------------------------

    def test_the_preferred_files(self):
        """A PNG image is preferred to a JPEG one, and an XRA file to a CSV one."""
        self.create("one", "-hands", ".jpg", ".csv")
        images, sights = self.create("one")
        self.hands.load_hand_set("one")
        self.assertEqual(images, self.hands.get_hand_images("one"))
        self.assertEqual(sights, self.hands.get_hands_sights("one"))

    # ----------------------------------------------------------------------------

    def test_a_missing_file(self):
        """The hands set is not loaded, and the other ones are still there."""
        self.create("one")
        self.hands.load_hand_set("one")
        images, sights = self.create("two")
        for filename, said in ((images[8], "image"), (sights[0], "annotation")):
            os.remove(filename)
            with self.assertRaises(sppasIOError) as raised:
                self.hands.load_hand_set("two")
            self.assertIn("Missing " + said + " file two_", str(raised.exception))
            self.assertEqual(["one"], self.hands.get_hand_sets_identifiers())
            self.write("", filename)
        self.hands.load_hand_set("two")

        with self.assertRaises(sppasIOError):
            self.hands.load_hand_set("one", "-sights")

    # ----------------------------------------------------------------------------

    def test_an_index_which_is_not_a_shape(self):
        """It is refused, whether the hands set is loaded or not."""
        self.create("one")
        self.hands.load_hand_set("one")
        for getter in (self.hands.get_shape, self.hands.get_sights):
            for identifier in ("one", "missing"):
                with self.assertRaises(NegativeValueError) as raised:
                    getter(identifier, -1)
                self.assertIn("-1", str(raised.exception))
                with self.assertRaises(IndexRangeException) as raised:
                    getter(identifier, NB_SHAPES + 1)
                self.assertIn(str(NB_SHAPES + 1), str(raised.exception))
            self.assertIsNone(getter("missing", 0))

    # ----------------------------------------------------------------------------

    def test_the_index_after_the_last_shape(self):
        """It is refused like the next ones."""
        self.create("one")
        self.hands.load_hand_set("one")
        for getter in (self.hands.get_shape, self.hands.get_sights):
            with self.assertRaises(IndexRangeException) as raised:
                getter("one", NB_SHAPES)
            self.assertIn("[0,{:d}]".format(NB_SHAPES - 1), str(raised.exception))

    # ----------------------------------------------------------------------------

    def test_automatic_loading(self):
        """The complete hands sets are loaded; the other ones are logged, and the other files are ignored."""
        self.create("one")
        self.create("two", "-sights")
        os.remove(self.create("three")[0][4])
        for name in ("README.txt", "one.png", "four_9.png", "f5_0.png", "_0.png", "six_0"):
            self.write("", self.path_of_hand(name))
        names = sorted(os.listdir(self.path_of("cuedspeech")))
        with mock.patch("os.listdir", return_value=names):
            with self.assertLogs(level="WARNING") as logs:
                self.hands.automatic_loading()
        self.assertEqual(["one", "two"], sorted(self.hands.get_hand_sets_identifiers()))
        self.assertIn("three", "".join(logs.output))

        self.hands.clear_hands_resources()
        self.assertEqual(0, len(self.hands))
        self.assertIsNone(self.hands.get_hand_images("one"))
        self.assertIsNone(self.hands.get_hands_sights("one"))

    # ----------------------------------------------------------------------------

    def test_a_set_which_is_loaded(self):
        """The automatic loading does not load it again."""
        self.create("one", "-sights")
        images, sights = self.create("one")
        self.hands.load_hand_set("one", "-sights")
        loaded = self.hands.get_hands_sights("one")
        self.hands.automatic_loading()
        self.assertEqual(loaded, self.hands.get_hands_sights("one"))
        self.assertNotEqual(sights, loaded)

    # ----------------------------------------------------------------------------

    def test_a_complete_set_is_not_logged(self):
        """Whatever the order in which the system gives the files."""
        self.create("one")
        names = sorted(os.listdir(self.path_of("cuedspeech")), reverse=True)
        with mock.patch("os.listdir", return_value=names):
            with mock.patch("logging.warning") as logged:
                self.hands.automatic_loading()
        self.assertEqual(["one"], self.hands.get_hand_sets_identifiers())
        self.assertEqual(0, logged.call_count)

    # ----------------------------------------------------------------------------

    def test_a_missing_folder(self):
        """The feature is not enabled."""
        os.rmdir(self.path_of("cuedspeech"))
        with self.assertRaises(sppasEnableFeatureError) as raised:
            self.hands.automatic_loading()
        self.assertIn("cuedspeech", str(raised.exception))
