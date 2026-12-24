# -*- coding: UTF-8 -*-
"""
:filename: tests.wkps.test_bin_workspaces.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Test of the script to use workspaces from terminal.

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
import subprocess
import sys

import sppas
from sppas.src.wkps.filebase import States
from sppas.src.wkps.fileref import sppasCatReference
from sppas.src.wkps.wio.wkpreadwrite import sppasWkpRW

from tests.resources.folder_case import FolderTestCase

# ---------------------------------------------------------------------------

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(sppas.__file__)), "bin", "workspaces.py")

# ---------------------------------------------------------------------------


class TestBinWorkspaces(FolderTestCase):
    """Launch the script, with the workspaces in a temporary folder."""

    def setUp(self):
        super().setUp()
        self.wav = self.write("content", "a.wav")

    # -----------------------------------------------------------------------

    def run_script(self, *args, answer=""):
        """Launch the script, and return the process once it is finished.

        :param args: (str) The arguments of the script
        :param answer: (str) What the user enters

        """
        env = dict(os.environ, SPPAS=self.path_of("sppas"), PYTHONIOENCODING="utf-8")
        return subprocess.run([sys.executable, SCRIPT] + list(args), env=env, input=answer,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")

    # -----------------------------------------------------------------------

    def launch(self, *args, answer=""):
        """Launch the script, check that it succeeded, and return what it printed.

        :param args: (str) The arguments of the script
        :param answer: (str) What the user enters

        """
        done = self.run_script(*args, answer=answer)
        self.assertEqual(0, done.returncode, done.stderr)
        return done.stdout

    # -----------------------------------------------------------------------

    def wkp_file(self, name):
        return os.path.join(self.path_of("sppas"), "workspaces", name + ".wjson")

    # -----------------------------------------------------------------------

    def load(self, name="corpus"):
        return sppasWkpRW(self.wkp_file(name)).read()

    # -----------------------------------------------------------------------

    def test_create_then_open(self):
        printed = self.launch("-W", "corpus")
        self.assertIn("creating new workspace", printed)
        self.assertTrue(self.load().is_empty())

        printed = self.launch("-W", "corpus", "-af", self.wav, "--check")
        self.assertNotIn("creating new workspace", printed)
        self.assertEqual(States().CHECKED, self.load().get_object(self.wav).state)

        self.launch("-W", "corpus", "-uf", self.wav)
        self.assertEqual(States().UNUSED, self.load().get_object(self.wav).state)
        self.launch("-W", "corpus", "-rf", self.wav)
        self.assertIsNone(self.load().get_object(self.wav))

    # -----------------------------------------------------------------------

    def test_associate_then_dissociate(self):
        other = self.write("content", "b.wav")
        self.launch("-W", "corpus", "-af", other)
        printed = self.launch("-W", "corpus", "-af", self.wav, "-ar", "spk1", "-tr", "SPEAKER",
                              "--check", "--associate")
        self.assertIn("{:s} associated with spk1".format(self.wav), printed)
        self.assertNotIn(other, printed)
        wkp = self.load()
        self.assertEqual("SPEAKER", wkp.refs[0].get_type())
        self.assertEqual(["spk1"], [ref.id for ref in wkp.get_parent(wkp.get_object(self.wav)).get_references()])
        self.assertEqual(0, len(wkp.get_parent(wkp.get_object(other)).get_references()))

        printed = self.launch("-W", "corpus", "--dissociate")
        self.assertIn("{:s} dissociated with spk1".format(self.wav), printed)
        self.assertNotIn(other, printed)
        wkp = self.load()
        self.assertEqual(0, len(wkp.get_parent(wkp.get_object(self.wav)).get_references()))

    # -----------------------------------------------------------------------

    def test_attribute(self):
        self.launch("-W", "corpus", "-ar", "spk1", "--check", "-att", "age", "-val", "12", "-type", "int",
                    "-desc", "years")
        att = self.load().refs[0].att("age")
        self.assertEqual((12, "years"), (att.get_typed_value(), att.get_description()))

        self.launch("-W", "corpus", "-setattr", "age", "-val", "1.5", "-type", "float")
        self.assertEqual(1.5, self.load().refs[0].att("age").get_typed_value())

        self.launch("-W", "corpus", "-ratt", "age")
        self.assertEqual(0, len(self.load().refs[0]))

    # -----------------------------------------------------------------------

    def test_export_import_remove(self):
        self.launch("-W", "corpus", "-af", self.wav)
        exported = self.path_of("exported.wjson")
        self.launch("-ew", "corpus", answer=exported + "\n")
        self.assertTrue(os.path.exists(exported))
        self.launch("-iw", exported)
        self.assertIsNotNone(self.load("exported").get_object(self.wav))
        self.launch("-r", "exported")
        self.assertFalse(os.path.exists(self.wkp_file("exported")))

    # -----------------------------------------------------------------------

    def test_set_the_attribute_of_the_checked_references(self):
        self.launch("-W", "corpus")
        wkp = self.load()
        for name in ("spk1", "spk2", "spk3", "spk4"):
            ref = sppasCatReference(name)
            if name != "spk3":
                ref.add("age", "12", "int")
            if name != "spk4":
                ref.set_state(States().CHECKED)
            wkp.add_ref(ref)
        sppasWkpRW(self.wkp_file("corpus")).write(wkp)

        self.launch("-W", "corpus", "-setattr", "age", "-val", "1.5", "-type", "float", "-desc", "years")
        spk1, spk2, spk3, spk4 = self.load().refs
        for ref in (spk1, spk2):
            self.assertEqual(1.5, ref.att("age").get_typed_value())
            self.assertEqual("years", ref.att("age").get_description())
        self.assertIsNone(spk3.att("age"))
        self.assertEqual(12, spk4.att("age").get_typed_value())

        done = self.run_script("-W", "corpus", "-setattr", "size", "-val", "13")
        self.assertNotEqual(0, done.returncode)
        self.assertIn("size not found in the checked references", done.stderr)

    # -----------------------------------------------------------------------

    def test_missing_options(self):
        for args, expected in ((("-af", self.wav), "a workspace is required, use the option -W"),
                               (("--associate",), "a workspace is required, use the option -W"),
                               (("-W", "corpus", "-val", "13"), "an attribute is required")):
            with self.subTest(args=args):
                done = self.run_script(*args)
                self.assertEqual(2, done.returncode)
                self.assertIn(expected, done.stderr)
                self.assertNotIn("Traceback", done.stderr)
        self.assertFalse(os.path.exists(self.wkp_file("corpus")))
