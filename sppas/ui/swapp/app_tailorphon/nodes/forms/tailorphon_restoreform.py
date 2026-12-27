"""
:filename: sppas.ui.swapp.app_tailorphon.nodes.forms.tailorphon_restoreform.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The form to restore a token of the Tailorphon application.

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

from whakerpy.htmlmaker import TagNode

from sppas.ui import _

from ...types.tailorphon_columns import swappColumns
from ...types.tailorphon_fields import swappFields
from ...types.tailorphon_history import swappHistory

from ..tailorphon_resulttable import swappResultTable

from .tailorphon_actionform import swappActionForm

# ---------------------------------------------------------------------------

MSG_REMOVED_TOKENS = _("The removed tokens")
MSG_RANK = _("Rank")
MSG_REMOVED_TOKEN = _("{:s} (rank {:d})")

# ---------------------------------------------------------------------------


class swappRestoreForm(swappActionForm):
    """The form to restore a token, which the user chooses among the removed ones."""

    BUTTON = _("Restore the token")

    def _is_possible(self, proposed: swappHistory) -> bool:
        """Override. Return False if no token was removed.

        :param proposed: (swappHistory) The history of the removals
        :return: (bool)

        """
        return len(proposed) > 0

    # -----------------------------------------------------------------------

    def _append_fields(self, task: str, proposed: swappHistory) -> None:
        """Override. Append the removed tokens, and the choice of the one to restore.

        The same token can be there twice: each one is named with its rank.

        :param task: (str) The task of the action
        :param proposed: (swappHistory) The history of the removals

        """
        _columns = swappColumns()
        _names = (_columns.get_text(swappColumns.TOKEN), _columns.get_text(swappColumns.PRONUNCIATION), MSG_RANK)
        _div = TagNode(self.identifier, None, "div", attributes={"class": "scrolled-panel"})
        self.append_child(_div)
        _div.append_child(swappResultTable(_div.identifier, MSG_REMOVED_TOKENS, _names,
                                           swappRestoreForm.__get_rows(proposed)))

        _choice = self.append_select(swappFields.RANK, _columns.get_text(swappColumns.TOKEN))
        for _rank, _removed in enumerate(proposed.get_removed(), 1):
            _choice.append_choice(str(_rank), MSG_REMOVED_TOKEN.format(_removed.get_token(), _rank))

    # -----------------------------------------------------------------------

    @staticmethod
    def __get_rows(history: swappHistory) -> list:
        """Return the removed tokens.

        :param history: (swappHistory) The history of the removals
        :return: (list of tuple) A token, one of its pronunciations before the removal, and its rank each

        """
        _rows = list()
        for _rank, _removed in enumerate(history.get_removed(), 1):
            for _pronunciation in _removed.get_pronunciations():
                _rows.append((_removed.get_token(), _pronunciation, str(_rank)))

        return _rows
