"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_answers.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The answers to a question of the Tailorphon application.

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

from ...nodes.dialogs.hdialog import MSG_ACTION_NO
from ...nodes.dialogs.hdialog import MSG_ACTION_YES

from .tailorphon_enumeration import swappEnumeration

# ---------------------------------------------------------------------------


class swappAnswers(swappEnumeration):
    """What the user answers to a question."""

    YES = "yes"
    NO = "no"

    def __init__(self):
        """Create the names of the answers."""
        super(swappAnswers, self).__init__({
            swappAnswers.YES: MSG_ACTION_YES,
            swappAnswers.NO: MSG_ACTION_NO
        })
