"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_distributionform.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form to compute a distribution of the Tailorphon application.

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
from ...types.tailorphon_units import swappUnits

from ..tailorphon_inputfield import swappInputField

from .tailorphon_actionform import swappActionForm

# ---------------------------------------------------------------------------

MSG_N = _("n")
MSG_UNIT = _("Unit")

# ---------------------------------------------------------------------------


class swappDistributionForm(swappActionForm):
    """The form to compute a distribution: the n of the n-grams, and their unit."""

    BUTTON = _("Compute")

    # The n the form shows at first.
    DEFAULT_N = 2

    def _append_fields(self, task: str, proposed: list) -> None:
        """Override. Append n, and the choice of the unit.

        :param task: (str) The task of the action
        :param proposed: (list of str) The units which are relevant, the others being disabled

        """
        self.append_input(swappFields.N, MSG_N, str(swappDistributionForm.DEFAULT_N), swappInputField.NUMBER)
        _units = swappUnits()
        _choice = self.append_select(swappFields.UNIT, MSG_UNIT)
        for _unit in _units:
            _choice.append_choice(_unit, _units.get_text(_unit), relevant=_unit in proposed)
