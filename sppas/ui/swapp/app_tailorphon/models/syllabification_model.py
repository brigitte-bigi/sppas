"""
:filename: sppas.ui.swapp.app_tailorphon.models.syllabification_model.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The syllables of a language in the Tailorphon application.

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

from sppas.core.config import separators
from sppas.core.coreutils import sppasTypeError
from sppas.core.coreutils import sppasValueError
from sppas.src.annotations import sppasParam
from sppas.src.annotations.Syll import Syllabifier

# ---------------------------------------------------------------------------


class swappSyllabificationModel:
    """Syllabify pronunciations with the rules of a language.

    It is an access to the Syllabifier of SPPAS, for the pronunciation of a
    dictionary instead of a tier. The rules are the ones of the resources of SPPAS
    for the given language.

    The syllables of a pronunciation are given by the indexes of the first and of
    the last phoneme of each one. From these indexes, they can be written in three
    units: the phonemes of the syllable, their classes, or its structure, made of
    consonants and vowels. For example, with the rules of French, "p-@-t-i" has the
    two syllables [0, 1] and [2, 3], which are:

        - "p-@" and "t-i" as syllables;
        - "P-V" and "P-V" as classes, P for a plosive and V for a vowel;
        - "C-V" and "C-V" as structures.

    """

    def __init__(self, language: str):
        """Create what syllabifies with the rules of a language.

        :param language: (str) The code of the language
        :raises: sppasTypeError: The given language is not a string
        :raises: sppasValueError: SPPAS does not syllabify the language

        """
        if isinstance(language, str) is False:
            raise sppasTypeError(language, "str")

        if language not in swappSyllabificationModel.get_langlist():
            raise sppasValueError("language", language)

        _parameters = swappSyllabificationModel.__get_parameters()
        _parameters.set_lang(language, 0)

        self.__syllabifier = Syllabifier(_parameters.get_langresource(0)[0])

    # -----------------------------------------------------------------------

    @staticmethod
    def get_langlist() -> list:
        """Return the languages SPPAS has rules for (list of str)."""
        return swappSyllabificationModel.__get_parameters().get_langlist(0)

    # -----------------------------------------------------------------------

    def syllabify(self, pronunciation: str) -> list:
        """Return the syllables of a pronunciation.

        :param pronunciation: (str) The pronunciation
        :return: (list) The indexes of the first and of the last phoneme of each syllable, empty if there is none

        """
        return self.__syllabifier.annotate(pronunciation.split(separators.phonemes))

    # -----------------------------------------------------------------------

    def write(self, pronunciation: str, boundaries: list, unit: str) -> list:
        """Return the syllables of a pronunciation, written in a unit.

        :param pronunciation: (str) The pronunciation
        :param boundaries: (list) Its syllables, as syllabify() returns them
        :param unit: (str) The syllables, the syllable classes or the syllable structures
        :return: (list of str) One per syllable

        """
        _phonemes = pronunciation.split(separators.phonemes)

        # The phonemes of each syllable are required in all cases: the classes and the structure are
        # deduced from them.
        _written = list()
        for _boundary in boundaries:
            _syllable = Syllabifier.phonetize_syllables(_phonemes, [_boundary])
            _written.append(_syllable)

        if unit == "syllable classes":
            return [self.__syllabifier.classes_phonetized(_syllable) for _syllable in _written]

        if unit == "syllable structures":
            return [self.__syllabifier.structures_phonetized(_syllable) for _syllable in _written]

        return _written

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_parameters() -> sppasParam:
        """Return the parameters of the syllabification, whose resources are the rules (sppasParam)."""
        return sppasParam(["syllabify.json"])
