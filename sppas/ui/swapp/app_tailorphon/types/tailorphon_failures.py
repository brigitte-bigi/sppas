"""
:filename: sppas.ui.swapp.app_tailorphon.types.tailorphon_failures.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: Why an action of the Tailorphon application failed.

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

from sppas.ui import _

from .tailorphon_enumeration import swappEnumeration

# ---------------------------------------------------------------------------


class swappFailures(swappEnumeration):
    """Why an action failed, when the user can't do it another way."""

    NOT_READ = "not_read"
    NO_REFERENCE = "no_reference"
    NO_RULES = "no_rules"
    NOT_PERFORMED = "not_performed"
    NOT_CHANGED = "not_changed"
    NOT_SAVED = "not_saved"
    RESULT_NOT_SAVED = "result_not_saved"
    TOO_MANY_PAIRS = "too_many_pairs"

    def __init__(self):
        """Create the names of the failures."""
        super(swappFailures, self).__init__({
            swappFailures.NOT_READ: _("The dictionary can no longer be read. Open it again."),
            swappFailures.NO_REFERENCE: _("SPPAS provides no dictionary for this language."),
            swappFailures.NO_RULES: _("SPPAS no longer provides the rules the dictionary was syllabified with."),
            swappFailures.NOT_PERFORMED: _("The action could not be performed."),
            swappFailures.NOT_CHANGED: _("The dictionary could not be changed. It stays as it was."),
            swappFailures.NOT_SAVED: _("The dictionary could not be saved."),
            swappFailures.RESULT_NOT_SAVED: _("The result could not be saved."),
            swappFailures.TOO_MANY_PAIRS: _(
                "They cannot be saved: their file would be too large to be downloaded. "
                "This limit is only online: the Desktop version of SPPAS does not have it.")
        })
