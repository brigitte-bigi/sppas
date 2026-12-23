"""
:filename: sppas.ui.swapp.services.filters.filters_tier.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The filtering of a tier by sppas, with what is set.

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
from sppas.src.analysis.tierfilters import RelationFilterTier
from sppas.src.analysis.tierfilters import SingleFilterTier
from sppas.src.anndata import sppasTier

from .filters_choices import MAX_DELAY
from .filters_choices import OVERLAP_MIN
from .filters_choices import REGEXP
from .filters_choices import TEXT
from .filters_criterion import swappFilterCriterion
from .filters_relation import swappFilterRelation
from .filters_setting import SYSTEM_RELATION
from .filters_setting import swappFilterSetting

# ---------------------------------------------------------------------------

# What sppas names the comparisons of the number of labels, and of the duration.
NLAB_FUNCTIONS = {
    "equal": "leq",
    "different": "lne",
    "greater": "lgt",
    "lower": "llt",
    "greater_or_equal": "lge",
    "lower_or_equal": "lle"
}
DUR_FUNCTIONS = {
    "equal": "eq",
    "different": "ne",
    "greater": "gt",
    "lower": "lt",
    "greater_or_equal": "ge",
    "lower_or_equal": "le"
}

TAG_FUNCTIONS = {
    "equal": "equal",
    "greater": "greater",
    "lower": "lower"
}
LOC_FUNCTIONS = {
    "starting_at": "rangefrom",
    "ending_at": "rangeto"
}

# The filter of sppas for each property, and its function for each comparison.
FUNCTIONS = {
    "text": ("tag", {"exact": "exact", "contains": "contains", "starts_with": "startswith",
                     "ends_with": "endswith", "regexp": "regexp"}),
    "integer": ("tag", TAG_FUNCTIONS),
    "float": ("tag", TAG_FUNCTIONS),
    "boolean": ("tag", {"is": "bool"}),
    "loc_float": ("loc", LOC_FUNCTIONS),
    "loc_integer": ("loc", LOC_FUNCTIONS),
    "duration": ("dur", DUR_FUNCTIONS),
    "nb_labels": ("nlab", NLAB_FUNCTIONS)
}

# What follows the name of a relation, for each compared length.
LENGTH_SUFFIXES = {
    "any": "",
    "shorter": "_lower",
    "equal": "_equal",
    "longer": "_greater"
}

# What sppas names the minimum overlap of each relation which has one.
OVERLAP_OPTIONS = {
    "overlaps": "overlap_min",
    "overlappedby": "overlapped_min"
}

# ---------------------------------------------------------------------------


class swappFilterTier:
    """Filter tiers, one at a time, with the filters which were set.

    It is the only class of this service which knows the filters of sppas.
    What is set is read once: it does not depend on the setting any more.

    """

    def __init__(self, setting: swappFilterSetting):
        """Create the filter of sppas from what is set.

        :param setting: (swappFilterSetting) What was accepted
        :raises: sppasTypeError: The given setting is not a swappFilterSetting

        """
        if isinstance(setting, swappFilterSetting) is False:
            raise sppasTypeError(setting, "swappFilterSetting")

        self.__tiername = setting.tiername
        self.__with_other = setting.system == SYSTEM_RELATION
        if self.__with_other is True:
            _relations = [swappFilterTier.__relation_of(relation) for relation in setting.get_relations()]
            self.__filter = RelationFilterTier((_relations, list()), setting.annot_format, setting.fit)
        else:
            _criteria = [swappFilterTier.criterion_of(criterion) for criterion in setting.get_criteria()]
            self.__filter = SingleFilterTier(_criteria, setting.annot_format, setting.match_all)

    # -----------------------------------------------------------------------

    @staticmethod
    def criterion_of(criterion: swappFilterCriterion) -> tuple:
        """Return a criterion as sppas expects it.

        :param criterion: (swappFilterCriterion) A criterion which was accepted
        :return: (tuple) The name of the filter, the name of its function, and the list of the values

        """
        _filter, _functions = FUNCTIONS[criterion.name]
        _function = _functions[criterion.comparison]
        if criterion.name == TEXT and criterion.comparison != REGEXP and criterion.case_sensitive is False:
            _function = "i" + _function
        if criterion.negated is True:
            _function = "not_" + _function

        return _filter, _function, list(criterion.values)

    # -----------------------------------------------------------------------

    def filter_tier(self, tier: sppasTier, other_tier: sppasTier | None = None) -> sppasTier:
        """Return a new tier with the annotations of the given one which are kept.

        :param tier: (sppasTier) The tier to filter
        :param other_tier: (sppasTier) The tier to compare with. Required by the time relations, ignored otherwise
        :raises: sppasTypeError: A given tier is not a sppasTier
        :return: (sppasTier) Empty if no annotation is kept

        """
        if isinstance(tier, sppasTier) is False:
            raise sppasTypeError(tier, "sppasTier")
        if self.__with_other is False:
            return self.__filter.filter_tier(tier, self.__tiername)

        if isinstance(other_tier, sppasTier) is False:
            raise sppasTypeError(other_tier, "sppasTier")
        return self.__filter.filter_tier(tier, other_tier, self.__tiername)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __relation_of(relation: swappFilterRelation) -> tuple:
        """Return a time relation as sppas expects it: function, options."""
        _options = dict()
        _defined = relation.get_options()
        if MAX_DELAY in _defined:
            _options["max_delay"] = float(relation.max_delay)
        if OVERLAP_MIN in _defined:
            _options[OVERLAP_OPTIONS[relation.name]] = float(relation.overlap_min)
            _options["percent"] = relation.percent

        return relation.name + LENGTH_SUFFIXES[relation.length], _options
