# -*- coding: UTF-8 -*-
"""
:filename: tests.wkps.test_filestructures.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the names of files, the roots and the paths.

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

from datetime import datetime
import unittest
from unittest import mock
import os
import sppas

from sppas.core.config import paths
from sppas.core.coreutils import sppasTypeError, sppasValueError
from sppas.src.wkps.filebase import FileBase, States
from sppas.src.wkps.filestructure import FileName
from sppas.src.wkps.filestructure import FileRoot
from sppas.src.wkps.filestructure import FilePath
from sppas.src.wkps.workspace import sppasWorkspace
from sppas.src.wkps.fileref import sppasCatReference
from sppas.src.wkps.wkpexc import FileIdValueError, FileOSError, PathTypeError
from sppas.src.wkps.wkpexc import FileRootValueError, FilesMatchingValueError

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ---------------------------------------------------------------------------


class TestFileBase(unittest.TestCase):

    def test_init(self):
        f = FileBase(__file__)
        self.assertEqual(__file__, f.get_id())
        self.assertEqual(__file__, f.id)
        self.assertEqual(States().UNUSED, f.get_state())

    # ----------------------------------------------------------------------------

    def test_overloads(self):
        f = FileBase(__file__)
        self.assertEqual(__file__, str(f))
        self.assertEqual(__file__, "{!s:s}".format(f))
        # TODO: Add real tests of FileBase

# ---------------------------------------------------------------------------


class TestFileName(unittest.TestCase):

    def test_init(self):
        # Attempt to instantiate with an unexisting file. Since SPPAS 2.9 it
        # was raising an exception. From SPPAS 3.0 its state is missing.
        fn = FileName("toto")
        self.assertEqual(fn.get_state(), States().MISSING)

        # Normal situation
        fn = FileName(os.path.join(DATA, "toto.txt"))
        self.assertEqual(os.path.join(DATA, "toto.txt"), fn.get_id())
        self.assertFalse(fn.state == States().CHECKED)

        # Normal situation
        fn = FileName(os.path.join(DATA, "toto - Copie.txt"))
        self.assertEqual(os.path.join(DATA, "toto - Copie.txt"), fn.get_id())
        self.assertFalse(fn.state == States().CHECKED)

    # ----------------------------------------------------------------------------

    def test_extension(self):
        fn = FileName(__file__)
        self.assertEqual(".PY", fn.get_extension())

    # ----------------------------------------------------------------------------

    def test_mime(self):
        fn = FileName(__file__)
        self.assertIn(fn.get_mime(), ["text/x-python", "text/plain"])

    # ----------------------------------------------------------------------------

    def test_update_properties(self):
        # Properties were not changed
        fn = FileName(os.path.join(DATA, "0001.txt"))
        self.assertFalse(fn.update_properties())
        fn = FileName("toto")
        self.assertFalse(fn.update_properties())

        # Create a filename of a missing file, then create the file
        test_file = os.path.join(DATA, "testfile.txt")
        if os.path.exists(test_file):
            os.remove(test_file)
        fn = FileName(test_file)
        self.assertEqual(fn.state, States().MISSING)
        with open(test_file, "w") as f:
            f.write("this is a file to test filename update properties.")

        # File is not missing anymore: it exists
        self.assertTrue(fn.update_properties())
        self.assertEqual(fn.state, States().UNUSED)
        os.remove(test_file)

        # File is now missing (again)
        self.assertTrue(fn.update_properties())
        self.assertEqual(fn.state, States().MISSING)

# --------------------------------------------------------------------------------


class TestFileRoot(unittest.TestCase):

    def test_init(self):
        fr = FileRoot(__file__)
        root = __file__.replace('.py', '')
        self.assertEqual(root, fr.id)

        fr = FileRoot("toto")
        self.assertEqual("toto", fr.id)

    # ----------------------------------------------------------------------------

    def test_pattern(self):
        # Primary file
        self.assertEqual('', FileRoot.pattern('filename.wav'))

        # Annotated file (sppas or other...)
        self.assertEqual('-phon', FileRoot.pattern('filename-phon.xra'))
        self.assertEqual('-unk', FileRoot.pattern('filename-unk.xra'))
        self.assertEqual('-av', FileRoot.pattern('path/filename-av.xra'))
        self.assertEqual('-av', FileRoot.pattern('path/fn-av.xra'))

        # Windows copied file
        self.assertEqual('- Copie', FileRoot.pattern(os.path.join(DATA, "toto - Copie.txt")))

        # No pattern in file but '-' in the path
        self.assertEqual('', FileRoot.pattern('path-path/fn.xra'))

        # pattern is empty
        self.assertEqual("", FileRoot.pattern('F_F_B003_P8-.xra'))

        # pattern is too long
        self.assertEqual("", FileRoot.pattern('F_F_B003-P1234567890123.xra'))

    # ----------------------------------------------------------------------------

    def test_root(self):
        self.assertEqual('filename', FileRoot.root('filename.wav'))
        self.assertEqual('filename', FileRoot.root('filename-av.mp4'))
        self.assertEqual('filename', FileRoot.root('filename-phon.xra'))
        self.assertEqual('filename', FileRoot.root('filename-unk.xra'))
        self.assertEqual('filename_unk', FileRoot.root('filename_unk.xra'))
        self.assertEqual('filename-unk', FileRoot.root('filename-unk-unk.xra'))
        self.assertEqual('filename-unk_unk', FileRoot.root('filename-unk_unk.xra'))
        self.assertEqual('filename.unk', FileRoot.root('filename.unk-unk.xra'))
        self.assertEqual(
            'e:\\bigi\\__pycache__\\filedata.cpython',
            FileRoot.root('e:\\bigi\\__pycache__\\filedata.cpython-37.pyc'))

        self.assertEqual('filename ', FileRoot.root('filename - Copie.wav'))
        fn = FileName(os.path.join(DATA, "toto - Copie.txt"))
        self.assertEqual(os.path.join(DATA, "toto "), FileRoot.root(fn.get_id()))

    # ----------------------------------------------------------------------------

    def test_set_state(self):
        root = __file__.replace('.py', '')
        fr = FileRoot(root)
        modified = fr.set_state(States().CHECKED)
        self.assertEqual(len(modified), 0)

        # testing with a FileRoot with files
        wkp = sppasWorkspace()
        wkp.add_file(__file__)

        for fp in wkp.get_paths():
            for fr in fp:
                modified = fr.set_state(States().CHECKED)
                for fn in fp:
                    self.assertEqual(fn.state, States().CHECKED)
        self.assertGreater(len(modified), 0)

        for fp in wkp.get_paths():
            for fr in fp:
                modified = fr.set_state(States().UNUSED)
                for fn in fp:
                    self.assertEqual(fn.state, States().UNUSED)
        self.assertGreater(len(modified), 0)

        for fp in wkp.get_paths():
            for fr in fp:
                modified = fr.set_state(States().MISSING)
                for fn in fr:
                    self.assertNotEqual(fn.state, States().MISSING)
        self.assertEqual(len(modified), 0)

    # ----------------------------------------------------------------------------

    def test_update_state_with_missing(self):
        fr = FileRoot(os.path.join(DATA, "0001"))
        fr.append(os.path.join(DATA, "0001.txt"))
        self.assertEqual(fr.state, States().UNUSED)
        self.assertFalse(fr.update_state())

        fr.append(os.path.join(DATA, "0001missing.txt"))
        self.assertEqual(fr.state, States().UNUSED)

        fr.set_state(States().CHECKED)
        self.assertEqual(fr.state, States().AT_LEAST_ONE_CHECKED)

    # ----------------------------------------------------------------------------

    def test_update_state(self):
        fr = FileRoot(os.path.join(DATA, "0001"))
        fr.append(os.path.join(DATA, "0001.txt"))
        self.assertEqual(fr.state, States().UNUSED)
        self.assertFalse(fr.update_state())

        fr.set_state(States().CHECKED)
        self.assertEqual(fr.get_state(), States().CHECKED)
        self.assertFalse(fr.update_state())
        self.assertEqual(fr.get_state(), States().CHECKED)

        for fn in fr:
            fn.set_state(States().UNUSED)
            self.assertTrue(fr.update_state())
            self.assertEqual(fr.get_state(), States().UNUSED)

            fn.set_state(States().MISSING)
            self.assertFalse(fr.update_state())
            self.assertEqual(fr.state, States().UNUSED)

    # -----------------------------------------------------------------------

    def test_append(self):
        fr = FileRoot(os.path.join(DATA, "0001"))
        fn = FileName(os.path.join(DATA, "0001.txt"))

        # adding existing file
        fns = fr.append(fn)
        self.assertEqual(len(fns), 1)
        for f in fr:
            self.assertEqual(f, fn)

        # if file already in the list
        fns = fr.append(fn)
        self.assertEqual(len(fns), 0)

        fr.remove(fn)

        # unexisting file
        fn = FileName("toto")
        fns = fr.append(fn)
        self.assertEqual(len(fns), 1)
        for f in fr:
            self.assertEqual(f, fn)

    # -----------------------------------------------------------------------

    def test_append_copie(self):
        fr = FileRoot(os.path.join(DATA, "toto "))
        fn = FileName(os.path.join(DATA, "toto - Copie.txt"))

        # adding existing file
        fns = fr.append(fn)
        self.assertEqual(len(fns), 1)
        for f in fr:
            self.assertEqual(f, fn)

    # -----------------------------------------------------------------------

    def test_get_object(self):
        # create our data structure to prepare our tests
        s = States()
        fr = FileRoot(os.path.join(DATA, "0001"))
        fn1 = FileName(os.path.join(DATA, "0001.txt"))
        self.assertEqual(fn1.state, s.UNUSED)
        fn2 = FileName(os.path.join(DATA, "0001.wav"))
        self.assertEqual(fn2.state, s.UNUSED)
        fn3 = FileName(os.path.join(DATA, "0001.missing"))
        self.assertEqual(fn3.state, s.MISSING)
        fns = fr.append(fn1)
        self.assertEqual(len(fns), 1)
        fns = fr.append(fn2)
        self.assertEqual(len(fns), 1)
        fns = fr.append(fn3)
        self.assertEqual(len(fns), 1)
        self.assertEqual(len(fr), 3)

        # get object
        self.assertEqual(fr.get_object(os.path.join(DATA, "0001.txt")), fn1)
        self.assertEqual(fr.get_object(os.path.join(DATA, "0001.wav")), fn2)
        self.assertEqual(fr.get_object(os.path.join(DATA, "0001.missing")), fn3)

# ---------------------------------------------------------------------------


class TestFilePath(unittest.TestCase):

    def test_init(self):
        # Attempt to instantiate with an unexisting file. Since SPPAS 2.9
        # it was raising FileOSError. Since SPPAS 3.0 its state is Missing.
        fp = FilePath("toto")
        self.assertEqual(fp.get_state(), States().MISSING)

        fp = FilePath("/toto")
        self.assertEqual(fp.state, States().MISSING)

        # Attempt to instantiate with a file.
        with self.assertRaises(PathTypeError):
            FilePath(__file__)

        # Normal situation
        d = os.path.dirname(__file__)
        fp = FilePath(d)
        self.assertEqual(d, fp.id)
        self.assertEqual(fp.state, States().UNUSED)
        self.assertEqual(fp.id, fp.get_id())

    # ----------------------------------------------------------------------------

    def test_append_remove(self):
        d = os.path.dirname(__file__)
        fp = FilePath(d)

        # Attempt to append an unexisting file
        with self.assertRaises(FileOSError):
            fp.append("toto")

        # Normal situation
        fns = fp.append(__file__)
        self.assertIsNotNone(fns)
        self.assertEqual(len(fns), 2)
        fr = fns[0]
        fn = fns[1]
        self.assertIsInstance(fr, FileRoot)
        self.assertIsInstance(fn, FileName)
        self.assertEqual(__file__, fn.id)

        fr = fp.get_root(FileRoot.root(fn.id))
        self.assertIsNotNone(fr)
        self.assertIsInstance(fr, FileRoot)
        self.assertEqual(FileRoot.root(__file__), fr.id)

        self.assertEqual(1, len(fp))
        self.assertEqual(1, len(fr))

        # Attempt to add again the same file
        fns2 = fp.append(__file__)
        self.assertIsNone(fns2)
        self.assertEqual(1, len(fp))

        fns3 = fp.append(FileName(__file__))
        self.assertIsNone(fns3)
        self.assertEqual(1, len(fp))

        # Remove the file from its name
        fp.remove(fp.get_root(FileRoot.root(__file__)))
        self.assertEqual(0, len(fp))

        # Append an instance of FileName
        fp = FilePath(d)

        fn = FileName(__file__)
        rfns = fp.append(fn)
        self.assertIsNotNone(rfns)
        self.assertEqual(fn, rfns[1])
        self.assertEqual(1, len(fp))

        # Attempt to add again the same file
        fp.append(FileName(__file__))
        self.assertEqual(1, len(fp))

        # Tests of remove (return an id or None)

        # Remove the whole root from a file
        root_to_remove = fp.get_root(fn.id).get_id()
        idr = fp.remove(fp.get_root(fn.id))
        self.assertEqual(0, len(fp))
        self.assertEqual(idr, root_to_remove)

        # Remove an un-existing file
        self.assertEqual(None, fp.remove("toto"))

        # Remove a file not in the list!
        i = fp.remove(FileName(__file__))
        self.assertEqual(None, i)

    # ----------------------------------------------------------------------------

    def test_append_with_brothers(self):
        d = os.path.dirname(__file__)

        # Normal situation (1)
        fp = FilePath(d)
        fns = fp.append(__file__, all_root=False)
        self.assertIsNotNone(fns)
        self.assertEqual(2, len(fns))
        self.assertEqual(FileRoot.root(__file__), fns[0].id)
        self.assertIsInstance(fns[0], FileRoot)
        self.assertIsInstance(fns[1], FileName)

        # Normal situation (2)
        fp = FilePath(d)
        fns = fp.append(__file__, all_root=True)
        self.assertIsNotNone(fns)
        self.assertEqual(2, len(fns))
        self.assertEqual(FileRoot.root(__file__), fns[0].id)
        self.assertIsInstance(fns[0], FileRoot)
        self.assertIsInstance(fns[1], FileName)

        # with brothers
        d = os.path.join(paths.samples, "samples-eng")
        fp = FilePath(d)
        fns = fp.append(os.path.join(d, "ENG_M15_ENG_T02.PitchTier"), all_root=True)
        self.assertIsNotNone(fns)
        self.assertEqual(1, len(fp))   # 1 root
        self.assertEqual(4, len(fns))   # root + .wav + .pitchtier + textgrid
        self.assertIsInstance(fns[0], FileRoot)
        self.assertIsInstance(fns[1], FileName)
        self.assertIsInstance(fns[2], FileName)

    # ----------------------------------------------------------------------------

    def test_set_state(self):
        d = DATA
        fp = FilePath(d)
        fp.append(os.path.join(d, '0001.txt'))
        s = States()

        modified = fp.set_state(States().CHECKED)
        self.assertGreater(len(modified), 0)
        self.assertEqual(fp.get_state(), s.CHECKED)
        for fr in fp:
            self.assertEqual(fr.state, s.CHECKED)
            for fn in fr:
                self.assertEqual(fn.get_state(), s.CHECKED)

        fp.set_state(States().UNUSED)
        self.assertEqual(s.UNUSED, fp.get_state())
        for fr in fp:
            self.assertEqual(s.UNUSED, fr.get_state())
            for fn in fr:
                self.assertEqual(s.UNUSED, fn.get_state())

        # Test of LOCKED state
        fp.set_state(States().LOCKED)
        self.assertEqual(s.LOCKED, fp.state)
        for fr in fp:
            self.assertEqual(fr.state, s.LOCKED)
            for fn in fr:
                self.assertEqual(fn.get_state(), s.LOCKED)

        fp.set_state(States().UNUSED)
        self.assertEqual(s.LOCKED, fp.state)
        # All unlocked files are checked
        fp.unlock()

        # Attempt to set to MISSING state but path is existing
        fp.set_state(States().MISSING)
        self.assertEqual(s.CHECKED, fp.state)

        f = FileName(os.path.join(d, 'missing.txt'))
        fp.append(f)
        self.assertEqual(s.MISSING, f.state)

    # ----------------------------------------------------------------------------

    def test_missing(self):
        missing_directory = os.path.join(os.path.dirname(os.path.abspath(__file__)), "missing_dir")
        os.mkdir(missing_directory)
        fp = FilePath(missing_directory)
        self.assertEqual(States().UNUSED, fp.state)
        os.rmdir(missing_directory)
        fp.update_state()
        self.assertEqual(States().MISSING, fp.state)

        # Add files in the missing_dir...

        # Can't add an un-existing file name
        with self.assertRaises(FileOSError):
            fp.append("toto.wav")

        # Can add any FileName instance. It's state is MISSING.
        fn = FileName(os.path.join(missing_directory, "toto.wav"))
        fp.append(fn)
        for fr in fp:
            self.assertEqual(States().MISSING, fr.get_state())
            for fn in fr:
                self.assertEqual(States().MISSING, fn.get_state())

    # ----------------------------------------------------------------------------

    def test_update_state(self):
        fp = FilePath(DATA)
        fn = FileName(os.path.join(DATA, "0001.txt"))
        self.assertEqual(fp.get_state(), States().UNUSED)
        self.assertEqual(fn.get_state(), States().UNUSED)

        # append calls update_state()
        fp.append(fn)
        self.assertEqual(fp.get_state(), States().UNUSED)

        # if the state of its roots is  changed
        for fr in fp:
            fr.set_state(States().CHECKED)

        self.assertTrue(fp.update_state())
        self.assertEqual(fp.get_state(), States().CHECKED)

        fp.set_state(States().UNUSED)
        self.assertEqual(fp.get_state(), States().UNUSED)

        # nothing has changed
        self.assertFalse(fp.update_state())

        fp.set_state(States().CHECKED)
        self.assertEqual(fp.get_state(), States().CHECKED)

        for fr in fp:
            fr.set_state(States().UNUSED)
            self.assertTrue(fp.update_state())
            self.assertEqual(fr.get_state(), States().UNUSED)

        # if the filepath is missing updating has no effect
        fp.set_state(States().MISSING)
        self.assertFalse(fp.update_state())
        for fr in fp:
            fr.set_state(States().UNUSED)
        self.assertFalse(fp.update_state())

    # -----------------------------------------------------------------------

    def test_get_object(self):
        # create our data structure to prepare our tests
        fp = FilePath(DATA)
        fp.append(os.path.join(DATA, "0001.txt"))
        fp.append(os.path.join(DATA, "0001.wav"))
        fn = FileName(os.path.join(DATA, "0001.missing"))
        fp.append(fn)
        self.assertEqual(len(fp), 1)

        fr = fp[0]

        # get object
        self.assertEqual(fp.get_object(os.path.join(DATA, "0001.txt")), fr[0])
        self.assertEqual(fp.get_object(os.path.join(DATA, "0001.wav")), fr[1])
        self.assertEqual(fp.get_object(os.path.join(DATA, "0001.missing")), fn)

        # create the file that was missing
        with open(os.path.join(DATA, "0001.missing"), "w") as f:
            f.write('this file is used to test SPPAS workspaces.')

        fp.set_object_state(States().CHECKED, fn)
        self.assertEqual(fn.state, States().CHECKED)
        self.assertEqual(fp.get_object(os.path.join(DATA, "0001.missing")), fn)

        # delete the file of the disk
        os.remove(os.path.join(DATA, "0001.missing"))
        self.assertEqual(fp.get_object(os.path.join(DATA, "0001.missing")), fn)

        fp.set_object_state(States().CHECKED, fn)
        self.assertEqual(fn.state, States().MISSING)
        self.assertEqual(fp.get_object(os.path.join(DATA, "0001.missing")), fn)

# ---------------------------------------------------------------------------


class TestFileBaseOverloads(unittest.TestCase):
    """The comparisons, the hash and the match of any data with an identifier."""

    def test_identifier(self):
        for wrong in ("", "  "):
            with self.assertRaises(FileIdValueError):
                FileBase(wrong)
        self.assertEqual("/", FileBase("/").id)
        self.assertEqual("File: ab", repr(FileBase("ab")))

    # -----------------------------------------------------------------------

    def test_set_state_is_to_be_overridden(self):
        with self.assertRaises(NotImplementedError):
            FileBase("ab").set_state(States().CHECKED)

    # -----------------------------------------------------------------------

    def test_equal(self):
        self.assertTrue(FileBase("ab") == FileBase("ab"))
        self.assertTrue(FileBase("ab") == "ab")
        self.assertFalse(FileBase("ab") == FileBase("AB"))
        self.assertFalse(FileBase("ab") == None)

    # -----------------------------------------------------------------------

    def test_not_equal(self):
        self.assertFalse(FileBase("ab") != FileBase("ab"))
        self.assertTrue(FileBase("ab") != "ac")
        self.assertTrue(FileBase("ab") != None)

    # -----------------------------------------------------------------------

    def test_order(self):
        data = [FileBase("c"), FileBase("a"), FileBase("b")]
        self.assertEqual(["a", "b", "c"], [d.id for d in sorted(data)])
        self.assertTrue(FileBase("b") > FileBase("a"))
        self.assertFalse(FileBase("a") > FileBase("a"))
        self.assertFalse(FileBase("a") < FileBase("a"))
        self.assertFalse(FileBase("a") > None)
        self.assertFalse(FileBase("a") < None)

    # -----------------------------------------------------------------------

    def test_order_with_a_name(self):
        self.assertTrue(FileBase("b") > "a")
        self.assertFalse(FileBase("b") < "a")
        self.assertTrue(FileBase("a") < "b")

    # -----------------------------------------------------------------------

    def test_match(self):
        data = FileBase("abc")

        def starts(fb, value):
            return fb.id.startswith(value)

        self.assertTrue(data.match([(starts, "a", False)]))
        self.assertFalse(data.match([(starts, "a", True)]))
        self.assertFalse(data.match([(starts, "a", False), (starts, "b", False)]))
        self.assertTrue(data.match([(starts, "a", False), (starts, "b", False)], logic_bool="or"))

    # -----------------------------------------------------------------------

    def test_states(self):
        with States() as s:
            values = [s.MISSING, s.UNUSED, s.CHECKED, s.LOCKED, s.AT_LEAST_ONE_CHECKED, s.AT_LEAST_ONE_LOCKED]
        self.assertEqual([-1, 0, 1, 2, 3, 4], values)

# ---------------------------------------------------------------------------


class TestFileNameProperties(FolderTestCase):
    """The state and the properties of a file, when the file is changing."""

    def test_names(self):
        fn = FileName(self.write("content", "a-phon.xra"))
        self.assertEqual("a-phon", fn.name)
        self.assertEqual(".XRA", fn.extension)
        self.assertEqual(self.folder, fn.folder())
        self.assertEqual("unknown", FileName(self.path_of("a.unknownext")).get_mime())

    # -----------------------------------------------------------------------

    def test_size_and_date(self):
        name = self.write("a" * 2100)
        os.utime(name, (0, datetime(2026, 2, 3, 4, 5, 6).timestamp()))
        fn = FileName(name)
        self.assertEqual("2 Ko", fn.size)
        self.assertEqual("2026-2-3 04:05:06", fn.date)

        missing = FileName(self.path_of("missing.txt"))
        self.assertEqual("0 Ko", missing.size)
        self.assertEqual(" -- ", missing.date)

    # -----------------------------------------------------------------------

    def test_set_state(self):
        fn = FileName(self.write("content"))
        self.assertTrue(fn.set_state(States().CHECKED))
        self.assertFalse(fn.set_state(States().CHECKED))
        self.assertTrue(fn.set_state(States().LOCKED))
        # only the state CHECKED can be assigned to a locked file
        self.assertFalse(fn.set_state(States().UNUSED))
        self.assertEqual(States().LOCKED, fn.state)
        self.assertTrue(fn.set_state(States().CHECKED))
        for wrong in (States().AT_LEAST_ONE_CHECKED, States().AT_LEAST_ONE_LOCKED, "CHECKED", None):
            with self.assertRaises(sppasTypeError):
                fn.set_state(wrong)

    # -----------------------------------------------------------------------

    def test_set_state_of_a_file_which_appears(self):
        fn = FileName(self.path_of("later.txt"))
        self.assertFalse(fn.set_state(States().CHECKED))
        self.assertEqual(States().MISSING, fn.state)

        self.write("a" * 1024, "later.txt")
        self.assertTrue(fn.set_state(States().CHECKED))
        self.assertEqual(States().CHECKED, fn.state)
        self.assertEqual("1 Ko", fn.size)

    # -----------------------------------------------------------------------

    def test_hash_does_not_depend_on_the_state(self):
        name = self.write("content")
        fn = FileName(name)
        known = {fn}
        fn.set_state(States().CHECKED)
        self.assertIn(fn, known)
        self.assertIn(FileName(name), known)
        self.assertEqual(1, len({fn, FileName(name)}))

    # -----------------------------------------------------------------------

    def test_size_of_a_huge_file(self):
        name = self.write("content")
        for ko, expected in ((1024 * 1024, "1048576 Ko"), (1024 * 1025, "1025 Mo")):
            with mock.patch("os.path.getsize", return_value=ko * 1024):
                self.assertEqual(expected, FileName(name).size)

    # -----------------------------------------------------------------------

    def test_update_properties_of_a_modified_file(self):
        name = self.write("content")
        os.utime(name, (100, 100))
        fn = FileName(name)
        # the size is changed, but not the date
        self.write("another content")
        os.utime(name, (100, 100))
        self.assertTrue(fn.update_properties())
        self.assertFalse(fn.update_properties())

    # -----------------------------------------------------------------------

    def test_hash_depends_on_the_name(self):
        self.assertNotEqual(hash(FileName("a.wav")), hash(FileName("b.wav")))
        self.assertNotEqual(hash(FileRoot("a")), hash(FileRoot("b")))

    # -----------------------------------------------------------------------

    def test_hash_does_not_depend_on_the_content(self):
        name = self.write("content")
        fn = FileName(name)
        known = {fn: "value"}
        self.write("another content")
        self.assertTrue(fn.update_properties())
        self.assertEqual("value", known[fn])

# ---------------------------------------------------------------------------


class TestFileRootFiles(FolderTestCase):
    """The files of a root, in a temporary folder."""

    def test_root_with_the_name_of_a_folder(self):
        os.mkdir(self.path_of("a-b"))
        self.assertEqual(self.path_of("a-b"), FileRoot(self.path_of("a-b")).id)

    # -----------------------------------------------------------------------

    def test_append_brothers(self):
        for name in ("a.wav", "a-phon.xra", "a-b-phon.xra", "ab.wav"):
            self.write("content", name)
        os.mkdir(self.path_of("a.dir"))
        fr = FileRoot(self.path_of("a"))
        added = fr.append(self.path_of("a.wav"), all_root=True)
        self.assertEqual([self.path_of("a-phon.xra"), self.path_of("a.wav")], [fn.id for fn in added])
        self.assertEqual(list(), fr.append(self.path_of("a.wav"), all_root=True))
        self.assertEqual(2, len(fr))

    # -----------------------------------------------------------------------

    def test_append_brothers_without_a_file(self):
        self.write("content", "a.wav")
        self.write("content", "a.txt")
        fr = FileRoot(self.path_of("a"))
        self.assertEqual(list(), fr.append(None))
        self.assertEqual(2, len(fr.append(None, all_root=True)))

    # -----------------------------------------------------------------------

    def test_append_brothers_with_brackets(self):
        self.write("content", "a[1].wav")
        self.write("content", "a[1].txt")
        self.write("content", "a1.txt")
        fr = FileRoot(self.path_of("a[1]"))
        fr.append(self.path_of("a[1].wav"), all_root=True)
        self.assertEqual([self.path_of("a[1].txt"), self.path_of("a[1].wav")], [fn.id for fn in fr])

    # -----------------------------------------------------------------------

    def test_append_recent_files_only(self):
        old = self.write("content", "a.wav")
        self.make_older(old)
        recent = self.write("content", "a.txt")
        fr = FileRoot(self.path_of("a"))
        self.assertEqual(list(), fr.append(old, ctime=10.))
        self.assertEqual([recent], [fn.id for fn in fr.append(old, all_root=True, ctime=10.)])

    # -----------------------------------------------------------------------

    def test_append_missing_twice(self):
        fr = FileRoot(self.path_of("a"))
        self.assertEqual(1, len(fr.append(FileName(self.path_of("a.wav")))))
        self.assertEqual(0, len(fr.append(FileName(self.path_of("a.wav")))))
        self.assertEqual(1, len(fr))
        self.assertEqual(States().MISSING, fr.state)

    # -----------------------------------------------------------------------

    def test_append_another_root(self):
        with self.assertRaises(FileRootValueError):
            FileRoot(self.path_of("a")).append(self.write("content", "b.wav"))

    # -----------------------------------------------------------------------

    def test_remove(self):
        name = self.write("content", "a.wav")
        fr = FileRoot(name)
        fr.append(name)
        fr.append(self.write("content", "a.txt"))
        fr.set_object_state(States().CHECKED, name)
        self.assertEqual(States().AT_LEAST_ONE_CHECKED, fr.state)
        self.assertIsNone(fr.remove("b.wav"))
        self.assertIsNone(fr.remove(FileName(self.path_of("b.wav"))))
        self.assertEqual(name, fr.remove(name))
        self.assertEqual(States().UNUSED, fr.state)
        self.assertEqual(self.path_of("a.txt"), fr.remove(FileName(self.path_of("a.txt"))))
        self.assertEqual(0, len(fr))

    # -----------------------------------------------------------------------

    def test_get_object(self):
        name = self.write("content", "a-b-phon.xra")
        fr = FileRoot(name)
        fr.append(name)
        self.assertEqual(self.path_of("a-b"), fr.id)
        self.assertIs(fr, fr.get_object(self.path_of("a-b")))
        self.assertIs(fr[0], fr.get_object(name))
        self.assertIsNone(fr.get_object(self.path_of("a-b.wav")))
        self.assertIsNone(fr.get_object(self.path_of("c.wav")))

    # -----------------------------------------------------------------------

    def test_states(self):
        fr = FileRoot(self.path_of("a"))
        for ext in ("wav", "txt"):
            fr.append(self.write("content", "a." + ext))
        s = States()
        self.assertEqual([fr[0], fr], fr.set_object_state(s.CHECKED, fr[0]))
        self.assertEqual(s.AT_LEAST_ONE_CHECKED, fr.state)
        self.assertEqual([fr[0]], fr.set_object_state(s.LOCKED, fr[0])[:1])
        self.assertEqual(s.AT_LEAST_ONE_LOCKED, fr.state)
        self.assertEqual([fr[1]], fr.set_state(s.CHECKED))
        self.assertEqual(s.AT_LEAST_ONE_LOCKED, fr.state)
        fr.set_state(s.LOCKED)
        self.assertEqual(s.LOCKED, fr.state)
        self.assertEqual(list(), fr.set_state(s.UNUSED))
        self.assertEqual(list(), fr.set_object_state(s.CHECKED, "unknown"))
        with self.assertRaises(sppasTypeError):
            fr.set_state(s.AT_LEAST_ONE_CHECKED)

    # -----------------------------------------------------------------------

    def test_references(self):
        fr = FileRoot(self.path_of("a"))
        r1 = sppasCatReference("spk1")
        r2 = sppasCatReference("spk2")
        self.assertEqual(list(), fr.references)
        self.assertFalse(fr.has_ref(r1))
        self.assertFalse(fr.remove_ref(r1))
        self.assertTrue(fr.add_ref(r1))
        self.assertFalse(fr.add_ref(sppasCatReference("spk1")))
        self.assertTrue(fr.has_ref(r1))
        self.assertFalse(fr.has_ref(r2))
        self.assertFalse(fr.remove_ref(r2))
        self.assertTrue(fr.remove_ref(sppasCatReference("spk1")))
        self.assertEqual(list(), fr.references)
        for wrong in ("spk1", None):
            with self.assertRaises(sppasTypeError):
                fr.add_ref(wrong)

    # -----------------------------------------------------------------------

    def test_set_references(self):
        fr = FileRoot(self.path_of("a"))
        given = [sppasCatReference("spk1")]
        fr.set_references(given)
        # the list which was given is not the one of the root
        fr.add_ref(sppasCatReference("spk2"))
        self.assertEqual(1, len(given))
        self.assertEqual(2, len(fr.references))
        # nothing is lost if the new list is refused
        for wrong in ("spk1", [sppasCatReference("spk3"), "spk1"]):
            with self.assertRaises(sppasTypeError):
                fr.set_references(wrong)
            self.assertEqual(["spk1", "spk2"], [r.id for r in fr.references])

    # -----------------------------------------------------------------------

    def test_overloads(self):
        fr = FileRoot(self.path_of("a"))
        name = self.write("content", "a.wav")
        fr.append(name)
        self.assertIn(name, fr)
        self.assertIn(FileName(name), fr)
        self.assertNotIn(self.path_of("a.txt"), fr)
        self.assertEqual("Root: " + fr.id + " contains 1 files\n", repr(fr))

# ---------------------------------------------------------------------------


class TestFilePathRoots(FolderTestCase):
    """The roots of a path, in a temporary folder."""

    def setUp(self):
        super().setUp()
        self.wav = self.write("content", "a.wav")
        self.txt = self.write("content", "a.txt")
        self.fp = FilePath(self.folder)

    # -----------------------------------------------------------------------

    def test_relative_folder(self):
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.folder)
        here = os.getcwd()
        os.mkdir("sub")
        self.write("content", os.path.join("sub", "b.wav"))
        fp = FilePath("sub")
        self.assertEqual(os.path.join(here, "sub"), fp.id)
        fr, fn = fp.append(os.path.join("sub", "b.wav"))
        self.assertEqual(os.path.join(here, "sub", "b.wav"), fn.id)
        self.assertIs(fn, fp.get_object(os.path.join("sub", "b.wav")))
        self.assertIs(fr, fp.get_object(os.path.join("sub", "b")))
        self.assertIs(fp, fp.get_object("sub"))
        self.assertIsNone(fp.get_object("other"))

    # -----------------------------------------------------------------------

    def test_final_separator(self):
        fp = FilePath(self.folder + os.sep)
        self.assertEqual(self.folder, fp.id)
        self.assertEqual(2, len(fp.append(self.wav)))

    # -----------------------------------------------------------------------

    def test_append_a_name_without_path(self):
        self.assertEqual(self.wav, self.fp.append("a.wav")[1].id)

    # -----------------------------------------------------------------------

    def test_append_another_folder(self):
        for wrong in (__file__, FileName(__file__), FileRoot(__file__)):
            with self.assertRaises(FilesMatchingValueError):
                self.fp.append(wrong)

    # -----------------------------------------------------------------------

    def test_append_root(self):
        fr = FileRoot(self.path_of("a"))
        self.assertEqual([fr], self.fp.append(fr))
        self.assertIsNone(self.fp.append(fr))
        added = self.fp.append(FileRoot(self.path_of("a")), all_root=True)
        self.assertEqual([self.txt, self.wav], [fn.id for fn in added])
        self.assertEqual(1, len(self.fp))
        self.assertEqual(2, len(fr))

    # -----------------------------------------------------------------------

    def test_append_nothing_recent(self):
        self.make_older(self.wav)
        self.assertIsNone(self.fp.append(self.wav, ctime=10.))
        self.assertEqual(0, len(self.fp))

    # -----------------------------------------------------------------------

    def test_append_when_a_folder_has_the_name_of_the_root(self):
        os.mkdir(self.path_of("a-b"))
        fr, fn = self.fp.append(self.write("content", "a-b-phon.xra"))
        self.assertEqual(self.path_of("a-b"), fr.id)
        self.assertEqual(1, len(fr))

    # -----------------------------------------------------------------------

    def test_get_root(self):
        self.fp.append(self.wav)
        self.assertIs(self.fp[0], self.fp.get_root(self.path_of("a")))
        self.assertIs(self.fp[0], self.fp.get_root(self.wav))
        self.assertIsNone(self.fp.get_root(self.txt))

    # -----------------------------------------------------------------------

    def test_set_object_state(self):
        self.fp.append(self.wav, all_root=True)
        self.fp.append(self.write("content", "b.wav"))
        s = States()
        fr = self.fp[0]
        fn = fr.get_object(self.wav)
        self.assertEqual([fn, fr, self.fp], self.fp.set_object_state(s.CHECKED, self.wav))
        self.assertEqual(s.AT_LEAST_ONE_CHECKED, self.fp.state)
        self.fp.set_object_state(s.LOCKED, fn)
        self.assertEqual(s.AT_LEAST_ONE_LOCKED, self.fp.state)
        self.assertEqual(1, self.fp.unlock())
        self.assertEqual(0, self.fp.unlock())
        self.assertEqual(s.CHECKED, fn.state)
        with self.assertRaises(sppasValueError):
            self.fp.set_object_state(s.CHECKED, self.path_of("c.wav"))
        with self.assertRaises(sppasTypeError):
            self.fp.set_state(s.AT_LEAST_ONE_LOCKED)

    # -----------------------------------------------------------------------

    def test_set_object_state_of_a_root(self):
        self.fp.append(self.wav)
        modified = self.fp.set_object_state(States().CHECKED, FileRoot(self.path_of("a")))
        self.assertEqual([self.fp[0][0], self.fp[0], self.fp], modified)
        self.assertEqual(States().CHECKED, self.fp[0].state)
        self.assertEqual(States().CHECKED, self.fp.state)
        with self.assertRaises(sppasValueError):
            self.fp.set_object_state(States().CHECKED, FileRoot(self.path_of("b")))

    # -----------------------------------------------------------------------

    def test_contains(self):
        fr, fn = self.fp.append(self.wav)
        for known in (fr, fn, FileName(self.wav), self.wav, self.path_of("a")):
            self.assertIn(known, self.fp)
        for unknown in (self.txt, FileName(self.txt), FileRoot(self.path_of("b")), self.path_of("b")):
            self.assertNotIn(unknown, self.fp)
        self.assertEqual("Path: " + self.fp.id + " contains 1 file roots\n", repr(self.fp))

    # -----------------------------------------------------------------------

    def test_append_with_ctime(self):
        os.utime(self.wav, (5, 5))
        fr = FileRoot(self.path_of("a"))
        self.assertEqual([fr, self.txt], self.fp.append(fr, all_root=True, ctime=10.))
        self.assertIsNone(self.fp.append(self.wav, ctime=10.))
        self.assertEqual([self.wav], self.fp.append(self.wav))

    # -----------------------------------------------------------------------

    def test_remove(self):
        self.fp.append(self.wav)
        self.fp.append(self.write("content", "b.wav"))
        self.fp.set_object_state(States().CHECKED, self.wav)
        self.assertEqual(self.path_of("a"), self.fp.remove(self.path_of("a")))
        self.assertEqual(States().UNUSED, self.fp.state)
        self.assertIsNone(self.fp.remove(self.path_of("a")))
        self.assertEqual(1, len(self.fp))

    # -----------------------------------------------------------------------

    def test_only_what_changed_is_modified(self):
        for name in ("b.wav", "c.wav", "d.wav"):
            self.fp.append(self.write("content", name))
        self.fp.append(self.wav, all_root=True)
        fr = self.fp.get_root(self.path_of("a"))
        self.fp.set_object_state(States().CHECKED, fr[0])
        self.assertEqual([fr[1], fr], self.fp.set_object_state(States().CHECKED, fr[1]))
        self.assertEqual(5, len(self.fp.set_state(States().LOCKED)) - 5)
        self.assertEqual(5, self.fp.unlock())
        self.assertEqual(States().CHECKED, self.fp.state)

    # -----------------------------------------------------------------------

    def test_nothing_is_subjoined(self):
        fr, fn = self.fp.append(self.wav)
        for one in (self.fp, fr, fn):
            self.assertIsNone(one.subjoined)
