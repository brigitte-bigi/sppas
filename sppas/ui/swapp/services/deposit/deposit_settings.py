"""
:filename: sppas.ui.swapp.services.deposit.deposit_settings.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The values the deposit space holds to, said once.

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
import os
import sys
import tempfile

from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.core.coreutils import NegativeValueError

from ...swapp_core.swappsg import swapp_settings

# ---------------------------------------------------------------------------

MINUTE = 60.
CENTURY = 100. * 365. * 24. * 60. * MINUTE
MEGABYTE = 1024 * 1024

# ---------------------------------------------------------------------------


class swappDepositSettings:
    """Convenient class to hold the values of the deposit space.

    Each value is said here and read from here: a value written twice is a
    value which will differ from itself. Four of them are decided by SPPAS;
    the size of one file is not: the front server refuses a request beyond
    10 MB, and a request carries the fields of the page with the file.

    When SPPAS is served locally, there is no front server, and the disk is
    the one of the person. The size of a file and the volume of a folder are
    the largest size a content can have in Python, which no file exceeds. A
    folder lasts a century, and their number is not limited either: none is
    deleted while SPPAS runs. The space is not the one of a server which
    would run on the same machine, and would delete them. It is shared with
    nobody, when the one of a server is shared by all those who use it.

    """

    # A person is given twenty seconds at least to keep her files (WCAG 2.2.1).
    SHORTEST_WARNING = 20.

    def __init__(self):
        """Create the settings with the value of each entry."""
        self.__space = os.path.join(tempfile.gettempdir(), "sppas_deposit")
        self.__duration = 30. * MINUTE
        self.__signature_life = self.__duration
        self.__warned_before = 5. * MINUTE
        self.__file_size = 9800000
        self.__folder_volume = 100 * MEGABYTE
        self.__max_folders = 10
        self.__shared = True
        if swapp_settings.served_locally is True:
            self.__space = os.path.join(tempfile.gettempdir(), "sppas_deposit_local")
            self.__duration = CENTURY
            self.__file_size = sys.maxsize
            self.__folder_volume = sys.maxsize
            self.__max_folders = sys.maxsize
            self.__shared = False

    # -----------------------------------------------------------------------

    def get_space(self) -> str:
        """Return the folder of the space, in which the deposit folders stand.

        :return: (str)

        """
        return self.__space

    # -----------------------------------------------------------------------

    def set_space(self, space: str) -> None:
        """Set the folder of the space, in which the deposit folders stand.

        :param space: (str) Name of the folder, with its path
        :raises: sppasTypeError: The given folder is not a string

        """
        if isinstance(space, str) is False:
            raise sppasTypeError(space, "str")

        self.__space = space

    # -----------------------------------------------------------------------

    def get_duration(self) -> float:
        """Return how long a deposit folder lasts after its last use, in seconds.

        :return: (float)

        """
        return self.__duration

    # -----------------------------------------------------------------------

    def set_duration(self, duration: int | float) -> None:
        """Set how long a deposit folder lasts after its last use, in seconds.

        What authorizes an address never lasts longer than the folder: its
        life is brought down to the given duration when it is above it. How
        long before the end a person is warned is brought down to half of it.

        :param duration: (int|float) Duration of a deposit folder
        :raises: sppasTypeError: The given duration is not a number
        :raises: NegativeValueError: The given duration is negative

        """
        self.__duration = swappDepositSettings.validate_number(duration)
        if self.__signature_life > self.__duration:
            self.__signature_life = self.__duration
        if self.__warned_before > self.__duration / 2.:
            self.__warned_before = self.__duration / 2.

    # -----------------------------------------------------------------------

    def get_warned_before(self) -> float:
        """Return how long before the end of a deposit folder a person is warned, in seconds.

        :return: (float) Never more than half the duration of a deposit folder

        """
        return self.__warned_before

    # -----------------------------------------------------------------------

    def set_warned_before(self, before: int | float) -> None:
        """Set how long before the end of a deposit folder a person is warned, in seconds.

        :param before: (int|float) Time a person is given to keep her files
        :raises: sppasTypeError: The given time is not a number
        :raises: NegativeValueError: The given time is negative
        :raises: sppasValueError: The given time is under twenty seconds, or over half the duration

        """
        _before = swappDepositSettings.validate_number(before)
        if _before < swappDepositSettings.SHORTEST_WARNING or _before > self.__duration / 2.:
            raise sppasValueError("warned_before", before)

        self.__warned_before = _before

    # -----------------------------------------------------------------------

    def get_signature_life(self) -> float:
        """Return how long what authorizes an address lasts, in seconds.

        :return: (float) Never more than the duration of a deposit folder

        """
        return self.__signature_life

    # -----------------------------------------------------------------------

    def set_signature_life(self, life: int | float) -> None:
        """Set how long what authorizes an address lasts, in seconds.

        :param life: (int|float) Life of a signature
        :raises: sppasTypeError: The given life is not a number
        :raises: NegativeValueError: The given life is negative
        :raises: sppasValueError: The given life is longer than a deposit folder lasts

        """
        _life = swappDepositSettings.validate_number(life)
        if _life > self.__duration:
            raise sppasValueError("signature_life", life)

        self.__signature_life = _life

    # -----------------------------------------------------------------------

    def get_file_size(self) -> int:
        """Return the size one file does not exceed, in bytes.

        :return: (int)

        """
        return self.__file_size

    # -----------------------------------------------------------------------

    def set_file_size(self, size: int | float) -> None:
        """Set the size one file does not exceed, in bytes.

        :param size: (int|float) Size of one file
        :raises: sppasTypeError: The given size is not a number
        :raises: NegativeValueError: The given size is negative

        """
        self.__file_size = int(swappDepositSettings.validate_number(size))

    # -----------------------------------------------------------------------

    def get_folder_volume(self) -> int:
        """Return the volume one deposit folder does not exceed, in bytes.

        :return: (int)

        """
        return self.__folder_volume

    # -----------------------------------------------------------------------

    def set_folder_volume(self, volume: int | float) -> None:
        """Set the volume one deposit folder does not exceed, in bytes.

        :param volume: (int|float) Volume of one folder
        :raises: sppasTypeError: The given volume is not a number
        :raises: NegativeValueError: The given volume is negative

        """
        self.__folder_volume = int(swappDepositSettings.validate_number(volume))

    # -----------------------------------------------------------------------

    def get_max_folders(self) -> int:
        """Return how many deposit folders the space holds at a time, at most.

        :return: (int)

        """
        return self.__max_folders

    # -----------------------------------------------------------------------

    def set_max_folders(self, folders: int | float) -> None:
        """Set how many deposit folders the space holds at a time, at most.

        :param folders: (int|float) Number of folders
        :raises: sppasTypeError: The given number is not a number
        :raises: NegativeValueError: The given number is negative

        """
        self.__max_folders = int(swappDepositSettings.validate_number(folders))

    # -----------------------------------------------------------------------

    def is_shared(self) -> bool:
        """Return True if the deposit folders are the ones of several persons.

        :return: (bool) False when SPPAS is served locally

        """
        return self.__shared

    # -----------------------------------------------------------------------

    @staticmethod
    def validate_number(value: int | float) -> float:
        """Return the given value if it can be one of the settings.

        :param value: (int|float) Value to be validated
        :raises: sppasTypeError: The given value is not a number
        :raises: NegativeValueError: The given value is negative
        :return: (float) The given value

        """
        if isinstance(value, (int, float)) is False:
            raise sppasTypeError(value, "int")
        if value < 0:
            raise NegativeValueError(value)

        return float(value)

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    space = property(get_space, set_space)
    duration = property(get_duration, set_duration)
    signature_life = property(get_signature_life, set_signature_life)
    warned_before = property(get_warned_before, set_warned_before)
    file_size = property(get_file_size, set_file_size)
    folder_volume = property(get_folder_volume, set_folder_volume)
    max_folders = property(get_max_folders, set_max_folders)
