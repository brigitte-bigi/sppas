"""
:filename: sppas.ui.swapp.services.deposit.deposit_folder.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: A deposit folder, and the space it stands in on the disk.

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
import json
import math
import os
import random
import shutil
import tempfile
import time

from sppas.core.coreutils import sppasTrash
from sppas.core.coreutils import sppasTypeError

from .deposit_settings import swappDepositSettings

# ---------------------------------------------------------------------------


class swappDepositFolder:
    """Convenient class to read the moment a deposit folder was made at.

    The moment is carried by the name of the folder and is read from it, never
    from a disk: what a folder says is the moment it was last written into,
    which moves at every file put in the folder. A name this class did not
    make carries no moment.

    """

    PREFIX = "deposit"
    SEPARATOR = "_"
    DRAWN = 8

    def __init__(self, name: str, settings: swappDepositSettings | None = None):
        """Create the reading of a deposit folder.

        :param name: (str) Name of the folder
        :param settings: (swappDepositSettings) Values to read on, None for the default ones
        :raises: sppasTypeError: The given name is not a string

        """
        if isinstance(name, str) is False:
            raise sppasTypeError(name, "str")
        if settings is None:
            settings = swappDepositSettings()
        if isinstance(settings, swappDepositSettings) is False:
            raise sppasTypeError(settings, "swappDepositSettings")

        self.__name = name
        self.__settings = settings

    # -----------------------------------------------------------------------

    @staticmethod
    def a_name_for(moment: int | float) -> str:
        """Return the name of a deposit folder made at the given moment.

        What the name carries besides the moment is drawn, so that two folders
        made in one second are two names.

        :param moment: (int|float) Moment the folder is made at, in seconds
        :raises: sppasTypeError: The given moment is not a number
        :return: (str) Name of a deposit folder

        """
        if isinstance(moment, (int, float)) is False:
            raise sppasTypeError(moment, "int")

        _drawn = ""
        for _i in range(swappDepositFolder.DRAWN):
            _drawn += random.choice("0123456789abcdef")

        return swappDepositFolder.SEPARATOR.join((swappDepositFolder.PREFIX, str(int(moment)), _drawn))

    # -----------------------------------------------------------------------

    def get_name(self) -> str:
        """Return the name of the folder.

        :return: (str)

        """
        return self.__name

    # -----------------------------------------------------------------------

    def moment(self) -> float:
        """Return the moment the folder was made at, read from its name.

        :return: (float) Zero if the name is not one this class made

        """
        _parts = self.__name.split(swappDepositFolder.SEPARATOR)
        if len(_parts) != 3:
            return 0.
        if _parts[0] != swappDepositFolder.PREFIX:
            return 0.
        if _parts[1].isdigit() is False:
            return 0.
        if len(_parts[2]) != swappDepositFolder.DRAWN:
            return 0.

        return float(_parts[1])

    # -----------------------------------------------------------------------

    def time_left(self, last_use: int | float) -> float:
        """Return how long the folder has left, in seconds.

        The duration runs from the last use of the folder, and from the moment
        its name carries when no use is known.

        :param last_use: (int|float) Moment of the last use, in seconds, zero if none is known
        :raises: sppasTypeError: The given last use is not a number
        :return: (float) Zero if the duration ran out, or if the name is not one this class made

        """
        if isinstance(last_use, (int, float)) is False:
            raise sppasTypeError(last_use, "float")

        _moment = self.moment()
        if _moment == 0.:
            return 0.
        if last_use > 0.:
            _moment = last_use

        _left = _moment + self.__settings.duration - time.time()
        if _left < 0.:
            return 0.

        return _left

    # -----------------------------------------------------------------------

    def is_in_duration(self, last_use: int | float) -> bool:
        """Return True if the folder has not outlived its duration.

        :param last_use: (int|float) Moment of the last use, in seconds, zero if none is known
        :raises: sppasTypeError: The given last use is not a number
        :return: (bool) False if the name is not one this class made

        """
        return self.time_left(last_use) > 0.

    # -----------------------------------------------------------------------

    name = property(get_name, None)

# ---------------------------------------------------------------------------


class swappSpaceFolder:
    """Convenient class to read and write the deposit folders on a disk.

    It is the only class of this service which touches a disk. It judges no
    bound: what it is asked to make was judged before it was called.

    The last use of a deposit folder is written in the folder itself, in a file
    which is hidden, with the name of the backup of each file which was written
    over. A hidden file is no file an app has to receive: a caller puts none,
    and none is listed, read or taken out.

    """

    HIDDEN = "."
    SESSION = ".session"
    LAST_USE = "last_use"
    BACKUPS = "backups"
    BACKUP = ".backup"

    def __init__(self, settings: swappDepositSettings | None = None):
        """Create the access to the folder of the deposit space.

        :param settings: (swappDepositSettings) Values to read on, None for the default ones
        :raises: sppasTypeError: The given settings are not swappDepositSettings

        """
        if settings is None:
            settings = swappDepositSettings()
        if isinstance(settings, swappDepositSettings) is False:
            raise sppasTypeError(settings, "swappDepositSettings")

        self.__settings = settings

    # -----------------------------------------------------------------------

    @staticmethod
    def validate_entry(entry: str) -> str:
        """Return the given name if it names something of the space.

        A name walking a disk is refused, and never cut down to its last part.

        :param entry: (str) Name of a deposit folder or of a file
        :return: (str) The given name, or an empty one if it names nothing here

        """
        if isinstance(entry, str) is False:
            return ""
        if len(entry) == 0 or entry in (".", ".."):
            return ""
        if "/" in entry or "\\" in entry or os.sep in entry:
            return ""

        return entry

    # -----------------------------------------------------------------------

    @staticmethod
    def is_hidden(name: str) -> bool:
        """Return True if the name is the one of a hidden file of the server.

        :param name: (str) Name of a file
        :return: (bool) True if the name begins with a dot

        """
        if isinstance(name, str) is False:
            return False

        return name.startswith(swappSpaceFolder.HIDDEN)

    # -----------------------------------------------------------------------

    def make_deposit_folder(self, name: str) -> str:
        """Make a deposit folder.

        The folder is made, or the name is taken and nothing is made: it is
        not looked for first, so two requests never both pass.

        :param name: (str) Name of the folder, which swappDepositFolder made
        :raises: OSError: The folder of the space cannot be made
        :return: (str) The name of the folder, or an empty one if it is taken

        """
        _name = swappSpaceFolder.validate_entry(name)
        if len(_name) == 0:
            return ""

        os.makedirs(self.__settings.space, exist_ok=True)
        try:
            os.mkdir(os.path.join(self.__settings.space, _name))
        except FileExistsError:
            return ""

        return _name

    # -----------------------------------------------------------------------

    def folders(self) -> list:
        """Return the names of the deposit folders standing in the space.

        Nothing of them is opened, and the disk is asked nothing about them.

        :return: (list of str) Can be empty

        """
        _folders = list()
        if os.path.isdir(self.__settings.space) is False:
            return _folders

        for _entry in sorted(os.listdir(self.__settings.space)):
            if os.path.isdir(os.path.join(self.__settings.space, _entry)) is True:
                _folders.append(_entry)

        return _folders

    # -----------------------------------------------------------------------

    def delete(self, name: str) -> None:
        """Delete a deposit folder, and everything it holds.

        Deleting what is not there does nothing wrong. The folder loses its
        name first, in one go: a request which still uses it writes nothing in
        it any more, and what it holds is deleted next.

        :param name: (str) Name of the folder

        """
        _name = swappSpaceFolder.validate_entry(name)
        if len(_name) == 0:
            return

        _path = os.path.join(self.__settings.space, _name)
        if swappSpaceFolder.is_hidden(_name) is False:
            _unnamed = os.path.join(self.__settings.space, swappSpaceFolder.HIDDEN + _name)
            try:
                os.rename(_path, _unnamed)
                _path = _unnamed
            except OSError:
                # It is not there, or one of its files is open and the system
                # does not rename it: it is deleted under its name.
                pass

        shutil.rmtree(_path, ignore_errors=True)

    # -----------------------------------------------------------------------

    def put_into_trash(self) -> None:
        """Put every deposit folder of the space into the trash of SPPAS.

        The space is moved as a whole, so that each folder keeps its name in
        the trash. Nothing is put there when the space holds no folder.

        :raises: OSError: The space cannot be moved

        """
        if len(self.folders()) > 0:
            sppasTrash().put_folder_into(self.__settings.space)

    # -----------------------------------------------------------------------

    def last_use(self, folder: str) -> float:
        """Return the moment a deposit folder was last used at.

        :param folder: (str) Name of the folder
        :return: (float) Zero if no use is written in the folder, or none can be read

        """
        _moment = self.__session(folder).get(swappSpaceFolder.LAST_USE, 0.)
        if isinstance(_moment, float) is False or math.isfinite(_moment) is False:
            return 0.

        return _moment

    # -----------------------------------------------------------------------

    def set_last_use(self, folder: str, moment: int | float) -> None:
        """Set the moment a deposit folder was last used at.

        The names of the backups are left as they were. Nothing is made when
        the folder is not there.

        :param folder: (str) Name of the folder
        :param moment: (int|float) Moment of the use, in seconds
        :raises: sppasTypeError: The given moment is not a number
        :raises: OSError: The moment cannot be written

        """
        if isinstance(moment, (int, float)) is False:
            raise sppasTypeError(moment, "float")

        _session = self.__session(folder)
        _session[swappSpaceFolder.LAST_USE] = float(moment)
        self.__write_session(folder, _session)

    # -----------------------------------------------------------------------

    def make_a_file(self, folder: str, name: str, content: bytes) -> bool:
        """Write a file in a deposit folder, under the name it is given.

        The file is made, or the name is taken and what stands there is left
        untouched: it is not looked for first.

        :param folder: (str) Name of the folder
        :param name: (str) Name the file stands under
        :param content: (bytes) Bytes of the file
        :raises: OSError: The file cannot be written
        :return: (bool) False if the name is taken, or names nothing here

        """
        _filename = self.filename_of(folder, name)
        if len(_filename) == 0:
            return False
        if os.path.isdir(os.path.dirname(_filename)) is False:
            return False

        try:
            with open(_filename, "xb") as _fd:
                _fd.write(content)
        except FileExistsError:
            return False

        return True

    # -----------------------------------------------------------------------

    def write_over_a_file(self, folder: str, name: str, content: bytes) -> bool:
        """Write a file over the one which bears its name, and keep that one as its backup.

        The name bears a whole file at any moment: the new bytes are written
        beside, what the file holds is put under the name of its backup, in
        place of the backup there was, then the new bytes are put under the
        name of the file. When it fails, the file is what it was.

        :param folder: (str) Name of the folder
        :param name: (str) Name of the file which stands there
        :param content: (bytes) Bytes of the new file
        :raises: OSError: The file or its backup cannot be written
        :return: (bool) False if no file of that name stands there

        """
        _filename = self.filename_of(folder, name)
        if len(_filename) == 0 or os.path.isfile(_filename) is False:
            return False

        _backup = self.backup_of(folder, name)
        if len(_backup) == 0:
            _backup = self.__a_name_for_the_backup(folder, name)

        _written = self.__a_hidden_filename(folder)
        _former = self.__a_hidden_filename(folder)
        try:
            with open(_written, "xb") as _fd:
                _fd.write(content)
            shutil.copyfile(_filename, _former)
            os.replace(_former, self.filename_of(folder, _backup))
            os.replace(_written, _filename)
        finally:
            for _beside in (_written, _former):
                if os.path.exists(_beside) is True:
                    os.remove(_beside)

        # What is written over is the backup of no other file any more.
        self.__set_backup(folder, name, _backup)

        return True

    # -----------------------------------------------------------------------

    def backup_of(self, folder: str, name: str) -> str:
        """Return the name of the file which is the backup of another.

        :param folder: (str) Name of the folder
        :param name: (str) Name of the file which was written over
        :return: (str) Empty if the file has no backup, or if its backup is not there

        """
        _backup = self.__backups(folder).get(name, "")
        _filename = self.filename_of(folder, _backup)
        if len(_filename) == 0 or os.path.isfile(_filename) is False:
            return ""

        return _backup

    # -----------------------------------------------------------------------

    def delete_a_file(self, folder: str, name: str) -> bool:
        """Delete one file of a deposit folder, and leave the folder where it is.

        A deposit folder goes with its duration and with nothing else: emptying it
        of its last file does not end it. The backup of the file stays, and it
        is the backup of nothing any more.

        :param folder: (str) Name of the folder
        :param name: (str) Name the file stands under
        :return: (bool) False if no file of that name stands there

        """
        _filename = self.filename_of(folder, name)
        if len(_filename) == 0:
            return False
        if os.path.isfile(_filename) is False:
            return False

        try:
            os.remove(_filename)
        except OSError:
            return False
        self.__set_backup(folder, name, "")

        return True

    # -----------------------------------------------------------------------

    def files(self, folder: str) -> list:
        """Return the names of the files standing in a deposit folder.

        A hidden file is not given.

        :param folder: (str) Name of the folder
        :return: (list of str) Can be empty

        """
        _folder = swappSpaceFolder.validate_entry(folder)
        if len(_folder) == 0:
            return list()

        _path = os.path.join(self.__settings.space, _folder)
        if os.path.isdir(_path) is False:
            return list()

        _files = list()
        for _entry in sorted(os.listdir(_path)):
            if swappSpaceFolder.is_hidden(_entry) is True:
                continue
            if os.path.isfile(os.path.join(_path, _entry)) is True:
                _files.append(_entry)

        return _files

    # -----------------------------------------------------------------------

    def volume(self, folder: str, left_out: str = "") -> int:
        """Return the volume of a deposit folder, in bytes.

        :param folder: (str) Name of the folder
        :param left_out: (str) Name of the file which is not counted, empty to count them all
        :return: (int) Zero if the folder holds nothing, or is not there

        """
        _folder = swappSpaceFolder.validate_entry(folder)
        if len(_folder) == 0:
            return 0

        _volume = 0
        for _name in self.files(_folder):
            if _name != left_out:
                _volume += os.path.getsize(os.path.join(self.__settings.space, _folder, _name))

        return _volume

    # -----------------------------------------------------------------------

    def read(self, folder: str, name: str) -> bytes:
        """Return the bytes of a file of a deposit folder.

        :param folder: (str) Name of the folder
        :param name: (str) Name of the file
        :return: (bytes) Empty if the file is not there

        """
        _filename = self.filename_of(folder, name)
        if len(_filename) == 0:
            return b""

        try:
            with open(_filename, "rb") as _fd:
                return _fd.read()
        except OSError:
            return b""

    # -----------------------------------------------------------------------

    def filename_of(self, folder: str, name: str) -> str:
        """Return the name of a file of a deposit folder, with its path.

        :param folder: (str) Name of the folder
        :param name: (str) Name of the file
        :return: (str) Empty if the folder or the name names nothing here

        """
        _folder = swappSpaceFolder.validate_entry(folder)
        _name = swappSpaceFolder.validate_entry(name)
        if len(_folder) == 0 or len(_name) == 0:
            return ""
        if swappSpaceFolder.is_hidden(_name) is True:
            return ""

        return os.path.join(self.__settings.space, _folder, _name)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __session(self, folder: str) -> dict:
        """Return what the hidden file of a deposit folder holds.

        :param folder: (str) Name of the folder
        :return: (dict) Empty if the file is not there, or cannot be read

        """
        _folder = swappSpaceFolder.validate_entry(folder)
        if len(_folder) == 0:
            return dict()

        _filename = os.path.join(self.__settings.space, _folder, swappSpaceFolder.SESSION)
        try:
            with open(_filename, "r", encoding="utf-8") as _fd:
                _session = json.load(_fd)
        except (OSError, ValueError):
            return dict()

        if isinstance(_session, dict) is False:
            return dict()

        return _session

    # -----------------------------------------------------------------------

    def __write_session(self, folder: str, session: dict) -> None:
        """Write what the hidden file of a deposit folder holds.

        It is written beside and put under its name in one go, so that nobody
        reads half of it. Nothing is made when the folder is not there.

        :param folder: (str) Name of the folder
        :param session: (dict) What the file has to hold
        :raises: OSError: The file cannot be written

        """
        _folder = swappSpaceFolder.validate_entry(folder)
        if len(_folder) == 0:
            return

        _path = os.path.join(self.__settings.space, _folder)
        try:
            _fd, _written = tempfile.mkstemp(prefix=swappSpaceFolder.SESSION, dir=_path)
            with os.fdopen(_fd, "w", encoding="utf-8") as _fp:
                json.dump(session, _fp)
            os.replace(_written, os.path.join(_path, swappSpaceFolder.SESSION))
        except OSError:
            # A folder another request deletes meanwhile is not made again, and
            # what a system answers then is not the same from one to another.
            if os.path.isdir(_path) is True:
                raise

    # -----------------------------------------------------------------------

    def __backups(self, folder: str) -> dict:
        """Return the name of the backup of each file which has one.

        :param folder: (str) Name of the folder
        :return: (dict) Can be empty

        """
        _backups = self.__session(folder).get(swappSpaceFolder.BACKUPS, dict())
        if isinstance(_backups, dict) is False:
            return dict()

        return _backups

    # -----------------------------------------------------------------------

    def __set_backup(self, folder: str, name: str, backup: str) -> None:
        """Set the name of the backup of a file, which is the backup of no other one.

        :param folder: (str) Name of the folder
        :param name: (str) Name of the file
        :param backup: (str) Name of its backup, empty if it has none
        :raises: OSError: The name cannot be written

        """
        _known = self.__backups(folder)
        _backups = dict()
        for _name in _known:
            if _name != name and _known[_name] != name:
                _backups[_name] = _known[_name]
        if len(backup) > 0:
            _backups[name] = backup

        if _backups != _known:
            _session = self.__session(folder)
            _session[swappSpaceFolder.BACKUPS] = _backups
            self.__write_session(folder, _session)

    # -----------------------------------------------------------------------

    def __a_name_for_the_backup(self, folder: str, name: str) -> str:
        """Return a name no file of the folder bears, for the backup of a file.

        It ends as the name of the file does: what opens the one opens the other.

        :param folder: (str) Name of the folder
        :param name: (str) Name of the file
        :return: (str)

        """
        _root, _extension = os.path.splitext(name)
        _backup = _root + swappSpaceFolder.BACKUP + _extension
        _number = 2
        while os.path.lexists(self.filename_of(folder, _backup)) is True:
            _backup = _root + swappSpaceFolder.BACKUP + "-" + str(_number) + _extension
            _number += 1

        return _backup

    # -----------------------------------------------------------------------

    def __a_hidden_filename(self, folder: str) -> str:
        """Return the name of a hidden file of a deposit folder, with its path.

        :param folder: (str) Name of the folder
        :return: (str) What it carries is drawn: two requests are given two names

        """
        _name = swappSpaceFolder.HIDDEN + swappDepositFolder.a_name_for(time.time())

        return os.path.join(self.__settings.space, folder, _name)
