"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_record.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What one request of the Tailorphon application holds.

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

from ..swapp_base.swapp_process import PROCESS_FIELD

# ---------------------------------------------------------------------------

# The task of the action to import a dictionary, which the menu holds.
TASK_IMPORT = "import"

# The task of the action to open a dictionary, which the menu holds.
TASK_OPEN = "open"

# The task of the action to create a dictionary, which the menu holds.
TASK_CREATE = "create"

# The task of the action to export the dictionary, which the menu holds.
TASK_EXPORT = "export"

# The task of the button of the action to open a dictionary, once its language is chosen.
TASK_TAILOR = "tailor"

# The fields of the page: whether a dictionary is open, the folder of the session, and the language of
# the dictionary to open.
FIELD_DICTIONARY = "tailorphon_dictionary"
FIELD_DEPOSIT_FOLDER = "tailorphon_deposit_folder"
FIELD_OPEN_LANGUAGE = "tailorphon_open_language"

# What the field of the dictionary holds when one is open.
DICTIONARY_OPEN = "open"

# ---------------------------------------------------------------------------


class swappTailorphonRecord:
    """What one request holds, and what is to be shown.

    It holds the task, what it carries, whether a dictionary is open, the
    name of the folder of the session, the name of the process while a
    dictionary is loading, and what is to be shown, among it the actions that
    are relevant. It is rebuilt at each request from what the page
    transmitted, and held by nobody between two. It is the only class which
    knows what the page transmits.

    """

    def __init__(self):
        """Create a record with nothing in it."""
        self.__open = False
        self.__deposit_folder = ""
        self.__task = ""
        self.__language = ""
        self.__process = ""
        self.__to_be_shown = dict()

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in the record with what a page sent.

        The task is the value of event_bake; it is empty when there is none.

        :param data: (dict) What a page sent
        :raises: sppasTypeError: The given data is not a dictionary

        """
        if isinstance(data, dict) is False:
            raise sppasTypeError(data, "dict")

        self.__task = swappTailorphonRecord.__get_entry(data, "event_bake")
        self.__open = swappTailorphonRecord.__get_entry(data, FIELD_DICTIONARY) == DICTIONARY_OPEN
        self.__deposit_folder = swappTailorphonRecord.__get_entry(data, FIELD_DEPOSIT_FOLDER)
        self.__language = swappTailorphonRecord.__get_entry(data, FIELD_OPEN_LANGUAGE)
        self.__process = swappTailorphonRecord.__get_entry(data, PROCESS_FIELD)

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return what the page is to transmit at the next request.

        :return: (dict) One entry per name of field, each of them a string

        """
        _data = dict()
        if self.__open is True:
            _data[FIELD_DICTIONARY] = DICTIONARY_OPEN
        if len(self.__deposit_folder) > 0:
            _data[FIELD_DEPOSIT_FOLDER] = self.__deposit_folder
        if len(self.__process) > 0:
            _data[PROCESS_FIELD] = self.__process

        return _data

    # -----------------------------------------------------------------------

    def show(self, key: str, value) -> None:
        """Put one thing to be shown in the record.

        :param key: (str) What it is
        :param value: What is to be shown

        """
        self.__to_be_shown[key] = value

    # -----------------------------------------------------------------------

    def get_to_be_shown(self) -> dict:
        """Return what is to be shown (dict)."""
        return self.__to_be_shown

    # -----------------------------------------------------------------------

    def get_task(self) -> str:
        """Return the task the request asks for, empty if none (str)."""
        return self.__task

    # -----------------------------------------------------------------------

    def is_open(self) -> bool:
        """Return True if a dictionary is open, or is loading (bool)."""
        return self.__open

    # -----------------------------------------------------------------------

    def set_open(self, is_open: bool) -> None:
        """Set whether a dictionary is open.

        :param is_open: (bool) True if a dictionary is open, or is loading

        """
        self.__open = is_open

    # -----------------------------------------------------------------------

    def get_deposit_folder(self) -> str:
        """Return the name of the folder of the session, empty if none (str)."""
        return self.__deposit_folder

    # -----------------------------------------------------------------------

    def set_deposit_folder(self, folder: str) -> None:
        """Set the name of the folder of the session.

        :param folder: (str) The name of the folder, without its path

        """
        self.__deposit_folder = folder

    # -----------------------------------------------------------------------

    def get_language(self) -> str:
        """Return the language of the dictionary to open, empty if none (str)."""
        return self.__language

    # -----------------------------------------------------------------------

    def get_process(self) -> str:
        """Return the name of the process of the loading, empty if none (str)."""
        return self.__process

    # -----------------------------------------------------------------------

    def set_process(self, process: str) -> None:
        """Set the name of the process of the loading.

        :param process: (str) The name of the process, empty if none

        """
        self.__process = process

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __get_entry(data: dict, name: str) -> str:
        """Return what a page sent under the given name.

        :param data: (dict) What a page sent
        :param name: (str) Name of the field
        :return: (str) Empty if the entry is absent or is not a string

        """
        _value = data.get(name, "")
        if isinstance(_value, str) is False:
            return ""

        return _value
