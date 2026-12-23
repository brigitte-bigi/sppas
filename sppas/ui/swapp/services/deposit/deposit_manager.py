"""
:filename: sppas.ui.swapp.services.deposit.deposit_manager.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: What a page holds of the deposit space.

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

from ...swapp_core.swappsg import swapp_settings

from .deposit_space import swappDepositSpace
from .deposit_view import swappDurationView

# ---------------------------------------------------------------------------

TASK_TIME_LEFT = "deposit_time_left"
TASK_KEEP = "deposit_keep"
TASKS = (TASK_TIME_LEFT, TASK_KEEP)

# What a request carries, and what is answered to it.
FIELD_TASK = "task"
FIELD_FOLDER = "deposit_folder"
DATA_TIME_LEFT = "time_left"

# ---------------------------------------------------------------------------


class swappDepositManager:
    """Entry class of what a page holds of the deposit space.

    It gives the container which shows a person until when her files stay on
    the server, and it answers the two requests this container sends. The
    base of the responses of swapp asks it before the app is asked anything:
    an app places the container, and has nothing else to do.

    """

    def __init__(self, parent: str, space: swappDepositSpace | None = None):
        """Create what a page holds of the deposit space.

        :param parent: (str) Identifier of the node the container is appended to
        :param space: (swappDepositSpace) The deposit space, None for a new one
        :raises: sppasTypeError: The given parent is not a string, or the space is of a wrong type

        """
        if space is None:
            space = swappDepositSpace()
        if isinstance(space, swappDepositSpace) is False:
            raise sppasTypeError(space, "swappDepositSpace")

        self.__space = space
        self.__view = swappDurationView(parent, space.duration(), space.warned_before())

    # -----------------------------------------------------------------------

    @staticmethod
    def is_a_task(events: dict) -> bool:
        """Return True if the given events carry one of the two tasks of the container.

        :param events: (dict) The events a request carries
        :return: (bool)

        """
        if isinstance(events, dict) is False:
            return False

        return events.get(FIELD_TASK, "") in TASKS

    # -----------------------------------------------------------------------

    def answer(self, events: dict) -> dict:
        """Do the task the given events carry, and return how long the folder has left.

        Nothing is raised on what a page sends: a folder which is absent, or
        is not one, has nothing left.

        :param events: (dict) The events a request carries
        :raises: OSError: The last use of the folder cannot be written
        :return: (dict) The time which is left, in seconds, or empty if no task is carried

        """
        if swappDepositManager.is_a_task(events) is False:
            return dict()

        _folder = events.get(FIELD_FOLDER, "")
        if events[FIELD_TASK] == TASK_KEEP:
            self.__space.keep(_folder)

        return {DATA_TIME_LEFT: self.__space.time_left(_folder)}

    # -----------------------------------------------------------------------

    def container(self, folder: str = ""):
        """Return the container which shows until when the files of a folder stay.

        Building it is not a use of the folder. When SPPAS is served locally,
        no folder is deleted while it runs: the container holds nothing.

        :param folder: (str) Name of the deposit folder, empty if the person has none
        :raises: sppasTypeError: The given folder is not a string
        :return: (TagNode)

        """
        if swapp_settings.served_locally is False:
            self.__view.populate_tree_content(folder, self.__space.time_left(folder))

        return self.__view.node
