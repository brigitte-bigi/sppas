"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_folder.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The files of the folder of the session of the Tailorphon application.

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
import json
import logging
import os
import tempfile

from sppas.core.config import sg
from sppas.core.coreutils import sppasIOError
from sppas.core.coreutils import sppasTypeError
from sppas.src.resources import sppasDictPron

from ..services.deposit import swappDepositSpace

# ---------------------------------------------------------------------------

# The files of the folder of a session: the dictionary; the name of its file, whether it is saved, its language
# and its code; what is visible of it; its syllables, with the language whose rules were applied.
DICTIONARY_NAME = "dictionary.dict"
STATE_NAME = "dictionary.json"
VISIBLE_NAME = "visible.dict"
SYLLABLES_NAME = "syllables.json"

# The extension of a dictionary while it is written, before it is put in the folder of the session.
WRITTEN_EXTENSION = ".part"

# ---------------------------------------------------------------------------


class swappModelFolder:
    """Read and write the files of the folder of the session.

    It is the only class of this application which reads and writes there:
    the dictionary, with sppasDictPron, what is visible of it, its syllables,
    its history and its rules. A removal writes the dictionary and the
    history together, or neither.

    The folder is a deposit folder, and it is the only class of this
    application which calls the deposit API. The page transmits the name of
    the folder from one request to the next. A folder which is out of date
    holds nothing any more.

    """

    def __init__(self, folder: str):
        """Create the access to the folder of the session.

        :param folder: (str) The name of the folder, without its path, empty when there is none yet
        :raises: sppasTypeError: The given folder is not a string

        """
        if isinstance(folder, str) is False:
            raise sppasTypeError(folder, "str")

        self.__space = swappDepositSpace()
        self.__folder = folder

    # -----------------------------------------------------------------------

    def make(self) -> str:
        """Ask the deposit API for the folder of the session, when there is none yet.

        Another one is asked for when the folder is out of date.

        :raises: OSError: The folder cannot be made
        :return: (str) The name of the folder, without its path, empty when every deposit folder is taken

        """
        if self.__space.is_in_duration(self.__folder) is False:
            self.__folder, _when = self.__space.ask_for_deposit_folder()

        return self.__folder

    # -----------------------------------------------------------------------

    def has_dictionary(self) -> bool:
        """Return True if a dictionary stands in the folder of the session (bool)."""
        for _name in (DICTIONARY_NAME, STATE_NAME):
            if len(self.__space.path_of(self.__folder, _name)) == 0:
                return False

        return True

    # -----------------------------------------------------------------------

    def read_dictionary(self) -> sppasDictPron:
        """Read the whole dictionary.

        :raises: IOError: The dictionary cannot be read
        :return: (sppasDictPron)

        """
        return sppasDictPron(self.__get_filename(DICTIONARY_NAME), nodump=True)

    # -----------------------------------------------------------------------

    def read_visible(self) -> sppasDictPron:
        """Read what is visible of the dictionary.

        The whole dictionary is visible until a part of it has been written
        as what is visible.

        :raises: IOError: The dictionary cannot be read
        :return: (sppasDictPron)

        """
        if len(self.__space.path_of(self.__folder, VISIBLE_NAME)) == 0:
            return self.read_dictionary()

        return sppasDictPron(self.__get_filename(VISIBLE_NAME), nodump=True)

    # -----------------------------------------------------------------------

    def write_visible(self, dictionary: sppasDictPron) -> None:
        """Write what is visible of the dictionary, whole, or not at all.

        :param dictionary: (sppasDictPron) The visible entries, with the pronunciations the page shows
        :raises: IOError: What is visible cannot be written

        """
        self.__put(VISIBLE_NAME, swappModelFolder.__get_content(dictionary))

    # -----------------------------------------------------------------------

    def read_state(self) -> tuple:
        """Read what is written with the dictionary.

        :raises: IOError: It cannot be read
        :return: (tuple) The name of its file, with its path, True if the dictionary is the one of that file,
            the language it is written for, and its code

        """
        with open(self.__get_filename(STATE_NAME), "r", encoding=sg.__encoding__) as fd:
            _data = json.load(fd)

        return _data["filename"], _data["saved"], _data["language"], _data["code"]

    # -----------------------------------------------------------------------

    def write_dictionary(self, dictionary: sppasDictPron, filename: str, saved: bool, language: str,
                         code: str) -> None:
        """Write the dictionary, whole, or not at all.

        The name of its file, whether it is saved, its language and its code
        are written with it: when they cannot be, the dictionary which was
        there is put back.

        :param dictionary: (sppasDictPron) The dictionary
        :param filename: (str) The file it was read from or saved in, with its path
        :param saved: (bool) True if the dictionary is the one of that file
        :param language: (str) The language it is written for, empty if it is not known
        :param code: (str) The code the user gave it when they created it, empty otherwise
        :raises: IOError: The dictionary cannot be written

        """
        _state = json.dumps({"filename": filename, "saved": saved, "language": language, "code": code})
        _former = None
        if self.has_dictionary() is True:
            with open(self.__get_filename(DICTIONARY_NAME), "rb") as fd:
                _former = fd.read()

        self.__put(DICTIONARY_NAME, swappModelFolder.__get_content(dictionary))
        try:
            self.__put(STATE_NAME, _state.encode(sg.__encoding__))
        except OSError:
            if _former is not None:
                self.__put(DICTIONARY_NAME, _former)
            raise

    # -----------------------------------------------------------------------

    def read_syllables(self) -> tuple:
        """Read the syllables of the pronunciations, and the language whose rules were applied.

        :raises: IOError: They cannot be read
        :return: (tuple) The boundaries of the syllables of each pronunciation of each entry (dict), and the
            language, both empty when the dictionary is not syllabified

        """
        if len(self.__space.path_of(self.__folder, SYLLABLES_NAME)) == 0:
            return dict(), ""

        with open(self.__get_filename(SYLLABLES_NAME), "r", encoding=sg.__encoding__) as fd:
            _data = json.load(fd)

        return _data["syllables"], _data["language"]

    # -----------------------------------------------------------------------

    def write_syllables(self, syllables: dict, language: str) -> None:
        """Write the syllables, for all that is visible, or not at all.

        :param syllables: (dict) The boundaries of the syllables of each pronunciation of each entry
        :param language: (str) The language whose rules were applied
        :raises: IOError: The syllables cannot be written

        """
        _data = json.dumps({"language": language, "syllables": syllables}, ensure_ascii=False, separators=(",", ":"))
        self.__put(SYLLABLES_NAME, _data.encode(sg.__encoding__))

    # -----------------------------------------------------------------------

    def read_history(self) -> None:
        """Read the history.

        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def write_removal(self, dictionary, history) -> None:
        """Write the dictionary and the history: both, or neither.

        :param dictionary: (sppasDictPron) The dictionary
        :param history: The history
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def read_rules(self) -> None:
        """Read the phonological rules.

        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def write_rules(self, rules) -> None:
        """Write the phonological rules, whole, or not at all.

        :param rules: The phonological rules
        :raises: NotImplementedError

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __get_filename(self, name: str) -> str:
        """Return the name of a file of the folder of the session, with its path.

        :param name: (str) Name of the file
        :raises: IOError: The file is not there, or the folder is out of date
        :return: (str)

        """
        _filename = self.__space.path_of(self.__folder, name)
        if len(_filename) == 0:
            raise sppasIOError(name)

        return _filename

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_content(dictionary: sppasDictPron) -> bytes:
        """Return what the file of a dictionary holds.

        :param dictionary: (sppasDictPron) The dictionary
        :raises: IOError: The dictionary cannot be written
        :return: (bytes)

        """
        _handle, _written = tempfile.mkstemp(suffix=WRITTEN_EXTENSION)
        os.close(_handle)
        try:
            if dictionary.save_as_ascii(_written) is False:
                raise sppasIOError(DICTIONARY_NAME)
            with open(_written, "rb") as fd:
                return fd.read()
        finally:
            os.remove(_written)

    # -----------------------------------------------------------------------

    def __put(self, name: str, content: bytes) -> None:
        """Put a file in the folder of the session, in place of the one of that name.

        :param name: (str) Name of the file
        :param content: (bytes) What the file holds
        :raises: IOError: The deposit API refuses it, or it cannot be written

        """
        _stands, _why = self.__space.put(self.__folder, name, content, overwrite=True)
        if _stands is False:
            logging.error("The file {} is refused by the deposit: {}".format(name, _why))
            raise sppasIOError(name)
