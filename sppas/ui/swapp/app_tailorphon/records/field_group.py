"""
:filename: sppas.ui.swapp.app_tailorphon.records.field_group.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The fields whose names start the same way.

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

from .field import swappField

# ---------------------------------------------------------------------------


class swappFieldGroup:
    """The fields whose names start the same way, when their number is not known.

    For example, a new token has one field for each of its pronunciations, and their names
    end with a number.

    :example:
    >>> group = swappFieldGroup("tailorphon_pronunciations_")
    >>> group.get_field("1").name
    "tailorphon_pronunciations_1"
    >>> group.parse({"tailorphon_pronunciations_1": "p-t-i"})
    {"1": "p-t-i"}

    """

    def __init__(self, start: str):
        """Create a group of fields.

        :param start: (str) What the names of the fields start with
        :raises: sppasTypeError: It is not a string

        """
        if isinstance(start, str) is False:
            raise sppasTypeError(start, "str")

        self.__start = start

    # -----------------------------------------------------------------------

    def get_field(self, end: str, value: str = "") -> swappField:
        """Return a field of the group.

        :param end: (str) The end of its name
        :param value: (str) Its value
        :return: (swappField)

        """
        return swappField(self.__start + end, value)

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> dict:
        """Return the values a page sent for the fields of the group.

        :param data: (dict) What a page sent
        :return: (dict) key=the end of the name of a field, value=str

        """
        _values = dict()
        for _name in data:
            if _name.startswith(self.__start) is True:
                _end = _name.removeprefix(self.__start)
                _field = self.get_field(_end)
                _field.parse(data)
                _values[_end] = _field.value

        return _values

    # -----------------------------------------------------------------------

    def parse_numbered(self, data: dict) -> list:
        """Return the values of the fields which are numbered, from 1 to the first one the page did not send.

        :param data: (dict) What a page sent
        :return: (list of str)

        """
        _sent = self.parse(data)
        _values = list()
        _i = 1
        while str(_i) in _sent:
            _values.append(_sent[str(_i)])
            _i += 1

        return _values

    # -----------------------------------------------------------------------

    def serialize(self, values: dict) -> dict:
        """Return values as the page transmits them.

        :param values: (dict) key=the end of the name of a field, value=str
        :return: (dict) key=the name of a field, value=str

        """
        _data = dict()
        for _end in values:
            _field = self.get_field(_end, values[_end])
            _data[_field.name] = _field.value

        return _data
