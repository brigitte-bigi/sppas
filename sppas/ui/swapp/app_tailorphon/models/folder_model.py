"""
:filename: sppas.ui.swapp.app_tailorphon.models.folder_model.py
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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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
from sppas.src.resources.resourcesexc import FileFormatError
from sppas.src.resources.resourcesexc import FileIOError
from sppas.src.resources.resourcesexc import FileUnicodeError

from sppas.ui.swapp.services.deposit import swappDepositSpace
from sppas.ui.swapp.services.deposit import swappSpaceAcceptance

from ..tailorphon_exc import swappTooLargeFile

from .dictionary_state import swappDictionaryState
from .history import swappHistory
from .result import swappResult
from .syllables import swappSyllables

# ---------------------------------------------------------------------------


class swappFolderModel:
    """Read and write the files of the session of the user.

    The server keeps nothing in memory between two requests: everything about the
    open dictionary is in the files of a folder. The page transmits the name of
    this folder at each request. These files are:

        - dictionary.dict: the entries of the dictionary;
        - dictionary.json: its state, see swappDictionaryState;
        - syllables.json: the syllables of its pronunciations;
        - history.json: what was removed, see swappHistory;
        - result.json: what the last search found, see swappResult;
        - tailorphon_process.txt: the name of the last long process, and nothing else;
        - the files made for the user to be downloaded, online.

    This class is the only one of the application which accesses this folder, and
    the only one which calls the deposit API. This one gives the folder, which
    holds nothing any more once it is out of date, and it limits the size of its
    files. The other models ask for a dictionary, a history or a result, and never
    for a file.

    Two files which depend on each other are both written, or none of them is: if
    the second one can't be written, the first one is put back as it was.

    An instance is made for each request. The dictionary is long to read: it is
    read once, when it is required, then kept for the rest of the request.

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

        # The names of the files of the session.
        self.__dictionary_name = "dictionary.dict"
        self.__state_name = "dictionary.json"
        self.__syllables_name = "syllables.json"
        self.__history_name = "history.json"
        self.__result_name = "result.json"
        self.__process_name = "tailorphon_process.txt"

    # -----------------------------------------------------------------------

    def make(self) -> str:
        """Ask the deposit API for the folder of the session, when there is none yet.

        Another one is asked for when the folder is out of date.

        :raises: OSError: The folder cannot be made
        :return: (str) The name of the folder, without its path, empty when every deposit folder is taken

        """
        if self.__space.is_in_duration(self.__folder) is False:
            # The dictionary which was read, if any, was the one of the former folder.
            self.__folder, _when = self.__space.ask_for_deposit_folder()
            self.__dictionary = None

        return self.__folder

    # -----------------------------------------------------------------------

    def find(self) -> str:
        """Find the folder of the session the user left, which is then the one of this instance.

        It is the last used one which holds the file of the last long process
        of Tailorphon: each dictionary is loaded by one of them. Online, the
        folders are the ones of several users: none is found.

        :raises: OSError: The folders cannot be read
        :return: (str) The name of the folder, without its path, empty when there is none

        """
        _folders = self.__space.deposit_folders_with(self.__process_name)
        if len(_folders) == 0:
            return ""

        self.__folder = _folders[0]
        self.__dictionary = None

        return self.__folder

    # -----------------------------------------------------------------------

    def has_dictionary(self) -> bool:
        """Return True if a dictionary stands in the folder of the session (bool)."""
        return self.__has(self.__dictionary_name) and self.__has(self.__state_name)

    # -----------------------------------------------------------------------

    def read_dictionary(self) -> sppasDictPron:
        """Return the dictionary of the page, which is read once.

        :raises: sppasIOError: The dictionary cannot be read
        :return: (sppasDictPron)

        """
        if self.__dictionary is None:
            _filename = self.__get_filename(self.__dictionary_name)

            try:
                # No binary copy of the dictionary is saved beside it: this one changes too often.
                self.__dictionary = sppasDictPron(_filename, nodump=True)
            except (FileFormatError, FileIOError, FileUnicodeError) as e:
                logging.error("The dictionary of the session can't be read: {}".format(e))
                raise sppasIOError(_filename)

        return self.__dictionary

    # -----------------------------------------------------------------------

    def read_state(self) -> swappDictionaryState:
        """Read what is written with the dictionary.

        :raises: sppasIOError: It cannot be read
        :return: (swappDictionaryState)

        """
        return self.__read(self.__state_name, swappDictionaryState.parse)

    # -----------------------------------------------------------------------

    def write_dictionary(self, dictionary: sppasDictPron, state: swappDictionaryState) -> None:
        """Write the dictionary and its state, whole, or not at all.

        When the state cannot be written, the dictionary which was there is
        put back, and it is the one which is read next.

        :param dictionary: (sppasDictPron) The dictionary
        :param state: (swappDictionaryState) What is known of it, beside its entries
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: One of them cannot be written

        """
        # The dictionary in memory is forgotten first: if writing fails, the next one to be read is the
        # one of the file.
        self.__dictionary = None

        # The former content is kept, to put it back if the state can't be written.
        _former = None

        if self.has_dictionary() is True:
            _former = swappFolderModel.__read_content(self.__get_filename(self.__dictionary_name))

        self.__put(self.__dictionary_name, self.__get_content(dictionary))

        try:
            self.__write(self.__state_name, state.serialize())
        except (sppasIOError, swappTooLargeFile):
            if _former is not None:
                self.__put(self.__dictionary_name, _former)

            raise

        # Both files are written: this dictionary has not to be read again.
        self.__dictionary = dictionary

    # -----------------------------------------------------------------------

    def clear(self) -> None:
        """Take out of the folder what belongs to the dictionary another one took the place of.

        They are its syllables, its history and the last result.

        :raises: sppasIOError: They cannot be taken out

        """
        for _name in (self.__syllables_name, self.__history_name, self.__result_name):
            self.__space.remove(self.__folder, _name)

            # The deposit API does not say whether the file was removed: a result of the former dictionary
            # must not be shown with the new one.
            if self.__has(_name) is True:
                raise sppasIOError(_name)

    # -----------------------------------------------------------------------

    def put_file(self, filename: str) -> str:
        """Put a file made for the user in the folder of the session, under its name.

        :param filename: (str) Name of the file, with its path
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: It cannot be read or put, or its name is the one of a file of the session
        :return: (str) Name of the file in the folder of the session, with its path

        """
        _name = os.path.basename(filename)

        # The user chooses the name of the file: it must not replace one of the files of the session.
        _session_names = (self.__dictionary_name, self.__state_name, self.__syllables_name,
                          self.__history_name, self.__result_name, self.__process_name)
        if _name in _session_names:
            raise sppasIOError(_name)

        self.__put(_name, swappFolderModel.__read_content(filename))

        return self.__get_filename(_name)

    # -----------------------------------------------------------------------

    def read_syllables(self) -> swappSyllables:
        """Read the syllables of the pronunciations.

        :raises: sppasIOError: They cannot be read
        :return: (swappSyllables) With none in it when the dictionary is not syllabified

        """
        if self.__has(self.__syllables_name) is False:
            return swappSyllables()

        return self.__read(self.__syllables_name, swappSyllables.parse)

    # -----------------------------------------------------------------------

    def write_syllables(self, syllables: swappSyllables) -> None:
        """Write the syllables, for the whole dictionary, or not at all.

        :param syllables: (swappSyllables) The syllables
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: They cannot be written

        """
        self.__write(self.__syllables_name, syllables.serialize())

    # -----------------------------------------------------------------------

    def read_history(self) -> swappHistory:
        """Read the history of the removals.

        :raises: sppasIOError: It cannot be read
        :return: (swappHistory) With no removed token in it when there is none

        """
        if self.__has(self.__history_name) is False:
            return swappHistory()

        return self.__read(self.__history_name, swappHistory.parse)

    # -----------------------------------------------------------------------

    def write_change(self, dictionary: sppasDictPron, syllables: swappSyllables) -> None:
        """Write the dictionary, which is no more the one of its file, and its syllables: both, or neither.

        The syllables of a dictionary which is not syllabified are not written.

        :param dictionary: (sppasDictPron) The dictionary
        :param syllables: (swappSyllables) Its syllables, with none in it when it is not syllabified
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: One of them cannot be written

        """
        # The given dictionary was already changed in memory: it must not be used if it can't be written.
        self.__dictionary = None

        _former = None
        if len(syllables.get_language()) > 0:
            _former = self.read_syllables()
            self.write_syllables(syllables)

        try:
            _state = self.read_state()
            self.write_dictionary(dictionary, _state.get_changed())
        except (sppasIOError, swappTooLargeFile):
            # The dictionary stays as it was: so do its syllables.
            if _former is not None:
                self.write_syllables(_former)

            raise

    # -----------------------------------------------------------------------

    def write_removal(self, dictionary: sppasDictPron, syllables: swappSyllables, history: swappHistory) -> None:
        """Write the dictionary, its syllables and the history: all of them, or none.

        The dictionary is no more the one of its file.

        :param dictionary: (sppasDictPron) The dictionary
        :param syllables: (swappSyllables) Its syllables, with none in it when it is not syllabified
        :param history: (swappHistory) The history
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: One of them cannot be written

        """
        # The given dictionary was already changed in memory: it must not be used if it can't be written.
        self.__dictionary = None
        _former = self.read_history()
        self.__write(self.__history_name, history.serialize())

        try:
            self.write_change(dictionary, syllables)
        except (sppasIOError, swappTooLargeFile):
            # The dictionary still has what was removed: the history has to say so.
            self.__write(self.__history_name, _former.serialize())
            raise

    # -----------------------------------------------------------------------

    def read_result(self) -> swappResult:
        """Read the last result.

        :raises: sppasIOError: It cannot be read
        :return: (swappResult) An empty one when there is none

        """
        if self.__has(self.__result_name) is False:
            return swappResult()

        return self.__read(self.__result_name, swappResult.parse)

    # -----------------------------------------------------------------------

    def write_result(self, result: swappResult) -> None:
        """Write what a search found, whole, or not at all, in place of the last result.

        :param result: (swappResult) What the search found
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: The result cannot be written

        """
        self.__write(self.__result_name, result.serialize())

    # -----------------------------------------------------------------------

    def read_process(self) -> str:
        """Read the name of the last long process.

        :raises: sppasIOError: It cannot be read
        :return: (str) Empty when there is none

        """
        if self.__has(self.__process_name) is False:
            return ""

        _content = swappFolderModel.__read_content(self.__get_filename(self.__process_name))

        try:
            return _content.decode(sg.__encoding__)
        except UnicodeDecodeError as e:
            logging.error("The name of the last process can't be read: {}".format(e))
            raise sppasIOError(self.__process_name)

    # -----------------------------------------------------------------------

    def write_process(self, process: str) -> None:
        """Write the name of the long process which is started, in place of the last one.

        :param process: (str) The name of the process
        :raises: swappTooLargeFile: The deposit API refuses it because of its size
        :raises: sppasIOError: It cannot be written

        """
        self.__put(self.__process_name, process.encode(sg.__encoding__))

    # -----------------------------------------------------------------------

    @staticmethod
    def accepts_size(size: int) -> bool:
        """Return True if the deposit API accepts a file of a size.

        Locally, the size of a file has no limit.

        :param size: (int) The size of the file, in bytes
        :return: (bool)

        """
        return swappSpaceAcceptance().accepts_size(size)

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

    def __has(self, name: str) -> bool:
        """Return True if a file stands in the folder of the session.

        :param name: (str) Name of the file
        :return: (bool)

        """
        return len(self.__space.path_of(self.__folder, name)) > 0

    # -----------------------------------------------------------------------

    def __get_filename(self, name: str) -> str:
        """Return the name of a file of the folder of the session, with its path.

        :param name: (str) Name of the file
        :raises: sppasIOError: The file is not there, or the folder is out of date
        :return: (str)

        """
        if self.__has(name) is False:
            raise sppasIOError(name)

        return self.__space.path_of(self.__folder, name)

    # -----------------------------------------------------------------------

    def __get_content(self, dictionary: sppasDictPron) -> bytes:
        """Return what the file of a dictionary holds.

        :param dictionary: (sppasDictPron) The dictionary
        :raises: sppasIOError: The dictionary cannot be written
        :return: (bytes)

        """
        # A sppasDictPron can only be written in a file, and the deposit API expects the content.
        try:
            with tempfile.TemporaryDirectory() as _made:
                _written = os.path.join(_made, self.__dictionary_name)
                if dictionary.save_as_ascii(_written) is False:
                    raise sppasIOError(self.__dictionary_name)

                return swappFolderModel.__read_content(_written)
        except OSError as e:
            logging.error("The content of the dictionary can't be written: {}".format(e))
            raise sppasIOError(self.__dictionary_name)

    # -----------------------------------------------------------------------

    @staticmethod
    def __read_content(filename: str) -> bytes:
        """Return what a file holds.

        :param filename: (str) Name of the file, with its path
        :raises: sppasIOError: It cannot be read
        :return: (bytes)

        """
        try:
            with open(filename, "rb") as fd:
                return fd.read()
        except OSError as e:
            logging.error("The file {} can't be read: {}".format(filename, e))
            raise sppasIOError(filename)

    # -----------------------------------------------------------------------

    def __read(self, name: str, parse):
        """Return the object which is written in a JSON file of the folder of the session.

        :param name: (str) Name of the file
        :param parse: (callable) The function which creates the object, from the data of the file
        :raises: sppasIOError: The file cannot be read, or its data are not the ones of such an object
        :return: What parse() returns

        """
        _filename = self.__get_filename(name)

        try:
            with open(_filename, "r", encoding=sg.__encoding__) as fd:
                return parse(json.load(fd))
        # The last three ones are raised when the content is not the expected one: it is not JSON, an entry
        # is missing, or a value is of a wrong type.
        except (OSError, ValueError, KeyError, TypeError) as e:
            logging.error("The file {} can't be read: {!r}".format(name, e))
            raise sppasIOError(_filename)

    # -----------------------------------------------------------------------

    def __write(self, name: str, data: dict | list) -> None:
        """Put data in a JSON file of the folder of the session, in place of the one of that name.

        :param name: (str) Name of the file
        :param data: (dict|list) What the file holds
        :raises: swappTooLargeFile: A file to write is larger than the server accepts
        :raises: sppasIOError: It cannot be written

        """
        # No space is written between the data: the size of a file is limited online.
        _content = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
        self.__put(name, _content.encode(sg.__encoding__))

    # -----------------------------------------------------------------------

    def __put(self, name: str, content: bytes) -> None:
        """Put a file in the folder of the session, in place of the one of that name.

        :param name: (str) Name of the file
        :param content: (bytes) What the file holds
        :raises: swappTooLargeFile: The file is larger than the deposit API accepts
        :raises: sppasIOError: The deposit API refuses it, or it cannot be written

        """
        try:
            _stands, _why = self.__space.put(self.__folder, name, content, overwrite=True)
        except OSError as e:
            logging.error("The file {} can't be written: {}".format(name, e))
            raise sppasIOError(name)

        if _stands is False:
            logging.error("The file {} is refused by the deposit: {}".format(name, _why))

            # The size is the only refusal the user can understand and do something about: it has its own
            # exception.
            if swappFolderModel.accepts_size(len(content)) is False:
                raise swappTooLargeFile()

            raise sppasIOError(name)
