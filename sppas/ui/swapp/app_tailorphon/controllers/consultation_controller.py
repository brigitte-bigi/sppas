"""
:filename: sppas.ui.swapp.app_tailorphon.controllers.consultation_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The actions which search in the dictionary, and the one which syllabifies it.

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

from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

from ..models.result import swappResult
from ..tailorphon_exc import swappRefusedAction

from .base_controller import swappBaseController

# ---------------------------------------------------------------------------


class swappConsultationController(swappBaseController):
    """Do the searches in the dictionary, and its syllabification.

    A search is given what the user wrote in its form. It is verified, then the
    search is done: immediately when it is short, or in a long process. In both
    cases, the result is put in the record to be shown in a dialog, and the page
    stays the same.

    The syllabification is always a long process. It has no dialog of its own:
    once it has ended, the table of the page shows the dictionary with its
    syllables.

    """

    def show_last_result(self, task: str, given: dict) -> bool:
        """Put in the record the last result, which is the one of a search, and no other.

        :param task: (str) The task of the search
        :param given: (dict) What the user gave to it
        :return: (bool) False if it can't be read, or if it is the result of another search

        """
        try:
            _result = self._model.read_result()
        except Exception as e:
            logging.error("The result could not be read: {}".format(e))
            return False
        # There is a single result in the folder of the session: another search may have replaced it.
        if self._model.has_found(task, given, _result) is False:
            logging.error("The result is the one of {}, and not of {}".format(_result.get_task(), task))
            return False
        self.__show_result(_result)
        return True

    # -----------------------------------------------------------------------
    # Protected
    # -----------------------------------------------------------------------

    def _get_failure(self) -> str:
        """Override. Return the reason when the action failed (str)."""
        if self._record.get_task() == "syllabify":
            return "not_performed"
        return "not_read"

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Search in the dictionary, or put in the record the process of the action.

        :raises: swappRefusedAction: The reason says why nothing is done
        :raises: IOError: The dictionary cannot be read

        """
        _task = self._record.get_task()
        if _task == "syllabify":
            self.__syllabify()
            return
        _given = self._record.get_given()
        # What is given is verified before any process is started: the user immediately knows what is
        # wrong.
        self._model.test_search(_task, _given)
        if self._model.is_long_search(_task) is True:
            self._start(self._model.perform, (_task, _given, self._record.get_extras()["columns"]),
                        {"name": _task, "given": _given}, swappRefusedAction("not_read"))
        else:
            self.__show_result(self._model.find(_task, _given))

    # -----------------------------------------------------------------------

    def _end(self) -> None:
        """Override. Put in the record what the search found, or the dictionary with its syllables.

        :raises: swappRefusedAction: The last result is not the one of the search

        """
        _task = self._record.get_task()
        if _task == "syllabify":
            # The page has to transmit it from now on: the syllables are still shown after the next action.
            self._record.set_shown_task("syllabify")
            self._dictionary.show_dictionary()
        elif self.show_last_result(_task, self._record.get_given()) is False:
            raise swappRefusedAction("not_performed")

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __syllabify(self) -> None:
        """Put in the record the process which syllabifies the dictionary, with the rules of the chosen language.

        :raises: swappRefusedAction: SPPAS does not syllabify the language

        """
        _language = self._record.get_language()
        if _language not in self._model.get_syll_langlist():
            raise swappRefusedAction("no_syllabification")
        self._start(self._model.syllabify, (_language,), {"name": "syllabify"}, swappRefusedAction("not_syllabified"))

    # -----------------------------------------------------------------------

    def __show_result(self, result: swappResult) -> None:
        """Put in the record what a search found, and how it can be saved.

        :param result: (swappResult) What it found

        """
        # A result with its rows can always be saved. If the rows were only counted, their file can be too
        # large online.
        self._record.set_extra("result", {
            "task": result.get_task(),
            "given": result.get_given(),
            "rows": result.get_rows(),
            "nb_rows": result.get_nb_rows(),
            "counted": result.is_counted(),
            "accepted": result.is_counted() is False or self._model.accepts_size(result.get_size()),
            "local": swapp_settings.served_locally
        })
