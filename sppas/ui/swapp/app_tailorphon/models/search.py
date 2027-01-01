"""
:filename: sppas.ui.swapp.app_tailorphon.models.search.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A search the user asks for.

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

from sppas.core.coreutils import sppasKeyError

from .action import swappAction
from .action_names import action_names
from .actions import tailorphon_actions
from .criteria_params import swappCriteriaParams
from .extract_params import swappExtractParams
from .ngram_params import swappNgramParams
from .search_params import swappSearchParams
from .threshold_params import swappThresholdParams
from .token_params import swappTokenParams

# ---------------------------------------------------------------------------

class swappSearch:
    """A search the user asks for: its task, and what the user gives to it.

    The class of what is given depends on the action: this object makes the right one,
    and it is then filled in by its own methods.

    It does not search: swappSearchModel does.

    :example:
    >>> search = swappSearch("look_up")
    >>> search.params.token = "petit"
    >>> search.params.serialize()
    {"token": "petit"}

    """

    def __init__(self, task: str):
        """Create a search which is given nothing yet.

        :param task: (str) The task of the action which searches
        :raises: sppasKeyError: The task is not the one of a search

        """
        _action = tailorphon_actions.get(task)
        if _action.get_kind() != action_names.search:
            raise sppasKeyError("search", task)

        self.__task = _action.get_name()
        self.__params = swappSearch.__create_params(_action)

    # -----------------------------------------------------------------------

    def get_task(self) -> str:
        """Return the task of the action which searches (str)."""
        return self.__task

    # -----------------------------------------------------------------------

    def get_params(self) -> swappSearchParams:
        """Return what the user gives to the search (swappSearchParams)."""
        return self.__params

    # -----------------------------------------------------------------------

    def is_same(self, search: swappSearch) -> bool:
        """Return True if another search has the same task, and is given the same things.

        :param search: (swappSearch) The other search
        :return: (bool)

        """
        if self.__task != search.get_task():
            return False

        return self.__params.serialize() == search.get_params().serialize()

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __create_params(action: swappAction) -> swappSearchParams:
        """Return an object for what an action is given, with nothing in it.

        :param action: (swappAction) The action
        :return: (swappSearchParams)

        """
        # It is given criteria too, and it is the only one which has to know the pronunciations to keep.
        if action is tailorphon_actions.extract:
            return swappExtractParams()

        if action.has_form() is False:
            return swappSearchParams()

        _classes = {
            action_names.token: swappTokenParams,
            action_names.criteria: swappCriteriaParams,
            action_names.ngrams: swappNgramParams,
            action_names.thresholds: swappThresholdParams
        }

        # A search is given one kind of thing.
        _name = action.get_given()[0]

        return _classes[_name]()

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    task = property(get_task, None)
    params = property(get_params, None)
