"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_proposedcriteria.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The criteria a form of the Tailorphon application proposes.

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

from .tailorphon_criteria import swappCriteria

# ---------------------------------------------------------------------------


class swappProposedCriteria:
    """What the section of the criteria proposes."""

    def __init__(self, criteria: swappCriteria, columns: list):
        """Create what the section proposes.

        :param criteria: (swappCriteria) The criteria the user gave, or an empty one
        :param columns: (list of str) What a criterion can bear on

        """
        self.__criteria = criteria
        self.__columns = list(columns)

    # -----------------------------------------------------------------------

    def get_criteria(self) -> swappCriteria:
        """Return the criteria, one per line (swappCriteria)."""
        return self.__criteria

    # -----------------------------------------------------------------------

    def get_columns(self) -> list:
        """Return what a criterion can bear on (list of str)."""
        return list(self.__columns)
