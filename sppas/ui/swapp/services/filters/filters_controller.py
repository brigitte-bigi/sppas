"""
:filename: sppas.ui.swapp.services.filters.filters_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The tasks of the service of the filters.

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

from .filters_acceptance import swappFilterAcceptance
from .filters_choices import LENGTH
from .filters_choices import MAX_DELAY
from .filters_choices import OVERLAP_MIN
from .filters_choices import PERCENT
from .filters_choices import REGEXP
from .filters_choices import TEXT
from .filters_choices import swappFilterChoices
from .filters_criterion import swappFilterCriterion
from .filters_record import APPLY_ANY
from .filters_record import FIELD_CASE
from .filters_record import FIELD_CHOSEN
from .filters_record import FIELD_COMPARISON
from .filters_record import FIELD_NEGATED
from .filters_record import FIELD_SELECTED
from .filters_record import FIELD_VALUE
from .filters_record import NEGATED_PREFIX
from .filters_record import TASK_ADD
from .filters_record import TASK_APPLY
from .filters_record import TASK_CANCEL
from .filters_record import TASK_REMOVE
from .filters_record import TASKS
from .filters_record import swappFiltersRecord
from .filters_relation import swappFilterRelation
from .filters_setting import SYSTEM_SINGLE
from .filters_setting import swappFilterSetting
from .filters_view import swappFiltersView

# ---------------------------------------------------------------------------


class swappFiltersController:
    """Read the task a request carries, and do it.

    What is set is read again from what the page sent, one task is done, and
    the filters are then being set, ready to be applied, or canceled.

    """

    def __init__(self, view: swappFiltersView, system: str, with_points: bool = False):
        """Create the controller of a filter system.

        :param view: (swappFiltersView) The view of this service
        :param system: (str) The filter system to set
        :param with_points: (bool) A tier has points: the intersection can't be asked for
        :raises: sppasValueError: Unknown filter system

        """
        self.__view = view
        self.__system = system
        self.__with_points = with_points
        self.__acceptance = swappFilterAcceptance()
        self.__choices = swappFilterChoices()
        self.__record = swappFiltersRecord(system)
        self.__ready = False
        self.__canceled = False

    # -----------------------------------------------------------------------

    @staticmethod
    def is_a_task(data: dict) -> bool:
        """Return True if the given data carries a task of this service.

        :param data: (dict) What a page sent
        :return: (bool)

        """
        if isinstance(data, dict) is False:
            return False
        for _task in TASKS:
            if _task in data:
                return True

        return False

    # -----------------------------------------------------------------------

    def handle(self, data: dict) -> None:
        """Read what is set from what a page sent, and do the task it asks.

        :param data: (dict) What a page sent

        """
        self.__record = swappFiltersRecord.parse(data, self.__system)
        if self.__with_points is True:
            self.__record.setting.fit = False
        self.__ready = False
        self.__canceled = False

        if self.__record.task == TASK_ADD:
            self.__add_criterion()
        elif self.__record.task == TASK_REMOVE:
            self.__remove_criterion()
        elif self.__record.task == TASK_APPLY:
            self.__apply()
        elif self.__record.task == TASK_CANCEL:
            self.__cancel()

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build the form from the record."""
        self.__view.populate_tree_content(self.__record, self.__with_points)

    # -----------------------------------------------------------------------

    def get_setting(self) -> swappFilterSetting:
        """Return what is set (swappFilterSetting)."""
        return self.__record.setting

    # -----------------------------------------------------------------------

    def is_ready(self) -> bool:
        """Return True if the user asked to apply filters which can be used.

        :return: (bool)

        """
        return self.__ready

    # -----------------------------------------------------------------------

    def is_canceled(self) -> bool:
        """Return True if the user canceled, or applied no criterion.

        :return: (bool)

        """
        return self.__canceled

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __add_criterion(self) -> None:
        """Add the criterion the user gave, or say why it can't be used."""
        if self.__system != SYSTEM_SINGLE:
            return

        _name = self.__record.get_property_given()
        _criterion = self.__criterion_given(_name)
        if self.__acceptance.accepts(_criterion) is True:
            self.__record.setting.add_criterion(_criterion)
            for _property in self.__choices.get_properties():
                self.__record.forget(_property)
        else:
            self.__record.say(_name, self.__acceptance.what_is_expected(_criterion))

    # -----------------------------------------------------------------------

    def __remove_criterion(self) -> None:
        """Remove the criterion which is selected in the table, if any."""
        _rank = self.__record.given.get(FIELD_SELECTED, "")
        if _rank.isdecimal() is True:
            self.__record.setting.remove_criterion(int(_rank))

    # -----------------------------------------------------------------------

    def __apply(self) -> None:
        """Make the filters ready, or say which values can't be used."""
        if self.__system == SYSTEM_SINGLE:
            if len(self.__record.setting.get_criteria()) == 0:
                self.__cancel()
                return
            self.__record.setting.match_all = self.__record.asked != APPLY_ANY
        else:
            self.__choose_relations()

        self.__ready = len(self.__record.said) == 0

    # -----------------------------------------------------------------------

    def __cancel(self) -> None:
        """Forget all that is set."""
        self.__record.cancel()
        self.__canceled = True

    # -----------------------------------------------------------------------

    def __choose_relations(self) -> None:
        """Choose the relations the user checked, or say why one can't be used."""
        for _name in self.__choices.get_relations():
            if swappFiltersRecord.field_of(_name, FIELD_CHOSEN) not in self.__record.given:
                self.__record.setting.remove_relation(_name)
                continue
            _relation = self.__relation_given(_name)
            if self.__acceptance.accepts(_relation) is True:
                self.__record.setting.choose_relation(_relation)
            else:
                self.__record.say(_name, self.__acceptance.what_is_expected(_relation))

    # -----------------------------------------------------------------------

    def __criterion_given(self, name: str) -> swappFilterCriterion:
        """Return the criterion the user gave on a property.

        The texts are separated at the commas, without the spaces around
        them, but a regular expression is a single one.

        :param name: (str) The property
        :return: (swappFilterCriterion)

        """
        _given = self.__record.given
        _comparison = _given.get(swappFiltersRecord.field_of(name, FIELD_COMPARISON), "")
        _value = _given.get(swappFiltersRecord.field_of(name, FIELD_VALUE), "")
        _negated = False
        if self.__choices.can_be_negated(name) is True:
            _negated = swappFiltersRecord.field_of(name, FIELD_NEGATED) in _given
        if _comparison.startswith(NEGATED_PREFIX) is True:
            _negated = True
            _comparison = _comparison[len(NEGATED_PREFIX):]

        _values = [_value]
        if name == TEXT and _comparison != REGEXP:
            _values = [" ".join(_text.split()) for _text in _value.split(",")]
        elif name != TEXT:
            _values = [_value.strip()]
        _case_sensitive = True
        if name == TEXT and _comparison != REGEXP:
            _case_sensitive = swappFiltersRecord.field_of(name, FIELD_CASE) in _given

        return swappFilterCriterion(name, _comparison, _values, _negated, _case_sensitive)

    # -----------------------------------------------------------------------

    def __relation_given(self, name: str) -> swappFilterRelation:
        """Return the time relation the user gave, with its options.

        :param name: (str) The relation
        :return: (swappFilterRelation)

        """
        _options = dict()
        for _option in (MAX_DELAY, OVERLAP_MIN, LENGTH):
            _field = swappFiltersRecord.field_of(name, _option)
            if _field in self.__record.given:
                _options[_option] = self.__record.given[_field].strip()
        _options[PERCENT] = self.__record.given.get(swappFiltersRecord.field_of(name, PERCENT), "") == "True"

        return swappFilterRelation(name, _options)
