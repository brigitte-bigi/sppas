# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.structs.structsexc.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Exceptions of the package structs.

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
from sppas.core.coreutils import error

# -----------------------------------------------------------------------


class MetaKeyError(KeyError):
    """:ERROR 6010:.

    {meta} is not a known meta information.

    """

    def __init__(self, key: str):
        """Create a MetaKeyError instance.

        :param key: (str) The unknown key

        """
        self.parameter = error(6010) + \
                         (error(6010, "structs")).format(meta=key)

    def __str__(self):
        return repr(self.parameter)

# -----------------------------------------------------------------------


class LangTypeError(TypeError):
    """:ERROR 6020:.

    Unknown resource type: expected file or directory.
    Got: {string}.

    """

    def __init__(self, lang_type: str):
        """Create a LangTypeError instance.

        :param lang_type: (str) The unknown type of resource

        """
        self.parameter = error(6020) + \
                         (error(6020, "structs")).format(string=lang_type)

    def __str__(self):
        return repr(self.parameter)

# -----------------------------------------------------------------------


class LangPathError(TypeError):
    """:ERROR 6024:.

    The resource folder {dirname} does not exist.

    """

    def __init__(self, folder: str):
        """Create a LangPathError instance.

        :param folder: (str) The missing directory

        """
        self.parameter = error(6024) + \
                         (error(6024, "structs")).format(dirname=folder)

    def __str__(self):
        return repr(self.parameter)

# -----------------------------------------------------------------------


class LangNameError(ValueError):
    """:ERROR 6028:.

    The language must be "und" or one of the language list.
    Unknown language {lang}.

    """

    def __init__(self, lang: str):
        """Create a LangNameError instance.

        :param lang: (str) The unknown language

        """
        self.parameter = error(6028) + \
                         (error(6028, "structs")).format(lang=lang)

    def __str__(self):
        return repr(self.parameter)
