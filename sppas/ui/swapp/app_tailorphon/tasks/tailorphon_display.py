"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_display.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the page of the Tailorphon application shows of the dictionary.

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

from ...swapp_core.swappsg import swapp_settings

from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord
from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_shown import swappShown
from ..types.tailorphon_state import swappDictionaryState
from ..types.tailorphon_tasks import swappTasks
from ..types.tailorphon_tokenrows import swappTokenRows

# ---------------------------------------------------------------------------


class swappDictionaryDisplay:
    """Put the dictionary of the session in the record, with the columns the table shows."""

    def __init__(self, record: swappTailorphonRecord, model: swappTailorphonModel):
        """Create the display of the dictionary.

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
            self.__record.show(swappShown.PRONUNCIATIONS, self.__get_all_rows())
        except Exception as e:
            logging.error("The dictionary of the session could not be read: {}".format(e))
            self.__record.show(swappShown.ERROR, swappFailures().get_text(swappFailures.NOT_READ))
            self.__record.set_open(False)

    # -----------------------------------------------------------------------

    def show_state(self) -> None:
        """Put in the record the state of the dictionary.

        The name of its file is shown with its path when the server is the
        local one, and alone otherwise.

        :raises: IOError: The state of the dictionary cannot be read

        """
        _state = self.__model.read_state()
        if swapp_settings.served_locally is False:
            _state = swappDictionaryState(os.path.basename(_state.get_filename()), _state.is_saved())
        self.__record.show(swappShown.STATE, _state)

    # -----------------------------------------------------------------------

    def show_token(self, token: str) -> None:
        """Put in the record the rows of a token, as the dictionary has them now.

        :param token: (str) The token which changed
        :raises: IOError: The dictionary cannot be read

        """
        _rows = swappTokenRows(token)
        _after = ""
        for _entry in self.__model.read_dictionary():
            if _entry == token:
                _rows = swappTokenRows(token, _after, tuple(self.__get_rows([token])))
            _after = _entry
        self.__record.show(swappShown.ROWS, _rows)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __get_all_rows(self) -> list:
        """Return the rows of the dictionary.

        :raises: IOError: The dictionary cannot be read
        :return: (list of tuple) One string per column each

        """
        _tokens = list(self.__model.read_dictionary())
        try:
            return self.__get_rows(_tokens)
        except (sppasKeyError, sppasValueError) as e:
            logging.error("The syllables of the dictionary can't be shown: {}".format(e))
            self.__record.show(swappShown.ERROR, swappFailures().get_text(swappFailures.NO_RULES))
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
        if self.__record.get_shown_task() == swappTasks.SYLLABIFY:
            return self.__model.get_syllabified(tokens)

        _stats = sppasDictPronStats(self.__model.read_dictionary())
        _rows = list()
        for _token in tokens:
            _rows.extend(_stats.get_pronunciations(_token))

        return _rows
