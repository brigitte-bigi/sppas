"""
:filename: sppas.ui.swapp.app_analyze.analyze_controller.py
:author: Brigitte Bigi
:contact: contact@sppas.org
:summary: The controller of the Analyze application.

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

from sppas.core.coreutils import sppasTypeError

from ..swapp_base.swapp_help import BACK_TASK

from .analyze_view import swappAnalyzeView

# ---------------------------------------------------------------------------


class swappAnalyzeController:
    """Read what a request asks for, and have the view show it.

    """

    def __init__(self, view: swappAnalyzeView):
        """Create the controller with what it is given.

        :param view: (swappAnalyzeView) The view of Analyze
        :raises: sppasTypeError: The given view is of a wrong type

        """
        if isinstance(view, swappAnalyzeView) is False:
            raise sppasTypeError(view, "swappAnalyzeView")

        self.__view = view

    # -----------------------------------------------------------------------

    def handle(self, events: dict) -> bool:
        """Answer the events of a request.

        The way back from the help asks for the default view of the app.

        :param events: (dict) key=event_name, value=event_value
        :return: (bool) False if the events are not known

        """
        if len(events) == 0:
            return True

        return events.get("event_bake") == BACK_TASK

    # -----------------------------------------------------------------------

    def populate_view(self) -> None:
        """Have the view build the main content of the page."""
        self.__view.populate_tree_content()
