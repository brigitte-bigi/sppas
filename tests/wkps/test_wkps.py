# -*- coding: UTF-8 -*-
"""
:filename: tests.wkps.test_wkps.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tests of the list of workspaces, and of their manager.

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
import sys
from types import SimpleNamespace
from unittest import mock

from sppas.core.coreutils import sppasIndexError
from sppas.src.wkps import sppasWkpsManager
from sppas.src.wkps.fileref import sppasCatReference
from sppas.src.wkps.sppasWkps import sppasWkps
from sppas.src.wkps.wkpexc import FileTypeError, WkpExportValueError, WkpExtensionError
from sppas.src.wkps.wkpexc import WkpFileError, WkpIdValueError, WkpNameError
from sppas.src.wkps.workspace import sppasWorkspace

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

paths = SimpleNamespace(wkps="")

# ---------------------------------------------------------------------------


class WkpsTestCase(FolderTestCase):
    """A test whose workspaces are in a temporary folder.

    The ones of the user are neither read nor changed.

    """

    def setUp(self):
        super().setUp()
        paths.wkps = self.path_of("workspaces")
        patched = mock.patch.object(sys.modules["sppas.src.wkps.sppasWkps"], "paths", paths)
        patched.start()
        self.addCleanup(patched.stop)

    # -----------------------------------------------------------------------

    @staticmethod
    def wkp_file(name):
        """Return the name of the file of a workspace."""
        return os.path.join(paths.wkps, name + ".wjson")

# ---------------------------------------------------------------------------


class TestSppasWorkspaces(WkpsTestCase):

    # -----------------------------------------------------------------------

    def test_init(self):
        wkps = sppasWkps()

        # At least the Blank workspace is stored into the list,
        # and the existing workspaces on the disk.
        self.assertGreaterEqual(len(wkps), 1)
        self.assertEqual(wkps.index("Blank"), 0)

    # -----------------------------------------------------------------------

    def test_new(self):
        """Create a workspace and append it to the SPPAS workspaces."""
        wkps = sppasWkps()

        # Attempt to create a workspace with the Blank name
        with self.assertRaises(ValueError):  # WkpIdValueError
            wkps.new("Blank")

        # Really create a new workspace
        wlen = len(wkps)
        n = wkps.new("test")
        self.assertEqual(len(wkps), wlen + 1)
        fn = os.path.join(paths.wkps, n + ".wjson")
        self.assertTrue(os.path.exists(fn))

        # Attempt to create a workspace with the same name
        with self.assertRaises(ValueError):  # WkpIdValueError
            wkps.new(n)

        os.remove(fn)

    # -----------------------------------------------------------------------

    def test_delete(self):
        wkps = sppasWkps()
        wlen = len(wkps)

        # Delete a workspace
        fn = os.path.join(paths.wkps, "test.wjson")
        n = wkps.new("test")
        i = wkps.index(n)
        wkps.delete(i)
        self.assertFalse(os.path.exists(fn))

        self.assertEqual(len(wkps), wlen)

    # -----------------------------------------------------------------------

    def test_rename(self):
        """Create, rename and delete a workspace in wkps folder."""
        wkps = sppasWkps()

        with self.assertRaises(IndexError):  # WkpRenameBlankError
            wkps.rename(0, "renamed")

        n = wkps.new("test")

        # Rename the workspace
        i = wkps.index(n)
        wkps.rename(i, "renamed")
        fn = os.path.join(paths.wkps, "renamed.wjson")
        self.assertTrue(os.path.exists(fn))

        # Delete a workspace
        wkps.delete(i)
        self.assertFalse(os.path.exists(fn))

    # -----------------------------------------------------------------------

    def test_update(self):
        """Re-scan the workspaces folder: files appear or disappear on disk."""
        wkps = sppasWkps()
        wlen = len(wkps)

        # A file appears on disk, created by another process (simulated by
        # writing it directly, bypassing wkps' own list): unknown to this
        # instance until update() is called.
        fn = os.path.join(paths.wkps, "external.wjson")
        other = sppasWkps()
        other.new("external")
        with self.assertRaises(ValueError):
            wkps.index("external")

        wkps.update()
        self.assertEqual(wkps.index("external"), wlen)
        self.assertEqual(len(wkps), wlen + 1)

        # The file disappears from disk, removed by another process.
        other.delete(other.index("external"))
        self.assertFalse(os.path.exists(fn))
        self.assertIn("external", list(wkps))

        wkps.update()
        with self.assertRaises(ValueError):
            wkps.index("external")
        self.assertEqual(len(wkps), wlen)

        # "Blank" always stays first.
        self.assertEqual(wkps.index("Blank"), 0)

# ---------------------------------------------------------------------------


class TestWorkspacesNames(WkpsTestCase):
    """The names of the workspaces, and the ones of their files."""

    def setUp(self):
        super().setUp()
        self.wkps = sppasWkps()
        self.wkps.new("Corpus")

    # -----------------------------------------------------------------------

    def test_list(self):
        self.assertEqual(2, len(self.wkps))
        self.assertEqual(["Blank", "Corpus"], list(self.wkps))
        self.assertEqual("Corpus", self.wkps[1])
        self.assertIn("corpus", self.wkps)
        self.assertNotIn("other", self.wkps)
        with self.assertRaises(sppasIndexError):
            self.wkps[2]

    # -----------------------------------------------------------------------

    def test_index_whatever_the_case(self):
        self.assertEqual(1, self.wkps.index("Corpus"))
        self.assertEqual(1, self.wkps.index(" corpus "))
        self.assertEqual(0, self.wkps.index("BLANK"))
        with self.assertRaises(WkpNameError):
            self.wkps.index("other")

    # -----------------------------------------------------------------------

    def test_index_of_the_exact_name(self):
        # two files can have such names if the file system is case-sensitive
        with mock.patch("os.listdir", return_value=["Corpus.wjson", "corpus.wjson"]):
            wkps = sppasWkps()
        self.assertEqual(1, wkps.index("Corpus"))
        self.assertEqual(2, wkps.index("corpus"))

    # -----------------------------------------------------------------------

    def test_new_without_name(self):
        for wrong in ("", "  "):
            with self.assertRaises(ValueError):
                self.wkps.new(wrong)
        self.assertEqual(2, len(self.wkps))
        self.assertEqual(["Corpus.wjson"], os.listdir(paths.wkps))

    # -----------------------------------------------------------------------

    def test_new_which_can_not_be_written(self):
        with self.assertRaises(OSError):
            self.wkps.new(os.path.join("unknown", "name"))
        self.assertEqual(["Blank", "Corpus"], list(self.wkps))

    # -----------------------------------------------------------------------

    def test_rename(self):
        self.assertEqual("Other", self.wkps.rename(1, " Other "))
        self.assertEqual(["Blank", "Other"], list(self.wkps))
        self.assertEqual(["Other.wjson"], os.listdir(paths.wkps))
        for wrong in ("blank", ""):
            with self.assertRaises(ValueError):
                self.wkps.rename(1, wrong)
        with self.assertRaises(sppasIndexError):
            self.wkps.rename(2, "Name")

    # -----------------------------------------------------------------------

    def test_rename_with_the_same_name(self):
        self.assertEqual("Corpus", self.wkps.rename(1, "Corpus"))
        self.assertEqual("Corpus", self.wkps.rename(1, " Corpus "))
        self.assertTrue(os.path.exists(self.wkp_file("Corpus")))

    # -----------------------------------------------------------------------

    def test_rename_with_another_case(self):
        self.assertEqual("corpus", self.wkps.rename(1, "corpus"))
        self.assertEqual(["Blank", "corpus"], list(self.wkps))
        self.assertEqual(["corpus.wjson"], os.listdir(paths.wkps))

    # -----------------------------------------------------------------------

    def test_rename_with_the_name_of_another_one(self):
        self.wkps.new("Other")
        with self.assertRaises(WkpIdValueError):
            self.wkps.rename(1, "other")
        self.assertEqual(["Blank", "Corpus", "Other"], list(self.wkps))

    # -----------------------------------------------------------------------

    def test_filename(self):
        self.assertEqual(self.wkp_file("Corpus"), self.wkps.check_filename(1))
        os.remove(self.wkp_file("Corpus"))
        with self.assertRaises(WkpFileError) as e:
            self.wkps.check_filename(1)
        self.assertIn("'Corpus'", str(e.exception))

    # -----------------------------------------------------------------------

    def test_delete(self):
        with self.assertRaises(IndexError):
            self.wkps.delete(0)
        # the file can already be deleted
        os.remove(self.wkp_file("Corpus"))
        self.wkps.delete(1)
        self.assertEqual(["Blank"], list(self.wkps))

# ---------------------------------------------------------------------------


class TestWorkspacesData(WkpsTestCase):
    """The data of the workspaces are saved, loaded, imported and exported."""

    def setUp(self):
        super().setUp()
        self.wkps = sppasWkps()
        self.wkps.new("Corpus")
        self.wkp = sppasWorkspace()
        self.wkp.add_ref(sppasCatReference("spk1"))

    # -----------------------------------------------------------------------

    def test_save_and_load(self):
        self.assertEqual("Corpus", self.wkps.save_data(self.wkp, 1))
        self.assertEqual(["spk1"], [ref.id for ref in self.wkps.load_data(1).get_refs()])
        with self.assertRaises(IndexError):
            self.wkps.save_data(self.wkp, 0)
        self.assertTrue(self.wkps.load_data(0).is_empty())

    # -----------------------------------------------------------------------

    def test_save_in_a_new_one(self):
        name = self.wkps.save_data(self.wkp)
        self.assertEqual("New workspace", name)
        self.assertEqual(1, len(self.wkps.load_data(self.wkps.index(name)).get_refs()))

    # -----------------------------------------------------------------------

    def test_save_a_reference_with_the_name_of_the_workspace(self):
        wkp = self.wkps.load_data(1)
        wkp.add_ref(sppasCatReference("Corpus"))
        self.wkps.save_data(wkp, 1)
        self.assertEqual(["Corpus"], [ref.id for ref in self.wkps.load_data(1).get_refs()])

    # -----------------------------------------------------------------------

    def test_load_without_file(self):
        os.remove(self.wkp_file("Corpus"))
        self.assertTrue(self.wkps.load_data(1).is_empty())

    # -----------------------------------------------------------------------

    def test_export_and_import(self):
        self.wkps.save_data(self.wkp, 1)
        exported = self.path_of("Exported.WJSON")
        self.wkps.export_to_file(1, exported)
        self.assertEqual("Exported", self.wkps.import_from_file(exported))
        self.assertEqual(["Blank", "Corpus", "Exported"], list(self.wkps))
        self.assertEqual(["spk1"], [ref.id for ref in self.wkps.load_data(2).get_refs()])
        with self.assertRaises(WkpIdValueError):
            self.wkps.import_from_file(exported)

    # -----------------------------------------------------------------------

    def test_wrong_export(self):
        with self.assertRaises(IndexError):
            self.wkps.export_to_file(0, self.path_of("name.wjson"))
        with self.assertRaises(WkpExportValueError):
            self.wkps.export_to_file(1, self.wkp_file("Corpus"))

    # -----------------------------------------------------------------------

    def test_wrong_import(self):
        with self.assertRaises(FileTypeError):
            self.wkps.import_from_file(self.path_of("missing.wjson"))
        with self.assertRaises(WkpExtensionError):
            self.wkps.import_from_file(self.write("content", "name.txt"))
        with self.assertRaises(ValueError):
            self.wkps.import_from_file(self.write("content", "name.wjson"))
        self.assertEqual(["Blank", "Corpus"], list(self.wkps))
        self.assertEqual(["Corpus.wjson"], os.listdir(paths.wkps))

# ---------------------------------------------------------------------------


class TestWkpsManager(WkpsTestCase):
    """The current workspace, and its data."""

    def setUp(self):
        super().setUp()
        self.manager = sppasWkpsManager()
        for name in ("one", "two"):
            self.manager.pin(name)

    # -----------------------------------------------------------------------

    def test_init(self):
        manager = sppasWkpsManager()
        self.assertEqual(3, manager.get_size())
        self.assertEqual(0, manager.get_wkp_current_index())
        self.assertEqual("Blank", manager.get_wkp_name())
        self.assertTrue(manager.data.is_empty())
        self.assertEqual("one", sppasWkpsManager(manager.get_wkp_index("one")).get_wkp_name())

    # -----------------------------------------------------------------------

    def test_pin(self):
        self.assertEqual("two", self.manager.get_wkp_name())
        self.assertEqual(2, self.manager.get_wkp_current_index())
        self.assertEqual("one", self.manager.get_wkp_name(1))
        self.assertEqual("two", self.manager.data.id)
        self.assertEqual(self.wkp_file("two"), self.manager.get_wkp_filename())
        self.assertEqual(self.wkp_file("one"), self.manager.get_wkp_filename(1))

    # -----------------------------------------------------------------------

    def test_save(self):
        self.manager.data.add_ref(sppasCatReference("spk1"))
        self.manager.save(self.manager.data)
        self.manager.switch_to(1)
        self.assertTrue(self.manager.data.is_empty())
        self.manager.switch_to(2)
        self.assertEqual(["spk1"], [ref.id for ref in self.manager.data.get_refs()])
        self.manager.save(self.manager.data, 1)
        self.manager.switch_to(1)
        self.assertEqual(["spk1"], [ref.id for ref in self.manager.data.get_refs()])

    # -----------------------------------------------------------------------

    def test_switch_to_a_damaged_file(self):
        with open(self.wkp_file("one"), "w", encoding="utf-8") as fd:
            fd.write("this is not a workspace")
        data = self.manager.data
        with self.assertRaises(ValueError):
            self.manager.switch_to(1)
        # the data and the index are the ones of the same workspace
        self.assertIs(data, self.manager.data)
        self.assertEqual("two", self.manager.get_wkp_name())
        with self.assertRaises(IndexError):
            self.manager.switch_to(3)

    # -----------------------------------------------------------------------

    def test_remove(self):
        self.manager.remove(1)
        self.assertEqual("two", self.manager.get_wkp_name())
        self.assertEqual(1, self.manager.get_wkp_current_index())
        self.assertFalse(os.path.exists(self.wkp_file("one")))
        for wrong in (0, 1):
            with self.assertRaises(IndexError):
                self.manager.remove(wrong)

    # -----------------------------------------------------------------------

    def test_remove_far_before_the_current_one(self):
        self.manager.pin("three")
        self.manager.remove(1)
        self.assertEqual("three", self.manager.get_wkp_name())
        self.assertEqual(2, self.manager.get_wkp_current_index())

    # -----------------------------------------------------------------------

    def test_remove_after_the_current_one(self):
        self.manager.switch_to(1)
        self.manager.remove(2)
        self.assertEqual("one", self.manager.get_wkp_name())
        with self.assertRaises(IndexError):
            self.manager.remove(1)

    # -----------------------------------------------------------------------

    def test_rename(self):
        self.manager.rename("three")
        self.assertEqual("three", self.manager.get_wkp_name())
        self.assertTrue(os.path.exists(self.wkp_file("three")))

    # -----------------------------------------------------------------------

    def test_export_and_import(self):
        exported = self.path_of("three.wjson")
        self.manager.export_to(exported)
        self.manager.import_from(exported)
        self.assertEqual(3, self.manager.get_wkp_index("three"))
        self.assertEqual("two", self.manager.get_wkp_name())
        with self.assertRaises(IOError):
            self.manager.import_from(self.path_of("missing.wjson"))

    # -----------------------------------------------------------------------

    def test_update(self):
        other = sppasWkpsManager()
        other.remove(other.get_wkp_index("one"))
        self.manager.update()
        self.assertEqual("two", self.manager.get_wkp_name())
        self.assertEqual(1, self.manager.get_wkp_current_index())
        # the current one does not exist anymore
        other.remove(other.get_wkp_index("two"))
        self.manager.update()
        self.assertEqual("Blank", self.manager.get_wkp_name())
        self.assertTrue(self.manager.data.is_empty())
