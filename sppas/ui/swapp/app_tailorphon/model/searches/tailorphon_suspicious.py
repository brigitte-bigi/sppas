"""
:filename: sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_suspicious.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The search of the suspicious pronunciations of the Tailorphon application.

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

from sppas.src.analysis.dictpronstats import FEWER
from sppas.ui import _

from ...types.tailorphon_refusedaction import swappRefusedAction
from ...types.tailorphon_tasks import swappTasks
from ...types.tailorphon_thresholds import swappThresholds

from .tailorphon_basesearch import swappBaseSearch

# ---------------------------------------------------------------------------

MSG_WRONG_THRESHOLDS = _("Each threshold has to be a number.")
MSG_ONE_PHONEME = _("1 phoneme")
MSG_PHONEMES = _("{:d} phonemes")
MSG_ONE_CHARACTER = _("1 character")
MSG_CHARACTERS = _("{:d} characters")
MSG_FEWER = _("{:s} for {:s}: fewer than {:s} times as many")
MSG_MORE = _("{:s} for {:s}: more than {:s} times as many")

# ---------------------------------------------------------------------------


class swappSuspiciousSearch(swappBaseSearch):
    """Find the suspicious pronunciations."""

    NAME = swappTasks.SUSPICIOUS
    MESSAGE = _("Finding the suspicious pronunciations")
    TITLE = _("The suspicious pronunciations")

    def __init__(self, thresholds: swappThresholds):
        """Create the search of the suspicious pronunciations.

        :param thresholds: (swappThresholds) The thresholds

        """
        self.__thresholds = thresholds

    # -----------------------------------------------------------------------

    @classmethod
    def parse(cls, given: dict) -> swappSuspiciousSearch:
        """Override. Return the search of the given strings.

        :param given: (dict) As get_given() returns it
        :return: (swappSuspiciousSearch)

        """
        return cls(swappThresholds(given))

    # -----------------------------------------------------------------------

    def get_given(self) -> dict:
        """Override. Return the thresholds (dict)."""
        return self.__thresholds.serialize()

    # -----------------------------------------------------------------------

    def _get_given_texts(self) -> list:
        """Override. Return the thresholds in words (list of str)."""
        return [self.__thresholds.get_text(_name) + " " + str(self.__thresholds.get_value(_name))
                for _name in self.__thresholds]

    # -----------------------------------------------------------------------

    def get_columns(self) -> tuple:
        """Override. Return the names of the columns of the result (tuple of str)."""
        return super().get_columns() + (_("Why"),)

    # -----------------------------------------------------------------------

    def test(self, model) -> None:
        """Override. Raise an exception if one of the thresholds is not a number.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :raises: swappRefusedAction: One of them is not a number

        """
        if self.__thresholds.is_complete() is False:
            raise swappRefusedAction(MSG_WRONG_THRESHOLDS)

    # -----------------------------------------------------------------------

    def _get_rows(self, model) -> list:
        """Override. Return a token, its pronunciation, and why it is suspicious each.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :return: (list of tuple)

        """
        _rows = list()
        for _token, _pronunciation, _phonemes, _characters, _name in model.get_suspicious_pronunciations(
                self.__thresholds):
            _rows.append((_token, _pronunciation, self.__get_reason(_phonemes, _characters, _name)))

        return _rows

    # -----------------------------------------------------------------------

    def __get_reason(self, phonemes: int, characters: int, name: str) -> str:
        """Return why a pronunciation is suspicious.

        :param phonemes: (int) Its number of phonemes
        :param characters: (int) The number of characters of its token
        :param name: (str) The threshold which is exceeded
        :return: (str)

        """
        _counted = MSG_PHONEMES.format(phonemes)
        if phonemes == 1:
            _counted = MSG_ONE_PHONEME
        _length = MSG_CHARACTERS.format(characters)
        if characters == 1:
            _length = MSG_ONE_CHARACTER
        _reason = MSG_MORE
        if name == FEWER:
            _reason = MSG_FEWER

        return _reason.format(_counted, _length, str(self.__thresholds.get_value(name)))
