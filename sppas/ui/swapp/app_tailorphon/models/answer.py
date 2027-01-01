"""
:filename: sppas.ui.swapp.app_tailorphon.models.answer.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The answer of the user to a question.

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

from .choice import swappChoice

# ---------------------------------------------------------------------------


class swappAnswer(swappChoice):
    """The answer of the user to a question: yes, or no.

    :example:
    >>> answer = swappAnswer("yes")
    >>> answer.is_yes()
    True
    >>> swappAnswer().is_no()
    False

    """

    def __init__(self, chosen: str = ""):
        """Create the choice.

        :param chosen: (str) The answer, empty if nothing is chosen
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is not one of the values

        """
        self.__yes = "yes"
        self.__no = "no"

        _values = (self.__yes, self.__no)
        super(swappAnswer, self).__init__(_values, chosen)

    # -----------------------------------------------------------------------

    def is_yes(self) -> bool:
        """Return True if the user answered yes (bool)."""
        return self.get_chosen() == self.__yes

    # -----------------------------------------------------------------------

    def is_no(self) -> bool:
        """Return True if the user answered no (bool)."""
        return self.get_chosen() == self.__no
