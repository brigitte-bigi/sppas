"""
:filename: sppas.ui.swapp.app_convert.nodes.convert_results.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The results of a conversion of the Convert application.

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
import os

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from ...nodes import swappLink
from ...nodes import swappStatusIcon

# ---------------------------------------------------------------------------

ID_RESULTS = "convert_results_h"

MSG_RESULTS = _("Results")
MSG_RESULTS_CAPTION = _("One line per file of the batch")
MSG_FILE = _("File")
MSG_STATUS = _("Status")
MSG_RESULT = _("Result")
MSG_RESTART = _("Start over")
MSG_DOWNLOAD_ALL = _("Download all the files")
MSG_STATUSES = {"written": _("written"), "skipped": _("skipped"), "refused": _("refused")}

# The status of the icon of a file: its shape says it, its text alternative is the word.
STATUS_ICONS = {"written": "ok", "skipped": "warning", "refused": "error"}

# ---------------------------------------------------------------------------


class swappResultsPanel(TagNode):
    """What came of every file: its status, then what it produced or why not.

    """

    def __init__(self, parent: str, results: list, addresses: dict | None = None,
                 archive: str = ""):
        """Create the panel of the results.

        :param parent: (str) Identifier of the node the panel is appended to
        :param results: (list of swappFileResult) One result per file of the batch
        :param addresses: (dict) The address of a produced file, by name, when
        the person is not on the machine which wrote it
        :param archive: (str) The address of the archive holding them all

        """
        if addresses is None:
            addresses = dict()
        super(swappResultsPanel, self).__init__(parent, None, "section",
                                                attributes={"aria-labelledby": ID_RESULTS})

        self.append_child(HTMLNode(self.identifier, None, "h4", value=MSG_RESULTS,
                                   attributes={"id": ID_RESULTS}))
        _table = TagNode(self.identifier, None, "table")
        self.append_child(_table)
        _table.append_child(HTMLNode(_table.identifier, None, "caption", value=MSG_RESULTS_CAPTION))

        _head = TagNode(_table.identifier, None, "thead")
        _table.append_child(_head)
        _tr = TagNode(_head.identifier, None, "tr")
        _head.append_child(_tr)
        for _text in (MSG_FILE, MSG_STATUS, MSG_RESULT):
            _tr.append_child(HTMLNode(_tr.identifier, None, "th", value=_text, attributes={"scope": "col"}))

        _body = TagNode(_table.identifier, None, "tbody")
        _table.append_child(_body)
        for _result in results:
            _tr = TagNode(_body.identifier, None, "tr")
            _body.append_child(_tr)
            _tr.append_child(HTMLNode(_tr.identifier, None, "th", value=os.path.basename(_result.file),
                                      attributes={"scope": "row"}))
            _status = TagNode(_tr.identifier, None, "td")
            _tr.append_child(_status)
            _status.append_child(swappStatusIcon(_status.identifier, None,
                                                 STATUS_ICONS.get(_result.status, "warning"),
                                                 MSG_STATUSES.get(_result.status, _result.status)))
            if len(_result.produced) > 0:
                _td = TagNode(_tr.identifier, None, "td")
                _tr.append_child(_td)
                _ul = TagNode(_td.identifier, None, "ul")
                _td.append_child(_ul)
                for _produced in _result.produced:
                    _li = TagNode(_ul.identifier, None, "li")
                    _ul.append_child(_li)
                    _name = os.path.basename(_produced)
                    if _produced in addresses:
                        # The file was written where the person is not: the
                        # name leads to it, and the browser is told to keep
                        # it under that name instead of showing it.
                        _li.append_child(swappLink(_li.identifier, None, addresses[_produced], _name,
                                                   role="download", attributes={"download": _name}))
                    else:
                        _li.set_value(_name)
            else:
                _tr.append_child(HTMLNode(_tr.identifier, None, "td", value=_result.cause))

        # What is done with the whole batch stands in the form which starts
        # again: two controls of one form follow each other, as Convert and
        # Reset do in the panel of the options.
        _form = TagNode(self.identifier, None, "form", attributes={"method": "post"})
        self.append_child(_form)

        # Ten files are got back in one gesture and not in ten.
        if len(archive) > 0:
            _form.append_child(swappLink(_form.identifier, None, archive, MSG_DOWNLOAD_ALL, role="download"))
        _form.append_child(HTMLNode(_form.identifier, None, "button", value=MSG_RESTART,
                                    attributes={"type": "submit", "name": "event_bake",
                                                "value": "restart"}))
