"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_addtokenform.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form to add a token of the Tailorphon application.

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

from whakerpy.htmlmaker import HTMLNode

from sppas.ui import _

from ...types.tailorphon_actions import swappActions
from ...types.tailorphon_columns import swappColumns
from ...types.tailorphon_fields import swappFields
from ...types.tailorphon_proposedchange import swappProposedChange

from ..tailorphon_pronunciationfield import swappPronunciationField

from .tailorphon_actionform import swappActionForm

# ---------------------------------------------------------------------------

MSG_ONE_MORE = _("Add a pronunciation")
MSG_NUMBERED_PRONUNCIATION = _("Pronunciation {:d}")

# ---------------------------------------------------------------------------


class swappAddTokenForm(swappActionForm):
    """The form to add a token: its spelling, its pronunciations, and the button to write one more."""

    BUTTON = _("Add the token")

    # The button to write one more pronunciation.
    ONE_MORE_ID = "tailorphon_one_more"

    def _append_fields(self, task: str, proposed: swappProposedChange) -> None:
        """Override. Append the token, its pronunciations, and the button to write one more.

        :param task: (str) The task of the action
        :param proposed: (swappProposedChange) What the user wrote, and the phonemes

        """
        _columns = swappColumns()
        self.append_input(swappFields.TOKEN, _columns.get_text(swappColumns.TOKEN), proposed.get_token())
        for _i, _pronunciation in enumerate(proposed.get_pronunciations(), 1):
            _label = _columns.get_text(swappColumns.PRONUNCIATION)
            if _i > 1:
                _label = MSG_NUMBERED_PRONUNCIATION.format(_i)
            self.append_child(swappPronunciationField(self.identifier, swappFields.of(swappFields.PRONUNCIATIONS, _i),
                                                      _label, _pronunciation, proposed.get_phonemes()))
        self.append_child(HTMLNode(self.identifier, swappAddTokenForm.ONE_MORE_ID, "button", value=MSG_ONE_MORE,
                                   attributes={"id": swappAddTokenForm.ONE_MORE_ID, "type": "button",
                                               "data-asks": swappActions().get_action(task).get_next_form_task()}))
