# -*- coding: UTF-8 -*-
"""
:filename: tests.config.test_trash.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the trash of SPPAS.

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

import datetime
import os
import re
import shutil
import tempfile
import unittest
from unittest import mock

from sppas.core.coreutils import sppasBaseProgress
from sppas.core.coreutils import sppasTrash

# ---------------------------------------------------------------------------


class ProgressForTests(sppasBaseProgress):
    """A progress which keeps all it was set with."""

    def __init__(self):
        super(ProgressForTests, self).__init__()
        self.texts = list()
        self.percents = list()

    def update(self, percent=None, message=None):
        if percent is not None:
            self.percents.append(percent)
        if message is not None:
            self.texts.append(message)

# ---------------------------------------------------------------------------


class TestTrash(unittest.TestCase):
    """The trash is a temporary folder: the one of SPPAS is never touched."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="test_trash_")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        self.trash_dir = os.path.join(self.root, "trash")
        patched = mock.patch("sppas.core.coreutils.trash.paths", mock.Mock(trash=self.trash_dir))
        patched.start()
        self.addCleanup(patched.stop)
        self.trash = sppasTrash()

    # -----------------------------------------------------------------------

    def write(self, *names, content=b"content"):
        """Write a file under the temporary folder, and return its full name."""
        filename = os.path.join(self.root, *names)
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, "wb") as fd:
            fd.write(content)
        return filename

    # -----------------------------------------------------------------------
    # Put into the trash
    # -----------------------------------------------------------------------

    def test_init(self):
        """The folder of the trash is created, and it is empty."""
        self.assertTrue(os.path.isdir(self.trash_dir))
        self.assertTrue(self.trash.is_empty())

    # -----------------------------------------------------------------------

    def test_put_file(self):
        """The name, then the moment and the number, then the extension."""
        filename = self.write("a.b.wav")
        trash_name = self.trash.put_file_into(filename)
        self.assertFalse(os.path.exists(filename))
        self.assertTrue(os.path.isfile(trash_name))
        self.assertIsNotNone(re.match(r"^a\.b-.+-\d{2}-.+-\d{4}_\d{6}_0000\.wav$", os.path.basename(trash_name)))
        self.assertFalse(self.trash.is_empty())

    # -----------------------------------------------------------------------

    def test_put_folder(self):
        """The name of the folder is kept, even if it contains a dot, then the moment and the number."""
        self.write("corpus.v1", "a.wav")
        folder = os.path.join(self.root, "corpus.v1")
        trash_name = self.trash.put_folder_into(folder + os.sep)
        self.assertFalse(os.path.exists(folder))
        self.assertIsNotNone(re.match(r"^corpus\.v1-.+-\d{2}-.+-\d{4}_\d{6}_0000$", os.path.basename(trash_name)))
        self.assertEqual(["a.wav"], os.listdir(trash_name))

    # -----------------------------------------------------------------------

    def test_put_missing(self):
        """Nothing is put into the trash."""
        self.assertEqual("", self.trash.put_file_into(os.path.join(self.root, "missing.wav")))
        self.assertEqual("", self.trash.put_folder_into(os.path.join(self.root, "missing")))
        self.assertTrue(self.trash.is_empty())

    # -----------------------------------------------------------------------

    def test_put_denied(self):
        """The error is raised, for a file and for a folder."""
        filename = self.write("corpus", "a.wav")
        with mock.patch("sppas.core.coreutils.trash.shutil.move", side_effect=PermissionError("denied")):
            with self.assertRaises(PermissionError):
                self.trash.put_file_into(filename)
            with self.assertRaises(PermissionError):
                self.trash.put_folder_into(os.path.dirname(filename))

    # -----------------------------------------------------------------------

    def test_same_name_at_the_same_second(self):
        """No file replaces another one, and no folder is put into another one."""
        with mock.patch("sppas.core.coreutils.trash.time.strftime", return_value="-Wed-23-Dec-2026_143012"):
            for i in range(3):
                self.trash.put_file_into(self.write(str(i), "a.wav", content=str(i).encode()))
                self.write(str(i), "corpus", "b.wav")
                self.trash.put_folder_into(os.path.join(self.root, str(i), "corpus"))

        expected = ["a-Wed-23-Dec-2026_143012_000{:d}.wav".format(i) for i in range(3)]
        expected += ["corpus-Wed-23-Dec-2026_143012_000{:d}".format(i) for i in range(3)]
        self.assertEqual(expected, sorted(os.listdir(self.trash_dir)))
        for i in range(3):
            with open(os.path.join(self.trash_dir, expected[i]), "rb") as fd:
                self.assertEqual(str(i).encode(), fd.read())

    # -----------------------------------------------------------------------
    # Content
    # -----------------------------------------------------------------------

    def test_content_of_what_was_put(self):
        """The original names, the moment, the sizes, and what is a folder."""
        before = datetime.datetime.now().replace(microsecond=0)
        self.trash.put_file_into(self.write("a.wav", content=b"12345"))
        self.write("corpus", "b.wav", content=b"123")
        self.write("corpus", "sub", "c.wav", content=b"1234")
        self.trash.put_folder_into(os.path.join(self.root, "corpus"))
        after = datetime.datetime.now()

        content = dict()
        for item in self.trash.get_content():
            self.assertTrue(before <= item["date"] <= after)
            content[item["name"]] = (item["size"], item["folder"])
        self.assertEqual({"a.wav": (5, False), "corpus": (7, True)}, content)

    # -----------------------------------------------------------------------

    def test_content_is_sorted(self):
        """The oldest is the first one, after the ones without a date."""
        self.write("trash", "a-Wed-23-Dec-2026_143012_0000.wav")
        self.write("trash", "b-Tue-03-Nov-2026_080000_0012")
        self.write("trash", "unknown.txt")
        content = [(item["name"], item["date"]) for item in self.trash.get_content()]
        self.assertEqual([("unknown.txt", None),
                          ("b", datetime.datetime(2026, 11, 3, 8, 0, 0)),
                          ("a.wav", datetime.datetime(2026, 12, 23, 14, 30, 12))], content)

    # -----------------------------------------------------------------------

    def test_content_without_original_name(self):
        """A folder whose name was not kept has the one in the trash, and its date."""
        os.mkdir(os.path.join(self.trash_dir, "-Wed-23-Dec-2026_143012_0000"))
        item = self.trash.get_content()[0]
        self.assertEqual("-Wed-23-Dec-2026_143012_0000", item["name"])
        self.assertEqual(datetime.datetime(2026, 12, 23, 14, 30, 12), item["date"])
        self.assertEqual(0, item["size"])
        self.assertTrue(item["folder"])

    # -----------------------------------------------------------------------
    # Empty the trash
    # -----------------------------------------------------------------------

    def test_empty(self):
        """The files and the folders are deleted, without or with a progress."""
        self.assertEqual(list(), self.trash.do_empty())

        self.trash.put_file_into(self.write("a.wav"))
        self.write("corpus", "sub", "c.wav")
        self.trash.put_folder_into(os.path.join(self.root, "corpus"))
        self.assertEqual(list(), self.trash.do_empty())
        self.assertTrue(self.trash.is_empty())

        for i in range(4):
            self.trash.put_file_into(self.write("{:d}.wav".format(i)))
        progress = ProgressForTests()
        self.assertEqual(list(), self.trash.do_empty(progress))
        self.assertTrue(self.trash.is_empty())
        self.assertEqual([0, 25, 50, 75], progress.percents)
        self.assertEqual(["0.wav", "1.wav", "2.wav", "3.wav"], sorted(progress.texts))

    # -----------------------------------------------------------------------

    def test_empty_when_a_file_is_denied(self):
        """The file stays, it is returned, and all the others are deleted."""
        for name in ("a.wav", "denied.wav", "z.wav"):
            self.trash.put_file_into(self.write(name))
        remove = os.remove

        def denied(filename):
            if os.path.basename(filename).startswith("denied") is True:
                raise PermissionError("denied")
            remove(filename)

        with mock.patch("sppas.core.coreutils.trash.os.remove", side_effect=denied):
            remaining = self.trash.do_empty()
        self.assertEqual(1, len(remaining))
        self.assertEqual(remaining, os.listdir(self.trash_dir))
        self.assertTrue(remaining[0].startswith("denied"))

    # -----------------------------------------------------------------------

    @unittest.skipIf(os.name == "nt" or (hasattr(os, "geteuid") is True and os.geteuid() == 0),
                     "The access rights are not the ones of a folder which denies.")
    def test_empty_when_a_folder_is_denied(self):
        """The folder stays with what can't be deleted, and the others are deleted."""
        self.write("corpus", "closed", "a.wav")
        self.write("corpus", "open", "b.wav")
        trash_name = self.trash.put_folder_into(os.path.join(self.root, "corpus"))
        self.trash.put_file_into(self.write("z.wav"))
        closed = os.path.join(trash_name, "closed")
        os.chmod(closed, 0o500)
        self.addCleanup(os.chmod, closed, 0o700)

        self.assertEqual([os.path.basename(trash_name)], self.trash.do_empty())
        self.assertEqual([os.path.basename(trash_name)], os.listdir(self.trash_dir))
        self.assertEqual(["closed"], os.listdir(trash_name))

    # -----------------------------------------------------------------------

    @unittest.skipIf(os.name == "nt", "A link requires a specific right.")
    def test_empty_with_links(self):
        """The links are deleted, a broken one too, and not what they lead to."""
        kept = self.write("kept", "a.wav")
        os.symlink(os.path.dirname(kept), os.path.join(self.trash_dir, "link"))
        os.symlink(os.path.join(self.root, "missing"), os.path.join(self.trash_dir, "broken"))
        self.assertEqual(list(), self.trash.do_empty())
        self.assertTrue(self.trash.is_empty())
        self.assertTrue(os.path.exists(kept))

    # -----------------------------------------------------------------------

    def test_empty_when_it_was_already_deleted(self):
        """What another one deleted meanwhile does not remain."""
        self.trash.put_file_into(self.write("a.wav"))
        with mock.patch("sppas.core.coreutils.trash.os.remove", side_effect=FileNotFoundError()):
            self.assertEqual(list(), self.trash.do_empty())


if __name__ == "__main__":
    unittest.main()
