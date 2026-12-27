"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_suspiciousform.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form to find the suspicious pronunciations of the Tailorphon application.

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
from ...types.tailorphon_thresholds import swappThresholds

from ..tailorphon_inputfield import swappInputField

from .tailorphon_actionform import swappActionForm

# ---------------------------------------------------------------------------


class swappSuspiciousForm(swappActionForm):
    """The form to find the suspicious pronunciations: the thresholds."""

    BUTTON = _("Find")

    def _append_fields(self, task: str, proposed: swappThresholds) -> None:
        """Override. Append the thresholds.

        :param task: (str) The task of the action
        :param proposed: (swappThresholds) The thresholds

        """
        for _threshold in proposed:
            self.append_input(swappFields.of(swappFields.THRESHOLD, _threshold), proposed.get_text(_threshold),
                              str(proposed.get_value(_threshold)), swappInputField.NUMBER)
