# -*- coding: UTF-8 -*-
"""
:filename:  num2text.construct.py
:author:   Brigitte Bigi
:contributor: Barthélémy Drabczuk
:contact:  contact@sppas.org
:summary:  Construct a Num2Letter system for a given language.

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

    Copyright (C) 2011-2027  Brigitte Bigi, CNRS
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

from sppas.core.coreutils import sppasKeyError
from sppas.src.resources import sppasDictRepl

from .num_base import sppasNumBase
from .num_jpn import sppasNumJapanese
from .num_fra import sppasNumFrench
from .num_spa import sppasNumSpanish
from .num_ita import sppasNumItalian
from .num_khm import sppasNumKhmer
from .num_vie import sppasNumVietnamese
from .num_cmn import sppasNumMandarinChinese
from .num_yue import sppasNumCantonese
from .por_num import sppasNumPortuguese
from .num_pol import sppasNumPolish
from .num_asian_lang import sppasNumAsianType
from .num_und import sppasNumUnd
from .num_europ_lang import sppasNumEuropeanType

# ---------------------------------------------------------------------------


class sppasNumConstructor(object):

    """Create the instance which converts the numbers of a language."""
    LANGUAGES_DICT = {
        "fra": sppasNumFrench,
        "fre": sppasNumFrench,
        "ita": sppasNumItalian,
        "spa": sppasNumSpanish,
        "khm": sppasNumKhmer,
        "vie": sppasNumVietnamese,
        "jpn": sppasNumJapanese,
        "cmn": sppasNumMandarinChinese,
        "yue": sppasNumCantonese,
        "por": sppasNumPortuguese,
        "pol": sppasNumPolish,
    }

    # ---------------------------------------------------------------------------

    @staticmethod
    def construct(lang: str = "und", dictionary: sppasDictRepl | None = None) -> sppasNumBase:
        """Return an instance of the correct object regarding the given language.

        :param lang: (str) The language code in iso639-3
        :param dictionary: (sppasDictRepl|None) The numbers, not required if "und"
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: The dictionary is not the one of such a language
        :raises: sppasKeyError: The language is not supported
        :return: (sppasNumBase)

        """
        if lang == "und":
            # Instantiate with nothing
            instance = sppasNumUnd()

        elif lang in sppasNumConstructor.LANGUAGES_DICT:
            # Instantiate with only the dictionary
            instance = sppasNumConstructor.LANGUAGES_DICT[lang](dictionary)

        elif lang in sppasNumBase.ASIAN_TYPED_LANGUAGES:
            # Instantiate with the language and the dictionary
            instance = sppasNumAsianType(lang, dictionary)

        elif lang in sppasNumBase.EUROPEAN_TYPED_LANGUAGES:
            # Instantiate with the language and the dictionary
            instance = sppasNumEuropeanType(lang, dictionary)

        else:
            raise sppasKeyError(lang, "sppasNumConstructor")

        return instance
