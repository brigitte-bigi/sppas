"""
:filename: sppas.ui.swapp.services.files.files_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The two containers an app places in its page.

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
import html
import os

from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.core.coreutils import sppasTypeError
from sppas.ui import _

from .files_record import swappFilesRecord
from .files_record import TASK_DESIGNATE
from .files_record import TASK_READY
from .files_record import TASK_SEND
from .files_record import TASK_TAKE_BACK
from .files_record import TASK_TAKE_BACK_ALL

# ---------------------------------------------------------------------------

ID_DEPOSIT_CONTAINER = "files_deposit"

MSG_FILES = _("Files")
MSG_ADD_FILES = _("Add files")
MSG_IN_USE = _("The files to be treated")
MSG_WORKSPACE = _("Workspace:")
MSG_SELECT_FILES = _("Select files")
MSG_BROWSE = _("Browse")
MSG_OR_DROP = _(", or drag and drop files here.")
MSG_SELECT_ONE = _("Select a file, or drag and drop it here.")
MSG_ONE_EXPECTED = _("One file is expected.")
MSG_TAKE_BACK = _("Take back")
MSG_TAKE_BACK_ALL = _("Take back all")
MSG_SEND = _("Send")
MSG_DONE = _("Done")
MSG_REFUSED = _("Refused")
MSG_ADDED = _("Added")
MSG_DEPOSITED = _("Deposited")
MSG_TREATED = _("Treated")
MSG_WAITING = _("Waiting for the files in the selection window...")
MSG_NOT_REACHABLE = _("No longer reachable")
MSG_GIVE_AGAIN = _("This file is no longer on the server. Give it again.")


# ---------------------------------------------------------------------------


class swappFilesBaseView:
    """Convenient class to build a container an app places in its page.

    The container is a node built under the identifier of the node an app
    chose: it is that app which appends it, and a node built under another
    parent is refused by the framework.

    """

    def __init__(self, parent: str, form_id: str = ""):
        """Create the container, with nothing in it.

        :param parent: (str) Identifier of the node an app appends it to
        :param form_id: (str) Identifier of the form of the app, empty when it has none
        :raises: sppasTypeError: The given parent or form is not a string

        """
        if isinstance(parent, str) is False:
            raise sppasTypeError(parent, "str")
        if isinstance(form_id, str) is False:
            raise sppasTypeError(form_id, "str")

        self._node = TagNode(parent, self._identifier(), self._tag(),
                             attributes={"id": self._identifier(),
                                         "aria-label": MSG_FILES})
        self.__form_id = form_id

    # -----------------------------------------------------------------------

    @staticmethod
    def _tag() -> str:
        """Return the tag of the container (str)."""
        return "section"

    # -----------------------------------------------------------------------

    @staticmethod
    def _identifier() -> str:
        """Return the identifier of the container (str)."""
        return ID_DEPOSIT_CONTAINER

    # -----------------------------------------------------------------------

    def get_node(self) -> TagNode:
        """Return the container, to be appended by an app.

        :return: (TagNode)

        """
        return self._node

    # -----------------------------------------------------------------------

    def serialize(self) -> str:
        """Return the container and its content, in HTML.

        :return: (str)

        """
        return self._node.serialize()

    # -----------------------------------------------------------------------

    def carried(self, parent: str, record: swappFilesRecord) -> TagNode:
        """Return the hidden fields which carry the record, in a node of their own.

        An app which does not show the container places it in its page: the
        requests of its form carry the record all the same.

        :param parent: (str) Identifier of the node an app appends it to
        :param record: (swappFilesRecord) What is to be carried back
        :return: (TagNode)

        """
        _node = TagNode(parent, None, "div")
        self._append_record(_node, record)

        return _node

    # -----------------------------------------------------------------------

    def populate_tree_content(self, record: swappFilesRecord) -> None:
        """Build the content of the container. To be overridden.

        :param record: (swappFilesRecord) What is to be shown
        :raises: sppasTypeError: The given record is not a swappFilesRecord

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------
    # Protected
    # -----------------------------------------------------------------------

    def _append_form(self, parent: TagNode) -> TagNode:
        """Append the form which sends what the person did.

        :param parent: (TagNode) The node the form is appended to
        :return: (TagNode) The form

        """
        _form = TagNode(parent.identifier, None, "form",
                        attributes={"method": "post"})
        parent.append_child(_form)

        return _form

    # -----------------------------------------------------------------------

    def _append_record(self, form: TagNode, record: swappFilesRecord) -> None:
        """Append what the next request brings back, as hidden fields.

        A tree which omits it breaks the request which follows: the record
        would be rebuilt empty, and the person would see her list vanish
        without having touched it. The fields belong to the form of the app
        as well, when it has one: every request of that form carries the
        record, and the server holds nothing of it between two requests.

        :param form: (TagNode) The node the fields are appended to
        :param record: (swappFilesRecord) What is to be carried back

        """
        _carried = record.serialize()
        for _name in _carried:
            _value = html.escape(str(_carried[_name]), quote=True)
            _attributes = {"type": "hidden", "name": _name, "value": _value}
            if len(self.__form_id) > 0:
                _attributes["form"] = self.__form_id
            _field = EmptyNode(form.identifier, None, "input", attributes=_attributes)
            form.append_child(_field)

    # -----------------------------------------------------------------------

    def _validate_record(self, record) -> None:
        """Empty the container, and raise if the given record is not one.

        The container is emptied because a view is populated once per
        request and its node lives longer than one: what was built for the
        request before is not what is shown now.

        :param record: (swappFilesRecord) Record to be validated
        :raises: sppasTypeError: The given record is not a swappFilesRecord

        """
        if isinstance(record, swappFilesRecord) is False:
            raise sppasTypeError(record, "swappFilesRecord")

        self._node.clear_children()
        self._node.remove_attribute("hidden")

    # -----------------------------------------------------------------------

    node = property(get_node, None)

# ---------------------------------------------------------------------------


class swappDepositView(swappFilesBaseView):
    """Show what a person feeds, and what sends it.

    Nothing is counted, judged or refused here: a file is marked refused when
    the record says so, and the control which sends is left out when the
    record says there is no deposit folder.

    """

    def populate_tree_content(self, record: swappFilesRecord) -> None:
        """Build the container: the files designated, and what validates them.

        Where the files stand already, what the person designates is a path,
        nothing is deposited and no bound is shown. Where they have to be
        brought, what she designates is a name and a size, and what is
        accepted is said.

        :param record: (swappFilesRecord) What is to be shown
        :raises: sppasTypeError: The given record is not a swappFilesRecord

        """
        self._validate_record(record)
        if record.single_file is True and record.has_workspace is False:
            self.__populate_one_file(record)
            return

        if record.reachable is True:
            if record.has_workspace is True:
                self.__populate_in_use(record)
            else:
                self.__populate_in_place(record)
            return

        _shown = record.to_be_shown

        _form = self._append_form(self._node)
        self._append_record(_form, record)

        _zone = TagNode(_form.identifier, None, "div", attributes={"class": "dropzone"})
        _form.append_child(_zone)

        # What to do, then what does it: a sentence, and a button which
        # opens the window of the files. The field itself is not drawn --
        # a browser gives it a button of its own and a "no file chosen" of
        # its own, which says the same thing a second time.
        _label = HTMLNode(_zone.identifier, None, "label",
                          value=MSG_SELECT_FILES + MSG_OR_DROP,
                          attributes={"for": "files_input"})
        _zone.append_child(_label)
        _input = EmptyNode(_zone.identifier, "files_input", "input",
                           attributes={"id": "files_input", "type": "file",
                                       "multiple": "multiple"})
        _zone.append_child(_input)
        _browse = HTMLNode(_zone.identifier, "files_browse_button", "button",
                           value=MSG_BROWSE,
                           attributes={"id": "files_browse_button",
                                       "type": "button",
                                       "class": "action-button"})
        _zone.append_child(_browse)

        _panel = TagNode(_zone.identifier, None, "ul",
                         attributes={"class": "cards-panel"})
        _zone.append_child(_panel)
        _refused = _shown.get("refused", dict())
        _listed = list()
        _treated = swappDepositView.__treated_names(record)
        _deposited = record.deposited
        _to_send = 0
        _takeable = 0
        for _name in record.lost:
            if (_name in _refused) is False:
                swappDepositView.__append_lost_file(_panel, _name)
            _takeable += 1

        for _name, _size in record.fed:
            self.__append_fed_file(_panel, _name, _size, _refused, _treated, _deposited)
            _listed.append(_name)
            if _name not in _deposited and _name not in _refused:
                _to_send += 1
            if (_name in _treated) is False:
                _takeable += 1

        for _name in _refused:
            if len(_name) > 0 and _name not in _listed:
                self.__append_fed_file(_panel, _name, 0, _refused, _treated, _deposited)

        swappDepositView.__append_take_back_all(_zone, _takeable)

        if "failed" in _shown:
            _zone.append_child(HTMLNode(_zone.identifier, None, "p",
                                        value=_shown["failed"]))

        if len(_shown.get("accepted", "")) > 0:
            _zone.append_child(HTMLNode(_zone.identifier, None, "p",
                                            value=_shown["accepted"]))

        # How many files stand on the server is said under the frame, from
        # the first request: none, as long as nothing was sent.
        if "on_server" in _shown:
            _form.append_child(HTMLNode(_form.identifier, None, "p", value=_shown["on_server"],
                                        attributes={"role": "status"}))

        if "no_deposit_folder" in _shown:
            return

        # Nothing added, nothing to send: the control is shown and it does
        # not answer. She gave no file, or every one of them has traveled.
        _attributes = {"type": "submit", "name": TASK_SEND,
                       "value": "", "class": "cta-button"}
        if _to_send == 0:
            _attributes["disabled"] = None
        _button = HTMLNode(_form.identifier, None, "button", value=MSG_SEND,
                           attributes=_attributes)
        _form.append_child(_button)

    # -----------------------------------------------------------------------

    def __populate_one_file(self, record: swappFilesRecord) -> None:
        """Build the container when an app asked for one file.

        Where the files stand already, the file chooser of the machine was
        opened: nothing but the record is carried back, and the container is
        hidden, unless why no file came has to be said. Where they have to be brought,
        one control chooses one file or takes the drop of one. Choosing is
        sending: there is no list, no control which takes back, none which
        sends.

        :param record: (swappFilesRecord) What is to be shown

        """
        _shown = record.to_be_shown
        _form = self._append_form(self._node)
        self._append_record(_form, record)

        _parent = _form
        if record.reachable is False:
            _parent = TagNode(_form.identifier, None, "div", attributes={"class": "dropzone"})
            _form.append_child(_parent)
            _parent.append_child(HTMLNode(_parent.identifier, None, "label", value=MSG_SELECT_ONE,
                                          attributes={"for": "files_input"}))
            _parent.append_child(EmptyNode(_parent.identifier, "files_input", "input",
                                           attributes={"id": "files_input", "type": "file"}))
            _parent.append_child(HTMLNode(_parent.identifier, "files_browse_button", "button", value=MSG_BROWSE,
                                          attributes={"id": "files_browse_button", "type": "button",
                                                      "class": "action-button"}))

            # It is hidden until several files are dropped together.
            _expected = TagNode(_parent.identifier, None, "div", attributes={"role": "status"})
            _parent.append_child(_expected)
            _expected.append_child(HTMLNode(_expected.identifier, None, "p", value=MSG_ONE_EXPECTED,
                                            attributes={"id": "files_one_expected", "hidden": None}))

        elif len(_shown.get("failed", "")) == 0:
            self._node.add_attribute("hidden", None)

        _refused = dict()
        for _name in record.lost:
            _refused[_name] = MSG_GIVE_AGAIN
        _refused.update(_shown.get("refused", dict()))
        for _name in _refused:
            _said = html.escape(_name) + " — " + _refused[_name]
            _parent.append_child(HTMLNode(_parent.identifier, None, "p", value=_said,
                                          attributes={"class": "file-status file-status-error"}))

        for _key in ("failed", "no_deposit_folder", "accepted"):
            if len(_shown.get(_key, "")) > 0:
                _parent.append_child(HTMLNode(_parent.identifier, None, "p", value=_shown[_key]))

    # -----------------------------------------------------------------------

    def __populate_in_use(self, record: swappFilesRecord) -> None:
        """Build the container of a workspace which is there to be used.

        There is nothing to do but say its name: the workspace holds the
        files, and an app asking for files is given them.

        :param record: (swappFilesRecord) What is to be shown

        """
        _said = MSG_WORKSPACE + " " + record.to_be_shown.get("workspace_name", "")
        self._node.append_child(HTMLNode(self._node.identifier, None, "p",
                                         value=_said))

    # -----------------------------------------------------------------------

    def __populate_in_place(self, record: swappFilesRecord) -> None:
        """Build the container of the files which stand already.

        No bound of any kind is shown and no file carries a mark of validity:
        nothing is deposited here, so nothing is refused for a size or for a
        volume. Nothing is handed either: the files stand where SPPAS reads
        them, so there is nothing to send and nothing to declare finished.

        :param record: (swappFilesRecord) What is to be shown

        """
        _form = self._append_form(self._node)
        self._append_record(_form, record)

        _zone = TagNode(_form.identifier, None, "div", attributes={"class": "dropzone"})
        _form.append_child(_zone)

        if "failed" in record.to_be_shown:
            _zone.append_child(HTMLNode(_zone.identifier, None, "p",
                                            value=record.to_be_shown["failed"]))

        _browse = HTMLNode(_zone.identifier, "files_browse", "button", value=MSG_SELECT_FILES,
                           attributes={"id": "files_browse", "type": "submit",
                                       "name": TASK_DESIGNATE, "value": ""})
        _zone.append_child(_browse)

        # The selection window may open behind the browser, and the page
        # would seem to do nothing: while the server waits for what is
        # chosen in it, the page says so, with a progress which has no end.
        # It is hidden until the button is pressed, and the answer replaces
        # it with the whole container.
        _waiting = TagNode(_zone.identifier, None, "div",
                           attributes={"id": "files_waiting", "role": "status", "hidden": None})
        _zone.append_child(_waiting)
        _waiting.append_child(HTMLNode(_waiting.identifier, None, "p", value=MSG_WAITING,
                                       attributes={"id": "files_waiting_text"}))
        _waiting.append_child(HTMLNode(_waiting.identifier, None, "progress",
                                       attributes={"aria-labelledby": "files_waiting_text"}))

        _panel = TagNode(_zone.identifier, None, "ul",
                         attributes={"class": "cards-panel"})
        _zone.append_child(_panel)
        _takeable = 0
        for _filename in swappDepositView.__known_filenames(record):
            # What an app produced is shown by that app, and not here: the
            # list holds the files she gave.
            if _filename in record.produced:
                continue
            _treated = _filename in record.treated
            if _treated is False:
                _takeable += 1
            _card, _header, _body, _footer = swappDepositView.__append_card(_panel)
            swappDepositView.__append_state(_header, _treated, True, _card)
            _body.append_child(HTMLNode(_body.identifier, None, "span", value=os.path.basename(_filename),
                                        attributes={"class": "dropzone-name", "title": _filename}))
            _button = {"type": "submit", "name": TASK_TAKE_BACK, "value": _filename}
            if _treated is True:
                _button["disabled"] = None
            _footer.append_child(HTMLNode(_footer.identifier, None, "button", value=MSG_TAKE_BACK,
                                          attributes=_button))

        swappDepositView.__append_take_back_all(_zone, _takeable)

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_take_back_all(parent: TagNode, takeable: int) -> None:
        """Append the control which takes every file back, beside the list.

        It does not answer when no file can be taken back.

        :param parent: (TagNode) The node the control is appended to
        :param takeable: (int) Number of the files which can be taken back

        """
        _button = {"type": "submit", "name": TASK_TAKE_BACK_ALL, "value": ""}
        if takeable == 0:
            _button["disabled"] = None
        parent.append_child(HTMLNode(parent.identifier, None, "button", value=MSG_TAKE_BACK_ALL,
                                     attributes=_button))

    # -----------------------------------------------------------------------

    @staticmethod
    def __known_filenames(record: swappFilesRecord) -> list:
        """Return the names of the files of the workspace, with their path.

        :param record: (swappFilesRecord) What is to be shown
        :return: (list of str) Can be empty

        """
        _filenames = list()
        if record.workspace is None:
            return _filenames

        for _path in record.workspace.get_paths():
            for _root in _path:
                for _one in _root:
                    _filenames.append(_one.get_id())

        return _filenames

    # -----------------------------------------------------------------------

    def __append_fed_file(self, parent: TagNode, name: str, size: int, refused: dict,
                          treated: list, deposited: list) -> None:
        """Append the card of one fed file: its size, its name, what became of it.

        :param parent: (TagNode) The panel of cards the card is appended to
        :param name: (str) Name of the file
        :param size: (int) Size of the file, in bytes
        :param refused: (dict) The reason of every refused file, by name
        :param treated: (list of str) Names of the files an app treated
        :param deposited: (list of str) Names of the files which were sent

        """
        _card, _header, _body, _footer = swappDepositView.__append_card(parent)
        _body.append_child(HTMLNode(_body.identifier, None, "span", value=str(size),
                                    attributes={"class": "dropzone-size"}))
        _body.append_child(HTMLNode(_body.identifier, None, "span", value=name,
                                    attributes={"class": "dropzone-name"}))

        # A refusal says its reason, under the name.
        if name in refused:
            _card.add_attribute("class", "file-refused")
            _header.append_child(HTMLNode(_header.identifier, None, "span", value="",
                                          attributes={"class": "file-status file-status-error", "data-icon": "no",
                                                      "role": "img", "aria-label": MSG_REFUSED}))
            _body.append_child(HTMLNode(_body.identifier, None, "p", value=refused[name],
                                        attributes={"class": "file-status file-status-error"}))
        else:
            swappDepositView.__append_state(_header, name in treated,
                                            name in deposited, _card)

        _button = {"type": "submit", "name": TASK_TAKE_BACK, "value": name}
        if name in treated:
            _button["disabled"] = None
        _footer.append_child(HTMLNode(_footer.identifier, None, "button", value=MSG_TAKE_BACK, attributes=_button))

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_lost_file(parent: TagNode, name: str) -> None:
        """Append the card of a file which is no longer reachable: its name, and what to do.

        :param parent: (TagNode) The panel of cards the card is appended to
        :param name: (str) Name of the file

        """
        _card, _header, _body, _footer = swappDepositView.__append_card(parent)
        _header.append_child(HTMLNode(_header.identifier, None, "span", value="",
                                      attributes={"class": "file-status file-status-error", "data-icon": "no",
                                                  "role": "img", "aria-label": MSG_NOT_REACHABLE}))
        _name = html.escape(name, quote=True)
        _body.append_child(HTMLNode(_body.identifier, None, "span", value=_name,
                                    attributes={"class": "dropzone-name"}))
        _body.append_child(HTMLNode(_body.identifier, None, "p", value=MSG_GIVE_AGAIN,
                                    attributes={"class": "file-status file-status-error"}))
        _footer.append_child(HTMLNode(_footer.identifier, None, "button", value=MSG_TAKE_BACK,
                                      attributes={"type": "submit", "name": TASK_TAKE_BACK, "value": _name}))

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_card(parent: TagNode) -> tuple:
        """Append the card of one file, with its header, its body and its footer.

        :param parent: (TagNode) The panel of cards the card is appended to
        :return: (tuple) The card, its header, its body and its footer

        """
        _item = TagNode(parent.identifier, None, "li")
        parent.append_child(_item)
        _card = TagNode(_item.identifier, None, "article", attributes={"class": "card"})
        _item.append_child(_card)
        _header = TagNode(_card.identifier, None, "div", attributes={"class": "card-header"})
        _card.append_child(_header)
        _body = TagNode(_card.identifier, None, "div", attributes={"class": "card-body"})
        _card.append_child(_body)
        _footer = TagNode(_card.identifier, None, "div", attributes={"class": "card-footer"})
        _card.append_child(_footer)
        return _card, _header, _body, _footer

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_state(header: TagNode, treated: bool, deposited: bool = True,
                       card: TagNode | None = None) -> None:
        """Append where a file stands: added, deposited, or treated by an app.

        The state is an icon whose shape says it, and whose text alternative
        says it to a screen reader. A file she designated is added: nothing
        of it has traveled, and she may still take it back. It is deposited
        once it was sent, and treated once an app made something of it. The
        card carries the state too, so that it is seen before it is read.

        :param header: (TagNode) The header of the card of the file
        :param treated: (bool) An app treated the file
        :param deposited: (bool) The file was sent
        :param card: (TagNode) The card itself, to be marked with the state

        """
        _class, _icon, _label = "file-status", "add", MSG_ADDED
        _state = "file-added"
        if deposited is True:
            _class, _icon, _label = "file-status", "upload", MSG_DEPOSITED
            _state = "file-deposited"
        if treated is True:
            _class, _icon, _label = "file-status file-status-ok", "yes", MSG_TREATED
            _state = "file-treated"
        if card is not None:
            card.add_attribute("class", _state)
        header.append_child(HTMLNode(header.identifier, None, "span", value="",
                                     attributes={"class": _class, "data-icon": _icon,
                                                 "role": "img", "aria-label": _label}))

    # -----------------------------------------------------------------------

    @staticmethod
    def __treated_names(record: swappFilesRecord) -> list:
        """Return the names, without their path, of the files an app treated.

        :param record: (swappFilesRecord) What is to be shown
        :return: (list of str)

        """
        _names = list()
        for _filename in record.treated:
            _names.append(os.path.basename(_filename))
        return _names
