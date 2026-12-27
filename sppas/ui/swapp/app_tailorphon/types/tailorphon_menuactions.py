"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_menuactions.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The actions of the menu of the Tailorphon application.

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

from sppas.ui import _

from .tailorphon_enumeration import swappEnumeration
from .tailorphon_events import swappEvents
from .tailorphon_identifiers import swappIdentifiers
from .tailorphon_tasks import swappTasks

# ---------------------------------------------------------------------------


class swappMenuActions(swappEnumeration):
    """The tasks of the menu, in their order, each with what its button says."""

    __ICONS = {
        swappTasks.IMPORT: "import",
        swappTasks.OPEN: "open",
        swappTasks.CREATE: "add",
        swappTasks.SAVE: "save",
        swappTasks.EXPORT: "export"
    }

    __CONTROLS = {
        swappTasks.IMPORT: swappIdentifiers.FILES + " " + swappIdentifiers.IMPORT_PANEL,
        swappTasks.OPEN: swappIdentifiers.OPEN_PANEL,
        swappTasks.CREATE: swappIdentifiers.CREATE_PANEL
    }

    def __init__(self):
        """Create the tasks of the menu."""
        super(swappMenuActions, self).__init__({
            swappTasks.IMPORT: _("Import"),
            swappTasks.OPEN: _("Open"),
            swappTasks.CREATE: _("Create"),
            swappTasks.SAVE: _("Save"),
            swappTasks.EXPORT: _("Export")
        })

    # -----------------------------------------------------------------------

    def get_icon(self, task: str) -> str:
        """Return the name of the icon of Whakerexa the button of an action holds.

        :param task: (str) A task of the menu
        :return: (str)

        """
        return swappMenuActions.__ICONS[task]

    # -----------------------------------------------------------------------

    def get_controls(self, task: str) -> str:
        """Return the identifiers of the parts of the page the button of an action shows.

        :param task: (str) A task of the menu
        :return: (str) Separated by a space, empty if it shows none

        """
        return swappMenuActions.__CONTROLS.get(task, "")

    # -----------------------------------------------------------------------

    def get_event(self, task: str) -> str:
        """Return the event the button of an action sends.

        :param task: (str) A task of the menu
        :return: (str) One of swappEvents

        """
        if task in (swappTasks.IMPORT, swappTasks.EXPORT):
            return swappEvents.PAGE

        return swappEvents.CHANGE
