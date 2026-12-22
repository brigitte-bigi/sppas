"""
:filename: sppas.ui.swapp.services.files.files_delivery.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The address of a produced file, and what it serves.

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

from .files_deposit import swappFilesDeposit

# ---------------------------------------------------------------------------


class swappResultDelivery:
    """Give the address of a produced file, and serve what it names.

    An address leads to the file it names and to nothing else of the machine,
    and it lives as long as the file does: both are answered by the deposit folder the
    file stands in.

    The provision of files creates it where the files have to be brought,
    and asks it for the address of a produced file and for the bytes an
    address names; the WSGI service asks it for the bytes an address names
    too. Where the files stand already, a produced file is reached where it
    was written and no address is made -- which is what the organizational
    model says of PF5 in that case. The address of a produced file, and the
    hour at which it goes, are what the deposit brings with it: they are to
    be asked for when the files have to be brought, and given to the app,
    which shows them.

    """

    def __init__(self, deposit: swappFilesDeposit | None = None):
        """Create the delivery of the produced files.

        :param deposit: (swappFilesDeposit) The access to the deposit API, None for a new one
        :raises: sppasTypeError: The given access is not a swappFilesDeposit

        """
        if deposit is None:
            deposit = swappFilesDeposit()
        if isinstance(deposit, swappFilesDeposit) is False:
            raise sppasTypeError(deposit, "swappFilesDeposit")

        self.__deposit = deposit

    # -----------------------------------------------------------------------

    def address_of(self, folder: str, name: str) -> str:
        """Return the address a produced file is reached at.

        :param folder: (str) Deposit folder the file stands in
        :param name: (str) Name of the file
        :return: (str) Empty when the file is not reached at any address

        """
        return self.__deposit.address_of(folder, name)

    # -----------------------------------------------------------------------

    def serve(self, address: str) -> bytes:
        """Return the bytes an address names.

        Nothing at all is answered when the file is out of date and when the
        address names none: the two are one answer.

        :param address: (str) Address to be served
        :return: (bytes) Empty when there is nothing to give

        """
        return self.__deposit.serve(address)
