"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_importtask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The task which imports a dictionary in the Tailorphon application.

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

from sppas.ui import _

from ...services.files.files_view import MSG_ONE_EXPECTED

from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_imported import swappImportedSources
from ..types.tailorphon_refusedaction import swappRefusedAction
from ..types.tailorphon_tasks import swappTasks

from .tailorphon_loadingtask import swappLoadingTask
from .tailorphon_relevance import swappRelevance

# ---------------------------------------------------------------------------

MSG_NO_PHONEMES = _("SPPAS does not provide the phonemes: a dictionary in IPA cannot be imported.")

# ---------------------------------------------------------------------------


class swappImportTask(swappLoadingTask):
    """Ask the user for a file, and load it, written for the language they gave.

    What is imported is a dictionary, or a dictionary in IPA when SPPAS
    provides the phonemes. The window to choose the file is opened only when
    nothing is refused, and nothing is done when it is closed without any
    file. Without this window, the file is the one given in the section of
    the files.

    """

    MENU = swappTasks.IMPORT

    def _is_relevant(self) -> bool:
        """Override. Return True if a dictionary can be imported (bool)."""
        return swappTasks.IMPORT in swappRelevance(self._record, self._model).get_tasks()

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Start the process which loads the file.

        :raises: swappRefusedAction: What is imported, its language or its file is refused

        """
        _phonemes = self.__get_phonemes()
        if self._can_replace() is False:
            return
        self._test_language(self._record.get_origin())
        self._make_folder()

        if self._model.has_file_chooser() is True:
            self._model.ask_for_one_file()
        _given = self._model.get_given_files()
        if len(_given) == 1:
            self._load(_given[0], _phonemes)
        elif self._model.has_file_chooser() is False:
            raise swappRefusedAction(MSG_ONE_EXPECTED)

    # -----------------------------------------------------------------------

    def __get_phonemes(self) -> list:
        """Return the phonemes what is imported requires.

        :raises: swappRefusedAction: SPPAS does not provide them, or what is imported is not read yet
        :return: (list of swappPhoneme) Empty for a dictionary in X-SAMPA

        """
        _source = self._record.get_source()
        if _source == swappImportedSources.DICTIONARY:
            return list()
        if _source != swappImportedSources.IPA:
            raise swappRefusedAction(swappFailures().get_text(swappFailures.NOT_PERFORMED))

        _phonemes = self._model.get_phonemes()
        if len(_phonemes) == 0:
            raise swappRefusedAction(MSG_NO_PHONEMES)

        return _phonemes
