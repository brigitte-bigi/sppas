"""
:filename: sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_minimalpairs.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The search of the minimal pairs of the Tailorphon application.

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

from sppas.core.coreutils import sppasBaseProgress
from sppas.ui import _

from ....swapp_core.swappsg import swapp_settings

from ...types.tailorphon_result import swappResult
from ...types.tailorphon_tasks import swappTasks

from .tailorphon_basesearch import swappBaseSearch

# ---------------------------------------------------------------------------


class swappMinimalPairsSearch(swappBaseSearch):
    """Find the minimal pairs.

    They are counted first: when there are more of them than the limit, none
    is held, and the result says how many they are.

    """

    NAME = swappTasks.MINIMAL_PAIRS
    MESSAGE = _("Finding the minimal pairs")
    TITLE = _("The minimal pairs")

    # The number of minimal pairs above which they are only counted.
    LOCAL_LIMIT = 1000
    ONLINE_LIMIT = 100

    # Where the search stands once they are counted.
    __COUNTED_PERCENT = 60

    def get_columns(self) -> tuple:
        """Override. Return the names of the columns of the result (tuple of str)."""
        return _("First token"), _("Its pronunciation"), _("Second token"), _("Its pronunciation")

    # -----------------------------------------------------------------------

    def find(self, model, progress: sppasBaseProgress) -> swappResult:
        """Override. Search in the dictionary.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :param progress: (sppasBaseProgress) The progress of the search
        :return: (swappResult)

        """
        _counted = model.get_nb_minimal_pairs()
        progress.update(swappMinimalPairsSearch.__COUNTED_PERCENT)
        if _counted <= swappMinimalPairsSearch.__get_limit():
            return super().find(model, progress)

        _result = swappResult(self.NAME, self.get_given())
        _result.set_counted(_counted, model.get_minimal_pairs_size(self.get_columns()))

        return _result

    # -----------------------------------------------------------------------

    def _get_rows(self, model) -> list:
        """Override. Return a token, its pronunciations, another token and its pronunciations each.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :return: (list of tuple)

        """
        return model.get_minimal_pairs()

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_limit() -> int:
        """Return the number of minimal pairs above which they are only counted, for the server of the page (int)."""
        if swapp_settings.served_locally is True:
            return swappMinimalPairsSearch.LOCAL_LIMIT

        return swappMinimalPairsSearch.ONLINE_LIMIT
