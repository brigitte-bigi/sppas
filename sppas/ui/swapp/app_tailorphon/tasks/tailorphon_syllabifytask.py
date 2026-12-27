"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_syllabifytask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The task which syllabifies the dictionary of the Tailorphon application.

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

from ..types.tailorphon_refusedaction import swappRefusedAction
from ..types.tailorphon_tasks import swappTasks

from .tailorphon_basetask import swappBaseTask
from .tailorphon_display import swappDictionaryDisplay

# ---------------------------------------------------------------------------

MSG_NO_SYLLABIFICATION = _("SPPAS does not syllabify this language.")

# ---------------------------------------------------------------------------


class swappSyllabifyTask(swappBaseTask):
    """Syllabify the dictionary, with the rules of the language the user chose."""

    def _do(self) -> None:
        """Override. Start the process which syllabifies the dictionary.

        :raises: swappRefusedAction: SPPAS does not syllabify the language, or the process can't be started

        """
        _language = self._record.get_language()
        if _language not in self._model.get_syll_langlist():
            raise swappRefusedAction(MSG_NO_SYLLABIFICATION)

        self._start(self._model.syllabify, (_language,), self._model.get_syllabifying_message())

    # -----------------------------------------------------------------------

    def _end(self) -> None:
        """Override. Put in the record the dictionary with its syllables."""
        self._record.set_shown_task(swappTasks.SYLLABIFY)
        swappDictionaryDisplay(self._record, self._model).show_dictionary()
