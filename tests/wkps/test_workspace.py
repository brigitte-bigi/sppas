# -*- coding:utf-8 -*-
"""
:filename: sppas.src.config.appcfg.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Unittests of the application workspace manager.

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
import os

import sppas

from sppas.core.coreutils import sppasTypeError
from sppas.src.wkps.fileref import sppasRefAttribute, sppasCatReference
from sppas.src.wkps.workspace import sppasWorkspace
from sppas.src.wkps.filestructure import FileName, FileRoot, FilePath
from sppas.src.wkps.filebase import States
from sppas.src.wkps.wkpexc import FileAddValueError

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")

# ----------------------------------------------------------------------------


class TestWorkspace(unittest.TestCase):

    def setUp(self):
        self.data = sppasWorkspace()
        self.data.add_file(__file__)
        self.data.add_file(os.path.join(sppas.paths.samples, 'samples-fra', 'AC track_0379.PitchTier'))
        self.data.add_file(os.path.join(sppas.paths.samples, 'samples-fra', 'AC track_0379.TextGrid'))
        self.data.add_file(os.path.join(DATA, 'JPA_M16_JPA_T02.TextGrid'))
        self.data.add_file(os.path.join(DATA, 'TB-FE1-H1_phrase1.TextGrid'))

        self.r1 = sppasCatReference('SpeakerAB')
        self.r1.set_type('SPEAKER')
        self.r1.append(sppasRefAttribute('initials', 'AB'))
        self.r1.append(sppasRefAttribute('sex', 'F'))
        self.r2 = sppasCatReference('SpeakerCM')
        self.r2.set_type('SPEAKER')
        self.r2.append(sppasRefAttribute('initials', 'CM'))
        self.r2.append(sppasRefAttribute('sex', 'F'))
        self.r3 = sppasCatReference('Dialog1')
        self.r3.set_type('INTERACTION')
        self.r3.append(sppasRefAttribute('when', '2003', 'int', 'Year of recording'))
        self.r3.append(sppasRefAttribute('where', 'Aix-en-Provence', descr='Place of recording'))

    # ---------------------------------------------------------------------------

    def test_init(self):
        data = sppasWorkspace()
        self.assertEqual(36, len(data.id))
        self.assertEqual(0, len(data.get_paths()))

    # ---------------------------------------------------------------------------

    def test_state(self):
        self.data.set_object_state(States().CHECKED)
        self.assertEqual(States().CHECKED, self.data.get_paths()[0].state)
        self.assertEqual(States().CHECKED, self.data.get_paths()[1].state)
        self.assertEqual(States().CHECKED, self.data.get_paths()[2].state)

    # ---------------------------------------------------------------------------

    def test_wrong_way_to_set_state(self):
        """This is exactly what We WILL NEVER DO."""
        wkp = sppasWorkspace()
        wkp.add_file(os.path.join(DATA, '0001.txt'))
        for fp in wkp.get_paths():
            for fr in fp:
                for fn in fr:
                    fn.set_state(States().CHECKED)
                    self.assertEqual(fn.state, States().CHECKED)
                    fn.set_state(States().UNUSED)
                    self.assertEqual(fn.state, States().UNUSED)
                    # but... file is existing
                    fn.set_state(States().MISSING)
                    self.assertNotEqual(fn.state, States().MISSING)
                    fn.set_state(States().CHECKED)
                    self.assertEqual(fn.state, States().CHECKED)
        # ... BUT fp and fr were not updated! So our workspace is CORRUPTED.
        # WE EXPECT STATE OF FR AND FN TO BE **checked** AND THEY ARE NOT:
        for fp in wkp.get_paths():
            self.assertEqual(fp.state, States().UNUSED)
            for fr in fp:
                self.assertEqual(fr.state, States().UNUSED)

    # ---------------------------------------------------------------------------

    def test_right_way_to_set_state(self):
        # USE THIS INSTEAD:
        wkp = sppasWorkspace()
        wkp.add_file(os.path.join(DATA, '0001.txt'))
        fn = wkp.get_object(os.path.join(DATA, '0001.txt'))
        wkp.set_object_state(States().CHECKED, fn)
        for fp in wkp.get_paths():
            self.assertEqual(fp.state, States().CHECKED)
            for fr in fp:
                self.assertEqual(fr.state, States().CHECKED)

    # ---------------------------------------------------------------------------

    def test_lock_all(self):
        # Lock all files
        self.data.set_object_state(States().LOCKED)
        self.assertEqual(States().LOCKED, self.data.get_paths()[0].state)
        self.assertEqual(States().LOCKED, self.data.get_paths()[1].state)
        self.assertEqual(States().LOCKED, self.data.get_paths()[2].state)

        # as soon as a file is locked, the "set_object_state()" does not work anymore
        self.data.set_object_state(States().CHECKED)
        self.assertEqual(States().LOCKED, self.data.get_paths()[0].state)
        self.assertEqual(States().LOCKED, self.data.get_paths()[1].state)
        self.assertEqual(States().LOCKED, self.data.get_paths()[2].state)

        # only the unlock method has to be used to unlock files
        self.data.unlock()

    # ---------------------------------------------------------------------------

    def test_lock_filename(self):
        # Lock a single file
        filename = os.path.join(sppas.paths.samples, 'samples-fra', 'AC track_0379.PitchTier')
        fn = self.data.get_object(filename)
        self.assertIsInstance(fn, FileName)
        self.data.set_object_state(States().LOCKED, fn)
        self.assertEqual(States().LOCKED, fn.state)

        self.assertEqual(States().UNUSED, self.data.get_paths()[0].state)
        self.assertEqual(States().AT_LEAST_ONE_LOCKED, self.data.get_paths()[1].state)

        # unlock a single file
        n = self.data.unlock([fn])
        self.assertEqual(1, n)
        self.assertEqual(States().CHECKED, fn.state)
        self.assertEqual(States().AT_LEAST_ONE_CHECKED, self.data.get_paths()[1].state)

    # ---------------------------------------------------------------------------

    def test_ref(self):
        self.data.add_ref(self.r1)
        self.assertEqual(1, len(self.data.get_refs()))
        self.data.add_ref(self.r2)
        self.assertEqual(2, len(self.data.get_refs()))
        self.r1.set_state(States().CHECKED)
        self.r2.set_state(States().CHECKED)
        self.data.remove_refs(States().CHECKED)
        self.assertEqual(0, len(self.data.get_refs()))

    # ---------------------------------------------------------------------------

    def test_assocations(self):
        self.data.add_ref(self.r1)
        self.data.set_object_state(States().CHECKED)

        for ref in self.data.get_refs():
            self.data.set_object_state(States().CHECKED, ref)

        self.data.associate()

        for fp in self.data.get_paths():
            for fr in fp:
                self.assertTrue(self.r1 in fr.get_references())

        self.data.dissociate()

        for fp in self.data.get_paths():
            for fr in fp:
                self.assertEqual(0, len(fr.get_references()))

    # ---------------------------------------------------------------------------

    def test_get_parent(self):
        filename = os.path.join(sppas.paths.samples, 'samples-fra', 'AC track_0379.PitchTier')
        fr = self.data.get_object(FileRoot.root(filename))
        self.assertIsNotNone(fr)
        fn = self.data.get_object(filename)
        self.assertIsNotNone(fn)
        self.assertEqual(fr, self.data.get_parent(fn))

    # ---------------------------------------------------------------------------

    def test_remove(self):
        # Create a workspace and add 5 files (3 roots, 2 paths)
        wkp = sppasWorkspace()
        wkp.add_file(os.path.join(DATA, '0001.txt'), brothers=True)
        wkp.add_file(os.path.join(DATA, '0002.txt'), brothers=True)
        wkp.add_file(os.path.join(sppas.paths.samples, 'samples-eng', 'oriana1.txt'))
        wkp.add_file(os.path.join(sppas.paths.samples, 'samples-eng', 'oriana1.wav'))

        # Check 4 of the files
        fn = wkp.get_object(os.path.join(DATA, '0001.wav'))
        self.assertIsNotNone(fn)
        wkp.set_object_state(States().CHECKED, fn)
        fn = wkp.get_object(os.path.join(DATA, '0001.txt'))
        self.assertIsNotNone(fn)
        wkp.set_object_state(States().CHECKED, fn)
        fn = wkp.get_object(os.path.join(sppas.paths.samples, 'samples-eng', 'oriana1.wav'))
        self.assertIsNotNone(fn)
        wkp.set_object_state(States().CHECKED, fn)
        fn = wkp.get_object(os.path.join(sppas.paths.samples, 'samples-eng', 'oriana1.txt'))
        self.assertIsNotNone(fn)
        wkp.set_object_state(States().CHECKED, fn)
        nb_files = 0
        nb_roots = 0
        for fp in wkp.get_paths():
            nb_roots += len(fp)
            for fr in fp:
                nb_files += len(fr)
        self.assertEqual(nb_files, 5)
        self.assertEqual(nb_roots, 3)
        self.assertEqual(len(wkp.get_paths()), 2)

        # Remove checked files. we expect that the workspace contains 1 file
        wkp.remove_files(States().CHECKED)
        nb_files = 0
        nb_roots = 0
        for fp in wkp.get_paths():
            nb_roots += len(fp)
            for fr in fp:
                nb_files += len(fr)
        self.assertEqual(nb_files, 1)
        self.assertEqual(nb_roots, 3)
        self.assertEqual(len(wkp.get_paths()), 2)

        # Remove empty roots and paths
        wkp.remove_empties()
        nb_files = 0
        nb_roots = 0
        for fp in wkp.get_paths():
            nb_roots += len(fp)
            for fr in fp:
                nb_files += len(fr)
        self.assertEqual(nb_files, 1)
        self.assertEqual(nb_roots, 1)
        self.assertEqual(len(wkp.get_paths()), 1)

# ---------------------------------------------------------------------------


class TestWorkspaceFiles(FolderTestCase):
    """The files and the references of a workspace, in a temporary folder."""

    def setUp(self):
        super().setUp()
        self.wav = self.write("content", "a.wav")
        self.txt = self.write("content", "a.txt")
        self.other = self.write("content", "b.wav")
        self.wkp = sppasWorkspace()

    # -----------------------------------------------------------------------

    def test_identifier(self):
        self.assertNotEqual(sppasWorkspace().id, sppasWorkspace().id)
        self.assertEqual("corpus", sppasWorkspace("corpus").id)

    # -----------------------------------------------------------------------

    def test_hash(self):
        self.wkp.add_file(self.wav)
        self.assertEqual(1, len({self.wkp, self.wkp}))

    # -----------------------------------------------------------------------

    def test_add(self):
        fp = FilePath(self.folder)
        self.wkp.add(fp)
        self.wkp.add(sppasCatReference("spk1"))
        self.assertEqual([fp], self.wkp.paths)
        self.assertEqual(["spk1"], [ref.id for ref in self.wkp.refs])
        self.assertIn(self.folder, self.wkp)
        self.assertIn("spk1", self.wkp)
        self.assertNotIn("spk2", self.wkp)
        for known in (FilePath(self.folder), sppasCatReference("spk1")):
            with self.assertRaises(FileAddValueError):
                self.wkp.add(known)

    # -----------------------------------------------------------------------

    def test_add_wrong(self):
        for wrong in ("name", None, 3):
            with self.assertRaises(sppasTypeError):
                self.wkp.add(wrong)
        for wrong in (FileName(self.wav), FileRoot(self.wav)):
            with self.assertRaises(NotImplementedError):
                self.wkp.add(wrong)
        with self.assertRaises(sppasTypeError):
            self.wkp.add_ref("spk1")
        self.assertTrue(self.wkp.is_empty())

    # -----------------------------------------------------------------------

    def test_reference_with_the_name_of_the_workspace(self):
        wkp = sppasWorkspace("corpus")
        ref = sppasCatReference("corpus")
        wkp.add(ref)
        self.assertIs(ref, wkp.get_object("corpus"))

    # -----------------------------------------------------------------------

    def test_add_file(self):
        added = self.wkp.add_file(self.wav)
        self.assertEqual([self.path_of("a"), self.wav], [fb.id for fb in added])
        self.assertEqual(list(), self.wkp.add_file(self.wav))
        self.assertEqual([self.txt], [fb.id for fb in self.wkp.add_file(self.wav, brothers=True)])
        self.assertEqual(1, len(self.wkp.get_paths()))
        self.assertFalse(self.wkp.is_empty())
        with self.assertRaises(OSError):
            self.wkp.add_file(self.path_of("c.wav"))

    # -----------------------------------------------------------------------

    def test_add_file_too_old(self):
        self.make_older(self.wav)
        self.assertEqual(list(), self.wkp.add_file(self.wav, ctime=10.))
        self.assertTrue(self.wkp.is_empty())

    # -----------------------------------------------------------------------

    def test_relative_name(self):
        self.addCleanup(os.chdir, os.getcwd())
        os.mkdir(self.path_of("sub"))
        self.write("content", os.path.join("sub", "c.wav"))
        os.chdir(self.folder)
        name = os.path.join("sub", "c.wav")
        self.assertEqual(2, len(self.wkp.add_file(name)))
        self.assertEqual(os.path.abspath(name), self.wkp.get_object(name).id)
        self.assertEqual(3, len(self.wkp.remove_file(name)))
        self.assertTrue(self.wkp.is_empty())

    # -----------------------------------------------------------------------

    def test_remove_file(self):
        self.wkp.add_file(self.wav, brothers=True)
        self.wkp.add_file(self.other)
        self.assertEqual(list(), self.wkp.remove_file(self.path_of("c.wav")))
        self.assertEqual(list(), self.wkp.remove_file(self.path_of("a")))
        self.assertEqual([self.txt], self.wkp.remove_file(self.txt))
        self.assertEqual([self.wav, self.path_of("a")], self.wkp.remove_file(FileName(self.wav)))
        self.assertEqual([self.other, self.path_of("b"), self.folder], self.wkp.remove_file(self.other))
        self.assertTrue(self.wkp.is_empty())

    # -----------------------------------------------------------------------

    def test_remove_file_updates_the_states(self):
        self.wkp.add_file(self.wav, brothers=True)
        self.wkp.set_object_state(States().CHECKED, self.wkp.get_object(self.wav))
        self.assertEqual(States().AT_LEAST_ONE_CHECKED, self.wkp.paths[0].state)
        self.wkp.remove_file(self.wav)
        self.assertEqual(States().UNUSED, self.wkp.paths[0][0].state)
        self.assertEqual(States().UNUSED, self.wkp.paths[0].state)

    # -----------------------------------------------------------------------

    def test_set_object_state_returns_the_modified_ones(self):
        self.wkp.add_file(self.wav)
        ref = sppasCatReference("spk1")
        self.wkp.add_ref(ref)
        fp = self.wkp.paths[0]
        self.assertEqual([fp[0][0], fp[0], fp, ref], self.wkp.set_object_state(States().CHECKED))
        self.assertEqual(list(), self.wkp.set_object_state(States().CHECKED))
        for one in (fp, fp[0], fp[0][0]):
            self.assertEqual(3, len(self.wkp.set_object_state(States().UNUSED, one)))
            self.assertEqual(3, len(self.wkp.set_object_state(States().CHECKED, one)))
        self.assertEqual([ref], self.wkp.set_object_state(States().UNUSED, ref))
        self.assertEqual(list(), self.wkp.set_object_state(States().UNUSED, ref))
        self.assertEqual(list(), self.wkp.set_object_state(States().CHECKED, FileName(self.other)))
        with self.assertRaises(sppasTypeError):
            self.wkp.set_object_state(States().CHECKED, self.wav)

    # -----------------------------------------------------------------------

    def test_get_from_state(self):
        self.wkp.add_file(self.wav, brothers=True)
        self.wkp.add_file(self.other)
        self.wkp.add_ref(sppasCatReference("spk1"))
        s = States()
        self.wkp.set_object_state(s.CHECKED, self.wkp.get_object(self.other))
        self.assertEqual([self.other], [fn.id for fn in self.wkp.get_filename_from_state(s.CHECKED)])
        self.assertEqual([self.path_of("b")], [fr.id for fr in self.wkp.get_fileroot_from_state(s.CHECKED)])
        self.assertEqual([self.folder], [fp.id for fp in self.wkp.get_filepath_from_state(s.AT_LEAST_ONE_CHECKED)])
        self.assertEqual(list(), self.wkp.get_filepath_from_state(s.CHECKED))
        self.assertEqual(["spk1"], [ref.id for ref in self.wkp.get_reference_from_state(s.UNUSED)])
        self.assertEqual(list(), self.wkp.get_reference_from_state(s.CHECKED))
        self.assertEqual(list(), sppasWorkspace().get_filename_from_state(s.UNUSED))

    # -----------------------------------------------------------------------

    def test_associate(self):
        self.wkp.add_file(self.wav, brothers=True)
        self.wkp.add_file(self.other)
        ref = sppasCatReference("spk1")
        self.wkp.add_ref(ref)
        self.wkp.set_object_state(States().CHECKED, self.wkp.get_object(self.wav))
        self.assertEqual(0, self.wkp.associate())
        self.assertEqual(0, self.wkp.dissociate())
        ref.set_state(States().CHECKED)
        self.assertEqual(1, self.wkp.associate())
        self.assertEqual(0, self.wkp.associate())
        self.assertEqual([self.path_of("a")], [fr.id for fr in self.wkp.get_fileroot_with_ref(ref)])
        self.assertEqual(1, self.wkp.dissociate())
        self.assertEqual(0, self.wkp.dissociate())

    # -----------------------------------------------------------------------

    def test_remove_refs(self):
        self.wkp.add_file(self.wav)
        for name in ("spk1", "spk2"):
            self.wkp.add_ref(sppasCatReference(name))
        self.wkp.set_object_state(States().CHECKED)
        self.wkp.associate()
        self.wkp.refs[1].set_state(States().UNUSED)
        self.assertEqual(1, self.wkp.remove_refs())
        self.assertEqual(["spk2"], [ref.id for ref in self.wkp.refs])
        self.assertEqual(["spk2"], [ref.id for ref in self.wkp.paths[0][0].references])

    # -----------------------------------------------------------------------

    def test_locked_files(self):
        self.wkp.add_file(self.wav, brothers=True)
        self.wkp.add_file(self.other)
        self.assertFalse(self.wkp.has_locked_files())
        fn = self.wkp.get_object(self.wav)
        self.wkp.set_object_state(States().LOCKED, fn)
        self.assertTrue(self.wkp.has_locked_files())
        self.assertEqual(0, self.wkp.unlock([self.wkp.get_object(self.txt)]))
        self.assertEqual(1, self.wkp.unlock([fn]))
        self.assertFalse(self.wkp.has_locked_files())
        self.wkp.set_object_state(States().LOCKED)
        self.assertTrue(self.wkp.has_locked_files())
        self.assertEqual(3, self.wkp.unlock())
        self.assertEqual(States().CHECKED, self.wkp.paths[0].state)

    # -----------------------------------------------------------------------

    def test_update(self):
        self.wkp.add_file(self.wav)
        os.remove(self.wav)
        self.wkp.update()
        fp = self.wkp.paths[0]
        self.assertEqual(States().MISSING, fp[0][0].state)
        self.assertEqual(States().MISSING, fp[0].state)
        # what is empty is still there
        fp[0].remove(self.wav)
        self.wkp.update()
        self.assertEqual(1, len(fp))
        self.wkp.remove_empties()
        self.assertTrue(self.wkp.is_empty())

    # -----------------------------------------------------------------------

    def test_get_parent(self):
        self.wkp.add_file(self.wav)
        fr = self.wkp.paths[0][0]
        self.assertIs(fr, self.wkp.get_parent(fr[0]))
        self.assertIs(self.wkp.paths[0], self.wkp.get_parent(fr))
        for wrong in (self.wkp.paths[0], self.wav, None):
            with self.assertRaises(sppasTypeError):
                self.wkp.get_parent(wrong)

    # -----------------------------------------------------------------------

    def test_get_parent_of_a_missing_file(self):
        self.wkp.add_file(self.wav)
        os.remove(self.wav)
        self.wkp.update()
        fr = self.wkp.paths[0][0]
        self.assertIs(fr, self.wkp.get_parent(fr[0]))

    # -----------------------------------------------------------------------

    def test_set_state_is_deprecated(self):
        with self.assertWarns(DeprecationWarning):
            self.wkp.set_state(States().CHECKED)

    # -----------------------------------------------------------------------

    def test_get_the_workspace_itself(self):
        self.assertIs(self.wkp, self.wkp.get_object(self.wkp.id))
        self.assertIsNone(self.wkp.get_object("unknown"))
        self.assertNotEqual(hash(self.wkp), hash(sppasWorkspace()))

    # -----------------------------------------------------------------------

    def test_is_empty(self):
        self.wkp.add(FilePath(self.folder))
        self.assertFalse(self.wkp.is_empty())
        self.wkp.add_ref(sppasCatReference("spk1"))
        self.assertFalse(self.wkp.is_empty())

    # -----------------------------------------------------------------------

    def test_remove_files(self):
        self.wkp.add_file(self.wav, brothers=True)
        self.wkp.add_file(self.other)
        self.wkp.set_object_state(States().CHECKED, self.wkp.paths[0].get_root(self.path_of("a")))
        self.assertEqual(2, self.wkp.remove_files())
        self.assertEqual(0, self.wkp.remove_files())
        self.assertEqual([0, 1], [len(fr) for fr in self.wkp.paths[0]])

    # -----------------------------------------------------------------------

    def test_several_paths_and_references(self):
        os.mkdir(self.path_of("sub"))
        self.wkp.add_file(self.wav)
        self.wkp.add_file(self.write("content", os.path.join("sub", "c.wav")))
        for name in ("spk1", "spk2"):
            self.wkp.add_ref(sppasCatReference(name))
        self.wkp.set_object_state(States().CHECKED)
        self.assertEqual(4, self.wkp.associate())
        self.assertEqual(4, self.wkp.dissociate())
        self.wkp.set_object_state(States().LOCKED)
        self.assertEqual(2, self.wkp.unlock(self.wkp.get_filename_from_state(States().LOCKED)))
        self.wkp.set_object_state(States().LOCKED)
        self.assertEqual(2, self.wkp.unlock())

    # -----------------------------------------------------------------------

    def test_brothers_too_old(self):
        self.make_older(self.wav)
        added = self.wkp.add_file(self.wav, brothers=True, ctime=10.)
        self.assertEqual([self.path_of("a"), self.txt], [fb.id for fb in added])

    # -----------------------------------------------------------------------

    def test_only_the_file_is_modified(self):
        for name in ("a.xra", "a.csv"):
            self.write("content", name)
        self.wkp.add_file(self.wav, brothers=True)
        self.wkp.set_object_state(States().CHECKED, self.wkp.get_object(self.wav))
        fn = self.wkp.get_object(self.txt)
        self.assertEqual([fn], self.wkp.set_object_state(States().CHECKED, fn))
