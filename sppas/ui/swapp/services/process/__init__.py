# -*- coding: UTF-8 -*-
"""
:filename: sppas.ui.swapp.services.process.__init__.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The long processes of the apps, and the dialog of their progress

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

from .process_settings import swappProcessSettings
from .process_file import swappProcessFile
from .process_progress import swappProcessProgress
from .process import swappProcess
from .process_dialog import swappProgressDialog
from .process_dialog import PROCESS_FIELD
from .process_manager import swappProcessManager
from .process_manager import PROGRESS_EVENT

# ---------------------------------------------------------------------------

__all__ = (
    "swappProcessSettings",
    "swappProcessFile",
    "swappProcessProgress",
    "swappProcess",
    "swappProgressDialog",
    "swappProcessManager",
    "PROCESS_FIELD",
    "PROGRESS_EVENT"
)
