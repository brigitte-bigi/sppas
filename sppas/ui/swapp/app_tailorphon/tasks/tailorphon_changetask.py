"""
:filename: sppas.ui.swapp.app_tailorphon.tasks.tailorphon_changetask.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The base class of the tasks which change the dictionary of the Tailorphon application.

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

from __future__ import annotations
import logging

from ..types.tailorphon_change import swappTokenChange
from ..types.tailorphon_failures import swappFailures
from ..types.tailorphon_proposedchange import swappProposedChange
from ..types.tailorphon_refusedaction import swappRefusedAction
from ..types.tailorphon_refusedfile import swappRefusedFile
from ..types.tailorphon_shown import swappShown

from .tailorphon_basetask import swappBaseTask
from .tailorphon_display import swappDictionaryDisplay
from .tailorphon_proposals import swappProposals

# ---------------------------------------------------------------------------


class swappChangeTask(swappBaseTask):
    """A task which changes a token of the dictionary.

    The rows of this token and the state of the file are put in the record,
    with the form when what it proposes has changed.

    """

    FAILURE = swappFailures.NOT_READ

    def _change(self) -> swappTokenChange:
        """Change the dictionary.

        :raises: swappRefusedAction: The change is refused
        :raises: IOError: The dictionary cannot be read or written
        :return: (swappTokenChange) What was changed

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def _has_new_choices(self, former: swappProposedChange, proposed: swappProposedChange) -> bool:
        """Return True if the form does not propose what it proposed before the change.

        :param former: What the form proposed
        :param proposed: What it proposes now
        :return: (bool)

        """
        return former.has_same_choices(proposed) is False

    # -----------------------------------------------------------------------

    def _get_new_proposal(self, proposed: swappProposedChange, change: swappTokenChange) -> swappProposedChange:
        """Return what the form proposes once the change is done.

        :param proposed: What the user wrote, with the pronunciations and the phonemes of the dictionary
        :param change: (swappTokenChange) What was changed
        :return: What the form proposes

        """
        return proposed

    # -----------------------------------------------------------------------

    def _do(self) -> None:
        """Override. Change the dictionary.

        :raises: swappRefusedAction, swappRefusedFile: The change is refused
        :raises: IOError: The dictionary cannot be read

        """
        _proposals = swappProposals(self._record, self._model)
        _former = _proposals.get(self._record.get_task())
        _change = self.__get_change()
        if len(_change.get_text()) > 0:
            self._record.show(swappShown.INFO, _change.get_text())

        _display = swappDictionaryDisplay(self._record, self._model)
        _display.show_token(_change.get_token())
        _display.show_state()
        _proposed = _proposals.get(self._record.get_task())
        if self._has_new_choices(_former, _proposed) is True:
            self._record.show(swappShown.PROPOSED, self._get_new_proposal(_proposed, _change))
            self._record.show(swappShown.FORM, self._record.get_task())

    # -----------------------------------------------------------------------

    def __get_change(self) -> swappTokenChange:
        """Change the dictionary, and return what was changed.

        :raises: swappRefusedAction, swappRefusedFile: The change is refused, or it failed
        :return: (swappTokenChange)

        """
        try:
            return self._change()
        except swappRefusedFile:
            raise
        except OSError as e:
            logging.error("The dictionary could not be changed: {}".format(e))
            raise swappRefusedAction(swappFailures().get_text(swappFailures.NOT_CHANGED))
