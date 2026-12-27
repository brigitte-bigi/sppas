"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_answer.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the Tailorphon application answers when its page stays the same.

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

from .tailorphon_record import swappTailorphonRecord
from .tailorphon_view import swappTailorphonView
from .types.tailorphon_shown import swappShown

# ---------------------------------------------------------------------------


class swappTailorphonAnswer:
    """Write what changed in the page, from the record, with the nodes of the view."""

    def __init__(self, record: swappTailorphonRecord, view: swappTailorphonView):
        """Create the answer to a request.

        :param record: (swappTailorphonRecord) What is to be shown
        :param view: (swappTailorphonView) The view of Tailorphon

        """
        self.__record = record
        self.__view = view

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Return what the page receives.

        :return: (dict) As swappTailorphonController.get_changed() says it

        """
        _shown = self.__record.get_to_be_shown()
        _answer = dict()
        if _shown.has(swappShown.ERROR) is True:
            _answer["error"] = _shown.get(swappShown.ERROR)
        elif _shown.has(swappShown.PROGRESS) is True:
            _answer["progress"] = self.__view.get_progress(self.__record).serialize()
            _answer["record"] = self.__record.serialize_page()
        elif _shown.has(swappShown.QUESTION) is True or _shown.has(swappShown.RESULT) is True:
            _answer["dialog"] = self.__view.get_dialog(self.__record).serialize()
        elif _shown.has(swappShown.WRITTEN) is True:
            _answer.update(self.__serialize_written())
        elif _shown.has(swappShown.PRONUNCIATIONS) is True:
            _answer["table"] = self.__view.get_table(self.__record).serialize()
            _answer["record"] = self.__record.serialize_page()
        elif _shown.has(swappShown.ROWS) is True:
            _answer.update(self.__serialize_rows())
        if _shown.has(swappShown.FORM) is True:
            _answer["form"] = self.__view.get_form(self.__record).serialize()

        return _answer

    # -----------------------------------------------------------------------
    # Private
    # -----------------------------------------------------------------------

    def __serialize_written(self) -> dict:
        """Return what is said of a file which was written: its dialog, or what asks for the page to download it.

        :return: (dict)

        """
        _shown = self.__record.get_to_be_shown()
        _written = _shown.get(swappShown.WRITTEN)
        if _written.is_downloaded() is True:
            return {"page": self.__record.serialize_written_file(_written.get_name())}

        _answer = {"dialog": self.__view.get_dialog(self.__record).serialize()}
        if _shown.has(swappShown.STATE) is True:
            _answer["footer"] = self.__view.get_footer(self.__record).serialize()

        return _answer

    # -----------------------------------------------------------------------

    def __serialize_rows(self) -> dict:
        """Return the rows of the token which changed, the relevant buttons, the footer, and what is said, if any.

        :return: (dict)

        """
        _shown = self.__record.get_to_be_shown()
        _rows = _shown.get(swappShown.ROWS)
        _answer = {
            "rows": [{"token": _rows.get_token(), "after": _rows.get_after(),
                      "rows": self.__view.get_rows(self.__record)}],
            "relevant": _shown.get(swappShown.RELEVANT),
            "footer": self.__view.get_footer(self.__record).serialize()
        }
        if _shown.has(swappShown.INFO) is True:
            _answer["info"] = _shown.get(swappShown.INFO)

        return _answer
