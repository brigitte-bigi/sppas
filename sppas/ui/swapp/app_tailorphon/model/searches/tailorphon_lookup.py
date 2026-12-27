"""
:filename: sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_lookup.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The search of a token of the Tailorphon application.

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


class swappLookUpSearch(swappTokenSearch):
    """Look up a token."""

    NAME = swappTasks.LOOK_UP
    TITLE = _("The token looked up")

    def get_nothing_found(self) -> str:
        """Override. Return what is said when the dictionary does not contain the token (str)."""
        return str(swappUnknownToken(self._token))

    # -----------------------------------------------------------------------

    def is_long(self) -> bool:
        """Override. Return False: the token is found at once (bool)."""
        return False

    # -----------------------------------------------------------------------

    def _get_rows(self, model) -> list:
        """Override. Return the token and one of its pronunciations each.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :return: (list of tuple)

        """
        return model.look_up(self._token)
