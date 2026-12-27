"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_prepareimport.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The preparation of the import of a dictionary of the Tailorphon application.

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

from .tailorphon_loadingtask import swappLoadingTask

# ---------------------------------------------------------------------------


class swappPrepareImportTask(swappLoadingTask):
    """Ask for the folder of the session, before the user imports a dictionary.

    A dictionary is imported only when the server is the local one. When
    this machine has no window to choose a file, the section of the files
    asks for it.

    """

    def prepare(self) -> None:
        """Override. Prepare the page which shows the form to import a dictionary."""
        self.do()

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Ask for the folder of the session, and for the file when there is no window to choose it.

        :raises: swappRefusedAction: There is no folder

        """
        self._make_folder()
        if self._model.has_file_chooser() is False:
            self._model.ask_for_one_file()
