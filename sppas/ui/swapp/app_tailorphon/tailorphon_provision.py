"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_provision.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The access of the Tailorphon application to the provision of files.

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

from sppas.core.config import cfg
from sppas.src.wkps import sppasWorkspace

from ..services.files import swappFilesManager
from ..services.files import swappWorkspaceFiles
from ..swapp_base.swapp_provision import swappBaseProvision

# ---------------------------------------------------------------------------


class swappModelProvision(swappBaseProvision):
    """Call the provision of files: the files it hands, and what comes back.

    It is given the manager of that service, which the response builds, and
    it is the only class of this application which calls it. It gives it the
    folder of the session, reads the files it hands, and gives back what
    Tailorphon produces.

    """

    def __init__(self, manager: swappFilesManager):
        """Create the access to the provision of files.

        :param manager: (swappFilesManager) What the response holds of that service
        :raises: sppasTypeError: The given manager is not a swappFilesManager

        """
        super(swappModelProvision, self).__init__(manager)
        self.__manager = manager

    # -----------------------------------------------------------------------

    def set_deposit_folder(self, folder: str) -> None:
        """Give the folder of the session: what the user sends stands there too.

        Locally, the files the user chooses stay where they are, and the
        provision of files does not use it.

        :param folder: (str) The name of the folder, without its path
        :raises: sppasTypeError: The given folder is not a string

        """
        self.__manager.set_deposit_folder(folder)

    # -----------------------------------------------------------------------

    @staticmethod
    def has_file_chooser() -> bool:
        """Return True if the user can choose a file in a window of this machine.

        Without this window, the user sends the file with the section of the
        files.

        :return: (bool)

        """
        return cfg.feature_installed("tkinter")

    # -----------------------------------------------------------------------

    def get_given_files(self) -> list:
        """Return the files the user gave.

        :return: (list of str) Names of the files, with their path

        """
        _names = list()
        for _file in swappWorkspaceFiles.known_files(self.files_for_app()):
            _names.append(_file.get_id())

        return _names

    # -----------------------------------------------------------------------

    def give_back(self, filename: str) -> None:
        """Give back a file Tailorphon wrote for the user.

        :param filename: (str) Name of the file, with its path
        :raises: OSError: The file cannot be read

        """
        _produced = sppasWorkspace()
        _produced.add_file(filename)
        self.produced(_produced)
