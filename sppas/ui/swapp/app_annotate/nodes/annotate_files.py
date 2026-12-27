"""
:filename: sppas.ui.swapp.app_annotate.nodes.annotate_files.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The panel of the files of the Annotate application.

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

from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from .annotate_head import append_head

# ---------------------------------------------------------------------------

MSG_FILES_TITLE = _("Add files")

# ---------------------------------------------------------------------------


class swappFilesAnnotatePanel(TagNode):
    """The button which comes back to the six steps, and the title of the files.

    The container of the provision of files is appended to it by the
    response, as that service writes it, and altered in nothing.

    """

    def __init__(self, parent: str):
        """Create the panel of the files.

        :param parent: (str) Identifier of the node the panel is appended to

        """
        super(swappFilesAnnotatePanel, self).__init__(parent, "annotate_files_panel", "section",
                                                      attributes={"id": "annotate_files_panel",
                                                                  "aria-labelledby": "annotate_files_h"})
        append_head(self, "annotate_files_h", MSG_FILES_TITLE)
