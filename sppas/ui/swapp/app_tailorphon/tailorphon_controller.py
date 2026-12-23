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
from sppas.src.analysis.dictpronstats import FEWER
from sppas.src.resources import sppasDictPron
from sppas.ui import _

from ..swapp_core.swappsg import swapp_settings
from ..swapp_base.swapp_process import swappProcess
from ..services.files import swappFilesManager
from ..services.files.files_provision import MSG_NO_DEPOSIT_FOLDER
from ..services.files.files_view import MSG_ONE_EXPECTED

from .tailorphon_consultation import UNIT_PHONEMES
from .tailorphon_model import swappTailorphonModel
from .tailorphon_modification import swappRefusedModification
from .tailorphon_panels import MSG_NO_TOKEN
from .tailorphon_panels import MSG_PRONUNCIATION
from .tailorphon_panels import MSG_TOKEN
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
from .tailorphon_record import TASK_DISTRIBUTION
from .tailorphon_record import TASK_HOMOPHONES
from .tailorphon_record import TASK_MINIMAL_PAIRS
from .tailorphon_record import TASK_ORTHOGRAPHIC_NEIGHBORS
from .tailorphon_record import TASK_PRONUNCIATION_NEIGHBORS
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

MSG_NO_REFERENCE = _("SPPAS provides no dictionary for this language.")
MSG_NO_LANGUAGE = _("Choose the language of the dictionary, or give a new one.")
MSG_NO_NAME_OR_CODE = _("A new language must have a name and a code.")
MSG_WRONG_CODE = _("The code of a language has at most 8 characters: letters without accent, digits and \"_\".")
MSG_LANGUAGE_EXISTS = _("SPPAS already provides a language with the code \"{:s}\".")
MSG_NO_FOLDER = _("The folder of the dictionary could not be created.")
MSG_NOT_READ = _("The dictionary can no longer be read. Open it again.")
MSG_REPLACE = _("The dictionary that is open has changes that are not saved. Do you want to replace it?")
MSG_WRONG_N = _("n has to be an integer, and at least 1.")
MSG_WRONG_THRESHOLDS = _("Each threshold has to be a number.")
MSG_NOT_WRITTEN = _("The dictionary could not be changed. It stays as it was.")
MSG_IGNORED_EMPTY = _("An empty pronunciation was ignored.")
MSG_IGNORED_TWICE = _("The pronunciation \"{:s}\" was given more than once: it was added only once.")
MSG_NOT_IN_HISTORY = _("This token is no longer among the removed ones.")
MSG_NO_RULES = _("SPPAS no longer provides the rules the dictionary was syllabified with.")

# Why a pronunciation is suspicious.
MSG_ONE_PHONEME = _("1 phoneme")
MSG_PHONEMES = _("{:d} phonemes")
MSG_ONE_CHARACTER = _("1 character")
MSG_CHARACTERS = _("{:d} characters")
MSG_FEWER = _("{:s} for {:s}: fewer than {:s} times as many")
MSG_MORE = _("{:s} for {:s}: more than {:s} times as many")

# The names of the columns of each result.
RESULT_COLUMNS = {
    TASK_LOOK_UP: (MSG_TOKEN, MSG_PRONUNCIATION),
    TASK_DISTRIBUTION: (_("N-gram"), _("Occurrences")),
    TASK_HOMOPHONES: (MSG_PRONUNCIATION, MSG_TOKEN),
    TASK_MINIMAL_PAIRS: (_("First token"), _("Its pronunciation"), _("Second token"), _("Its pronunciation")),
    TASK_ORTHOGRAPHIC_NEIGHBORS: (MSG_TOKEN, MSG_PRONUNCIATION),
    TASK_PRONUNCIATION_NEIGHBORS: (MSG_TOKEN, MSG_PRONUNCIATION),
    TASK_SUSPICIOUS: (MSG_TOKEN, MSG_PRONUNCIATION, _("Why"))
}

# The number of minimal pairs above which none is shown.
MINIMAL_PAIRS_ONLINE = 300
MINIMAL_PAIRS_LOCAL = 50000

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
        """Rebuild the record from what a page sent, and do the task it asks.

        While a dictionary is loading, its progress is shown and no task is
        done. The task of an action which leaves the page the same is done by
        get_changed().

        :param events: (dict) What a page sent

        """
        self.__record = swappTailorphonRecord()
        self.__record.parse(events)
        self.__model = swappTailorphonModel(self.__manager, self.__record.get_deposit_folder())

        if self.is_loading() is True:
            _percent, _header, _text, _finished = swappProcess(self.__record.get_process()).read()
            self.__record.show("loading", _header)
            return

        if len(self.__record.get_process()) > 0:
            self.__end_loading()

        if self.__record.get_task() == TASK_TAILOR:
            self.__open()

        elif self.__record.get_task() == TASK_IMPORT:
            self.__ask_for_file()

        elif self.__record.get_task() == TASK_TAILOR_FILE:
            self.__import()

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build its tree from the record.

        The dictionary of the session, the actions which are relevant, the
        task the user asked for, its domain and what its form proposes, the
        languages SPPAS provides, and whether the user asked to import a
        dictionary, to open one or to create one, are put in the record first.
        The form to import a dictionary, or to open one, stays when what it
        asked was refused, and the one to import a dictionary has then the
        language the user gave. An action which is not relevant shows nothing.

        """
        if self.__shows_loading() is False and self.__record.is_open() is True:
            self.__show_dictionary()

        _relevant = self.get_relevant_actions()
        _task = self.__record.get_task()
        if _task == TASK_TAILOR:
            _task = TASK_OPEN
        elif _task == TASK_TAILOR_FILE:
            _task = TASK_IMPORT
        if (_task in _relevant) is False:
            _task = ""

        self.__record.show("relevant", _relevant)
        self.__record.show("asked", _task)
        self.__record.show("languages", self.__model.get_langlist())
        self.__record.show("importing", _task == TASK_IMPORT)
        if self.__record.get_task() == TASK_TAILOR_FILE:
            self.__record.show("given", {"new": self.__record.is_new_language(),
                                         "language": self.__record.get_language(),
                                         "code": self.__record.get_code()})
        self.__record.show("opening", _task == TASK_OPEN)
        self.__record.show("creating", _task == TASK_CREATE)
        self.__record.show("open", self.__record.is_open() is True and self.__shows_loading() is False)
        self.__record.show("domain", swappTailorphonController.__get_domain(_task))
        if _task in TASKS_WITH_FORM:
            self.__record.show("proposed", self.__get_proposed(_task))
        self.__view.populate_tree_content(self.__record)

    # -----------------------------------------------------------------------

    def get_changed(self) -> dict:
        """Do the task of an action which leaves the page the same, and return what it changed.

        Nothing is done when the action is not relevant. When the task asks
        for the form of an action, this form is given. A search changes
        nothing of the dictionary: what it found is shown in a dialog. When
        tokens or pronunciations are changed, the rows of these tokens are
        given, with the token they come after, the actions that are relevant
        then, each one by the value of its button, and the footer of the
        dictionary; the form is given too when what it proposes has changed.

        :return: (dict) The form under "form", or the dialog under "dialog", or what was changed under "rows",
            "relevant" and "footer", with "form" and "info" if any; what was refused or failed under "error"

        """
        _changed = dict()
        _relevant = self.get_relevant_actions()
        _action = self.__get_action_of_form()
        if _action in _relevant:
            self.__record.show("asked", _action)
            self.__record.show("languages", self.__model.get_langlist())
            try:
                _proposed = self.__get_proposed(_action)
                self.__record.show("proposed", _proposed)
                _changed["form"] = self.__view.get_form(self.__record).serialize()
                if _action in (TASK_CHANGE_PRONUNCIATION, TASK_REMOVE_PRONUNCIATION):
                    if len(_proposed["token"]) > 0 and len(_proposed["variants"]) == 0:
                        self.__record.show("error", MSG_NO_TOKEN.format(_proposed["token"]))
            except Exception as e:
                logging.error("The form of the action could not be filled in: {}".format(e))
                self.__record.show("error", MSG_NOT_READ)
        elif self.__record.get_task() in TASKS_CHANGING_TOKENS and self.__record.get_task() in _relevant:
            self.__change_tokens()
        elif self.__record.get_task() in _relevant:
            self.__search()

        _shown = self.__record.get_to_be_shown()
        if "error" in _shown:
            _changed["error"] = _shown["error"]
        elif "result" in _shown:
            _changed["dialog"] = self.__view.get_dialog(self.__record).serialize()
        elif "rows" in _shown:
            _changed["rows"] = list()
            for _token, _after, _rows in self.__view.get_rows(self.__record):
                _changed["rows"].append({"token": _token, "after": _after, "rows": _rows})
            _changed["relevant"] = self.__get_relevant_buttons()
            _changed["footer"] = self.__view.get_footer(self.__record).serialize()
            if "proposed" in _shown:
                _changed["form"] = self.__view.get_form(self.__record).serialize()
            if "info" in _shown:
                _changed["info"] = _shown["info"]

        return _changed

    # -----------------------------------------------------------------------

    def is_loading(self) -> bool:
        """Return True if PF1 or PF2 goes.

        It is read in the file of the process the record names.

        :return: (bool) False when the record names none

        """
        if len(self.__record.get_process()) == 0:
            return False
        try:
            _percent, _header, _text, _finished = swappProcess(self.__record.get_process()).read()
        except ValueError as e:
            logging.error(str(e))
            return False

        return _finished is False

    # -----------------------------------------------------------------------

    def get_relevant_actions(self) -> list:
        """Return the actions whose preconditions hold.

        While a dictionary is loading, no action is relevant. The action to
        import one is relevant only when the server is the local one, and the
        actions to save it, to export it, to search in it and to change it only
        when a dictionary is open. The one to restore a token requires that one
        was removed.

        :return: (list of str) The tasks of the actions

        """
        _relevant = list()
        if self.__shows_loading() is True:
            return _relevant

        if swapp_settings.served_locally is True:
            _relevant.append(TASK_IMPORT)
        _relevant.append(TASK_OPEN)
        _relevant.append(TASK_CREATE)
        if self.__record.is_open() is True:
            _relevant.append(TASK_SAVE)
            _relevant.append(TASK_EXPORT)
            _relevant.extend(RESULT_COLUMNS)
            _relevant.extend((TASK_ADD_TOKEN, TASK_REMOVE_TOKEN, TASK_ADD_PRONUNCIATION, TASK_CHANGE_PRONUNCIATION,
                              TASK_REMOVE_PRONUNCIATION))
            if self.__has_removed() is True:
                _relevant.append(TASK_RESTORE)

        return _relevant

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __shows_loading(self) -> bool:
        """Return True if this request shows the progress of a loading (bool)."""
        return "loading" in self.__record.get_to_be_shown()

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
        :return: (dict) The units and the relevant ones, or the thresholds, or the removed tokens, or what the
            user wrote with what the change needs, or nothing

        """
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
            for _token, _pronunciation in self.__model.look_up(_proposed["token"]):
                _proposed["variants"].append(_pronunciation)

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

    def __search(self) -> None:
        """Do the search the user asked for, and put in the record what it found, or why it failed."""
        _task = self.__record.get_task()
        _token = self.__record.get_token()
        try:
            if _task == TASK_LOOK_UP:
                _rows = self.__model.look_up(_token)
                self.__show_result({"token": _token}, _rows, len(_rows))
            elif _task == TASK_DISTRIBUTION:
                self.__compute_distribution()
            elif _task == TASK_HOMOPHONES:
                _rows = self.__model.get_homophones()
                self.__show_result(dict(), _rows, len(_rows))
            elif _task == TASK_MINIMAL_PAIRS:
                self.__find_minimal_pairs()
            elif _task == TASK_ORTHOGRAPHIC_NEIGHBORS:
                _rows = self.__model.get_orthographic_neighbors(_token)
                self.__show_result({"token": _token}, _rows, len(_rows))
            elif _task == TASK_PRONUNCIATION_NEIGHBORS:
                _rows = self.__model.get_pronunciation_neighbors(_token)
                self.__show_result({"token": _token}, _rows, len(_rows))
            elif _task == TASK_SUSPICIOUS:
                self.__find_suspicious_pronunciations()
        except sppasKeyError:
            self.__record.show("error", MSG_NO_TOKEN.format(_token))
        except sppasValueError as e:
            logging.error("The dictionary could not be searched: {}".format(e))
            self.__record.show("error", MSG_NO_RULES)
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.show("error", MSG_NOT_READ)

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
                _rows.append((_token, _after, swappTailorphonController.__get_token_rows(_dictionary, _token)))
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

    def __show_result(self, given: dict, rows: list, found: int) -> None:
        """Put in the record what a search found.

        :param given: (dict) What the search was given
        :param rows: (list of tuple) What is shown, one string per column each
        :param found: (int) How many rows the search found

        """
        self.__record.show("result", {"given": given, "columns": RESULT_COLUMNS[self.__record.get_task()],
                                      "rows": rows, "found": found})

    # -----------------------------------------------------------------------

    def __compute_distribution(self) -> None:
        """Compute the distribution the user asked for.

        Nothing is computed over a unit which is not relevant.

        """
        _n = self.__record.get_n()
        _unit = self.__record.get_unit()
        if (_unit in self.__get_relevant_units()) is False:
            return
        if _n < 1:
            self.__record.show("error", MSG_WRONG_N)
            return

        _rows = list()
        for _ngram, _occurrences in self.__model.get_distribution(_n, _unit):
            _rows.append((_ngram, str(_occurrences)))
        self.__show_result({"n": _n, "unit": _unit}, _rows, len(_rows))

    # -----------------------------------------------------------------------

    def __find_minimal_pairs(self) -> None:
        """Find the minimal pairs, and only say how many there are when they are too many."""
        _pairs = self.__model.get_minimal_pairs()
        _limit = MINIMAL_PAIRS_ONLINE
        if swapp_settings.served_locally is True:
            _limit = MINIMAL_PAIRS_LOCAL

        _shown = _pairs
        if len(_pairs) > _limit:
            _shown = list()
        self.__show_result(dict(), _shown, len(_pairs))

    # -----------------------------------------------------------------------

    def __find_suspicious_pronunciations(self) -> None:
        """Find the suspicious pronunciations, with why each one is."""
        _thresholds = self.__record.get_thresholds()
        if len(_thresholds) == 0:
            self.__record.show("error", MSG_WRONG_THRESHOLDS)
            return

        _rows = list()
        for _found in self.__model.get_suspicious_pronunciations(_thresholds):
            _token, _pronunciation, _phonemes, _characters, _exceeded = _found
            _why = MSG_MORE
            if _exceeded == FEWER:
                _why = MSG_FEWER
            _counted = MSG_PHONEMES.format(_phonemes)
            if _phonemes == 1:
                _counted = MSG_ONE_PHONEME
            _length = MSG_CHARACTERS.format(_characters)
            if _characters == 1:
                _length = MSG_ONE_CHARACTER
            _rows.append((_token, _pronunciation, _why.format(_counted, _length, str(_thresholds[_exceeded]))))
        self.__show_result(_thresholds, _rows, len(_rows))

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

    def __ask_for_file(self) -> None:
        """Ask the user for the file of the dictionary to import.

        It is asked for only when the server is the local one, and once there
        is a folder of the session.

        """
        if (TASK_IMPORT in self.get_relevant_actions()) is False:
            return

        if self.__make_folder() is True:
            self.__model.ask_for_one_file()

    # -----------------------------------------------------------------------

    def __import(self) -> None:
        """Load the file the user gave, written for the language they gave.

        A dictionary is imported only when the server is the local one, and
        when its language is one of SPPAS, or a new one whose code is not the
        one of a language of SPPAS.

        """
        if (TASK_IMPORT in self.get_relevant_actions()) is False:
            return
        if self.__can_replace() is False:
            return

        _given = self.__model.get_given_files()
        if len(_given) != 1:
            self.__record.show("error", MSG_ONE_EXPECTED)
            return

        _refused = self.__get_refused_language()
        if len(_refused) > 0:
            self.__record.show("error", _refused)
            return

        if self.__make_folder() is True:
            self.__load(_given[0])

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

        if len(self.__record.get_language()) == 0 or len(self.__record.get_code()) == 0:
            return MSG_NO_NAME_OR_CODE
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
        either when it can no longer be read, which is said.

        :return: (bool) True when no dictionary is open

        """
        if self.__record.is_open() is False or self.__record.get_answer() == ANSWER_YES:
            return True
        if self.__record.get_answer() == ANSWER_NO:
            return False

        try:
            _filename, _saved, _language, _code = self.__model.read_state()
        except Exception as e:
            logging.error("The state of the dictionary could not be read: {}".format(e))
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
        _process = swappProcess.start(self.__model.tailor,
                                      (source, self.__record.get_language(), self.__record.get_code()))
        self.__record.set_open(True)
        self.__record.set_process(_process.get_name())
        self.__record.show("loading", self.__model.get_loading_message(source))

    # -----------------------------------------------------------------------

    def __end_loading(self) -> None:
        """Forget the process of the loading, which has ended.

        What it said is why the dictionary could not be loaded: the one which
        was open, if any, still is.

        """
        try:
            _percent, _header, _text, _finished = swappProcess(self.__record.get_process()).read()
        except ValueError:
            _text = ""
        self.__record.set_process("")

        if len(_text) > 0:
            self.__record.show("error", _text)
            if self.__model.has_dictionary() is False:
                self.__record.set_open(False)

    # -----------------------------------------------------------------------

    def __show_dictionary(self) -> None:
        """Put in the record the dictionary of the session, and the state of its file."""
        try:
            _dictionary = self.__model.read_dictionary()
            self.__show_state()
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.show("error", MSG_NOT_READ)
            self.__record.set_open(False)
            return

        self.__record.show("pronunciations", swappTailorphonController.__get_pronunciations(_dictionary))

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

    @staticmethod
    def __get_pronunciations(dictionary: sppasDictPron) -> list:
        """Return the pronunciations of a dictionary, each one with its token.

        :param dictionary: (sppasDictPron) The dictionary
        :return: (list of tuple) A token and one of its pronunciations each

        """
        _pronunciations = list()
        for _token in dictionary:
            _pronunciations.extend(swappTailorphonController.__get_token_rows(dictionary, _token))

        return _pronunciations

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_token_rows(dictionary: sppasDictPron, token: str) -> list:
        """Return the rows of a token of a dictionary.

        :param dictionary: (sppasDictPron) The dictionary
        :param token: (str) One of its tokens
        :return: (list of tuple) The token and one of its pronunciations each

        """
        _rows = list()
        for _pronunciation in dictionary.get(token).split(separators.variants):
            _rows.append((token, _pronunciation))

        return _rows
