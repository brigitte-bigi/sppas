"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_writingtask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The base class of the tasks which write a file for the user of the Tailorphon application.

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
import os

from sppas.ui import _

from ...swapp_core.swappsg import swapp_settings

from ..types.tailorphon_existingfile import swappExistingFile
from ..types.tailorphon_produced import swappProducedFile
from ..types.tailorphon_refusedaction import swappRefusedAction
from ..types.tailorphon_shown import swappShown

from .tailorphon_basetask import swappBaseTask

# ---------------------------------------------------------------------------

MSG_NO_PATH = _("The path of the file has to be the one of an existing folder.")
MSG_WRONG_FILE_NAME = _("Give the name of the file, without its path.")

# ---------------------------------------------------------------------------


class swappWritingTask(swappBaseTask):
    """A task which writes a file for the user.

    Online, what is written is downloaded: the whole page is asked for, since
    WhakerPy signs the address of a link in a page, and in nothing else.

    """

    def download(self) -> None:
        """Override. Put in the record the file the page is asked for to download.

        Locally, nothing is downloaded.

        """
        if swapp_settings.served_locally is False:
            self._show_written(self._record.get_written_file())

    # -----------------------------------------------------------------------

    def _is_relevant(self) -> bool:
        """Override. Return True if a dictionary is open (bool)."""
        return self._record.is_open()

    # -----------------------------------------------------------------------

    def _show_written(self, filename: str) -> None:
        """Put in the record a file which was written for the user, and the address it is downloaded at.

        :param filename: (str) Name of the file, with its path

        """
        self._record.show(swappShown.WRITTEN, swappProducedFile(filename, self._model.get_address(filename)))

    # -----------------------------------------------------------------------

    def _test_file(self) -> None:
        """Raise an exception if nothing can be written in the file the user gave.

        Online, the file is downloaded: only its name is given, and no file of
        the user is replaced.

        :raises: swappRefusedAction: Its name or its path is wrong
        :raises: swappExistingFile: It already exists

        """
        _name = self._record.get_name()
        if _name in ("", os.curdir, os.pardir) or os.path.basename(_name) != _name:
            raise swappRefusedAction(MSG_WRONG_FILE_NAME)
        if swapp_settings.served_locally is False:
            return

        if os.path.isdir(self._record.get_path()) is False:
            raise swappRefusedAction(MSG_NO_PATH)
        if os.path.exists(os.path.join(self._record.get_path(), _name)) is True:
            raise swappExistingFile(_name)
