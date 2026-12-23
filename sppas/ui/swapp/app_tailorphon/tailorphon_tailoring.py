"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_tailoring.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Tailoring of the Tailorphon application.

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
from sppas.src.resources import sppasDictPron
from sppas.ui import _

from ..swapp_base.swapp_process_progress import swappProcessProgress

from .tailorphon_folder import swappModelFolder

# ---------------------------------------------------------------------------

# The configuration of the annotation whose resources are the dictionaries of SPPAS.
PHONETIZATION_CONFIG = "phonetize.json"

# Where the loading stands once the dictionary is read: writing it is far shorter.
READ_PERCENT = 90

MSG_LOADING = _("Loading {:s}")
MSG_NOT_LOADED = _("The dictionary {:s} could not be loaded.")

# ---------------------------------------------------------------------------


class swappModelTailoring:
    """The domain Tailoring: the treatment T01.

    It reads the reference dictionary of a language, or the file the user
    imports, and has it written in the folder of the session, in a process of
    swapp: it is given a swappProcessProgress, which it sets as the loading
    goes.

    """

    def __init__(self, folder: swappModelFolder):
        """Create the domain Tailoring.

        :param folder: (swappModelFolder) The access to the folder of the session

        """
        self.__folder = folder

    # -----------------------------------------------------------------------

    @staticmethod
    def get_langlist() -> list:
        """Return the languages SPPAS provides a dictionary for.

        They are the languages the phonetization has resources for: none
        until the Setup app of SPPAS has been run.

        :return: (list of str) The codes of the languages

        """
        _parameters = sppasParam([PHONETIZATION_CONFIG])
        return _parameters.get_langlist(0)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_langresource(language: str) -> str:
        """Return the file of the reference dictionary of a language.

        :param language: (str) The code of the language
        :return: (str) Name of the file, with its path, empty if SPPAS provides none

        """
        _parameters = sppasParam([PHONETIZATION_CONFIG])
        if (language in _parameters.get_langlist(0)) is False:
            return ""

        _parameters.set_lang(language, 0)
        return _parameters.get_langresource(0)[0]

    # -----------------------------------------------------------------------

    @staticmethod
    def get_loading_message(source: str) -> str:
        """Return what is said while a file is loading.

        :param source: (str) Name of the file, with its path
        :return: (str)

        """
        return MSG_LOADING.format(os.path.basename(source))

    # -----------------------------------------------------------------------

    def tailor(self, source: str, language: str, code: str, progress: swappProcessProgress) -> None:
        """Tailor an existing dictionary.

        The dictionary is read, and never written. When it cannot be loaded,
        the text of the progress says it, and the folder of the session is
        left as it was. Otherwise, it takes the place of the one which was
        open, whose syllables go with it.

        :param source: (str) Name of the file of the dictionary, with its path
        :param language: (str) The language the dictionary is written for: the code of one of SPPAS, or the name of
            a new one
        :param code: (str) The code of a new language, empty for one of SPPAS
        :param progress: (swappProcessProgress) The progress of the process of the loading

        """
        progress.set_header(swappModelTailoring.get_loading_message(source))
        try:
            _dictionary = sppasDictPron(source)
            progress.update(READ_PERCENT)
            self.__folder.write_dictionary(_dictionary, source, True, language, code)
            self.__folder.clear()
        except Exception as e:
            logging.error("The dictionary {} could not be loaded: {}".format(source, e))
            progress.update(message=MSG_NOT_LOADED.format(os.path.basename(source)))
