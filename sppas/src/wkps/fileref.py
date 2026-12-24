# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.wkps.fileref.py
:author:   Barthélémy Drabczuk, Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Data structures for the catalog of references of a workspace.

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
import re

from sppas.core.config import annots
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasIndexError
from sppas.core.coreutils import sppasUnicode

from .filebase import FileBase
from .wkpexc import AttributeTypeValueError
from .wkpexc import AttributeIdValueError
from .wkpexc import FileRemoveValueError
from .wkpexc import FileAddValueError

# ---------------------------------------------------------------------------


class sppasRefAttribute(object):
    """Represent any attribute with an id, a value, and a description.

    """

    VALUE_TYPES = ('str', 'int', 'float', 'bool')

    def __init__(self, identifier: str, value: str | None = None, att_type: str | None = None,
                 descr: str | None = None):
        """Constructor of sppasRefAttribute.

        :param identifier: (str) The identifier of the attribute
        :param value: (str) String representing the value of the attribute
        :param att_type: (str) One of the VALUE_TYPES
        :param descr: (str) A string to describe what the attribute is
        :raises: AttributeIdValueError: The identifier has not between 2 and 20 letters a-z, A-Z or numbers

        """
        self.__id = ""
        self.__set_id(identifier)

        self.__value = None
        self.set_value(value)
        
        self.__valuetype = 'str'
        self.set_value_type(att_type)

        self.__descr = None
        self.set_description(descr)

    # -----------------------------------------------------------------------

    @staticmethod
    def validate(identifier: str) -> bool:
        """Return True if the given identifier matches the requirements.

        An id must contain between 2 and 20 ASCII-characters only, i.e.
        letters a-z, letters A-Z and numbers 0-9.

        :example:
        >>> sppasRefAttribute.validate("age")
        True
        >>> sppasRefAttribute.validate("âge")
        False

        :param identifier: (str) Key to be validated
        :return: (bool)

        """
        return re.fullmatch("[a-zA-Z0-9]{2,20}", identifier) is not None

    # -----------------------------------------------------------------------

    def __set_id(self, identifier: str) -> None:
        su = sppasUnicode(identifier)
        identifier = su.unicode()

        if sppasRefAttribute.validate(identifier) is False:
            raise AttributeIdValueError(identifier)

        self.__id = identifier

    # -----------------------------------------------------------------------

    def get_id(self) -> str:
        """Return the identifier of the attribute."""
        return self.__id

    # -----------------------------------------------------------------------

    id = property(get_id, None)

    # -----------------------------------------------------------------------

    def get_value(self) -> str:
        """Return the current non-typed value.

        :return: (str)

        """
        if self.__value is None:
            return ""
        return self.__value

    # -----------------------------------------------------------------------

    def set_value(self, value: str | None) -> None:
        """Set a new value.

        :param value: (str)

        """
        if value is None:
            self.__value = None
        else:
            su = sppasUnicode(value)
            self.__value = su.to_strip()

    # -----------------------------------------------------------------------

    def get_value_type(self) -> str:
        """Return the current type of the value.

        :return: (str) Either: "str", "int", "float", "bool".

        """
        return self.__valuetype

    # -----------------------------------------------------------------------

    def set_value_type(self, type_name: str | None) -> None:
        """Set a new type for the current value.

        :param type_name: (str) the new type name
        :raises: sppasTypeError: The given name is not one of the VALUE_TYPES
        :raises: AttributeTypeValueError: The value can't be converted into this type

        """
        if type_name in sppasRefAttribute.VALUE_TYPES:
            self.__valuetype = type_name
            try:
                self.get_typed_value()
            except AttributeTypeValueError:
                self.__valuetype = 'str'
                raise

        elif type_name is None:
            self.__valuetype = 'str'

        else:
            raise sppasTypeError(type_name, " ".join(sppasRefAttribute.VALUE_TYPES))

    # -----------------------------------------------------------------------

    def get_typed_value(self) -> str | int | float | bool:
        """Return the current typed value.

        :raises: AttributeTypeValueError: The value can't be converted into its type
        :return: (str|int|float|bool) An empty string if there is no value and no other type

        """
        if self.__valuetype == 'str':
            return self.get_value()

        if self.__value is None:
            raise AttributeTypeValueError(self.__value, self.__valuetype)

        if self.__valuetype == 'bool':
            return self.__value.lower() == 'true'

        try:
            if self.__valuetype == 'int':
                return int(self.__value)
            return float(self.__value)
        except ValueError:
            raise AttributeTypeValueError(self.__value, self.__valuetype)

    # -----------------------------------------------------------------------

    def get_description(self) -> str:
        """Return current description of the attribute.

        :return: (str)

        """
        if self.__descr is None:
            return ""
        return self.__descr

    # -----------------------------------------------------------------------

    def set_description(self, description: str | None) -> None:
        """Set a new description of the attribute.

        :param description: (str)

        """
        if description is None:
            self.__descr = None
        else:
            su = sppasUnicode(description)
            self.__descr = su.to_strip()

    # ---------------------------------------------------------
    # Overloads
    # ----------------------------------------------------------

    def __str__(self) -> str:
        return '{:s}, {:s}, {:s}'.format(
            self.__id,
            self.get_value(),
            self.get_description())

    def __repr__(self) -> str:
        return '{:s}, {:s}, {:s}'.format(
            self.__id,
            self.get_value(),
            self.get_description())

    def __format__(self, fmt: str) -> str:
        return str(self).__format__(fmt)

    # -----------------------------------------------------------------------

    def __hash__(self) -> int:
        return hash((self.__id, self.get_typed_value(), self.get_description()))

    # -----------------------------------------------------------------------

    def __eq__(self, other) -> bool:
        if other is None:
            return False

        if isinstance(other, sppasRefAttribute) is False:
            return False
        if self.__id != other.get_id():
            return False
        if self.get_typed_value() != other.get_typed_value():
            return False
        if self.get_description() != other.get_description():
            return False
        return True

# ---------------------------------------------------------------------------


class sppasCatReference(FileBase):
    """Represent a reference in the catalogue of a workspace.

    Reference is a dictionary with a name. Its keys are only alphanumerics
    characters spaced with underscores and its values are all sppasRefAttribute
    objects.

    """

    def __init__(self, identifier: str):
        """Constructor of the sppasCatReference class.

        :param identifier: (str) identifier for the object, the name of the reference

        """
        super(sppasCatReference, self).__init__(identifier)

        self.__attributs = list()
        self.__type = annots.types[0]

        # A free to use member to expand the class
        self.subjoined = None

    # ------------------------------------------------------------------------

    def att(self, identifier: str) -> sppasRefAttribute | None:
        """Return the attribute matching the given identifier or None.

        :param identifier: (str) Id of a sppasRefAttribute
        :return: sppasRefAttribute or None if the identifier does not match
        any attribute of this reference.

        """
        su = sppasUnicode(identifier)
        identifier = su.unicode()
        for a in self.__attributs:
            if a.get_id() == identifier:
                return a

        return None

    # ------------------------------------------------------------------------

    def add(self, identifier: str, value: str | None = None, att_type: str | None = None,
            descr: str | None = None) -> None:
        """Append an attribute into the reference.

        :param identifier: (str) Id of a sppasRefAttribute
        :param value: (str) String representing the value of the attribute
        :param att_type: (str) One of 'str', 'bool', 'int', 'float'. Default is 'str'.
        :param descr: (str) A text to describe the attribute
        :raises: AttributeIdValueError: The identifier has not between 2 and 20 letters a-z, A-Z or numbers

        """
        self.append(sppasRefAttribute(identifier, value, att_type, descr))

    # ------------------------------------------------------------------------

    def append(self, att: sppasRefAttribute) -> None:
        """Append an attribute into a reference.

        :param att: (sppasRefAttribute)
        :raises: sppasTypeError: The given parameter is not a sppasRefAttribute
        :raises: FileAddValueError: An attribute already has this identifier

        """
        if isinstance(att, sppasRefAttribute) is False:
            raise sppasTypeError(att, "sppasRefAttribute")

        if att in self:
            raise FileAddValueError(att.get_id())

        self.__attributs.append(att)

    # ------------------------------------------------------------------------

    def pop(self, identifier: str | sppasRefAttribute) -> None:
        """Delete an attribute of this reference.

        :param identifier: (str, sppasRefAttribute) the attribute or its id to delete
        :raises: FileRemoveValueError: No attribute has this identifier

        """
        if identifier in self:
            if isinstance(identifier, sppasRefAttribute) is True:
                identifier = identifier.get_id()
            self.__attributs.remove(self.att(identifier))
        else:
            raise FileRemoveValueError(identifier)

    # ------------------------------------------------------------------------

    def set_state(self, state: int) -> bool:
        """Set the current state to a new one.

        :param state: (State)
        :raises: sppasTypeError: The given state is not an integer
        :return: (bool) The state has changed or not

        """
        if isinstance(state, int) is False:
            raise sppasTypeError(state, 'States')

        if self._state == state:
            return False

        self._state = state
        return True

    # ------------------------------------------------------------------------

    def get_type(self) -> str:
        """Returns the type of the Reference."""
        return self.__type

    # ------------------------------------------------------------------------

    def set_type(self, ann_type: str | int) -> None:
        """Set the type of the Reference within the authorized ones.

        :param ann_type: (int) One of the annots.types
        :raises: sppasIndexError: The given index is not the one of a type
        :raises: sppasTypeError: The given type is not one of the annots.types

        """
        if ann_type in annots.types:
            self.__type = ann_type
        else:
            try:
                ref_index = int(ann_type)
            except (TypeError, ValueError):
                raise sppasTypeError(ann_type, annots.types)

            if ref_index not in range(0, len(annots.types)):
                raise sppasIndexError(ref_index)
            self.__type = annots.types[ref_index]

    # ------------------------------------------------------------------------
    # Overloads
    # ------------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self.__attributs)

    def __str__(self) -> str:
        return '{:s}: {!s:s}'.format(self.id, self.__attributs)

    def __repr__(self) -> str:
        return '{:s}: {!s:s}'.format(self.id, self.__attributs)

    def __format__(self, fmt: str) -> str:
        return str(self).__format__(fmt)

    def __iter__(self):
        for att in self.__attributs:
            yield att

    def __contains__(self, att: str | sppasRefAttribute) -> bool:
        """Return true if self contains the given attribute/identifier.

        :param att: (str or sppasRefAttribute)

        """
        if isinstance(att, sppasRefAttribute) is False:
            try:
                att = sppasRefAttribute(att)
            except (TypeError, ValueError):
                return False

        for a in self.__attributs:
            if a.get_id() == att.get_id():
                return True

        return False
