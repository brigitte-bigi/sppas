"""
:filename: sppas.ui.swapp.services.files.files_deposit.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The access to the deposit API: a deposit folder, and what is written in it.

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

from ..deposit.deposit_manager import swappDepositManager
from ..deposit.deposit_space import swappDepositSpace

# ---------------------------------------------------------------------------


class swappFilesDeposit:
    """Ask the deposit API for a deposit folder, and write the files in it.

    It is the only class of this service which calls that API, so it is the
    only one to be read again the day it changes. Nothing is decided here: a
    bound, a refusal and an hour are relayed as they were given.

    """

    def __init__(self, api: swappDepositSpace | None = None):
        """Create the access to the deposit API.

        :param api: (swappDepositSpace) The deposit API, None for a new one
        :raises: sppasTypeError: The given API is not a swappDepositSpace

        """
        if api is None:
            api = swappDepositSpace()
        if isinstance(api, swappDepositSpace) is False:
            raise sppasTypeError(api, "swappDepositSpace")

        self.__api = api
        self.__when = 0.

    # -----------------------------------------------------------------------

    def what_is_accepted(self) -> dict:
        """Return what the deposit API accepts.

        :return: (dict) The size of one file, the volume and the number of deposit folders;
            math.inf for what is not limited

        """
        _size, _volume, _deposits = self.__api.what_is_accepted()

        _accepted = dict()
        _accepted["size"] = _size
        _accepted["volume"] = _volume
        _accepted["deposits"] = _deposits

        return _accepted

    # -----------------------------------------------------------------------

    def ask_for_deposit_folder(self) -> str:
        """Return the deposit folder the deposit API gives.

        When it is refused, the hour at which there will be room is kept, to
        be said by when_there_will_be_room().

        :raises: OSError: The folder of the space cannot be made
        :return: (str) Empty when no deposit folder is given

        """
        _folder, self.__when = self.__api.ask_for_deposit_folder()

        return _folder

    # -----------------------------------------------------------------------

    def is_in_duration(self, folder: str) -> bool:
        """Return True if a deposit folder stands, and is not out of date.

        :param folder: (str) Deposit folder the deposit API gave
        :return: (bool) False when the deposit folder is not one, or is out of date

        """
        return self.__api.is_in_duration(folder)

    # -----------------------------------------------------------------------

    def time_left(self, folder: str) -> float:
        """Return how long a deposit folder has left, in seconds.

        :param folder: (str) Deposit folder the deposit API gave
        :return: (float) Zero when the deposit folder is not one, or is out of date

        """
        return self.__api.time_left(folder)

    # -----------------------------------------------------------------------

    def container(self, parent: str, folder: str):
        """Return what shows a person until when the files of a deposit folder stay.

        The deposit API builds it: it is given as it is.

        :param parent: (str) Identifier of the node it is appended to
        :param folder: (str) Deposit folder the deposit API gave, empty if there is none
        :return: (TagNode)

        """
        return swappDepositManager(parent, self.__api).container(folder)

    # -----------------------------------------------------------------------

    def when_there_will_be_room(self) -> tuple:
        """Return whether a deposit folder was refused, and when to come back.

        :return: (tuple) Whether the last deposit folder asked for was refused, and in how many seconds

        """
        return (self.__when > 0., self.__when)

    # -----------------------------------------------------------------------

    def put(self, folder: str, name: str, content: bytes) -> bool:
        """Write a file in a deposit folder, under the name it is given.

        :param folder: (str) Deposit folder the deposit API gave
        :param name: (str) Name the file stands under
        :param content: (bytes) Bytes of the file
        :raises: OSError: The file cannot be written
        :return: (bool) False when the deposit API refused it

        """
        _given, _reason = self.__api.put(folder, name, content)

        return _given

    # -----------------------------------------------------------------------

    def remove(self, folder: str, name: str) -> bool:
        """Take a file out of a deposit folder.

        :param folder: (str) Deposit folder the deposit API gave
        :param name: (str) Name the file stands under
        :return: (bool) False when nothing of that name was there

        """
        return self.__api.remove(folder, name)

    # -----------------------------------------------------------------------

    def why_not(self, folder: str, name: str, content: bytes) -> str:
        """Return why the deposit API refuses a file, and write nothing.

        :param folder: (str) Deposit folder the deposit API gave
        :param name: (str) Name the file would stand under
        :param content: (bytes) Bytes of the file
        :return: (str) Empty when the deposit API accepts it

        """
        _given, _reason = self.__api.put(folder, name, content)

        return _reason

    # -----------------------------------------------------------------------

    def address_of(self, folder: str, name: str) -> str:
        """Return the address a file of a deposit folder is reached at.

        :param folder: (str) Deposit folder the deposit API gave
        :param name: (str) Name of the file
        :return: (str) Empty when the deposit folder is out of date or holds no such file

        """
        return self.__api.address_of(folder, name)

    # -----------------------------------------------------------------------

    def path_of(self, folder: str, name: str) -> str:
        """Return where a file of a deposit folder stands, with its path.

        :param folder: (str) Deposit folder the deposit API gave
        :param name: (str) Name of the file
        :return: (str) Empty when the deposit folder is out of date or holds no such file

        """
        return self.__api.path_of(folder, name)

    # -----------------------------------------------------------------------

    def serve(self, address: str) -> bytes:
        """Return the bytes an address names.

        :param address: (str) Address to be served
        :return: (bytes) Empty when there is nothing to give

        """
        return self.__api.serve(address)
