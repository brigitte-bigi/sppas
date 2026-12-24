"""
:filename: sppas.ui.swapp.services.deposit.deposit_space.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A deposit folder for the files which have to travel.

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
import time

from sppas.core.coreutils import sppasTypeError
from sppas.ui import _

from .deposit_settings import swappDepositSettings
from .deposit_acceptance import swappSpaceAcceptance
from .deposit_folder import swappDepositFolder
from .deposit_folder import swappSpaceFolder
from .deposit_address import swappFileAddress

# ---------------------------------------------------------------------------

MSG_NO_ROOM = _("Every deposit folder is taken.")
MSG_OUT_OF_DATE = _("This deposit folder is out of date.")
MSG_HIDDEN_FILE = _("A file whose name begins with a dot is a hidden file: it is not accepted.")
MSG_SIZE = _("This file is beyond the size one file may be.")
MSG_VOLUME = _("This file is beyond the volume one deposit folder may hold.")
MSG_NAME_TAKEN = _("A file of this name already stands in this deposit folder.")

# ---------------------------------------------------------------------------


class swappDepositSpace:
    """Give a deposit folder where files may stand, and forget what is out of date.

    It holds nothing between two calls: the space is read again at every one
    of them, so two callers in two processes see one space without knowing of
    each other. Every operation begins by forgetting the folders which have
    outlived their duration, which no caller asks for and none is told of.

    The duration of a folder runs from its last use. Every operation which does
    something with a file of a folder, and is not refused, is a use of it. A
    question on the folder is not: asking does not make it last longer.

    """

    def __init__(self, settings: swappDepositSettings | None = None):
        """Create the deposit space.

        :param settings: (swappDepositSettings) Values to hold to, None for the default ones
        :raises: sppasTypeError: The given settings are not swappDepositSettings

        """
        if settings is None:
            settings = swappDepositSettings()
        if isinstance(settings, swappDepositSettings) is False:
            raise sppasTypeError(settings, "swappDepositSettings")

        self.__settings = settings
        self.__acceptance = swappSpaceAcceptance(settings)
        self.__space = swappSpaceFolder(settings)
        self.__address = swappFileAddress(settings)

    # -----------------------------------------------------------------------

    def what_is_accepted(self) -> tuple:
        """Return the size of one file, the volume of one folder, the number of folders.

        :return: (tuple) Three integers, which depend on no folder and on no file

        """
        self.forget()

        return self.__acceptance.what_is_accepted()

    # -----------------------------------------------------------------------

    def duration(self) -> float:
        """Return how long a deposit folder lasts after its last use, in seconds.

        :return: (float) The same for every folder

        """
        return self.__settings.duration

    # -----------------------------------------------------------------------

    def warned_before(self) -> float:
        """Return how long before the end of a deposit folder a person is warned, in seconds.

        :return: (float) The same for every folder

        """
        return self.__settings.warned_before

    # -----------------------------------------------------------------------

    def ask_for_deposit_folder(self) -> tuple:
        """Return a deposit folder of its own, or when there will be room.

        :raises: OSError: The folder of the space cannot be made
        :return: (tuple) The name of an empty folder and zero, or an empty name and an hour

        """
        self.forget()

        _folders = self.__space.folders()
        if self.__acceptance.accepts_one_more_folder(len(_folders)) is False:
            return ("", self.__when_there_will_be_room(_folders))

        _name = ""
        while len(_name) == 0:
            _name = self.__space.make_deposit_folder(swappDepositFolder.a_name_for(time.time()))
        self.__used(_name)

        return (_name, 0.)

    # -----------------------------------------------------------------------

    def time_left(self, folder: str) -> float:
        """Return how long a deposit folder has left, in seconds.

        It is read at each call: the folder may have been used since the last
        one. Asking is not a use.

        :param folder: (str) Name of the folder
        :return: (float) Zero if the folder is not one, or is out of date

        """
        self.forget()

        return self.__time_left(folder)

    # -----------------------------------------------------------------------

    def is_in_duration(self, folder: str) -> bool:
        """Return True if a deposit folder stands, and is not out of date.

        A caller which is given a folder by another one asks it before it
        puts anything there. Asking is not a use.

        :param folder: (str) Name of the folder
        :return: (bool) False if the folder is not one, or is out of date

        """
        return self.time_left(folder) > 0.

    # -----------------------------------------------------------------------

    def keep(self, folder: str) -> bool:
        """Have a deposit folder last its whole duration from now on.

        It is a use of the folder, and nothing else is done. A folder which is
        out of date is not kept: what ran out does not come back.

        :param folder: (str) Name of the folder
        :raises: OSError: The last use cannot be written
        :return: (bool) False if the folder is not one, or is out of date

        """
        self.forget()

        if self.__lives(folder) is False:
            return False
        self.__used(folder)

        return True

    # -----------------------------------------------------------------------

    def put(self, folder: str, name: str, content: bytes, overwrite: bool = False) -> tuple:
        """Write a file in a deposit folder, under the name it is given.

        The size and the volume are judged before anything is written, so a
        file which is refused leaves nothing in the folder.

        A name which is taken is refused, unless the caller asks to write over
        the file which bears it. That file is then kept as the backup of the
        new one, in place of the backup there was: backup_of() gives its name.

        :param folder: (str) Name of the folder
        :param name: (str) Name the file stands under
        :param content: (bytes) Bytes of the file
        :param overwrite: (bool) True to write over the file which bears that name
        :raises: OSError: The file cannot be written
        :return: (tuple) Whether it stands there, and why it does not

        """
        self.forget()

        if self.__lives(folder) is False:
            return (False, MSG_OUT_OF_DATE)
        if swappSpaceFolder.is_hidden(name) is True:
            return (False, MSG_HIDDEN_FILE)
        if self.__acceptance.accepts_size(len(content)) is False:
            return (False, MSG_SIZE)

        # The backup which goes is not counted: the file takes its place.
        _backup = ""
        if overwrite is True:
            _backup = self.__space.backup_of(folder, name)
        if self.__acceptance.accepts_volume(self.__space.volume(folder, _backup) + len(content)) is False:
            return (False, MSG_VOLUME)

        _stands = False
        if overwrite is True:
            _stands = self.__space.write_over_a_file(folder, name, content)
        if _stands is False:
            _stands = self.__space.make_a_file(folder, name, content)
        if _stands is False:
            return (False, MSG_NAME_TAKEN)
        self.__used(folder)

        return (True, "")

    # -----------------------------------------------------------------------

    def backup_of(self, folder: str, name: str) -> str:
        """Return the name of what a file was before it was last written over.

        The backup is a file of the folder like any other: it is read, taken
        out and given an address by its name. Asking is not a use.

        :param folder: (str) Name of the folder
        :param name: (str) Name of the file
        :return: (str) Empty if the folder is out of date, or if the file has no backup

        """
        self.forget()

        if self.__lives(folder) is False:
            return ""

        return self.__space.backup_of(folder, name)

    # -----------------------------------------------------------------------

    def remove(self, folder: str, name: str) -> bool:
        """Take a file out of a deposit folder, before the duration runs out.

        A caller which put a file is the one which takes it out: this domain
        knows nothing of whose file it is, and asks nothing. Taking out what
        is not there does nothing wrong, and says so. The folder itself stays,
        empty or not: it goes with its duration (T06) and with nothing else.

        :param folder: (str) Name of the folder
        :param name: (str) Name of the file
        :return: (bool) False if the folder is out of date, or holds no such file

        """
        self.forget()

        if self.__lives(folder) is False:
            return False
        if name not in self.__space.files(folder):
            return False
        if self.__space.delete_a_file(folder, name) is False:
            return False
        self.__used(folder)

        return True

    # -----------------------------------------------------------------------

    def address_of(self, folder: str, name: str) -> str:
        """Return the address a file of a deposit folder is reached at.

        :param folder: (str) Name of the folder
        :param name: (str) Name of the file
        :return: (str) Empty if the folder is out of date, or holds no such file

        """
        self.forget()

        if self.__lives(folder) is False:
            return ""
        if name not in self.__space.files(folder):
            return ""

        _address = self.__address.address_of(folder, name)
        self.__used(folder)

        return _address

    # -----------------------------------------------------------------------

    def path_of(self, folder: str, name: str) -> str:
        """Return where a file of a deposit folder stands, with its path.

        A caller which has to read a file where it was written is given it,
        and no other name of the machine is ever answered.

        :param folder: (str) Name of the folder
        :param name: (str) Name of the file
        :return: (str) Empty if the folder is out of date, or holds no such file

        """
        self.forget()

        if self.__lives(folder) is False:
            return ""
        if name not in self.__space.files(folder):
            return ""
        self.__used(folder)

        return self.__space.filename_of(folder, name)

    # -----------------------------------------------------------------------

    def serve(self, address: str) -> bytes:
        """Return the bytes an address names.

        Nothing at all is answered when the folder is out of date, when the
        address names no file, and when it names something of the machine
        which is not a file of a deposit folder: the three are one answer.

        :param address: (str) Address to be served
        :return: (bytes) Empty when there is nothing to give

        """
        self.forget()

        _folder, _name = self.__address.what_it_names(address)
        if len(_folder) == 0:
            return b""
        if self.__lives(_folder) is False:
            return b""

        _content = self.__space.read(_folder, _name)
        if len(_content) > 0:
            self.__used(_folder)

        return _content

    # -----------------------------------------------------------------------

    def deposit_folders_with(self, name: str) -> list:
        """Return the names of the deposit folders which hold a file of the given name.

        When SPPAS is served locally, every folder is the one of the same
        person: an app finds there what she left, when she comes back to its
        page. Online, the space is shared by persons who do not know each
        other, and no folder is ever given back. Asking is not a use.

        :param name: (str) Name of the file
        :return: (list of str) The last used folder is the first one. Can be empty

        """
        self.forget()

        _folders = list()
        if self.__settings.is_shared() is True:
            return _folders

        for _folder in self.__space.folders():
            if self.__lives(_folder) is True and name in self.__space.files(_folder):
                _folders.append(_folder)

        return sorted(_folders, key=self.__moment_of_last_use, reverse=True)

    # -----------------------------------------------------------------------

    def forget(self) -> None:
        """Delete every folder which has outlived its duration.

        It answers nobody: no caller asks for it, and a caller whose folder
        went is not told.

        """
        for _name in self.__space.folders():
            if self.__lives(_name) is False:
                self.__space.delete(_name)

    # -----------------------------------------------------------------------

    def put_into_trash(self) -> None:
        """Put every deposit folder into the trash of SPPAS, whatever it has left.

        SPPAS asks it when it starts on the machine of the person: what the
        run before left there can be taken back from the trash. Nothing is
        forgotten before, so nothing is deleted.

        :raises: OSError: The folders cannot be moved

        """
        self.__space.put_into_trash()

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __lives(self, folder: str) -> bool:
        """Return True if the folder stands and its duration has not run out.

        :param folder: (str) Name of the folder
        :return: (bool) False if no deposit folder of that name stands in the space

        """
        return self.__time_left(folder) > 0.

    # -----------------------------------------------------------------------

    def __time_left(self, folder: str) -> float:
        """Return how long the folder has left, in seconds.

        :param folder: (str) Name of the folder
        :return: (float) Zero if no deposit folder of that name stands in the space

        """
        if folder not in self.__space.folders():
            return 0.

        return swappDepositFolder(folder, self.__settings).time_left(self.__space.last_use(folder))

    # -----------------------------------------------------------------------

    def __used(self, folder: str) -> None:
        """Write that the folder is used now.

        :param folder: (str) Name of the folder

        """
        self.__space.set_last_use(folder, time.time())

    # -----------------------------------------------------------------------

    def __moment_of_last_use(self, folder: str) -> float:
        """Return the moment of the last use, or the one the folder was made at.

        :param folder: (str) Name of the folder
        :return: (float) The moment its name carries when no use is known

        """
        _moment = self.__space.last_use(folder)
        if _moment == 0.:
            _moment = swappDepositFolder(folder, self.__settings).moment()

        return _moment

    # -----------------------------------------------------------------------

    def __when_there_will_be_room(self, folders: list) -> float:
        """Return in how many seconds the folder used the longest ago will have run out.

        :param folders: (list of str) Names of the folders standing in the space
        :return: (float) More than zero, no folder outliving its duration

        """
        _oldest = time.time()
        for _name in folders:
            _moment = self.__moment_of_last_use(_name)
            if _moment > 0. and _moment < _oldest:
                _oldest = _moment

        _left = _oldest + self.__settings.duration - time.time()
        if _left <= 0.:
            return 1.

        return _left
