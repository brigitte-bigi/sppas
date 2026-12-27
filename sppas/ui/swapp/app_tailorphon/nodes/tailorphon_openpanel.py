"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_openpanel.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The action to open a dictionary of the Tailorphon application.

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

from ..types.tailorphon_fields import swappFields
from ..types.tailorphon_identifiers import swappIdentifiers
from ..types.tailorphon_menuactions import swappMenuActions
from ..types.tailorphon_tasks import swappTasks

from .tailorphon_fieldset import swappFieldset
from .tailorphon_taskbutton import swappTaskButton

# ---------------------------------------------------------------------------

MSG_OPEN_DICTIONARY = _("Open a dictionary")
MSG_LANGUAGE = _("Language")

# ---------------------------------------------------------------------------


class swappOpenDictionaryPanel(swappFieldset):
    """The action to open a dictionary of SPPAS.

    The language, to find its dictionary among the resources of SPPAS, and
    the button. Its fields belong to the form which carries the record of
    Tailorphon. It is hidden until the user asks for it with the menu.

    """

    def __init__(self, parent: str, languages: list, shown: bool):
        """Create the action to open a dictionary.

        :param parent: (str) Identifier of the node the panel is appended to
        :param languages: (list of str) The languages SPPAS provides a dictionary for
        :param shown: (bool) The user asked for it with the menu

        """
        super(swappOpenDictionaryPanel, self).__init__(parent, swappIdentifiers.OPEN_PANEL, MSG_OPEN_DICTIONARY)
        if shown is False:
            self.add_attribute("hidden", None)

        self.append_select(swappFields.OPEN_LANGUAGE, MSG_LANGUAGE).append_values(languages)
        self.append_child(swappTaskButton(self.identifier, None, swappMenuActions().get_text(swappTasks.OPEN),
                                          swappTasks.TAILOR))
