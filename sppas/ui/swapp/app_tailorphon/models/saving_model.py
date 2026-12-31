"""
:filename: sppas.ui.swapp.app_tailorphon.models.saving_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Saving and exporting of the Tailorphon application.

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

from __future__ import annotations
import os
import tempfile

from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasTypeError
from sppas.src.resources import sppasDictPron

from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_exc import swappRefusedFile

from .folder_model import swappFolderModel

# ---------------------------------------------------------------------------


class swappSavingModel:
    """Save the dictionary for the user.

    The changes of the user are in the folder of the session: this class writes
    them in the file of the dictionary. Locally, it is written directly in this
    file. Online, the server has no access to the files of the user: the file is
    made in the folder of the session, to be downloaded.

    The file of an imported dictionary is never written, so that the original of
    the user is not altered: save_as() saves it in a new file, which is then the
    one of the dictionary.

    """

    def __init__(self, folder: swappFolderModel):
        """Create the domain Saving and exporting.

        :param folder: (swappFolderModel) The access to the folder of the session
        :raises: sppasTypeError: The given folder is not a swappFolderModel

        """
        if isinstance(folder, swappFolderModel) is False:
            raise sppasTypeError(folder, "swappFolderModel")

        self.__folder = folder

    # -----------------------------------------------------------------------

    @staticmethod
    def test_file(path: str, name: str) -> None:
        """Raise an exception if nothing can be written in the file the user gives.

        Online, the file is downloaded: only its name is given, and no file of
        the user is replaced.

        :param path: (str) The folder of the file, which is not used online
        :param name: (str) The name of the file, without its path
        :raises: swappRefusedAction: The name or the path is wrong
        :raises: swappRefusedFile: Locally, this file already exists

        """
        # The name must not have a path in it: the file would be written in another folder.
        if name in ("", os.curdir, os.pardir) or os.path.basename(name) != name:
            raise swappRefusedAction("wrong_file_name")

        if swapp_settings.served_locally is False:
            return

        if os.path.isdir(path) is False:
            raise swappRefusedAction("no_path")

        if os.path.exists(os.path.join(path, name)) is True:
            raise swappRefusedFile("file_exists", name)

    # -----------------------------------------------------------------------

    def write_file(self, dictionary: sppasDictPron, filename: str) -> str:
        """Write a dictionary for the user, in the HTK-ASCII format.

        Locally, it is written in the given file. Online, it is put in the folder
        of the session under the name of this file, to be downloaded.

        :param dictionary: (sppasDictPron) The dictionary
        :param filename: (str) Name of the file, with its path, which is not used online
        :raises: sppasTypeError: The given dictionary is not a sppasDictPron
        :raises: swappTooLargeFile: Online, the file is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be written
        :return: (str) Name of the written file, with its path

        """
        if isinstance(dictionary, sppasDictPron) is False:
            raise sppasTypeError(dictionary, "sppasDictPron")

        if swapp_settings.served_locally is True:
            swappSavingModel.__write(dictionary, filename)
            return filename

        # The file is made under its own name, then it is put in the folder of the session.
        with tempfile.TemporaryDirectory() as _made:
            _made_file = os.path.join(_made, os.path.basename(filename))
            swappSavingModel.__write(dictionary, _made_file)

            return self.__folder.put_file(_made_file)

    # -----------------------------------------------------------------------

    def save(self) -> str:
        """Save the dictionary: in the file being edited, locally, or in a file to be downloaded, online.

        It is then the one of its file. The file it was imported from is never
        written: save_as() gives the dictionary another one.

        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read, or cannot be written, or its file is the imported one
        :return: (str) Name of the written file, with its path

        """
        _state = self.__folder.read_state()
        if _state.is_imported() is True:
            raise sppasIOError(_state.get_filename())

        _dictionary = self.__folder.read_dictionary()
        _written = self.write_file(_dictionary, _state.get_filename())

        # The state is written again: the dictionary has no longer unsaved changes.
        _saved = _state.get_saved_in(_state.get_filename())
        self.__folder.write_dictionary(_dictionary, _saved)

        return _written

    # -----------------------------------------------------------------------

    def save_as(self, path: str, name: str) -> str:
        """Save an imported dictionary in a new file, which is then the one being edited.

        :param path: (str) The folder of the file
        :param name: (str) The name of the file, without its path
        :raises: swappRefusedAction: The name or the path is wrong
        :raises: swappRefusedFile: This file already exists
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The dictionary cannot be read, or cannot be written
        :return: (str) Name of the written file, with its path

        """
        swappSavingModel.test_file(path, name)

        _filename = os.path.abspath(os.path.join(path, name))
        _state = self.__folder.read_state()
        _dictionary = self.__folder.read_dictionary()
        self.write_file(_dictionary, _filename)

        # From now on, the dictionary is the one of the new file, and save() writes in it.
        self.__folder.write_dictionary(_dictionary, _state.get_saved_in(_filename))

        return _filename

    # -----------------------------------------------------------------------

    def create_lexicon(self) -> None:
        """Create the lexicon.

        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __write(dictionary: sppasDictPron, filename: str) -> None:
        """Write a dictionary in a file, in the HTK-ASCII format, whole, or not at all.

        :param dictionary: (sppasDictPron) The dictionary
        :param filename: (str) Name of the file, with its path
        :raises: sppasIOError: The dictionary cannot be written

        """
        if dictionary.save_as_ascii(filename) is False:
            raise sppasIOError(filename)
