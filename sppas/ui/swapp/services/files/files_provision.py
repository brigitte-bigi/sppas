"""
:filename: sppas.ui.swapp.services.files.files_provision.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The provision of files to an app, and their return.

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
import io
import math
import os
import zipfile

from sppas.core.coreutils import sppasTypeError
from sppas.ui import _

from .files_acceptance import swappDepositAcceptance
from .files_chooser import swappFileChooser
from .files_delivery import swappResultDelivery
from .files_feeding import swappDataFiles
from .files_handing import swappAppExchange
from .files_deposit import swappFilesDeposit
from .files_workspace import swappWorkspaceFiles

# ---------------------------------------------------------------------------

MSG_NO_DEPOSIT_FOLDER = _("No deposit folder can be given now.")
MSG_ROOM = _("There will be room in {:d} minutes.")

# The name the archive of the produced files stands under, in the deposit.
# It is not translated: it is the name of a file, which travels.
MSG_ARCHIVE_NAME = "sppas-results.zip"
MSG_CONTENT = _("This file is not one SPPAS reads.")
MSG_SIZE = _("This file is beyond the size which is accepted.")
MSG_VOLUME = _("This file is beyond the volume which is accepted.")

# ---------------------------------------------------------------------------


class swappFileProvision:
    """Give an app the files it has to treat, and give back what it produced.

    It puts the tasks of a request in order and calls what does them: judging
    a name is the acceptance's, writing a copy is the deposit's, and what says
    which comes first is here. It is the only object of this service an app
    ever reaches, through the manager which holds it.

    """

    def __init__(self, workspace: swappWorkspaceFiles | None = None,
                 deposit: swappFilesDeposit | None = None,
                 chooser: swappFileChooser | None = None,
                 reachable: bool = True):
        """Create the provision of files.

        :param workspace: (swappWorkspaceFiles) The files of the workspace, None for a new one
        :param deposit: (swappFilesDeposit) The access to the deposit API, None for a new one where files are brought
        :param chooser: (swappFileChooser) What asks the person for files, None for a new one
        :param reachable: (bool) True when the person designates files which stand already
        :raises: sppasTypeError: One of the given objects is of a wrong type

        """
        if isinstance(reachable, bool) is False:
            raise sppasTypeError(reachable, "bool")
        if workspace is None:
            workspace = swappWorkspaceFiles()
        if isinstance(workspace, swappWorkspaceFiles) is False:
            raise sppasTypeError(workspace, "swappWorkspaceFiles")
        if chooser is None:
            chooser = swappFileChooser()
        if isinstance(chooser, swappFileChooser) is False:
            raise sppasTypeError(chooser, "swappFileChooser")

        self.__workspace = workspace
        self.__chooser = chooser
        self.__reachable = reachable
        self.__handing = swappAppExchange(workspace)

        # Nothing of the deposit API is built where the files stand already.
        self.__deposit = None
        self.__acceptance = None
        self.__delivery = None
        if reachable is False:
            if deposit is None:
                deposit = swappFilesDeposit()
            if isinstance(deposit, swappFilesDeposit) is False:
                raise sppasTypeError(deposit, "swappFilesDeposit")
            self.__deposit = deposit
            self.__acceptance = swappDepositAcceptance(deposit)
            self.__delivery = swappResultDelivery(deposit)

    # -----------------------------------------------------------------------

    def what_is_accepted(self) -> dict:
        """Return what may be sent, before anything is sent.

        :return: (dict) It depends on no file and on no deposit

        """
        return self.__acceptance.what_is_accepted()

    # -----------------------------------------------------------------------

    def accepts_deposit_folder(self, folder: str) -> bool:
        """Return True if the files can be put in a deposit folder an app gives.

        Where the files stand already, nothing is brought: no deposit folder
        is of any use, and the deposit API is not asked.

        :param folder: (str) Deposit folder the deposit API gave to the app
        :return: (bool) False when it is out of date, or when nothing is to be brought

        """
        if self.__deposit is None:
            return False

        return self.__deposit.is_in_duration(folder)

    # -----------------------------------------------------------------------

    def time_left(self, folder: str) -> float:
        """Return how long the files of a deposit folder stay, in seconds.

        Asking does not make them stay longer.

        :param folder: (str) Deposit folder the files stand in, empty if there is none
        :return: (float) Zero when there is no such folder, or when it has run out

        """
        if self.__deposit is None:
            return 0.

        return self.__deposit.time_left(folder)

    # -----------------------------------------------------------------------

    def container(self, parent: str, folder: str):
        """Return what the deposit API shows of the end of a deposit folder.

        :param parent: (str) Identifier of the node it is appended to
        :param folder: (str) Deposit folder the files stand in, empty if there is none
        :return: (TagNode)

        """
        return self.__deposit.container(parent, folder)

    # -----------------------------------------------------------------------

    def give_up(self, folder: str) -> list:
        """Take out of the workspace every file which stood in a deposit folder.

        The folder has run out: what it held was deleted, what an app produced
        there included.

        :param folder: (str) Deposit folder which has run out
        :return: (list of str) Names of the files, with their path

        """
        _gone = list()
        for _one in swappWorkspaceFiles.known_files(self.__workspace.workspace()):
            _filename = _one.get_id()
            if os.path.basename(os.path.dirname(_filename)) == folder:
                _gone.append(_filename)
        self.__workspace.remove(_gone)

        return _gone

    # -----------------------------------------------------------------------

    def feed(self, feeding: swappDataFiles, name: str, size: int) -> tuple:
        """Take a file into what is to be sent, and say why it is refused.

        The name, the size and the volume are judged on what is known of the
        file before anything travels.

        :param feeding: (swappDataFiles) The files fed so far
        :param name: (str) Name of the file, without any path
        :param size: (int) Size of the file, in bytes
        :raises: sppasTypeError: The given files are not a swappDataFiles
        :return: (tuple) Whether it is taken in, and why it is not

        """
        if isinstance(feeding, swappDataFiles) is False:
            raise sppasTypeError(feeding, "swappDataFiles")

        _accepted, _reason = self.__acceptance.accepts(name, feeding)
        if _accepted is False:
            return (False, _reason)
        if self.__acceptance.accepts_size(size) is False:
            return (False, MSG_SIZE)
        if self.__acceptance.accepts_volume(feeding.volume() + size) is False:
            return (False, MSG_VOLUME)

        feeding.feed(name, size)

        return (True, "")

    # -----------------------------------------------------------------------

    def take_back(self, feeding: swappDataFiles, name: str) -> int:
        """Take a file back out of what is to be sent.

        :param feeding: (swappDataFiles) The files fed so far
        :param name: (str) Name of the file to take back out
        :raises: sppasTypeError: The given files are not a swappDataFiles
        :return: (int) Volume of what is to be sent, in bytes

        """
        if isinstance(feeding, swappDataFiles) is False:
            raise sppasTypeError(feeding, "swappDataFiles")

        return feeding.take_back(name)

    # -----------------------------------------------------------------------

    def send(self, feeding: swappDataFiles, contents: dict) -> dict:
        """Write the files in a deposit folder, and make them known and checked.

        A deposit folder is asked for, the type of every file is read on its bytes,
        and what is refused is said with its reason. Nothing is written when
        no deposit folder is given.

        The contents travel in as many requests as there are files, so only
        the files whose bytes came with this one are written, and the deposit folder
        the deposit stands in is asked for once: the one the deposit already
        holds is kept, a second deposit folder being a second deposit.

        :param feeding: (swappDataFiles) The files fed so far
        :param contents: (dict) The bytes of the files which came, by name
        :raises: sppasTypeError: The given files are not a swappDataFiles
        :raises: OSError: The deposit folder cannot be written
        :return: (dict) The reason of every refused file, by name

        """
        if isinstance(feeding, swappDataFiles) is False:
            raise sppasTypeError(feeding, "swappDataFiles")

        _refused = dict()
        _folder = feeding.deposit_folder
        if len(_folder) == 0:
            _folder = self.__deposit.ask_for_deposit_folder()
        if len(_folder) == 0:
            _wait, _when = self.__deposit.when_there_will_be_room()
            _refused[""] = MSG_NO_DEPOSIT_FOLDER + " " + MSG_ROOM.format(math.ceil(_when / 60.))
            return _refused

        feeding.deposit_folder = _folder
        _written = list()
        for _one in feeding.files:
            if _one.name not in contents:
                continue
            _content = contents[_one.name]
            if self.__acceptance.accepts_content(_content) is False:
                _refused[_one.name] = MSG_CONTENT
            elif self.__deposit.put(_folder, _one.name, _content) is False:
                _refused[_one.name] = self.__deposit.why_not(_folder, _one.name, _content)
            else:
                _written.append(self.__deposit.path_of(_folder, _one.name))

        self.__workspace.make_known(_written)
        self.__workspace.check(_written)

        return _refused

    # -----------------------------------------------------------------------

    def ask_for_files(self) -> list:
        """Ask the person for files of the machine, and make them known.

        It is the way in of the files which stand already where SPPAS reads
        them: a path is asked for where they are, and the files join the
        workspace as they stand. A person who chooses nothing adds nothing.

        :raises: OSError: A chosen name cannot be read
        :return: (list of str) The files which were chosen, with their path

        """
        _chosen = self.__chooser.ask_for_files()
        if len(_chosen) > 0:
            self.make_known(_chosen)

        return _chosen

    # -----------------------------------------------------------------------

    def ask_for_one_file(self) -> list:
        """Ask the person for one file of the machine, and make it known.

        It is asked for as ask_for_files() asks for several.

        :raises: OSError: The chosen name cannot be read
        :return: (list of str) The file which was chosen, with its path, empty if none

        """
        _chosen = self.__chooser.ask_for_one_file()
        if len(_chosen) > 0:
            self.make_known(_chosen)

        return _chosen

    # -----------------------------------------------------------------------

    def why_no_file(self) -> str:
        """Return why no file was obtained, when there is something to say.

        :return: (str) Empty when the person simply chose none

        """
        return self.__chooser.why_nothing()

    # -----------------------------------------------------------------------

    def make_known(self, filenames: list) -> int:
        """Make files of the machine known to the workspace, and check them.

        It is the way in of the files which stand already where SPPAS reads
        them: nothing is copied, and nothing is asked of the deposit API.

        :param filenames: (list of str) Names of the files, with their path
        :raises: sppasTypeError: The given names are not a list
        :raises: OSError: A given name cannot be read
        :return: (int) Number of added files, roots and paths

        """
        _nb_added = self.__workspace.make_known(filenames)
        self.__workspace.check(filenames)

        return _nb_added

    # -----------------------------------------------------------------------

    def take_out(self, filenames: list, folder: str = "") -> int:
        """Take files out of the workspace, and out of the deposit folder they stand in.

        A file which was deposited has traveled: taking it back erases the
        copy which was made of it, so that what she takes back is gone from
        the deposit folder as it is gone from the list. A file which was only added
        has nothing in a deposit folder, and the deposit folder is left alone.

        :param filenames: (list of str) Names of the files, with their path
        :param folder: (str) Deposit folder the deposit stands in, empty if none
        :return: (int) Number of removed files, roots and paths

        """
        if len(folder) == 0:
            return self.__workspace.remove(filenames)

        _removed = 0
        for _name in filenames:
            _path = self.__deposit.path_of(folder, _name)
            if len(_path) == 0:
                # Nothing of it was deposited: it is only in the list.
                _removed += self.__workspace.remove([_name])
                continue
            _removed += self.__workspace.remove([_path])
            self.__deposit.remove(folder, _name)

        return _removed

    # -----------------------------------------------------------------------

    def works_on(self, workspace) -> None:
        """Set the workspace the files are known to.

        :param workspace: (sppasWorkspace) Workspace a request carried

        """
        self.__workspace.set_workspace(workspace)

    # -----------------------------------------------------------------------

    def workspace_name(self) -> str:
        """Return the name of the workspace the files are known to.

        :return: (str)

        """
        return self.__workspace.name()

    # -----------------------------------------------------------------------

    def has_workspace(self) -> bool:
        """Return whether a workspace holds the files to be treated.

        Nothing of this service reads it to tell the three cases apart: a
        workspace exists in all of them, one being composed when none is
        given, and the case is said by the app when it is entered.

        :return: (bool) False when it holds no file

        """
        return self.__workspace.exists()

    # -----------------------------------------------------------------------

    def workspace(self):
        """Return the workspace the files are known to.

        It is what a request carries back, so that the next one finds what
        the person designated. It is the workspace itself and not a copy of
        it: what an app receives is another thing, and handing is what makes
        it.

        :return: (sppasWorkspace)

        """
        return self.__workspace.workspace()

    # -----------------------------------------------------------------------

    def files_for_app(self):
        """Return a workspace with the files to be treated in it.

        A file which is still locked is held by nobody: the app which took it
        never said it had finished, and it is released before anything is
        handed. It is what makes an app stopping halfway harmless, and a
        release is why the state does not have to be watched.

        :return: (sppasWorkspace) Can hold no file at all

        """
        _still_locked = list()
        for _one in self.__workspace.locked_files():
            _still_locked.append(_one.get_id())
        if len(_still_locked) > 0:
            self.__workspace.release(_still_locked)

        return self.__handing.for_app()

    # -----------------------------------------------------------------------

    def lock(self, filenames: list) -> int:
        """Set as being treated the files an app takes.

        :param filenames: (list of str) Names of the files, with their path
        :raises: sppasTypeError: The given names are not a list
        :return: (int) Number of locked files

        """
        return self.__workspace.lock(filenames)

    # -----------------------------------------------------------------------

    def release(self, filenames: list) -> int:
        """Set to be treated again the files an app gives back.

        :param filenames: (list of str) Names of the files, with their path
        :raises: sppasTypeError: The given names are not a list
        :return: (int) Number of released files

        """
        return self.__workspace.release(filenames)

    # -----------------------------------------------------------------------

    def produced(self, workspace) -> dict:
        """Write what an app produced into the workspace, and check it.

        What is given back is grouped by the root the files stand under, which
        is what lets a person see which files were grouped together and what
        they produced. The grouping is the workspace's own work.

        What an app made nothing of, and the cause it states for it, is not
        read here: a deposit brings it with it, and it waits with the rest of
        the deposit.

        :param workspace: (sppasWorkspace) Workspace an app gives back
        :raises: sppasTypeError: The given workspace is not a sppasWorkspace
        :raises: OSError: A produced file cannot be read
        :return: (dict) Names of the produced files, with their path, by root

        """
        _produced = self.__handing.back_from_app(workspace)
        self.__workspace.write_produced(_produced)

        return self.__workspace.roots_of(_produced)

    # -----------------------------------------------------------------------

    def finished(self, filenames: list | None = None) -> int:
        """Release the files an app still holds, and give the copy back.

        The app has finished, so it holds nothing any more and what it
        produced is in the copy: it is the moment the copy is reported on the
        workspace of the machine, and the only one. Where the files had to be
        brought there is no such workspace and nothing is reported: what the
        request carries is the whole of it. PF13

        :param filenames: (list of str) Names the app still holds, None for every locked file
        :raises: OSError: A file of the copy cannot be read
        :return: (int) Number of released files

        """
        if filenames is None:
            filenames = list()
            for _one in self.__workspace.locked_files():
                filenames.append(_one.get_id())

        _nb_released = self.__workspace.release(filenames)
        if self.__reachable is True:
            self.__workspace.give_back()

        return _nb_released

    # -----------------------------------------------------------------------

    def address_of(self, folder: str, name: str) -> str:
        """Return the address a produced file is reached at.

        :param folder: (str) Deposit folder the file stands in
        :param name: (str) Name of the file
        :return: (str) Empty when the file is reached at no address

        """
        return self.__delivery.address_of(folder, name)

    # -----------------------------------------------------------------------

    def address_of_all(self, folder: str, filenames: list) -> str:
        """Return the address of one archive holding the given files.

        A batch of ten files is got back in one gesture and not in ten. The
        archive is written where the files stand, so it is one file of the
        deposit like any other: it is reached by an address of the same kind
        and it perishes with the deposit which holds it.

        :param folder: (str) Deposit folder the files stand in
        :param filenames: (list of str) Names of the files, with their path
        :return: (str) Empty when no archive could be made

        """
        if self.__deposit is None or len(folder) == 0 or len(filenames) == 0:
            return ""

        _archive = io.BytesIO()
        _written = 0
        with zipfile.ZipFile(_archive, "w", zipfile.ZIP_DEFLATED) as _zip:
            for _filename in filenames:
                if os.path.isfile(_filename) is False:
                    continue
                _zip.write(_filename, os.path.basename(_filename))
                _written += 1

        if _written == 0:
            return ""

        _name = MSG_ARCHIVE_NAME
        self.__deposit.remove(folder, _name)
        if self.__deposit.put(folder, _name, _archive.getvalue()) is False:
            return ""

        return self.__delivery.address_of(folder, _name)

    # -----------------------------------------------------------------------

    def serve(self, address: str) -> bytes:
        """Return the bytes an address names.

        :param address: (str) Address to be served
        :return: (bytes) Empty when there is nothing to give

        """
        return self.__delivery.serve(address)
