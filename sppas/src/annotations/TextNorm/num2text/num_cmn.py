# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.annotations.TextNorm.num2text.num_cmn.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Convert numbers into words for Mandarin Chinese.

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

from sppas.src.resources import sppasDictRepl

from .num_chinese import sppasNumChineseType

# ---------------------------------------------------------------------------


class sppasNumMandarinChinese(sppasNumChineseType):
    """Convert numbers into words for Mandarin Chinese."""

    def __init__(self, dictionary: sppasDictRepl) -> None:
        """Create an instance of sppasNumMandarinChinese.

        :param dictionary: (sppasDictRepl) The numbers of the language
        :raises: sppasTypeError: The dictionary is not a sppasDictRepl
        :raises: sppasValueError: A number is missing from the dictionary

        """
        super(sppasNumMandarinChinese, self).__init__("cmn", dictionary)
