# -*- coding: UTF-8 -*-
"""
:filename: sppas.src.anndata.aio.basexml.py
:author:   Brigitte Bigi
:contact:  contact@sppas.org
:summary:  Base class for the XML formats with identifiers.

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

import re

from .basetrsio import sppasBaseIO

# ---------------------------------------------------------------------------


class sppasBaseXML(sppasBaseIO):
    """Base object for the XML formats which identify the annotations.

    """

    @staticmethod
    def _format_id(identifier):
        """Return an identifier which is valid for an attribute of type ID.

        It must begin with a letter or an underscore, and contain only
        letters, digits, underscores, dots and hyphens.

        :param identifier: (str)
        :return: (str) The given identifier if it is already valid

        """
        identifier = re.sub(r"[^\w.\-]", "_", identifier)
        if re.match(r"[^\W\d]", identifier) is None:
            identifier = "a" + identifier
        return identifier
