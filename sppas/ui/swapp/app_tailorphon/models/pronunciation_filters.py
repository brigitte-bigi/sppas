"""
:filename: sppas.ui.swapp.app_tailorphon.models.pronunciation_filters.py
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

from .criteria import swappCriteria
from .syllables_comparator import swappSyllablesComparator

# ---------------------------------------------------------------------------


class swappPronunciationFilters(sppasBaseFilters):
    """The filter system of the pronunciations of a dictionary.

    The result is a pronunciation dictionary too, with only the pronunciations
    which meet the criteria, or with all the pronunciations of the tokens which
    have at least one of them. The filtered dictionary does not change.

    In the following example, "petit" has two pronunciations, and only one of
    them is selected.

    :example:
    >>> dictionary = sppasDictPron()
    >>> dictionary.add_pron("petit", "p-@-t-i")
    >>> dictionary.add_pron("petit", "p-t-i")
    >>> dictionary.add_pron("tapis", "t-a-p-i")
    >>> criteria = swappCriteria("and")
    >>> criteria.append("pronunciation", "startswith", "p")
    >>> criteria.append("pronunciation", "contains", "@", negated=True)
    >>> selected = swappPronunciationFilters(dictionary).match(criteria)
    >>> list(selected)
    ["petit"]
    >>> selected.get_pron("petit")
    "p-t-i"
    >>> selected = swappPronunciationFilters(dictionary).match(criteria, all_pronunciations=True)
    >>> selected.get_pron("petit")
    "p-@-t-i|p-t-i"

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

    def match(self, criteria: swappCriteria, all_pronunciations: bool = False) -> sppasDictPron:
        """Return the tokens which have at least one pronunciation meeting the criteria.

        :param criteria: (swappCriteria) The criteria
        :param all_pronunciations: (bool) Keep all the pronunciations of these tokens, and not only the ones which
            meet the criteria
        :raises: sppasKeyError: One of them can't be compared
        :raises: sppasValueError: A regular expression is not valid, or the logic is unknown
        :raises: KeyError: A pronunciation has no syllables, and a criterion bears on them
        :return: (sppasDictPron) The tokens, with the pronunciations which are kept

        """
        # The criteria are verified first: none of them is compared if one of them can't be.
        criteria.test()
        # Each criterion is applied to the whole dictionary, independently of the other ones.
        _selected = [self.__select(_column, _function, _value) for _column, _function, _value in criteria.get_all()]
        _matching = _selected.pop(0)
        for _set in _selected:
            if criteria.get_logic_bool() == "and":
                _matching = _matching & _set
            else:
                _matching = _matching | _set

        _pronunciations = set(_matching)
        _tokens = set()
        if all_pronunciations is True:
            _tokens = set(_token for _token, _pronunciation in _pronunciations)

        # The filtered dictionary is read again: the pronunciations of a token stay in the same order.
        _dictionary = sppasDictPron()
        for _token, _pronunciation in sppasDictPronStats(self._obj).get_tokens():
            if _token in _tokens or (_token, _pronunciation) in _pronunciations:
                _dictionary.add_pron(_token, _pronunciation)

        return _dictionary

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __select(self, column: str, function: str, value: str) -> sppasBaseValueSet:
        """Return the pronunciations which meet a criterion.

        :param column: (str) What the criterion bears on
        :param function: (str) The name of the function, with the prefix of the filters of sppas if it is negated
        :param value: (str) The value to compare with
        :raises: KeyError: A pronunciation has no syllables, and the criterion bears on them
        :return: (sppasBaseValueSet) A token and one of its pronunciations each

        """
        # The token and the pronunciation are strings. The syllables are a list of strings, which requires
        # its own comparator.
        _comparator = sppasStringComparator()
        if column == "syllables":
            _comparator = swappSyllablesComparator()
        _logic_bool = sppasBaseFilters.fix_logic_bool(**{function: value})
        _functions = sppasBaseFilters.fix_functions(_comparator, **{function: value})

        _data = sppasBaseValueSet()
        for _token, _pronunciation in sppasDictPronStats(self._obj).get_tokens():
            _item = self.__get_item(column, _token, _pronunciation)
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
        if column == "token":
            return token
        if column == "syllables":
            return self.__syllables[(token, pronunciation)]

        return pronunciation
