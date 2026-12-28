"""
:filename: sppas.ui.swapp.app_tailorphon.controllers.dictionary_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The dictionary the page shows, and the actions which are relevant.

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

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasValueError
from sppas.src.analysis import sppasDictPronStats

from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from ..tailorphon_exc import swappRefusedAction
from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord

# ---------------------------------------------------------------------------


class swappDictionaryController:
    """Put the open dictionary in the record, and say which actions are available.

    It is not the controller of an action: the other ones use it. After an action,
    they have to show the dictionary or a part of it: all its rows, the rows of the
    token which was changed, or its state, which is the name of its file and
    whether it is saved.

    It is also the only class which knows the conditions required by the actions:
    for example, a dictionary has to be open to be saved, and a token can be
    restored only if one was removed. The view disables the buttons of the other
    actions, and the controllers refuse to do them.

    """

    def __init__(self, record: swappTailorphonRecord, model: swappTailorphonModel):
        """Create the controller of the dictionary.

        :param record: (swappTailorphonRecord) What the request holds
        :param model: (swappTailorphonModel) The model, which has the dictionary

        """
        self.__record = record
        self.__model = model

    # -----------------------------------------------------------------------

    def show_dictionary(self) -> None:
        """Put in the record the dictionary of the session, and its state.

        When SPPAS has no more the rules it was syllabified with, it is said,
        and the dictionary is shown alone. When it can't be read, it is no
        longer open.

        """
        try:
            self.show_state()
            self.__record.set_extra("pronunciations", self.__get_all_rows())
        # Without its dictionary, the page is shown as if none was open, with the reason.
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.set_extra("error", swappRefusedAction("not_read"))
            self.__record.set_open(False)

    # -----------------------------------------------------------------------

    def show_state(self) -> None:
        """Put in the record the name of the file of the dictionary, and whether it is saved.

        The name of the file is shown with its path when the server is the
        local one, and alone otherwise.

        :raises: IOError: The state of the dictionary cannot be read

        """
        _state = self.__model.read_state()
        _filename = _state.get_filename()
        # Online, the path is the one of a folder of the server: it is not shown.
        if swapp_settings.served_locally is False:
            _filename = os.path.basename(_filename)
        self.__record.set_extra("state", {"filename": _filename, "saved": _state.is_saved()})

    # -----------------------------------------------------------------------

    def show_token(self, token: str) -> None:
        """Put in the record the rows of a token, as the dictionary has them now.

        They are given with the token they come after: there is none when they
        are the first ones, and there is no row when the token was removed.

        :param token: (str) The token which changed
        :raises: IOError: The dictionary cannot be read

        """
        _rows = {"token": token, "after": "", "rows": list()}
        # The page replaces only the rows of this token: it needs to know where to insert them if the
        # token is a new one.
        _after = ""
        for _entry in self.__model.read_dictionary():
            if _entry == token:
                _rows = {"token": token, "after": _after, "rows": self.__get_rows([token])}
            _after = _entry
        self.__record.set_extra("rows", _rows)

    # -----------------------------------------------------------------------

    def get_relevant_tasks(self) -> list:
        """Return the tasks of the actions whose preconditions hold.

        The action to import a dictionary is relevant only when the server is
        the local one, the one to open a dictionary only when SPPAS provides
        at least one, and the actions to save it, to export it, to search in
        it and to change it only when a dictionary is open. The one to
        syllabify it requires that SPPAS syllabifies at least one language, and
        the one to restore a token that one was removed.

        :return: (list of str)

        """
        _tasks = list()
        if swapp_settings.served_locally is True:
            _tasks.append("import")
        if len(self.__model.get_langlist()) > 0:
            _tasks.append("open")
        _tasks.append("create")
        # All the other actions require an open dictionary.
        if self.__record.is_open() is True:
            _tasks.extend(("save", "export"))
            _tasks.extend(self.__model.get_searches())
            _tasks.extend(("add_token", "remove_token", "add_pronunciation", "change_pronunciation",
                           "remove_pronunciation"))
            if self.__model.can_syllabify() is True:
                _tasks.append("syllabify")
            if self.__has_removed() is True:
                _tasks.append("restore")
        return _tasks

    # -----------------------------------------------------------------------

    def get_relevant_buttons(self) -> list:
        """Return what the buttons of the relevant actions send (list of str)."""
        return [self.__record.get_button_task(_task) for _task in self.get_relevant_tasks()]

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __has_removed(self) -> bool:
        """Return True if the history holds at least one removed token (bool)."""
        try:
            return len(self.__model.read_history()) > 0
        # If the history can't be read, only the restoration is not available: the page is shown.
        except Exception as e:
            logging.error("The history of the dictionary could not be read: {}".format(e))
        return False

    # -----------------------------------------------------------------------

    def __get_all_rows(self) -> list:
        """Return the rows of the dictionary.

        :raises: IOError: The dictionary cannot be read
        :return: (list of tuple) One string per column each

        """
        _tokens = list(self.__model.read_dictionary())
        try:
            return self.__get_rows(_tokens)
        # The syllables can't be written, but the dictionary is still valid: it is shown without them.
        except (sppasKeyError, sppasValueError) as e:
            logging.error("The syllables of the dictionary can't be shown: {}".format(e))
            self.__record.set_extra("error", swappRefusedAction("no_rules"))
            self.__record.set_shown_task("")
        return self.__get_rows(_tokens)

    # -----------------------------------------------------------------------

    def __get_rows(self, tokens: list) -> list:
        """Return the rows of tokens of the dictionary.

        :param tokens: (list of str) The tokens
        :raises: IOError: The dictionary or its syllables cannot be read
        :raises: sppasKeyError: The table shows the syllables, and there is none
        :raises: sppasValueError: SPPAS has no more the rules which were applied
        :return: (list of tuple) A token and one of its pronunciations each, with its syllables if they are shown

        """
        if self.__record.get_shown_task() == "syllabify":
            return self.__model.get_syllabified(tokens)
        _stats = sppasDictPronStats(self.__model.read_dictionary())
        _rows = list()
        for _token in tokens:
            _rows.extend(_stats.get_pronunciations(_token))
        return _rows
