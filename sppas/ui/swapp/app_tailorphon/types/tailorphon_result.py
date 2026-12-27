"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_result.py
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

# ---------------------------------------------------------------------------


class swappResult:
    """What a search found: its rows, or only how many there are.

    The minimal pairs which are too many are counted, and not held: the
    result has the size of the file which would have them all, and the name of
    this file once it is written.

    """

    def __init__(self, name: str = "", given: dict = dict(), rows: list = list()):
        """Create the result of a search.

        :param name: (str) The task of the search, empty when there is no result
        :param given: (dict) What the search was given
        :param rows: (list of tuple) What was found, one string per column each

        """
        self.__name = name
        self.__given = dict(given)
        self.__rows = [tuple(_row) for _row in rows]
        self.__counted = 0
        self.__size = 0
        self.__filename = ""

    # -----------------------------------------------------------------------

    def set_counted(self, counted: int, size: int) -> None:
        """Set how many rows there are, when none is held.

        :param counted: (int) The number of rows
        :param size: (int) The size of the file which would have them all, in bytes

        """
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

    def get_name(self) -> str:
        """Return the task of the search, empty when there is no result (str)."""
        return self.__name

    # -----------------------------------------------------------------------

    def get_given(self) -> dict:
        """Return what the search was given (dict)."""
        return dict(self.__given)

    # -----------------------------------------------------------------------

    def get_rows(self) -> list:
        """Return the rows, one string per column each (list of tuple)."""
        return list(self.__rows)

    # -----------------------------------------------------------------------

    def get_filename(self) -> str:
        """Return the file the counted rows were written in, with its path, empty if none (str)."""
        return self.__filename

    # -----------------------------------------------------------------------

    def set_filename(self, filename: str) -> None:
        """Set the file the counted rows were written in.

        :param filename: (str) Name of the file, with its path

        """
        self.__filename = filename

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return the result, as a file holds it (dict)."""
        return {"task": self.__name, "given": self.__given, "rows": self.__rows, "counted": self.__counted,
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
            _result.set_filename(data["filename"])

        return _result
