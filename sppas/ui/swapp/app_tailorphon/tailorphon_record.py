"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_record.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What one request of Tailorphon holds, and what is to be shown.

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

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError

from sppas.ui.swapp.services.process import PROCESS_FIELD

from .models.action_names import action_names
from .models.actions import tailorphon_actions
from .models.criteria import swappCriteria
from .tailorphon_extras import tailorphon_extras

# ---------------------------------------------------------------------------


class swappTailorphonRecord:
    """What a request transmits, and what has to be shown in return.

    The server keeps nothing between two requests. The page then transmits everything
    which is required: the task to do, what the user gave to it, and the state of the
    session, which is whether a dictionary is open, the name of its folder, the name of
    the running process, and what the table shows. This class is the only one which knows
    the names of the fields of the page: the other ones only call its methods.

    The controllers then add what has to be shown, with set_extra(). The view and the main
    controller read these extras, by their name, which is one of tailorphon_extras:

        - relevant, asked: the tasks which are available, and the current one;
        - resources: what SPPAS and the computer provide to load a dictionary;
        - form, proposed: the action whose form is shown, and what its fields have;
        - pronunciations, state: the rows of the dictionary, its file and if it is saved;
        - rows: the rows of the only token which was changed;
        - removed: the tokens which were removed together;
        - result: what a search found;
        - question: what is asked before something is replaced, or before tokens are removed;
        - written: the file which was written for the user;
        - error, failure: the refusal of an action, and the text of a failed process;
        - progress: the long process which is running.

    """

    def __init__(self):
        """Create a record with nothing in it."""
        self.__data = dict()
        self.__open = False
        self.__deposit_folder = ""
        self.__shown_task = ""
        self.__process = ""
        self.__task = ""
        self.__logic_bool = "and"
        self.__source = ""
        self.__language = ""
        self.__second_language = ""
        self.__code = None

        # The parts of the page which are always there need these two ones.
        self.__extras = {tailorphon_extras.relevant: list(), tailorphon_extras.asked: ""}

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in a new record with what a page sent.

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
        self.set_open(self.__get("tailorphon_dictionary") == "open")
        self.set_deposit_folder(self.__get("tailorphon_deposit_folder"))
        self.set_process(self.__get(PROCESS_FIELD))

        # The page only transmits the task of an action: anything else is the same as none.
        _shown_task = self.__get("tailorphon_shown_task")
        if tailorphon_actions.has(_shown_task) is False:
            _shown_task = ""

        self.set_shown_task(_shown_task)

        # The user answered a question: the task is not the one of the clicked button, but the one which
        # asked the question.
        if self.get_answer() is not None:
            self.__task = self.__get("tailorphon_asking_task")
            self.__parse_carried()

            return

        self.__task = self.__get("event_bake")
        if len(self.__task) == 0:
            self.__task = self.__get("event_name")

        # Two buttons do the same search: they only differ in the way the criteria are combined.
        if tailorphon_actions.has(self.__task) is True:
            _action = tailorphon_actions.get(self.__task)
            if action_names.criteria in _action.get_given() and self.__task == _action.get_other_task():
                self.__task = _action.get_name()
                self.__logic_bool = "or"

        self.__parse_language()

    # -----------------------------------------------------------------------
    # What the page is to transmit
    # -----------------------------------------------------------------------

    def serialize_page(self) -> dict:
        """Return what the page transmits, whatever its dialogs.

        :return: (dict) One entry per name of field, each of them a string

        """
        _data = dict()

        if self.__open is True:
            _data["tailorphon_dictionary"] = "open"

        if len(self.__deposit_folder) > 0:
            _data["tailorphon_deposit_folder"] = self.__deposit_folder

        if len(self.__shown_task) > 0:
            _data["tailorphon_shown_task"] = self.__shown_task

        return _data

    # -----------------------------------------------------------------------

    def serialize_question(self) -> dict:
        """Return what the dialog of a question transmits: the task the answer is for, and what it carries.

        It is the task which asks the question, except for the removal of the
        tokens which were found.

        :return: (dict) One entry per name of field, each of them a string

        """
        _data = {"tailorphon_asking_task": self.__task, "tailorphon_carried_language": self.__language}

        if self.__code is not None:
            _data["tailorphon_carried_code"] = self.__code

        if len(self.__source) > 0:
            _data["tailorphon_carried_source"] = self.__source

        if len(self.__second_language) > 0:
            _data["tailorphon_carried_second_language"] = self.__second_language

        # What is exported is the lexicon: a question is only asked for this one.
        if self.__task == tailorphon_actions.export.get_name():
            _data["tailorphon_exported"] = self.get_exported()

        # The dictionary is created with what a search found: the answer has to say which one.
        if self.__task == tailorphon_actions.create_from_result.get_name():
            _given = self.get_result_given()
            for _name in _given:
                _data["tailorphon_result_" + _name] = _given[_name]

        # The tokens are found by an action and removed by another one, which the answer asks for.
        if self.__task == tailorphon_actions.remove_tokens.get_name():
            _data["tailorphon_asking_task"] = tailorphon_actions.remove_found_tokens.get_name()
            _given = self.get_criteria().serialize()
            for _name in _given:
                _data["tailorphon_result_" + _name] = _given[_name]

        return _data

    # -----------------------------------------------------------------------

    def serialize_result(self) -> dict:
        """Return what the dialog of a result transmits: the search which found it, and what it was given.

        :return: (dict) One entry per name of field, each of them a string

        """
        _result = self.__extras[tailorphon_extras.result]
        _data = {"tailorphon_result_task": _result["task"]}
        for _name in _result["given"]:
            _data["tailorphon_result_" + _name] = _result["given"][_name]

        return _data

    # -----------------------------------------------------------------------

    def serialize_written_file(self, name: str) -> dict:
        """Return what the page sends to be asked for whole, once a file was written for the user.

        :param name: (str) The name of the file, without its path
        :return: (dict) The task which wrote it, and its name, by name of field

        """
        return {"event_bake": self.__task, "tailorphon_written_file": name}

    # -----------------------------------------------------------------------
    # What is to be shown
    # -----------------------------------------------------------------------

    def set_extra(self, key: str, value) -> None:
        """Put one thing to be shown in the record.

        :param key: (str) What it is, one of the names of tailorphon_extras
        :param value: What is to be shown
        :raises: sppasTypeError: The given key is not a string
        :raises: sppasKeyError: The key is not one of these names

        """
        if isinstance(key, str) is False:
            raise sppasTypeError(key, "str")

        if key not in vars(tailorphon_extras).values():
            raise sppasKeyError("extras", key)

        self.__extras[key] = value

    # -----------------------------------------------------------------------

    def get_extras(self) -> dict:
        """Return what is to be shown, by the name of each thing (dict)."""
        return dict(self.__extras)

    # -----------------------------------------------------------------------
    # The task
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
        if self.__logic_bool == "or":
            return tailorphon_actions.get(self.__task).get_other_task()

        return self.__task

    # -----------------------------------------------------------------------

    def get_form(self) -> str:
        """Return the action whose form the request asks for, empty if none (str)."""
        # The buttons of the menu to open and to create a dictionary have no task of their own to ask for a
        # form: this is what they do.
        if self.__task in (tailorphon_actions.open.get_name(), tailorphon_actions.create.get_name()):
            return self.__task

        for _action in tailorphon_actions.get_all():
            _form_tasks = (_action.get_form_task(), _action.get_next_form_task())
            if _action.has_form() is True and self.__task in _form_tasks:
                return _action.get_name()

        return ""

    # -----------------------------------------------------------------------

    def is_one_more(self) -> bool:
        """Return True if the request asks again for a form, once the user wrote in it (bool)."""
        _form = self.get_form()
        if len(_form) == 0:
            return False

        _action = tailorphon_actions.get(_form)

        return self.__task == _action.get_next_form_task()

    # -----------------------------------------------------------------------

    def get_answer(self) -> bool | None:
        """Return the answer of the user to a question.

        :return: (bool|None) True for yes, False for no, None when no question was asked

        """
        _answer = self.__get("tailorphon_answer")
        if _answer == "yes":
            return True

        if _answer == "no":
            return False

        return None

    # -----------------------------------------------------------------------
    # The session
    # -----------------------------------------------------------------------

    def is_open(self) -> bool:
        """Return True if a dictionary is open (bool)."""
        return self.__open

    # -----------------------------------------------------------------------

    def set_open(self, is_open: bool) -> None:
        """Set whether a dictionary is open.

        :param is_open: (bool) True if a dictionary is open
        :raises: sppasTypeError: The given value is not a boolean

        """
        if isinstance(is_open, bool) is False:
            raise sppasTypeError(is_open, "bool")

        self.__open = is_open

    # -----------------------------------------------------------------------

    def get_deposit_folder(self) -> str:
        """Return the name of the folder of the session, empty if none (str)."""
        return self.__deposit_folder

    # -----------------------------------------------------------------------

    def set_deposit_folder(self, folder: str) -> None:
        """Set the name of the folder of the session.

        :param folder: (str) The name of the folder, without its path
        :raises: sppasTypeError: The given folder is not a string

        """
        if isinstance(folder, str) is False:
            raise sppasTypeError(folder, "str")

        self.__deposit_folder = folder

    # -----------------------------------------------------------------------

    def get_process(self) -> str:
        """Return the name of the long process the page follows, empty if none (str)."""
        return self.__process

    # -----------------------------------------------------------------------

    def set_process(self, process: str) -> None:
        """Set the name of the long process the page follows.

        :param process: (str) The name of the process, empty if none
        :raises: sppasTypeError: The given process is not a string

        """
        if isinstance(process, str) is False:
            raise sppasTypeError(process, "str")

        self.__process = process

    # -----------------------------------------------------------------------

    def get_shown_task(self) -> str:
        """Return the task which gave what the table shows, empty if it is the dictionary alone (str)."""
        return self.__shown_task

    # -----------------------------------------------------------------------

    def set_shown_task(self, task: str) -> None:
        """Set the task which gave what the table shows.

        :param task: (str) The task, empty if the table shows the dictionary alone
        :raises: sppasTypeError: The given task is not a string
        :raises: sppasKeyError: No action has this task

        """
        if isinstance(task, str) is False:
            raise sppasTypeError(task, "str")

        if len(task) > 0 and tailorphon_actions.has(task) is False:
            raise sppasKeyError("actions", task)

        self.__shown_task = task

    # -----------------------------------------------------------------------
    # What the task carries
    # -----------------------------------------------------------------------

    def get_source(self) -> str:
        """Return what is imported, or what the dictionary to create is created from, empty if none (str)."""
        return self.__source

    # -----------------------------------------------------------------------

    def get_language(self) -> str:
        """Return the language the task carries.

        :return: (str) The code of a language of SPPAS, empty if none, or for a new one

        """
        return self.__language

    # -----------------------------------------------------------------------

    def get_second_language(self) -> str:
        """Return the language whose dictionary is merged with the one of get_language(), empty if none (str)."""
        return self.__second_language

    # -----------------------------------------------------------------------

    def get_code(self) -> str | None:
        """Return the code of the new language the task carries.

        :return: (str|None) Empty if the user did not give it, None if the language is one of SPPAS

        """
        return self.__code

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token the task carries, empty if none (str)."""
        return self.__get("tailorphon_token")

    # -----------------------------------------------------------------------

    def get_pronunciation(self) -> str:
        """Return the pronunciation the task carries, empty if none (str)."""
        return self.__get("tailorphon_pronunciation")

    # -----------------------------------------------------------------------

    def get_new_pronunciation(self) -> str:
        """Return the new pronunciation the task carries, empty if none (str)."""
        return self.__get("tailorphon_new_pronunciation")

    # -----------------------------------------------------------------------

    def get_pronunciations(self) -> list:
        """Return the pronunciations of the new token the task carries (list of str)."""
        _pronunciations = list()
        for _i in self.__get_numbers("tailorphon_pronunciations"):
            _name = "tailorphon_pronunciations_" + str(_i)
            _pronunciations.append(self.__get(_name))

        return _pronunciations

    # -----------------------------------------------------------------------

    def get_rank(self) -> int:
        """Return the rank of the token to restore, 0 if the task carries no integer (int)."""
        return self.__get_integer("tailorphon_rank")

    # -----------------------------------------------------------------------

    def get_criteria(self) -> swappCriteria:
        """Return the criteria the task carries (swappCriteria)."""
        _criteria = swappCriteria(self.__logic_bool)
        for _i in self.__get_numbers("tailorphon_criterion_column"):
            _number = str(_i)
            _column = self.__get("tailorphon_criterion_column_" + _number)
            _function = self.__get("tailorphon_criterion_function_" + _number)
            _value = self.__get("tailorphon_criterion_value_" + _number)
            _is_negated = "tailorphon_criterion_negated_" + _number in self.__data

            _criteria.append(_column, _function, _value, _is_negated)

        return _criteria

    # -----------------------------------------------------------------------

    def get_kept(self) -> str:
        """Return which pronunciations of the extracted tokens are kept.

        :return: (str) "matching" for the ones which meet the criteria, "all" for all of them, empty if none is chosen

        """
        return self.__get("tailorphon_kept")

    # -----------------------------------------------------------------------

    def get_given(self) -> dict:
        """Return what the forms give to a search, as strings (dict)."""
        _n = self.__get_integer("tailorphon_n")
        _thresholds = self.__get_all("tailorphon_threshold_")
        _criteria = self.get_criteria()

        _given = {
            "token": self.get_token(),
            "n": str(_n),
            "unit": self.__get("tailorphon_unit"),
            "kept": self.get_kept()
        }
        _given.update(_thresholds)
        _given.update(_criteria.serialize())

        return _given

    # -----------------------------------------------------------------------

    def get_result_task(self) -> str:
        """Return the task which found the result to save, or to create a dictionary with, empty if none (str)."""
        return self.__get("tailorphon_result_task")

    # -----------------------------------------------------------------------

    def get_result_given(self) -> dict:
        """Return what was given to the search of get_result_task(), as strings (dict)."""
        return self.__get_all("tailorphon_result_")

    # -----------------------------------------------------------------------

    def get_path(self) -> str:
        """Return the path of the file the user gives, empty if none (str)."""
        if self.__task == tailorphon_actions.save.get_other_task():
            return self.__get("tailorphon_dictionary_path").strip()

        if self.__task == tailorphon_actions.save_result.get_name():
            return self.__get("tailorphon_path").strip()

        if self.__task == tailorphon_actions.export.get_name():
            return self.__get("tailorphon_export_path").strip()

        return ""

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the file the user gives, empty if none (str)."""
        if self.__task == tailorphon_actions.save.get_other_task():
            return self.__get("tailorphon_dictionary_name").strip()

        if self.__task == tailorphon_actions.save_result.get_name():
            return self.__get("tailorphon_name").strip()

        if self.__task == tailorphon_actions.export.get_name():
            return self.__get("tailorphon_export_name").strip()

        return ""

    # -----------------------------------------------------------------------

    def get_exported(self) -> str:
        """Return what is exported: "dictionary", "lexicon", or empty if nothing is chosen (str)."""
        return self.__get("tailorphon_exported")

    # -----------------------------------------------------------------------

    def get_encoding(self) -> str:
        """Return how the phonemes are exported: "xsampa", "ipa", or empty if nothing is chosen (str)."""
        return self.__get("tailorphon_export_encoding")

    # -----------------------------------------------------------------------

    def get_written_file(self) -> str:
        """Return the name of the file which was just written for the user, empty if none (str)."""
        return self.__get("tailorphon_written_file")

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __parse_carried(self) -> None:
        """Set the source and the language with what the task which asked a question carried."""
        self.__source = self.__get("tailorphon_carried_source")
        self.__language = self.__get("tailorphon_carried_language")
        self.__second_language = self.__get("tailorphon_carried_second_language")
        if "tailorphon_carried_code" in self.__data:
            self.__code = self.__get("tailorphon_carried_code")

    # -----------------------------------------------------------------------

    def __parse_language(self) -> None:
        """Set the source and the language with what the form of the task transmits.

        The language is one of SPPAS, or a new one with its code, without the
        spaces around it. A dictionary is always created for a new one, and
        the language it is created from is read only when it is required.

        """
        # Each form has its own fields: only the ones of the task are read, because the page sends all of
        # them.
        if self.__task == tailorphon_actions.create.get_other_task():
            self.__source = self.__get("tailorphon_create_choice")
            self.__code = self.__get("tailorphon_create_code").strip()
            if self.__source in ("language", "two_languages"):
                self.__language = self.__get("tailorphon_create_language")
            if self.__source == "two_languages":
                self.__second_language = self.__get("tailorphon_create_second_language")
        elif self.__task == tailorphon_actions.create_from_result.get_name():
            self.__code = self.__get("tailorphon_new_code").strip()
        elif self.__task == tailorphon_actions.import_dictionary.get_other_task():
            self.__source = self.__get("tailorphon_import_source")
            if self.__get("tailorphon_import_choice") == "new":
                self.__code = self.__get("tailorphon_import_code").strip()
            else:
                self.__language = self.__get("tailorphon_import_language")
        elif self.__task == tailorphon_actions.syllabify.get_name():
            self.__language = self.__get("tailorphon_rules_language")
        else:
            self.__language = self.__get("tailorphon_open_language")

    # -----------------------------------------------------------------------

    def __get(self, name: str) -> str:
        """Return what the page sent under a name.

        :param name: (str) Name of the field
        :return: (str) Empty if the entry is absent or is not a string

        """
        _value = self.__data.get(name, "")

        # A request may not come from the page: its values are not reliable.
        if isinstance(_value, str) is False:
            return ""

        return _value

    # -----------------------------------------------------------------------

    def __get_all(self, start: str) -> dict:
        """Return what the page sent under the names which start the same way.

        :param start: (str) The start of the names of these fields
        :return: (dict) key=the end of the name, value=str

        """
        _found = dict()
        for _name in self.__data:
            if _name.startswith(start) is True:
                _end = _name.removeprefix(start)
                _found[_end] = self.__get(_name)

        return _found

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
        while "{:s}_{:d}".format(name, _i) in self.__data:
            _i += 1

        return range(1, _i)

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    extras = property(get_extras, None)
    task = property(get_task, None)
    open = property(is_open, set_open)
    deposit_folder = property(get_deposit_folder, set_deposit_folder)
    process = property(get_process, set_process)
    shown_task = property(get_shown_task, set_shown_task)
    source = property(get_source, None)
    language = property(get_language, None)
    second_language = property(get_second_language, None)
    code = property(get_code, None)
