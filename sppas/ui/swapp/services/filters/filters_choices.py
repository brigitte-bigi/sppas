"""
:filename: sppas.ui.swapp.services.filters.filters_choices.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What can be set in the filters, with its words and its starting values.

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

from sppas.ui import _

# ---------------------------------------------------------------------------

# The properties a criterion is about.
TEXT = "text"
INTEGER = "integer"
FLOAT = "float"
BOOLEAN = "boolean"
NB_LABELS = "nb_labels"
DURATION = "duration"
LOC_FLOAT = "loc_float"
LOC_INTEGER = "loc_integer"

# The comparison whose value is a regular expression.
REGEXP = "regexp"

# The options of a time relation.
MAX_DELAY = "max_delay"
OVERLAP_MIN = "overlap_min"
PERCENT = "percent"
LENGTH = "length"

# The compared length which requires nothing.
ANY_LENGTH = "any"

# What a new setting starts with.
START_TIERNAME = "Filtered"
START_RELATION = "equals"

# ---------------------------------------------------------------------------

MSG_EQUAL = _("equal to")
MSG_NOT_EQUAL = _("not equal to")
MSG_GT = _("greater than")
MSG_LT = _("less than")
MSG_GE = _("greater or equal to")
MSG_LE = _("less or equal to")

MSG_FLOAT = _("Float")
MSG_INTEGER = _("Integer")

# The filters of the "Single filter", in the order of their buttons, and the
# properties each one can be set on, in the order of their tabs.
FILTERS = {
    "tag": (TEXT, INTEGER, FLOAT, BOOLEAN),
    "loc": (LOC_FLOAT, LOC_INTEGER),
    "dur": (DURATION,),
    "nlab": (NB_LABELS,)
}

PROPERTIES = {
    TEXT: _("String"),
    INTEGER: MSG_INTEGER,
    FLOAT: MSG_FLOAT,
    BOOLEAN: _("Boolean"),
    LOC_FLOAT: MSG_FLOAT,
    LOC_INTEGER: MSG_INTEGER,
    DURATION: _("Duration"),
    NB_LABELS: _("Nb labels")
}

VALUES = {
    "equal": MSG_EQUAL,
    "different": MSG_NOT_EQUAL,
    "greater": MSG_GT,
    "lower": MSG_LT,
    "greater_or_equal": MSG_GE,
    "lower_or_equal": MSG_LE
}

NUMBERS = {
    "equal": MSG_EQUAL,
    "greater": MSG_GT,
    "lower": MSG_LT
}

LOCALIZATIONS = {
    "starting_at": _("starting at"),
    "ending_at": _("ending at")
}

COMPARISONS = {
    TEXT: {
        "exact": _("exact"),
        "contains": _("contains"),
        "starts_with": _("starts with"),
        "ends_with": _("ends with"),
        REGEXP: _("match (regexp)")
    },
    INTEGER: NUMBERS,
    FLOAT: NUMBERS,
    BOOLEAN: {
        "is": _("is")
    },
    LOC_FLOAT: LOCALIZATIONS,
    LOC_INTEGER: LOCALIZATIONS,
    DURATION: VALUES,
    NB_LABELS: VALUES
}

# The properties whose comparisons include the contrary of each of them: there
# is nothing to negate.
WITH_CONTRARIES = (BOOLEAN, DURATION, NB_LABELS)

# The comparison and the value a criterion on each property starts with.
STARTING_CRITERIA = {
    TEXT: ("contains", ""),
    INTEGER: ("greater", "0"),
    FLOAT: ("equal", "0.0"),
    BOOLEAN: ("is", "True"),
    LOC_FLOAT: ("ending_at", "0.000"),
    LOC_INTEGER: ("ending_at", "0"),
    DURATION: ("equal", "0.000"),
    NB_LABELS: ("equal", "0")
}

RELATIONS = {
    "equals": _("equals"),
    "before": _("before"),
    "after": _("after"),
    "meets": _("meets"),
    "metby": _("met by"),
    "overlaps": _("overlaps"),
    "overlappedby": _("overlapped by"),
    "starts": _("starts"),
    "startedby": _("started by"),
    "finishes": _("finishes"),
    "finishedby": _("finished by"),
    "during": _("during"),
    "contains": _("contains")
}

DESCRIPTIONS = {
    "equals": _("X and Y begin together and end together."),
    "before": _("X ends, then Y begins later."),
    "after": _("Y ends, then X begins later."),
    "meets": _("Y begins exactly when X ends."),
    "metby": _("X begins exactly when Y ends."),
    "overlaps": _("X begins first, and ends while Y lasts."),
    "overlappedby": _("Y begins first, and ends while X lasts."),
    "starts": _("X and Y begin together, and X ends first."),
    "startedby": _("X and Y begin together, and Y ends first."),
    "finishes": _("X and Y end together, and X begins last."),
    "finishedby": _("X and Y end together, and Y begins last."),
    "during": _("X begins after Y and ends before it."),
    "contains": _("Y begins after X and ends before it.")
}

# The drawing of each relation, when X and Y are: two intervals, an interval
# and a point, a point and an interval, two points. Empty if there is none.
DRAWINGS = {
    "equals": ("X |-----|\nY |-----|", "", "", "X |\nY |"),
    "before": ("X |-----|\nY               |-----|", "X |-----|\nY               |",
               "X |\nY   |-----|", "X |\nY   |"),
    "after": ("X               |-----|\nY |-----|", "X               |\nY |-----|",
              "X   |-----|\nY |", "X   |\nY |"),
    "meets": ("X |-----|\nY        |-----|", "", "", ""),
    "metby": ("X        |-----|\nY |-----|", "", "", ""),
    "overlaps": ("X |-----|\nY      |-----|", "", "", ""),
    "overlappedby": ("X     |-----|\nY |-----|", "", "", ""),
    "starts": ("X |---|\nY |-------|", "", "", ""),
    "startedby": ("X |-------|\nY |---|", "", "", ""),
    "finishes": ("X       |---|\nY |---------|", "", "", ""),
    "finishedby": ("X |--------|\nY      |---|", "", "", ""),
    "during": ("X    |---|\nY |--------|", "", "X      |\nY |------|", ""),
    "contains": ("X |--------|\nY    |---|", "X |-----|\nY     |", "", "")
}

# The options of each relation which has some, with their starting values.
OPTIONS = {
    "before": {MAX_DELAY: "3.0", LENGTH: ANY_LENGTH},
    "after": {MAX_DELAY: "3.0", LENGTH: ANY_LENGTH},
    "meets": {LENGTH: ANY_LENGTH},
    "metby": {LENGTH: ANY_LENGTH},
    "overlaps": {OVERLAP_MIN: "0.030", PERCENT: False, LENGTH: ANY_LENGTH},
    "overlappedby": {OVERLAP_MIN: "0.030", PERCENT: False, LENGTH: ANY_LENGTH}
}

LENGTHS = {
    ANY_LENGTH: _("any"),
    "shorter": _("shorter"),
    "equal": _("as long"),
    "longer": _("longer")
}

# ---------------------------------------------------------------------------


class swappFilterChoices:
    """Say what can be set: the criteria, the time relations, their options.

    What is given back is a copy, in the order it has to be shown.

    """

    def get_filters(self) -> dict:
        """Return the filters a criterion can be added with.

        :return: (dict) key=filter, value=tuple of the properties it can be set on

        """
        return dict(FILTERS)

    # -----------------------------------------------------------------------

    def get_properties(self) -> dict:
        """Return the properties a criterion can be about.

        :return: (dict) key=property, value=its name in words

        """
        return dict(PROPERTIES)

    # -----------------------------------------------------------------------

    def get_comparisons(self, name: str) -> dict:
        """Return the comparisons of a property.

        :param name: (str) A property
        :raises: KeyError: Unknown property
        :return: (dict) key=comparison, value=its name in words

        """
        return dict(COMPARISONS[name])

    # -----------------------------------------------------------------------

    def can_be_negated(self, name: str) -> bool:
        """Return True if negating a comparison of a property gives one more choice.

        :param name: (str) A property
        :return: (bool) False if the contrary of each comparison is a choice too

        """
        return name not in WITH_CONTRARIES

    # -----------------------------------------------------------------------

    def get_starting_criterion(self, name: str) -> tuple:
        """Return what the criterion on a property starts with.

        :param name: (str) A property
        :raises: KeyError: Unknown property
        :return: (tuple) The comparison, and the value

        """
        return STARTING_CRITERIA[name]

    # -----------------------------------------------------------------------

    def get_relations(self) -> dict:
        """Return the time relations.

        :return: (dict) key=relation, value=its name in words

        """
        return dict(RELATIONS)

    # -----------------------------------------------------------------------

    def get_description(self, relation: str) -> str:
        """Return what a time relation means, in words.

        :param relation: (str) Name of a relation
        :raises: KeyError: Unknown relation
        :return: (str)

        """
        return DESCRIPTIONS[relation]

    # -----------------------------------------------------------------------

    def get_drawings(self, relation: str) -> tuple:
        """Return the drawings of a time relation.

        :param relation: (str) Name of a relation
        :raises: KeyError: Unknown relation
        :return: (tuple of str) For two intervals, an interval and a point, a point and an interval, two points.
            A drawing is empty if there is none

        """
        return DRAWINGS[relation]

    # -----------------------------------------------------------------------

    def get_options(self, relation: str) -> dict:
        """Return the options of a time relation.

        :param relation: (str) Name of a relation
        :return: (dict) key=option, value=its starting value. Empty if the relation has no option

        """
        if relation not in OPTIONS:
            return dict()

        return dict(OPTIONS[relation])

    # -----------------------------------------------------------------------

    def get_lengths(self) -> dict:
        """Return how the length of X can be compared to the one of Y.

        :return: (dict) key=length, value=its name in words

        """
        return dict(LENGTHS)
