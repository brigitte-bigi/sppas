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
from sppas.src.analysis.dictpronstats import FAR_MORE
from sppas.src.analysis.dictpronstats import FEWER
from sppas.src.analysis.dictpronstats import MORE

from ..services.process import PROCESS_FIELD

# ---------------------------------------------------------------------------

# The task of the action to import a dictionary, which the menu holds.
TASK_IMPORT = "import"

# The task of the action to open a dictionary, which the menu holds.
TASK_OPEN = "open"

# The task of the action to create a dictionary, which the menu holds.
TASK_CREATE = "create"

# The task of the action to save the dictionary, which the menu holds.
TASK_SAVE = "save"

# The task of the action to export the dictionary, which the menu holds.
TASK_EXPORT = "export"

# The task of the button of the action to open a dictionary, once its language is chosen.
TASK_TAILOR = "tailor"

# The task of the button of the action to import a dictionary, once its file is given and its language is chosen.
TASK_TAILOR_FILE = "tailor_file"

# The tasks of the actions on the dictionary, which stand just above its table.
TASK_LOOK_UP = "look_up"
TASK_EXTRACT = "extract"
TASK_SYLLABIFY = "syllabify"
TASK_REWRITE = "rewrite"
TASK_DISTRIBUTION = "distribution"
TASK_HOMOPHONES = "homophones"
TASK_MINIMAL_PAIRS = "minimal_pairs"
TASK_ORTHOGRAPHIC_NEIGHBORS = "orthographic_neighbors"
TASK_PRONUNCIATION_NEIGHBORS = "pronunciation_neighbors"
TASK_ADD_TOKEN = "add_token"
TASK_REMOVE_TOKEN = "remove_token"
TASK_REMOVE_TOKENS = "remove_tokens"
TASK_ADD_PRONUNCIATION = "add_pronunciation"
TASK_CHANGE_PRONUNCIATION = "change_pronunciation"
TASK_REMOVE_PRONUNCIATION = "remove_pronunciation"
TASK_REMOVE_PRONUNCIATIONS = "remove_pronunciations"
TASK_RESTORE = "restore"
TASK_SUSPICIOUS = "suspicious_pronunciations"
TASK_SAVE_RESULT = "save_result"
TASK_WITHOUT_PRONUNCIATION = "words_without_pronunciation"
TASK_SUGGEST = "suggest"
TASK_WRITE_RULE = "write_rule"
TASK_APPLY_RULES = "apply_rules"
TASK_MISSING_TOKENS = "missing_tokens"
TASK_FAKED_SPELLINGS = "faked_spellings"
TASK_CHOSEN_VARIANTS = "chosen_variants"

# The functional domains, in the order they are shown, each with the tasks of its actions.
DOMAINS = {
    "consultation": (TASK_LOOK_UP, TASK_EXTRACT, TASK_SYLLABIFY, TASK_REWRITE, TASK_DISTRIBUTION, TASK_HOMOPHONES,
                     TASK_MINIMAL_PAIRS, TASK_ORTHOGRAPHIC_NEIGHBORS, TASK_PRONUNCIATION_NEIGHBORS),
    "modification": (TASK_ADD_TOKEN, TASK_REMOVE_TOKEN, TASK_REMOVE_TOKENS, TASK_ADD_PRONUNCIATION,
                     TASK_CHANGE_PRONUNCIATION, TASK_REMOVE_PRONUNCIATION, TASK_REMOVE_PRONUNCIATIONS,
                     TASK_RESTORE),
    "verification": (TASK_SUSPICIOUS, TASK_WITHOUT_PRONUNCIATION),
    "suggestion": (TASK_SUGGEST,),
    "rules": (TASK_WRITE_RULE, TASK_APPLY_RULES),
    "corpus": (TASK_MISSING_TOKENS, TASK_FAKED_SPELLINGS, TASK_CHOSEN_VARIANTS)
}

# The tasks of the actions which are given something, each with the task which asks for its form.
TASKS_WITH_FORM = {
    TASK_LOOK_UP: "look_up_form",
    TASK_SYLLABIFY: "syllabify_form",
    TASK_DISTRIBUTION: "distribution_form",
    TASK_ORTHOGRAPHIC_NEIGHBORS: "orthographic_neighbors_form",
    TASK_PRONUNCIATION_NEIGHBORS: "pronunciation_neighbors_form",
    TASK_ADD_TOKEN: "add_token_form",
    TASK_REMOVE_TOKEN: "remove_token_form",
    TASK_ADD_PRONUNCIATION: "add_pronunciation_form",
    TASK_CHANGE_PRONUNCIATION: "change_pronunciation_form",
    TASK_REMOVE_PRONUNCIATION: "remove_pronunciation_form",
    TASK_RESTORE: "restore_form",
    TASK_SUSPICIOUS: "suspicious_pronunciations_form"
}

# The tasks of the actions whose form is asked for again, once the user wrote in it: with one more
# pronunciation to write, or with the pronunciations of the token. Each one with the task which asks for it.
TASKS_WITH_NEXT_FORM = {
    TASK_ADD_TOKEN: "add_token_next_form",
    TASK_CHANGE_PRONUNCIATION: "change_pronunciation_next_form",
    TASK_REMOVE_PRONUNCIATION: "remove_pronunciation_next_form"
}

# The tasks of the actions which change tokens or pronunciations, and are answered with the rows of these tokens.
TASKS_CHANGING_TOKENS = (TASK_ADD_TOKEN, TASK_REMOVE_TOKEN, TASK_ADD_PRONUNCIATION, TASK_CHANGE_PRONUNCIATION,
                         TASK_REMOVE_PRONUNCIATION, TASK_RESTORE)

# The fields of the page: whether a dictionary is open, the folder of the session, the task which gave what
# the table shows, the language of the dictionary to open, and the one of the dictionary to import.
FIELD_DICTIONARY = "tailorphon_dictionary"
FIELD_DEPOSIT_FOLDER = "tailorphon_deposit_folder"
FIELD_SHOWN_TASK = "tailorphon_shown_task"
FIELD_OPEN_LANGUAGE = "tailorphon_open_language"
FIELD_IMPORT_LANGUAGE = "tailorphon_import_language"

# The other fields of the action to import a dictionary: whether its language is one of SPPAS or a new one, and
# the code of a new one.
FIELD_IMPORT_CHOICE = "tailorphon_import_choice"
FIELD_IMPORT_CODE = "tailorphon_import_code"

# What the field of the choice holds.
LANGUAGE_OF_SPPAS = "sppas"
LANGUAGE_NEW = "new"

# The fields of the dialog which asks a question: the answer, the task which asks it, the language this task
# carried, and the code of this language when it is a new one.
FIELD_ANSWER = "tailorphon_answer"
FIELD_ASKING_TASK = "tailorphon_asking_task"
FIELD_CARRIED_LANGUAGE = "tailorphon_carried_language"
FIELD_CARRIED_CODE = "tailorphon_carried_code"

# The fields of the form of an action: a token, one of its pronunciations or the one to add, the new
# pronunciation, the pronunciations of a new token, whose number ends the name of their field, the rank of a
# removed token, the language whose rules syllabify, the n and the unit of a distribution, and the thresholds.
FIELD_TOKEN = "tailorphon_token"
FIELD_PRONUNCIATION = "tailorphon_pronunciation"
FIELD_NEW_PRONUNCIATION = "tailorphon_new_pronunciation"
FIELD_PRONUNCIATIONS = "tailorphon_pronunciations_{:d}"
FIELD_RANK = "tailorphon_rank"
FIELD_RULES_LANGUAGE = "tailorphon_rules_language"
FIELD_N = "tailorphon_n"
FIELD_UNIT = "tailorphon_unit"
FIELD_THRESHOLDS = {
    FEWER: "tailorphon_threshold_fewer",
    MORE: "tailorphon_threshold_more",
    FAR_MORE: "tailorphon_threshold_far_more"
}

# The fields of the dialog of a result: the task which found it, what this task was given, and the path and the
# name of the file to save it in.
FIELD_RESULT_TASK = "tailorphon_result_task"
FIELD_RESULT_TOKEN = "tailorphon_result_token"
FIELD_RESULT_N = "tailorphon_result_n"
FIELD_RESULT_UNIT = "tailorphon_result_unit"
FIELD_RESULT_THRESHOLDS = {
    FEWER: "tailorphon_result_fewer",
    MORE: "tailorphon_result_more",
    FAR_MORE: "tailorphon_result_far_more"
}
FIELD_PATH = "tailorphon_path"
FIELD_NAME = "tailorphon_name"

# The field of the file which was just written for the user, when the whole page is asked for to download it.
FIELD_WRITTEN_FILE = "tailorphon_written_file"

# What the field of the dictionary holds when one is open.
DICTIONARY_OPEN = "open"

# What the user answers to a question.
ANSWER_YES = "yes"
ANSWER_NO = "no"

# ---------------------------------------------------------------------------


class swappTailorphonRecord:
    """What one request holds, and what is to be shown.

    It holds the task, what it carries, the answer to the question it asked,
    whether a dictionary is open, the name of the folder of the session, the
    name of the process while a long one goes, the task
    which gave what the table shows, and what is to be shown, among it the
    actions that are relevant. It is rebuilt at each request from what the page
    transmitted, and held by nobody between two.
    It is the only class which knows what the page transmits.

    """

    def __init__(self):
        """Create a record with nothing in it."""
        self.__open = False
        self.__deposit_folder = ""
        self.__shown_task = ""
        self.__task = ""
        self.__answer = ""
        self.__new_language = False
        self.__language = ""
        self.__code = ""
        self.__token = ""
        self.__pronunciation = ""
        self.__new_pronunciation = ""
        self.__pronunciations = list()
        self.__rank = ""
        self.__n = ""
        self.__unit = ""
        self.__thresholds = dict()
        self.__result_task = ""
        self.__path = ""
        self.__name = ""
        self.__written_file = ""
        self.__process = ""
        self.__to_be_shown = dict()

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

        self.__open = swappTailorphonRecord.__get_entry(data, FIELD_DICTIONARY) == DICTIONARY_OPEN
        self.__deposit_folder = swappTailorphonRecord.__get_entry(data, FIELD_DEPOSIT_FOLDER)
        self.__shown_task = swappTailorphonRecord.__get_entry(data, FIELD_SHOWN_TASK)
        self.__process = swappTailorphonRecord.__get_entry(data, PROCESS_FIELD)

        self.__answer = swappTailorphonRecord.__get_entry(data, FIELD_ANSWER)
        if self.__answer in (ANSWER_YES, ANSWER_NO):
            self.__task = swappTailorphonRecord.__get_entry(data, FIELD_ASKING_TASK)
            self.__new_language = FIELD_CARRIED_CODE in data
            self.__language = swappTailorphonRecord.__get_entry(data, FIELD_CARRIED_LANGUAGE)
            self.__code = swappTailorphonRecord.__get_entry(data, FIELD_CARRIED_CODE)
            return

        self.__answer = ""
        self.__task = swappTailorphonRecord.__get_entry(data, "event_bake")
        if len(self.__task) == 0:
            self.__task = swappTailorphonRecord.__get_entry(data, "event_name")
        self.__parse_language(data)

        self.__token = swappTailorphonRecord.__get_entry(data, FIELD_TOKEN)
        self.__pronunciation = swappTailorphonRecord.__get_entry(data, FIELD_PRONUNCIATION)
        self.__new_pronunciation = swappTailorphonRecord.__get_entry(data, FIELD_NEW_PRONUNCIATION)
        self.__pronunciations = list()
        while FIELD_PRONUNCIATIONS.format(len(self.__pronunciations) + 1) in data:
            _name = FIELD_PRONUNCIATIONS.format(len(self.__pronunciations) + 1)
            self.__pronunciations.append(swappTailorphonRecord.__get_entry(data, _name))
        self.__written_file = swappTailorphonRecord.__get_entry(data, FIELD_WRITTEN_FILE)
        self.__rank = swappTailorphonRecord.__get_entry(data, FIELD_RANK)
        self.__n = swappTailorphonRecord.__get_entry(data, FIELD_N)
        self.__unit = swappTailorphonRecord.__get_entry(data, FIELD_UNIT)
        self.__thresholds = dict()
        for _threshold in FIELD_THRESHOLDS:
            self.__thresholds[_threshold] = swappTailorphonRecord.__get_entry(data, FIELD_THRESHOLDS[_threshold])
        if self.__task == TASK_SAVE_RESULT:
            self.__parse_result(data)

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return what the page is to transmit at the next request.

        When the page asks a question, the task which asks it and what this
        task carried are given too.

        :return: (dict) One entry per name of field, each of them a string

        """
        _data = dict()
        if self.__open is True:
            _data[FIELD_DICTIONARY] = DICTIONARY_OPEN
        if len(self.__deposit_folder) > 0:
            _data[FIELD_DEPOSIT_FOLDER] = self.__deposit_folder
        if len(self.__shown_task) > 0:
            _data[FIELD_SHOWN_TASK] = self.__shown_task
        if len(self.__process) > 0:
            _data[PROCESS_FIELD] = self.__process
        if "question" in self.__to_be_shown:
            _data[FIELD_ASKING_TASK] = self.__task
            _data[FIELD_CARRIED_LANGUAGE] = self.__language
            if self.__new_language is True:
                _data[FIELD_CARRIED_CODE] = self.__code

        return _data

    # -----------------------------------------------------------------------

    def serialize_written_file(self, name: str) -> dict:
        """Return what the page sends to be asked for whole, once a file was written for the user.

        :param name: (str) The name of the file, without its path
        :return: (dict) The task which wrote it, and its name, by name of field

        """
        return {"event_bake": self.__task, FIELD_WRITTEN_FILE: name}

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

    def get_answer(self) -> str:
        """Return yes or no, empty when no question was asked (str)."""
        return self.__answer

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

    def get_language(self) -> str:
        """Return the language the task carries.

        :return: (str) The code of a language of SPPAS, empty if none, or for a new one

        """
        return self.__language

    # -----------------------------------------------------------------------

    def get_code(self) -> str:
        """Return the code of the new language the task carries, empty if none (str)."""
        return self.__code

    # -----------------------------------------------------------------------

    def is_new_language(self) -> bool:
        """Return True if the language the task carries is a new one, even if its code is missing."""
        return self.__new_language

    # -----------------------------------------------------------------------

    def get_token(self) -> str:
        """Return the token the task carries, empty if none (str)."""
        return self.__token

    # -----------------------------------------------------------------------

    def get_pronunciation(self) -> str:
        """Return the pronunciation the task carries, empty if none (str)."""
        return self.__pronunciation

    # -----------------------------------------------------------------------

    def get_new_pronunciation(self) -> str:
        """Return the new pronunciation the task carries, empty if none (str)."""
        return self.__new_pronunciation

    # -----------------------------------------------------------------------

    def get_pronunciations(self) -> list:
        """Return the pronunciations of the new token the task carries (list of str)."""
        return self.__pronunciations

    # -----------------------------------------------------------------------

    def get_rank(self) -> int:
        """Return the rank of the token to restore, 0 if the task carries no integer (int)."""
        try:
            return int(self.__rank)
        except ValueError:
            return 0

    # -----------------------------------------------------------------------

    def get_n(self) -> int:
        """Return the n of a distribution, 0 if the task carries no integer (int)."""
        try:
            return int(self.__n)
        except ValueError:
            return 0

    # -----------------------------------------------------------------------

    def get_unit(self) -> str:
        """Return the unit of a distribution, empty if none (str)."""
        return self.__unit

    # -----------------------------------------------------------------------

    def get_result_task(self) -> str:
        """Return the task which found the result to save, empty if none (str)."""
        return self.__result_task

    # -----------------------------------------------------------------------

    def get_path(self) -> str:
        """Return the path of the file the user gives, empty if none (str)."""
        return self.__path

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the file the user gives, empty if none (str)."""
        return self.__name

    # -----------------------------------------------------------------------

    def get_written_file(self) -> str:
        """Return the name of the file which was just written for the user, empty if none (str)."""
        return self.__written_file

    # -----------------------------------------------------------------------

    def get_thresholds(self) -> dict:
        """Return the thresholds of the suspicious pronunciations.

        :return: (dict) The values of FEWER, MORE and FAR_MORE, empty if one of them is not a number

        """
        _thresholds = dict()
        for _threshold in self.__thresholds:
            try:
                _thresholds[_threshold] = float(self.__thresholds[_threshold])
            except ValueError:
                return dict()

        return _thresholds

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
    # Private
    # -----------------------------------------------------------------------

    def __parse_language(self, data: dict) -> None:
        """Fill in the language the task carries: one of SPPAS, or a new one with its code.

        The task to syllabify the dictionary carries the one whose rules are
        applied.

        The spaces around the code of a new one are left out.

        :param data: (dict) What a page sent

        """
        self.__new_language = False
        self.__code = ""
        if self.__task == TASK_SYLLABIFY:
            self.__language = swappTailorphonRecord.__get_entry(data, FIELD_RULES_LANGUAGE)
        elif self.__task != TASK_TAILOR_FILE:
            self.__language = swappTailorphonRecord.__get_entry(data, FIELD_OPEN_LANGUAGE)
        elif swappTailorphonRecord.__get_entry(data, FIELD_IMPORT_CHOICE) == LANGUAGE_NEW:
            self.__new_language = True
            self.__language = ""
            self.__code = swappTailorphonRecord.__get_entry(data, FIELD_IMPORT_CODE).strip()
        else:
            self.__language = swappTailorphonRecord.__get_entry(data, FIELD_IMPORT_LANGUAGE)

    # -----------------------------------------------------------------------

    def __parse_result(self, data: dict) -> None:
        """Fill in the record with what the dialog of a result sent: the task which found it, and the file.

        What this task was given takes the place of what the page holds in
        the form of an action.

        :param data: (dict) What a page sent

        """
        self.__result_task = swappTailorphonRecord.__get_entry(data, FIELD_RESULT_TASK)
        self.__path = swappTailorphonRecord.__get_entry(data, FIELD_PATH).strip()
        self.__name = swappTailorphonRecord.__get_entry(data, FIELD_NAME).strip()
        self.__token = swappTailorphonRecord.__get_entry(data, FIELD_RESULT_TOKEN)
        self.__n = swappTailorphonRecord.__get_entry(data, FIELD_RESULT_N)
        self.__unit = swappTailorphonRecord.__get_entry(data, FIELD_RESULT_UNIT)
        for _threshold in FIELD_RESULT_THRESHOLDS:
            _name = FIELD_RESULT_THRESHOLDS[_threshold]
            self.__thresholds[_threshold] = swappTailorphonRecord.__get_entry(data, _name)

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
