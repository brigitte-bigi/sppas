"""
:filename: sppas.ui.swapp.services.files.files_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What reads the task of a request and answers it.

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

import base64
import logging
import os

from sppas.core.coreutils import sppasTypeError
from sppas.ui import _

from ...swapp_core.swappsg import swapp_settings

from .files_provision import swappFileProvision
from .files_record import swappFilesRecord
from .files_record import TASK_DESIGNATE
from .files_record import TASK_FINISHED
from .files_record import TASK_ONE_FILE
from .files_record import TASK_SEND
from .files_record import TASK_TAKE_BACK
from .files_record import TASK_TAKE_BACK_ALL
from .files_record import TASKS
from .files_feeding import swappDataFiles
from .files_view import MSG_ONE_EXPECTED
from .files_view import swappDepositView
from .files_workspace import swappWorkspaceFiles

# ---------------------------------------------------------------------------

MSG_FAILED = _("What you asked could not be done. Nothing has changed.")
MSG_NOT_READ = _("The file could not be read. Choose it again, or choose another one.")
MSG_NO_FILE = _("No file was obtained.")
MSG_ACCEPTED_HERE = _("{:d} of {:d} bytes accepted here. Up to {:d} bytes per file.")
MSG_ON_SERVER = _("Files on the server: {:d}.")

# ---------------------------------------------------------------------------


class swappFilesController:
    """Read the task a request carries, and answer it.

    It is called once per request: the record is rebuilt from what the page
    transmitted, one task is done, and what is to be shown is put in the
    record. Nothing is held after the request has been answered, and nothing
    is raised: what goes wrong is put in the record and written where whoever
    runs the machine reads it.

    """

    def __init__(self, model: swappFileProvision, deposit_view: swappDepositView,
                 reachable: bool = True, has_workspace: bool = False):
        """Create the controller with what it is given.

        It assembles nothing: the manager builds the model and the view, and
        hands them over.

        The case is assigned here, when an app is entered, and the record
        carries it from one request to the next. It is not read again: a
        workspace exists in the three cases -- one is composed when none is
        given -- so nothing of what it holds tells them apart.

        :param model: (swappFileProvision) The provision of files
        :param deposit_view: (swappDepositView) The container of what is fed
        :param reachable: (bool) True when the person designates files which stand already
        :param has_workspace: (bool) True when the app was given a workspace which is declared
        :raises: sppasTypeError: One of the given objects is of a wrong type

        """
        if isinstance(model, swappFileProvision) is False:
            raise sppasTypeError(model, "swappFileProvision")
        if isinstance(deposit_view, swappDepositView) is False:
            raise sppasTypeError(deposit_view, "swappDepositView")

        if isinstance(reachable, bool) is False:
            raise sppasTypeError(reachable, "bool")
        if isinstance(has_workspace, bool) is False:
            raise sppasTypeError(has_workspace, "bool")

        self.__model = model
        self.__deposit_view = deposit_view
        self.__reachable = reachable
        self.__has_workspace = has_workspace
        self.__no_window = ""
        self.__why_no_file = ""
        self.__record = swappFilesRecord()
        self.__record.reachable = reachable
        self.__record.has_workspace = has_workspace
        # The copy the app was entered with, as a page transmits it: a page
        # which transmits none works on it, and never on what a request
        # before left.
        _entered = swappFilesRecord()
        _entered.workspace = model.workspace()
        self.__entered = _entered.serialize()["workspace"]

    # -----------------------------------------------------------------------

    def say(self, message: str) -> None:
        """Have the page say, at every request, why the files are brought.

        An app which asks for one file is given it too: see why_no_file().

        :param message: (str) What is to be said to the person

        """
        self.__no_window = message

    # -----------------------------------------------------------------------

    def why_no_file(self) -> str:
        """Return why the request handled last obtained no file, when an app asked for one.

        :return: (str) Empty when there is nothing to say

        """
        return self.__why_no_file

    # -----------------------------------------------------------------------

    @staticmethod
    def is_a_task(data: dict) -> bool:
        """Return True if the given data carries a task of this service.

        :param data: (dict) What a page sent
        :return: (bool)

        """
        return swappFilesController.task_of(data) in TASKS

    # -----------------------------------------------------------------------

    @staticmethod
    def task_of(data: dict) -> str:
        """Return the task the given data carries.

        The control the person pressed carries it: a button is named after
        its task, and what it holds is what that task needs -- the file to
        be taken back, or nothing. A caller which asks without a page says
        it under the name of a task.

        :param data: (dict) What a page sent
        :return: (str) Empty when no task of this service is carried

        """
        if isinstance(data, dict) is False:
            return ""

        for _task in TASKS:
            if _task in data:
                return _task

        _said = data.get("task", "")
        if _said in TASKS:
            return _said

        return ""

    # -----------------------------------------------------------------------

    def handle(self, data: dict) -> None:
        """Rebuild the record from what a page sent, and do the task it asks.

        A page transmits the whole of the record at every request, and the
        record is rebuilt from it: nothing is held between two requests. A
        page which transmits none is a first request, and the copy is the one
        the app was entered with.

        An app also speaks to this service in the request it answers, without
        sending anything of the page: it says it has finished. What it did not
        send is then what the page transmitted in that request.

        :param data: (dict) What a page sent, or what an app says

        """
        if isinstance(data, dict) is False:
            data = dict()
        # The record a page transmits always says whether the files are
        # reachable: an app which speaks says a task, and nothing of it.
        _from_page = ("task" in data) is False or ("reachable" in data) is True

        self.__why_no_file = ""
        _transmitted = self.__record
        self.__record = swappFilesRecord()
        self.__record.parse(data)
        self.__record.reachable = self.__reachable
        self.__record.has_workspace = self.__has_workspace

        if _from_page is True:
            if self.__record.workspace is None:
                _entered = swappFilesRecord()
                _entered.parse({"workspace": self.__entered})
                self.__record.workspace = _entered.workspace
            self.__model.works_on(self.__record.workspace)
            try:
                self.__give_up_when_out_of_date()
            except OSError as e:
                logging.error(e)
                self.__to_be_shown("failed", MSG_FAILED)
        else:
            self.__record.single_file = _transmitted.single_file
            self.__record.deposit_folder = _transmitted.deposit_folder
            self.__record.fed = list(_transmitted.fed)
            self.__record.deposited = list(_transmitted.deposited)
            self.__record.treated = list(_transmitted.treated)
            self.__record.produced = list(_transmitted.produced)
            self.__record.lost = list(_transmitted.lost)

        _task = swappFilesController.task_of(data)
        if _task not in TASKS:
            self.__record.workspace = self.__model.workspace()
            return

        self.__record.task = _task

        try:
            self.__do(_task, data)
        except Exception as e:
            logging.error(e)
            if _task != TASK_ONE_FILE:
                self.__to_be_shown("failed", MSG_FAILED)
            elif self.__reachable is True:
                self.__why_no_file = MSG_NOT_READ
            else:
                self.__to_be_shown("failed", MSG_NOT_READ)

        self.__record.workspace = self.__model.workspace()

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build its tree.

        A request which asked for no task of this service is a first request,
        and what it shows is the state: the workspace the files are known to,
        as it stands now, and where each file stands.

        """
        if self.__record.workspace is None:
            self.__record.workspace = self.__model.workspace()
        if self.__record.has_workspace is True:
            self.__to_be_shown("workspace_name", self.__model.workspace_name())
        if self.__reachable is False:
            self.__to_be_shown("on_server", MSG_ON_SERVER.format(len(self.__record.deposited)))
        if len(self.__no_window) > 0:
            self.__to_be_shown("no_window", self.__no_window)

        self.__deposit_view.populate_tree_content(self.__record)
        self.__append_end_of_deposit(self.__deposit_view.node)

    # -----------------------------------------------------------------------

    def carried(self, parent: str):
        """Return the hidden fields which carry the record, for a page which does not show the container.

        What shows the end of the deposit folder stands with them.

        :param parent: (str) Identifier of the node they are appended to
        :return: (TagNode)

        """
        _node = self.__deposit_view.carried(parent, self.__record)
        self.__append_end_of_deposit(_node)

        return _node

    # -----------------------------------------------------------------------

    def time_left(self) -> float:
        """Return how long the files of the person stay on the server, in seconds.

        :return: (float) Zero when there is no deposit folder, or when it has run out

        """
        return self.__model.time_left(self.__record.deposit_folder)

    # -----------------------------------------------------------------------

    def start_over(self) -> None:
        """Show the deposit again, with a new workspace holding no file.

        The workspace the files were known to is left as it is: a new one is
        worked on.

        """
        self.__model.works_on(swappWorkspaceFiles.make_workspace())
        self.__record = swappFilesRecord()
        self.__record.reachable = self.__reachable
        self.__record.has_workspace = self.__has_workspace
        self.__record.workspace = self.__model.workspace()

    # -----------------------------------------------------------------------

    def set_deposit_folder(self, folder: str) -> None:
        """Set the deposit folder what the person sends is put in.

        The record carries it, as it carries one which was asked for when the
        files were sent. One which is out of date is not set.

        :param folder: (str) Deposit folder the deposit API gave to the app
        :raises: sppasTypeError: The given deposit folder is not a string

        """
        if isinstance(folder, str) is False:
            raise sppasTypeError(folder, "str")

        if self.__model.accepts_deposit_folder(folder) is True:
            self.__record.deposit_folder = folder

    # -----------------------------------------------------------------------

    def treated(self, filenames: list) -> None:
        """Say these files were treated by an app: they stand so from now on.

        :param filenames: (list of str) Names of the files, with their path

        """
        _treated = list(self.__record.treated)
        for _name in filenames:
            if _name not in _treated:
                _treated.append(_name)
        self.__record.treated = _treated

    # -----------------------------------------------------------------------

    def produced(self, filenames: list) -> None:
        """Say these files were produced by an app: they are not of the files she gave.

        :param filenames: (list of str) Names of the files, with their path

        """
        _produced = list(self.__record.produced)
        for _name in filenames:
            if _name not in _produced:
                _produced.append(_name)
        self.__record.produced = _produced

    # -----------------------------------------------------------------------

    def get_record(self) -> swappFilesRecord:
        """Return what the request holds.

        :return: (swappFilesRecord)

        """
        return self.__record

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_end_of_deposit(self, node) -> None:
        """Append to a node what the deposit API shows of the end of the deposit folder.

        Where the files stand already there is no deposit, and nothing is
        appended.

        :param node: (TagNode)

        """
        if self.__reachable is False:
            node.append_child(self.__model.container(node.identifier, self.__record.deposit_folder))

    # -----------------------------------------------------------------------

    def __give_up_when_out_of_date(self) -> None:
        """Give up the deposit folder the page transmitted, when it has run out.

        What was deposited is lost: it is no longer in what is fed, nor in the
        workspace, and neither is what an app produced with it. What was only
        added is left as it was. The next sending asks for another folder.

        """
        _folder = self.__record.deposit_folder
        if self.__reachable is True or len(_folder) == 0 or self.__model.time_left(_folder) > 0.:
            return

        _gone = self.__model.give_up(_folder)
        _lost = list(self.__record.lost)
        _fed = list()
        for _name, _size in self.__record.fed:
            if _name in self.__record.deposited:
                _lost.append(_name)
            else:
                _fed.append((_name, _size))

        self.__record.fed = _fed
        self.__record.lost = _lost
        self.__record.deposited = list()
        self.__record.treated = swappFilesController.__without(self.__record.treated, _gone)
        self.__record.produced = swappFilesController.__without(self.__record.produced, _gone)
        self.__record.deposit_folder = ""

    # -----------------------------------------------------------------------

    @staticmethod
    def __without(names: list, removed: list) -> list:
        """Return the given names, but the removed ones.

        :param names: (list of str)
        :param removed: (list of str)
        :return: (list of str) In the order they were given

        """
        _names = list()
        for _name in names:
            if (_name in removed) is False:
                _names.append(_name)

        return _names

    # -----------------------------------------------------------------------

    def __do(self, task: str, data: dict) -> None:
        """Do the given task, and put in the record what is to be shown.

        :param task: (str) Task the request carries
        :param data: (dict) What a page sent

        """
        if task == TASK_DESIGNATE:
            self.__designate(data)

        elif task == TASK_TAKE_BACK:
            self.__take_back(data)

        elif task == TASK_TAKE_BACK_ALL:
            self.__take_back_all()

        elif task == TASK_SEND:
            self.__send(data)

        elif task == TASK_FINISHED:
            self.__model.finished()

        elif task == TASK_ONE_FILE:
            self.__take_one_file(data)

        if self.__reachable is False:
            self.__to_be_shown("accepted", self.__accepted())

    # -----------------------------------------------------------------------

    def __designate(self, data: dict) -> None:
        """Take a file into what is to be sent, and say what is refused.

        :param data: (dict) What a page sent

        """
        _path = data.get(TASK_DESIGNATE, "")
        if isinstance(_path, str) is False:
            _path = ""
        if len(_path) == 0:
            _path = data.get("path", "")
        if len(_path) > 0:
            self.__model.make_known([_path])
            return

        if self.__record.reachable is True:
            if len(self.__model.ask_for_files()) == 0:
                _why = self.__model.why_no_file()
                if len(_why) > 0:
                    self.__to_be_shown("failed", _why)
            return

        _name = data.get("name", "")
        _size = data.get("size", 0)
        _feeding = self.__feeding()
        _accepted, _reason = self.__model.feed(_feeding, _name, int(_size))
        if _accepted is False:
            self.__refused(_name, _reason)
            return

        # A file which was lost is given again: it is added, as the first time.
        self.__record.feed(_name, int(_size))
        self.__record.lost = swappFilesController.__without(self.__record.lost, [_name])

    # -----------------------------------------------------------------------

    def __take_one_file(self, data: dict) -> None:
        """Take the one file an app asks for, in place of the one given before.

        Where the files stand already, the file chooser is opened at once, for
        one file. Where they have to be brought, the app asks, and the page
        shows the control which chooses the file; the request which carries
        its content takes it in, writes it in a deposit folder, and makes it known and
        checked. A file which is refused is not left in what is to be sent.
        An app given a declared workspace never asks for one file.

        Why no file came is for the app: the container is not in its page
        when the file chooser is opened.

        :param data: (dict) What a page sent, or what an app says

        """
        if self.__record.has_workspace is True:
            return

        self.__record.single_file = True
        for _given in self.__given_names():
            self.__take_back({TASK_TAKE_BACK: _given})

        if self.__reachable is True:
            if len(self.__model.ask_for_one_file()) == 0:
                self.__why_no_file = self.__model.why_no_file()
            return

        # An app which asks says the task, and nothing of the record.
        if ("reachable" in data) is False:
            self.__why_no_file = self.__no_window
            return

        _contents = swappFilesController.__contents_of(data)
        if len(_contents) != 1:
            self.__to_be_shown("failed", MSG_ONE_EXPECTED)
            return

        self.__record.lost = list()
        self.__designate(data)
        self.__send(data)
        if len(self.__record.deposited) == 0:
            self.__record.fed = list()

    # -----------------------------------------------------------------------

    def __given_names(self) -> list:
        """Return the names of the files she gave, those an app treated included.

        Where the files stand already, what she gave is read in the workspace,
        but what an app produced; where they have to be brought, it is what
        was fed.

        :return: (list of str) With their path where the files stand already

        """
        _names = list()
        if self.__reachable is True:
            for _one in swappWorkspaceFiles.known_files(self.__model.workspace()):
                _name = _one.get_id()
                if (_name in self.__record.produced) is False:
                    _names.append(_name)
        else:
            for _name, _size in self.__record.fed:
                _names.append(_name)

        return _names

    # -----------------------------------------------------------------------

    def __take_back(self, data: dict) -> None:
        """Take a file back out of what is to be sent.

        :param data: (dict) What a page sent

        """
        _name = data.get(TASK_TAKE_BACK, "")
        if isinstance(_name, str) is False or len(_name) == 0:
            _name = data.get("name", "")
        if len(_name) == 0:
            return

        self.__model.take_out([_name], self.__record.deposit_folder)

        _fed = list()
        for _one_name, _one_size in self.__record.fed:
            if _one_name != _name:
                _fed.append((_one_name, _one_size))

        self.__record.fed = _fed

        # It is no longer deposited: the copy is gone with it, and giving
        # the same file again gives it added, as the first time.
        _deposited = list()
        for _one_name in self.__record.deposited:
            if _one_name != _name:
                _deposited.append(_one_name)

        self.__record.deposited = _deposited
        self.__record.lost = swappFilesController.__without(self.__record.lost, [_name])

    # -----------------------------------------------------------------------

    def __take_back_all(self) -> None:
        """Take back every file she gave which can be, each one as one at a time.

        A file an app treated cannot be taken back: it stays. One which was
        lost can be, whether an app had treated it or not.

        """
        self.__record.lost = list()
        _treated = list()
        for _filename in self.__record.treated:
            if self.__reachable is True:
                _treated.append(_filename)
            else:
                _treated.append(os.path.basename(_filename))

        for _name in self.__given_names():
            if (_name in _treated) is False:
                self.__take_back({TASK_TAKE_BACK: _name})

    # -----------------------------------------------------------------------

    def __send(self, data: dict) -> None:
        """Write what came in a deposit folder, and make it known and checked.

        The contents travel one file per request, each of them carrying the
        record: what is written is what came with this request, and the deposit folder
        the deposit stands in is carried back for the next one.

        :param data: (dict) What a page sent, holding the bytes of one file

        """
        _contents = swappFilesController.__contents_of(data)
        _feeding = self.__feeding()
        _feeding.deposit_folder = self.__record.deposit_folder

        _refused = self.__model.send(_feeding, _contents)
        self.__record.deposit_folder = _feeding.deposit_folder
        for _name in _refused:
            if len(_name) == 0:
                self.__to_be_shown("no_deposit_folder", _refused[_name])
            else:
                self.__refused(_name, _refused[_name])

        # With no deposit folder, nothing was written: nothing is deposited.
        if "" in _refused:
            return

        # What traveled is deposited, and is no longer what sending sends.
        # What was refused stays as it was: it is said, and the person takes
        # it back when she has read why. What is not fed -- a file taken back
        # before it was sent -- was not written, and is not deposited.
        _fed = list()
        for _one_name, _one_size in self.__record.fed:
            _fed.append(_one_name)
        _deposited = list(self.__record.deposited)
        for _name in _contents:
            if _name in _refused or (_name in _fed) is False:
                continue
            if _name not in _deposited:
                _deposited.append(_name)
        self.__record.deposited = _deposited

    # -----------------------------------------------------------------------

    @staticmethod
    def __contents_of(data: dict) -> dict:
        """Return the bytes a page sent, by name of file.

        A page sends one file, as it is, in the form which carries its name:
        WhakerPy gives its content under "upload_file", as text when its bytes
        are UTF-8. A content can also be given encoded in base64, or as bytes.

        :param data: (dict) What a page sent
        :return: (dict) Empty when no content came

        """
        _contents = data.get("contents", dict())
        if isinstance(_contents, dict) is True and len(_contents) > 0:
            return _contents

        _name = data.get("name", "")
        _content = data.get("content", "")
        if isinstance(_name, str) is False or len(_name) == 0:
            return dict()

        _uploaded = data.get("upload_file", None)
        if isinstance(_uploaded, dict) is True:
            _content = _uploaded.get("file_content", None)
            if isinstance(_content, str) is True:
                _content = _content.encode("utf-8")
            if isinstance(_content, bytes) is False:
                logging.error("The content of {} could not be read.".format(_name))
                return dict()

        if isinstance(_content, bytes) is True:
            return {_name: _content}
        if isinstance(_content, str) is False or len(_content) == 0:
            return dict()

        try:
            return {_name: base64.b64decode(_content, validate=True)}
        except (ValueError, TypeError):
            logging.error("The content of {} could not be read.".format(_name))
            return dict()

    # -----------------------------------------------------------------------

    def __feeding(self) -> swappDataFiles:
        """Return the files fed so far, rebuilt from the record.

        :return: (swappDataFiles)

        """
        _feeding = swappDataFiles()
        for _name, _size in self.__record.fed:
            _feeding.feed(_name, _size)

        return _feeding

    # -----------------------------------------------------------------------

    def __accepted(self) -> str:
        """Return what is accepted, said in a few words.

        :return: (str) Empty when the deposit API answers nothing, or when SPPAS is served locally

        """
        if swapp_settings.served_locally is True:
            return ""
        try:
            _accepted = self.__model.what_is_accepted()
        except NotImplementedError:
            return ""

        return MSG_ACCEPTED_HERE.format(self.__record_volume(), _accepted["volume"], _accepted["size"])

    # -----------------------------------------------------------------------

    def __record_volume(self) -> int:
        """Return the volume of what was fed, in bytes.

        :return: (int)

        """
        _volume = 0
        for _name, _size in self.__record.fed:
            _volume += _size

        return _volume

    # -----------------------------------------------------------------------

    def __refused(self, name: str, reason: str) -> None:
        """Put a refusal in the record, beside the file it is about.

        :param name: (str) Name of the refused file
        :param reason: (str) Why it is refused

        """
        _shown = self.__record.to_be_shown
        _refused = _shown.get("refused", dict())
        _refused[name] = reason
        _shown["refused"] = _refused
        self.__record.to_be_shown = _shown

    # -----------------------------------------------------------------------

    def __to_be_shown(self, key: str, value) -> None:
        """Put one thing to be shown in the record.

        :param key: (str) What it is
        :param value: What is to be shown

        """
        _shown = self.__record.to_be_shown
        _shown[key] = value
        self.__record.to_be_shown = _shown

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    record = property(get_record, None)
