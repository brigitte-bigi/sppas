"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_removetokenform.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form to remove a token of the Tailorphon application.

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

from ...types.tailorphon_columns import swappColumns
from ...types.tailorphon_fields import swappFields
from ...types.tailorphon_proposedchange import swappProposedChange

from .tailorphon_actionform import swappActionForm

# ---------------------------------------------------------------------------


class swappRemoveTokenForm(swappActionForm):
    """The form to remove a token."""

    BUTTON = _("Remove the token")

    def _append_fields(self, task: str, proposed: swappProposedChange) -> None:
        """Override. Append the token.

        :param task: (str) The task of the action
        :param proposed: (swappProposedChange) What the user wrote

        """
        self.append_input(swappFields.TOKEN, swappColumns().get_text(swappColumns.TOKEN), proposed.get_token())
