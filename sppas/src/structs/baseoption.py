# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.structs.baseoption.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Classes to manage an un-typed value, with its type and its description.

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
# distutils package is removed in python version 3.12 (PEP 632)
# from distutils.util import strtobool
from sppas.core.coreutils import u
from sppas.core.coreutils import text_type
from sppas.core.coreutils import binary_type

# ----------------------------------------------------------------------------


def strtobool(val: str) -> int:
    """Convert a string representation of truth to true (1) or false (0).

    True values are 'y', 'yes', 't', 'true', 'on', and '1'.
    False values are 'n', 'no', 'f', 'false', 'off', and '0'.
    Unknown values are the rest!

    It is useful to solve the following:
    >>> bool("False")
    >>> True

    :example:
    >>> bool(strtobool("False"))
    >>> False
    >>> bool(strtobool("y"))
    >>> True
    >>> bool(strtobool("foo"))
    >>> True

    :param val: (str) A string, whatever its case
    :return: (int) 1 for True, 0 for False, -1 for unknown.

    """
    val = val.lower()
    if val in ('y', 'yes', 't', 'true', 'on', '1'):
        return 1
    elif val in ('n', 'no', 'f', 'false', 'off', '0'):
        return 0

    return -1

# ----------------------------------------------------------------------------


class sppasBaseOption(object):
    """Class to deal with one option.

    In many situations, we have to store an un-typed data and its type
    separately, plus eventually other information like a description.
    Such data is called "option".

    An option is a set of data with a main value and its type, plus 3 other
    variables to store any kind of information. By default, the type of an
    option is "str", the value is an empty string and the name, text and
    description are all empty strings.

    >>> o = sppasBaseOption("integer", "3")
    >>> v = o.get_value()
    >>> type(v)
    >>> <class 'int'>
    >>> v = o.get_untypedvalue()
    >>> type(v)
    >>> <class 'str'>

    """

    type_mappings = {
        'float': float,
        'int': int,
        'bool': lambda x: bool(strtobool(x)),
        'str': str,
        'file': str,
        'filename': str,
        'filepath': str
    }

    def __init__(self, option_type: str, option_value=""):
        """Create a sppasBaseOption instance.

        The type of an option is one of the keys of type_mappings (i.e. 'int',
        'bool', 'float', ...). Notice that the type will be normalized. For
        example, 'int', 'integer', 'long' or 'short' will be all stored into
        'int' type.

        :param option_type: (str) Type of the option.
        :param option_value: (any) Un-typed value of the option.

        """
        self._type = ""
        self.set_type(option_type)
        self._value = option_value
        self._text = ""
        self._name = ""
        self._description = ""

    # ------------------------------------------------------------------------
    # Getters
    # ------------------------------------------------------------------------

    def get_type(self) -> str:
        """Return the type of the option.

        :return: (str) One of "bool", "int", "float", "str", "filename" or "filepath"

        """
        return self._type

    # ------------------------------------------------------------------------

    def get_untypedvalue(self):
        """Return the value as it was given.

        i.e. without taking the given type into account.

        :return: (any) Un-typed value of the option

        """
        return self._value

    # ------------------------------------------------------------------------

    def get_value(self):
        """Return the typed-value or None if the type is unknown.

        The values which are true are the ones of strtobool().

        :raises: ValueError: The value is not a number but the type is "int" or "float"
        :return: (bool|int|float|str|None) Value, converted into the type of the option

        """
        if self._type == "bool":
            if isinstance(self._value, bool):
                return self._value
            return strtobool(u(self._value).strip()) == 1

        elif self._type == "int":
            return int(self._value)

        elif self._type == "float":
            return float(self._value)

        elif self._type == "str" or self._type.startswith("file"):
            if isinstance(self._value, (text_type, binary_type)) is False:
                v = str(self._value)
            else:
                v = self._value
            return u(v)

        return None

    # ------------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of this option."""
        return self._name

    # ------------------------------------------------------------------------

    def get_text(self) -> str:
        """Return the brief text which describes the option."""
        return self._text

    # ------------------------------------------------------------------------

    def get_description(self) -> str:
        """Return the long text which describes the option."""
        return self._description

    # ------------------------------------------------------------------------
    # Setters
    # ------------------------------------------------------------------------

    def set(self, other: sppasBaseOption) -> None:
        """Set self from another instance.

        :param other: (sppasBaseOption) The option from which to get info.

        """
        self._type = other.get_type()
        self._value = other.get_untypedvalue()
        self._text = other.get_text()
        self._name = other.get_name()
        self._description = other.get_description()

    # ------------------------------------------------------------------------

    def set_type(self, option_type: str) -> bool:
        """Set a new type.

        Possible types are: 'int', 'bool', 'float', 'filename', 'filepath'.
        Any other given type is set to 'str'.

        :param option_type: (str) Type of the option
        :return: (bool) False if the type is set to 'str'

        """
        option_type = str(option_type)
        option_type = option_type.lower()

        if option_type.startswith('bool'):
            self._type = "bool"
            return True

        elif option_type.startswith('int') or \
                option_type == 'long' or \
                option_type == 'short':
            self._type = "int"
            return True

        elif option_type == 'float' or option_type == 'double':
            self._type = "float"
            return True

        elif "file" in option_type:
            if "name" in option_type:
                self._type = "filename"
                return True

            elif "path" in option_type:
                self._type = "filepath"
                return True

        self._type = "str"
        return False

    # ------------------------------------------------------------------------

    def set_value(self, value) -> None:
        """Set a new value.

        :param value: (any) Un-typed value of the option.

        """
        self._value = value

    # ------------------------------------------------------------------------

    def set_name(self, name: str) -> None:
        """Set a name to describe the option.

        :param name: (str) Name of the option.

        """
        self._name = name

    # ------------------------------------------------------------------------

    def set_text(self, text: str) -> None:
        """Set a brief text to describe the option.

        :param text: (str) Brief text about the option.

        """
        self._text = text

    # ------------------------------------------------------------------------

    def set_description(self, description: str) -> None:
        """Set a long text to describe the option.

        :param description: (str) Option description.

        """
        self._description = description

# ----------------------------------------------------------------------------


class sppasOption(sppasBaseOption):
    """Adds a key to a sppasBaseOption.

    """

    def __init__(self, option_key, option_type: str = "str", option_value=""):
        """Create a sppasOption instance.

        :param option_key: (any) An identifier for that option.
        :param option_type: (str) Type of the option.
        :param option_value: (any) Un-typed value of the option.

        """
        super(sppasOption, self).__init__(option_type, option_value)
        self._key = option_key

    # ----------------------------------------------------------------------------

    def get_key(self):
        """Return the key of that option.

        :return: (any) Identifier of the option

        """
        return self._key
