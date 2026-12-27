"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_removepronunciation.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The task which removes a pronunciation of a token of the Tailorphon application.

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

from ..types.tailorphon_change import swappTokenChange

from .tailorphon_changetask import swappChangeTask

# ---------------------------------------------------------------------------


class swappRemovePronunciationTask(swappChangeTask):
    """Remove a pronunciation of a token."""

    def _change(self) -> swappTokenChange:
        """Override. Remove the pronunciation (swappTokenChange)."""
        return self._model.remove_pronunciation(self._record.get_token(), self._record.get_pronunciation())
