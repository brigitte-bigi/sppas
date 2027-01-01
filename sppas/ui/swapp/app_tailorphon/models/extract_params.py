"""
:filename: sppas.ui.swapp.app_tailorphon.models.extract_params.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What the extraction of tokens is given.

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

from sppas.core.coreutils import sppasTypeError

from .criteria_params import swappCriteriaParams
from .kept_prons import swappKeptProns

# ---------------------------------------------------------------------------

class swappExtractParams(swappCriteriaParams):
    """The criteria the user gives to extract tokens, and the pronunciations to keep.

    Only the extraction has this choice: a removed token is removed with all its
    pronunciations.

    """

    def __init__(self):
        """Create it without any criterion nor choice."""
        super(swappExtractParams, self).__init__()

        self.__kept_prons_name = "kept"
        self.__kept_prons = swappKeptProns()

    # -----------------------------------------------------------------------

    def get_kept_prons(self) -> swappKeptProns:
        """Return which pronunciations of the extracted tokens are kept (swappKeptProns)."""
        return self.__kept_prons

    # -----------------------------------------------------------------------

    def set_kept_prons(self, kept_prons: swappKeptProns) -> None:
        """Set which pronunciations of the extracted tokens are kept.

        :param kept_prons: (swappKeptProns) The pronunciations
        :raises: sppasTypeError: It is of a wrong type

        """
        if isinstance(kept_prons, swappKeptProns) is False:
            raise sppasTypeError(kept_prons, "swappKeptProns")

        self.__kept_prons = kept_prons

    # -----------------------------------------------------------------------

    def serialize(self) -> dict:
        """Override. Return the criteria and the pronunciations to keep (dict)."""
        _data = super(swappExtractParams, self).serialize()
        _data[self.__kept_prons_name] = self.__kept_prons.chosen

        return _data

    # -----------------------------------------------------------------------

    def parse(self, data: dict) -> None:
        """Override. Fill in the criteria and the pronunciations to keep.

        :param data: (dict) As serialize() returns it, whatever else it has

        """
        super(swappExtractParams, self).parse(data)

        self.__kept_prons.parse(data.get(self.__kept_prons_name, ""))

    # -----------------------------------------------------------------------
    # Properties
    # -----------------------------------------------------------------------

    kept_prons = property(get_kept_prons, set_kept_prons)
