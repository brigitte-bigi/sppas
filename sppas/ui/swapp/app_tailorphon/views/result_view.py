"""
:filename: sppas.ui.swapp.app_tailorphon.views.result_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What a search was given and what it found, in words.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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
from sppas.src.analysis.dictpronstats import FEWER

from ..models.action_names import action_names
from ..models.actions import tailorphon_actions
from ..models.search import swappSearch
from ..tailorphon_exc import swappUnknownToken
from ..tailorphon_msg import MSG_ACTIONS
from ..tailorphon_msg import MSG_ALL_CRITERIA
from ..tailorphon_msg import MSG_ANY_CRITERION
from ..tailorphon_msg import MSG_COLUMNS
from ..tailorphon_msg import MSG_CRITERION_TEXT
from ..tailorphon_msg import MSG_ERRORS
from ..tailorphon_msg import MSG_FEWER
from ..tailorphon_msg import MSG_FOUND
from ..tailorphon_msg import MSG_FUNCTIONS
from ..tailorphon_msg import MSG_GIVEN
from ..tailorphon_msg import MSG_KEPT_TEXT
from ..tailorphon_msg import MSG_MORE
from ..tailorphon_msg import MSG_N
from ..tailorphon_msg import MSG_NB_CHARACTERS
from ..tailorphon_msg import MSG_NB_PHONEMES
from ..tailorphon_msg import MSG_NEGATED_CRITERION
from ..tailorphon_msg import MSG_NOTHING_FOUND
from ..tailorphon_msg import MSG_ONE_CHARACTER
from ..tailorphon_msg import MSG_ONE_PHONEME
from ..tailorphon_msg import MSG_RESULT_COLUMNS
from ..tailorphon_msg import MSG_THRESHOLDS
from ..tailorphon_msg import MSG_UNITS

# ---------------------------------------------------------------------------


class swappResultView:
    """Write the texts of a search and of its result.

    The model gives a result as data: the search, with what it was given, and the
    rows. This class gives what the user reads: the summary of the search, the title
    of the table, the names of its columns and its rows.

    The same texts are used in three places: in the dialog of the result, in its CSV
    file, and in the progress of a long search. That's why they are not in the view of
    one of them.

    :example:
    >>> search = swappSearch("look_up")
    >>> search.params.token = "petit"
    >>> view = swappResultView(search, [("petit", "p-t-i")])
    >>> view.get_text()
    "Look up a token: petit"
    >>> view.get_rows()
    [("petit", "p-t-i")]

    """

    def __init__(self, search: swappSearch, rows: list = list()):
        """Create the texts of a search.

        :param search: (swappSearch) The search, with what it was given
        :param rows: (list of tuple) What it found, as the model gives it
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(search, swappSearch) is False:
            raise sppasTypeError(search, "swappSearch")

        if isinstance(rows, list) is False:
            raise sppasTypeError(rows, "list")

        self.__task = search.task
        self.__params = search.params
        self.__rows = rows

    # -----------------------------------------------------------------------

    def get_text(self) -> str:
        """Return the summary of the search: the action, and what it was given, if anything (str)."""
        _writers = {
            action_names.token: self.__write_token,
            action_names.criteria: self.__write_criteria,
            action_names.ngrams: self.__write_ngrams,
            action_names.thresholds: self.__write_thresholds
        }
        _text = MSG_ACTIONS[self.__task]
        for _name in tailorphon_actions.get(self.__task).get_given():
            _text = MSG_GIVEN.format(_text, _writers[_name]())

        return _text

    # -----------------------------------------------------------------------

    def get_title(self) -> str:
        """Return what the table of the result shows (str)."""
        return MSG_FOUND[self.__task]

    # -----------------------------------------------------------------------

    def get_columns(self) -> tuple:
        """Return the names of the columns of the table of the result (tuple of str)."""
        return MSG_RESULT_COLUMNS[self.__task]

    # -----------------------------------------------------------------------

    def get_rows(self) -> list:
        """Return the rows of the table of the result (list of tuple), one string per column each."""
        if self.__task == tailorphon_actions.suspicious_pronunciations.get_name():
            # The reason is given by the model as four values: they become a single column, with a sentence.
            _rows = list()
            for _row in self.__rows:
                _suspicion = self.__write_suspicion(*_row[2:])
                _rows.append((_row[0], _row[1], _suspicion))

            return _rows

        return self.__rows

    # -----------------------------------------------------------------------

    def get_nothing_found(self) -> str:
        """Return what is said when the search found nothing (str)."""
        if self.__task == tailorphon_actions.look_up.get_name():
            return MSG_ERRORS[swappUnknownToken].format(self.__params.token)

        return MSG_NOTHING_FOUND

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __write_token(self) -> str:
        """Return the token the search was given (str)."""
        return self.__params.token

    # -----------------------------------------------------------------------

    def __write_ngrams(self) -> str:
        """Return the n of the n-grams, and their unit (str)."""
        return "{:s} = {:d}, {:s}".format(MSG_N, self.__params.n, MSG_UNITS[self.__params.unit.chosen])

    # -----------------------------------------------------------------------

    def __write_thresholds(self) -> str:
        """Return the thresholds the search was given (str)."""
        _thresholds = list()
        for _name in MSG_THRESHOLDS:
            _value = self.__params.thresholds[_name]
            _thresholds.append("{:s} {!s}".format(MSG_THRESHOLDS[_name], _value))

        return ", ".join(_thresholds)

    # -----------------------------------------------------------------------

    def __write_criteria(self) -> str:
        """Return the criteria the search was given, and which pronunciations an extraction keeps (str)."""
        _criteria = self.__params.criteria
        _joined = MSG_ALL_CRITERIA

        if _criteria.get_logic_bool().is_or() is True:
            _joined = MSG_ANY_CRITERION

        _text = ""
        for _column, _function, _value in _criteria.get_all():
            _name = _function.removeprefix("not_")
            _criterion = MSG_CRITERION_TEXT.format(MSG_COLUMNS[_column], MSG_FUNCTIONS[_name], _value)

            if _name != _function:
                _criterion = MSG_NEGATED_CRITERION.format(_criterion)

            if len(_text) == 0:
                _text = _criterion
            else:
                # The criteria are added one after the other to the text of the previous ones.
                _text = _joined.format(_text, _criterion)

        # Only the extraction has the choice of the pronunciations.
        if self.__task != tailorphon_actions.extract.get_name():
            return _text

        return MSG_KEPT_TEXT[self.__params.kept_prons.chosen].format(_text)

    # -----------------------------------------------------------------------

    @staticmethod
    def __write_suspicion(phonemes: str, characters: str, threshold: str, value: str) -> str:
        """Return why a pronunciation is suspicious.

        :param phonemes: (str) Its number of phonemes
        :param characters: (str) The number of characters of the token
        :param threshold: (str) The name of the threshold which is exceeded
        :param value: (str) The value of this threshold
        :return: (str)

        """
        _counted = MSG_NB_PHONEMES.format(int(phonemes))

        if int(phonemes) == 1:
            _counted = MSG_ONE_PHONEME

        _length = MSG_NB_CHARACTERS.format(int(characters))

        if int(characters) == 1:
            _length = MSG_ONE_CHARACTER

        _reason = MSG_MORE

        if threshold == FEWER:
            _reason = MSG_FEWER

        return _reason.format(_counted, _length, value)
