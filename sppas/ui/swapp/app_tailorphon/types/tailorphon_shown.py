"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_shown.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What a page of the Tailorphon application has to show.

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

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError

from .tailorphon_foundresult import swappFoundResult
from .tailorphon_origin import swappDictionaryOrigin
from .tailorphon_produced import swappProducedFile
from .tailorphon_resources import swappResources
from .tailorphon_runningprocess import swappRunningProcess
from .tailorphon_state import swappDictionaryState
from .tailorphon_tokenrows import swappTokenRows

# ---------------------------------------------------------------------------


class swappShown:
    """What is to be shown, by its name, each one with its type.

    :example:
    >>> shown = swappShown()
    >>> shown.set(swappShown.ERROR, "No dictionary")
    >>> shown.has(swappShown.ERROR)
    True

    """

    # What is said, and what is asked.
    ERROR = "error"
    INFO = "info"
    QUESTION = "question"

    # What an action gave: a file, a result, or its progress while it goes.
    WRITTEN = "written"
    RESULT = "result"
    PROGRESS = "progress"

    # What the page is made of: the relevant tasks, the one which is asked for, and why no dictionary can be opened.
    RELEVANT = "relevant"
    ASKED = "asked"
    WHY_NOT_OPEN = "why_not_open"

    # The forms: what SPPAS provides, what the user gave, what the action proposes, and the one which is asked for.
    RESOURCES = "resources"
    ORIGIN = "origin"
    PROPOSED = "proposed"
    FORM = "form"

    # The dictionary: its rows, the ones of the token which changed, and its state.
    PRONUNCIATIONS = "pronunciations"
    ROWS = "rows"
    STATE = "state"

    __TYPES = {
        ERROR: str,
        INFO: str,
        QUESTION: str,
        WRITTEN: swappProducedFile,
        RESULT: swappFoundResult,
        PROGRESS: swappRunningProcess,
        RELEVANT: list,
        ASKED: str,
        WHY_NOT_OPEN: str,
        RESOURCES: swappResources,
        ORIGIN: swappDictionaryOrigin,
        PROPOSED: object,
        FORM: str,
        PRONUNCIATIONS: list,
        ROWS: swappTokenRows,
        STATE: swappDictionaryState
    }

    def __init__(self):
        """Create what is to be shown: a page without any dictionary, nor any relevant action."""
        self.__values = {
            swappShown.RELEVANT: list(),
            swappShown.ASKED: "",
            swappShown.RESOURCES: swappResources(list(), False, False, False),
            swappShown.ORIGIN: swappDictionaryOrigin()
        }

    # -----------------------------------------------------------------------

    def set(self, key: str, value) -> None:
        """Set one thing to be shown.

        :param key: (str) What it is
        :param value: What is to be shown, of the type of this key
        :raises: sppasKeyError: Unknown key
        :raises: sppasTypeError: The value is of a wrong type

        """
        if key not in swappShown.__TYPES:
            raise sppasKeyError("shown", key)
        if isinstance(value, swappShown.__TYPES[key]) is False:
            raise sppasTypeError(value, swappShown.__TYPES[key].__name__)

        self.__values[key] = value

    # -----------------------------------------------------------------------

    def has(self, key: str) -> bool:
        """Return True if one thing is to be shown.

        :param key: (str) What it is
        :return: (bool)

        """
        return key in self.__values

    # -----------------------------------------------------------------------

    def get(self, key: str):
        """Return one thing to be shown.

        :param key: (str) What it is
        :raises: sppasKeyError: It is not to be shown
        :return: What is to be shown, of the type of this key

        """
        if key not in self.__values:
            raise sppasKeyError("shown", key)

        return self.__values[key]
