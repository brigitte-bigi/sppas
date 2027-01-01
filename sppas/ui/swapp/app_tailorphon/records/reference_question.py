"""
:filename: sppas.ui.swapp.app_tailorphon.records.reference_question.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Whether a dictionary of SPPAS can be replaced.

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
import os

from .question import swappQuestion

# ---------------------------------------------------------------------------


class swappReferenceQuestion(swappQuestion):
    """Whether a dictionary of SPPAS can be replaced, when the open one is saved."""

    def __init__(self, filename: str):
        """Create the question.

        :param filename: (str) The file of this dictionary, with its path: only its name is shown

        """
        super(swappReferenceQuestion, self).__init__(os.path.basename(filename))
