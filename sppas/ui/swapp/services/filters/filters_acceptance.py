"""
:filename: sppas.ui.swapp.services.filters.filters_acceptance.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Whether the values of a filter can be used, and what they must be.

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
import math
import re

from sppas.ui import _

from .filters_choices import BOOLEAN
from .filters_choices import DURATION
from .filters_choices import FLOAT
from .filters_choices import INTEGER
from .filters_choices import LOC_FLOAT
from .filters_choices import LOC_INTEGER
from .filters_choices import MAX_DELAY
from .filters_choices import NB_LABELS
from .filters_choices import OVERLAP_MIN
from .filters_choices import REGEXP
from .filters_choices import TEXT
from .filters_choices import swappFilterChoices
from .filters_criterion import swappFilterCriterion
from .filters_relation import swappFilterRelation

# ---------------------------------------------------------------------------

MSG_EXPECTED_REGEXP = _("A valid regular expression is expected.")
MSG_EXPECTED_NATURAL = _("An integer is expected, 0 or more.")
MSG_EXPECTED_PERCENT = _("A percentage is expected, from 0 to 100.")

MSG_EXPECTED = {
    TEXT: _("At least one text is expected, and none of them can be empty."),
    INTEGER: _("An integer is expected."),
    FLOAT: _("A number is expected."),
    BOOLEAN: _("True or false is expected."),
    NB_LABELS: MSG_EXPECTED_NATURAL,
    DURATION: _("A duration is expected, 0 or more."),
    LOC_FLOAT: _("A time is expected, 0 or more."),
    LOC_INTEGER: MSG_EXPECTED_NATURAL,
    MAX_DELAY: _("A duration in seconds is expected, 0 or more."),
    OVERLAP_MIN: _("A duration in seconds is expected, 0 or more.")
}

# ---------------------------------------------------------------------------


class swappFilterAcceptance:
    """Say whether what is given for a filter can be used.

    It is given a criterion or a time relation, and it answers. It modifies
    nothing.

    """

    def __init__(self):
        """Create the acceptance, with what can be set."""
        self.__choices = swappFilterChoices()

    # -----------------------------------------------------------------------

    def accepts(self, given: swappFilterCriterion | swappFilterRelation) -> bool:
        """Return True if every value of the given filter can be used.

        :param given: (swappFilterCriterion|swappFilterRelation)
        :return: (bool)

        """
        if isinstance(given, swappFilterCriterion) is True:
            return self.__accepts_criterion(given)
        if isinstance(given, swappFilterRelation) is True:
            return self.__accepts_relation(given)

        return False

    # -----------------------------------------------------------------------

    def what_is_expected(self, given: swappFilterCriterion | swappFilterRelation) -> str:
        """Return what the values of the given filter must be, in words.

        :param given: (swappFilterCriterion|swappFilterRelation)
        :return: (str) Empty if nothing in particular is expected

        """
        if isinstance(given, swappFilterCriterion) is True:
            if given.comparison == REGEXP:
                return MSG_EXPECTED_REGEXP
            return MSG_EXPECTED.get(given.name, "")

        if given.percent is True:
            return MSG_EXPECTED_PERCENT
        for _option in given.get_options():
            if _option in MSG_EXPECTED:
                return MSG_EXPECTED[_option]

        return ""

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __accepts_criterion(self, criterion: swappFilterCriterion) -> bool:
        """Return True if the comparison exists and its values can be used."""
        if criterion.name not in self.__choices.get_properties():
            return False
        if criterion.comparison not in self.__choices.get_comparisons(criterion.name):
            return False
        if len(criterion.values) == 0:
            return False
        # Only a text can be compared to several values.
        if len(criterion.values) > 1 and (criterion.name != TEXT or criterion.comparison == REGEXP):
            return False

        for _value in criterion.values:
            if swappFilterAcceptance.__accepts_value(criterion, _value) is False:
                return False

        return True

    # -----------------------------------------------------------------------

    @staticmethod
    def __accepts_value(criterion: swappFilterCriterion, value: str) -> bool:
        """Return True if the value is of the kind the criterion compares."""
        if criterion.comparison == REGEXP:
            return swappFilterAcceptance.__is_regexp(value)
        if criterion.name == TEXT:
            return len(value.strip()) > 0
        if criterion.name == BOOLEAN:
            return value in ("True", "False")
        if criterion.name == INTEGER:
            return swappFilterAcceptance.__is_integer(value)
        if criterion.name in (LOC_INTEGER, NB_LABELS):
            return swappFilterAcceptance.__is_integer(value) is True and int(value) >= 0
        if criterion.name == FLOAT:
            return swappFilterAcceptance.__is_number(value)

        return swappFilterAcceptance.__is_positive(value)

    # -----------------------------------------------------------------------

    def __accepts_relation(self, relation: swappFilterRelation) -> bool:
        """Return True if the relation exists and its options can be used."""
        if relation.name not in self.__choices.get_relations():
            return False
        if relation.length not in self.__choices.get_lengths():
            return False

        _options = relation.get_options()
        if MAX_DELAY in _options and swappFilterAcceptance.__is_positive(relation.max_delay) is False:
            return False
        if OVERLAP_MIN in _options:
            if swappFilterAcceptance.__is_positive(relation.overlap_min) is False:
                return False
            if relation.percent is True and float(relation.overlap_min) > 100.:
                return False

        return True

    # -----------------------------------------------------------------------

    @staticmethod
    def __is_regexp(value: str) -> bool:
        """Return True if the value is a regular expression which is not empty."""
        if len(value) == 0:
            return False
        try:
            re.compile(value)
        except re.error:
            return False

        return True

    # -----------------------------------------------------------------------

    @staticmethod
    def __is_number(value: str) -> bool:
        """Return True if the value is a finite number."""
        try:
            return math.isfinite(float(value))
        except ValueError:
            return False

    # -----------------------------------------------------------------------

    @staticmethod
    def __is_positive(value: str) -> bool:
        """Return True if the value is a finite number, 0 or more."""
        return swappFilterAcceptance.__is_number(value) is True and float(value) >= 0.

    # -----------------------------------------------------------------------

    @staticmethod
    def __is_integer(value: str) -> bool:
        """Return True if the value is an integer."""
        try:
            int(value)
        except ValueError:
            return False

        return True
