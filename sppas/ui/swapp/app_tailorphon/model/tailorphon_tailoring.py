"""
:filename: sppas.ui.swapp.app_tailorphon.model.tailorphon_tailoring.py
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

from sppas.src.resources import sppasDictPron

from ...services.process import swappProcessProgress

from ..types.tailorphon_origin import swappDictionaryOrigin
from ..types.tailorphon_state import swappDictionaryState

from .tailorphon_ipa import swappIPADictionary
from .tailorphon_loading import swappBaseLoading

# ---------------------------------------------------------------------------


class swappModelTailoring(swappBaseLoading):
    """The domain Tailoring: the treatment T01.

    It reads the reference dictionary of a language, or the file the user
    imports, and has it written in the folder of the session, in a process of
    swapp: it is given a swappProcessProgress, which it sets as the loading
    goes.

    """

    # Where the loading stands once a dictionary in IPA is read.
    __READ_IPA_PERCENT = 20

    @staticmethod
    def get_langlist() -> list:
        """Return the languages SPPAS provides a dictionary for.

        They are the languages the phonetization has resources for: none
        until the Setup app of SPPAS has been run.

        :return: (list of str) The codes of the languages

        """
        return swappBaseLoading._get_parameters().get_langlist(0)

    # -----------------------------------------------------------------------

    @staticmethod
    def get_langresource(language: str) -> str:
        """Return the file of the reference dictionary of a language.

        :param language: (str) The code of the language
        :return: (str) Name of the file, with its path, empty if SPPAS provides none

        """
        _parameters = swappBaseLoading._get_parameters()
        if language not in _parameters.get_langlist(0):
            return ""

        _parameters.set_lang(language, 0)
        return _parameters.get_langresource(0)[0]

    # -----------------------------------------------------------------------

    def tailor(self, source: str, origin: swappDictionaryOrigin, phonemes: list,
               progress: swappProcessProgress) -> None:
        """Tailor an existing dictionary.

        The dictionary is read, and never written. A dictionary in IPA is
        written in X-SAMPA: it is no longer the one of its file.

        :param source: (str) Name of the file of the dictionary, with its path
        :param origin: (swappDictionaryOrigin) The language it is written for, and what is imported, if it is
        :param phonemes: (list of swappPhoneme) The phonemes SPPAS provides if the file is in IPA, empty if it is
            in X-SAMPA
        :param progress: (swappProcessProgress) The progress of the process of the loading

        """
        _state = swappDictionaryState(source, len(phonemes) == 0, origin.get_language(), origin.get_code(),
                                      imported=len(origin.get_source()) > 0)
        if len(phonemes) == 0:
            self._load(source, lambda _progress: sppasDictPron(source), _state, progress)
        else:
            _ipa = swappIPADictionary(phonemes)
            self._load(source, lambda _progress: swappModelTailoring.__read_ipa(source, _ipa, _progress), _state,
                       progress)

    # -----------------------------------------------------------------------

    @staticmethod
    def __read_ipa(source: str, ipa: swappIPADictionary, progress: swappProcessProgress) -> sppasDictPron:
        """Return a dictionary in IPA, written in X-SAMPA.

        :param source: (str) Name of the file of the dictionary, with its path
        :param ipa: (swappIPADictionary) What reads it
        :param progress: (swappProcessProgress) The progress of the process of the loading
        :raises: IOError: The file cannot be read
        :return: (sppasDictPron)

        """
        _dictionary = ipa.read(source)
        progress.update(swappModelTailoring.__READ_IPA_PERCENT)

        return ipa.get_in_xsampa(_dictionary)
