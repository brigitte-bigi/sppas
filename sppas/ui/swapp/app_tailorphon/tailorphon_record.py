"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_record.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What a request of the Tailorphon application holds.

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

from sppas.core.coreutils import sppasTypeError

from ..services.process import PROCESS_FIELD

from .types.tailorphon_actions import swappActions
from .types.tailorphon_answers import swappAnswers
from .types.tailorphon_created import swappCreatedSources
from .types.tailorphon_criteria import swappCriteria
from .types.tailorphon_criterion import swappCriterion
from .types.tailorphon_events import swappEvents
from .types.tailorphon_fields import swappFields
from .types.tailorphon_languagechoices import swappLanguageChoices
from .types.tailorphon_origin import swappDictionaryOrigin
from .types.tailorphon_shown import swappShown
from .types.tailorphon_tasks import swappTasks
from .types.tailorphon_thresholds import swappThresholds

# ---------------------------------------------------------------------------


class swappTailorphonRecord:
    """What one request holds, and what is to be shown.

    It holds the task, what it carries, the answer to the question it asked,
    whether a dictionary is open, the name of the folder of the session, the
    name of the process while a long one goes, the task which gave what the
    table shows, and what is to be shown. It is rebuilt at each request from
    what the page transmitted, and held by nobody between two.
    It is the only class which knows what the page transmits.

    """

    # What the field of the dictionary holds when one is open.
    __OPEN = "open"

    def __init__(self):
        """Create a record with nothing in it."""
        self.__data = dict()
        self.__open = False
        self.__deposit_folder = ""
        self.__shown_task = ""
        self.__process = ""
        self.__task = ""
        self.__logic_bool = swappCriteria.ALL
        self.__origin = swappDictionaryOrigin()
        self.__to_be_shown = swappShown()

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in the record with what a page sent.

        The task is the value of event_bake, or the one of event_name when
        the action leaves the page the same; it is empty when there is none.
        When the user answered a question, it is the task which asked it, with
        what this task carried.

        :param data: (dict) What a page sent
        :raises: sppasTypeError: The given data is not a dictionary

        """
        if isinstance(data, dict) is False:
            raise sppasTypeError(data, "dict")

        self.__data = dict(data)
        self.__open = self.__get(swappFields.DICTIONARY) == swappTailorphonRecord.__OPEN
        self.__deposit_folder = self.__get(swappFields.DEPOSIT_FOLDER)
        self.__shown_task = self.__get(swappFields.SHOWN_TASK)
        self.__process = self.__get(PROCESS_FIELD)
        self.__logic_bool = swappCriteria.ALL

        if len(self.get_answer()) > 0:
            self.__task = self.__get(swappFields.ASKING_TASK)
            self.__origin = self.__parse_carried_origin()
            return

        self.__task = self.__get(swappEvents.PAGE)
        if len(self.__task) == 0:
            self.__task = self.__get(swappEvents.CHANGE)
        _action = swappActions().get_action_of_any(self.__task)
        if len(_action) > 0:
            self.__task = _action
            self.__logic_bool = swappCriteria.ANY
        self.__origin = self.__parse_origin()

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return what the page is to transmit at the next request.

        When the page asks a question, the task which asks it and what this
        task carried are given too.

        :return: (dict) One entry per name of field, each of them a string

        """
        _data = self.serialize_page()
        if len(self.__process) > 0:
            _data[PROCESS_FIELD] = self.__process
        if self.__to_be_shown.has(swappShown.QUESTION) is True:
            _data.update(self.serialize_question())

        return _data

    # -----------------------------------------------------------------------

    def serialize_page(self) -> dict:
        """Return what the page transmits, whatever its dialogs.

        :return: (dict) One entry per name of field, each of them a string

        """
        _data = dict()
        if self.__open is True:
            _data[swappFields.DICTIONARY] = swappTailorphonRecord.__OPEN
        if len(self.__deposit_folder) > 0:
            _data[swappFields.DEPOSIT_FOLDER] = self.__deposit_folder
        if len(self.__shown_task) > 0:
            _data[swappFields.SHOWN_TASK] = self.__shown_task

        return _data

    # -----------------------------------------------------------------------

    def serialize_question(self) -> dict:
        """Return what the dialog of a question transmits: the task which asks it, and what this task carried.

        :return: (dict) One entry per name of field, each of them a string

        """
        _data = {swappFields.ASKING_TASK: self.__task, swappFields.CARRIED_LANGUAGE: self.__origin.get_language()}
        if self.__origin.is_new_language() is True:
            _data[swappFields.CARRIED_CODE] = self.__origin.get_code()
        if len(self.__origin.get_source()) > 0:
            _data[swappFields.CARRIED_SOURCE] = self.__origin.get_source()

        return _data

    # -----------------------------------------------------------------------

    def serialize_written_file(self, name: str) -> dict:
        """Return what the page sends to be asked for whole, once a file was written for the user.

        :param name: (str) The name of the file, without its path
        :return: (dict) The task which wrote it, and its name, by name of field

        """
        return {swappEvents.PAGE: self.__task, swappFields.WRITTEN_FILE: name}

    # -----------------------------------------------------------------------

    def show(self, key: str, value) -> None:
        """Put one thing to be shown in the record.

        :param key: (str) What it is, one of swappShown
        :param value: What is to be shown, of the type of this key

        """
        self.__to_be_shown.set(key, value)

    # -----------------------------------------------------------------------

    def get_to_be_shown(self) -> swappShown:
        """Return what is to be shown (swappShown)."""
        return self.__to_be_shown

    # -----------------------------------------------------------------------

    def get_task(self) -> str:
        """Return the task the request asks for, empty if none (str)."""
        return self.__task

    # -----------------------------------------------------------------------

    def get_sent_task(self) -> str:
        """Return the task as the page sends it, empty if none.

        It is not the task itself when one of the criteria is enough.

        :return: (str)

        """
        if self.__logic_bool == swappCriteria.ANY:
            return swappActions().get_action(self.__task).get_any_task()

        return self.__task

    # -----------------------------------------------------------------------

    def get_answer(self) -> str:
        """Return the answer of the user, one of swappAnswers, empty when no question was asked (str)."""
        _answer = self.__get(swappFields.ANSWER)
        if _answer in swappAnswers():
            return _answer

        return ""

    # -----------------------------------------------------------------------

    def is_open(self) -> bool:
        """Return True if a dictionary is open (bool)."""
        return self.__open

    # -----------------------------------------------------------------------

    def set_open(self, is_open: bool) -> None:
        """Set whether a dictionary is open.

        :param is_open: (bool) True if a dictionary is open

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

    def get_process(self) -> str:
        """Return the name of the long process the page follows, empty if none (str)."""
        return self.__process

    # -----------------------------------------------------------------------

    def set_process(self, process: str) -> None:
        """Set the name of the long process the page follows.

        :param process: (str) The name of the process, empty if none

        """
        self.__process = process

    # -----------------------------------------------------------------------

    def get_shown_task(self) -> str:
        """Return the task which gave what the table shows, empty if it is the dictionary alone (str)."""
        return self.__shown_task

    # -----------------------------------------------------------------------

    def set_shown_task(self, task: str) -> None:
        """Set the task which gave what the table shows.

        :param task: (str) The task, empty if the table shows the dictionary alone

        """
        self.__shown_task = task

    # -----------------------------------------------------------------------

    def get_origin(self) -> swappDictionaryOrigin:
        """Return what the user says of the dictionary to open, to import or to create (swappDictionaryOrigin)."""
        return self.__origin

    # -----------------------------------------------------------------------

    def get_language(self) -> str:
        """Return the language the task carries.

        :return: (str) The code of a language of SPPAS, empty if none, or for a new one

        """
        return self.__origin.get_language()

    # -----------------------------------------------------------------------

    def get_code(self) -> str:
        """Return the code of the new language the task carries, empty if none (str)."""
        return self.__origin.get_code()

    # -----------------------------------------------------------------------

    def get_source(self) -> str:
        """Return what is imported, or what the dictionary to create is created from, empty if none (str)."""
        return self.__origin.get_source()

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token the task carries, empty if none (str)."""
        return self.__get(swappFields.TOKEN)

    # -----------------------------------------------------------------------

    def get_pronunciation(self) -> str:
        """Return the pronunciation the task carries, empty if none (str)."""
        return self.__get(swappFields.PRONUNCIATION)

    # -----------------------------------------------------------------------

    def get_new_pronunciation(self) -> str:
        """Return the new pronunciation the task carries, empty if none (str)."""
        return self.__get(swappFields.NEW_PRONUNCIATION)

    # -----------------------------------------------------------------------

    def get_pronunciations(self) -> list:
        """Return the pronunciations of the new token the task carries (list of str)."""
        _pronunciations = list()
        for _i in self.__get_numbers(swappFields.PRONUNCIATIONS):
            _pronunciations.append(self.__get(swappFields.of(swappFields.PRONUNCIATIONS, _i)))

        return _pronunciations

    # -----------------------------------------------------------------------

    def get_rank(self) -> int:
        """Return the rank of the token to restore, 0 if the task carries no integer (int)."""
        return self.__get_integer(swappFields.RANK)

    # -----------------------------------------------------------------------

    def get_n(self) -> int:
        """Return the n of a distribution, 0 if the task carries no integer (int)."""
        return self.__get_integer(swappFields.N)

    # -----------------------------------------------------------------------

    def get_unit(self) -> str:
        """Return the unit of a distribution, empty if none (str)."""
        return self.__get(swappFields.UNIT)

    # -----------------------------------------------------------------------

    def get_thresholds(self) -> swappThresholds:
        """Return the thresholds of the suspicious pronunciations, as the user wrote them (swappThresholds)."""
        _values = dict()
        for _name in swappThresholds():
            _values[_name] = self.__get(swappFields.of(swappFields.THRESHOLD, _name))

        return swappThresholds(_values)

    # -----------------------------------------------------------------------

    def get_criteria(self) -> swappCriteria:
        """Return the criteria the task carries (swappCriteria)."""
        _criteria = swappCriteria(self.__logic_bool)
        for _i in self.__get_numbers(swappFields.CRITERION_COLUMN):
            _criteria.append(swappCriterion(self.__get(swappFields.of(swappFields.CRITERION_COLUMN, _i)),
                                            self.__get(swappFields.of(swappFields.CRITERION_FUNCTION, _i)),
                                            self.__get(swappFields.of(swappFields.CRITERION_VALUE, _i)),
                                            swappFields.of(swappFields.CRITERION_NEGATED, _i) in self.__data))

        return _criteria

    # -----------------------------------------------------------------------

    def get_given(self) -> dict:
        """Return what the forms give to a search, as strings (dict)."""
        _given = {"token": self.get_token(), "n": str(self.get_n()), "unit": self.get_unit()}
        _given.update(self.get_thresholds().serialize())
        _given.update(self.get_criteria().serialize())

        return _given

    # -----------------------------------------------------------------------

    def get_result_task(self) -> str:
        """Return the task which found the result to save, empty if none (str)."""
        return self.__get(swappFields.RESULT_TASK)

    # -----------------------------------------------------------------------

    def get_result_given(self) -> dict:
        """Return what was given to the search whose result is to save, as strings (dict)."""
        _given = dict()
        _start = swappFields.of(swappFields.RESULT, "")
        for _name in self.__data:
            if _name.startswith(_start) is True:
                _given[_name.removeprefix(_start)] = self.__get(_name)

        return _given

    # -----------------------------------------------------------------------

    def get_path(self) -> str:
        """Return the path of the file the user gives, empty if none (str)."""
        if self.__task == swappTasks.SAVE_AS:
            return self.__get(swappFields.DICTIONARY_PATH).strip()
        if self.__task == swappTasks.SAVE_RESULT:
            return self.__get(swappFields.PATH).strip()

        return ""

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the file the user gives, empty if none (str)."""
        if self.__task == swappTasks.SAVE_AS:
            return self.__get(swappFields.DICTIONARY_NAME).strip()
        if self.__task == swappTasks.SAVE_RESULT:
            return self.__get(swappFields.NAME).strip()

        return ""

    # -----------------------------------------------------------------------

    def get_written_file(self) -> str:
        """Return the name of the file which was just written for the user, empty if none (str)."""
        return self.__get(swappFields.WRITTEN_FILE)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __parse_carried_origin(self) -> swappDictionaryOrigin:
        """Return what the task which asked a question carried (swappDictionaryOrigin)."""
        return swappDictionaryOrigin(self.__get(swappFields.CARRIED_SOURCE), self.__get(swappFields.CARRIED_LANGUAGE),
                                     self.__get(swappFields.CARRIED_CODE), swappFields.CARRIED_CODE in self.__data)

    # -----------------------------------------------------------------------

    def __parse_origin(self) -> swappDictionaryOrigin:
        """Return the language the task carries: one of SPPAS, or a new one with its code.

        The task to syllabify the dictionary carries the one whose rules are
        applied.

        :return: (swappDictionaryOrigin)

        """
        if self.__task == swappTasks.CREATE_DICTIONARY:
            return self.__parse_created_origin()
        if self.__task == swappTasks.TAILOR_FILE:
            return self.__parse_imported_origin()
        if self.__task == swappTasks.SYLLABIFY:
            return swappDictionaryOrigin(language=self.__get(swappFields.RULES_LANGUAGE))

        return swappDictionaryOrigin(language=self.__get(swappFields.OPEN_LANGUAGE))

    # -----------------------------------------------------------------------

    def __parse_created_origin(self) -> swappDictionaryOrigin:
        """Return what a dictionary is created from: it is always written for a new language.

        The spaces around the code of this language are left out. The language
        whose dictionary it is created from is read only when it is required.

        :return: (swappDictionaryOrigin)

        """
        _source = self.__get(swappFields.CREATE_CHOICE)
        _language = ""
        if _source == swappCreatedSources.LANGUAGE:
            _language = self.__get(swappFields.CREATE_LANGUAGE)

        return swappDictionaryOrigin(_source, _language, self.__get(swappFields.CREATE_CODE).strip(), True)

    # -----------------------------------------------------------------------

    def __parse_imported_origin(self) -> swappDictionaryOrigin:
        """Return what is imported, and the language it is written for: one of SPPAS, or a new one.

        The spaces around the code of a new one are left out.

        :return: (swappDictionaryOrigin)

        """
        _source = self.__get(swappFields.IMPORT_SOURCE)
        if self.__get(swappFields.IMPORT_CHOICE) == swappLanguageChoices.NEW:
            return swappDictionaryOrigin(_source, "", self.__get(swappFields.IMPORT_CODE).strip(), True)

        return swappDictionaryOrigin(_source, self.__get(swappFields.IMPORT_LANGUAGE))

    # -----------------------------------------------------------------------

    def __get(self, name: str) -> str:
        """Return what the page sent under a name.

        :param name: (str) Name of the field
        :return: (str) Empty if the entry is absent or is not a string

        """
        _value = self.__data.get(name, "")
        if isinstance(_value, str) is False:
            return ""

        return _value

    # -----------------------------------------------------------------------

    def __get_integer(self, name: str) -> int:
        """Return the integer the page sent under a name.

        :param name: (str) Name of the field
        :return: (int) 0 if it is not an integer

        """
        try:
            return int(self.__get(name))
        except ValueError:
            return 0

    # -----------------------------------------------------------------------

    def __get_numbers(self, name: str) -> range:
        """Return the numbers of a repeated field, from 1 to the first one the page did not send.

        :param name: (str) What the names of these fields have in common
        :return: (range)

        """
        _i = 1
        while swappFields.of(name, _i) in self.__data:
            _i += 1

        return range(1, _i)
