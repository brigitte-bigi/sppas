"""
:filename: sppas.ui.swapp.app_tailorphon.models.result.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What a search of the Tailorphon application found.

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

from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError

from .search import swappSearch

# ---------------------------------------------------------------------------


class swappResult:
    """What the last search found.

    It has the search, which has its task and what it was given, in addition to the
    rows it found: it allows to verify that a result is the one of the search the
    page shows, before it is displayed or saved.

    There are two kinds of results. Most of them have their rows. But there can be
    too many minimal pairs to be displayed: they are only counted, and the result
    has their number and the size of the file they would be saved in, instead of
    the rows. If the user saves them, the name of this file is added.

    The export of the dictionary finds nothing: its result only has the name of the
    file it wrote.

    :example:
    >>> result = swappResult(swappSearch("look_up"), [("petit", "p-t-i")])
    >>> result.get_nb_rows()
    1
    >>> result = swappResult(swappSearch("minimal_pairs"))
    >>> result.set_counted(25000, size=750000)
    >>> result.get_nb_rows()
    25000
    >>> result.get_rows()
    []

    """

    def __init__(self, search: swappSearch | None = None, rows: list = list()):
        """Create the result of a search.

        :param search: (swappSearch|None) The search, None when nothing was searched
        :param rows: (list of tuple) What was found, as strings
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if search is not None and isinstance(search, swappSearch) is False:
            raise sppasTypeError(search, "swappSearch")

        if isinstance(rows, list) is False:
            raise sppasTypeError(rows, "list")

        self.__search = search

        # The rows are read from a JSON file as lists: they are tuples in both cases.
        self.__rows = [tuple(_row) for _row in rows]
        self.__counted = 0
        self.__size = 0
        self.__filename = ""

    # -----------------------------------------------------------------------

    def set_counted(self, counted: int, size: int = 0) -> None:
        """Set how many rows there are, when none is held.

        :param counted: (int) The number of rows
        :param size: (int) The size of the file which would have them all, in bytes, 0 when it is not known yet
        :raises: sppasTypeError: One of them is not an integer
        :raises: sppasValueError: There is no row, or the size is negative

        """
        for _value in (counted, size):
            # A boolean is an integer for Python.
            if isinstance(_value, int) is False or isinstance(_value, bool) is True:
                raise sppasTypeError(_value, "int")

        if counted < 1:
            raise sppasValueError("counted", counted)

        if size < 0:
            raise sppasValueError("size", size)

        self.__rows = list()
        self.__counted = counted
        self.__size = size

    # -----------------------------------------------------------------------

    def is_counted(self) -> bool:
        """Return True if the rows were only counted (bool)."""
        return self.__counted > 0

    # -----------------------------------------------------------------------

    def get_nb_rows(self) -> int:
        """Return how many rows were found (int)."""
        if self.is_counted() is True:
            return self.__counted

        return len(self.__rows)

    # -----------------------------------------------------------------------

    def get_size(self) -> int:
        """Return the size of the file of the rows which were counted, in bytes (int)."""
        return self.__size

    # -----------------------------------------------------------------------

    def get_search(self) -> swappSearch | None:
        """Return the search, None when nothing was searched (swappSearch|None)."""
        return self.__search

    # -----------------------------------------------------------------------

    def get_rows(self) -> list:
        """Return the rows, which are made of strings (list of tuple)."""
        return list(self.__rows)

    # -----------------------------------------------------------------------

    def get_filename(self) -> str:
        """Return the file which was written for the user, with its path, empty if none (str)."""
        return self.__filename

    # -----------------------------------------------------------------------

    def set_filename(self, filename: str) -> None:
        """Set the file which was written for the user: the counted rows, or the dictionary.

        :param filename: (str) Name of the file, with its path
        :raises: sppasTypeError: The given name is not a string

        """
        if isinstance(filename, str) is False:
            raise sppasTypeError(filename, "str")

        self.__filename = filename

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return the result, as a file holds it (dict)."""
        _task = ""
        _given = dict()

        if self.__search is not None:
            _task = self.__search.task
            _given = self.__search.params.serialize()

        return {"task": _task, "given": _given, "rows": self.__rows, "counted": self.__counted,
                "size": self.__size, "filename": self.__filename}

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(data: dict) -> swappResult:
        """Return the result a file holds.

        :param data: (dict) As serialize() returns it
        :raises: KeyError: An entry is missing
        :raises: sppasKeyError: The task is not the one of a search
        :return: (swappResult)

        """
        _search = None

        if len(data["task"]) > 0:
            _search = swappSearch(data["task"])
            _search.params.parse(data["given"])

        _result = swappResult(_search, data["rows"])

        if data["counted"] > 0:
            _result.set_counted(data["counted"], data["size"])

        _result.filename = data["filename"]

        return _result

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    filename = property(get_filename, set_filename)
