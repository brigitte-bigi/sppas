"""
:filename: sppas.ui.swapp.services.filters.filters_setting.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the user sets at one time, in one of the two filter systems.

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
import json

from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError

from .filters_acceptance import swappFilterAcceptance
from .filters_choices import START_RELATION
from .filters_choices import START_TIERNAME
from .filters_criterion import swappFilterCriterion
from .filters_relation import swappFilterRelation

# ---------------------------------------------------------------------------

# The two filter systems: the criteria, and the time relations.
SYSTEM_SINGLE = "single"
SYSTEM_RELATION = "relation"

SYSTEMS = (SYSTEM_SINGLE, SYSTEM_RELATION)

# ---------------------------------------------------------------------------


class swappFilterSetting:
    """What is set: the filters of one system, and how the tier is filtered.

    A setting has criteria or time relations, never both. A new one has no
    criterion, or the relation "equals".

    """

    def __init__(self, system: str):
        """Create a setting with its starting values.

        :param system: (str) One of the two filter systems
        :raises: sppasValueError: Unknown filter system

        """
        if system not in SYSTEMS:
            raise sppasValueError("filter system", system)

        self.__system = system
        self.__match_all = True
        self.__fit = False
        self.__tiername = START_TIERNAME
        self.__annot_format = False
        self.__criteria = list()
        self.__relations = list()
        if system == SYSTEM_RELATION:
            self.__relations.append(swappFilterRelation(START_RELATION))

    # -----------------------------------------------------------------------
    # The criteria
    # -----------------------------------------------------------------------

    def get_criteria(self) -> list:
        """Return the criteria, in the order they were added.

        :return: (list of swappFilterCriterion)

        """
        return list(self.__criteria)

    # -----------------------------------------------------------------------

    def add_criterion(self, criterion: swappFilterCriterion) -> None:
        """Add a criterion after the other ones.

        :param criterion: (swappFilterCriterion) A criterion which was accepted
        :raises: sppasTypeError: The given criterion is not a swappFilterCriterion
        :raises: sppasValueError: The setting is not the one of the criteria

        """
        if isinstance(criterion, swappFilterCriterion) is False:
            raise sppasTypeError(criterion, "swappFilterCriterion")
        if self.__system != SYSTEM_SINGLE:
            raise sppasValueError("filter system", self.__system)

        self.__criteria.append(criterion)

    # -----------------------------------------------------------------------

    def remove_criterion(self, rank: int) -> None:
        """Remove a criterion. Nothing is done if there is none at this rank.

        :param rank: (int) Rank of the criterion, from 0

        """
        if 0 <= rank < len(self.__criteria):
            self.__criteria.pop(rank)

    # -----------------------------------------------------------------------
    # The time relations
    # -----------------------------------------------------------------------

    def get_relations(self) -> list:
        """Return the chosen time relations.

        :return: (list of swappFilterRelation)

        """
        return list(self.__relations)

    # -----------------------------------------------------------------------

    def choose_relation(self, relation: swappFilterRelation) -> None:
        """Choose a time relation, instead of the one with the same name.

        :param relation: (swappFilterRelation) A relation which was accepted
        :raises: sppasTypeError: The given relation is not a swappFilterRelation
        :raises: sppasValueError: The setting is not the one of the time relations

        """
        if isinstance(relation, swappFilterRelation) is False:
            raise sppasTypeError(relation, "swappFilterRelation")
        if self.__system != SYSTEM_RELATION:
            raise sppasValueError("filter system", self.__system)

        self.remove_relation(relation.name)
        self.__relations.append(relation)

    # -----------------------------------------------------------------------

    def remove_relation(self, name: str) -> None:
        """Remove a time relation. Nothing is done if it is not chosen.

        :param name: (str) Name of the relation

        """
        self.__relations = [relation for relation in self.__relations if relation.name != name]

    # -----------------------------------------------------------------------
    # The transport
    # -----------------------------------------------------------------------

    def serialize(self) -> str:
        """Return what is set, as the page sends it back.

        :return: (str)

        """
        _criteria = list()
        for _criterion in self.__criteria:
            _criteria.append({"name": _criterion.name,
                              "comparison": _criterion.comparison,
                              "values": list(_criterion.values),
                              "negated": _criterion.negated,
                              "case_sensitive": _criterion.case_sensitive})
        _relations = list()
        for _relation in self.__relations:
            _relations.append({"name": _relation.name, "options": _relation.get_options()})

        return json.dumps({"system": self.__system,
                           "match_all": self.__match_all,
                           "fit": self.__fit,
                           "tiername": self.__tiername,
                           "annot_format": self.__annot_format,
                           "criteria": _criteria,
                           "relations": _relations})

    # -----------------------------------------------------------------------

    @staticmethod
    def rebuild(data: str, system: str) -> swappFilterSetting:
        """Return what is set, from what the page sent.

        What can't be read, or can't be used, is ignored: the page may send
        something else than what serialize() gave.

        :param data: (str) What serialize() gave
        :param system: (str) The filter system to set
        :raises: sppasValueError: Unknown filter system
        :return: (swappFilterSetting) With its starting values if nothing can be read

        """
        _setting = swappFilterSetting(system)
        try:
            _read = json.loads(data)
        except (ValueError, TypeError):
            return _setting
        if isinstance(_read, dict) is False or _read.get("system") != system:
            return _setting

        _setting.set_match_all(_read.get("match_all") is not False)
        _setting.set_fit(_read.get("fit") is True)
        _setting.set_annot_format(_read.get("annot_format") is True)
        if isinstance(_read.get("tiername"), str) is True:
            _setting.set_tiername(_read["tiername"])
        if system == SYSTEM_SINGLE:
            _setting.__read_criteria(_read.get("criteria"))
        else:
            _setting.__read_relations(_read.get("relations"))

        return _setting

    # -----------------------------------------------------------------------
    # Getters and setters
    # -----------------------------------------------------------------------

    def get_system(self) -> str:
        """Return the filter system (str)."""
        return self.__system

    def get_match_all(self) -> bool:
        """Return True if an annotation must meet all the criteria (bool)."""
        return self.__match_all

    def set_match_all(self, value: bool) -> None:
        """Set whether an annotation must meet all the criteria, or at least one.

        :param value: (bool) True for all of them

        """
        self.__match_all = bool(value)

    def get_fit(self) -> bool:
        """Return True if only the intersection with the other tier is kept (bool)."""
        return self.__fit

    def set_fit(self, value: bool) -> None:
        """Set whether only the intersection with the other tier is kept.

        :param value: (bool)

        """
        self.__fit = bool(value)

    def get_tiername(self) -> str:
        """Return the name of the filtered tier (str)."""
        return self.__tiername

    def set_tiername(self, name: str) -> None:
        """Set the name of the filtered tier.

        :param name: (str)

        """
        self.__tiername = str(name)

    def get_annot_format(self) -> bool:
        """Return True if the labels are replaced by the name of the filter (bool)."""
        return self.__annot_format

    def set_annot_format(self, value: bool) -> None:
        """Set whether the labels are replaced by the name of the filter.

        :param value: (bool)

        """
        self.__annot_format = bool(value)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __read_criteria(self, entries) -> None:
        """Add the criteria which can be read, and used."""
        if isinstance(entries, list) is False:
            return

        _acceptance = swappFilterAcceptance()
        for _entry in entries:
            if isinstance(_entry, dict) is False or isinstance(_entry.get("values"), list) is False:
                continue
            _criterion = swappFilterCriterion(_entry.get("name"), _entry.get("comparison"), _entry["values"],
                                              _entry.get("negated") is True,
                                              _entry.get("case_sensitive") is not False)
            if _acceptance.accepts(_criterion) is True:
                self.add_criterion(_criterion)

    # -----------------------------------------------------------------------

    def __read_relations(self, entries) -> None:
        """Choose the relations which can be read, and used, and only them."""
        if isinstance(entries, list) is False:
            return

        self.__relations.clear()
        _acceptance = swappFilterAcceptance()
        for _entry in entries:
            if isinstance(_entry, dict) is False or isinstance(_entry.get("options"), dict) is False:
                continue
            _relation = swappFilterRelation(_entry.get("name"), _entry["options"])
            if _acceptance.accepts(_relation) is True:
                self.choose_relation(_relation)

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    system = property(get_system, None)
    match_all = property(get_match_all, set_match_all)
    fit = property(get_fit, set_fit)
    tiername = property(get_tiername, set_tiername)
    annot_format = property(get_annot_format, set_annot_format)
