"""
:filename: sppas.ui.swapp.services.filters.filters_record.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What one request of the service of the filters holds.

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

from sppas.core.coreutils import sppasTypeError

from .filters_choices import swappFilterChoices
from .filters_setting import swappFilterSetting

# ---------------------------------------------------------------------------

# The tasks of this service. The name of a task is the name of the event which
# carries it, and its value is what the task is about, if anything.
TASK_ADD = "filters_add"
TASK_REMOVE = "filters_remove"
TASK_APPLY = "filters_apply"
TASK_CANCEL = "filters_cancel"

TASKS = (TASK_ADD, TASK_REMOVE, TASK_APPLY, TASK_CANCEL)

# The values of the task which applies the criteria.
APPLY_ALL = "and"
APPLY_ANY = "or"

# The field which carries what is set, and the prefix of the name of the ones
# the user fills in.
FIELD_SETTING = "filters_setting"
FIELD_PREFIX = "filters_"

FIELD_PROPERTY = FIELD_PREFIX + "property"
FIELD_SELECTED = FIELD_PREFIX + "selected"
FIELD_TIERNAME = FIELD_PREFIX + "tiername"
FIELD_ANNOT_FORMAT = FIELD_PREFIX + "annot_format"
FIELD_FIT = FIELD_PREFIX + "fit"

# The fields of a criterion or of a time relation: they follow its name.
FIELD_COMPARISON = "comparison"
FIELD_VALUE = "value"
FIELD_NEGATED = "negated"
FIELD_CASE = "case_sensitive"
FIELD_CHOSEN = "chosen"

# What precedes the comparison of a text, in its field, when it is negated.
NEGATED_PREFIX = "not_"

# ---------------------------------------------------------------------------


class swappFiltersRecord:
    """What one request holds: its task, what is set, and what the user gave.

    It serializes itself for transport and parses itself back, and it is held
    by nobody between two requests.

    """

    def __init__(self, system: str):
        """Create a record with the starting values of a filter system.

        :param system: (str) The filter system to set
        :raises: sppasValueError: Unknown filter system

        """
        self.__task = ""
        self.__asked = ""
        self.__setting = swappFilterSetting(system)
        self.__given = dict()
        self.__said = dict()

    # -----------------------------------------------------------------------

    @staticmethod
    def field_of(name: str, field: str) -> str:
        """Return the name of a field of a criterion or of a time relation.

        :param name: (str) A property, or a relation
        :param field: (str) What the field carries
        :return: (str)

        """
        return FIELD_PREFIX + name + "_" + field

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return everything the next request needs, which is not in a field to fill in.

        :return: (dict) One entry per name, each of them a string

        """
        return {FIELD_SETTING: self.__setting.serialize()}

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(data: dict, system: str) -> swappFiltersRecord:
        """Return the record of what a page sent.

        A box which is not checked is not sent by a page: it is read only if
        the form it belongs to was sent.

        :param data: (dict) What a page sent
        :param system: (str) The filter system to set
        :raises: sppasTypeError: The given data is not a dictionary
        :raises: sppasValueError: Unknown filter system
        :return: (swappFiltersRecord) With the starting values if nothing was sent

        """
        if isinstance(data, dict) is False:
            raise sppasTypeError(data, "dict")

        _record = swappFiltersRecord(system)
        for _task in TASKS:
            if _task in data:
                _record.__task = _task
                _record.__asked = str(data[_task])

        if FIELD_SETTING not in data:
            return _record

        _record.__setting = swappFilterSetting.rebuild(data[FIELD_SETTING], system)
        for _name in data:
            if _name.startswith(FIELD_PREFIX) is True and _name != FIELD_SETTING and _name not in TASKS:
                _record.__given[_name] = str(data[_name])

        if FIELD_TIERNAME in _record.__given:
            _record.__setting.tiername = _record.__given[FIELD_TIERNAME]
            _record.__setting.annot_format = FIELD_ANNOT_FORMAT in _record.__given
            _record.__setting.fit = FIELD_FIT in _record.__given

        return _record

    # -----------------------------------------------------------------------

    def forget(self, name: str) -> None:
        """Forget what the user gave in the fields of a criterion.

        :param name: (str) A property

        """
        for _field in (FIELD_COMPARISON, FIELD_VALUE, FIELD_NEGATED, FIELD_CASE):
            self.__given.pop(swappFiltersRecord.field_of(name, _field), None)

    # -----------------------------------------------------------------------

    def cancel(self) -> None:
        """Forget all that is set, and all that the user gave."""
        self.__setting = swappFilterSetting(self.__setting.system)
        self.__given = dict()
        self.__said = dict()

    # -----------------------------------------------------------------------

    def say(self, name: str, message: str) -> None:
        """Say why the values given for a criterion or a relation can't be used.

        :param name: (str) A property, or a relation
        :param message: (str) What is said beside its field

        """
        self.__said[name] = str(message)

    # -----------------------------------------------------------------------
    # Getters
    # -----------------------------------------------------------------------

    def get_task(self) -> str:
        """Return the task the request asks for, empty if none (str)."""
        return self.__task

    def get_asked(self) -> str:
        """Return what the task is about, empty if nothing (str)."""
        return self.__asked

    def get_setting(self) -> swappFilterSetting:
        """Return what is set (swappFilterSetting)."""
        return self.__setting

    def get_given(self) -> dict:
        """Return what the user gave, by name of field (dict)."""
        return self.__given

    def get_said(self) -> dict:
        """Return why values can't be used, by name of property or relation (dict)."""
        return self.__said

    def get_property_given(self) -> str:
        """Return the property the user is setting a criterion on (str)."""
        _properties = list(swappFilterChoices().get_properties())
        _name = self.__given.get(FIELD_PROPERTY, "")
        if _name in _properties:
            return _name

        return _properties[0]

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    task = property(get_task, None)
    asked = property(get_asked, None)
    setting = property(get_setting, None)
    given = property(get_given, None)
    said = property(get_said, None)
