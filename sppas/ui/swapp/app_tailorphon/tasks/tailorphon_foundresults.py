"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_foundresults.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The results the page of the Tailorphon application shows.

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

import logging

from ...swapp_core.swappsg import swapp_settings

from ..model.searches.tailorphon_basesearch import swappBaseSearch
from ..tailorphon_model import swappTailorphonModel
from ..tailorphon_record import swappTailorphonRecord
from ..types.tailorphon_foundresult import swappFoundResult
from ..types.tailorphon_result import swappResult
from ..types.tailorphon_shown import swappShown

# ---------------------------------------------------------------------------


class swappFoundResults:
    """Put in the record what a search found."""

    def __init__(self, record: swappTailorphonRecord, model: swappTailorphonModel):
        """Create what puts a result in the record.

        :param record: (swappTailorphonRecord) What the request holds
        :param model: (swappTailorphonModel) The model, which has the last result

        """
        self.__record = record
        self.__model = model

    # -----------------------------------------------------------------------

    def show(self, search: swappBaseSearch, result: swappResult) -> None:
        """Put in the record what a search found.

        :param search: (swappBaseSearch) The search
        :param result: (swappResult) What it found

        """
        _accepted = result.is_counted() is False or self.__model.accepts_size(result.get_size())
        self.__record.show(swappShown.RESULT,
                           swappFoundResult(search, result, _accepted, swapp_settings.served_locally))

    # -----------------------------------------------------------------------

    def show_last(self, search: swappBaseSearch) -> bool:
        """Put in the record the last result, which is the one of a search, and no other.

        :param search: (swappBaseSearch) The search
        :return: (bool) False if it can't be read, or if it is the result of another search

        """
        try:
            _result = self.__model.read_result()
        except Exception as e:
            logging.error("The result could not be read: {}".format(e))
            return False
        if search.has_found(_result) is False:
            logging.error("The result is the one of {}, and not of {}".format(_result.get_name(), search.NAME))
            return False

        self.show(search, _result)
        return True
