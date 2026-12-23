# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.structs.metainfo.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Manage meta information: some keys, each one with a value and a state.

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
import collections

from sppas.core.coreutils import u

from .structsexc import MetaKeyError

# ---------------------------------------------------------------------------


class sppasMetaInfo(object):
    """Meta information manager.

    Meta-information is a collection of pairs (key, value), in the order they
    were added. A boolean indicates the state of each key: enabled/disabled.

    Manage meta information of type (key,value). Allows to enable/disable
    each one. Keys are unicode strings, and values can be of any type.

    >>> m = sppasMetaInfo()
    >>> m.add_metainfo('author', 'Brigitte Bigi')
    >>> m.add_metainfo('version', (1,8,2))

    """

    def __init__(self):
        """Create a new sppasMetaInfo instance."""
        super(sppasMetaInfo, self).__init__()
        self._metainfo = collections.OrderedDict()

    # -----------------------------------------------------------------------

    def is_enable_metainfo(self, key: str) -> bool:
        """Return the status of a given key.

        :param key: (str) The key of the meta-information
        :raises: MetaKeyError: Not a known key
        :return: (bool) True if the key is enabled

        """
        if u(key) not in self._metainfo:
            raise MetaKeyError(key)

        return self._metainfo[u(key)][0]

    # -----------------------------------------------------------------------

    def get_metainfo(self, key: str):
        """Return the value of a given key.

        :param key: (str) The key of the meta-information
        :raises: MetaKeyError: Not a known key
        :return: (any) The value of the meta-information

        """
        if u(key) not in self._metainfo:
            raise MetaKeyError(key)

        return self._metainfo[u(key)][1]

    # -----------------------------------------------------------------------

    def enable_metainfo(self, key: str, value: bool = True) -> None:
        """Enable/Disable a meta information.

        :param key: (str) The key of the meta-information
        :param value: (bool) Status of the meta-information
        :raises: MetaKeyError: Not a known key

        """
        if u(key) not in self._metainfo.keys():
            raise MetaKeyError(key)

        self._metainfo[u(key)][0] = bool(value)

    # -----------------------------------------------------------------------

    def add_metainfo(self, key: str, strv) -> None:
        """Fix a meta information or update it, and enable it.

        :param key: (str) The key of the meta-information
        :param strv: (any) The value of the meta-information

        """
        self._metainfo[u(key)] = [True, strv]

    # -----------------------------------------------------------------------

    def pop_metainfo(self, key: str) -> None:
        """Remove a meta information.

        :param key: (str) The key of the meta-information
        :raises: MetaKeyError: Not a known key

        """
        if u(key) not in self._metainfo.keys():
            raise MetaKeyError(key)

        del self._metainfo[u(key)]

    # -----------------------------------------------------------------------

    def keys_enabled(self) -> list:
        """Return a list of the keys of enabled meta information.

        :return: (list of str) The keys, in the order they were added

        """
        return [key for key in self._metainfo.keys()
                if self._metainfo[key][0] is True]

    # -----------------------------------------------------------------------
    # Overloads
    # -----------------------------------------------------------------------

    def __len__(self) -> int:
        """Return the number of meta info (enabled+disabled)."""
        return len(self._metainfo)
