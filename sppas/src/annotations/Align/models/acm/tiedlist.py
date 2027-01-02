# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.Align.models.acm.tiedlist.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Tiedlist of an acoustic model.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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

from sppas.core.config import sg

# ---------------------------------------------------------------------------


class sppasTiedList(object):
    """Tiedlist of an acoustic model.

    This class is used to manage the tiedlist of a triphone acoustic model,
    i.e:
        - the list of observed phones, biphones, triphones,
        - a list of biphones or triphones to tie.

    """

    def __init__(self) -> None:
        """Create a sppasTiedList instance."""
        self.observed = list()
        self.tied = dict()

    # -----------------------------------------------------------------------

    def read(self, filename: str) -> None:
        """Read a tiedlist from a file and set it.

        :param filename: (str) Name of the file of the tiedlist
        :raises: IOError: An entry of the file is unexpected

        """
        with open(filename, 'r', encoding=sg.__encoding__, newline="") as fd:
            for nbl, line in enumerate(fd, 1):
                line = line.strip()
                try:
                    tab = line.split(' ')
                    if len(tab) == 1:
                        self.add_observed(line)
                    elif len(tab) == 2:
                        self.add_tied(tab[0].strip(), tab[1].strip())
                    else:
                        raise ValueError('Unexpected entry at line %d: %r'
                                         '' % (nbl, tab))
                except Exception as e:
                    raise IOError("Read file failed due to the following "
                                  "error at line %d: %s" % (nbl, str(e)))

    # -----------------------------------------------------------------------

    def save(self, filename: str) -> None:
        """Save the tiedlist into a file.

        :param filename: (str) Name of the file of the tiedlist

        """
        with open(filename, 'w', encoding=sg.__encoding__, newline="") as fp:

            for triphone in self.observed:
                fp.write(triphone + "\n")

            for k, v in sorted(self.tied.items()):
                fp.write(k + " " + v + "\n")

    # -----------------------------------------------------------------------

    def is_empty(self) -> bool:
        """Return True if the tiedlist is empty.

        :return: (bool)

        """
        return len(self.observed) == 0 and len(self.tied) == 0

    # -----------------------------------------------------------------------

    def is_observed(self, entry: str) -> bool:
        """Return True if entry is really observed (not tied!).

        :param entry: (str) a triphone/biphone/monophone
        :return: (bool)

        """
        return entry in self.observed

    # -----------------------------------------------------------------------

    def is_tied(self, entry: str) -> bool:
        """Return True if entry is tied.

        :param entry: (str) a triphone/biphone/monophone
        :return: (bool)

        """
        return entry in self.tied

    # -----------------------------------------------------------------------

    def add_tied(self, tied: str, observed: str | None = None) -> bool:
        """Add an entry into the tiedlist.

        If observed is None, an heuristic will assign one.

        :param tied: (str) the biphone/triphone to add,
        :param observed: (str|None) the biphone/triphone to tie with.
        :return: (bool) False if the entry is already in the list, or not tied

        """
        if tied in self.tied or tied in self.observed:
            return False

        if observed is None:
            # Which type of entry?
            if tied.find("+") == -1:
                # NOT either a biphone or triphone
                return False
            if tied.find("-") == -1:
                return self.__add_biphone(tied)
            return self.__add_triphone(tied)

        self.tied[tied] = observed
        return True

    # -----------------------------------------------------------------------

    def add_to_tie(self, entries: list) -> list:
        """Add several un-observed entries in the tiedlist.

        :param entries: (list of str) the triphones/biphones to add
        :return: (list) Entries really added into the tiedlist

        """
        add_entries = list()
        for entry in entries:
            if self.is_observed(entry) is False and \
                    self.is_tied(entry) is False:
                ret = self.add_tied(entry)
                if ret is True:
                    add_entries.append(entry)
        return add_entries

    # -----------------------------------------------------------------------

    def add_observed(self, entry: str) -> bool:
        """Add an observed entry.

        :param entry: (str) a triphone/biphone/monophone
        :return: (bool) False if the entry is already in the list

        """
        if entry not in self.observed:
            self.observed.append(entry)
            return True
        return False

    # -----------------------------------------------------------------------

    def merge(self, other: sppasTiedList) -> None:
        """Merge self with another tiedlist.

        :param other: (sppasTiedList) The list with the entries to add
        :raises: TypeError: The other object is not a sppasTiedList

        """
        if isinstance(other, sppasTiedList) is False:
            raise TypeError('A sppasTiedList can only be merged with '
                            'another sppasTiedList. '
                            'Got {:s}.'.format(type(other)))

        for obs in other.observed:
            self.add_observed(obs)

        for tie, obs in other.tied.items():
            self.add_tied(tie, obs)

    # -----------------------------------------------------------------------

    def remove(self, entry: str, propagate: bool = False) -> None:
        """Remove an entry of the list of observed or tied entries.

        :param entry: (str) the entry to be removed
        :param propagate: (bool) if entry is an observed item, remove all tied
        that are using this observed item.

        """
        if entry in self.observed:
            self.observed.remove(entry)
            if propagate is True:
                for k in list(self.tied.keys()):
                    if self.tied[k] == entry:
                        self.tied.pop(k)

        if entry in self.tied.keys():
            self.tied.pop(entry)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __find(self, tied: str) -> str:
        """Find which observed model will match to tie the given entry.

        :param tied: (str) the model to be tied
        :return: (str) the observed model to tie with, or an empty string

        """
        observed = ""
        frqtied = {}
        for v in self.tied.values():
            if v.find(tied) > -1:
                # Caution: a biphone can only be tied with a biphone
                if tied.find("-") == -1 and v.find("-") > -1:
                    pass
                else:
                    if v in frqtied:
                        frqtied[v] = frqtied[v] + 1
                    else:
                        frqtied[v] = 1
        frqmax = 0
        for p, f in frqtied.items():
            if f > frqmax:
                frqmax = f
                observed = p

        return observed

    # -----------------------------------------------------------------------

    def __add_triphone(self, entry: str) -> bool:
        """Add an observed model to tie with the given entry.

        :param entry: (str) the model to be tied
        :return: (bool) False if there is no model to tie with

        """
        # Get the biphone to tie
        biphone = entry[entry.find('-')+1:]
        observed = self.__find(biphone)

        if len(observed) == 0:
            # Get the monophone to tie
            monophone = entry[entry.find('-'):entry.find('+')+1]
            observed = self.__find(monophone)
            if len(observed) == 0:
                return False

        self.tied[entry] = observed

        return True

    # -----------------------------------------------------------------------

    def __add_biphone(self, entry: str) -> bool:
        """Add an observed model to tie with the given entry.

        :param entry: (str) the model to be tied
        :return: (bool) False if there is no model to tie with

        """
        # Get the monophone to tie
        monophone = entry[:entry.find('+')+1]
        observed = self.__find(monophone)
        if len(observed) == 0:
            return False

        self.tied[entry] = observed

        return True
