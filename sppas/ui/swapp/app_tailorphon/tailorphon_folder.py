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
# and its code; its syllables, with the language whose rules were applied; its history; the last result, with the
# task which found it and what it was given.
DICTIONARY_NAME = "dictionary.dict"
STATE_NAME = "dictionary.json"
SYLLABLES_NAME = "syllables.json"
HISTORY_NAME = "history.json"
RESULT_NAME = "result.json"

# The extension of a dictionary while it is written, before it is put in the folder of the session.
WRITTEN_EXTENSION = ".part"

# ---------------------------------------------------------------------------


class swappModelFolder:
    """Read and write the files of the folder of the session.

    It is the only class of this application which reads and writes there:
    the dictionary, with sppasDictPron, its syllables, its history, its
    rules and the last result. There is one dictionary, and only one: the one
    of the page. A removal writes the dictionary and the history together, or
    neither.

    The folder is a deposit folder, and it is the only class of this
    application which calls the deposit API. The page transmits the name of
    the folder from one request to the next. A folder which is out of date
    holds nothing any more.

    It is made for one request. The dictionary is read once, when the request
    needs it, and kept until the response: once it is written, it is the one
    which was written.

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
        self.__dictionary = None

    # -----------------------------------------------------------------------

    def make(self) -> str:
        """Ask the deposit API for the folder of the session, when there is none yet.

        Another one is asked for when the folder is out of date.

        :raises: OSError: The folder cannot be made
        :return: (str) The name of the folder, without its path, empty when every deposit folder is taken

        """
        if self.__space.is_in_duration(self.__folder) is False:
            self.__folder, _when = self.__space.ask_for_deposit_folder()
            self.__dictionary = None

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
        """Return the dictionary of the page, which is read once.

        :raises: IOError: The dictionary cannot be read
        :return: (sppasDictPron)

        """
        if self.__dictionary is None:
            self.__dictionary = sppasDictPron(self.__get_filename(DICTIONARY_NAME), nodump=True)

        return self.__dictionary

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
        there is put back, and it is the one which is read next.

        :param dictionary: (sppasDictPron) The dictionary
        :param filename: (str) The file it was read from or saved in, with its path
        :param saved: (bool) True if the dictionary is the one of that file
        :param language: (str) The language it is written for: the code of one of SPPAS, empty for a new one
        :param code: (str) The code of a new language, empty for one of SPPAS
        :raises: IOError: The dictionary cannot be written

        """
        self.__dictionary = None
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
        self.__dictionary = dictionary

    # -----------------------------------------------------------------------

    def clear(self) -> None:
        """Take out of the folder what belongs to the dictionary another one took the place of.

        They are its syllables, its history and the last result.

        :raises: IOError: They cannot be taken out

        """
        for _name in (SYLLABLES_NAME, HISTORY_NAME, RESULT_NAME):
            self.__space.remove(self.__folder, _name)
            if len(self.__space.path_of(self.__folder, _name)) > 0:
                raise sppasIOError(_name)

    # -----------------------------------------------------------------------

    def put_file(self, filename: str) -> str:
        """Put a file made for the user in the folder of the session, under its name.

        :param filename: (str) Name of the file, with its path
        :raises: IOError: It cannot be read or put, or its name is the one of a file of the session
        :return: (str) Name of the file in the folder of the session, with its path

        """
        _name = os.path.basename(filename)
        if _name in (DICTIONARY_NAME, STATE_NAME, SYLLABLES_NAME, HISTORY_NAME, RESULT_NAME):
            raise sppasIOError(_name)

        with open(filename, "rb") as fd:
            self.__put(_name, fd.read())

        return self.__get_filename(_name)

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
        """Write the syllables, for the whole dictionary, or not at all.

        :param syllables: (dict) The boundaries of the syllables of each pronunciation of each entry
        :param language: (str) The language whose rules were applied
        :raises: IOError: The syllables cannot be written

        """
        _data = json.dumps({"language": language, "syllables": syllables}, ensure_ascii=False, separators=(",", ":"))
        self.__put(SYLLABLES_NAME, _data.encode(sg.__encoding__))

    # -----------------------------------------------------------------------

    def read_history(self) -> list:
        """Read the removed tokens of the history.

        :raises: IOError: They cannot be read
        :return: (list of tuple) A token, and the list of its pronunciations before the removal, in their rank

        """
        if len(self.__space.path_of(self.__folder, HISTORY_NAME)) == 0:
            return list()

        with open(self.__get_filename(HISTORY_NAME), "r", encoding=sg.__encoding__) as fd:
            _data = json.load(fd)

        _removed = list()
        for _token, _pronunciations in _data:
            _removed.append((_token, _pronunciations))

        return _removed

    # -----------------------------------------------------------------------

    def write_removal(self, dictionary: sppasDictPron, history) -> None:
        """Write the dictionary and the history: both, or neither.

        The dictionary is no more the one of its file.

        :param dictionary: (sppasDictPron) The dictionary
        :param history: (swappHistory) The history
        :raises: IOError: One of them cannot be written

        """
        self.__dictionary = None
        _filename, _saved, _language, _code = self.read_state()
        _former = self.read_history()

        self.__put_history(history.get_removed())
        try:
            self.write_dictionary(dictionary, _filename, False, _language, _code)
        except OSError:
            self.__put_history(_former)
            raise

    # -----------------------------------------------------------------------

    def read_result(self) -> tuple:
        """Read the last result.

        :raises: IOError: It cannot be read
        :return: (tuple) The task which found it (str), what this task was given (dict), and what it found (list, or
            dict when it was only counted), all of them empty when there is none

        """
        if len(self.__space.path_of(self.__folder, RESULT_NAME)) == 0:
            return "", dict(), list()

        with open(self.__get_filename(RESULT_NAME), "r", encoding=sg.__encoding__) as fd:
            _data = json.load(fd)

        return _data["task"], _data["given"], _data["found"]

    # -----------------------------------------------------------------------

    def write_result(self, task: str, given: dict, found: list | dict) -> None:
        """Write what a task found, whole, or not at all, in place of the last result.

        :param task: (str) The task
        :param given: (dict) What the task was given
        :param found: (list|dict) What the task found, or how many when it was only counted
        :raises: IOError: The result cannot be written

        """
        _data = json.dumps({"task": task, "given": given, "found": found}, ensure_ascii=False, separators=(",", ":"))
        self.__put(RESULT_NAME, _data.encode(sg.__encoding__))

    # -----------------------------------------------------------------------

    def accepts_size(self, size: int) -> bool:
        """Return True if the deposit API accepts a file of a size.

        Locally, the size of a file has no limit.

        :param size: (int) The size of the file, in bytes
        :return: (bool)

        """
        _file_size, _volume, _folders = self.__space.what_is_accepted()

        return size <= _file_size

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

    def __put_history(self, removed: list) -> None:
        """Put the removed tokens of the history in the folder of the session.

        :param removed: (list of tuple) A token, and the list of its pronunciations before the removal, in their rank
        :raises: IOError: They cannot be written

        """
        _data = json.dumps(removed, ensure_ascii=False, separators=(",", ":"))
        self.__put(HISTORY_NAME, _data.encode(sg.__encoding__))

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
