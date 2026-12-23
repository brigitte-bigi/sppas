"""
:filename: sppas.ui.swapp.pages.trash_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: View of the web page "Trash" of SPPAS.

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

from whakerpy.htmlmaker import HTMLTree
from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import EmptyNode
from whakerpy.htmlmaker import TagNode

from sppas.core.config import sg
from sppas.ui import _
from sppas.ui.swapp.nodes import swappProgressBar
from sppas.ui.swapp.swapp_base.swapp_process import PROCESS_FIELD
from sppas.ui.swapp.swapp_base.swapp_view import swappBaseView
from sppas.ui.swapp.swapp_core.swappsg import swapp_settings

# ---------------------------------------------------------------------------


MSG_PATH = _("Path of the trash:")
MSG_CONTENT = _("Files: {files:d}. Folders: {folders:d}. Total size: {size:s}.")
MSG_NO_CONTENT = _("The trash is empty.")
MSG_EMPTY = _("Empty the trash")
MSG_EMPTYING = _("Emptying the trash")
MSG_ONLINE = _("This page is only available when SPPAS runs on your computer.")
MSG_FILE = _("File")
MSG_FOLDER = _("Folder")
MSG_COLUMN_TYPE = _("Type")
MSG_COLUMN_NAME = _("Name")
MSG_COLUMN_SIZE = _("Size")
MSG_COLUMN_DATE = _("Date")

# The units of a size, each one is a thousand times the previous one.
SIZE_UNITS = (_("B"), _("kB"), _("MB"), _("GB"), _("TB"))

# The format of a date, the one of the Journal.
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# The tasks the page sends: to empty the trash, then to show it once emptied.
TASK_EMPTY = "handle_trash_empty"
TASK_EMPTIED = "handle_trash_emptied"

ID_FORM = "trash_form"
ID_LOCATION = "trash_location"
ID_CONTENT = "trash_content"
ID_SUMMARY = "trash_summary"
ID_TABLE = "trash_table"

# How often the page asks where the process stands, in milliseconds.
INTERVAL_MS = 200

# ---------------------------------------------------------------------------

MSG_HEADER = f"SPPAS {sg.__release__} » " + _("Trash")

BODY_SCRIPT = f"""
        import {{ TrashManager }} from '/{swapp_settings.js}sppas.js';

        const trashManager = new TrashManager({INTERVAL_MS});
        trashManager.handleTrashManagerOnLoad();
"""

# ---------------------------------------------------------------------------


class swappTrashView(swappBaseView):
    """View class responsible for populating the *trash.html* page.

    This class represents the **View** component of the "Trash" page. It
    shows where the trash is, the button which empties it, how much it
    contains, and the sortable table of its files and folders.

    """

    def __init__(self, tree: HTMLTree):
        """Initialize and populate the "Trash" view structure.

        :param tree: (HTMLTree) An existing HTML tree to populate with
                     the page-specific content.
        :raises: TypeError: tree is not an instance of HTMLTree

        """
        if isinstance(tree, HTMLTree) is False:
            raise TypeError("swappTrashView: tree must be an instance of HTMLTree. Got {}".format(type(tree)))
        super().__init__(tree, MSG_HEADER)

    # -----------------------------------------------------------------------
    # Populate the tree
    # -----------------------------------------------------------------------

    def _populate_head_css(self):
        """Override. Add the stylesheet of the sortable table."""
        self._htree.head.link("stylesheet", swapp_settings.wexa_statics + "css/extras/sortatable.css",
                              link_type="text/css")

    # -----------------------------------------------------------------------

    def _populate_body_header(self):
        """Override. Populate the header area of the page.

        """
        self.append_responsive_menu_button(self._htree.body_header)

    # -----------------------------------------------------------------------

    def _has_help(self) -> bool:
        """Override. A page has no help: the Help button of the menu is disabled."""
        return False

    # -----------------------------------------------------------------------

    def populate_body_script(self):
        """Override. Populate the script body section.

        """
        self._htree.body_script.add_attribute("type", "module")
        self._htree.body_script.set_value(BODY_SCRIPT)

    # -----------------------------------------------------------------------
    # Update the tree -- for baking the page
    # -----------------------------------------------------------------------

    def populate_not_available(self):
        """Populate the tree content when the page is served by a web service.

        """
        _location = TagNode(self._htree.body_main.identifier, ID_LOCATION, "section",
                            attributes={"id": ID_LOCATION})
        self._htree.body_main.append_child(_location)
        _online = HTMLNode(_location.identifier, None, "p", value=MSG_ONLINE)
        _online.set_attribute("class", "missing")
        _location.append_child(_online)
        self.__append_empty_button(_location, False)

    # -----------------------------------------------------------------------

    def populate_tree_content(self, path: str, content: list, process_name: str = "", error: str = ""):
        """Populate the tree content with what the trash contains.

        :param path: (str) Path of the trash
        :param content: (list of dict) What sppasTrash.get_content() returns
        :param process_name: (str) Name of the process which is emptying the trash, empty if none is
        :param error: (str) What went wrong when the trash was emptied, empty if nothing did

        """
        self.append_alert_dialogs(self._htree.body_main)
        if len(error) > 0:
            _dialog = self._htree.body_main.get_child("error_dialog")
            _dialog.append_child(HTMLNode(_dialog.identifier, None, "p", value=html.escape(error)))

        # The form posts to the page itself, query string included, so the
        # accessibility parameters of Whakerexa are preserved.
        _form = TagNode(self._htree.body_main.identifier, ID_FORM, "form",
                        attributes={"id": ID_FORM, "method": "post"})
        self._htree.body_main.append_child(_form)

        # Where the trash is, and the button which empties it.
        _location = TagNode(_form.identifier, ID_LOCATION, "section", attributes={"id": ID_LOCATION})
        _form.append_child(_location)
        _location.append_child(HTMLNode(_location.identifier, None, "p", value=MSG_PATH + " " + html.escape(path)))
        self.__append_empty_button(_location, len(content) > 0)

        # What the trash contains.
        _content = TagNode(_form.identifier, ID_CONTENT, "section", attributes={"id": ID_CONTENT})
        _form.append_child(_content)
        self.__append_summary(_content, content)
        self.__append_table(_content, content)

        if len(process_name) > 0:
            self.__append_progress(_form, process_name)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    @staticmethod
    def __append_empty_button(parent: HTMLNode, enabled: bool) -> None:
        """Append the button which empties the trash.

        :param parent: (HTMLNode) The node the button is appended to
        :param enabled: (bool) There is something to delete

        """
        _button = HTMLNode(parent.identifier, None, "button", value=MSG_EMPTY)
        _button.set_attribute("type", "submit")
        _button.set_attribute("class", "action-button")
        _button.set_attribute("name", "event_bake")
        _button.set_attribute("value", TASK_EMPTY)
        if enabled is False:
            _button.set_attribute("disabled", None)
        parent.append_child(_button)

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_progress(parent: HTMLNode, process_name: str) -> None:
        """Append the progress of the process, and its name, which the page follows.

        :param parent: (HTMLNode) The node the progress is appended to
        :param process_name: (str) Name of the process which is emptying the trash

        """
        _progress = swappProgressBar(parent.identifier)
        _progress.set_header(MSG_EMPTYING)
        _progress.set_text("")
        _bar = _progress.get_node()
        _bar.get_child("percent_progress").add_attribute("aria-label", MSG_EMPTYING)
        parent.append_child(_bar)
        parent.append_child(EmptyNode(parent.identifier, None, "input",
                                      attributes={"type": "hidden", "name": PROCESS_FIELD, "value": process_name}))

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_summary(parent: HTMLNode, content: list) -> None:
        """Append how many files and folders the trash contains, and their size, or that it is empty.

        :param parent: (HTMLNode) The node the text is appended to
        :param content: (list of dict) What the trash contains

        """
        _folders = 0
        _size = 0
        for _item in content:
            _size += _item["size"]
            if _item["folder"] is True:
                _folders += 1

        _text = MSG_CONTENT.format(files=len(content) - _folders, folders=_folders,
                                   size=swappTrashView.__format_size(_size))
        if len(content) == 0:
            _text = MSG_NO_CONTENT
        parent.append_child(HTMLNode(parent.identifier, None, "p", value=_text, attributes={"id": ID_SUMMARY}))

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_table(parent: HTMLNode, content: list) -> None:
        """Append the table of the files and folders, sortable on each column.

        :param parent: (HTMLNode) The node the table is appended to
        :param content: (list of dict) What the trash contains, the oldest first

        """
        _div = TagNode(parent.identifier, None, "div", attributes={"class": "scrolled-panel"})
        parent.append_child(_div)
        _table = TagNode(_div.identifier, ID_TABLE, "table",
                         attributes={"id": ID_TABLE, "aria-labelledby": ID_SUMMARY})
        _div.append_child(_table)

        _head = TagNode(_table.identifier, None, "thead")
        _table.append_child(_head)
        _tr = TagNode(_head.identifier, None, "tr")
        _head.append_child(_tr)
        for _column, _text, _class in (("type", MSG_COLUMN_TYPE, "sortatable"),
                                       ("name", MSG_COLUMN_NAME, "sortatable"),
                                       ("size", MSG_COLUMN_SIZE, "sortatable"),
                                       ("moment", MSG_COLUMN_DATE, "sortatable sort-asc")):
            _th = TagNode(_tr.identifier, None, "th", attributes={"scope": "col"})
            _tr.append_child(_th)
            _th.append_child(HTMLNode(_th.identifier, None, "button", value=_text,
                                      attributes={"type": "button", "class": _class, "data-sort": _column}))

        _body = TagNode(_table.identifier, None, "tbody")
        _table.append_child(_body)
        for _item in content:
            swappTrashView.__append_row(_body, _item)

    # -----------------------------------------------------------------------

    @staticmethod
    def __append_row(body: HTMLNode, item: dict) -> None:
        """Append the row of a file or of a folder.

        :param body: (HTMLNode) The body of the table
        :param item: (dict) A file or a folder of the trash

        """
        _icon = "file"
        _type = MSG_FILE
        if item["folder"] is True:
            _icon = "folder"
            _type = MSG_FOLDER

        # A date which is unknown is an empty cell.
        _date = ""
        _moment = ""
        if item["date"] is not None:
            _date = item["date"].strftime(DATE_FORMAT)
            _moment = item["date"].strftime("%Y%m%d%H%M%S")

        _tr = TagNode(body.identifier, None, "tr")
        body.append_child(_tr)
        _td = TagNode(_tr.identifier, None, "td", attributes={"class": "trash-type center", "data-sort-value": _type})
        _tr.append_child(_td)
        _td.append_child(HTMLNode(_td.identifier, None, "span", value="",
                                  attributes={"data-icon": _icon, "role": "img", "aria-label": _type}))
        _tr.append_child(HTMLNode(_tr.identifier, None, "th", value=html.escape(item["name"]),
                                  attributes={"scope": "row"}))
        _tr.append_child(HTMLNode(_tr.identifier, None, "td", value=swappTrashView.__format_size(item["size"]),
                                  attributes={"class": "trash-size", "data-sort-value": str(item["size"])}))
        _tr.append_child(HTMLNode(_tr.identifier, None, "td", value=_date,
                                  attributes={"class": "trash-date", "data-sort-value": _moment}))

    # -----------------------------------------------------------------------

    @staticmethod
    def __format_size(size: int) -> str:
        """Return a size rounded in the unit which suits it.

        :param size: (int) A size in bytes
        :return: (str) An integer and its unit, without space

        """
        _value = size
        _unit = 0
        while round(_value) >= 1000 and _unit < len(SIZE_UNITS) - 1:
            _value = _value / 1000.
            _unit += 1

        return "{:d}{:s}".format(round(_value), SIZE_UNITS[_unit])
