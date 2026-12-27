"""
:filename: sppas.ui.swapp.app_tailorphon.model.searches.tailorphon_homophones.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The search of the homophones of the Tailorphon application.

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

from ...types.tailorphon_columns import swappColumns
from ...types.tailorphon_tasks import swappTasks

from .tailorphon_basesearch import swappBaseSearch

# ---------------------------------------------------------------------------


class swappHomophonesSearch(swappBaseSearch):
    """Find the homophones."""

    NAME = swappTasks.HOMOPHONES
    MESSAGE = _("Finding the homophones")
    TITLE = _("The homophones")

    def get_columns(self) -> tuple:
        """Override. Return the names of the columns of the result (tuple of str)."""
        _columns = swappColumns()
        return _columns.get_text(swappColumns.PRONUNCIATION), _columns.get_text(swappColumns.TOKEN)

    # -----------------------------------------------------------------------

    def _get_rows(self, model) -> list:
        """Override. Return a pronunciation and one of its tokens each.

        :param model: (swappTailorphonModel) The model, which has the dictionary
        :return: (list of tuple)

        """
        return model.get_homophones()
