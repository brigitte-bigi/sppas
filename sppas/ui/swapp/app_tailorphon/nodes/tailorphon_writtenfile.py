"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.tailorphon_writtenfile.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the Tailorphon application says of a file it wrote for the user.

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
from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from ...nodes import swappLink

from ..types.tailorphon_produced import swappProducedFile

# ---------------------------------------------------------------------------

MSG_FILE_WRITTEN = _("The file was written: {:s}")
MSG_FILE_READY = _("The file is ready. Download it:")

# ---------------------------------------------------------------------------


class swappWrittenFile(TagNode):
    """What the dialog of the information says of a file written for the user.

    Its name, with its path, when the server is the local one; otherwise, the
    link which downloads it.

    """

    def __init__(self, parent: str, produced: swappProducedFile):
        """Create what is said of a file.

        :param parent: (str) Identifier of the node this one is appended to
        :param produced: (swappProducedFile) The file

        """
        super(swappWrittenFile, self).__init__(parent, None, "div")

        if produced.is_downloaded() is False:
            self.append_child(HTMLNode(self.identifier, None, "p",
                                       value=html.escape(MSG_FILE_WRITTEN.format(produced.get_filename()))))
        else:
            _name = html.escape(produced.get_name(), quote=True)
            self.append_child(HTMLNode(self.identifier, None, "p", value=MSG_FILE_READY))
            _p = TagNode(self.identifier, None, "p")
            _p.append_child(swappLink(_p.identifier, None, html.escape(produced.get_address(), quote=True), _name,
                                      role="download", attributes={"download": _name}))
            self.append_child(_p)
