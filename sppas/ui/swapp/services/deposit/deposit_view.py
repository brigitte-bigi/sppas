"""
:filename: sppas.ui.swapp.services.deposit.deposit_view.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What shows a person until when her files stay on the server.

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

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.core.coreutils import sppasTypeError
from sppas.ui import _

# ---------------------------------------------------------------------------

MSG_LASTS = _("Files stay on the server for {:d} minutes after their last use.")
MSG_UNTIL = _("Your files stay on the server until {:s}.")
MSG_DELETED = _("Your files are no longer on the server.")
MSG_DELETED_AT = _("They were deleted at {:s}.")
MSG_WARNING = _("Your files will be deleted from the server at {:s}.")
MSG_KEEP = _("Keep my files")
MSG_CLOSE = _("Close")
MSG_NOT_DONE = _("What you asked could not be done. Nothing has changed.")

# The room of an hour, which the script of the page writes: the hour is the
# one of the machine of the person, and not the one of the server.
HOUR = "<time></time>"

# ---------------------------------------------------------------------------


class swappDurationView:
    """Show a person until when her files stay on the server.

    Every sentence is written here, in the language of the page. The script of
    the page shows one of them at a time, puts an hour in it, and opens the
    warning. Without the script, the first sentence is the one which is shown,
    and it is true at any moment.

    The view is given a folder and numbers, and asks for nothing: no clock is
    read, and the same values give the same node.

    """

    CONTAINER_CLASS = "deposit-duration"

    def __init__(self, parent: str, duration: int | float, warned_before: int | float):
        """Create the container, with nothing in it.

        :param parent: (str) Identifier of the node the container is appended to
        :param duration: (int|float) How long files stay after their last use, in seconds
        :param warned_before: (int|float) How long before the end a person is warned, in seconds
        :raises: sppasTypeError: The given parent is not a string, or a time is not a number

        """
        if isinstance(parent, str) is False:
            raise sppasTypeError(parent, "str")
        if isinstance(duration, (int, float)) is False:
            raise sppasTypeError(duration, "float")
        if isinstance(warned_before, (int, float)) is False:
            raise sppasTypeError(warned_before, "float")

        self.__node = TagNode(parent, None, "div", attributes={"class": swappDurationView.CONTAINER_CLASS})
        self.__duration = duration
        self.__warned_before = warned_before

    # -----------------------------------------------------------------------

    def get_node(self) -> TagNode:
        """Return the container, to be appended to the page.

        :return: (TagNode)

        """
        return self.__node

    # -----------------------------------------------------------------------

    def populate_tree_content(self, folder: str = "", time_left: int | float = 0.) -> None:
        """Build the content of the container, in place of what it held.

        With no deposit folder, only how long files stay is said. With one,
        the container carries the values the script needs, the two other
        sentences and the warning.

        :param folder: (str) Name of the deposit folder, empty if the person has none
        :param time_left: (int|float) How long the folder has left, in seconds
        :raises: sppasTypeError: The given folder is not a string, or the time is not a number

        """
        if isinstance(folder, str) is False:
            raise sppasTypeError(folder, "str")
        if isinstance(time_left, (int, float)) is False:
            raise sppasTypeError(time_left, "float")

        _folder = html.escape(folder, quote=True)
        self.__node.clear_children()
        self.__node.set_attribute("data-deposit-folder", _folder)
        self.__node.set_attribute("data-time-left", str(time_left))
        self.__node.set_attribute("data-warned-before", str(self.__warned_before))

        # The three sentences stand in one element: a screen reader says the
        # one which is shown, when it is not the same any more.
        _status = TagNode(self.__node.identifier, None, "div", attributes={"role": "status"})
        self.__node.append_child(_status)
        _status.append_child(HTMLNode(_status.identifier, None, "p", attributes={"class": "deposit-lasts"},
                                      value=MSG_LASTS.format(int(self.__duration // 60.))))
        if len(folder) == 0:
            return

        _status.append_child(HTMLNode(_status.identifier, None, "p", value=MSG_UNTIL.format(HOUR),
                                      attributes={"class": "deposit-until", "hidden": None}))

        _deleted = TagNode(_status.identifier, None, "p", attributes={"class": "deposit-deleted", "hidden": None})
        _status.append_child(_deleted)
        _deleted.append_child(HTMLNode(_deleted.identifier, None, "span", value=MSG_DELETED))
        _deleted.append_child(HTMLNode(_deleted.identifier, None, "span", value=MSG_DELETED_AT.format(HOUR),
                                       attributes={"class": "deposit-deleted-at", "hidden": None}))

        self.__append_warning("deposit_warning_" + _folder)

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __append_warning(self, identifier: str) -> None:
        """Append the dialog which warns the person, closed.

        The control which keeps the files is the first one: it has the focus
        when the dialog is opened. No control submits the form the container
        may stand in.

        :param identifier: (str) Identifier of the sentence which names the dialog

        """
        _dialog = TagNode(self.__node.identifier, None, "dialog",
                          attributes={"role": "alertdialog", "aria-labelledby": identifier,
                                      "class": "hidden-alert info"})
        self.__node.append_child(_dialog)
        _dialog.append_child(HTMLNode(_dialog.identifier, None, "p", value=MSG_WARNING.format(HOUR),
                                      attributes={"id": identifier, "class": "deposit-warning",
                                                  "aria-live": "polite"}))
        _dialog.append_child(HTMLNode(_dialog.identifier, None, "p", value=MSG_NOT_DONE,
                                      attributes={"class": "deposit-not-done", "role": "alert", "hidden": None}))
        for _name, _said in (("deposit_keep", MSG_KEEP), ("deposit_close", MSG_CLOSE)):
            _dialog.append_child(HTMLNode(_dialog.identifier, None, "button", value=_said,
                                          attributes={"type": "button", "name": _name, "class": "action-button"}))

    # -----------------------------------------------------------------------

    node = property(get_node, None)
