"""
:filename: sppas.ui.swapp.app_tailorphon.model.tailorphon_creation.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The domain Creation of the Tailorphon application.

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

from sppas.core.config import paths
from sppas.src.resources import sppasDictPron

from ...services.process import swappProcessProgress

from ..types.tailorphon_created import swappCreatedSources
from ..types.tailorphon_origin import swappDictionaryOrigin
from ..types.tailorphon_state import swappDictionaryState

from .tailorphon_loading import swappBaseLoading
from .tailorphon_tailoring import swappModelTailoring

# ---------------------------------------------------------------------------


class swappModelCreation(swappBaseLoading):
    """The domain Creation: the treatment T02.

    It reads what a dictionary is created from, and has the dictionary
    written in the folder of the session, in a process of swapp: it is given
    a swappProcessProgress, which it sets as the loading goes.

    """

    @staticmethod
    def get_source_file(origin: swappDictionaryOrigin) -> str:
        """Return the file of the resources of SPPAS a dictionary is created from.

        :param origin: (swappDictionaryOrigin) What the dictionary is created from, and its language if any
        :return: (str) Name of the file, with its path, empty if the resources have none

        """
        if origin.get_source() == swappCreatedSources.LANGUAGE:
            return swappModelTailoring.get_langresource(origin.get_language())

        _filename = os.path.join(paths.resources, "fillers.dict")
        if origin.get_source() == swappCreatedSources.FILLERS and os.path.isfile(_filename) is True:
            return _filename

        return ""

    # -----------------------------------------------------------------------

    def create(self, origin: swappDictionaryOrigin, progress: swappProcessProgress) -> None:
        """Create a dictionary.

        It is not saved: its file does not exist yet.

        :param origin: (swappDictionaryOrigin) What it is created from, and the code of its new language
        :param progress: (swappProcessProgress) The progress of the process of the loading

        """
        _source = swappModelCreation.get_source_file(origin)
        _state = swappDictionaryState(swappModelCreation.__get_filename(origin.get_code()), False,
                                      code=origin.get_code())
        if len(_source) == 0:
            self._load(origin.get_code(), lambda _progress: sppasDictPron(), _state, progress)
        else:
            self._load(_source, lambda _progress: sppasDictPron(_source), _state, progress)

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_filename(code: str) -> str:
        """Return the file of a created dictionary, which stands among the ones of SPPAS.

        :param code: (str) The code of its language
        :return: (str) Name of the file, with its path

        """
        _folder = swappBaseLoading._get_parameters().get_langresource(0)[0]
        return os.path.join(_folder, code + ".dict")
