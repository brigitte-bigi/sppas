# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.wkps.filebase.py
:author:   Barthélémy Drabczuk, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Base class for a data structure of the workspace manager.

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

Define a base class to represent any kind of data with an id and a state
and define the class to represent this latter.

"""

from __future__ import annotations
from sppas.core.coreutils import sppasUnicode

from .wkpexc import FileIdValueError

# ---------------------------------------------------------------------------


class States(object):
    """All states of any FileBase.

    :Example:

        >>>with States() as s:
        >>>    print(s.UNUSED)

    This class is a solution to mimic an 'Enum' but is compatible with both
    Python 2.7 and Python 3+.

    """

    def __init__(self):
        """Create the dictionary."""
        self.__dict__ = dict(
            MISSING=-1,
            UNUSED=0,
            CHECKED=1,
            LOCKED=2,
            AT_LEAST_ONE_CHECKED=3,
            AT_LEAST_ONE_LOCKED=4
        )

    # -----------------------------------------------------------------------

    def __enter__(self) -> States:
        return self

    # -----------------------------------------------------------------------

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        pass

# ---------------------------------------------------------------------------


class FileBase(object):
    """Represent any type of data with an identifier and a state.

    """

    def __init__(self, identifier: str):
        """Constructor of a FileBase.

        Data structure to store an identifier (str) and a state (States).

        :param identifier: (str) Any un-modifiable string.
        :raises: FileIdValueError: The identifier is empty

        """
        self.__id = FileBase.validate_id(identifier)
        self._state = States().UNUSED

    # -----------------------------------------------------------------------

    @staticmethod
    def validate_id(identifier: str) -> str:
        """Return the given identifier if it matches the requirements.

        An identifier must contain at least one character which is not a
        whitespace.

        :param identifier: (str) Key to be validated
        :raises: FileIdValueError: The identifier is empty
        :return: (str) The identifier, as it was given

        """
        su = sppasUnicode(identifier)
        ide = su.unicode().strip()

        if len(ide) < 1:
            raise FileIdValueError

        return su.unicode()

    # -----------------------------------------------------------------------

    def get_id(self) -> str:
        """Return the identifier (str)."""
        return self.__id

    # -----------------------------------------------------------------------

    def get_state(self) -> int:
        """Return the state (States)."""
        return self._state

    # -----------------------------------------------------------------------

    def set_state(self, value: int):
        """Set a state (to be overridden).

        :param value: (States) The state value to assign
        :return: (bool or list)

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def match(self, functions: list, logic_bool: str = "and") -> bool:
        """Return True if this instance matches all or any of the functions.

        Functions are defined in a comparator. They return a boolean.
        The type of the value depends on the function.
        The logical not is used to reverse the result of the function.

        :param functions: list of (function, value, logical_not)
        :param logic_bool: (str) Apply a logical "and" or a logical "or" between the functions.
        :return: (bool)

        """
        matches = list()
        for func, value, logical_not in functions:
            if logical_not is True:
                matches.append(not func(self, value))
            else:
                matches.append(func(self, value))

        if logic_bool == "and":
            is_matching = all(matches)
        else:
            is_matching = any(matches)

        return is_matching

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    id = property(get_id, None)
    state = property(get_state, set_state)

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __format__(self, fmt: str) -> str:
        """Allow to show the class at a given format.

        :param fmt: (str) the wanted format of string
        :return: (str)

        """
        return str(self).__format__(fmt)

    # -----------------------------------------------------------------------

    def __str__(self) -> str:
        """The string conversion of the object.

        :return: (str)

        """
        return '{!s:s}'.format(self.__id)

    # -----------------------------------------------------------------------

    def __repr__(self) -> str:
        """String conversion when called by print.

        :return: (str) Printed representation of the object.

        """
        return 'File: {!s:s}'.format(self.__id)

    # -----------------------------------------------------------------------

    def __eq__(self, other) -> bool:
        """Allows to compare self with other by using "==".

        Compare the identifier, but not the state.

        :param other: (FileName, str)

        """
        if other is not None:
            if isinstance(other, FileBase):
                return self.id == other.id
            else:
                return self.id == other

        return False

    # -----------------------------------------------------------------------

    def __ne__(self, other) -> bool:
        """Allows to compare self with other by using "!=".

        Compare the identifier, but not the state.

        :param other: (FileName, str)

        """
        return not self == other

    # -----------------------------------------------------------------------

    def __gt__(self, other) -> bool:
        """Allows to compare self with other by using ">".

        Can be used, for example, to sort a list of instances alphabetically.

        :param other: (FileName, str)

        """
        if other is None:
            return False
        if isinstance(other, FileBase) is True:
            return self.id > other.id
        return self.id > other

    # -----------------------------------------------------------------------

    def __lt__(self, other) -> bool:
        """Allows to compare self with other by using "<".

        Can be used, for example, to sort a list of instances alphabetically.

        :param other: (FileName, str)

        """
        if other is None:
            return False
        if isinstance(other, FileBase) is True:
            return self.id < other.id
        return self.id < other

    # -----------------------------------------------------------------------

    def __hash__(self) -> int:
        """Return the hash of the identifier.

        Two instances which are equal have the same hash, and the hash does
        not change when the state is changing.

        :return: (int)

        """
        return hash(self.get_id())
