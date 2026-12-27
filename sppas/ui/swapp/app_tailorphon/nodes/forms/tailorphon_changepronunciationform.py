"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_changepronunciationform.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form to change a pronunciation of the Tailorphon application.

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

from ...types.tailorphon_fields import swappFields
from ...types.tailorphon_proposedchange import swappProposedChange

from ..tailorphon_pronunciationfield import swappPronunciationField

from .tailorphon_removepronunciationform import swappRemovePronunciationForm

# ---------------------------------------------------------------------------

MSG_NEW_PRONUNCIATION = _("New pronunciation")

# ---------------------------------------------------------------------------


class swappChangePronunciationForm(swappRemovePronunciationForm):
    """The form to change a pronunciation of a token: the one the user chooses, and the new one."""

    BUTTON = _("Change the pronunciation")

    def _append_fields(self, task: str, proposed: swappProposedChange) -> None:
        """Override. Append the token, the choice of one of its pronunciations, and the new one.

        :param task: (str) The task of the action
        :param proposed: (swappProposedChange) What the user wrote, the pronunciations and the phonemes

        """
        super()._append_fields(task, proposed)
        self.append_child(swappPronunciationField(self.identifier, swappFields.NEW_PRONUNCIATION,
                                                  MSG_NEW_PRONUNCIATION, proposed.get_new_pronunciation(),
                                                  proposed.get_phonemes()))
