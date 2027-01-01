"""
:filename: sppas.ui.swapp.app_tailorphon.records.question.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What is asked before something is replaced or removed.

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

# ---------------------------------------------------------------------------


class swappQuestion:
    """What is asked before something is replaced or removed: the answer is yes, or no.

    It is the base class of the questions of Tailorphon. Each question is a class. It has
    no text: it has the values which are concerned, like the name of a file. The text is
    written by swappMessageView, in the language of the user.

    :example:
    >>> question = swappLexiconQuestion("fra")
    >>> question.get_values()
    ("fra",)

    """

    def __init__(self, *values):
        """Create the question.

        :param values: (tuple) What the question bears on: the name of a file, a number, ...

        """
        self.__values = values

    # -----------------------------------------------------------------------

    def get_values(self) -> tuple:
        """Return what the question bears on (tuple)."""
        return self.__values
