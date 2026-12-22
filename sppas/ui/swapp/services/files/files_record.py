"""
:filename: sppas.ui.swapp.services.files.files_record.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The data one request carries, and what a page carries back.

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

from sppas.core.coreutils import sppasTypeError
from sppas.src.wkps import sppasWorkspace
from sppas.src.wkps.wio import sppasWJSON

from .files_feeding import swappDataFeeding

# ---------------------------------------------------------------------------

TASK_DESIGNATE = "designate"
TASK_TAKE_BACK = "take_back"
TASK_TAKE_BACK_ALL = "take_back_all"
TASK_SEND = "send"
TASK_READY = "ready"
TASK_PRODUCED = "produced"
TASK_FINISHED = "finished"
TASK_ONE_FILE = "one_file"
TASK_GIVE_UP = "give_up"

TASKS = (TASK_DESIGNATE, TASK_TAKE_BACK, TASK_TAKE_BACK_ALL, TASK_SEND, TASK_READY, TASK_PRODUCED, TASK_FINISHED,
         TASK_ONE_FILE, TASK_GIVE_UP)

# ---------------------------------------------------------------------------


class swappFilesRecord:
    """Convenient class to hold the data of one request.

    It holds the task the request asks for, the workspace the files are known
    to, the files fed so far -- a name and a size each, where they have to be
    brought and are nowhere yet -- and what is to be shown. The two first are serialized into
    strings a page carries and sends back; the third is not, being decided by
    the request which shows it. The files are written as JSON: a name holds any
    character but a separator of paths, and no character is safe to cut on.

    """

    def __init__(self):
        """Create a record with nothing in it."""
        self.__task = ""
        self.__fed = list()
        self.__workspace = None
        self.__reachable = True
        self.__has_workspace = False
        self.__single_file = False
        self.__deposit_folder = ""
        self.__deposited = list()
        self.__treated = list()
        self.__produced = list()
        self.__lost = list()
        self.__to_be_shown = dict()

    # -----------------------------------------------------------------------

    def reset(self) -> None:
        """Set every entry of the record back to its default value."""
        self.__task = ""
        self.__fed = list()
        self.__workspace = None
        self.__reachable = True
        self.__has_workspace = False
        self.__single_file = False
        self.__deposit_folder = ""
        self.__deposited = list()
        self.__treated = list()
        self.__produced = list()
        self.__lost = list()
        self.__to_be_shown = dict()

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return the task and the fed files as strings.

        The task is not in it, and what is to be shown is not either: the
        task is what the control the person pressed says, and what is shown
        is decided by the request which shows it.

        :return: (dict) One entry per name, each of them a string

        """
        _fed = list()
        for _name, _size in self.__fed:
            _fed.append([_name, _size])

        _data = dict()
        _data["reachable"] = str(self.__reachable)
        _data["has_workspace"] = str(self.__has_workspace)
        _data["single_file"] = str(self.__single_file)
        _data["deposit_folder"] = self.__deposit_folder
        _data["fed"] = json.dumps(_fed)
        _data["deposited"] = json.dumps(self.__deposited)
        _data["treated"] = json.dumps(self.__treated)
        # Not under the name of the task "produced": a page carrying it would
        # be taken for asking that task.
        _data["produced_files"] = json.dumps(self.__produced)
        _data["lost"] = json.dumps(self.__lost)
        if self.__workspace is not None:
            _wjson = sppasWJSON()
            _wjson.set(self.__workspace)
            _data["workspace"] = json.dumps(_wjson.serialize())

        return _data

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Fill in the record with what a page sent.

        An entry which is absent keeps its default value, and an entry which
        cannot be read is left out rather than guessed.

        :param data: (dict) What a page sent
        :raises: sppasTypeError: The given data is not a dictionary

        """
        if isinstance(data, dict) is False:
            raise sppasTypeError(data, "dict")

        self.reset()
        if "task" in data:
            self.set_task(data["task"])
        if "reachable" in data:
            self.set_reachable(str(data["reachable"]) == "True")
        if "has_workspace" in data:
            self.set_has_workspace(str(data["has_workspace"]) == "True")
        if "single_file" in data:
            self.set_single_file(str(data["single_file"]) == "True")
        if "deposit_folder" in data:
            self.set_deposit_folder(data["deposit_folder"])

        for _one in swappFilesRecord.__fed_entry(data):
            try:
                self.feed(_one[0], _one[1])
            except (TypeError, ValueError):
                pass

        self.__workspace = swappFilesRecord.__workspace_entry(data)
        self.__deposited = swappFilesRecord.__names_entry(data, "deposited")
        self.__treated = swappFilesRecord.__treated_entry(data)
        self.__produced = swappFilesRecord.__names_entry(data, "produced_files")
        self.__lost = swappFilesRecord.__names_entry(data, "lost")

    # -----------------------------------------------------------------------

    def feed(self, name: str, size: int | float) -> None:
        """Add a fed file to the record.

        :param name: (str) Name of the file, without any path
        :param size: (int|float) Size of the file, in bytes, a whole number
        :raises: sppasTypeError: The name or the size is of a wrong type
        :raises: sppasValueError: The name is empty or is a path, or the size is not whole
        :raises: NegativeValueError: The size is negative

        """
        self.__fed.append((swappDataFeeding.validate_name(name),
                           swappDataFeeding.validate_size(size)))

    # -----------------------------------------------------------------------

    def get_workspace(self):
        """Return the workspace the files are known to.

        :return: (sppasWorkspace) None when the page carried none

        """
        return self.__workspace

    # -----------------------------------------------------------------------

    def set_workspace(self, workspace) -> None:
        """Set the workspace the files are known to.

        :param workspace: (sppasWorkspace) Workspace to be carried, or None
        :raises: sppasTypeError: The given workspace is not a sppasWorkspace

        """
        if workspace is not None and isinstance(workspace, sppasWorkspace) is False:
            raise sppasTypeError(workspace, "sppasWorkspace")

        self.__workspace = workspace

    # -----------------------------------------------------------------------

    def get_reachable(self) -> bool:
        """Return whether the files stand already where SPPAS reads them.

        :return: (bool) False when they have to be brought

        """
        return self.__reachable

    # -----------------------------------------------------------------------

    def set_reachable(self, reachable: bool) -> None:
        """Set whether the files stand already where SPPAS reads them.

        It is said by the interface the person gives through -- a path or a
        content -- and never read from anything else.

        :param reachable: (bool) True when the files stand already
        :raises: sppasTypeError: The given value is not a boolean

        """
        if isinstance(reachable, bool) is False:
            raise sppasTypeError(reachable, "bool")

        self.__reachable = reachable

    # -----------------------------------------------------------------------

    def get_has_workspace(self) -> bool:
        """Return whether a workspace holds the files to be treated.

        :return: (bool) False when there is none to use

        """
        return self.__has_workspace

    # -----------------------------------------------------------------------

    def set_has_workspace(self, has_workspace: bool) -> None:
        """Set whether a workspace holds the files to be treated.

        It is said by what reads the workspaces, and never by what shows
        them: a view which looked at a list to tell the two cases apart
        would be a view which decides.

        :param has_workspace: (bool) True when a workspace is there to be used
        :raises: sppasTypeError: The given value is not a boolean

        """
        if isinstance(has_workspace, bool) is False:
            raise sppasTypeError(has_workspace, "bool")

        self.__has_workspace = has_workspace

    # -----------------------------------------------------------------------

    def get_single_file(self) -> bool:
        """Return whether an app asked for one file.

        :return: (bool) False when files are composed, then sent

        """
        return self.__single_file

    # -----------------------------------------------------------------------

    def set_single_file(self, single_file: bool) -> None:
        """Set whether an app asked for one file.

        :param single_file: (bool) True when an app asked for one file
        :raises: sppasTypeError: The given value is not a boolean

        """
        if isinstance(single_file, bool) is False:
            raise sppasTypeError(single_file, "bool")

        self.__single_file = single_file

    # -----------------------------------------------------------------------

    def get_deposit_folder(self) -> str:
        """Return the deposit folder the deposit API gave for what is sent.

        The contents travel in as many requests as there are files, so the
        deposit folder a deposit stands in is asked for once and carried from one
        request to the next: a second deposit folder would be a second deposit.

        :return: (str) Empty as long as no deposit folder was asked for

        """
        return self.__deposit_folder

    # -----------------------------------------------------------------------

    def set_deposit_folder(self, folder: str) -> None:
        """Set the deposit folder the deposit API gave for what is sent.

        :param folder: (str) Deposit folder of the deposit, as that API gave it
        :raises: sppasTypeError: The given deposit folder is not a string

        """
        if isinstance(folder, str) is False:
            raise sppasTypeError(folder, "str")

        self.__deposit_folder = folder.strip()

    # -----------------------------------------------------------------------

    def get_task(self) -> str:
        """Return the task the request asks for.

        :return: (str) Empty if the request asks for none

        """
        return self.__task

    # -----------------------------------------------------------------------

    def set_task(self, task: str) -> None:
        """Set the task the request asks for.

        :param task: (str) Name of the task
        :raises: sppasTypeError: The given task is not a string

        """
        if isinstance(task, str) is False:
            raise sppasTypeError(task, "str")

        self.__task = task.strip()

    # -----------------------------------------------------------------------

    def get_fed(self) -> list:
        """Return the fed files, in the order they were added.

        :return: (list of tuple) A name and a size each, can be empty

        """
        return self.__fed

    # -----------------------------------------------------------------------

    def set_fed(self, fed: list) -> None:
        """Set the fed files.

        :param fed: (list of tuple) A name and a size each
        :raises: sppasTypeError: The given files are not a list of two-value tuples
        :raises: sppasValueError: A name is empty or is a path, or a size is not whole
        :raises: NegativeValueError: A size is negative

        """
        if isinstance(fed, (list, tuple)) is False:
            raise sppasTypeError(fed, "list")

        self.__fed = list()
        for _one in fed:
            if isinstance(_one, (list, tuple)) is False or len(_one) != 2:
                raise sppasTypeError(_one, "tuple of a name and a size")
            self.feed(_one[0], _one[1])

    # -----------------------------------------------------------------------

    def get_deposited(self) -> list:
        """Return the names of the files which were sent (list of str).

        A file she designated is added: it carries a name and a size, and
        nothing of it has traveled. It is deposited once the deposit it
        belongs to was sent. What is added is what sending sends, and what
        is deposited is what an app is given.

        """
        return self.__deposited

    # -----------------------------------------------------------------------

    def set_deposited(self, names: list) -> None:
        """Set the names of the files which were sent.

        :param names: (list of str) Names of the files
        :raises: sppasTypeError: The given names are not a list

        """
        if isinstance(names, list) is False:
            raise sppasTypeError(names, "list")
        self.__deposited = list()
        for _name in names:
            self.__deposited.append(str(_name))

    # -----------------------------------------------------------------------

    def get_treated(self) -> list:
        """Return the names of the files an app treated (list of str)."""
        return self.__treated

    # -----------------------------------------------------------------------

    def set_treated(self, names: list) -> None:
        """Set the names of the files an app treated.

        :param names: (list of str) Names of the files, with their path
        :raises: sppasTypeError: The given names are not a list

        """
        if isinstance(names, list) is False:
            raise sppasTypeError(names, "list")
        self.__treated = list()
        for _name in names:
            self.__treated.append(str(_name))

    # -----------------------------------------------------------------------

    def get_produced(self) -> list:
        """Return the names of the files an app produced (list of str)."""
        return self.__produced

    # -----------------------------------------------------------------------

    def set_produced(self, names: list) -> None:
        """Set the names of the files an app produced.

        :param names: (list of str) Names of the files, with their path
        :raises: sppasTypeError: The given names are not a list

        """
        if isinstance(names, list) is False:
            raise sppasTypeError(names, "list")
        self.__produced = list()
        for _name in names:
            self.__produced.append(str(_name))

    # -----------------------------------------------------------------------

    def get_lost(self) -> list:
        """Return the names of the files which are no longer reachable (list of str).

        They were deposited, and their deposit folder has run out. They are not
        in the fed ones: they are not to be sent, and count in no volume.

        """
        return self.__lost

    # -----------------------------------------------------------------------

    def set_lost(self, names: list) -> None:
        """Set the names of the files which are no longer reachable.

        :param names: (list of str) Names of the files, without any path
        :raises: sppasTypeError: The given names are not a list

        """
        if isinstance(names, list) is False:
            raise sppasTypeError(names, "list")
        self.__lost = list()
        for _name in names:
            self.__lost.append(str(_name))

    # -----------------------------------------------------------------------

    def get_to_be_shown(self) -> dict:
        """Return what is to be shown.

        :return: (dict) Empty if nothing is to be shown

        """
        return self.__to_be_shown

    # -----------------------------------------------------------------------

    def set_to_be_shown(self, to_be_shown: dict) -> None:
        """Set what is to be shown.

        :param to_be_shown: (dict) What a view is to show
        :raises: sppasTypeError: The given value is not a dictionary

        """
        if isinstance(to_be_shown, dict) is False:
            raise sppasTypeError(to_be_shown, "dict")

        self.__to_be_shown = to_be_shown

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __workspace_entry(data: dict):
        """Return the workspace a page sent.

        It is read by the domain of the workspaces, which wrote it: what is
        not a workspace it can read gives none, and nothing is guessed.

        :param data: (dict) What a page sent
        :return: (sppasWorkspace) None if the entry is absent or unreadable

        """
        if isinstance(data.get("workspace"), str) is False:
            return None

        try:
            _read = json.loads(data["workspace"])
            _wjson = sppasWJSON()
            _wjson.parse(_read)
        except Exception:
            return None

        return _wjson

    # -----------------------------------------------------------------------

    @staticmethod
    def __treated_entry(data: dict) -> list:
        """Return the names of the treated files a page sent.

        :param data: (dict) What a page sent
        :return: (list of str) Empty if the entry is absent or unreadable

        """
        return swappFilesRecord.__names_entry(data, "treated")

    # -----------------------------------------------------------------------

    @staticmethod
    def __names_entry(data: dict, key: str) -> list:
        """Return the names a page sent under the given key.

        :param data: (dict) What a page sent
        :param key: (str) The entry holding a list of names
        :return: (list of str) Empty if the entry is absent or unreadable

        """
        if isinstance(data.get(key), str) is False:
            return list()
        try:
            _read = json.loads(data[key])
        except ValueError:
            return list()
        if isinstance(_read, list) is False:
            return list()
        _names = list()
        for _one in _read:
            if isinstance(_one, str) is True:
                _names.append(_one)
        return _names

    # -----------------------------------------------------------------------

    @staticmethod
    def __fed_entry(data: dict) -> list:
        """Return the fed files a page sent, as pairs of two values.

        :param data: (dict) What a page sent
        :return: (list of list) Empty if the entry is absent or unreadable

        """
        if isinstance(data.get("fed"), str) is False:
            return list()

        try:
            _read = json.loads(data["fed"])
        except ValueError:
            return list()

        if isinstance(_read, list) is False:
            return list()

        _fed = list()
        for _one in _read:
            if isinstance(_one, list) is True and len(_one) == 2:
                _fed.append(_one)

        return _fed

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    task = property(get_task, set_task)
    reachable = property(get_reachable, set_reachable)
    has_workspace = property(get_has_workspace, set_has_workspace)
    single_file = property(get_single_file, set_single_file)
    deposit_folder = property(get_deposit_folder, set_deposit_folder)
    fed = property(get_fed, set_fed)
    workspace = property(get_workspace, set_workspace)
    deposited = property(get_deposited, set_deposited)
    treated = property(get_treated, set_treated)
    produced = property(get_produced, set_produced)
    lost = property(get_lost, set_lost)
    to_be_shown = property(get_to_be_shown, set_to_be_shown)
