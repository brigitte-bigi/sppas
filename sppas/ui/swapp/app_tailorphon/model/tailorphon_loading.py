"""
:filename: sppas.ui.swapp.app_tailorphon.model.tailorphon_loading.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The loading of a dictionary in the Tailorphon application.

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
import logging
import os

from sppas.src.annotations import sppasParam
from sppas.ui import _

from ...services.process import swappProcessProgress

from ..types.tailorphon_state import swappDictionaryState
from ..types.tailorphon_toolargefile import swappTooLargeFile

from .tailorphon_folder import swappModelFolder

# ---------------------------------------------------------------------------

MSG_LOADING = _("Loading {:s}")
MSG_NOT_LOADED = _("The dictionary {:s} could not be loaded.")
MSG_TOO_LARGE_DICTIONARY = _(
    "The dictionary {:s} could not be loaded: its file is too large. "
    "This limit is only online: the Desktop version of SPPAS does not have it.")

# ---------------------------------------------------------------------------


class swappBaseLoading:
    """Load a dictionary in the folder of the session, in a process of swapp.

    The dictionary takes the place of the one which was open, whose
    syllables, history and last result go with it. When it cannot be loaded,
    the text of the progress says it, and the folder is left as it was.

    """

    # Where the loading stands once the dictionary is ready: writing it is far shorter.
    __READ_PERCENT = 90

    def __init__(self, folder: swappModelFolder):
        """Create the loading of a dictionary.

        :param folder: (swappModelFolder) The access to the folder of the session

        """
        self.__folder = folder

    # -----------------------------------------------------------------------

    @staticmethod
    def get_loading_message(source: str) -> str:
        """Return what is said while a file is loading.

        :param source: (str) Name of the file, with its path
        :return: (str)

        """
        return MSG_LOADING.format(os.path.basename(source))

    # -----------------------------------------------------------------------

    @staticmethod
    def _get_parameters() -> sppasParam:
        """Return the parameters of the phonetization: its resources are the dictionaries of SPPAS (sppasParam)."""
        return sppasParam(["phonetize.json"])

    # -----------------------------------------------------------------------

    def _load(self, source: str, read, state: swappDictionaryState, progress: swappProcessProgress) -> None:
        """Load a dictionary.

        :param source: (str) What is loaded: the name of its file, with its path, or the code of its language
        :param read: (callable) Return the dictionary, when it is given the progress
        :param state: (swappDictionaryState) What is known of the dictionary, beside its entries
        :param progress: (swappProcessProgress) The progress of the process

        """
        _name = os.path.basename(source)
        progress.set_header(swappBaseLoading.get_loading_message(source))
        try:
            _dictionary = read(progress)
            progress.update(swappBaseLoading.__READ_PERCENT)
            self.__folder.write_dictionary(_dictionary, state)
            self.__folder.clear()
        except swappTooLargeFile:
            progress.update(message=MSG_TOO_LARGE_DICTIONARY.format(_name))
        except Exception as e:
            logging.error("The dictionary {} could not be loaded: {}".format(source, e))
            progress.update(message=MSG_NOT_LOADED.format(_name))
