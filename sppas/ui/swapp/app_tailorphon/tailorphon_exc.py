"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_exc.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The exceptions of Tailorphon, which name why an action is refused.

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

# ---------------------------------------------------------------------------


class swappRefusal(Exception):
    """The reason why something the user asked for was not done.

    It is the base class of the exceptions of Tailorphon. It has no message: it has the
    name of the reason, and the values which are concerned, like a token or the name of a
    file. The message is written by swappMessageView, in the language of the user.

    An empty reason means that there is nothing to say to the user: the request can't
    come from the page.

    :example:
    >>> refusal = swappRefusedAction("known_token", "petit")
    >>> refusal.get_reason()
    "known_token"
    >>> refusal.get_values()
    ("petit",)

    """

    def __init__(self, reason: str, *values):
        """Create the exception.

        :param reason: (str) The name of the reason, empty when there is nothing to say to the user
        :param values: (tuple) What the reason bears on: a token, the name of a file, ...
        :raises: sppasTypeError: The name of the reason is not a string

        """
        if isinstance(reason, str) is False:
            raise sppasTypeError(reason, "str")

        super(swappRefusal, self).__init__(reason)

        self.__reason = reason
        self.__values = values

    # -----------------------------------------------------------------------

    def __str__(self) -> str:
        """Return the reason and its values, as the log has them (str)."""
        _written = self.__reason
        for _value in self.__values:
            _written += " " + str(_value)

        return _written

    # -----------------------------------------------------------------------

    def get_reason(self) -> str:
        """Return the name of the reason, empty when there is nothing to say to the user (str)."""
        return self.__reason

    # -----------------------------------------------------------------------

    def get_values(self) -> tuple:
        """Return what the reason bears on (tuple)."""
        return self.__values

# ---------------------------------------------------------------------------


class swappRefusedAction(swappRefusal, ValueError):
    """What the user gave can't be accepted, or the action is not possible.

    For example, a token is already in the dictionary, or its pronunciation is empty.
    Nothing was changed.

    """

# ---------------------------------------------------------------------------


class swappUnknownToken(swappRefusedAction):
    """The token the user gave is not in the dictionary."""

    def __init__(self, token: str):
        """Create the exception.

        :param token: (str) The token

        """
        super(swappUnknownToken, self).__init__("unknown_token", token)

# ---------------------------------------------------------------------------


class swappRefusedFile(swappRefusal, OSError):
    """A file can't be written.

    It is an OSError too: what expects the errors of the files also catches it.

    """

# ---------------------------------------------------------------------------


class swappExistingFile(swappRefusedFile, FileExistsError):
    """The file the user gave already exists, and it must not be replaced."""

    def __init__(self, name: str):
        """Create the exception.

        :param name: (str) Name of the file, without its path

        """
        super(swappExistingFile, self).__init__("file_exists", name)

# ---------------------------------------------------------------------------


class swappTooLargeFile(swappRefusedFile):
    """The file is larger than the server accepts. It only happens online."""

    def __init__(self):
        """Create the exception."""
        super(swappTooLargeFile, self).__init__("too_large_file")
