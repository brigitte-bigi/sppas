# -*- coding: UTF-8 -*-
"""
:filename: tests.utils.test_fileutils.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests for fileutils.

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

from sppas.core.config import paths
from sppas.core.coreutils import NoDirectoryError
from sppas.src.utils.fileutils import sppasDirUtils, sppasFileUtils
from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestFileUtils(unittest.TestCase):

    def setUp(self):
        self.sample_1 = os.path.join(paths.samples, "samples-eng", "oriana1.wav")
        self.sample_2 = os.path.join(DATA, "AG_éàç_0460.TextGrid")

    def test_set_random(self):
        sf = sppasFileUtils()
        f = os.path.basename(sf.set_random())
        self.assertTrue(f.startswith("sppas_tmp_"))
        f = os.path.basename(sf.set_random(add_today=False, add_pid=False))
        self.assertEqual(16, len(f))
        f = os.path.basename(sf.set_random(root="toto", add_today=False, add_pid=False))
        self.assertTrue(f.startswith("toto_"))
        self.assertEqual(11, len(f))

    def test_exists(self):
        sf = sppasFileUtils(self.sample_1)
        self.assertEqual(sf.exists(), self.sample_1)

    def test_format(self):
        sf = sppasFileUtils(" filename with some   whitespace ")
        f = sf.clear_whitespace()
        self.assertEqual("filename_with_some_whitespace", f)
        sf = sppasFileUtils(self.sample_2)
        f = sf.to_ascii()
        self.assertTrue(f.endswith("AG_____0460.TextGrid"))

# ---------------------------------------------------------------------------


class TestDirUtils(unittest.TestCase):

    def test_dir(self):
        # normal situation
        sd = sppasDirUtils(os.path.join(paths.samples, "samples-yue"))
        fl = sd.get_files("wav")
        self.assertEqual(len(fl), 1)

        # directory does not exists
        sd = sppasDirUtils("bad-directory-name")
        with self.assertRaises(IOError):
            sd.get_files("wav")

        # no directory
        sd = sppasDirUtils(None)
        self.assertEqual(sd.get_files("wav"), [])

# ---------------------------------------------------------------------------


class TestFileUtilsInFolder(FolderTestCase):
    """Test the names of the files of a temporary folder."""

    def test_exists(self):
        """The name of the existing file is returned, whatever the case of the given one."""
        filename = self.write("a", "Audio.wav")
        self.assertEqual(filename, sppasFileUtils(filename).exists())
        self.assertEqual(filename, sppasFileUtils(self.path_of("aUDIO.WAV")).exists())
        self.assertIsNone(sppasFileUtils(self.path_of("audio.mp3")).exists())
        self.assertEqual(filename, sppasFileUtils("audio.wav").exists(self.folder))
        self.assertEqual(filename, sppasFileUtils(os.path.join("other", "audio.wav")).exists(self.folder))

    # -----------------------------------------------------------------------

    def test_exists_without_folder(self):
        """A name without folder is the one of a file of the current folder."""
        self.write("a", "Audio.wav")
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.folder)
        self.assertEqual("Audio.wav", sppasFileUtils("audio.wav").exists())
        self.assertIsNone(sppasFileUtils("audio.mp3").exists())

    # -----------------------------------------------------------------------

    def test_exists_nothing(self):
        """There is no file if its folder or its name is missing."""
        self.assertIsNone(sppasFileUtils(self.path_of(os.path.join("missing", "audio.wav"))).exists())
        self.assertIsNone(sppasFileUtils("audio.wav").exists(self.path_of("missing")))
        self.assertIsNone(sppasFileUtils("audio.wav").exists(self.write("a", "file")))
        self.assertIsNone(sppasFileUtils().exists())
        self.assertIsNone(sppasFileUtils().exists(self.folder))

    # -----------------------------------------------------------------------

    def test_exists_same_name(self):
        """The file with exactly the given name is preferred to the ones with another case."""
        with mock.patch("os.listdir", return_value=["AUDIO.wav", "audio.wav", "Audio.wav"]):
            for name in ("AUDIO.wav", "audio.wav", "Audio.wav"):
                self.assertEqual(self.path_of(name), sppasFileUtils(self.path_of(name)).exists())
            self.assertEqual(self.path_of("AUDIO.wav"), sppasFileUtils(self.path_of("audio.WAV")).exists())

    # -----------------------------------------------------------------------

    def test_set_random(self):
        """The name is the one of a missing file of the temporary folder of the system."""
        sf = sppasFileUtils()
        with mock.patch("tempfile.gettempdir", return_value=self.folder):
            with mock.patch("random.random", return_value=0.):
                name = sf.set_random(root="a", add_today=False, add_pid=False)
            self.assertEqual(self.path_of("a_000000"), name)
            self.assertEqual(name, sf.get_filename())

            self.write("", "a_000000")
            with mock.patch("random.random", side_effect=(0., 0., 0.5)):
                name = sf.set_random(root="a", add_today=False, add_pid=False)
            self.assertEqual(self.path_of("a_499999"), name)

            name = os.path.basename(sf.set_random(root="a", add_today=False))
            self.assertTrue(name.startswith("a_" + str(os.getpid()) + "_"))

    # -----------------------------------------------------------------------

    def test_format(self):
        """The whitespace and the characters which are not in ASCII are replaced."""
        sf = sppasFileUtils(" été  à la mer.wav")
        self.assertEqual("_t____la_mer.wav", sf.format())
        self.assertEqual("_t____la_mer.wav", sf.get_filename())

# ---------------------------------------------------------------------------


class TestDirUtilsInFolder(FolderTestCase):
    """Test the list of the files of a temporary folder."""

    def setUp(self):
        super(TestDirUtilsInFolder, self).setUp()
        os.makedirs(self.path_of(os.path.join("sub.wav", "deep")))
        for name in ("a.wav", "b.WAV", "c.txt", "wav", os.path.join("sub.wav", "d.wav"),
                     os.path.join("sub.wav", "deep", "e.wav")):
            self.write("", name)

    # -----------------------------------------------------------------------

    def names(self, files):
        """Return the sorted names of the files, relatively to the temporary folder."""
        return sorted(os.path.relpath(name, self.folder).replace(os.sep, "/") for name in files)

    # -----------------------------------------------------------------------

    def test_get_files(self):
        """The files are the ones with the extension, whatever its case, with or without its dot."""
        sd = sppasDirUtils(self.folder)
        for extension in ("wav", ".wav", "WAV"):
            self.assertEqual(["a.wav", "b.WAV", "sub.wav/d.wav", "sub.wav/deep/e.wav"],
                             self.names(sd.get_files(extension)))
            self.assertEqual(["a.wav", "b.WAV"], self.names(sd.get_files(extension, recurs=False)))
        self.assertEqual([], sd.get_files("mp3"))

    # -----------------------------------------------------------------------

    def test_any_extension(self):
        """All the files are listed without extension."""
        files = sppasDirUtils.dir_entries(self.folder, subdir=False)
        self.assertEqual(["a.wav", "b.WAV", "c.txt", "wav"], self.names(files))
        self.assertEqual(6, len(sppasDirUtils.dir_entries(self.folder)))
        self.assertEqual(6, len(sppasDirUtils(self.folder).get_files("*")))

    # -----------------------------------------------------------------------

    def test_missing_folder(self):
        with self.assertRaises(NoDirectoryError):
            sppasDirUtils(self.path_of("missing")).get_files("wav")
        self.assertEqual([], sppasDirUtils(None).get_files("wav"))

    # -----------------------------------------------------------------------

    def test_link_to_a_parent(self):
        """A file is listed only once if a link goes back to a folder which contains it."""
        try:
            os.symlink(self.folder, self.path_of(os.path.join("sub.wav", "parent")), target_is_directory=True)
            os.symlink(self.path_of(os.path.join("sub.wav", "deep")), self.path_of("link"), target_is_directory=True)
        except OSError:
            self.skipTest("The links can't be created.")
        self.assertEqual(["a.wav", "b.WAV", "link/e.wav", "sub.wav/d.wav", "sub.wav/deep/e.wav"],
                         self.names(sppasDirUtils(self.folder).get_files("wav")))
