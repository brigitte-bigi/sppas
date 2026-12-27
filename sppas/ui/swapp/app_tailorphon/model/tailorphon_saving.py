"""
:filename: sppas.ui.swapp.app_tailorphon.model.tailorphon_saving.py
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
from sppas.src.resources import sppasDictPron

from ...swapp_core.swappsg import swapp_settings

from ..types.tailorphon_existingfile import swappExistingFile

from .tailorphon_folder import swappModelFolder

# ---------------------------------------------------------------------------


class swappModelSaving:
    """The domain Saving and exporting: the treatments T30 to T32.

    The lexicon is the one sppasVocabulary saves.

    """

    def __init__(self, folder: swappModelFolder):
        """Create the domain Saving and exporting.

        :param folder: (swappModelFolder) The access to the folder of the session

        """
        self.__folder = folder

    # -----------------------------------------------------------------------

    def save(self) -> str:
        """Save the dictionary: in the file being edited, locally, or in a file to be downloaded, online.

        It is then the one of its file. The file it was imported from is never
        written: save_as() gives the dictionary another one.

        :raises: IOError: The dictionary cannot be read, or cannot be written, or its file is the imported one
        :return: (str) Name of the written file, with its path

        """
        _state = self.__folder.read_state()
        if _state.is_imported() is True:
            raise sppasIOError(_state.get_filename())

        _dictionary = self.__folder.read_dictionary()
        _written = _state.get_filename()
        if swapp_settings.served_locally is True:
            swappModelSaving.__write(_dictionary, _written)
        else:
            with tempfile.TemporaryDirectory() as _made:
                _made_file = os.path.join(_made, os.path.basename(_written))
                swappModelSaving.__write(_dictionary, _made_file)
                _written = self.__folder.put_file(_made_file)
        self.__folder.write_dictionary(_dictionary, _state.get_saved_in(_state.get_filename()))

        return _written

    # -----------------------------------------------------------------------

    def save_as(self, path: str, name: str) -> str:
        """Save an imported dictionary in a new file, which is then the one being edited.

        :param path: (str) The folder of the file
        :param name: (str) The name of the file, without its path
        :raises: swappExistingFile: This file already exists
        :raises: IOError: The dictionary cannot be read, or cannot be written
        :return: (str) Name of the written file, with its path

        """
        _filename = os.path.abspath(os.path.join(path, name))
        if os.path.exists(_filename) is True:
            raise swappExistingFile(name)

        _state = self.__folder.read_state()
        _dictionary = self.__folder.read_dictionary()
        swappModelSaving.__write(_dictionary, _filename)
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
        :raises: IOError: The dictionary cannot be written

        """
        if dictionary.save_as_ascii(filename) is False:
            raise sppasIOError(filename)
