"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_createtask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The task which creates a dictionary in the Tailorphon application.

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

from ..types.tailorphon_created import swappCreatedSources
from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_refusedaction import swappRefusedAction
from ..types.tailorphon_tasks import swappTasks

from .tailorphon_loadingtask import swappLoadingTask

# ---------------------------------------------------------------------------


class swappCreateTask(swappLoadingTask):
    """Create a dictionary, written for the new language the user gave.

    It is created empty, with the fillers of SPPAS, or from the dictionary
    of one of its languages, when its resources have them.

    """

    MENU = swappTasks.CREATE

    def _is_relevant(self) -> bool:
        """Override. Return True: a dictionary can always be created (bool)."""
        return True

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Start the process which creates the dictionary.

        :raises: swappRefusedAction: What it is created from is missing, or the code of its language is refused

        """
        _origin = self._record.get_origin()
        _loaded = self._model.get_source_file(_origin)
        if len(_loaded) == 0:
            if _origin.get_source() == swappCreatedSources.LANGUAGE:
                raise swappRefusedAction(swappFailures().get_text(swappFailures.NO_REFERENCE))
            if _origin.get_source() != swappCreatedSources.EMPTY:
                raise swappRefusedAction(swappFailures().get_text(swappFailures.NOT_PERFORMED))
            _loaded = _origin.get_code()

        if self._can_replace() is False:
            return
        self._test_language(_origin)
        self._make_folder()
        self._start(self._model.create, (_origin,), self._model.get_loading_message(_loaded))
