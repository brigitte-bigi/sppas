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

from sppas.core.coreutils import sppasKeyError
from sppas.core.coreutils import sppasTypeError
from sppas.src.analysis import sppasDictPronStats
from sppas.src.filters import sppasBaseComparator
from sppas.src.filters import sppasBaseFilters
from sppas.src.filters import sppasBaseValueSet
from sppas.src.filters import sppasStringComparator
from sppas.src.resources import sppasDictPron

from .columns import tailorphon_columns
from .criteria import swappCriteria
from .syllables_comparator import swappSyllablesComparator

# ---------------------------------------------------------------------------


class swappPronunciationFilters(sppasBaseFilters):
    """The filter system of the pronunciations of a dictionary.

    The result is a pronunciation dictionary too, with only the pronunciations
    which meet the criteria, or with all the pronunciations of the tokens which
    have at least one of them. The filtered dictionary does not change.

    In the following example, "petit", "plume" and "tape" have two pronunciations
    each. The first search selects the pronunciations which start with "p" and do
    not contain "@": one of "petit" and one of "plume". The second one selects the
    pronunciations which contain "p-@": one of "petit" and one of "tape". The third
    one selects the pronunciations which start with "p" and contain "@", but not
    just after this "p": one of "plume".

    :example:
    >>> dictionary = sppasDictPron()
    >>> dictionary.add_pron("petit", "p-@-t-i")
    >>> dictionary.add_pron("petit", "p-t-i")
    >>> dictionary.add_pron("plume", "p-l-y-m-@")
    >>> dictionary.add_pron("plume", "p-l-y-m")
    >>> dictionary.add_pron("tape", "t-a-p-@")
    >>> dictionary.add_pron("tape", "t-a-p")
    >>> dictionary.add_pron("tapis", "t-a-p-i")
    >>> criteria = swappCriteria("and")
    >>> criteria.append("pronunciation", "startswith", "p")
    >>> criteria.append("pronunciation", "contains", "@", negated=True)
    >>> selected = swappPronunciationFilters(dictionary).match(criteria)
    >>> list(selected)
    ["petit", "plume"]
    >>> selected.get_pron("petit")
    "p-t-i"
    >>> selected.get_pron("plume")
    "p-l-y-m"
    >>> selected = swappPronunciationFilters(dictionary).match(criteria, all_pronunciations=True)
    >>> selected.get_pron("petit")
    "p-@-t-i|p-t-i"
    >>> selected.get_pron("plume")
    "p-l-y-m-@|p-l-y-m"

    >>> criteria = swappCriteria("and")
    >>> criteria.append("pronunciation", "contains", "p-@")
    >>> selected = swappPronunciationFilters(dictionary).match(criteria)
    >>> list(selected)
    ["petit", "tape"]
    >>> selected.get_pron("petit")
    "p-@-t-i"
    >>> selected.get_pron("tape")
    "t-a-p-@"
    >>> selected = swappPronunciationFilters(dictionary).match(criteria, all_pronunciations=True)
    >>> selected.get_pron("petit")
    "p-@-t-i|p-t-i"
    >>> selected.get_pron("tape")
    "t-a-p-@|t-a-p"

    >>> criteria = swappCriteria("and")
    >>> criteria.append("pronunciation", "startswith", "p")
    >>> criteria.append("pronunciation", "contains", "@")
    >>> criteria.append("pronunciation", "startswith", "p-@", negated=True)
    >>> selected = swappPronunciationFilters(dictionary).match(criteria)
    >>> list(selected)
    ["plume"]
    >>> selected.get_pron("plume")
    "p-l-y-m-@"
    >>> selected = swappPronunciationFilters(dictionary).match(criteria, all_pronunciations=True)
    >>> selected.get_pron("plume")
    "p-l-y-m-@|p-l-y-m"

    """

    def __init__(self, dictionary: sppasDictPron, syllables: dict = dict()):
        """Create the filters of a dictionary.

        :param dictionary: (sppasDictPron) The dictionary whose pronunciations are filtered
        :param syllables: (dict) The list of the syllables of each token and pronunciation (tuple), when a criterion
            bears on them
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(dictionary, sppasDictPron) is False:
            raise sppasTypeError(dictionary, "sppasDictPron")

        if isinstance(syllables, dict) is False:
            raise sppasTypeError(syllables, "dict")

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
        :raises: sppasKeyError: A pronunciation has no syllables, and a criterion bears on them
        :return: (sppasDictPron) The tokens, with the pronunciations which are kept

        """
        # The criteria are verified first: none of them is compared if one of them can't be.
        criteria.test()

        # Each criterion is applied to the whole dictionary, independently of the other ones.
        _rows = sppasDictPronStats(self._obj).get_tokens()
        _selected = list()
        for _column, _function, _value in criteria.get_all():
            _items = self.__get_items(_rows, _column)

            # The syllables of a pronunciation are a list of strings, which requires its own comparator.
            _comparator = sppasStringComparator()
            if _column == tailorphon_columns.syllables:
                _comparator = swappSyllablesComparator()

            _set = self.__compare(_comparator, _rows, _items, _function, _value)
            _selected.append(_set)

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

        # The rows are read in their order: the pronunciations of a token stay in the same one.
        _dictionary = sppasDictPron()
        for _token, _pronunciation in _rows:
            if _token in _tokens or (_token, _pronunciation) in _pronunciations:
                _dictionary.add_pron(_token, _pronunciation)

        return _dictionary

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __get_items(self, rows: list, column: str) -> list:
        """Return what a criterion is compared with, one item for each row.

        :param rows: (list of tuple) The tokens and their pronunciations
        :param column: (str) What the criterion bears on
        :raises: sppasKeyError: A pronunciation has no syllables
        :return: (list) The tokens, the pronunciations, or the list of the syllables of each pronunciation

        """
        if column == tailorphon_columns.token:
            return [_token for _token, _pronunciation in rows]

        if column == tailorphon_columns.pronunciation:
            return [_pronunciation for _token, _pronunciation in rows]

        _items = list()
        for _row in rows:
            if _row not in self.__syllables:
                raise sppasKeyError("syllables", _row[0])

            _items.append(self.__syllables[_row])

        return _items

    # -----------------------------------------------------------------------

    @staticmethod
    def __compare(comparator: sppasBaseComparator, rows: list, items: list, function: str,
                  value: str) -> sppasBaseValueSet:
        """Return the rows whose item meets a criterion.

        :param comparator: (sppasBaseComparator) The functions which compare such items
        :param rows: (list of tuple) The tokens and their pronunciations
        :param items: (list) What is compared, one item for each row
        :param function: (str) The name of the function, with the prefix of the filters of sppas if it is negated
        :param value: (str) The value to compare with
        :return: (sppasBaseValueSet) A token and one of its pronunciations each

        """
        _functions = sppasBaseFilters.fix_functions(comparator, **{function: value})
        _data = sppasBaseValueSet()
        for _row, _item in zip(rows, items):
            if comparator.match(_item, _functions) is True:
                _data.append(_row, list())

        return _data
