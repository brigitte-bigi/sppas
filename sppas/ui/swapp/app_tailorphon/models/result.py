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
from sppas.core.coreutils import sppasValueError

# ---------------------------------------------------------------------------


class swappResult:
    """What the last search found.

    It has the task of the search and what this one was given, in addition to the
    rows it found: it allows to verify that a result is the one of the search the
    page shows, before it is displayed or saved.

    There are two kinds of results. Most of them have their rows. But there can be
    too many minimal pairs to be displayed: they are only counted, and the result
    has their number and the size of the file they would be saved in, instead of
    the rows. If the user saves them, the name of this file is added.

    The export of the dictionary finds nothing: its result only has the name of the
    file it wrote.

    :example:
    >>> result = swappResult("look_up", {"token": "petit"}, [("petit", "p-t-i")])
    >>> result.get_nb_rows()
    1
    >>> result = swappResult("minimal_pairs")
    >>> result.set_counted(25000, size=750000)
    >>> result.get_nb_rows()
    25000
    >>> result.get_rows()
    []

    """

    def __init__(self, task: str = "", given: dict = dict(), rows: list = list()):
        """Create the result of a search.

        :param task: (str) The task of the search, empty when there is no result
        :param given: (dict) What the search was given
        :param rows: (list of tuple) What was found, as strings
        :raises: sppasTypeError: One of them is of a wrong type

        """
        if isinstance(task, str) is False:
            raise sppasTypeError(task, "str")

        if isinstance(given, dict) is False:
            raise sppasTypeError(given, "dict")

        if isinstance(rows, list) is False:
            raise sppasTypeError(rows, "list")

        self.__task = task
        self.__given = dict(given)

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

    def get_task(self) -> str:
        """Return the task of the search, empty when there is no result (str)."""
        return self.__task

    # -----------------------------------------------------------------------

    def get_given(self) -> dict:
        """Return what the search was given (dict)."""
        return dict(self.__given)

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
        return {"task": self.__task, "given": self.__given, "rows": self.__rows, "counted": self.__counted,
                "size": self.__size, "filename": self.__filename}

    # -----------------------------------------------------------------------

    @staticmethod
    def parse(data: dict) -> swappResult:
        """Return the result a file holds.

        :param data: (dict) As serialize() returns it
        :raises: KeyError: An entry is missing
        :return: (swappResult)

        """
        _result = swappResult(data["task"], data["given"], data["rows"])

        if data["counted"] > 0:
            _result.set_counted(data["counted"], data["size"])

        _result.filename = data["filename"]

        return _result

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    filename = property(get_filename, set_filename)
