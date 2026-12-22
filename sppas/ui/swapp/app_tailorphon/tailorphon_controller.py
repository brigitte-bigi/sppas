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
from sppas.core.coreutils import sppasTypeError
from sppas.src.resources import sppasDictPron
from sppas.ui import _

from ..swapp_core.swappsg import swapp_settings
from ..swapp_base.swapp_process import swappProcess
from ..services.files import swappFilesManager
from ..services.files.files_provision import MSG_NO_DEPOSIT_FOLDER
from ..services.files.files_view import MSG_ONE_EXPECTED

from .tailorphon_model import swappTailorphonModel
from .tailorphon_record import swappTailorphonRecord
from .tailorphon_record import TASK_IMPORT
from .tailorphon_record import TASK_OPEN
from .tailorphon_record import TASK_CREATE
from .tailorphon_record import TASK_EXPORT
from .tailorphon_record import TASK_TAILOR
from .tailorphon_view import swappTailorphonView

# ---------------------------------------------------------------------------

MSG_NO_REFERENCE = _("SPPAS provides no dictionary for this language.")
MSG_NO_FOLDER = _("The folder of the dictionary could not be created.")
MSG_NOT_READ = _("The dictionary can no longer be read. Open it again.")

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
        done. Once it has ended, the dictionary of the session is shown.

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
            self.__import()

        if self.__shows_loading() is False and self.__record.is_open() is True:
            self.__show_dictionary()

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build its tree from the record.

        The actions which are relevant, the task the user asked for, the
        languages SPPAS provides, and whether the user asked to import a
        dictionary, to open one or to create one, are put in the record first.
        The form to open a dictionary stays when what it asked was refused.

        """
        _task = self.__record.get_task()
        if _task == TASK_TAILOR:
            _task = TASK_OPEN
        if self.__shows_loading() is True:
            _task = ""

        self.__record.show("relevant", self.get_relevant_actions())
        self.__record.show("asked", _task)
        self.__record.show("languages", self.__model.get_langlist())
        self.__record.show("importing", _task == TASK_IMPORT)
        self.__record.show("opening", _task == TASK_OPEN)
        self.__record.show("creating", _task == TASK_CREATE)
        self.__view.populate_tree_content(self.__record)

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
        action to export it only when a dictionary is open.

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
            _relevant.append(TASK_EXPORT)

        return _relevant

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __shows_loading(self) -> bool:
        """Return True if this request shows the progress of a loading (bool)."""
        return "loading" in self.__record.get_to_be_shown()

    # -----------------------------------------------------------------------

    def __open(self) -> None:
        """Load the reference dictionary of the language the user chose."""
        _source = self.__model.get_langresource(self.__record.get_language())
        if len(_source) == 0:
            self.__record.show("error", MSG_NO_REFERENCE)
            return

        if self.__make_folder() is True:
            self.__load(_source, self.__record.get_language())

    # -----------------------------------------------------------------------

    def __import(self) -> None:
        """Ask the user for a file, then load it, when they gave one.

        The file is asked for only when the server is the local one, and once
        there is a folder of the session.

        """
        if (TASK_IMPORT in self.get_relevant_actions()) is False:
            return
        if self.__make_folder() is False:
            return

        self.__model.ask_for_one_file()
        _given = self.__model.get_given_files()
        if len(_given) == 0:
            return
        if len(_given) > 1:
            self.__record.show("error", MSG_ONE_EXPECTED)
            return

        self.__load(_given[0], "")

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
