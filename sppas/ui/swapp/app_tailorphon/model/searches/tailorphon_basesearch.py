"""
:filename: sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_basesearch.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The base class of a search of the Tailorphon application.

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

from sppas.core.coreutils import sppasBaseProgress
from sppas.ui import _

from ...types.tailorphon_actions import swappActions
from ...types.tailorphon_columns import swappColumns
from ...types.tailorphon_result import swappResult

# ---------------------------------------------------------------------------

MSG_GIVEN = _("{:s}: {:s}")
MSG_NOTHING_FOUND = _("Nothing was found.")

# ---------------------------------------------------------------------------


class swappBaseSearch:
    """A search in the dictionary: what it is given, and what it finds.

    Each search derives from this class. What it is given is transmitted from
    a page to the next one as strings: parse() creates the search again.

    """

    # The task of the search, one of swappTasks.
    NAME = ""

    # What is said while it goes, and what the table of its result shows.
    MESSAGE = ""
    TITLE = ""

    @classmethod
    def parse(cls, given: dict) -> swappBaseSearch:
        """Return the search of the given strings.

        :param given: (dict) As get_given() returns it
        :return: (swappBaseSearch)

        """
        return cls()

    # -----------------------------------------------------------------------

    def get_given(self) -> dict:
        """Return what the search is given, as strings (dict)."""
        return dict()

    # -----------------------------------------------------------------------

    def _get_given_texts(self) -> list:
        """Return what the search is given, in words (list of str)."""
        return list()

    # -----------------------------------------------------------------------

    def get_text(self) -> str:
        """Return what the user asked for: the action, and what it is given, if anything (str)."""
        _action = swappActions().get_action(self.NAME).get_text()
        _given = self._get_given_texts()
        if len(_given) == 0:
            return _action

        return MSG_GIVEN.format(_action, ", ".join(_given))

    # -----------------------------------------------------------------------

    def get_columns(self) -> tuple:
        """Return the names of the columns of the result (tuple of str)."""
        _columns = swappColumns()
        return _columns.get_text(swappColumns.TOKEN), _columns.get_text(swappColumns.PRONUNCIATION)

    # -----------------------------------------------------------------------

    def get_nothing_found(self) -> str:
        """Return what is said when nothing was found (str)."""
        return MSG_NOTHING_FOUND

    # -----------------------------------------------------------------------

    def is_long(self) -> bool:
        """Return True if the search is done in a process of swapp (bool)."""
        return True

    # -----------------------------------------------------------------------

    def test(self, model) -> None:
        """Raise an exception if the search can't be done.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :raises: swappRefusedAction: Its text says why, and is empty when the page can't ask for it

        """
        pass

    # -----------------------------------------------------------------------

    def find(self, model, progress: sppasBaseProgress) -> swappResult:
        """Search in the dictionary.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :param progress: (sppasBaseProgress) The progress of the search
        :return: (swappResult)

        """
        return swappResult(self.NAME, self.get_given(), self._get_rows(model))

    # -----------------------------------------------------------------------

    def _get_rows(self, model) -> list:
        """Return what is found in the dictionary.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :return: (list of tuple) One string per column each

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def has_found(self, result: swappResult) -> bool:
        """Return True if a result is the one of this search.

        :param result: (swappResult) A result
        :return: (bool)

        """
        return result.get_name() == self.NAME and result.get_given() == self.get_given()
