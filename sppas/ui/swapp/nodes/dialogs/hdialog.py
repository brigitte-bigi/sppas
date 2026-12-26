"""
:filename: sppas.ui.swapp.nodes.dialogs.hdialog.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Base class for modal dialogs for SPPAS web-based apps.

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

from whakerpy.htmlmaker import HTMLNode

from sppas.ui import _
from ..buttons.hbutton import swappHTMLButton

# ----------------------------------------------------------------------------


MSG_ACTION_OK = _("Okay")
MSG_ACTION_CANCEL = _("Cancel")
MSG_ACTION_YES = _("Yes")
MSG_ACTION_NO = _("No")
MSG_ACTION_APPLY = _("Apply")
MSG_ACTION_CLOSE = _("Close")
MSG_ACTION_SAVE = _("Save")

# -----------------------------------------------------------------------


class swappDialog(HTMLNode):
    """Represent a dialog, of a given role.

    It is hidden, then opened and closed in the page by Wexa.dialog, of
    Whakerexa. The role says what the dialog is for: "alert" is the one of
    any alert dialog, and each of the others has its color and its sign, the
    ones Whakerexa gives to its class.

    HTML serialized result, with the role "info":
        <dialog id="the_dialog" role="alertdialog" class="hidden-alert info"></dialog>

    """

    ROLES = ("alert", "info", "warning", "error", "success", "tips", "question")

    def __init__(self, parent, identifier, role="alert"):
        """Create an HTML node with <dialog> element.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str | None) Identifier of the dialog
        :param role: (str) One of the ROLES
        :raises: ValueError: if role is unknown

        """
        if role not in swappDialog.ROLES:
            raise ValueError("Unknown role of a dialog '{!s:s}'".format(role))

        super(swappDialog, self).__init__(parent, identifier, "dialog")
        self.add_attribute("id", self.identifier)
        self.add_attribute("role", "alertdialog")
        self.add_attribute("class", "hidden-alert")
        if role != "alert":
            self.add_attribute("class", role)

    # -----------------------------------------------------------------------

    def _get_close_script(self) -> str:
        """Return the JS which closes the dialog.

        :return: (str)

        """
        return "Wexa.dialog.close('" + self.identifier + "');"

# ---------------------------------------------------------------------------


class swappHTMLModalDialog(swappDialog):
    """Represent a generic modal dialog.

    The dialog can be customized thanks to the following child nodes:

        - header_node: its title, which names the dialog
        - content_node: what is said, or asked
        - action_node: the form of the buttons which answer it

    A field of the content is sent with the answer if the value of its
    attribute "form" is the identifier of the action_node.

    """

    def __init__(self, parent, identifier, role="alert"):
        """Create an HTML node with <dialog> element and its content.

        :param parent: (str) Identifier of the parent node
        :param identifier: (str | None) Identifier of the dialog
        :param role: (str) One of the roles of swappDialog

        """
        super(swappHTMLModalDialog, self).__init__(parent, identifier, role)

        # Fill-in the dialog box with public access to child nodes.
        # Create the header
        self.header_node = HTMLNode(self.identifier, self.identifier + "_header", "header")
        self.append_child(self.header_node)

        # Create the content
        self.content_node = HTMLNode(self.identifier, self.identifier + "_content", "div")
        self.append_child(self.content_node)

        # Create the action
        _action_id = self.identifier + "_action"
        self.action_node = HTMLNode(self.identifier, _action_id, "form",
                                    attributes={"id": _action_id, "method": "POST"})
        self.append_child(self.action_node)

    # -----------------------------------------------------------------------
    # Customize the header
    # -----------------------------------------------------------------------

    def set_title(self, text, attributes=dict()):
        """Set a title text in the header: it names the dialog.

        :param text: (str)
        :param attributes: (dict).
        :return: (HTMLNode)

        """
        node = HTMLNode(self.header_node.identifier, None, "span", value=text, attributes=attributes)
        if node.has_attribute("id") is False:
            node.set_attribute("id", self.identifier + "_title")
        self.header_node.append_child(node)
        self.set_attribute("aria-labelledby", node.get_attribute_value("id"))
        return node

    # -----------------------------------------------------------------------
    # Customize the action
    # -----------------------------------------------------------------------

    def add_action(self, name, onclick=None):
        """Add an action to the action panel.

        :param name: (str) One of: okay, cancel, close, yes, no, save.
        :param onclick: (str) JS
        :return: (swappHTMLButton)
        :raises: ValueError if name is unknown

        <button onclick="whatever();" type="submit" id="df3ea8c9" name="df3ea8c9"
                data-icon="valid">
            <span>Okay</span>
        </button>

        """
        attributes = dict()
        if onclick is not None:
            attributes["onclick"] = onclick
        if name in ("okay", "yes", "no", "save"):
            attributes["type"] = "submit"

        button_node = swappHTMLButton(self.action_node.identifier, None, attributes)
        if name == "cancel":
            button_node.add_attribute("data-icon", "cancel")
            button_node.set_text(None, MSG_ACTION_CANCEL)
        elif name == "close":
            button_node.add_attribute("data-icon", "close")
            button_node.set_text(None, MSG_ACTION_CLOSE)
        elif name == "okay":
            button_node.add_attribute("data-icon", "valid")
            button_node.set_text(None, MSG_ACTION_OK)
        elif name == "yes":
            button_node.add_attribute("data-icon", "yes")
            button_node.set_text(None, MSG_ACTION_YES)
        elif name == "no":
            button_node.add_attribute("data-icon", "no")
            button_node.set_text(None, MSG_ACTION_NO)
        elif name == "save":
            button_node.add_attribute("data-icon", "save")
            button_node.set_text(None, MSG_ACTION_SAVE)
        else:
            raise ValueError("Unknown action '{:s}'".format(name))
        self.action_node.append_child(button_node)

        return button_node
