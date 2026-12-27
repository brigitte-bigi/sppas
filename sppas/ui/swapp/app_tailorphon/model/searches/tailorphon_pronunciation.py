"""
:filename: sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_pronunciation.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The search of the pronunciation neighbors of the Tailorphon application.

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

from ...types.tailorphon_tasks import swappTasks
from ...types.tailorphon_unknowntoken import swappUnknownToken

from .tailorphon_tokensearch import swappTokenSearch

# ---------------------------------------------------------------------------


class swappPronunciationSearch(swappTokenSearch):
    """Look up the pronunciation neighbors of a token."""

    NAME = swappTasks.PRONUNCIATION_NEIGHBORS
    MESSAGE = _("Finding the pronunciation neighbors")
    TITLE = _("The pronunciation neighbors of the token")

    def test(self, model) -> None:
        """Override. Raise an exception if the dictionary does not contain the token.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :raises: swappUnknownToken: The dictionary does not contain it
        :raises: IOError: The dictionary cannot be read

        """
        if self._token not in model.read_dictionary():
            raise swappUnknownToken(self._token)

    # -----------------------------------------------------------------------

    def _get_rows(self, model) -> list:
        """Override. Return a neighbor and one of its pronunciations each.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :return: (list of tuple)

        """
        return model.get_pronunciation_neighbors(self._token)
