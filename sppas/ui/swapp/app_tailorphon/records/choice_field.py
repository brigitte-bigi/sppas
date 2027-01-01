"""
:filename: sppas.ui.swapp.app_tailorphon.records.choice_field.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A field whose value is chosen among known ones.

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

from ..models.choice import swappChoice

from .field import swappField

# ---------------------------------------------------------------------------


class swappChoiceField(swappField):
    """A field whose value is chosen among known ones.

    Its value is the one which is chosen in a swappChoice. When a page sends any other
    value, nothing is chosen.

    :example:
    >>> field = swappChoiceField("tailorphon_answer", swappAnswer())
    >>> field.parse({"tailorphon_answer": "yes"})
    >>> field.choice.is_yes()
    True

    """

    def __init__(self, name: str, choice: swappChoice):
        """Create a field.

        :param name: (str) The name of the field in the page
        :param choice: (swappChoice) The choice, with its possible values
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(choice, swappChoice) is False:
            raise sppasTypeError(choice, "swappChoice")

        self.__choice = choice

        super(swappChoiceField, self).__init__(name, choice.chosen)

    # -----------------------------------------------------------------------

    def get_choice(self) -> swappChoice:
        """Return the choice, with its possible values (swappChoice)."""
        return self.__choice

    # -----------------------------------------------------------------------

    def get_value(self) -> str:
        """Override. Return the value which is chosen, empty if none (str)."""
        return self.__choice.chosen

    # -----------------------------------------------------------------------

    def set_value(self, value: str) -> None:
        """Override. Choose a value.

        :param value: (str) One of the values of the choice, or an empty string
        :raises: sppasTypeError: It is not a string
        :raises: sppasValueError: It is not one of the values

        """
        self.__choice.choose(value)

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Override. Choose what a page sent, and nothing if it is not one of the values.

        :param data: (dict) What a page sent

        """
        self.__choice.parse(data.get(self.name, ""))

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    value = property(get_value, set_value)
    choice = property(get_choice, None)
