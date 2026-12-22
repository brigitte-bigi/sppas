"""
:filename: sppas.ui.swapp.swapp_base.swapp_provision.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The access of any app to the provision of files.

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

from sppas.core.coreutils import sppasTypeError

from ..services.files import swappFilesManager

# ---------------------------------------------------------------------------


class swappBaseProvision:
    """The access of an app to the provision of files.

    It is given the manager of that service, which the response holds. The
    only class of an app which calls that service derives from it: it reads
    the files the service hands, says what it takes and gives back while
    they are treated, gives back what the app produced and the address it is
    reached at, and says when it has finished.

    """

    def __init__(self, manager: swappFilesManager):
        """Create the access to the provision of files.

        :param manager: (swappFilesManager) What the response holds of that service
        :raises: sppasTypeError: The given manager is not a swappFilesManager

        """
        if isinstance(manager, swappFilesManager) is False:
            raise sppasTypeError(manager, "swappFilesManager")

        self.__manager = manager

    # -----------------------------------------------------------------------

    def files_for_app(self):
        """Return the workspace holding the files to be treated.

        :return: (sppasWorkspace) Can hold no file at all

        """
        return self.__manager.files_for_app()

    # -----------------------------------------------------------------------

    def ask_for_one_file(self) -> None:
        """Ask the person for one file, in place of the one given before.

        Where the files stand already, it is handed once this returns, if she
        chose one. Where they have to be brought, the container of the service
        is the control which chooses it, and it is handed in the request which
        carries its content. Nothing is asked for in a declared workspace.

        """
        self.__manager.consumes({"task": "one_file"})

    # -----------------------------------------------------------------------

    def get_batch(self):
        """Return the workspace holding the files to be treated.

        :return: (sppasWorkspace) Can hold no file at all

        """
        return self.files_for_app()

    # -----------------------------------------------------------------------

    def lock(self, filenames: list) -> int:
        """Say the files are taken, to be treated.

        :param filenames: (list of str) Names of the files, with their path
        :return: (int) Number of locked files

        """
        return self.__manager.lock(filenames)

    # -----------------------------------------------------------------------

    def release(self, filenames: list) -> int:
        """Say the files are given back.

        :param filenames: (list of str) Names of the files, with their path
        :return: (int) Number of released files

        """
        return self.__manager.release(filenames)

    # -----------------------------------------------------------------------

    def produced(self, workspace) -> dict:
        """Give back the workspace which was handed, holding what was produced.

        :param workspace: (sppasWorkspace) The workspace, with the files written in it
        :return: (dict) Names of the produced files, with their path, by root

        """
        return self.__manager.produced(workspace)

    # -----------------------------------------------------------------------

    def get_address(self, filename: str) -> str:
        """Return the address a produced file is reached at.

        Empty where the person reads SPPAS on the machine the files stand
        on: she reaches what was produced where it was written.

        :param filename: (str) Name of the produced file, with its path
        :return: (str) Empty when the file is reached at no address

        """
        return self.__manager.address_of(filename)

    # -----------------------------------------------------------------------

    def get_address_of_all(self, filenames: list) -> str:
        """Return the address of one archive holding the produced files.

        :param filenames: (list of str) Names of the files, with their path
        :return: (str) Empty when no archive is to be made

        """
        return self.__manager.address_of_all(filenames)

    # -----------------------------------------------------------------------

    def finished(self) -> None:
        """Say the files have been treated."""
        self.__manager.consumes({"task": "finished"})
