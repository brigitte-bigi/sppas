"""
:filename: sppas.ui.swapp.app_tailorphon.tailorphon_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The controller of the Tailorphon application.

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

from sppas.core.coreutils import sppasTypeError

from ..services.files import swappFilesManager

from .tailorphon_model import swappTailorphonModel
from .tailorphon_record import swappTailorphonRecord
from .tailorphon_record import TASK_OPEN
from .tailorphon_view import swappTailorphonView

# ---------------------------------------------------------------------------


class swappTailorphonController:
    """Read the task a request carries, and answer it.

    It is called once per request, and holds nothing afterward. The model is
    made once the record is rebuilt, with the folder of the session the
    record gives. No task of this application is answered yet.

    """

    def __init__(self, manager: swappFilesManager, view: swappTailorphonView):
        """Create the controller with what it is given.

        :param manager: (swappFilesManager) What the response holds of the provision of files
        :param view: (swappTailorphonView) The view of Tailorphon
        :raises: sppasTypeError: One of the given objects is of a wrong type

        """
        if isinstance(manager, swappFilesManager) is False:
            raise sppasTypeError(manager, "swappFilesManager")
        if isinstance(view, swappTailorphonView) is False:
            raise sppasTypeError(view, "swappTailorphonView")

        self.__manager = manager
        self.__view = view
        self.__record = swappTailorphonRecord()
        self.__model = None

    # -----------------------------------------------------------------------

    def handle(self, events: dict) -> None:
        """Rebuild the record from what a page sent, and make the model.

        No task is answered yet.

        :param events: (dict) What a page sent

        """
        _record = swappTailorphonRecord()
        _record.parse(events)
        self.__model = swappTailorphonModel(_record.get_folder(), self.__manager)
        self.__record = _record

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build its tree from the record.

        The actions which are relevant, the languages SPPAS provides, and
        whether the user asked to open a dictionary, are put in the record
        first.

        """
        self.__record.show("relevant", self.relevant_actions())
        self.__record.show("languages", self.__model.languages())
        self.__record.show("opening", self.__record.get_task() == TASK_OPEN)
        self.__view.populate_tree_content(self.__record)

    # -----------------------------------------------------------------------

    def is_loading(self) -> bool:
        """Return True if PF1 or PF2 goes.

        It is read in the file of the process the record names.

        :raises: NotImplementedError
        :return: (bool)

        """
        raise NotImplementedError

    # -----------------------------------------------------------------------

    def relevant_actions(self) -> list:
        """Return the actions whose preconditions hold.

        No dictionary is open while there is no folder of the session: the
        action to open one is then the only relevant one.

        :raises: NotImplementedError: The record gives a folder of the session
        :return: (list of str) The tasks of the actions

        """
        if len(self.__record.get_folder()) == 0:
            return [TASK_OPEN]

        raise NotImplementedError
