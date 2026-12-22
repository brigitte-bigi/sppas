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

from sppas.core.config import separators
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
from .tailorphon_record import TASKS_WITH_FORM
from .tailorphon_view import swappTailorphonView

# ---------------------------------------------------------------------------

MSG_NO_REFERENCE = _("SPPAS provides no dictionary for this language.")
MSG_NO_FOLDER = _("The folder of the dictionary could not be created.")
MSG_NOT_READ = _("The dictionary can no longer be read. Open it again.")
MSG_REPLACE = _("The dictionary that is open has changes that are not saved. Do you want to replace it?")
MSG_WRONG_N = _("n has to be an integer, and at least 1.")
MSG_WRONG_THRESHOLDS = _("Each threshold has to be a number.")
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
        asked was refused. An action which is not relevant shows nothing.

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
        nothing of the dictionary: what it found is shown in a dialog.

        :return: (dict) The form under "form", or the dialog under "dialog", or what was refused or failed
            under "error"

        """
        _changed = dict()
        _relevant = self.get_relevant_actions()
        _action = self.__get_action_of_form()
        if _action in _relevant:
            self.__record.show("asked", _action)
            self.__record.show("languages", self.__model.get_langlist())
            self.__record.show("proposed", self.__get_proposed(_action))
            _changed["form"] = self.__view.get_form(self.__record).serialize()
        elif self.__record.get_task() in _relevant:
            self.__search()

        _shown = self.__record.get_to_be_shown()
        if "error" in _shown:
            _changed["error"] = _shown["error"]
        elif "result" in _shown:
            _changed["dialog"] = self.__view.get_dialog(self.__record).serialize()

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
        actions to save it, to export it and to search in it only when a
        dictionary is open.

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
            if TASKS_WITH_FORM[_action] == _task:
                return _action

        return ""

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
        :return: (dict) The units and the relevant ones, or the thresholds, or nothing

        """
        if task == TASK_DISTRIBUTION:
            return {"units": self.__model.get_units(), "relevant_units": self.__get_relevant_units()}
        if task == TASK_SUSPICIOUS:
            return {"thresholds": self.__model.get_default_thresholds()}

        return dict()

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
            self.__load(_source, self.__record.get_language())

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
        """Load the file the user gave, written for the language they chose.

        A dictionary is imported only when the server is the local one.

        """
        if (TASK_IMPORT in self.get_relevant_actions()) is False:
            return
        if self.__can_replace() is False:
            return

        _given = self.__model.get_given_files()
        if len(_given) != 1:
            self.__record.show("error", MSG_ONE_EXPECTED)
            return

        if self.__make_folder() is True:
            self.__load(_given[0], self.__record.get_language())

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

    def __load(self, source: str, language: str) -> None:
        """Start the process which loads a dictionary in the folder of the session.

        :param source: (str) Name of the file of the dictionary, with its path
        :param language: (str) The language the dictionary is written for, empty if it is not known

        """
        _process = swappProcess.start(self.__model.tailor, (source, language))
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
        """Put in the record the dictionary of the session, and the state of its file.

        The name of the file is shown with its path when the server is the
        local one, and alone otherwise.

        """
        try:
            _dictionary = self.__model.read_dictionary()
            _filename, _saved, _language, _code = self.__model.read_state()
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.show("error", MSG_NOT_READ)
            self.__record.set_open(False)
            return

        if swapp_settings.served_locally is False:
            _filename = os.path.basename(_filename)
        self.__record.show("pronunciations", swappTailorphonController.__get_pronunciations(_dictionary))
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
            for _pronunciation in dictionary.get(_token).split(separators.variants):
                _pronunciations.append((_token, _pronunciation))

        return _pronunciations
