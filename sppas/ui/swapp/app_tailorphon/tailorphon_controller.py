"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The controller of the Tailorphon application.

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
import logging
import os
import re

from sppas.core.config import separators
from sppas.core.coreutils import IndexRangeException
from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.resources import sppasDictPron
from sppas.ui import _

from ..swapp_core.swappsg import swapp_settings
from ..services.files import swappFilesManager
from ..services.files.files_provision import MSG_NO_DEPOSIT_FOLDER
from ..services.files.files_view import MSG_ONE_EXPECTED
from ..services.process import PROCESS_FIELD
from ..services.process import swappProcess
from ..services.process import swappProcessManager

from .tailorphon_consultation import MINIMAL_PAIRS_COLUMNS
from .tailorphon_consultation import MSG_SYLLABIFYING
from .tailorphon_consultation import UNIT_PHONEMES
from .tailorphon_model import MSG_FILE_EXISTS
from .tailorphon_model import MSG_NO_RULES
from .tailorphon_model import MSG_NOT_PERFORMED
from .tailorphon_model import MSG_NOT_READ
from .tailorphon_model import MSG_RESULT_NOT_SAVED
from .tailorphon_model import swappTailorphonModel
from .tailorphon_modification import swappRefusedModification
from .tailorphon_panels import MSG_NO_LANGUAGE
from .tailorphon_panels import MSG_NO_TOKEN
from .tailorphon_panels import MSG_PRONUNCIATION
from .tailorphon_panels import MSG_SAVE_RESULT
from .tailorphon_panels import MSG_TOKEN
from .tailorphon_panels import MSG_TOO_LARGE
from .tailorphon_panels import swappResultDialog
from .tailorphon_record import ANSWER_NO
from .tailorphon_record import ANSWER_YES
from .tailorphon_record import DOMAINS
from .tailorphon_record import swappTailorphonRecord
from .tailorphon_record import TASK_IMPORT
from .tailorphon_record import TASK_OPEN
from .tailorphon_record import TASK_CREATE
from .tailorphon_record import TASK_SAVE
from .tailorphon_record import TASK_EXPORT
from .tailorphon_record import TASK_TAILOR
from .tailorphon_record import TASK_TAILOR_FILE
from .tailorphon_record import TASK_LOOK_UP
from .tailorphon_record import TASK_SYLLABIFY
from .tailorphon_record import TASK_DISTRIBUTION
from .tailorphon_record import TASK_HOMOPHONES
from .tailorphon_record import TASK_MINIMAL_PAIRS
from .tailorphon_record import TASK_ORTHOGRAPHIC_NEIGHBORS
from .tailorphon_record import TASK_PRONUNCIATION_NEIGHBORS
from .tailorphon_record import TASK_SAVE_RESULT
from .tailorphon_record import TASK_SUSPICIOUS
from .tailorphon_record import TASK_ADD_TOKEN
from .tailorphon_record import TASK_REMOVE_TOKEN
from .tailorphon_record import TASK_ADD_PRONUNCIATION
from .tailorphon_record import TASK_CHANGE_PRONUNCIATION
from .tailorphon_record import TASK_REMOVE_PRONUNCIATION
from .tailorphon_record import TASK_RESTORE
from .tailorphon_record import TASKS_CHANGING_TOKENS
from .tailorphon_record import TASKS_WITH_FORM
from .tailorphon_record import TASKS_WITH_NEXT_FORM
from .tailorphon_view import swappTailorphonView

# ---------------------------------------------------------------------------

MSG_NO_DICTIONARY = _("No dictionary of SPPAS is installed. Run Setup to install some.")
MSG_NO_REFERENCE = _("SPPAS provides no dictionary for this language.")
MSG_NO_CODE = _("A new language must have a code.")
MSG_WRONG_CODE = _("The code of a language has at most 8 characters: letters without accent, digits and \"_\".")
MSG_LANGUAGE_EXISTS = _("SPPAS already provides a language with the code \"{:s}\".")
MSG_NO_FOLDER = _("The folder of the dictionary could not be created.")
MSG_REPLACE = _("The dictionary that is open has changes that are not saved. Do you want to replace it?")
MSG_REPLACE_REFERENCE = _("{:s} is a dictionary of SPPAS. Do you want to replace it?")
MSG_NOT_SAVED = _("The dictionary could not be saved.")
MSG_WRONG_N = _("n has to be an integer, and at least 1.")
MSG_WRONG_THRESHOLDS = _("Each threshold has to be a number.")
MSG_NOT_WRITTEN = _("The dictionary could not be changed. It stays as it was.")
MSG_IGNORED_EMPTY = _("An empty pronunciation was ignored.")
MSG_IGNORED_TWICE = _("The pronunciation \"{:s}\" was given more than once: it was added only once.")
MSG_NOT_IN_HISTORY = _("This token is no longer among the removed ones.")
MSG_NO_SYLLABIFICATION = _("SPPAS does not syllabify this language.")
MSG_NO_PATH = _("The path of the file has to be the one of an existing folder.")
MSG_WRONG_FILE_NAME = _("Give the name of the file, without its path.")

# The names of the columns of each result.
RESULT_COLUMNS = {
    TASK_LOOK_UP: (MSG_TOKEN, MSG_PRONUNCIATION),
    TASK_DISTRIBUTION: (_("N-gram"), _("Occurrences")),
    TASK_HOMOPHONES: (MSG_PRONUNCIATION, MSG_TOKEN),
    TASK_MINIMAL_PAIRS: MINIMAL_PAIRS_COLUMNS,
    TASK_ORTHOGRAPHIC_NEIGHBORS: (MSG_TOKEN, MSG_PRONUNCIATION),
    TASK_PRONUNCIATION_NEIGHBORS: (MSG_TOKEN, MSG_PRONUNCIATION),
    TASK_SUSPICIOUS: (MSG_TOKEN, MSG_PRONUNCIATION, _("Why"))
}

# The number of minimal pairs above which they are only counted.
MINIMAL_PAIRS_ONLINE = 100
MINIMAL_PAIRS_LOCAL = 1000

# What the code of a new language is made of: it is the name of a file.
CODE_PATTERN = "[A-Za-z0-9_]{1,8}"

# ---------------------------------------------------------------------------


class swappTailorphonController:
    """Read the task a request carries, and answer it.

    It is called once per request, and holds nothing afterward. The model is
    made once the record is rebuilt, with the manager of the provision of
    files, and the name of the folder of the session, which the record
    carries.

    """

    def __init__(self, manager: swappFilesManager, view: swappTailorphonView):
        """Create the controller with what it is given.

        :param manager: (swappFilesManager) What the response holds of the provision of files
        :param view: (swappTailorphonView) The view of Tailorphon
        :raises: sppasTypeError: One of the given objects is of a wrong type

        """
        if isinstance(manager, swappFilesManager) is False:
            raise sppasTypeError(manager, "swappFilesManager")
        if isinstance(view, swappTailorphonView) is False:
            raise sppasTypeError(view, "swappTailorphonView")

        self.__manager = manager
        self.__view = view
        self.__record = swappTailorphonRecord()
        self.__model = None

    # -----------------------------------------------------------------------

    def handle(self, events: dict) -> None:
        """Rebuild the record from what a page sent, and prepare the import of a dictionary if its task is this one.

        The other tasks leave the page the same: they are done by
        get_changed(). While a long process goes, or when it has ended, no
        task is done.

        :param events: (dict) What a page sent

        """
        self.__record = swappTailorphonRecord()
        self.__record.parse(events)
        self.__model = swappTailorphonModel(self.__manager, self.__record.get_deposit_folder())

        if len(self.__record.get_process()) == 0 and self.__record.get_task() == TASK_IMPORT:
            self.__prepare_import()

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build its tree from the record.

        The dictionary of the session, the actions which are relevant, the
        task the user asked for, its domain and what its form proposes, the
        languages SPPAS provides, and whether the user asked to import a
        dictionary, to open one or to create one, are put in the record first.
        While a long process goes, its progress is shown over the page. Once
        it has ended, the form to import a dictionary, or to open one, stays
        when it could not be loaded, and the one to import a dictionary has
        then the language the user gave. An action which is not relevant shows
        nothing. When the page is asked for to download a file which was just
        written, the link to this file is shown, over the result it was
        written with, if any.

        """
        _task = self.__record.get_task()
        if self.is_loading() is True:
            self.__show_running()
            _task = ""
        elif len(self.__record.get_process()) > 0:
            _task = self.__end_loading()

        if self.__record.is_open() is True:
            self.__show_dictionary()
        if self.__record.is_open() is True and len(self.__record.get_written_file()) > 0:
            self.__show_download()

        _relevant = self.get_relevant_actions()
        if (_task in _relevant) is False:
            _task = ""

        self.__record.show("relevant", _relevant)
        if (TASK_OPEN in _relevant) is False:
            self.__record.show("why_not_open", MSG_NO_DICTIONARY)
        self.__record.show("asked", _task)
        self.__record.show("languages", self.__model.get_langlist())
        self.__record.show("importing", _task == TASK_IMPORT)
        self.__record.show("browsing", self.__model.has_file_chooser())
        if self.__record.get_task() == TASK_TAILOR_FILE:
            self.__record.show("given", {"new": self.__record.is_new_language(),
                                         "language": self.__record.get_language(),
                                         "code": self.__record.get_code()})
        self.__record.show("opening", _task == TASK_OPEN)
        self.__record.show("creating", _task == TASK_CREATE)
        self.__record.show("open", self.__record.is_open())
        self.__record.show("domain", swappTailorphonController.__get_domain(_task))
        if _task in TASKS_WITH_FORM:
            self.__record.show("proposed", self.__get_proposed(_task))
        self.__view.populate_tree_content(self.__record)

    # -----------------------------------------------------------------------

    def get_changed(self) -> dict:
        """Do the task of an action which leaves the page the same, and return what it changed.

        Nothing is done when the action is not relevant. An action which is a
        long process is started, and its progress is given; once the process
        has ended, the same task starts nothing, and what the process gave is
        given: the dialog of what a search found, or the table of the
        dictionary with its syllables. While a process goes, its progress is
        given again, whatever the task.

        When the task asks for the form of an action, this form is given. When
        tokens or pronunciations are changed, the rows of these tokens are
        given, with the token they come after, the actions that are relevant
        then, each one by the value of its button, and the footer of the
        dictionary; the form is given too when what it proposes has changed.
        When the dictionary or a result is saved, a dialog says where, and the
        footer is given for the dictionary; before something is replaced, a
        dialog asks it. Online, what is saved is downloaded: the whole page has
        to be asked for, since WhakerPy signs the address of a link in a page,
        and in nothing else.

        :return: (dict) The form under "form", or the dialog under "dialog", with "footer" if the dictionary was
            saved, or the dialog of the progress under "progress", or the table under "table", both with what the
            page transmits from then on under "record", or what was changed under "rows", "relevant" and "footer",
            with "form" and "info" if any, or what is sent to ask for the whole page under "page"; what was refused
            or failed under "error"

        """
        if self.is_loading() is True:
            self.__show_running()
        elif len(self.__record.get_process()) > 0:
            self.__show_what_process_gave()
        else:
            self.__do_task()

        return self.__get_answer()

    # -----------------------------------------------------------------------

    def is_loading(self) -> bool:
        """Return True if a long process goes.

        It is read in the file of the process the record names.

        :raises: OSError: The file of the process exists, and it can't be read
        :return: (bool) False when the record names none

        """
        return len(swappProcessManager.get_running_name({PROCESS_FIELD: self.__record.get_process()})) > 0

    # -----------------------------------------------------------------------

    def get_relevant_actions(self) -> list:
        """Return the actions whose preconditions hold.

        The action to import a dictionary is relevant only when the server is
        the local one, the one to open a dictionary only when SPPAS provides
        at least one, and the actions to save it, to export it, to search in
        it and to change it only when a dictionary is open. The one to
        syllabify it requires that SPPAS syllabifies at least one language, and
        the one to restore a token that one was removed.

        :return: (list of str) The tasks of the actions

        """
        _relevant = list()
        if swapp_settings.served_locally is True:
            _relevant.append(TASK_IMPORT)
        if len(self.__model.get_langlist()) > 0:
            _relevant.append(TASK_OPEN)
        _relevant.append(TASK_CREATE)
        if self.__record.is_open() is True:
            _relevant.append(TASK_SAVE)
            _relevant.append(TASK_EXPORT)
            _relevant.extend(RESULT_COLUMNS)
            _relevant.extend((TASK_ADD_TOKEN, TASK_REMOVE_TOKEN, TASK_ADD_PRONUNCIATION, TASK_CHANGE_PRONUNCIATION,
                              TASK_REMOVE_PRONUNCIATION))
            if self.__model.can_syllabify() is True:
                _relevant.append(TASK_SYLLABIFY)
            if self.__has_removed() is True:
                _relevant.append(TASK_RESTORE)

        return _relevant

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __do_task(self) -> None:
        """Do the task the user asked for, or start its process, and put in the record what is to be shown."""
        _task = self.__record.get_task()
        if _task == TASK_TAILOR:
            self.__open()
            return
        if _task == TASK_TAILOR_FILE:
            self.__import()
            return
        if _task == TASK_SAVE_RESULT:
            self.__save_result()
            return

        _relevant = self.get_relevant_actions()
        _action = self.__get_action_of_form()
        if _action in _relevant:
            self.__show_form(_action)
        elif (_task in _relevant) is False:
            return
        elif _task == TASK_SAVE:
            self.__save()
        elif _task == TASK_SYLLABIFY:
            self.__syllabify()
        elif _task in TASKS_CHANGING_TOKENS:
            self.__change_tokens()
        else:
            self.__search()

    # -----------------------------------------------------------------------

    def __show_form(self, action: str) -> None:
        """Put in the record the form of an action, with what it proposes.

        :param action: (str) The task of the action

        """
        self.__record.show("asked", action)
        self.__record.show("languages", self.__model.get_langlist())
        try:
            _proposed = self.__get_proposed(action)
        except Exception as e:
            logging.error("The form of the action could not be filled in: {}".format(e))
            self.__record.show("error", MSG_NOT_READ)
            return

        self.__record.show("proposed", _proposed)
        self.__record.show("form", action)
        if action in (TASK_CHANGE_PRONUNCIATION, TASK_REMOVE_PRONUNCIATION):
            if len(_proposed["token"]) > 0 and len(_proposed["variants"]) == 0:
                self.__record.show("error", MSG_NO_TOKEN.format(_proposed["token"]))

    # -----------------------------------------------------------------------

    def __get_answer(self) -> dict:
        """Return what the page receives, written by the view from the record.

        :return: (dict) As get_changed() says it

        """
        _shown = self.__record.get_to_be_shown()
        _answer = dict()
        if "form" in _shown:
            _answer["form"] = self.__view.get_form(self.__record).serialize()

        if "error" in _shown:
            _answer["error"] = _shown["error"]
        elif "progress" in _shown:
            _answer["progress"] = self.__view.get_progress(self.__record).serialize()
            _answer["record"] = self.__get_transmitted()
        elif "question" in _shown or "result" in _shown:
            _answer["dialog"] = self.__view.get_dialog(self.__record).serialize()
        elif "written" in _shown and len(_shown["written"]["address"]) > 0:
            _name = os.path.basename(_shown["written"]["filename"])
            _answer["page"] = self.__record.serialize_written_file(_name)
        elif "written" in _shown:
            _answer["dialog"] = self.__view.get_dialog(self.__record).serialize()
            if "saved" in _shown:
                _answer["footer"] = self.__view.get_footer(self.__record).serialize()
        elif "pronunciations" in _shown:
            _answer["table"] = self.__view.get_table(self.__record).serialize()
            _answer["record"] = self.__get_transmitted()
        elif "rows" in _shown:
            _answer["rows"] = list()
            for _token, _after, _rows in self.__view.get_rows(self.__record):
                _answer["rows"].append({"token": _token, "after": _after, "rows": _rows})
            _answer["relevant"] = self.__get_relevant_buttons()
            _answer["footer"] = self.__view.get_footer(self.__record).serialize()
            if "proposed" in _shown:
                _answer["form"] = self.__view.get_form(self.__record).serialize()
            if "info" in _shown:
                _answer["info"] = _shown["info"]

        return _answer

    # -----------------------------------------------------------------------

    def __get_transmitted(self) -> dict:
        """Return what the page transmits from then on, but the name of the process, which its dialog holds.

        :return: (dict) One entry per name of field

        """
        _transmitted = self.__record.serialize()
        _transmitted.pop(PROCESS_FIELD, "")

        return _transmitted

    # -----------------------------------------------------------------------

    def __get_action_of_form(self) -> str:
        """Return the action whose form the user asked for.

        :return: (str) The task of the action, empty if the user did not ask for a form

        """
        _task = self.__record.get_task()
        if _task in (TASK_OPEN, TASK_CREATE):
            return _task
        for _action in TASKS_WITH_FORM:
            if _task in (TASKS_WITH_FORM[_action], TASKS_WITH_NEXT_FORM.get(_action)):
                return _action

        return ""

    # -----------------------------------------------------------------------

    def __has_removed(self) -> bool:
        """Return True if the history holds at least one removed token (bool)."""
        try:
            return len(self.__model.read_history()) > 0
        except Exception as e:
            logging.error("The history of the dictionary could not be read: {}".format(e))

        return False

    # -----------------------------------------------------------------------

    def __get_relevant_buttons(self) -> list:
        """Return the values of the buttons of the actions whose preconditions hold (list of str)."""
        _values = list()
        for _task in self.get_relevant_actions():
            _values.append(TASKS_WITH_FORM.get(_task, _task))

        return _values

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_domain(task: str) -> str:
        """Return the domain of the action of a task.

        :param task: (str) The task
        :return: (str) One of DOMAINS, empty if the action is one of the menu

        """
        for _domain in DOMAINS:
            if task in DOMAINS[_domain]:
                return _domain

        return ""

    # -----------------------------------------------------------------------

    def __get_proposed(self, task: str) -> dict:
        """Return what the form of an action proposes.

        :param task: (str) The task of the action
        :return: (dict) The languages, or the units and the relevant ones, or the thresholds, or the removed
            tokens, or what the user wrote with what the change needs, or nothing

        """
        if task == TASK_SYLLABIFY:
            return self.__get_proposed_languages()
        if task == TASK_DISTRIBUTION:
            return {"units": self.__model.get_units(), "relevant_units": self.__get_relevant_units()}
        if task == TASK_SUSPICIOUS:
            return {"thresholds": self.__model.get_default_thresholds()}
        if task == TASK_RESTORE:
            return {"removed": self.__model.read_history()}
        if task in TASKS_CHANGING_TOKENS:
            return self.__get_proposed_change(task)

        return dict()

    # -----------------------------------------------------------------------

    def __get_proposed_languages(self) -> dict:
        """Return the languages SPPAS syllabifies, the one of the dictionary first.

        A new language is found by its code. The language which is chosen is
        the first one.

        :raises: IOError: The state of the dictionary cannot be read
        :return: (dict) The languages, and the one which is chosen

        """
        _filename, _saved, _language, _code = self.__model.read_state()
        if len(_code) > 0:
            _language = _code
        _languages = self.__model.get_syll_langlist()
        if _language in _languages:
            _languages.remove(_language)
            _languages.insert(0, _language)

        return {"languages": _languages, "language": _languages[0]}

    # -----------------------------------------------------------------------

    def __get_proposed_change(self, task: str) -> dict:
        """Return what the form of an action which changes the dictionary proposes.

        The form is empty when the user asks for it. It holds what the user
        wrote when it is asked for again, or when the action is done.

        :param task: (str) The task of the action
        :return: (dict) What the fields hold, the pronunciations of the token, and the phonemes of the dictionary

        """
        _proposed = {"token": "", "pronunciation": "", "new": "", "pronunciations": [""], "variants": list(),
                     "phonemes": list()}
        if self.__record.get_task() != TASKS_WITH_FORM[task]:
            _proposed["token"] = self.__record.get_token()
            _proposed["pronunciation"] = self.__record.get_pronunciation()
            _proposed["new"] = self.__record.get_new_pronunciation()
            _proposed["pronunciations"] = list(self.__record.get_pronunciations())
            if self.__record.get_task() == TASKS_WITH_NEXT_FORM.get(task) or len(_proposed["pronunciations"]) == 0:
                _proposed["pronunciations"].append("")

        if task in (TASK_CHANGE_PRONUNCIATION, TASK_REMOVE_PRONUNCIATION) and len(_proposed["token"]) > 0:
            _dictionary = self.__model.read_dictionary()
            if _proposed["token"] in _dictionary:
                for _row in self.__get_token_rows(_dictionary, _proposed["token"]):
                    _proposed["variants"].append(_row[1])

        if task in (TASK_ADD_TOKEN, TASK_ADD_PRONUNCIATION, TASK_CHANGE_PRONUNCIATION):
            _proposed["phonemes"] = self.__model.get_dictionary_phonemes()

        return _proposed

    # -----------------------------------------------------------------------

    def __get_relevant_units(self) -> list:
        """Return the units a distribution can be computed over.

        A unit other than the phoneme requires that the dictionary is
        syllabified.

        :return: (list of str)

        """
        try:
            if self.__model.is_syllabified() is True:
                return self.__model.get_units()
        except Exception as e:
            logging.error("The syllables of the dictionary could not be read: {}".format(e))

        return [UNIT_PHONEMES]

    # -----------------------------------------------------------------------

    def __syllabify(self) -> None:
        """Start the process which syllabifies the dictionary, with the rules of the language the user chose."""
        if (self.__record.get_language() in self.__model.get_syll_langlist()) is False:
            self.__record.show("error", MSG_NO_SYLLABIFICATION)
            return

        self.__start(self.__model.syllabify, (self.__record.get_language(),), MSG_SYLLABIFYING)

    # -----------------------------------------------------------------------

    def __save(self) -> None:
        """Save the dictionary, once the user has answered yes when it is a dictionary of SPPAS which is replaced."""
        try:
            if self.__can_replace_reference() is False:
                return
            _filename = self.__model.save()
            self.__show_written(_filename)
            self.__show_state()
        except Exception as e:
            logging.error("The dictionary could not be saved: {}".format(e))
            self.__record.show("error", MSG_NOT_SAVED)

    # -----------------------------------------------------------------------

    def __can_replace_reference(self) -> bool:
        """Return True if the dictionary can be saved in its file.

        When it is the one of a dictionary of SPPAS, the user is asked first,
        and nothing is saved without a yes. Online, no file is replaced.

        :raises: IOError: The state of the dictionary cannot be read
        :return: (bool)

        """
        if swapp_settings.served_locally is False or self.__record.get_answer() == ANSWER_YES:
            return True
        if self.__record.get_answer() == ANSWER_NO:
            return False

        _filename, _saved, _language, _code = self.__model.read_state()
        if self.__is_reference(_filename) is False:
            return True

        self.__record.show("question", MSG_REPLACE_REFERENCE.format(os.path.basename(_filename)))
        return False

    # -----------------------------------------------------------------------

    def __is_reference(self, filename: str) -> bool:
        """Return True if a file is the one of a dictionary of SPPAS, whatever the language.

        :param filename: (str) Name of the file, with its path
        :return: (bool) False if the file is no longer there

        """
        if os.path.exists(filename) is False:
            return False

        for _language in self.__model.get_langlist():
            if os.path.samefile(filename, self.__model.get_langresource(_language)) is True:
                return True

        return False

    # -----------------------------------------------------------------------

    def __search(self) -> None:
        """Look up the token the user asked for, or start the process of the search they asked for."""
        _task = self.__record.get_task()
        if _task == TASK_LOOK_UP:
            self.__look_up()
            return

        _given = self.__get_given(_task)
        if _task == TASK_DISTRIBUTION:
            # The dictionary is read only for a unit which requires that it is syllabified.
            if _given["unit"] != UNIT_PHONEMES and (_given["unit"] in self.__get_relevant_units()) is False:
                return
            if _given["n"] < 1:
                self.__record.show("error", MSG_WRONG_N)
                return
        if _task == TASK_SUSPICIOUS and len(_given) == 0:
            self.__record.show("error", MSG_WRONG_THRESHOLDS)
            return
        if _task == TASK_PRONUNCIATION_NEIGHBORS and self.__has_token(_given["token"]) is False:
            return

        self.__start(self.__model.perform, (_task, _given), swappResultDialog.get_summary(_task, _given))

    # -----------------------------------------------------------------------

    def __has_token(self, token: str) -> bool:
        """Return True if the dictionary contains a token.

        :param token: (str) The token
        :return: (bool) False if it does not, or if it can't be read, and why is put in the record

        """
        try:
            if token in self.__model.read_dictionary():
                return True
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.show("error", MSG_NOT_READ)
            return False

        self.__record.show("error", MSG_NO_TOKEN.format(token))
        return False

    # -----------------------------------------------------------------------

    def __look_up(self) -> None:
        """Look up the token the user asked for, and put in the record what was found, or why it failed."""
        try:
            _rows = self.__model.look_up(self.__record.get_token())
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.show("error", MSG_NOT_READ)
            return

        self.__show_result(TASK_LOOK_UP, _rows, len(_rows), True)

    # -----------------------------------------------------------------------

    def __get_given(self, task: str) -> dict:
        """Return what a search is given, among what the user gave.

        :param task: (str) The task of the search
        :return: (dict) "token", or "n" and "unit", or "limit" for the minimal pairs, or the thresholds, or nothing

        """
        if task in (TASK_LOOK_UP, TASK_ORTHOGRAPHIC_NEIGHBORS, TASK_PRONUNCIATION_NEIGHBORS):
            return {"token": self.__record.get_token()}
        if task == TASK_DISTRIBUTION:
            return {"n": self.__record.get_n(), "unit": self.__record.get_unit()}
        if task == TASK_MINIMAL_PAIRS:
            return {"limit": swappTailorphonController.__get_limit()}
        if task == TASK_SUSPICIOUS:
            return self.__record.get_thresholds()

        return dict()

    # -----------------------------------------------------------------------

    def __show_found(self) -> None:
        """Put in the record what the process of a search found, or that it could not be performed."""
        if self.__show_last_result(self.__record.get_task()) is False:
            self.__record.show("error", MSG_NOT_PERFORMED)

    # -----------------------------------------------------------------------

    def __show_last_result(self, task: str) -> bool:
        """Put in the record the last result, which is the one of a search, and no other.

        :param task: (str) The task of the search
        :return: (bool) False if it can't be read, or if it is the result of another search

        """
        try:
            _found_by, _searched, _found = self.__model.read_result()
        except Exception as e:
            logging.error("The result could not be read: {}".format(e))
            return False
        if _found_by != task or _searched != self.__get_given(task):
            logging.error("The result is the one of {}, and not of {}".format(_found_by, task))
            return False

        if isinstance(_found, dict) is True:
            self.__show_result(task, list(), _found["pairs"], self.__model.accepts_size(_found["size"]))
        else:
            self.__show_result(task, _found, len(_found), True)
        return True

    # -----------------------------------------------------------------------

    def __save_result(self) -> None:
        """Save the result the user sees in the file they give, or start the process which finds it again.

        The result is the one of the task the dialog transmits, and no other.
        The minimal pairs which were only counted are found again.

        """
        if self.__record.is_open() is False:
            return
        _refused = self.__get_refused_file()
        if len(_refused) > 0:
            self.__record.show("error", _refused)
            return

        _task = self.__record.get_result_task()
        _given = self.__get_given(_task)
        _file = {"path": self.__record.get_path(), "name": self.__record.get_name()}
        try:
            _found_by, _searched, _found = self.__model.read_result()
            if _found_by == _task and _searched == _given and isinstance(_found, dict) is True:
                if self.__model.accepts_size(_found["size"]) is False:
                    self.__record.show("error", MSG_TOO_LARGE)
                    return
                self.__start(self.__model.perform, (TASK_SAVE_RESULT, _file), MSG_SAVE_RESULT)
                return
            _filename = self.__model.export_result(_task, _given, RESULT_COLUMNS[_task], _file["path"], _file["name"])
            self.__show_written(_filename)
        except FileExistsError:
            self.__record.show("error", MSG_FILE_EXISTS.format(_file["name"]))
        except Exception as e:
            logging.error("The result could not be saved: {}".format(e))
            self.__record.show("error", MSG_RESULT_NOT_SAVED)

    # -----------------------------------------------------------------------

    def __get_refused_file(self) -> str:
        """Return why a result can't be saved in the file the user gave.

        Online, the file is downloaded: only its name is given, and no file of
        the user is replaced.

        :return: (str) Empty if it can

        """
        _name = self.__record.get_name()
        if _name in ("", os.curdir, os.pardir) or os.path.basename(_name) != _name:
            return MSG_WRONG_FILE_NAME
        if swapp_settings.served_locally is False:
            return ""

        if os.path.isdir(self.__record.get_path()) is False:
            return MSG_NO_PATH
        if os.path.exists(os.path.join(self.__record.get_path(), _name)) is True:
            return MSG_FILE_EXISTS.format(_name)

        return ""

    # -----------------------------------------------------------------------

    def __show_saved_pairs(self) -> None:
        """Put in the record the file the process wrote the minimal pairs in, once it is given back."""
        try:
            _found_by, _searched, _found = self.__model.read_result()
            self.__model.give_back(_found["filename"])
            self.__show_written(_found["filename"])
        except Exception as e:
            logging.error("The file of the minimal pairs could not be given back: {}".format(e))
            self.__record.show("error", MSG_RESULT_NOT_SAVED)

    # -----------------------------------------------------------------------

    def __show_download(self) -> None:
        """Put in the record the file the page is asked for to download, and the result it was written with.

        Locally, nothing is downloaded.

        """
        if swapp_settings.served_locally is True:
            return

        self.__show_written(self.__record.get_written_file())
        if self.__record.get_task() == TASK_SAVE_RESULT:
            self.__show_last_result(self.__record.get_result_task())

    # -----------------------------------------------------------------------

    def __show_written(self, filename: str) -> None:
        """Put in the record a file which was written for the user, and the address it is downloaded at.

        :param filename: (str) Name of the file, with its path

        """
        self.__record.show("written", {"filename": filename, "address": self.__model.get_address(filename)})

    # -----------------------------------------------------------------------

    def __change_tokens(self) -> None:
        """Do the change of tokens or pronunciations the user asked for.

        The rows of these tokens and the state of the file are put in the
        record, with the form when what it proposes has changed.

        """
        _task = self.__record.get_task()
        _token = self.__record.get_token()
        _pronunciation = self.__record.get_pronunciation()
        _operations = {
            TASK_ADD_TOKEN: (self.__model.add_token, (_token, self.__record.get_pronunciations())),
            TASK_REMOVE_TOKEN: (self.__model.remove_token, (_token,)),
            TASK_ADD_PRONUNCIATION: (self.__model.add_pronunciation, (_token, _pronunciation)),
            TASK_CHANGE_PRONUNCIATION: (self.__model.change_pronunciation,
                                        (_token, _pronunciation, self.__record.get_new_pronunciation())),
            TASK_REMOVE_PRONUNCIATION: (self.__model.remove_pronunciation, (_token, _pronunciation)),
            TASK_RESTORE: (self.__model.restore, (self.__record.get_rank(),))
        }
        _operation, _given = _operations[_task]

        try:
            _former = self.__get_proposed(_task)
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.show("error", MSG_NOT_READ)
            return

        _returned = self.__change(_operation, _given)
        if "error" in self.__record.get_to_be_shown():
            return

        _tokens = [sppasDictPron.format_token(_token)]
        if _task == TASK_RESTORE:
            _tokens = _returned
        if _task == TASK_ADD_TOKEN:
            self.__show_ignored(_returned)

        try:
            self.__show_rows(_tokens)
            self.__show_state()
            _proposed = self.__get_proposed(_task)
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.show("error", MSG_NOT_READ)
            return

        if _task == TASK_CHANGE_PRONUNCIATION:
            # The pronunciation the user chose is the one which was changed.
            _proposed["pronunciation"] = _returned[2]
        if _proposed != _former:
            self.__record.show("asked", _task)
            self.__record.show("proposed", _proposed)

    # -----------------------------------------------------------------------

    def __show_rows(self, tokens: list) -> None:
        """Put in the record the rows of tokens, as the dictionary has them now.

        Nothing is read when a token was removed: it has no row any more.

        :param tokens: (list of str) The tokens which changed
        :raises: IOError: The dictionary cannot be read

        """
        _rows = list()
        if self.__record.get_task() == TASK_REMOVE_TOKEN:
            for _token in tokens:
                _rows.append((_token, "", list()))
            self.__record.show("rows", _rows)
            return

        _dictionary = self.__model.read_dictionary()
        for _token in tokens:
            if (_token in _dictionary) is False:
                _rows.append((_token, "", list()))
        _after = ""
        for _token in _dictionary:
            if _token in tokens:
                _rows.append((_token, _after, self.__get_token_rows(_dictionary, _token)))
            _after = _token
        self.__record.show("rows", _rows)

    # -----------------------------------------------------------------------

    def __show_ignored(self, ignored: list) -> None:
        """Put in the record the pronunciations of a new token which were ignored, if any.

        :param ignored: (list of str) An empty string, or the pronunciation given again

        """
        _texts = list()
        for _pronunciation in ignored:
            _text = MSG_IGNORED_EMPTY
            if len(_pronunciation) > 0:
                _text = MSG_IGNORED_TWICE.format(_pronunciation)
            if (_text in _texts) is False:
                _texts.append(_text)
        if len(_texts) > 0:
            self.__record.show("info", " ".join(_texts))

    # -----------------------------------------------------------------------

    def __change(self, operation, given: tuple):
        """Change the dictionary, and put in the record why it is not changed, if so.

        :param operation: (callable) The operation of the model
        :param given: (tuple) What this operation is given
        :return: What the operation returns, None when it is refused or when it fails

        """
        try:
            return operation(*given)
        except sppasKeyError:
            self.__record.show("error", MSG_NO_TOKEN.format(self.__record.get_token()))
        except swappRefusedModification as e:
            self.__record.show("error", str(e))
        except IndexRangeException:
            self.__record.show("error", MSG_NOT_IN_HISTORY)
        except Exception as e:
            logging.error("The dictionary could not be changed: {}".format(e))
            self.__record.show("error", MSG_NOT_WRITTEN)

        return None

    # -----------------------------------------------------------------------

    def __show_result(self, task: str, rows: list, found: int, accepted: bool) -> None:
        """Put in the record what a search found.

        :param task: (str) The task of the search
        :param rows: (list of tuple) What is shown, one string per column each
        :param found: (int) How many rows the search found
        :param accepted: (bool) False when the file which would have them all is too large to be saved

        """
        self.__record.show("result", {"task": task, "given": self.__get_given(task),
                                      "columns": RESULT_COLUMNS[task], "rows": rows, "found": found,
                                      "accepted": accepted, "local": swapp_settings.served_locally})

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_limit() -> int:
        """Return the number of minimal pairs above which they are only counted, for the server of the page (int)."""
        if swapp_settings.served_locally is True:
            return MINIMAL_PAIRS_LOCAL

        return MINIMAL_PAIRS_ONLINE

    # -----------------------------------------------------------------------

    def __open(self) -> None:
        """Load the reference dictionary of the language the user chose."""
        if self.__can_replace() is False:
            return

        _source = self.__model.get_langresource(self.__record.get_language())
        if len(_source) == 0:
            self.__record.show("error", MSG_NO_REFERENCE)
            return

        if self.__make_folder() is True:
            self.__load(_source)

    # -----------------------------------------------------------------------

    def __prepare_import(self) -> None:
        """Ask for the folder of the session, before the user imports a dictionary.

        A dictionary is imported only when the server is the local one. When
        this machine has no window to choose a file, the section of the files
        asks for it.

        """
        if (TASK_IMPORT in self.get_relevant_actions()) is False:
            return

        if self.__make_folder() is True and self.__model.has_file_chooser() is False:
            self.__model.ask_for_one_file()

    # -----------------------------------------------------------------------

    def __import(self) -> None:
        """Ask the user for a file, and load it, written for the language they gave.

        A dictionary is imported only when the server is the local one, and
        when its language is one of SPPAS, or a new one whose code is not the
        one of a language of SPPAS. The window to choose the file is opened
        only then: nothing is done when it is closed without any file. Without
        this window, the file is the one given in the section of the files.

        """
        if (TASK_IMPORT in self.get_relevant_actions()) is False:
            return
        if self.__can_replace() is False:
            return

        _refused = self.__get_refused_language()
        if len(_refused) > 0:
            self.__record.show("error", _refused)
            return
        if self.__make_folder() is False:
            return

        if self.__model.has_file_chooser() is True:
            self.__model.ask_for_one_file()
        _given = self.__model.get_given_files()
        if len(_given) == 1:
            self.__load(_given[0])
        elif self.__model.has_file_chooser() is False:
            self.__record.show("error", MSG_ONE_EXPECTED)

    # -----------------------------------------------------------------------

    def __get_refused_language(self) -> str:
        """Return why a dictionary can't be imported for the language the user gave.

        Two codes which differ only by the case are the same one: their files
        can be the same file.

        :return: (str) Empty if it can

        """
        _languages = self.__model.get_langlist()
        if self.__record.is_new_language() is False:
            if (self.__record.get_language() in _languages) is False:
                return MSG_NO_LANGUAGE
            return ""

        if len(self.__record.get_code()) == 0:
            return MSG_NO_CODE
        if re.fullmatch(CODE_PATTERN, self.__record.get_code()) is None:
            return MSG_WRONG_CODE
        for _language in _languages:
            if _language.lower() == self.__record.get_code().lower():
                return MSG_LANGUAGE_EXISTS.format(_language)

        return ""

    # -----------------------------------------------------------------------

    def __can_replace(self) -> bool:
        """Return True if another dictionary can take the place of the one that is open.

        When this one has changes that are not saved, the user is asked first,
        and nothing is replaced until they answer yes. Nothing is replaced
        either when it can't be read, which is said. When it no longer stands
        in the folder of the session, there is nothing to replace.

        :return: (bool) True when no dictionary is open

        """
        if self.__record.is_open() is False or self.__record.get_answer() == ANSWER_YES:
            return True
        if self.__record.get_answer() == ANSWER_NO:
            return False
        if self.__model.has_dictionary() is False:
            return True

        try:
            _filename, _saved, _language, _code = self.__model.read_state()
        except Exception as e:
            logging.error("The state of the dictionary could not be read: {}".format(e))
            self.__record.show("error", MSG_NOT_READ)
            return False

        if _saved is False:
            self.__record.show("question", MSG_REPLACE)
        return _saved

    # -----------------------------------------------------------------------

    def __make_folder(self) -> bool:
        """Ask for the folder of the session, when there is none yet, and put its name in the record.

        :return: (bool) False when there is none, and why is put in the record

        """
        try:
            _folder = self.__model.make_folder()
        except OSError as e:
            logging.error("The folder of the session could not be made: {}".format(e))
            self.__record.show("error", MSG_NO_FOLDER)
            return False
        if len(_folder) == 0:
            self.__record.show("error", MSG_NO_DEPOSIT_FOLDER)
            return False

        self.__record.set_deposit_folder(_folder)
        return True

    # -----------------------------------------------------------------------

    def __load(self, source: str) -> None:
        """Start the process which loads a dictionary in the folder of the session, for the language of the record.

        :param source: (str) Name of the file of the dictionary, with its path

        """
        self.__start(self.__model.tailor, (source, self.__record.get_language(), self.__record.get_code()),
                     self.__model.get_loading_message(source))

    # -----------------------------------------------------------------------

    def __start(self, operation, given: tuple, label: str) -> None:
        """Start a long process, and put in the record its progress, or that it could not be started.

        :param operation: (callable) The operation of the model which is performed
        :param given: (tuple) What this operation is given, but the progress
        :param label: (str) What the progress measures

        """
        try:
            _process = swappProcess.start(operation, given)
        except OSError as e:
            logging.error("The process could not be started: {}".format(e))
            self.__record.show("error", MSG_NOT_PERFORMED)
            return

        self.__record.set_process(_process.get_name())
        self.__show_progress(label)

    # -----------------------------------------------------------------------

    def __show_running(self) -> None:
        """Put in the record the progress of the process the page follows, as it says it itself."""
        _percent, _header, _text, _finished = swappProcess(self.__record.get_process()).read()
        self.__show_progress(_header)

    # -----------------------------------------------------------------------

    def __show_progress(self, label: str) -> None:
        """Put in the record the progress of the process, and how the page asks for what it gave.

        A search, the syllabification, or saving a result, leaves the page
        the same. The page is asked for otherwise: its dictionary is a new one.

        :param label: (str) What the progress measures

        """
        _event = "event_bake"
        _task = self.__record.get_task()
        if _task in RESULT_COLUMNS or _task in (TASK_SYLLABIFY, TASK_SAVE_RESULT):
            _event = "event_name"
        self.__record.show("progress", {"label": label, "event": _event})

    # -----------------------------------------------------------------------

    def __end_process(self) -> bool:
        """Forget the process which has ended, and put in the record why it failed, if so.

        The dictionary which was open, if any, still is when it failed.

        :return: (bool) True if it succeeded

        """
        try:
            _percent, _header, _text, _finished = swappProcess(self.__record.get_process()).read()
        except ValueError as e:
            logging.error(str(e))
            _text = ""
        self.__record.set_process("")
        self.__record.set_open(self.__model.has_dictionary())

        if len(_text) > 0:
            self.__record.show("error", _text)
            return False
        return True

    # -----------------------------------------------------------------------

    def __end_loading(self) -> str:
        """End the process which has ended, for the page which is asked for then.

        The table shows the dictionary with its syllables if it has some: the
        one which was just loaded has none. It shows what it showed when the
        dictionary could not be loaded.

        :return: (str) The task of the action whose form stays, empty when the dictionary was loaded

        """
        if self.__end_process() is True:
            self.__record.set_shown_task(self.__get_task_to_show())
            return ""

        if self.__record.get_task() == TASK_TAILOR:
            return TASK_OPEN
        if self.__record.get_task() == TASK_TAILOR_FILE:
            return TASK_IMPORT
        return ""

    # -----------------------------------------------------------------------

    def __show_what_process_gave(self) -> None:
        """Put in the record what the process which has ended gave, or why it failed."""
        if self.__end_process() is False:
            return

        if self.__record.get_task() == TASK_SYLLABIFY:
            self.__record.set_shown_task(TASK_SYLLABIFY)
            self.__show_dictionary()
        elif self.__record.get_task() == TASK_SAVE_RESULT:
            self.__show_saved_pairs()
        elif self.__record.get_task() in RESULT_COLUMNS:
            self.__show_found()

    # -----------------------------------------------------------------------

    def __get_task_to_show(self) -> str:
        """Return the task which gives what the table shows once a process has succeeded.

        :return: (str) TASK_SYLLABIFY if the dictionary is syllabified, empty otherwise

        """
        try:
            if self.__model.is_syllabified() is True:
                return TASK_SYLLABIFY
        except Exception as e:
            logging.error("The syllables of the dictionary could not be read: {}".format(e))

        return ""

    # -----------------------------------------------------------------------

    def __show_dictionary(self) -> None:
        """Put in the record the dictionary of the session, and the state of its file.

        When SPPAS has no more the rules it was syllabified with, it is said,
        and the dictionary is shown alone.

        """
        try:
            self.__show_state()
            _dictionary = self.__model.read_dictionary()
            try:
                _rows = self.__get_pronunciations(_dictionary)
            except (sppasKeyError, sppasValueError) as e:
                logging.error("The syllables of the dictionary can't be shown: {}".format(e))
                self.__record.show("error", MSG_NO_RULES)
                self.__record.set_shown_task("")
                _rows = self.__get_pronunciations(_dictionary)
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.show("error", MSG_NOT_READ)
            self.__record.set_open(False)
            return

        self.__record.show("pronunciations", _rows)

    # -----------------------------------------------------------------------

    def __show_state(self) -> None:
        """Put in the record the name of the file of the dictionary, and whether it is saved.

        The name of the file is shown with its path when the server is the
        local one, and alone otherwise.

        :raises: IOError: The state of the dictionary cannot be read

        """
        _filename, _saved, _language, _code = self.__model.read_state()
        if swapp_settings.served_locally is False:
            _filename = os.path.basename(_filename)
        self.__record.show("filename", _filename)
        self.__record.show("saved", _saved)

    # -----------------------------------------------------------------------

    def __get_pronunciations(self, dictionary: sppasDictPron) -> list:
        """Return the pronunciations of a dictionary, each one with its token, and the columns the table shows.

        :param dictionary: (sppasDictPron) The dictionary
        :raises: IOError: The syllables cannot be read
        :raises: sppasKeyError: The table shows the syllables, and there is none
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :return: (list of tuple) A token and one of its pronunciations each, with its syllables if they are shown

        """
        if self.__record.get_shown_task() == TASK_SYLLABIFY:
            return self.__model.get_syllabified(list(dictionary))

        _pronunciations = list()
        for _token in dictionary:
            _pronunciations.extend(self.__get_token_rows(dictionary, _token))

        return _pronunciations

    # -----------------------------------------------------------------------

    def __get_token_rows(self, dictionary: sppasDictPron, token: str) -> list:
        """Return the rows of a token of a dictionary, with the columns the table shows.

        :param dictionary: (sppasDictPron) The dictionary
        :param token: (str) One of its tokens
        :raises: IOError: The syllables cannot be read
        :raises: sppasKeyError: The table shows the syllables, and there is none
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :return: (list of tuple) The token and one of its pronunciations each, with its syllables if they are shown

        """
        if self.__record.get_shown_task() == TASK_SYLLABIFY:
            return self.__model.get_syllabified([token])

        _rows = list()
        for _pronunciation in dictionary.get(token).split(separators.variants):
            _rows.append((token, _pronunciation))

        return _rows
