# -*- coding: UTF-8 -*-
"""
:filename: tests.swapp.test_swapp_provision.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Unittests of the access of any app to the provision of files.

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

    The base of the only class of an app which calls the provision of files,
    against a manager of that service.

"""

import os
import shutil
import tempfile
import unittest
from unittest import mock

from whakerpy.htmlmaker import HTMLTree

from sppas.core.coreutils import sppasTypeError
from sppas.ui.swapp.services.files import swappFilesManager
from sppas.ui.swapp.swapp_base.swapp_provision import swappBaseProvision

# ---------------------------------------------------------------------------


class TestBaseProvision(unittest.TestCase):
    """The access of an app to the provision of files."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="test_swapp_provision_")
        self.manager = swappFilesManager(HTMLTree("test_swapp_provision").body_main.identifier)
        self.provision = swappBaseProvision(self.manager)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    # -----------------------------------------------------------------------

    @staticmethod
    def names_of(workspace) -> list:
        """Give the names of every file of a workspace, sorted.

        :param workspace: (sppasWorkspace) Workspace to be read
        :return: (list of str) Names of the files, with their path

        """
        names = list()
        for path in workspace.get_paths():
            for root in path:
                for one in root:
                    names.append(one.get_id())

        return sorted(names)

    # -----------------------------------------------------------------------

    def test_it_is_given_the_manager_of_the_provision(self):
        """Anything else is refused."""
        with self.assertRaises(sppasTypeError):
            swappBaseProvision("manager")

    # -----------------------------------------------------------------------

    def test_the_files_it_hands_and_what_comes_back(self):
        """No file is handed at first; a file given back is handed afterward."""
        workspace = self.provision.files_for_app()
        self.assertEqual(list(), TestBaseProvision.names_of(workspace))

        produced = os.path.join(self.root, "produced.dict")
        with open(produced, "w") as fd:
            fd.write("a a\n")
        workspace.add_file(produced)
        self.provision.produced(workspace)

        self.assertEqual([produced], TestBaseProvision.names_of(self.manager.files_for_app()))

    # -----------------------------------------------------------------------

    def test_one_file_is_asked_for(self):
        """The file the user chose in the window is handed."""
        chosen = os.path.join(self.root, "chosen.dict")
        with open(chosen, "w") as fd:
            fd.write("a a\n")

        with mock.patch("sppas.ui.swapp.services.files.files_chooser.FileChooserMixin") as window:
            window.return_value.ask_file.return_value = [chosen]
            manager = swappFilesManager(HTMLTree("test_swapp_provision").body_main.identifier)
            provision = swappBaseProvision(manager)
            provision.ask_for_one_file()
            window.return_value.ask_file.assert_called_once()
        self.assertEqual([chosen], TestBaseProvision.names_of(provision.files_for_app()))


if __name__ == "__main__":
    unittest.main()
