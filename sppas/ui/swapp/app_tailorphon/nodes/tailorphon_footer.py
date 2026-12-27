"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_footer.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The footer of the dictionary of the Tailorphon application.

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

import html

from whakerpy.htmlmaker import HTMLNode

from sppas.ui import _

# ---------------------------------------------------------------------------

MSG_SAVED = _("{:s} — what you see is saved")
MSG_NOT_SAVED = _("{:s} — what you see is not saved")

# ---------------------------------------------------------------------------


class swappDictionaryFooter(HTMLNode):
    """The footer of the page.

    The name of the file of the dictionary, once it has one, and whether
    what the user sees is saved.

    """

    ID = "tailorphon_dictionary_footer"

    def __init__(self, parent: str):
        """Create the footer of the dictionary, with nothing in it.

        :param parent: (str) Identifier of the node the footer is appended to

        """
        super(swappDictionaryFooter, self).__init__(parent, None, "p", attributes={"id": swappDictionaryFooter.ID})

    # -----------------------------------------------------------------------

    def set_state(self, filename: str, saved: bool) -> None:
        """Set the name of the file, and whether what the user sees is saved.

        The footer is empty while no dictionary is open: there is no name then.

        :param filename: (str) The name of the file of the dictionary, empty if none is open
        :param saved: (bool) True if what the user sees is saved

        """
        _message = ""
        if len(filename) > 0:
            _message = MSG_NOT_SAVED
            if saved is True:
                _message = MSG_SAVED
            _message = _message.format(html.escape(filename))
        self.set_value(_message)
