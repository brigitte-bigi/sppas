"""
:filename: sppas.ui.swapp.app_tailorphon.model.tailorphon_filters.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The filters of the pronunciations of the Tailorphon application.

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

from sppas.src.analysis import sppasDictPronStats
from sppas.src.filters import sppasBaseFilters
from sppas.src.filters import sppasBaseValueSet
from sppas.src.filters import sppasStringComparator
from sppas.src.resources import sppasDictPron

from ..types.tailorphon_columns import swappColumns
from ..types.tailorphon_criteria import swappCriteria
from ..types.tailorphon_criterion import swappCriterion

from .tailorphon_comparator import swappSyllablesComparator

# ---------------------------------------------------------------------------


class swappPronunciationFilters(sppasBaseFilters):
    """The filter system of the pronunciations of a dictionary.

    :example:
    >>> criteria = swappCriteria(swappCriteria.ALL)
    >>> criteria.append(swappCriterion("pronunciation", "startswith", "p"))
    >>> criteria.append(swappCriterion("pronunciation", "contains", "@", negated=True))
    >>> swappPronunciationFilters(dictionary).match(criteria)
    [("petit", "p-t-i")]

    """

    def __init__(self, dictionary: sppasDictPron, syllables: dict = dict()):
        """Create the filters of a dictionary.

        :param dictionary: (sppasDictPron) The dictionary whose pronunciations are filtered
        :param syllables: (dict) The list of the syllables of each token and pronunciation (tuple), when a criterion
            bears on them

        """
        super(swappPronunciationFilters, self).__init__(dictionary)
        self.__syllables = syllables

    # -----------------------------------------------------------------------

    def match(self, criteria: swappCriteria) -> list:
        """Return the pronunciations which meet the criteria.

        :param criteria: (swappCriteria) The criteria
        :raises: sppasKeyError: One of them can't be compared
        :raises: sppasValueError: A regular expression is not valid, or the logic is unknown
        :raises: KeyError: A pronunciation has no syllables, and a criterion bears on them
        :return: (list of tuple) A token and one of its pronunciations each

        """
        criteria.test()
        _selected = [self.__select(_criterion) for _criterion in criteria]
        _matching = _selected.pop(0)
        for _set in _selected:
            if criteria.get_logic_bool() == swappCriteria.ALL:
                _matching = _matching & _set
            else:
                _matching = _matching | _set

        return list(_matching)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __select(self, criterion: swappCriterion) -> sppasBaseValueSet:
        """Return the pronunciations which meet a criterion.

        :param criterion: (swappCriterion) The criterion
        :raises: KeyError: A pronunciation has no syllables, and the criterion bears on them
        :return: (sppasBaseValueSet) A token and one of its pronunciations each

        """
        _comparator = sppasStringComparator()
        if criterion.get_column() == swappColumns.SYLLABLES:
            _comparator = swappSyllablesComparator()
        _logic_bool = sppasBaseFilters.fix_logic_bool(**criterion.get_arguments())
        _functions = sppasBaseFilters.fix_functions(_comparator, **criterion.get_arguments())

        _data = sppasBaseValueSet()
        for _token, _pronunciation in sppasDictPronStats(self._obj).get_tokens():
            _item = self.__get_item(criterion.get_column(), _token, _pronunciation)
            if _comparator.match(_item, _functions, _logic_bool) is True:
                _data.append((_token, _pronunciation), list())

        return _data

    # -----------------------------------------------------------------------

    def __get_item(self, column: str, token: str, pronunciation: str) -> str | list:
        """Return what a criterion compares.

        :param column: (str) What the criterion bears on
        :param token: (str) A token of the dictionary
        :param pronunciation: (str) One of its pronunciations
        :raises: KeyError: The pronunciation has no syllables, and the criterion bears on them
        :return: (str|list of str) The token, the pronunciation, or its syllables

        """
        if column == swappColumns.TOKEN:
            return token
        if column == swappColumns.SYLLABLES:
            return self.__syllables[(token, pronunciation)]

        return pronunciation
