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

from sppas.core.coreutils import sppasTypeError

from sppas.ui.swapp.services.process import PROCESS_FIELD

from .models.criteria import swappCriteria

# ---------------------------------------------------------------------------


class swappTailorphonRecord:
    """What a request transmits, and what has to be shown in return.

    The server keeps nothing between two requests. The page then transmits everything
    which is required: the task to do, what the user gave to it, and the state of the
    session, which is whether a dictionary is open, the name of its folder, the name of
    the running process, and what the table shows. This class is the only one which knows
    the names of the fields of the page: the other ones only call its methods.

    The controllers then add what has to be shown, with set_extra(). The view and the main
    controller read these extras, by their name:

        - relevant, asked: the tasks which are available, and the current one;
        - resources: what SPPAS and the computer provide to load a dictionary;
        - form, proposed: the action whose form is shown, and what its fields have;
        - pronunciations, state: the rows of the dictionary, its file and if it is saved;
        - rows: the rows of the only token which was changed;
        - ignored: the pronunciations of a new token which were ignored;
        - result: what a search found;
        - question: what is asked before something is replaced;
        - written: the file which was written for the user;
        - error, failure: the refusal of an action, and the text of a failed process;
        - process, progress: the long process to start, and the one which is running;
        - columns, saving: the names of the columns of a result, and the result to save.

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
        self.__code = None
        # The parts of the page which are always there need these two ones.
        self.__extras = {"relevant": list(), "asked": ""}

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
        self.__logic_bool = "and"
        self.__source = ""
        self.__language = ""
        self.__code = None
        self.__open = self.__get("tailorphon_dictionary") == "open"
        self.__deposit_folder = self.__get("tailorphon_deposit_folder")
        self.__shown_task = self.__get("tailorphon_shown_task")
        self.__process = self.__get(PROCESS_FIELD)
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
        if self.__task == "extract_any":
            self.__task = "extract"
            self.__logic_bool = "or"
        self.__parse_language()

    # -----------------------------------------------------------------------
    # What the page is to transmit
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
        if "question" in self.__extras:
            _data.update(self.serialize_question())
        return _data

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
        """Return what the dialog of a question transmits: the task which asks it, and what this task carried.

        :return: (dict) One entry per name of field, each of them a string

        """
        _data = {"tailorphon_asking_task": self.__task, "tailorphon_carried_language": self.__language}
        if self.__code is not None:
            _data["tailorphon_carried_code"] = self.__code
        if len(self.__source) > 0:
            _data["tailorphon_carried_source"] = self.__source
        return _data

    # -----------------------------------------------------------------------

    def serialize_result(self) -> dict:
        """Return what the dialog of a result transmits: the search which found it, and what it was given.

        :return: (dict) One entry per name of field, each of them a string

        """
        _result = self.__extras["result"]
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

        :param key: (str) What it is
        :param value: What is to be shown

        """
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
            return self.__task + "_any"
        return self.__task

    # -----------------------------------------------------------------------

    @staticmethod
    def has_form(task: str) -> bool:
        """Return True if an action on the dictionary is given something, which its form asks for.

        :param task: (str) The task of the action
        :return: (bool)

        """
        return task in ("look_up", "extract", "syllabify", "distribution", "orthographic_neighbors",
                        "pronunciation_neighbors", "add_token", "remove_token", "add_pronunciation",
                        "change_pronunciation", "remove_pronunciation", "restore", "suspicious_pronunciations")

    # -----------------------------------------------------------------------

    @staticmethod
    def get_button_task(task: str) -> str:
        """Return what the button of an action sends: its form is asked for when the action is given something.

        :param task: (str) The task of the action
        :return: (str)

        """
        if swappTailorphonRecord.has_form(task) is True:
            return task + "_form"
        return task

    # -----------------------------------------------------------------------

    def get_form(self) -> str:
        """Return the action whose form the request asks for, empty if none (str)."""
        # The buttons of the menu have no suffix: their task is to show the form.
        if self.__task in ("open", "create"):
            return self.__task
        if self.is_one_more() is True:
            return self.__task.removesuffix("_next_form")
        _action = self.__task.removesuffix("_form")
        if _action != self.__task and swappTailorphonRecord.has_form(_action) is True:
            return _action
        return ""

    # -----------------------------------------------------------------------

    def is_one_more(self) -> bool:
        """Return True if the request asks again for a form, once the user wrote in it (bool)."""
        return self.__task in ("extract_next_form", "add_token_next_form", "change_pronunciation_next_form",
                               "remove_pronunciation_next_form")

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
        return [self.__get("tailorphon_pronunciations_{:d}".format(_i))
                for _i in self.__get_numbers("tailorphon_pronunciations")]

    # -----------------------------------------------------------------------

    def get_rank(self) -> int:
        """Return the rank of the token to restore, 0 if the task carries no integer (int)."""
        return self.__get_integer("tailorphon_rank")

    # -----------------------------------------------------------------------

    def get_n(self) -> int:
        """Return the n of a distribution, 0 if the task carries no integer (int)."""
        return self.__get_integer("tailorphon_n")

    # -----------------------------------------------------------------------

    def get_unit(self) -> str:
        """Return the unit of a distribution, empty if none (str)."""
        return self.__get("tailorphon_unit")

    # -----------------------------------------------------------------------

    def get_thresholds(self) -> dict:
        """Return the thresholds of the suspicious pronunciations, as the user wrote them.

        :return: (dict) key=threshold, value=what the user wrote

        """
        return self.__get_all("tailorphon_threshold_")

    # -----------------------------------------------------------------------

    def get_criteria(self) -> swappCriteria:
        """Return the criteria the task carries (swappCriteria)."""
        _criteria = swappCriteria(self.__logic_bool)
        for _i in self.__get_numbers("tailorphon_criterion_column"):
            _criteria.append(self.__get("tailorphon_criterion_column_{:d}".format(_i)),
                             self.__get("tailorphon_criterion_function_{:d}".format(_i)),
                             self.__get("tailorphon_criterion_value_{:d}".format(_i)),
                             "tailorphon_criterion_negated_{:d}".format(_i) in self.__data)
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
        _given = {"token": self.get_token(), "n": str(self.get_n()), "unit": self.get_unit(),
                  "kept": self.get_kept()}
        _given.update(self.get_thresholds())
        _given.update(self.get_criteria().serialize())
        return _given

    # -----------------------------------------------------------------------

    def get_result_task(self) -> str:
        """Return the task which found the result to save, empty if none (str)."""
        return self.__get("tailorphon_result_task")

    # -----------------------------------------------------------------------

    def get_result_given(self) -> dict:
        """Return what was given to the search whose result is to save, as strings (dict)."""
        return self.__get_all("tailorphon_result_")

    # -----------------------------------------------------------------------

    def get_path(self) -> str:
        """Return the path of the file the user gives, empty if none (str)."""
        if self.__task == "save_as":
            return self.__get("tailorphon_dictionary_path").strip()
        if self.__task == "save_result":
            return self.__get("tailorphon_path").strip()
        return ""

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the file the user gives, empty if none (str)."""
        if self.__task == "save_as":
            return self.__get("tailorphon_dictionary_name").strip()
        if self.__task == "save_result":
            return self.__get("tailorphon_name").strip()
        return ""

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
        if self.__task == "create_dictionary":
            self.__source = self.__get("tailorphon_create_choice")
            self.__code = self.__get("tailorphon_create_code").strip()
            if self.__source == "language":
                self.__language = self.__get("tailorphon_create_language")
        elif self.__task == "tailor_file":
            self.__source = self.__get("tailorphon_import_source")
            if self.__get("tailorphon_import_choice") == "new":
                self.__code = self.__get("tailorphon_import_code").strip()
            else:
                self.__language = self.__get("tailorphon_import_language")
        elif self.__task == "syllabify":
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
        return {_name.removeprefix(start): self.__get(_name) for _name in self.__data if _name.startswith(start)}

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
