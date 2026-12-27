"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_opentask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The task which opens a dictionary of SPPAS in the Tailorphon application.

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

from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_refusedaction import swappRefusedAction
from ..types.tailorphon_tasks import swappTasks

from .tailorphon_loadingtask import swappLoadingTask

# ---------------------------------------------------------------------------


class swappOpenTask(swappLoadingTask):
    """Load the reference dictionary of the language the user chose."""

    MENU = swappTasks.OPEN

    def _is_relevant(self) -> bool:
        """Override. Return True: what can't be opened is said (bool)."""
        return True

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Start the process which loads the dictionary.

        :raises: swappRefusedAction: SPPAS provides none for this language, or the process can't be started

        """
        if self._can_replace() is False:
            return

        _source = self._model.get_langresource(self._record.get_language())
        if len(_source) == 0:
            raise swappRefusedAction(swappFailures().get_text(swappFailures.NO_REFERENCE))

        self._make_folder()
        self._load(_source, list())
