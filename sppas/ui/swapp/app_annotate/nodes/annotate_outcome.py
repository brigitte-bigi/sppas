"""
:filename: sppas.ui.swapp.app_annotate.nodes.annotate_outcome.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What came of a run of the Annotate application: its report and its results.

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

from whakerpy.htmlmaker import HTMLNode
from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from ...nodes import swappLink
from ...nodes import swappStatusIcon

from .annotate_head import append_head

# ---------------------------------------------------------------------------

MSG_LOG_TITLE = _("Procedure outcome report")
MSG_REPORT_FILE = _("Report file:")
MSG_RESULTS = _("Results")
MSG_RESULTS_CAPTION = _("One line per root of the batch")
MSG_ROOT = _("Root")
MSG_STATUS = _("Status")
MSG_RESULT = _("Result")
MSG_DOWNLOAD_ALL = _("Download all the files")
MSG_STATUSES = {"written": _("written"), "refused": _("refused")}

# The status of the icon of a root: its shape says it, its text alternative is the word.
STATUS_ICONS = {"written": "ok", "refused": "error"}

# The class of the line of each state a line of a report bears.
STATE_CLASSES = {"OK": "ok",
                 "ERROR": "error",
                 "WARNING": "warning",
                 "INFO": "info",
                 "IGNORED": "ignore"}

# ---------------------------------------------------------------------------


class swappFollowedReport(TagNode):
    """The procedure outcome report of the run which goes, folded.

    It stands in the dialog of the progress of the run, under the progress:
    the person unfolds it to watch it fill.

    """

    def __init__(self, parent: str, name: str, report: list):
        """Create the folded report.

        :param parent: (str) Identifier of the node the report is appended to
        :param name: (str) Name of the report
        :param report: (list of swappReportLine) The lines which are already written

        """
        super(swappFollowedReport, self).__init__(parent, None, "details")
        self.append_child(HTMLNode(self.identifier, None, "summary",
                                   value=MSG_REPORT_FILE + " " + html.escape(name),
                                   attributes={"id": "annotate_report_file"}))
        self.append_child(get_report_node(self.identifier, report, ""))

# ---------------------------------------------------------------------------


class swappLogAnnotatePanel(TagNode):
    """The button which comes back to the six steps, the title, and the procedure outcome report.

    The report is written line for line as the API wrote it, in a font of one
    width, the mark of the state a line bears in the class of that state.

    """

    def __init__(self, parent: str, name: str, report: list, unavailable: str, address: str):
        """Create the panel of the procedure outcome report.

        :param parent: (str) Identifier of the node the panel is appended to
        :param name: (str) Name of the report
        :param report: (list of swappReportLine) The lines of the report
        :param unavailable: (str) Why the report is not available, empty if it is
        :param address: (str) The address the report is reached at online, empty locally

        """
        super(swappLogAnnotatePanel, self).__init__(parent, "annotate_log_panel", "section",
                                                    attributes={"id": "annotate_log_panel",
                                                                "aria-labelledby": "annotate_log_h"})
        append_head(self, "annotate_log_h", MSG_LOG_TITLE, True)

        if len(address) > 0:
            # Online, the name of the report leads to it, and the browser is
            # told to keep it under that name instead of showing it.
            _p = TagNode(self.identifier, None, "p", attributes={"id": "annotate_report_file"})
            self.append_child(_p)
            _p.append_child(HTMLNode(_p.identifier, None, "span", value=MSG_REPORT_FILE))
            _p.append_child(swappLink(_p.identifier, None, address, html.escape(name), role="download",
                                      attributes={"download": name}))
        else:
            self.append_child(HTMLNode(self.identifier, None, "p", value=MSG_REPORT_FILE + " " + html.escape(name),
                                       attributes={"id": "annotate_report_file"}))

        self.append_child(get_report_node(self.identifier, report, unavailable))

# ---------------------------------------------------------------------------


class swappResultsPanel(TagNode):
    """What came of every root of the batch: its status, then the files produced under it.

    """

    def __init__(self, parent: str, results: list, addresses: dict, archive: str):
        """Create the panel of the results.

        :param parent: (str) Identifier of the node the panel is appended to
        :param results: (list of swappRootResult) One result per root of the batch
        :param addresses: (dict) The address of a produced file, by name, when
        the person is not on the machine which wrote it
        :param archive: (str) The address of the archive holding them all, empty if none

        """
        super(swappResultsPanel, self).__init__(parent, None, "section",
                                                attributes={"aria-labelledby": "annotate_results_h"})

        self.append_child(HTMLNode(self.identifier, None, "h4", value=MSG_RESULTS,
                                   attributes={"id": "annotate_results_h"}))
        _table = TagNode(self.identifier, None, "table")
        self.append_child(_table)
        _table.append_child(HTMLNode(_table.identifier, None, "caption", value=MSG_RESULTS_CAPTION))

        _head = TagNode(_table.identifier, None, "thead")
        _table.append_child(_head)
        _tr = TagNode(_head.identifier, None, "tr")
        _head.append_child(_tr)
        for _text in (MSG_ROOT, MSG_STATUS, MSG_RESULT):
            _tr.append_child(HTMLNode(_tr.identifier, None, "th", value=_text, attributes={"scope": "col"}))

        _body = TagNode(_table.identifier, None, "tbody")
        _table.append_child(_body)
        for _result in results:
            _tr = TagNode(_body.identifier, None, "tr")
            _body.append_child(_tr)
            _tr.append_child(HTMLNode(_tr.identifier, None, "th", value=os.path.basename(_result.root),
                                      attributes={"scope": "row"}))
            _status = TagNode(_tr.identifier, None, "td")
            _tr.append_child(_status)
            _status.append_child(swappStatusIcon(_status.identifier, None, STATUS_ICONS[_result.status],
                                                 MSG_STATUSES[_result.status]))
            _td = TagNode(_tr.identifier, None, "td")
            _tr.append_child(_td)
            if len(_result.produced) > 0:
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

        # Ten files are got back in one gesture and not in ten.
        if len(archive) > 0:
            _p = TagNode(self.identifier, None, "p")
            self.append_child(_p)
            _p.append_child(swappLink(_p.identifier, None, archive, MSG_DOWNLOAD_ALL, role="download"))

# ---------------------------------------------------------------------------


def get_report_node(parent: str, report: list, unavailable: str) -> HTMLNode:
    """Return the procedure outcome report, line for line, in a font of one width.

    The mark of the state a line bears is in a span of its class: the mark is
    what stands from "[ " to the next "]", and the color is carried by it
    alone, never by the whole line.

    :param parent: (str) Identifier of the node the report is appended to
    :param report: (list of swappReportLine) The lines of the report
    :param unavailable: (str) Why the report is not available, empty if it is
    :return: (HTMLNode)

    """
    if len(unavailable) > 0:
        _code = html.escape(unavailable)
    else:
        _lines = list()
        for _line in report:
            _text = html.escape(_line.text)
            if len(_line.state) > 0:
                _start = _line.text.find("[ ")
                _end = _line.text.find("]", _start)
                if _end > -1:
                    _text = (html.escape(_line.text[:_start])
                             + '<span class="' + STATE_CLASSES[_line.state] + '">'
                             + html.escape(_line.text[_start:_end + 1]) + "</span>"
                             + html.escape(_line.text[_end + 1:]))
            _lines.append(_text)
        _code = "\n".join(_lines)

    # The spaces of a pre are shown: the code it holds is its value, which is
    # written without indentation, and not a child, which would be.
    return HTMLNode(parent, None, "pre", value="<code>" + _code + "</code>",
                    attributes={"id": "annotate_report", "class": "annotate-report"})
